import { EntityDamageCause, MolangVariableMap, system, type Dimension, type Vector3 } from "@minecraft/server";
import { generateBolt, type BoltSegment } from "../core/bolt.ts";
import { LEADER_FRAMES, leaderFrames } from "../core/leader.ts";
import { mathRng, range } from "../core/random.ts";
import { QUALITY_MULTIPLIER, type Quality } from "../core/settings.ts";
import { STRIKE_DAMAGE, STRIKE_RADIUS } from "../core/targeting.ts";
import { drawFlickeringBolt, drawLeader } from "./boltRender.ts";
import { IGNORED_ENTITIES, OUR_FAMILY, PARTICLES, SOUNDS } from "./constants.ts";
import { strikeFeedbackAll } from "./feedback.ts";
import { guard, isUnloadedError, logError } from "./log.ts";
import { topBlockY } from "./players.ts";

function step(name: string, fn: () => void): void {
  try {
    fn();
  } catch (e) {
    // Una parte del rayo (la nube, a veces lejos) cayó en una zona sin cargar: no es una falla.
    if (!isUnloadedError(e)) logError(`rayo:${name}`, e);
  }
}
import { electrifyWater, isNaturalSurface, isWater, scorchGround } from "./terrain.ts";

export interface StrikeOptions {
  /** Rayo enorme (el del Núcleo al colocarlo, o un rayo gigante de la tormenta). */
  big?: boolean;
  /** Daño al terreno: rayo vanilla (fuego, solo en superficies naturales) y marcas en el suelo. */
  terrain: boolean;
  /** Lo recibe un pararrayos o el Núcleo: sin fuego, sin daño, solo chispas. */
  absorbed?: boolean;
  quality: Quality;
}

const SEGMENTS_BY_QUALITY: Readonly<Record<Quality, number>> = { baja: 48, normal: 120, alta: 180, maxima: 240 };

function vars(values: Record<string, number>): MolangVariableMap {
  const m = new MolangVariableMap();
  for (const [k, v] of Object.entries(values)) m.setFloat(`variable.${k}`, v);
  return m;
}

/**
 * Destello del impacto. Es lo primero que se crea porque también comprueba que el lugar esté
 * cargado y simulándose: si no, el rayo se cancela (devuelve false).
 */
function impactFlash(dim: Dimension, ground: Vector3, big: boolean): boolean {
  try {
    dim.spawnParticle(PARTICLES.destello, { x: ground.x, y: ground.y + 0.8, z: ground.z }, vars({ size: big ? 7 : 3.2 }));
    return true;
  } catch {
    return false;
  }
}

/** Chispas, brasas, humo, onda y sonido en el punto de impacto. */
export function impactEffects(dim: Dimension, ground: Vector3, big: boolean, quality: Quality): void {
  const mul = QUALITY_MULTIPLIER[quality];
  const up = { x: ground.x, y: ground.y + 0.15, z: ground.z };
  dim.spawnParticle(PARTICLES.onda, up, vars({ size: big ? 10 : 4.5 }));
  dim.spawnParticle(PARTICLES.chispas, up, vars({ count: Math.round((big ? 70 : 32) * mul), power: big ? 1.7 : 1 }));
  dim.spawnParticle(PARTICLES.arco, { x: ground.x, y: ground.y + 0.6, z: ground.z }, vars({ count: Math.round((big ? 14 : 6) * mul), radius: big ? 2.5 : 1.3 }));
  if (quality !== "baja" || big) {
    dim.spawnParticle(PARTICLES.brasas, up, vars({ count: Math.round((big ? 30 : 14) * mul) }));
    dim.spawnParticle(PARTICLES.humo, up, vars({ wx: range(mathRng, -0.4, 0.4), wz: range(mathRng, -0.4, 0.4) }));
  }
  dim.playSound(SOUNDS.chispa, ground, { volume: big ? 1.5 : 1, pitch: range(mathRng, 0.8, 1.15) });
}

/** Segundos que arde quien recibe el rayo. */
const STRIKE_FIRE_SECONDS = 4;

/**
 * Daño del rayo (STRIKE_DAMAGE y fuego) a quien esté cerca y a cielo abierto: quien tiene techo
 * encima no lo recibe (p. ej. dentro de una casa). Va antes del rayo vanilla: así el golpe vanilla
 * (más débil) cae en la invulnerabilidad del jugador y no se suma.
 */
function zap(dim: Dimension, ground: Vector3, radius: number, amount: number): void {
  for (const e of dim.getEntities({ location: ground, maxDistance: radius, excludeTypes: IGNORED_ENTITIES, excludeFamilies: [OUR_FAMILY] })) {
    try {
      if (!e.isValid) continue;
      const head = e.getHeadLocation();
      const roof = topBlockY(dim, head.x, head.z);
      if (roof !== undefined && roof >= Math.floor(head.y)) continue;
      e.applyDamage(amount, { cause: EntityDamageCause.lightning });
      e.setOnFire(STRIKE_FIRE_SECONDS, true);
    } catch (err) {
      logError("rayo:daño", err);
    }
  }
}

/** ¿El lugar está cargado? (si no, el rayo no se puede dibujar ahí) */
function isLoaded(dim: Dimension, at: Vector3): boolean {
  try {
    return dim.getBlock({ x: Math.floor(at.x), y: Math.floor(at.y), z: Math.floor(at.z) }) !== undefined;
  } catch {
    return false;
  }
}

/**
 * Un rayo completo: primero el líder escalonado (tenue, bajando por partes durante LEADER_FRAMES
 * ticks) y luego la descarga: canal 3D con ramas, brillo en la nube, impacto, rayo vanilla (si el
 * terreno se puede dañar), marcas en el suelo, agua electrificada y la reacción de cada jugador.
 * `ground` es el punto donde termina el rayo (encima del bloque golpeado). Devuelve false si el
 * lugar no está cargado.
 */
export function performStrike(dim: Dimension, ground: Vector3, opts: StrikeOptions): boolean {
  const big = opts.big ?? false;
  if (!isLoaded(dim, ground)) return false;
  const top = dim.heightRange.max - 1;
  const start = {
    x: ground.x + range(mathRng, -12, 12),
    y: Math.min(top, ground.y + (big ? 100 : range(mathRng, 55, 80))),
    z: ground.z + range(mathRng, -12, 12),
  };
  const segments = generateBolt(start, ground, mathRng, {
    generations: opts.quality === "baja" ? 4 : big ? 6 : 5,
    branchChance: big ? 0.45 : 0.35,
    maxSegments: SEGMENTS_BY_QUALITY[opts.quality] * (big ? 1.5 : 1),
  });
  const frames = leaderFrames(
    segments.map((s) => Math.max(s.a.y, s.b.y)),
    start.y,
    ground.y,
    LEADER_FRAMES,
  );
  frames.forEach((indices, f) => {
    const draw = (): void => drawLeader(dim, indices.map((i) => segments[i]!), (LEADER_FRAMES - f) / 20 + 0.05);
    if (f === 0) step("líder", draw);
    else system.runTimeout(guard("rayo:líder", draw), f);
  });
  system.runTimeout(guard("rayo:descarga", () => returnStroke(dim, ground, start, segments, opts)), LEADER_FRAMES);
  return true;
}

/**
 * Lo que deja el rayo en el suelo: marca quemada que se enfría y se borra en unos segundos,
 * terrones que saltan y vapor. Sobre el agua solo vapor (más).
 */
function groundMarks(dim: Dimension, ground: Vector3, big: boolean, quality: Quality, wet: boolean): void {
  const mul = QUALITY_MULTIPLIER[quality];
  const up = { x: ground.x, y: ground.y + 0.1, z: ground.z };
  const drift = { wx: range(mathRng, -0.5, 0.5), wz: range(mathRng, -0.5, 0.5) };
  dim.spawnParticle(PARTICLES.vapor, up, vars({ count: Math.round((wet ? 16 : big ? 12 : 7) * Math.min(mul, 1.6)), ...drift }));
  if (wet) return;
  dim.spawnParticle(PARTICLES.marca, ground, vars({ size: big ? 2.6 : 1.3, life: big ? 10 : 6 }));
  dim.spawnParticle(PARTICLES.terrones, up, vars({ count: Math.round((big ? 26 : 12) * mul), radius: big ? 1.2 : 0.5, power: big ? 1.4 : 1 }));
}

/** La descarga brillante, cuando el líder ya tocó el suelo. */
function returnStroke(dim: Dimension, ground: Vector3, start: Vector3, segments: readonly BoltSegment[], opts: StrikeOptions): void {
  const big = opts.big ?? false;
  if (!impactFlash(dim, ground, big)) return;
  // Cada re-descarga trae su destello en el suelo y en la nube (la pantalla no: se quedaría blanca).
  const restrike = (): void => {
    step("re-descarga", () => {
      impactFlash(dim, ground, big);
      dim.spawnParticle(PARTICLES.nubeBrillo, start, vars({ ox: 0, oy: 0, oz: 0, size: big ? 24 : 14 }));
    });
  };
  step("dibujo", () => drawFlickeringBolt(dim, segments, big ? "gigante" : "suelo", opts.quality, restrike));
  step("nube", () => dim.spawnParticle(PARTICLES.nubeBrillo, start, vars({ ox: 0, oy: 0, oz: 0, size: big ? 30 : 18 })));
  step("impacto", () => impactEffects(dim, ground, big, opts.quality));

  const struck = { x: ground.x, y: ground.y - 1, z: ground.z };
  if (!opts.absorbed) {
    step("daño", () => zap(dim, ground, big ? STRIKE_RADIUS * 2 : STRIKE_RADIUS, STRIKE_DAMAGE));
    // El rayo vanilla (fuego, creepers cargados) solo en la naturaleza: las construcciones no se queman.
    if (opts.terrain && isNaturalSurface(dim, struck)) {
      step("vanilla", () => dim.spawnEntity("minecraft:lightning_bolt", ground));
      step("terreno", () => scorchGround(dim, struck));
    }
    let wet = false;
    step("agua", () => {
      wet = isWater(dim, struck) || isWater(dim, ground);
      if (wet) electrifyWater(dim, ground, opts.quality);
    });
    step("suelo", () => groundMarks(dim, ground, big, opts.quality, wet));
  }
  step("jugadores", () => strikeFeedbackAll(dim, ground, big));
}
