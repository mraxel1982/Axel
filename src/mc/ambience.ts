import { MolangVariableMap, system, type Player, type Vector3 } from "@minecraft/server";
import { generateBolt, type BoltSegment } from "../core/bolt.ts";
import { cloudBaseY, windSpeed } from "../core/clouds.ts";
import { puddleLift, puddlesPerSecond, rainMix, wetness } from "../core/environment.ts";
import type { IntensityProfile } from "../core/intensity.ts";
import { revealTicks, spiderEndpoints } from "../core/lightningFx.ts";
import { GRASS_COLOR, isGrassPlant, LEAF_SAMPLE_RADIUS, leafColor, leafColumns, leafCount } from "../core/leaves.ts";
import type { PhaseInfo } from "../core/phases.ts";
import { int, mathRng, range } from "../core/random.ts";
import { QUALITY_MULTIPLIER, type Quality } from "../core/settings.ts";
import { loopPeriodTicks, loopVolumes, type LoopSound } from "../core/soundscape.ts";
import { drawBolt } from "./boltRender.ts";
import { PARTICLES, SOUNDS } from "./constants.ts";
import { playThunder, skyFlashFor } from "./feedback.ts";
import { guard } from "./log.ts";
import { distance, shelterOf, topBlockY } from "./players.ts";
import { cloudGlow } from "./sky.ts";

/** Viento: cambia de dirección poco a poco durante la tormenta. */
export interface Wind {
  angle: number;
  /** 0..~1.25 */
  speed: number;
}

export function updateWind(wind: Wind, profile: IntensityProfile, info: PhaseInfo): void {
  wind.angle += range(mathRng, -0.06, 0.06);
  wind.speed = windSpeed(profile, info);
}

export function windVector(wind: Wind): { wx: number; wz: number } {
  return { wx: Math.cos(wind.angle) * wind.speed, wz: Math.sin(wind.angle) * wind.speed };
}

function vars(values: Record<string, number>): MolangVariableMap {
  const m = new MolangVariableMap();
  for (const [k, v] of Object.entries(values)) m.setFloat(`variable.${k}`, v);
  return m;
}

/**
 * De dónde sale una ráfaga de lluvia o granizo para un jugador: arriba de su cabeza o de su techo
 * (así choca con el techo y no cae dentro de la casa), corrida contra el viento para que lo
 * inclinado le caiga encima y hacia donde camina.
 */
export function burstOrigin(player: Player, now: number, wind: Wind, slant: number): Vector3 {
  const { topY } = shelterOf(player, now);
  const head = player.getHeadLocation();
  const vel = player.getVelocity();
  const { wx, wz } = windVector(wind);
  const y = Math.min(player.dimension.heightRange.max - 1, Math.max(head.y + 11, (topY ?? -Infinity) + 1.5));
  return { x: head.x - wx * slant * 11 + vel.x * 10, y, z: head.z - wz * slant * 11 + vel.z * 10 };
}

/** Llovizna fina y aguacero en diagonal alrededor de un jugador (solo él los ve). Llamar cada 2 ticks. */
export function rainAround(player: Player, now: number, info: PhaseInfo, wind: Wind, quality: Quality): void {
  if (shelterOf(player, now).shelter.underground) return;
  const mix = rainMix(info.rain, QUALITY_MULTIPLIER[quality]);
  if (mix.drizzle <= 0 && mix.rain <= 0) return;
  const slant = 0.35;
  const at = burstOrigin(player, now, wind, slant);
  const { wx, wz } = windVector(wind);
  if (mix.rain > 0) player.spawnParticle(PARTICLES.lluvia, at, vars({ count: mix.rain, radius: 11, wx: wx * slant, wz: wz * slant }));
  if (mix.drizzle > 0) player.spawnParticle(PARTICLES.llovizna, at, vars({ count: mix.drizzle, radius: 12, wx, wz }));
}

/** Basura (hojas secas, polvo) que vuela con las ráfagas en plena tormenta. Llamar cada 10 ticks. */
export function debrisAround(player: Player, now: number, info: PhaseInfo, wind: Wind, quality: Quality): void {
  if (info.phase !== "tormenta" || wind.speed < 0.5) return;
  if (shelterOf(player, now).shelter.underground) return;
  const count = Math.round(5 * wind.speed * QUALITY_MULTIPLIER[quality]);
  if (count <= 0) return;
  const { wx, wz } = windVector(wind);
  const p = player.location;
  player.spawnParticle(PARTICLES.viento, { x: p.x - wx * 8, y: p.y + 2, z: p.z - wz * 8 }, vars({ count, wx, wz }));
}

/** Gotas de huracán por ráfaga (cada 2 ticks) con la furia al máximo y calidad normal. */
const FURY_PER_BURST = 26;
/** Cortinas de huracán por tick con la furia al máximo y calidad normal (una cada ~1.5 s). */
const SHEETS_PER_TICK = 1 / 30;
/** Bocanadas de rocío por cada medio segundo con la furia al máximo y calidad normal. */
const MIST_PER_BURST = 10;

/**
 * Lluvia de huracán encima de la normal: gotas largas y muy inclinadas, cortinas de lluvia que
 * cruzan con el viento y rocío pegado al suelo. Las gotas salen arriba del techo (no caen adentro);
 * las cortinas y el rocío solo a cielo abierto (atravesarían la casa). Llamar cada 2 ticks.
 */
export function furyAround(player: Player, now: number, fury: number, wind: Wind, quality: Quality): void {
  if (fury < 0.02) return;
  const { shelter } = shelterOf(player, now);
  if (shelter.underground) return;
  const q = QUALITY_MULTIPLIER[quality];
  const slant = 0.9;
  const { wx, wz } = windVector(wind);
  const count = Math.round(fury * FURY_PER_BURST * q);
  if (count > 0) {
    const at = burstOrigin(player, now, wind, slant);
    player.spawnParticle(PARTICLES.lluviaFuria, at, vars({ count, radius: 13, wx: wx * slant, wz: wz * slant }));
  }
  if (shelter.sheltered) return;
  const ux = Math.cos(wind.angle);
  const uz = Math.sin(wind.angle);
  const feet = player.location;
  if (mathRng.next() < fury * q * 2 * SHEETS_PER_TICK) {
    // Nace contra el viento, a un lado o al otro, y pasa por encima del jugador.
    const back = range(mathRng, 22, 30);
    const side = range(mathRng, -18, 18);
    const at = { x: feet.x - ux * back - uz * side, y: feet.y + range(mathRng, 4, 7), z: feet.z - uz * back + ux * side };
    const sheet = { count: 1, spread: 2, size: range(mathRng, 7, 10), alpha: 0.3 + 0.25 * fury, life: 4, wx: ux, wz: uz, ws: 14 };
    player.spawnParticle(PARTICLES.rafagaLluvia, at, vars(sheet));
  }
  if (now % 10 === 0) {
    const mist = Math.round(fury * MIST_PER_BURST * q);
    if (mist > 0) {
      const at = { x: feet.x - ux * 6, y: feet.y + 0.5, z: feet.z - uz * 6 };
      const ws = 4 + 6 * Math.min(1, wind.speed);
      player.spawnParticle(PARTICLES.rocio, at, vars({ count: mist, spread: 14, alpha: 0.18 + 0.14 * fury, wx: ux, wz: uz, ws }));
    }
  }
}

interface PlayerAmbience {
  /** Qué tanto hay árboles alrededor (0..1, suavizado). */
  leaves: number;
  /** Próximo tick en que se repite cada bucle de sonido. */
  next: Partial<Record<LoopSound, number>>;
  /** Próximo crujido de la casa (0 = no está bajo techo con viento fuerte). */
  nextCreak: number;
  /** Charcos acumulados (fracción) por crear. */
  puddleAcc: number;
}

const ambience = new Map<string, PlayerAmbience>();

function stateOf(id: string): PlayerAmbience {
  let s = ambience.get(id);
  if (!s) {
    s = { leaves: 0, next: {}, nextCreak: 0, puddleAcc: 0 };
    ambience.set(id, s);
  }
  return s;
}

export function forgetAmbience(id: string): void {
  ambience.delete(id);
}

/**
 * Hojas que se desprenden de las copas cercanas (con el color de cada árbol) y briznas de pasto.
 * También mide qué tanto hay árboles alrededor, para el sonido del follaje. Llamar cada 10 ticks.
 */
export function leavesAround(player: Player, now: number, wind: Wind, quality: Quality): void {
  const s = stateOf(player.id);
  if (shelterOf(player, now).shelter.underground) {
    s.leaves = 0;
    return;
  }
  const q = QUALITY_MULTIPLIER[quality];
  const columns = leafColumns(q);
  const count = leafCount(wind.speed, q);
  const dir = { wx: Math.cos(wind.angle), wz: Math.sin(wind.angle) };
  const dim = player.dimension;
  const p = player.location;
  let found = 0;
  for (let i = 0; i < columns; i++) {
    const x = Math.floor(p.x + range(mathRng, -LEAF_SAMPLE_RADIUS, LEAF_SAMPLE_RADIUS));
    const z = Math.floor(p.z + range(mathRng, -LEAF_SAMPLE_RADIUS, LEAF_SAMPLE_RADIUS));
    try {
      const top = dim.getTopmostBlock({ x, z });
      if (!top || !top.isValid) continue;
      const color = leafColor(top.typeId);
      const y = top.location.y;
      if (color) {
        found++;
        if (count > 0) {
          const [r, g, b] = color;
          player.spawnParticle(PARTICLES.hoja, { x: x + 0.5, y: y + 0.3, z: z + 0.5 }, vars({ r, g, b, ...dir, power: wind.speed, count }));
        }
      } else if (count > 0 && isGrassPlant(top.typeId)) {
        const [r, g, b] = GRASS_COLOR;
        player.spawnParticle(PARTICLES.pasto, { x: x + 0.5, y: y + 0.4, z: z + 0.5 }, vars({ r, g, b, ...dir, power: wind.speed, count }));
      }
    } catch {
      // Columna sin cargar: se ignora.
    }
  }
  s.leaves = s.leaves * 0.7 + (found / columns) * 0.3;
}

const LOOP_IDS: Readonly<Record<LoopSound, string>> = {
  llovizna: SOUNDS.llovizna,
  lluvia: SOUNDS.lluvia,
  lluviaTecho: SOUNDS.lluviaTecho,
  granizo: SOUNDS.granizo,
  granizoTecho: SOUNDS.granizoTecho,
  hojas: SOUNDS.hojas,
  aullido: SOUNDS.aullido,
  lluviaFuria: SOUNDS.lluviaFuria,
  vientoHuracan: SOUNDS.vientoHuracan,
  tornadoCerca: SOUNDS.tornadoCerca,
};

/**
 * Sonidos en bucle de cada jugador (lluvia afuera o en el techo, llovizna, granizo, follaje, aullido
 * del viento): cada archivo entra y sale con fundido y se repite encimado. Llamar cada 5 ticks.
 */
export function ambientLoops(player: Player, now: number, info: PhaseInfo, wind: Wind, hail: number, fury = 0, tornadoNear = 0): void {
  const s = stateOf(player.id);
  const shelter = shelterOf(player, now).shelter;
  const volumes = loopVolumes({ rain: info.rain, wind: wind.speed, hail, leaves: s.leaves, shelter, fury, tornadoNear });
  for (const name of Object.keys(volumes) as LoopSound[]) {
    const volume = volumes[name];
    if (volume < 0.02) {
      s.next[name] = 0;
      continue;
    }
    if (now < (s.next[name] ?? 0)) continue;
    player.playSound(LOOP_IDS[name], { volume, pitch: range(mathRng, 0.97, 1.03) });
    s.next[name] = now + loopPeriodTicks(name);
  }
}

/** Radio (bloques) alrededor del jugador donde salen charcos. */
const PUDDLE_RADIUS = 12;

/**
 * Charcos con ondas sobre el suelo alrededor del jugador (solo él los ve): duran 20-30 s y salen
 * más conforme el suelo se moja. Llamar cada 10 ticks.
 */
export function puddlesAround(player: Player, now: number, info: PhaseInfo, quality: Quality): void {
  const s = stateOf(player.id);
  if (shelterOf(player, now).shelter.underground) return;
  s.puddleAcc += puddlesPerSecond(wetness(info), QUALITY_MULTIPLIER[quality]) / 2;
  const dim = player.dimension;
  const p = player.location;
  for (let i = 0; i < 3 && s.puddleAcc >= 1; i++) {
    s.puddleAcc -= 1;
    const x = Math.floor(p.x + range(mathRng, -PUDDLE_RADIUS, PUDDLE_RADIUS));
    const z = Math.floor(p.z + range(mathRng, -PUDDLE_RADIUS, PUDDLE_RADIUS));
    try {
      const top = dim.getTopmostBlock({ x, z });
      if (!top || !top.isValid) continue;
      const lift = puddleLift(top.typeId);
      if (lift === undefined) continue;
      const at = { x: x + 0.5 + range(mathRng, -0.25, 0.25), y: top.location.y + lift, z: z + 0.5 + range(mathRng, -0.25, 0.25) };
      const size = { radius: range(mathRng, 0.6, 1.6), life: range(mathRng, 20, 30) };
      player.spawnParticle(PARTICLES.charco, at, vars(size));
      player.spawnParticle(PARTICLES.charcoOnda, at, vars({ ...size, rate: 2 + 4 * Math.min(1, info.rain) }));
    } catch {
      // Columna sin cargar: se ignora.
    }
  }
  if (s.puddleAcc > 3) s.puddleAcc = 0;
}

/** Viento a partir del cual cruje la casa. */
const CREAK_WIND = 0.8;

/**
 * Bajo techo con viento fuerte la casa cruje: cada 6-15 s, desde algún lado a 4 bloques del
 * jugador (sonido 3D). Llamar cada 10 ticks.
 */
export function creakAround(player: Player, now: number, wind: Wind): void {
  const s = stateOf(player.id);
  const { shelter } = shelterOf(player, now);
  if (wind.speed < CREAK_WIND || !shelter.sheltered || shelter.underground) {
    s.nextCreak = 0;
    return;
  }
  if (s.nextCreak === 0) {
    s.nextCreak = now + int(mathRng, 60, 200);
    return;
  }
  if (now < s.nextCreak) return;
  s.nextCreak = now + int(mathRng, 120, 300);
  const head = player.getHeadLocation();
  const a = range(mathRng, 0, Math.PI * 2);
  const location = { x: head.x + Math.cos(a) * 4, y: head.y + range(mathRng, 0.5, 2), z: head.z + Math.sin(a) * 4 };
  player.playSound(SOUNDS.crujido, { location, volume: range(mathRng, 0.6, 1) * Math.min(1, wind.speed), pitch: range(mathRng, 0.8, 1.1) });
}

/** Ráfaga de viento (sonido). Llamar cada ~5 s. */
export function windGust(player: Player, now: number, wind: Wind): void {
  if (wind.speed < 0.3) return;
  const underground = shelterOf(player, now).shelter.underground;
  player.playSound(SOUNDS.viento, {
    volume: Math.min(1, 0.2 + wind.speed * 0.45) * (underground ? 0.25 : 1),
    pitch: range(mathRng, 0.85, 1.1),
  });
}

/** Relámpago entre las nubes, lejos del jugador, con su brillo y su trueno retrasado (solo él lo ve). */
export function cloudFlash(player: Player, now: number, quality: Quality, distant: boolean): void {
  const underground = shelterOf(player, now).shelter.underground;
  const head = player.getHeadLocation();
  const angle = range(mathRng, 0, Math.PI * 2);
  // No muy lejos: más allá los chunks pueden no estar cargados y la partícula no se crea.
  const dist = distant ? range(mathRng, 38, 56) : range(mathRng, 20, 44);
  const center = {
    x: head.x + Math.cos(angle) * dist,
    y: Math.min(player.dimension.heightRange.max - 2, Math.max(head.y + 35, 120) + range(mathRng, 0, 25)),
    z: head.z + Math.sin(angle) * dist,
  };
  if (!underground) {
    const dir = range(mathRng, 0, Math.PI * 2);
    const half = range(mathRng, 10, 22);
    const a = { x: center.x - Math.cos(dir) * half, y: center.y + range(mathRng, -3, 3), z: center.z - Math.sin(dir) * half };
    const b = { x: center.x + Math.cos(dir) * half, y: center.y + range(mathRng, -6, 2), z: center.z + Math.sin(dir) * half };
    const segments = generateBolt(a, b, mathRng, {
      generations: quality === "baja" ? 3 : 4,
      displacement: 0.18,
      branchChance: 0.3,
      maxSegments: quality === "baja" ? 16 : 48,
    });
    drawBolt(player, segments, "nube", quality);
    cloudGlow(player, center, range(mathRng, 14, 26));
  }
  playThunder(player, center, { close: false, muffled: underground, boost: 0.8 });
}

/** Segmentos de un rayo araña según la calidad. */
const SPIDER_SEGMENTS: Readonly<Record<Quality, number>> = { baja: 48, normal: 110, alta: 150, maxima: 200 };

/**
 * Rayo araña: un rayo horizontal larguísimo (60-140 bloques) que se va dibujando por partes bajo
 * las nubes en ~0.5-0.8 s, con brillo en la nube, destello y su trueno (solo él lo ve).
 */
export function spiderBolt(player: Player, now: number, quality: Quality): void {
  const underground = shelterOf(player, now).shelter.underground;
  const head = player.getHeadLocation();
  const dim = player.dimension;
  const ground = topBlockY(dim, head.x, head.z) ?? Math.floor(head.y);
  const off = range(mathRng, 0, 36);
  const oa = range(mathRng, 0, Math.PI * 2);
  const center = {
    x: head.x + Math.cos(oa) * off,
    y: Math.min(dim.heightRange.max - 2, Math.max(head.y + 25, cloudBaseY(ground, dim.heightRange.max) - range(mathRng, 2, 8))),
    z: head.z + Math.sin(oa) * off,
  };
  if (!underground) {
    const [a, level] = spiderEndpoints(center, range(mathRng, 0, Math.PI * 2), range(mathRng, 60, 140));
    // Un poco ladeado: no todos van perfectamente parejos.
    const b = { ...level, y: level.y + range(mathRng, -6, 3) };
    const segments = generateBolt(a, b, mathRng, {
      generations: quality === "baja" ? 5 : 6,
      displacement: 0.14,
      branchChance: 0.55,
      branchLength: 0.32,
      maxSegments: SPIDER_SEGMENTS[quality],
    });
    const duration = int(mathRng, 10, 16);
    const ticks = revealTicks(segments, duration);
    const byTick = new Map<number, BoltSegment[]>();
    segments.forEach((seg, i) => {
      const t = ticks[i] ?? 0;
      const list = byTick.get(t);
      if (list) list.push(seg);
      else byTick.set(t, [seg]);
    });
    for (const [t, segs] of byTick) {
      // Todo lo dibujado sigue encendido hasta que el rayo termina de crecer, y se apaga junto.
      const draw = (): void => {
        if (player.isValid) drawBolt(player, segs, "nube", quality, 1, { near: player.location, life: (duration - t) / 20 + 0.3 });
      };
      if (t === 0) draw();
      else system.runTimeout(guard("rayo:araña", draw), t);
    }
    for (const f of [0, 0.5, 1]) {
      const at = { x: a.x + (b.x - a.x) * f, y: a.y + (b.y - a.y) * f + 4, z: a.z + (b.z - a.z) * f };
      const glow = (): void => {
        if (player.isValid) cloudGlow(player, at, range(mathRng, 16, 26));
      };
      system.runTimeout(guard("rayo:araña", glow), Math.max(1, Math.round(duration * f)));
    }
    const main = segments.filter((seg) => !seg.branch);
    system.runTimeout(
      guard("rayo:araña", () => {
        if (!player.isValid) return;
        skyFlashFor(player, distance(player.location, center));
        drawBolt(player, main, "nube", quality, 0.8, { near: player.location, life: 0.22 });
      }),
      duration + 2,
    );
  }
  playThunder(player, center, { close: false, muffled: underground, boost: 0.9 });
}
