import { MolangVariableMap, system, type Dimension, type Entity, type Player, type Vector3 } from "@minecraft/server";
import {
  SHADOW,
  blinkOffset,
  chaseSpeed,
  nextLunge,
  scarePosition,
  shadowDebrisVelocity,
  shadowRipChance,
  shadowSampleOffset,
  shadowSamples,
  shouldBlink,
  stepToward,
  type ShadowKind,
} from "../core/blackout.ts";
import { generateBolt } from "../core/bolt.ts";
import { MAX_EMITTER_DISTANCE } from "../core/clouds.ts";
import { chance, int, mathRng, range } from "../core/random.ts";
import { QUALITY_MULTIPLIER, type Quality, type Settings } from "../core/settings.ts";
import { classifyBlock, type Vec3 } from "../core/tornado.ts";
import { drawFlickeringBolt } from "./boltRender.ts";
import { ENTITIES, ENTITY_PROPS, PARTICLES, SOUNDS } from "./constants.ts";
import { launchDebris, shatterAt } from "./debris.ts";
import { playThunder, shake, soundAnchor } from "./feedback.ts";
import { guard, isUnloadedError, logError } from "./log.ts";
import { distance, shelterOf, topBlockY } from "./players.ts";
import { impactEffects } from "./strike.ts";

/**
 * La criatura del Apagón: una entidad sin IA que el script mueve en línea recta hacia su víctima,
 * atravesando y rompiendo todo. Vive solo en memoria: si se recarga el mundo, se borra al cargar.
 */

export interface Shadow {
  readonly entity: Entity;
  readonly id: string;
  readonly dim: Dimension;
  readonly kind: ShadowKind;
  /** Sus pies (lo lleva el script; no se lee del juego). */
  pos: Vector3;
  /** Hacia dónde avanzó la última vez: rompe lo que tiene enfrente. */
  forward: Vec3;
  /** El arranque de golpe de ahora dura hasta este tick... */
  lungeUntil: number;
  /** ...y el siguiente empieza en este. */
  nextLunge: number;
  lastBlink: number | undefined;
  lastRipSound: number;
  /** Tick del siguiente relámpago seco. */
  nextBolt: number;
  /** Bloques que ha roto (para el comando de estado). */
  broken: number;
  /** Ya empezó el susto (el grito suena una sola vez). */
  scaring: boolean;
}

// Medidas del modelo (tools/gen_entities.py), en bloques con escala 1 (16 unidades = 1 bloque). Es un dibujo
// plano en su eje que gira hacia la cámara; tools/check_packs.py revisa que estas medidas cuadren con él.
/** Altura de los ojos sobre los pies, y cuánto van sus destellos enfrente del dibujo (del lado de quien mira). */
const EYES_HEIGHT = 70 / 16;
const EYES_FORWARD = 2 / 16;
/** La cara del susto: su centro va a esta altura y en el eje (el dibujo está en el eje). */
const SCARE_FACE_HEIGHT = 63 / 16;
const SCARE_FACE_FORWARD = 0;
/** En el susto, hasta qué tanto (seno del ángulo) sigue la cara a la mirada hacia arriba o abajo. */
const SCARE_MAX_TILT = 0.5;
/** Centro de lo que rompe, sobre sus pies (la parte de abajo del cuerpo). */
const BREAK_HEIGHT = 1.6;
/** El crujido de lo que rompe suena como mucho cada medio segundo. */
const RIP_SOUND_EVERY = 10;
/** Segmentos de un relámpago seco según la calidad. */
const BOLT_SEGMENTS: Readonly<Record<Quality, number>> = { baja: 40, normal: 90, alta: 130, maxima: 170 };
/** Humo de sus estallidos: negro, o negro rojizo la enojada. */
const SMOKE: Readonly<Record<ShadowKind, { r: number; g: number; b: number }>> = {
  normal: { r: 0.05, g: 0.05, b: 0.07 },
  enojado: { r: 0.13, g: 0.02, b: 0.02 },
};
/** Color de sus ojos (también el de los ojos lejanos y falsos). */
export const EYE_COLOR: Readonly<Record<ShadowKind, { r: number; g: number; b: number }>> = {
  normal: { r: 0.75, g: 0.88, b: 1 },
  enojado: { r: 1, g: 0.16, b: 0.08 },
};
/** Rojo sangre del grito del susto (nunca blanco ni azul pegado a la cámara). */
const SCREAM_COLOR = { r: 0.6, g: 0.04, b: 0.02 };

const shadows = new Set<string>();

export function isTrackedShadow(id: string): boolean {
  return shadows.has(id);
}

function removeQuietly(entity: Entity): void {
  try {
    if (entity.isValid) entity.remove();
  } catch {
    // Ya no estaba (chunk descargado): se borra al volver a cargar.
  }
}

function vars(values: Record<string, number>): MolangVariableMap {
  const m = new MolangVariableMap();
  for (const [k, v] of Object.entries(values)) m.setFloat(`variable.${k}`, v);
  return m;
}

/** Grados de giro (yaw) para mirar de `from` hacia `to`: 0 = sur (+Z), 90 = oeste (-X). */
function yawToward(from: Vector3, to: Vector3): number {
  return (Math.atan2(-(to.x - from.x), to.z - from.z) * 180) / Math.PI;
}

/**
 * La pone en `at` mirando hacia `face` (su cara va al frente del modelo). Si el juego ya la descargó, solo
 * se guarda dónde va: el Apagón ve que `entity.isValid` es false y la vuelve a crear.
 */
function place(s: Shadow, at: Vector3, face: Vector3): void {
  s.pos = at;
  try {
    s.entity.teleport(at, { rotation: { x: 0, y: yawToward(at, face) } });
  } catch (e) {
    if (!isUnloadedError(e) && s.entity.isValid) logError("apagón:mover", e);
  }
}

/** Una nube de humo que revienta (a media altura del cuerpo, o a `height` bloques de sus pies). */
function burst(s: Shadow, size: number, count: number, at: Vector3 = s.pos, height = 2.2): void {
  const scale = SHADOW[s.kind].scale;
  const c = SMOKE[s.kind];
  try {
    s.dim.spawnParticle(PARTICLES.apagonRafaga, { x: at.x, y: at.y + height * scale, z: at.z }, vars({ size: size * scale, count, ...c }));
  } catch {
    // Zona sin cargar.
  }
}

/** Rayas que salen disparadas (el grito). */
function streaks(dim: Dimension, at: Vector3, color: { r: number; g: number; b: number }): void {
  try {
    dim.spawnParticle(PARTICLES.apagonGrito, at, vars(color));
  } catch {
    // Zona sin cargar.
  }
}

/** Aparece en `at` en una nube de humo. undefined si no se pudo (lugar sin cargar). */
export function spawnShadow(dim: Dimension, at: Vector3, kind: ShadowKind): Shadow | undefined {
  let entity: Entity;
  try {
    entity = dim.spawnEntity(ENTITIES.apagon, at);
  } catch (e) {
    if (!isUnloadedError(e)) logError("apagón:nace", e);
    return undefined;
  }
  try {
    entity.setProperty(ENTITY_PROPS.enojado, kind === "enojado");
    entity.setProperty(ENTITY_PROPS.susto, false);
  } catch (e) {
    logError("apagón:propiedades", e);
    removeQuietly(entity);
    return undefined;
  }
  const now = system.currentTick;
  const s: Shadow = {
    entity,
    id: entity.id,
    dim,
    kind,
    pos: { x: at.x, y: at.y, z: at.z },
    forward: { x: 0, y: 0, z: 1 },
    lungeUntil: 0,
    nextLunge: nextLunge(now, kind, mathRng),
    lastBlink: undefined,
    lastRipSound: 0,
    nextBolt: now + int(mathRng, 40, 100),
    broken: 0,
    scaring: false,
  };
  shadows.add(s.id);
  burst(s, 1.8, 30);
  return s;
}

/** Dónde están sus ojos vistos desde `viewer` (van un poco enfrente del eje, del lado que mira). */
export function eyesOf(s: Shadow, viewer: Vector3): Vector3 {
  const scale = SHADOW[s.kind].scale;
  const dx = viewer.x - s.pos.x;
  const dz = viewer.z - s.pos.z;
  const d = Math.hypot(dx, dz) || 1;
  const ahead = EYES_FORWARD * scale;
  return { x: s.pos.x + (dx / d) * ahead, y: s.pos.y + EYES_HEIGHT * scale, z: s.pos.z + (dz / d) * ahead };
}

/** El arranque de golpe: estática y una nube que revienta. */
function lungeFx(s: Shadow): void {
  burst(s, 1.3, 16);
  try {
    for (const p of s.dim.getPlayers({ location: s.pos, maxDistance: 70 })) {
      p.playSound(SOUNDS.apagonEstatica, { location: soundAnchor(p, s.pos), volume: 1, pitch: range(mathRng, 0.8, 1.1) });
    }
  } catch {
    // Zona sin cargar.
  }
}

/**
 * Avanza en línea recta hacia `target` (atraviesa todo) a la velocidad que le toca, con arranques de
 * golpe cada pocos segundos, y mira hacia allá. Devuelve a qué distancia quedó.
 */
export function moveShadow(s: Shadow, target: Vector3, now: number, chaseTick: number): number {
  if (now >= s.nextLunge) {
    s.lungeUntil = now + SHADOW[s.kind].lungeTicks;
    s.nextLunge = nextLunge(s.lungeUntil, s.kind, mathRng);
    lungeFx(s);
  }
  const step = chaseSpeed(s.kind, distance(s.pos, target), now < s.lungeUntil, chaseTick);
  const next = stepToward(s.pos, target, step);
  const dx = next.x - s.pos.x;
  const dy = next.y - s.pos.y;
  const dz = next.z - s.pos.z;
  const len = Math.hypot(dx, dy, dz);
  if (len > 1e-6) s.forward = { x: dx / len, y: dy / len, z: dz / len };
  place(s, next, target);
  return distance(next, target);
}

/**
 * Rompe lo que toca en su camino (túneles en cerros y casas): casi todo, también piedra y metal, pero
 * nunca lo intocable ni lo que guarda cosas, y respeta el ajuste de destrucción. Algunos bloques salen
 * volando.
 */
export function ripAround(s: Shadow, forward: Vec3, settings: Settings, players: readonly Player[]): void {
  const mode = settings.destruccionTornado;
  if (mode === "nada") return;
  const params = SHADOW[s.kind];
  const r = params.breakRadius;
  const center = { x: s.pos.x, y: s.pos.y + BREAK_HEIGHT * params.scale, z: s.pos.z };
  const fl = Math.hypot(forward.x, forward.y, forward.z) || 1;
  const shift = { x: (forward.x / fl) * r * 0.5, y: (forward.y / fl) * r * 0.5, z: (forward.z / fl) * r * 0.5 };
  let debrisLeft = params.debrisPerTick;
  let shattered = false;
  let ripped = false;
  const samples = shadowSamples(settings.calidad, s.kind);
  for (let i = 0; i < samples; i++) {
    const o = shadowSampleOffset(r, forward, mathRng);
    const pos = { x: Math.floor(center.x + o.x), y: Math.floor(center.y + o.y), z: Math.floor(center.z + o.z) };
    try {
      const block = s.dim.getBlock(pos);
      if (!block || block.isAir) continue;
      const typeId = block.typeId;
      const cat = classifyBlock(typeId);
      if (cat === "intocable") continue;
      const radial = Math.hypot(o.x - shift.x, o.y - shift.y, o.z - shift.z) / r;
      if (!chance(mathRng, shadowRipChance(cat, mode, radial))) continue;
      // Nunca un bloque que guarde cosas, aunque no esté en la lista.
      if (block.getComponent("minecraft:inventory")) continue;
      const permutation = block.permutation;
      // La planta de encima se va con él (así no suelta semillas ni flores).
      const above = block.above();
      if (above && classifyBlock(above.typeId) === "planta") above.setType("minecraft:air");
      block.setType("minecraft:air");
      ripped = true;
      s.broken++;
      const mid = { x: pos.x + 0.5, y: pos.y + 0.5, z: pos.z + 0.5 };
      const rel = { x: mid.x - center.x, y: mid.y - center.y, z: mid.z - center.z };
      if (debrisLeft > 0 && launchDebris(s.dim, mid, { typeId, cat, permutation }, shadowDebrisVelocity(rel, forward, mathRng), settings.calidad)) {
        debrisLeft--;
      } else if (!shattered && players.some((p) => Math.hypot(p.location.x - mid.x, p.location.z - mid.z) <= MAX_EMITTER_DISTANCE)) {
        shatterAt(s.dim, mid, cat);
        shattered = true;
      }
    } catch (e) {
      // Un bloque en el borde del mundo o de un chunk que se descarga: se salta esa muestra.
      if (!isUnloadedError(e)) logError("apagón:romper", e);
    }
  }
  const now = system.currentTick;
  if (ripped && now - s.lastRipSound >= RIP_SOUND_EVERY) {
    s.lastRipSound = now;
    try {
      s.dim.playSound(SOUNDS.escombro, center, { volume: 1.3, pitch: range(mathRng, 0.5, 0.8) });
    } catch {
      // Zona sin cargar.
    }
  }
}

/** Relámpago seco a 5-14 bloques de ella: solo se ve y se oye (sin fuego, sin daño y sin destello en la pantalla). */
function dryLightning(s: Shadow, players: readonly Player[], quality: Quality): void {
  const a = range(mathRng, 0, Math.PI * 2);
  const r = range(mathRng, 5, 14);
  const x = s.pos.x + Math.cos(a) * r;
  const z = s.pos.z + Math.sin(a) * r;
  const top = topBlockY(s.dim, x, z);
  if (top === undefined) return;
  const ground = { x: Math.floor(x) + 0.5, y: top + 1, z: Math.floor(z) + 0.5 };
  const start = {
    x: ground.x + range(mathRng, -8, 8),
    y: Math.min(s.dim.heightRange.max - 1, ground.y + range(mathRng, 30, 45)),
    z: ground.z + range(mathRng, -8, 8),
  };
  const segments = generateBolt(start, ground, mathRng, {
    generations: quality === "baja" ? 4 : 5,
    branchChance: 0.4,
    maxSegments: BOLT_SEGMENTS[quality],
  });
  try {
    impactEffects(s.dim, ground, false, quality);
  } catch {
    // Zona sin cargar.
  }
  const now = system.currentTick;
  for (const p of players) {
    const d = distance(p.location, ground);
    if (d > 160) continue;
    try {
      // Cada quien lo ve desde un emisor cercano (así se ve aunque esté lejos).
      drawFlickeringBolt(p, segments, "suelo", quality, undefined, { near: p.location });
      playThunder(p, ground, { close: d < 50, muffled: shelterOf(p, now).shelter.underground });
    } catch {
      // Un jugador que se acaba de ir.
    }
  }
}

/** Lo que deja a su paso (llamar cada pocos ticks): humo pegado al suelo y, cada tanto, un relámpago seco. */
export function shadowGroundFx(s: Shadow, players: readonly Player[], quality: Quality): void {
  burst(s, 0.9, Math.round(5 * Math.min(QUALITY_MULTIPLIER[quality], 1.6)), s.pos, 0.5);
  const now = system.currentTick;
  if (now < s.nextBolt) return;
  s.nextBolt = now + (s.kind === "enojado" ? int(mathRng, 40, 100) : int(mathRng, 60, 140));
  dryLightning(s, players, quality);
}

/** Puntos donde puede reaparecer, del más lejano (el que pide el diseño) al más cercano. */
const BLINK_REACH = [1, 0.6, 0.4];

/**
 * Si la víctima se alejó demasiado: desaparece con estática y reaparece a ~50 bloques de ella (detrás
 * o enfrente). Devuelve true si lo hizo.
 */
export function blinkShadow(s: Shadow, victim: Player, now: number): boolean {
  if (!shouldBlink(distance(s.pos, victim.location), now, s.lastBlink)) return false;
  const v = victim.getVelocity();
  const view = victim.getViewDirection();
  const heading = Math.hypot(v.x, v.z) > 0.05 ? { x: v.x, z: v.z } : { x: view.x, z: view.z };
  const off = blinkOffset(heading, mathRng);
  const underground = shelterOf(victim, now).shelter.underground;
  for (const k of BLINK_REACH) {
    const x = victim.location.x + off.x * k;
    const z = victim.location.z + off.z * k;
    const top = underground ? undefined : topBlockY(s.dim, x, z);
    const at = { x, y: top === undefined ? victim.location.y : top + 1, z };
    try {
      if (!s.dim.getBlock({ x: Math.floor(x), y: Math.floor(at.y), z: Math.floor(z) })) continue;
      const from = s.pos;
      place(s, at, victim.getHeadLocation());
      s.lastBlink = now;
      for (const spot of [from, at]) {
        burst(s, 2, 34, spot);
        for (const p of s.dim.getPlayers({ location: spot, maxDistance: 80 })) {
          p.playSound(SOUNDS.apagonEstatica, { location: soundAnchor(p, spot), volume: 1.2, pitch: range(mathRng, 0.7, 0.95) });
        }
      }
      return true;
    } catch (e) {
      if (!isUnloadedError(e)) logError("apagón:reaparece", e);
    }
  }
  return false;
}

/**
 * El susto: la pone pegada a la cara de la víctima (su cara a SCARE_DISTANCE de sus ojos, donde está
 * mirando) con la sonrisa. Llamar cada tick mientras dura: la primera vez grita y la pantalla tiembla.
 */
export function scareWith(s: Shadow, victim: Player): void {
  const scale = SHADOW[s.kind].scale;
  const head = victim.getHeadLocation();
  const view = victim.getViewDirection();
  // Mirando muy arriba o muy abajo, la cara (un plano parado) no se va al cielo ni al suelo.
  const vy = Math.max(-SCARE_MAX_TILT, Math.min(SCARE_MAX_TILT, view.y));
  const flat = Math.hypot(view.x, view.z);
  const h = flat < 1e-3 ? { x: 0, z: 1 } : { x: view.x / flat, z: view.z / flat };
  const k = Math.sqrt(1 - vy * vy);
  const dir = { x: h.x * k, y: vy, z: h.z * k };
  // Su cara va enfrente de su eje: el eje se corre así de más lejos para que la cara quede a SCARE_DISTANCE.
  const ahead = SCARE_FACE_FORWARD * scale;
  const eye = { x: head.x + h.x * ahead, y: head.y, z: head.z + h.z * ahead };
  place(s, scarePosition(eye, dir, SCARE_FACE_HEIGHT * scale), head);
  if (s.scaring) return;
  s.scaring = true;
  try {
    s.entity.setProperty(ENTITY_PROPS.susto, true);
  } catch (e) {
    if (!isUnloadedError(e)) logError("apagón:susto", e);
  }
  victim.playSound(SOUNDS.apagonGrito, { volume: 1 });
  shake(victim, 0.8, 0.8);
  const face = { x: head.x + dir.x * 1.6, y: head.y + dir.y * 1.6, z: head.z + dir.z * 1.6 };
  streaks(s.dim, face, SCREAM_COLOR);
  try {
    // Los demás oyen el grito más bajito.
    for (const p of s.dim.getPlayers({ location: head, maxDistance: 40 })) {
      if (p.id !== victim.id) p.playSound(SOUNDS.apagonGrito, { volume: 0.45 });
    }
  } catch {
    // Zona sin cargar.
  }
}

/** Al aguantar los 2 minutos: grita y se deshace en humo (la nube sigue reventando un momento). */
export function dissolveShadow(s: Shadow): void {
  const scale = SHADOW[s.kind].scale;
  const at = s.pos;
  const dim = s.dim;
  const eyes = { x: at.x, y: at.y + EYES_HEIGHT * scale, z: at.z };
  try {
    for (const p of dim.getPlayers()) {
      if (distance(p.location, at) > 200) continue;
      p.playSound(SOUNDS.apagonDesvanece, { location: soundAnchor(p, eyes), volume: 1.4 });
    }
  } catch {
    // Zona sin cargar.
  }
  burst(s, 2.8, 60);
  streaks(dim, eyes, EYE_COLOR[s.kind]);
  removeShadow(s);
  for (const delay of [5, 11]) {
    system.runTimeout(
      guard("apagón:humo", () => burst(s, 2.2 + delay / 10, 36, at, 1.4 + delay / 8)),
      delay,
    );
  }
}

export function removeShadow(s: Shadow): void {
  shadows.delete(s.id);
  removeQuietly(s.entity);
}
