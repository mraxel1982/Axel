import {
  Direction,
  MolangVariableMap,
  system,
  type Block,
  type BlockPermutation,
  type Dimension,
  type Entity,
  type ProjectileHitBlockAfterEvent,
  type ProjectileHitEntityAfterEvent,
  type Vector3,
} from "@minecraft/server";
import { mathRng, range } from "../core/random.ts";
import type { Quality } from "../core/settings.ts";
import { debrisBudget, debrisKind, debrisLands, debrisSize, shatterKind, type BlockCategory, type Vec3 } from "../core/tornado.ts";
import { ENTITIES, ENTITY_PROPS, PARTICLES, SOUNDS } from "./constants.ts";
import { isUnloadedError, logError } from "./log.ts";

/**
 * Escombros voladores: proyectiles con la textura del bloque arrancado que giran en el aire. Al caer,
 * algunos bloques simples se vuelven a colocar y el resto se rompe en pedacitos. Nunca sueltan objetos.
 */

/** De dónde salió un escombro. */
export interface DebrisSource {
  readonly typeId: string;
  readonly cat: BlockCategory;
  readonly permutation: BlockPermutation;
}

interface Flying extends DebrisSource {
  readonly entity: Entity;
  readonly born: number;
}

const flying = new Map<string, Flying>();
/** Escombros lanzados desde que cargó el mundo (para el comando de estado). */
let launched = 0;

/** El paquete de comportamiento los quita a los 10 s; si siguen aquí un poco después, se borran. */
const STALE_TICKS = 240;
const SHATTER_PIECES = 10;

export function debrisCount(): number {
  return flying.size;
}

export function launchedCount(): number {
  return launched;
}

export function isTrackedDebris(id: string): boolean {
  return flying.has(id);
}

/** Lanza un escombro; false si ya hay demasiados o no se pudo crear. */
export function launchDebris(dim: Dimension, at: Vector3, src: DebrisSource, velocity: Vec3, quality: Quality): boolean {
  if (flying.size >= debrisBudget(quality)) return false;
  let entity: Entity;
  try {
    entity = dim.spawnEntity(ENTITIES.escombro, at);
  } catch (e) {
    if (!isUnloadedError(e)) logError("escombro:nace", e);
    return false;
  }
  try {
    entity.setProperty(ENTITY_PROPS.tipo, debrisKind(src.typeId, src.cat));
    entity.setProperty(ENTITY_PROPS.tam, debrisSize(src.cat, mathRng));
    const projectile = entity.getComponent("minecraft:projectile");
    if (!projectile) throw new Error("el escombro no es proyectil");
    projectile.shoot(velocity);
  } catch (e) {
    logError("escombro:lanzar", e);
    removeQuietly(entity);
    return false;
  }
  flying.set(entity.id, { ...src, entity, born: system.currentTick });
  launched++;
  return true;
}

function removeQuietly(entity: Entity): void {
  try {
    if (entity.isValid) entity.remove();
  } catch {
    // Ya no estaba.
  }
}

/** Pedacitos y crujido donde se rompe algo. */
export function shatterAt(dim: Dimension, at: Vector3, cat: BlockCategory): void {
  try {
    const vars = new MolangVariableMap();
    vars.setFloat("variable.count", SHATTER_PIECES);
    vars.setFloat("variable.k", shatterKind(cat));
    dim.spawnParticle(PARTICLES.escombroChoque, at, vars);
    dim.playSound(SOUNDS.escombro, at, { volume: 0.9, pitch: range(mathRng, 0.8, 1.15) });
  } catch {
    // Zona sin cargar: no pasa nada.
  }
}

function neighbor(block: Block, face: Direction): Block | undefined {
  switch (face) {
    case Direction.Up:
      return block.above();
    case Direction.Down:
      return block.below();
    case Direction.North:
      return block.north();
    case Direction.South:
      return block.south();
    case Direction.East:
      return block.east();
    case Direction.West:
      return block.west();
    default:
      return undefined;
  }
}

/** Cayó en un bloque: a veces se queda como bloque (campo de escombros), si no se despedaza. */
export function onDebrisHitBlock(ev: ProjectileHitBlockAfterEvent): void {
  const d = flying.get(ev.projectile.id);
  if (!d) return;
  flying.delete(ev.projectile.id);
  removeQuietly(ev.projectile);
  if (debrisLands(d.typeId, d.cat, mathRng.next())) {
    const hit = ev.getBlockHit();
    const spot = neighbor(hit.block, hit.face);
    // Nunca encima de alguien (quedaría atrapado dentro del bloque).
    if (spot?.isValid && spot.isAir && ev.dimension.getEntities({ location: spot.center(), maxDistance: 1.2 }).length === 0) {
      spot.setPermutation(d.permutation);
      ev.dimension.playSound(SOUNDS.escombro, spot.center(), { volume: 1, pitch: range(mathRng, 0.6, 0.8) });
      return;
    }
  }
  shatterAt(ev.dimension, ev.location, d.cat);
}

/** Le pegó a alguien (el daño lo pone el proyectil): se despedaza. */
export function onDebrisHitEntity(ev: ProjectileHitEntityAfterEvent): void {
  const d = flying.get(ev.projectile.id);
  if (!d) return;
  flying.delete(ev.projectile.id);
  removeQuietly(ev.projectile);
  shatterAt(ev.dimension, ev.location, d.cat);
}

/** Cada segundo: olvida los que ya no existen y borra los que se quedaron atorados. */
export function sweepDebris(): void {
  const now = system.currentTick;
  for (const [id, d] of flying) {
    if (!d.entity.isValid) flying.delete(id);
    else if (now - d.born > STALE_TICKS) {
      removeQuietly(d.entity);
      flying.delete(id);
    }
  }
}

/** Al detener todo: se borran los escombros en el aire. */
export function clearDebris(): void {
  for (const d of flying.values()) removeQuietly(d.entity);
  flying.clear();
}
