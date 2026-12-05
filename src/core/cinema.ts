import type { Vec3 } from "./tornado.ts";

/**
 * Un punto de la toma: a dónde va la cámara, a dónde mira y cuántos segundos tarda en llegar
 * (`ease` 0 = corte: la cámara salta ahí de golpe).
 */
export interface ShotKey {
  /** Ticks desde que empieza la toma. */
  readonly at: number;
  readonly location: Vec3;
  readonly facing: Vec3;
  readonly ease: number;
}

export interface Shot {
  readonly keys: readonly ShotKey[];
  /** Tick en que se devuelve la cámara normal. */
  readonly endAt: number;
}

export interface Viewer {
  readonly eye: Vec3;
  /** Dirección de la mirada (unitaria). */
  readonly look: Vec3;
}

/** Más allá de esta distancia no hay toma (bloques). */
export const SHOT_RANGE = 100;
/** La toma del Núcleo es para el jugador en creativo más cercano dentro de esta distancia. */
export const CORE_SHOT_RANGE = 12;

/** Solo en creativo, con el ajuste encendido y a la vista. */
export function wantsShot(gameMode: string, distance: number, enabled: boolean): boolean {
  return enabled && gameMode.toLowerCase() === "creative" && distance <= SHOT_RANGE;
}

export function orbitPoint(center: Vec3, radius: number, height: number, angleDeg: number): Vec3 {
  const a = (angleDeg * Math.PI) / 180;
  return { x: center.x + Math.cos(a) * radius, y: center.y + height, z: center.z + Math.sin(a) * radius };
}

function angleTo(from: Vec3, to: Vec3): number {
  return (Math.atan2(to.z - from.z, to.x - from.x) * 180) / Math.PI;
}

function up(p: Vec3, h: number): Vec3 {
  return { x: p.x, y: p.y + h, z: p.z };
}

/** Regreso a los ojos del jugador mirando hacia donde miraba. */
function backToViewer(at: number, viewer: Viewer, ease: number): ShotKey {
  const f = viewer.look;
  return { at, location: viewer.eye, facing: { x: viewer.eye.x + f.x * 10, y: viewer.eye.y + f.y * 10, z: viewer.eye.z + f.z * 10 }, ease };
}

function finish(keys: ShotKey[]): Shot {
  const last = keys[keys.length - 1]!;
  return { keys, endAt: last.at + Math.ceil(last.ease * 20) + 2 };
}

/** La cámara nunca queda a menos de esto sobre el suelo (bloques). */
export const CAMERA_CLEARANCE = 2;

/**
 * Sube las llaves que quedarían dentro del terreno (cerros, árboles): cada una queda al menos
 * `clearance` bloques sobre el suelo de su columna. `floorAt` da la altura de la cara de arriba del
 * bloque más alto (undefined si no se sabe). La última llave, los ojos del jugador, no se toca.
 */
export function aboveTerrain(shot: Shot, floorAt: (x: number, z: number) => number | undefined, clearance = CAMERA_CLEARANCE): Shot {
  const last = shot.keys.length - 1;
  return {
    keys: shot.keys.map((k, i) => {
      if (i === last) return k;
      const floor = floorAt(k.location.x, k.location.z);
      if (floor === undefined || k.location.y >= floor + clearance) return k;
      return { ...k, location: { ...k.location, y: floor + clearance } };
    }),
    endAt: shot.endAt,
  };
}

/** Toma del Núcleo cargándose: gira alrededor del bloque, se abre para el rayo gigante y regresa. */
export function coreShot(target: Vec3, viewer: Viewer): Shot {
  const side = angleTo(target, viewer.eye);
  return finish([
    { at: 0, location: orbitPoint(target, 7, 2.5, side + 30), facing: up(target, 0.5), ease: 0.8 },
    { at: 16, location: orbitPoint(target, 9, 4, side + 130), facing: up(target, 3), ease: 2.6 },
    { at: 70, location: orbitPoint(target, 14, 7, side + 150), facing: up(target, 8), ease: 1 },
    backToViewer(100, viewer, 1),
  ]);
}
