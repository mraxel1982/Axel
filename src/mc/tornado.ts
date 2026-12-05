import { EntityDamageCause, MolangVariableMap, system, world, type Dimension, type Entity, type Player, type Vector3 } from "@minecraft/server";
import { outbreakShot, tornadoShot, wantsShot, type OutbreakDrop } from "../core/cinema.ts";
import { MAX_EMITTER_DISTANCE, splitForEmitter } from "../core/clouds.ts";
import { int, mathRng, range } from "../core/random.ts";
import { QUALITY_MULTIPLIER, type Settings } from "../core/settings.ts";
import {
  CORE_DAMAGE,
  CORE_DAMAGE_INTERVAL,
  DESCEND_TICKS,
  GROUND_CHECK_INTERVAL,
  LEASH,
  MAX_TORNADOES,
  PUSH_INTERVAL,
  ROAR_INTERVAL,
  canBePushed,
  classifyBlock,
  coreRadius,
  detailLevel,
  flingVelocity,
  inCore,
  isGroundSkippable,
  isStranded,
  launchVelocity,
  mobImpulse,
  newMotion,
  pickPrey,
  planWave,
  playerKnockback,
  roarVolume,
  rollActiveTicks,
  rollScale,
  sampleOffset,
  sampleOutcome,
  samplesPerTick,
  scourTo,
  shouldFling,
  smoothBaseY,
  stageCode,
  stepMotion,
  TOUCHDOWN_BURST,
  TREMOR_INTERVAL,
  impactVolume,
  LIFT_TICKS,
  nearRoar,
  nearbyStrikePoint,
  nearbyStrikeTicks,
  touchdownShake,
  tremorIntensity,
  tornadoStage,
  windForce,
  windReach,
  type Prey,
  type TornadoMotion,
  type TornadoStage,
  type VecXZ,
  type WaveDrop,
} from "../core/tornado.ts";
import {
  POWER_FLASH_VIEW,
  hurryPowerFlash,
  isBuildingBlock,
  nextPowerFlash,
  powerFlashBurst,
  powerFlashColor,
  powerFlashPoint,
  powerFlashVolume,
} from "../core/visuals.ts";
import { isFilming, playShot, viewerOf } from "./cinema.ts";
import { ENTITIES, ENTITY_PROPS, IGNORED_ENTITIES, OVERWORLD_ID, PARTICLES, SOUNDS } from "./constants.ts";
import { launchDebris, shatterAt } from "./debris.ts";
import { shake, soundAnchor } from "./feedback.ts";
import { guard, isUnloadedError, log, logError } from "./log.ts";
import { getSettings } from "./persist.ts";
import { findRod } from "./lightningRods.ts";
import { distance, isVulnerable, overworld, shelterOf, topBlockY } from "./players.ts";
import { performStrike } from "./strike.ts";

/**
 * Tornados: bajan de las nubes, serpentean alrededor de un jugador "ancla", jalan y levantan mobs y
 * jugadores (survival/aventura), arrancan bloques y avientan escombros, rugen, y al final suben de regreso.
 * Viven solo en memoria: si se recarga el mundo, los que queden se borran al cargar.
 */

/** Escombros que puede lanzar cada tornado por tick (fuera del toque). */
const DEBRIS_PER_TICK = 1;
/** Temblor del toque (s). */
const TOUCHDOWN_SHAKE_SECONDS = 1.2;
/** Hasta aquí se ve el impacto del toque (bloques). */
const IMPACT_VIEW = 140;
/** Cada temblor continuo dura un poco más que el intervalo, para que no se corte. */
const TREMOR_SECONDS = 1.1;
/** Cada cuántos ticks se recalcula qué tan cerca está el tornado de cada jugador (rugido que envuelve). */
const NEAR_EVERY = 5;
/** El crujido de lo que arranca suena como mucho cada medio segundo por tornado. */
const RIP_SOUND_EVERY = 10;
/** Hasta cuántos bloques hacia abajo se busca el suelo (árboles gigantes). */
const GROUND_SEARCH = 48;

interface Tornado {
  readonly entity: Entity;
  readonly id: string;
  readonly dim: Dimension;
  readonly scale: number;
  anchorId: string;
  motion: TornadoMotion;
  baseY: number;
  groundY: number;
  age: number;
  activeTicks: number;
  stage: TornadoStage;
  /** Jugador → tick del siguiente rugido. */
  readonly nextRoar: Map<string, number>;
  lastRipSound: number;
  /** Tick del siguiente rayo que cae cerca. */
  nextStrike: number;
  /** Probabilidad de que cada cambio de rumbo vaya hacia el jugador expuesto más cercano. */
  readonly chase: number;
  /** Jugadores que ya aventó en esta pasada (se olvida cuando salen de su alcance). */
  readonly flung: Set<string>;
  /** Tick de la siguiente ráfaga de destellos de transformador... */
  nextFlash: number;
  /** ...y los ticks de los destellos que faltan de la ráfaga en curso. */
  flashAt: number[];
}

const tornadoes = new Map<string, Tornado>();
/** Jugador → qué tanto lo envuelve el rugido del tornado más cercano (0..1). */
const nearLevels = new Map<string, number>();

/** Para el sonido de ambiente: 1 con un tornado encima, 0 sin ninguno a menos de 70 bloques. */
export function tornadoNearLevel(playerId: string): number {
  return nearLevels.get(playerId) ?? 0;
}
/** Tornados de una oleada que todavía no bajan: tarea programada → dónde van a bajar. */
const pending = new Map<number, VecXZ>();

/** Dónde andan (o van a bajar) los demás tornados, para no encimarse. */
function tornadoSpots(except?: Tornado): VecXZ[] {
  const spots: VecXZ[] = [...pending.values()];
  for (const t of tornadoes.values()) if (t !== except) spots.push(t.motion);
  return spots;
}

export function isTrackedTornado(id: string): boolean {
  return tornadoes.has(id);
}

/** Tornados en el suelo o bajando (los que ya suben no cuentan). */
export function activeTornadoes(): number {
  let n = 0;
  for (const t of tornadoes.values()) if (t.stage !== "subiendo") n++;
  return n;
}

export function tornadoCount(): number {
  return tornadoes.size + pending.size;
}

function removeQuietly(entity: Entity): void {
  try {
    if (entity.isValid) entity.remove();
  } catch {
    // Ya no estaba (chunk descargado): se borra al volver a cargar.
  }
}

/** Suelo bajo (x, z) ignorando árboles, plantas y construcciones ligeras; undefined si no está cargado. */
function groundAt(dim: Dimension, x: number, z: number): number | undefined {
  const top = topBlockY(dim, x, z);
  if (top === undefined) return undefined;
  const bx = Math.floor(x);
  const bz = Math.floor(z);
  const bottom = Math.max(dim.heightRange.min, top - GROUND_SEARCH);
  for (let y = top; y > bottom; y--) {
    const block = dim.getBlock({ x: bx, y, z: bz });
    if (!block) return undefined;
    if (!isGroundSkippable(block.typeId)) return y + 1;
  }
  return bottom + 1;
}

// ----------------------------------------------------------------------------- nacer

export interface SpawnOptions {
  /** Toma de cine de este tornado para los jugadores en creativo (el que se baja a mano; las oleadas llevan la del brote). */
  readonly shot: boolean;
  /** Qué tanto persigue al jugador (`IntensityProfile.tornadoChase`); 0 si no se da. */
  readonly chase?: number;
}

/** Baja un tornado en (x, z) alrededor de `anchor`. false si no se pudo (lugar sin cargar, demasiados...). */
export function spawnTornado(dim: Dimension, at: VecXZ, anchor: Player, opts: SpawnOptions): boolean {
  if (dim.id !== OVERWORLD_ID || tornadoes.size >= MAX_TORNADOES) return false;
  const ground = groundAt(dim, at.x, at.z);
  if (ground === undefined) return false;
  const settings = getSettings();
  let entity: Entity;
  try {
    entity = dim.spawnEntity(ENTITIES.tornado, { x: at.x, y: ground, z: at.z });
  } catch (e) {
    if (!isUnloadedError(e)) logError("tornado:nace", e);
    return false;
  }
  const scale = rollScale(mathRng);
  try {
    entity.setProperty(ENTITY_PROPS.fase, 0);
    entity.setProperty(ENTITY_PROPS.escala, scale);
    entity.setProperty(ENTITY_PROPS.semilla, int(mathRng, 0, 999));
    entity.setProperty(ENTITY_PROPS.detalle, detailLevel(settings.calidad));
  } catch (e) {
    logError("tornado:propiedades", e);
    removeQuietly(entity);
    return false;
  }
  const t: Tornado = {
    entity,
    id: entity.id,
    dim,
    scale,
    anchorId: anchor.id,
    motion: newMotion(at, anchor.location, mathRng),
    baseY: ground,
    groundY: ground,
    age: 0,
    activeTicks: rollActiveTicks(mathRng),
    stage: "bajando",
    nextRoar: new Map(),
    lastRipSound: 0,
    nextStrike: system.currentTick + nearbyStrikeTicks(mathRng),
    nextFlash: nextPowerFlash(system.currentTick + DESCEND_TICKS, mathRng),
    flashAt: [],
    chase: opts.chase ?? 0,
    flung: new Set(),
  };
  tornadoes.set(t.id, t);
  log(`tornado en ${Math.round(at.x)} ${ground} ${Math.round(at.z)} (escala ${scale.toFixed(2)})`);
  if (opts.shot) startShots(t, settings);
  return true;
}

/** Toma abierta del embudo bajando, para quien esté en creativo y a la vista. */
function startShots(t: Tornado, settings: Settings): void {
  const target = { x: t.motion.x, y: t.baseY, z: t.motion.z };
  for (const p of t.dim.getPlayers()) {
    if (!wantsShot(p.getGameMode(), distance(p.location, target), settings.tomasDeCine)) continue;
    playShot(p, tornadoShot(target, viewerOf(p)));
  }
}

function anyOverworldPlayer(): Player | undefined {
  return overworld().getPlayers()[0];
}

/**
 * Toma del brote para quien esté en creativo y a la vista: un corte a cada tornado que va a tocar el
 * suelo. Solo entran los que de verdad pueden bajar (lugar cargado y lugar libre entre los MAX_TORNADOES).
 */
function startOutbreakShots(dim: Dimension, plan: readonly WaveDrop[], room: number, settings: Settings, avoid: readonly VecXZ[]): void {
  if (!settings.tomasDeCine) return;
  const drops: OutbreakDrop[] = [];
  for (const { delay, point } of plan.slice(0, Math.max(0, room))) {
    const y = groundAt(dim, point.x, point.z);
    if (y !== undefined) drops.push({ touchAt: delay + DESCEND_TICKS, target: { x: point.x, y, z: point.z } });
  }
  if (drops.length === 0) return;
  for (const p of dim.getPlayers()) {
    const nearest = Math.min(...drops.map((d) => distance(p.location, d.target)));
    if (!wantsShot(p.getGameMode(), nearest, settings.tomasDeCine)) continue;
    playShot(p, outbreakShot(drops, viewerOf(p), avoid));
  }
}

/**
 * Oleada (brote): los tornados bajan uno tras otro, cada 0.6-1.8 s, del lado de donde viene la
 * tormenta, alrededor de `anchor`. Quien esté en creativo ve la toma del brote con un corte a cada uno.
 */
export function startWave(anchor: Player, count: number, windAngle: number, chase = 0): void {
  const dim = overworld();
  const down = tornadoSpots();
  const plan = planWave(anchor.location, count, windAngle, mathRng, down);
  const room = MAX_TORNADOES - tornadoes.size - pending.size;
  const anchorId = anchor.id;
  for (const { delay, point } of plan) {
    const land = (): void => {
      const who = world.getEntity(anchorId);
      const a = who?.isValid && who.dimension.id === OVERWORLD_ID ? (who as Player) : anyOverworldPlayer();
      if (a) spawnTornado(dim, point, a, { shot: false, chase });
    };
    if (delay <= 0) {
      land();
      continue;
    }
    const run = system.runTimeout(
      guard("tornado:oleada", () => {
        pending.delete(run);
        land();
      }),
      delay,
    );
    pending.set(run, point);
  }
  startOutbreakShots(dim, plan, room, getSettings(), down);
}

// ----------------------------------------------------------------------------- subir y quitar

/** Que suba ya (si está bajando, sube en cuanto toque el suelo). */
function lift(t: Tornado): void {
  t.activeTicks = Math.max(0, Math.min(t.activeTicks, t.age - DESCEND_TICKS));
}

/** Al terminar o detener la tormenta: los que faltaban ya no bajan y los demás suben. */
export function liftAll(): void {
  for (const run of pending.keys()) system.clearRun(run);
  pending.clear();
  for (const t of tornadoes.values()) lift(t);
}

function drop(t: Tornado): void {
  tornadoes.delete(t.id);
  removeQuietly(t.entity);
}

/** Borra todo de golpe (por ejemplo, al recargar los scripts). */
export function removeAllTornadoes(): void {
  for (const run of pending.keys()) system.clearRun(run);
  pending.clear();
  for (const t of [...tornadoes.values()]) drop(t);
}

// ----------------------------------------------------------------------------- cada tick

/** Correr cada tick. */
export function tickTornadoes(): void {
  if (tornadoes.size === 0) {
    nearLevels.clear();
    return;
  }
  const now = system.currentTick;
  const settings = getSettings();
  const players = overworld().getPlayers();
  for (const t of [...tornadoes.values()]) {
    try {
      tickOne(t, now, settings, players);
    } catch (e) {
      // Se fue a una zona sin cargar o desapareció: se quita sin repetir el error cada tick.
      if (!isUnloadedError(e)) logError("tornado:tick", e);
      drop(t);
    }
  }
  if (now % NEAR_EVERY === 0) updateNear(players);
  if (now % TREMOR_INTERVAL === 0) tremors(players, now);
}

function baseOf(t: Tornado): Vector3 {
  return { x: t.motion.x, y: t.baseY, z: t.motion.z };
}

/** Qué tanto "está" el tornado: crece al bajar, completo en el suelo y se apaga mientras se hace cuerda. */
function presence(t: Tornado): number {
  if (t.stage === "bajando") return Math.min(1, t.age / DESCEND_TICKS);
  if (t.stage === "activo") return 1;
  return Math.max(0, 1 - (t.age - DESCEND_TICKS - t.activeTicks) / LIFT_TICKS);
}

function updateNear(players: readonly Player[]): void {
  nearLevels.clear();
  for (const p of players) {
    let level = 0;
    for (const t of tornadoes.values()) level = Math.max(level, nearRoar(distance(p.location, baseOf(t))) * presence(t));
    if (level > 0) nearLevels.set(p.id, level);
  }
}

/** Cerca de un tornado en el suelo, el suelo tiembla sin parar (se renueva cada segundo; bajo tierra, a la mitad). */
function tremors(players: readonly Player[], now: number): void {
  for (const p of players) {
    if (isFilming(p.id)) continue;
    let d = Infinity;
    for (const t of tornadoes.values()) if (t.stage === "activo") d = Math.min(d, distance(p.location, baseOf(t)));
    if (d === Infinity) continue;
    const level = tremorIntensity(d, shelterOf(p, now).shelter.underground);
    if (level > 0) shake(p, level, TREMOR_SECONDS);
  }
}

/** La tormenta que alimenta al tornado descarga a su alrededor: un rayo a 12-40 bloques (o al pararrayos). */
function nearbyStrike(t: Tornado, base: Vector3, settings: Settings): void {
  const pt = nearbyStrikePoint(base, mathRng);
  const y = topBlockY(t.dim, pt.x, pt.z);
  if (y === undefined) return;
  const ground = { x: Math.floor(pt.x), y, z: Math.floor(pt.z) };
  const rod = findRod(t.dim, ground);
  if (rod) performStrike(t.dim, { x: rod.x + 0.5, y: rod.y + 1, z: rod.z + 0.5 }, { terrain: false, absorbed: true, quality: settings.calidad });
  else performStrike(t.dim, { x: ground.x + 0.5, y: ground.y + 1, z: ground.z + 0.5 }, { terrain: settings.danoTerreno, quality: settings.calidad });
}

function anchorOf(t: Tornado, players: readonly Player[]): Player | undefined {
  const current = players.find((p) => p.id === t.anchorId);
  if (current) return current;
  // El ancla se fue (salió, murió en otra dimensión...): el jugador más cercano, si hay alguno a la mano.
  let best: Player | undefined;
  let bestD = LEASH * 2;
  for (const p of players) {
    const d = Math.hypot(p.location.x - t.motion.x, p.location.z - t.motion.z);
    if (d < bestD) {
      best = p;
      bestD = d;
    }
  }
  if (best) t.anchorId = best.id;
  return best;
}

function tickOne(t: Tornado, now: number, settings: Settings, players: readonly Player[]): void {
  if (!t.entity.isValid) {
    tornadoes.delete(t.id);
    return;
  }
  t.age++;
  const stage = tornadoStage(t.age, t.activeTicks);
  if (stage === "fin") {
    drop(t);
    return;
  }
  if (stage !== t.stage) {
    t.stage = stage;
    t.entity.setProperty(ENTITY_PROPS.fase, stageCode(stage));
  }

  move(t, now, players);
  const base = { x: t.motion.x, y: t.baseY, z: t.motion.z };

  if (t.age === DESCEND_TICKS) touchdown(t, base, now, settings, players);
  if (stage === "activo") {
    destroy(t, base, now, settings, players, samplesPerTick(settings.calidad), DEBRIS_PER_TICK);
    if (now % PUSH_INTERVAL === 0) push(t, base, now, players);
    if (now >= t.nextStrike) {
      t.nextStrike = now + nearbyStrikeTicks(mathRng);
      nearbyStrike(t, base, settings);
    }
    if (now >= t.nextFlash) {
      t.nextFlash = nextPowerFlash(now, mathRng);
      t.flashAt = powerFlashBurst(mathRng).map((dt) => now + dt);
    }
    while (t.flashAt.length > 0 && t.flashAt[0]! <= now) {
      t.flashAt.shift();
      powerFlash(t, base, settings, players);
    }
  }
  if (stage !== "subiendo") roar(t, base, now, players);
}

/** El jugador expuesto (survival o aventura, a cielo abierto) más cercano, con su velocidad. */
function preyFor(t: Tornado, now: number, players: readonly Player[]): Prey | undefined {
  const candidates = [];
  for (const p of players) {
    try {
      const exposed = canBePushed(p.getGameMode()) && !shelterOf(p, now).shelter.sheltered;
      if (!exposed) continue;
      const v = p.getVelocity();
      candidates.push({ x: p.location.x, z: p.location.z, vx: v.x, vz: v.z, exposed });
    } catch (e) {
      if (!isUnloadedError(e)) logError("tornado:presa", e);
    }
  }
  return pickPrey(t.motion, candidates);
}

function move(t: Tornado, now: number, players: readonly Player[]): void {
  const anchor = anchorOf(t, players);
  if (!anchor) {
    lift(t);
    return;
  }
  const prey = t.chase > 0 ? preyFor(t, now, players) : undefined;
  const next = stepMotion(t.motion, anchor.location, mathRng, prey, t.chase, tornadoSpots(t));
  if (isStranded(next, anchor.location)) lift(t);
  // No se mete a chunks sin cargar: se queda donde está y sube.
  if (!t.dim.getBlock({ x: next.x, y: t.baseY, z: next.z })) {
    lift(t);
    return;
  }
  t.motion = next;
  if (now % GROUND_CHECK_INTERVAL === 0) {
    const g = groundAt(t.dim, next.x, next.z);
    if (g !== undefined) t.groundY = g;
  }
  t.baseY = smoothBaseY(t.baseY, t.groundY);
  t.entity.teleport({ x: next.x, y: t.baseY, z: next.z });
}

// ----------------------------------------------------------------------------- efectos

/**
 * Partícula que ve solo `player`: si el punto está lejos, el emisor queda cerca de él y el efecto se
 * corre el resto (variables ox, oz); si no, no se vería.
 */
function spawnFor(player: Player, effect: string, at: Vector3, values: Record<string, number>): void {
  const p = player.location;
  const split = splitForEmitter(at.x - p.x, at.z - p.z);
  const vars = new MolangVariableMap();
  for (const [k, v] of Object.entries(values)) vars.setFloat(`variable.${k}`, v);
  vars.setFloat("variable.ox", split.ox);
  vars.setFloat("variable.oy", 0);
  vars.setFloat("variable.oz", split.oz);
  try {
    player.spawnParticle(effect, { x: p.x + split.ex, y: at.y, z: p.z + split.ez }, vars);
  } catch {
    // Zona sin cargar.
  }
}

/** Lo que se ve al pegar: destello, dos ondas de polvo, terrones, grietas y la columna que sube. */
function impactEffects(t: Tornado, settings: Settings): [string, Record<string, number>][] {
  const mul = QUALITY_MULTIPLIER[settings.calidad];
  const s = t.scale;
  return [
    [PARTICLES.destelloPolvo, { size: 7 * s }],
    // Una onda veloz a ras del suelo y otra más lenta que sube.
    [PARTICLES.ondaPolvo, { count: Math.round(70 * mul), power: 1, rise: 0.5, size: 1.1 * s, life: 1.3 }],
    [PARTICLES.ondaPolvo, { count: Math.round(45 * mul), power: 0.55, rise: 6, size: 1.7 * s, life: 2 }],
    [PARTICLES.terrones, { count: Math.round(40 * mul), radius: 2.2 * s, power: 1.9, mix: 1 }],
    [PARTICLES.grietas, { count: Math.round(7 * Math.min(mul, 1.5)), radius: 3 * s, size: 2.4 * s, life: 10 }],
    [PARTICLES.columnaPolvo, { count: Math.round(36 * mul), size: s }],
  ];
}

/**
 * El toque: el impacto para cada jugador a la vista (también lejos), el golpe grave hasta 160 bloques
 * desde el lado del tornado, el temblor según la distancia (a la mitad bajo tierra; quien está en una
 * toma de cine ya tiembla con la toma) y el arranque de golpe.
 */
function touchdown(t: Tornado, base: Vector3, now: number, settings: Settings, players: readonly Player[]): void {
  const fx = impactEffects(t, settings);
  for (const p of players) {
    const d = distance(p.location, base);
    if (d <= IMPACT_VIEW) for (const [effect, values] of fx) spawnFor(p, effect, base, values);
    const volume = impactVolume(d);
    if (volume > 0) p.playSound(SOUNDS.tornadoToque, { location: soundAnchor(p, base), volume, pitch: range(mathRng, 0.9, 1.05) });
    if (isFilming(p.id)) continue;
    const strength = touchdownShake(d, shelterOf(p, now).shelter.underground);
    if (strength > 0) shake(p, strength, TOUCHDOWN_SHAKE_SECONDS);
  }
  destroy(t, base, now, settings, players, samplesPerTick(settings.calidad) * TOUCHDOWN_BURST, TOUCHDOWN_BURST);
}

/**
 * Un "transformador" que revienta junto a la base: resplandor azul-verde que parpadea, la luz en el
 * suelo, chispas (de cerca) y el chasquido eléctrico. Se ve y se oye hasta 160 bloques.
 */
function powerFlash(t: Tornado, base: Vector3, settings: Settings, players: readonly Player[]): void {
  powerFlashAround(base, t.scale, settings, players);
}

function powerFlashAround(base: Vector3, scale: number, settings: Settings, players: readonly Player[]): void {
  const at = powerFlashPoint(base, scale, mathRng);
  const { r, g, b } = powerFlashColor(mathRng);
  const floor = { x: at.x, y: base.y + 0.15, z: at.z };
  const sparks = Math.round(18 * QUALITY_MULTIPLIER[settings.calidad]);
  for (const p of players) {
    const d = distance(p.location, at);
    if (d > POWER_FLASH_VIEW) continue;
    spawnFor(p, PARTICLES.transformador, at, { size: 6 + 5 * scale, r, g, b });
    spawnFor(p, PARTICLES.transformadorSuelo, floor, { size: 9 + 7 * scale, r, g, b });
    if (d <= MAX_EMITTER_DISTANCE + 20) spawnFor(p, PARTICLES.transformadorChispas, at, { count: sparks, r, g, b });
    p.playSound(SOUNDS.transformador, { location: soundAnchor(p, at), volume: powerFlashVolume(d), pitch: range(mathRng, 0.85, 1.15) });
  }
}

/**
 * Comando de prueba: una ráfaga de destellos ya en cada tornado en el suelo; si no hay ninguno, una
 * ráfaga en `fallback`. Devuelve en cuántos tornados.
 */
export function forcePowerFlashes(fallback: Vector3 | undefined): number {
  let n = 0;
  for (const t of tornadoes.values()) {
    if (t.stage !== "activo") continue;
    t.nextFlash = system.currentTick;
    n++;
  }
  if (n === 0 && fallback) {
    for (const dt of powerFlashBurst(mathRng)) {
      system.runTimeout(guard("tornado:destello", () => powerFlashAround(fallback, 1, getSettings(), overworld().getPlayers())), Math.max(1, dt));
    }
  }
  return n;
}

function roar(t: Tornado, base: Vector3, now: number, players: readonly Player[]): void {
  for (const p of players) {
    if ((t.nextRoar.get(p.id) ?? 0) > now) continue;
    t.nextRoar.set(p.id, now + ROAR_INTERVAL);
    const volume = roarVolume(distance(p.location, base));
    if (volume <= 0) continue;
    p.playSound(SOUNDS.tornadoRugido, { location: soundAnchor(p, base), volume, pitch: range(mathRng, 0.85, 1.05) });
  }
}

/**
 * Jala, hace girar y levanta; en el núcleo pega, y al que sube más de 18 bloques lo avienta hacia
 * afuera (una vez por pasada). Los de creativo/espectador y los que están bajo tierra, no.
 */
function push(t: Tornado, base: Vector3, now: number, players: readonly Player[]): void {
  const reach = windReach(t.scale);
  const hurt = now % CORE_DAMAGE_INTERVAL === 0;
  for (const p of players) {
    const rel = { x: p.location.x - base.x, y: p.location.y - base.y, z: p.location.z - base.z };
    const f = windForce(rel, t.scale);
    if (!f) {
      t.flung.delete(p.id);
      continue;
    }
    try {
      if (!canBePushed(p.getGameMode()) || shelterOf(p, now).shelter.underground) continue;
      if (shouldFling(rel, t.scale) && !t.flung.has(p.id)) {
        t.flung.add(p.id);
        const v = flingVelocity(rel, mathRng);
        p.applyKnockback({ x: v.x, z: v.z }, v.y);
      } else {
        const k = playerKnockback(f, rel.y);
        p.applyKnockback({ x: k.x, z: k.z }, k.y);
      }
      if (hurt && inCore(rel, t.scale) && isVulnerable(p)) p.applyDamage(CORE_DAMAGE, { cause: EntityDamageCause.fallingBlock });
    } catch (e) {
      // Un jugador que se acaba de ir o morir no detiene al tornado.
      if (!isUnloadedError(e)) logError("tornado:empujar", e);
    }
  }
  const mobs = t.dim.getEntities({
    location: { x: base.x, y: base.y + 8, z: base.z },
    maxDistance: reach + 10,
    excludeFamilies: ["inanimate"],
    excludeTypes: ["minecraft:player", ...IGNORED_ENTITIES],
  });
  for (const mob of mobs) {
    const l = mob.location;
    const rel = { x: l.x - base.x, y: l.y - base.y, z: l.z - base.z };
    const f = windForce(rel, t.scale);
    if (!f) continue;
    try {
      mob.applyImpulse(mobImpulse(f));
      if (hurt && inCore(rel, t.scale)) mob.applyDamage(CORE_DAMAGE, { cause: EntityDamageCause.fallingBlock });
    } catch {
      // Algunas entidades no se dejan empujar.
    }
  }
}

/** Muestrea el núcleo: arranca bloques (algunos salen volando), raspa el pasto. */
function destroy(
  t: Tornado,
  base: Vector3,
  now: number,
  settings: Settings,
  players: readonly Player[],
  samples: number,
  maxDebris: number,
): void {
  const mode = settings.destruccionTornado;
  if (mode === "nada") return;
  const r = coreRadius(t.scale);
  let debrisLeft = maxDebris;
  let shattered = false;
  let ripped = false;
  for (let i = 0; i < samples; i++) {
    const o = sampleOffset(t.scale, i, mathRng);
    const pos = { x: Math.floor(base.x + o.x), y: Math.floor(base.y) + o.y, z: Math.floor(base.z + o.z) };
    try {
      const block = t.dim.getBlock(pos);
      if (!block || block.isAir) continue;
      const typeId = block.typeId;
      const cat = classifyBlock(typeId);
      if (cat === "intocable") continue;
      const center = { x: pos.x + 0.5, y: pos.y + 0.5, z: pos.z + 0.5 };
      const radial = Math.hypot(center.x - base.x, center.z - base.z) / r;
      const outcome = sampleOutcome(typeId, cat, mode, radial, mathRng.next());
      if (outcome === "nada") continue;
      if (outcome === "raspar") {
        block.setType(scourTo(typeId)!);
        continue;
      }
      // Nunca un bloque que guarde cosas, aunque no esté en la lista.
      if (block.getComponent("minecraft:inventory")) continue;
      const permutation = block.permutation;
      // La planta de encima se va con él (así no suelta semillas ni flores).
      const above = block.above();
      if (above && classifyBlock(above.typeId) === "planta") above.setType("minecraft:air");
      block.setType("minecraft:air");
      ripped = true;
      if (isBuildingBlock(cat)) t.nextFlash = hurryPowerFlash(t.nextFlash, now, mathRng);
      const rel = { x: center.x - base.x, y: center.y - base.y, z: center.z - base.z };
      if (debrisLeft > 0 && launchDebris(t.dim, center, { typeId, cat, permutation }, launchVelocity(rel, t.scale, mathRng), settings.calidad)) {
        debrisLeft--;
      } else if (!shattered && players.some((p) => Math.hypot(p.location.x - center.x, p.location.z - center.z) <= MAX_EMITTER_DISTANCE)) {
        shatterAt(t.dim, center, cat);
        shattered = true;
      }
    } catch (e) {
      // Un bloque en el borde del mundo o de un chunk que se descarga: se salta esa muestra.
      if (!isUnloadedError(e)) logError("tornado:arrancar", e);
    }
  }
  if (ripped && now - t.lastRipSound >= RIP_SOUND_EVERY) {
    t.lastRipSound = now;
    t.dim.playSound(SOUNDS.escombro, { x: base.x, y: base.y + 1, z: base.z }, { volume: 1.2, pitch: range(mathRng, 0.6, 0.9) });
  }
}
