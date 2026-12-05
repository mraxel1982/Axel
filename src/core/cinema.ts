import type { Vec3, VecXZ } from "./tornado.ts";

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
  /**
   * Toque de un tornado: la cámara no se mueve; tiembla y se llena de polvo un instante.
   * `location` es donde está la cámara y `facing` el punto del toque.
   */
  readonly impact?: boolean;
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

/** Hasta dónde alcanza a ver la toma de un tornado (bloques). */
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

/** Toma abierta del tornado bajando: desde el lado del jugador, con un giro lento, y de regreso. */
export function tornadoShot(target: Vec3, viewer: Viewer): Shot {
  const side = angleTo(target, viewer.eye);
  return finish([
    { at: 0, location: orbitPoint(target, 30, 5, side - 20), facing: up(target, 20), ease: 1 },
    { at: 20, location: orbitPoint(target, 26, 3, side + 15), facing: up(target, 14), ease: 4 },
    backToViewer(100, viewer, 1.2),
  ]);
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

/** Un tornado del brote: cuándo toca el suelo (ticks desde que empieza la toma) y dónde. */
export interface OutbreakDrop {
  readonly touchAt: number;
  readonly target: Vec3;
}

/** El corte a cada tornado llega tantos ticks antes de que toque el suelo (se ve bajar el embudo). */
const CUT_LEAD = 18;
/** Un toque a menos de esto (ticks) del toque del corte anterior no lleva corte propio. */
const MIN_CUT_SPACING = 24;
const MAX_CUTS = 5;
/** El corte abre a esta distancia del embudo y la cámara se acerca hasta la otra justo al tocar (bloques). */
const CUT_RADIUS = 34;
const PUSH_RADIUS = 27;
const CUT_HEIGHT = 4;
/** Grados a un lado de la línea tornado-jugador (alterna de lado en cada corte). */
const CUT_SWING = 28;
const PUSH_SWING = 12;
/** La cámara mira el embudo a esta altura (desde abajo, hacia arriba). */
const FUNNEL_LOOK = 14;
const PUSH_LOOK = 18;
/**
 * Sacudida del toque, un tick cada una y cada vez menor: cuánto se mueve la cámara (bloques) y cuánto
 * se corre el punto al que mira (así se nota aunque el embudo esté lejos).
 */
const JOLTS: readonly { readonly move: number; readonly look: number }[] = [
  { move: 0.5, look: 1.8 },
  { move: -0.36, look: -1.3 },
  { move: 0.22, look: 0.8 },
  { move: -0.1, look: -0.35 },
];
const JOLT_EASE = 0.05;
/** Después de la sacudida la cámara se aleja un poco y mira el embudo entero hasta el siguiente corte. */
const DRIFT_RADIUS = 30;
const DRIFT_HEIGHT = 5.5;
const DRIFT_SWING = 4;
const DRIFT_LOOK = 22;
/**
 * La cámara de cada corte queda al menos a 16 bloques (en planta) de los otros tornados, y ninguno
 * queda a menos de 8 de la línea entre la cámara y su tornado (no le tapa la vista). Prueba estos
 * lados en orden (grados desde la línea tornado-jugador; el signo alterna en cada corte).
 */
const CAMERA_GAP = 16;
const SIGHT_GAP = 8;
const CUT_SIDES: readonly number[] = [CUT_SWING, -CUT_SWING, 55, -55, 0, 85, -85, 120, -120, 180];
/** Después del último toque, la toma aérea: tantos ticks después, tan alta, tan atrás y tanto rato. */
const AERIAL_AFTER = 24;
const AERIAL_HEIGHT = 40;
const AERIAL_BACK = 12;
const AERIAL_RISE = 6;
const AERIAL_PULL = 8;
const AERIAL_HOLD = 60;
const RETURN_EASE = 1.2;

function centroid(points: readonly Vec3[]): Vec3 {
  const n = points.length;
  return {
    x: points.reduce((s, p) => s + p.x, 0) / n,
    y: points.reduce((s, p) => s + p.y, 0) / n,
    z: points.reduce((s, p) => s + p.z, 0) / n,
  };
}

function flatDistance(a: VecXZ, b: VecXZ): number {
  return Math.hypot(a.x - b.x, a.z - b.z);
}

/** Distancia en planta de `p` al segmento a-b. */
function segmentDistance(p: VecXZ, a: VecXZ, b: VecXZ): number {
  const dx = b.x - a.x;
  const dz = b.z - a.z;
  const len2 = dx * dx + dz * dz;
  const t = len2 > 0 ? Math.max(0, Math.min(1, ((p.x - a.x) * dx + (p.z - a.z) * dz) / len2)) : 0;
  return Math.hypot(p.x - (a.x + dx * t), p.z - (a.z + dz * t));
}

interface CutCamera {
  readonly cut: Vec3;
  readonly push: Vec3;
  readonly drift: Vec3;
}

/** Corte `swing` grados a un lado: el acercamiento y el alejamiento vuelven hacia la línea 16° y 24°. */
function cutCamera(target: Vec3, side: number, swing: number): CutCamera {
  const s = Math.sign(swing);
  const a = Math.abs(swing);
  return {
    cut: orbitPoint(target, CUT_RADIUS, CUT_HEIGHT, side + swing),
    push: orbitPoint(target, PUSH_RADIUS, CUT_HEIGHT, side + s * Math.max(0, a - (CUT_SWING - PUSH_SWING))),
    drift: orbitPoint(target, DRIFT_RADIUS, DRIFT_HEIGHT, side + s * Math.max(0, a - (CUT_SWING - DRIFT_SWING))),
  };
}

/** Qué tan despejada queda la cámara (1 o más = suficiente): lejos de los otros y sin nadie enfrente. */
function cameraRoom(cam: CutCamera, target: Vec3, others: readonly VecXZ[]): number {
  let room = Infinity;
  for (const o of others) {
    const near = Math.min(flatDistance(o, cam.cut), flatDistance(o, cam.push), flatDistance(o, cam.drift)) / CAMERA_GAP;
    const sight = Math.min(segmentDistance(o, cam.cut, target), segmentDistance(o, cam.push, target)) / SIGHT_GAP;
    room = Math.min(room, near, sight);
  }
  return room;
}

/** El primer lado despejado de CUT_SIDES (o el más despejado, si ninguno lo está). */
function clearCut(target: Vec3, side: number, sign: number, others: readonly VecXZ[]): CutCamera {
  let best = cutCamera(target, side, sign * CUT_SIDES[0]!);
  let bestRoom = cameraRoom(best, target, others);
  for (let i = 1; i < CUT_SIDES.length && bestRoom < 1; i++) {
    const cam = cutCamera(target, side, sign * CUT_SIDES[i]!);
    const room = cameraRoom(cam, target, others);
    if (room > bestRoom) {
      best = cam;
      bestRoom = room;
    }
  }
  return best;
}

/** Las sacudidas del toque (ticks `hit`+1...) y el alejamiento lento hasta `nextAt`, sin pasarse. */
function joltAndDrift(keys: ShotKey[], hit: number, nextAt: number, push: Vec3, look: Vec3, drift: Vec3, driftLook: Vec3): void {
  JOLTS.forEach((j, k) => {
    const at = hit + 1 + k;
    if (at >= nextAt) return;
    keys.push({
      at,
      location: { x: push.x + j.move, y: push.y - Math.abs(j.move) * 0.6, z: push.z - j.move * 0.5 },
      facing: { x: look.x + j.look, y: look.y - j.look * 0.6, z: look.z + j.look * 0.5 },
      ease: JOLT_EASE,
    });
  });
  const at = hit + 1 + JOLTS.length;
  if (at < nextAt) keys.push({ at, location: drift, facing: driftLook, ease: (nextAt - at) / 20 });
}

/**
 * Toma de cine del brote: un corte a cada tornado 18 ticks antes de que toque (desde el lado del
 * jugador, mirando el embudo hacia arriba) y la cámara se acerca hasta el momento del toque; ahí
 * tiembla y se llena de polvo, se sacude cuatro ticks y se aleja despacio. Los toques muy juntos
 * comparten corte y hay 5 cortes como mucho. La cámara de cada corte se pone donde no quede encima
 * ni detrás de otro tornado (los del brote y los que ya andaban abajo, `avoid`). Al final una toma
 * aérea desde 40 bloques sobre el jugador, mirando el centro del brote, y de regreso a sus ojos.
 */
export function outbreakShot(drops: readonly OutbreakDrop[], viewer: Viewer, avoid: readonly VecXZ[] = []): Shot {
  const sorted = [...drops].sort((a, b) => a.touchAt - b.touchAt);
  if (sorted.length === 0) return finish([backToViewer(0, viewer, RETURN_EASE)]);
  const cuts: OutbreakDrop[] = [];
  for (const d of sorted) {
    if (cuts.length >= MAX_CUTS) break;
    const prev = cuts[cuts.length - 1];
    if (prev && d.touchAt - prev.touchAt < MIN_CUT_SPACING) continue;
    cuts.push(d);
  }
  // Primero cuándo empieza cada corte (el primero ya) y cuándo toca su tornado.
  const cutAt = cuts.map((c, i) => (i === 0 ? 0 : c.touchAt - CUT_LEAD));
  const hitAt = cuts.map((c, i) => Math.max(c.touchAt, cutAt[i]! + 2));
  const aerialAt = hitAt[hitAt.length - 1]! + AERIAL_AFTER;
  const keys: ShotKey[] = [];
  cuts.forEach((c, i) => {
    const side = angleTo(c.target, viewer.eye);
    const sign = i % 2 === 0 ? 1 : -1;
    const at = cutAt[i]!;
    const hit = hitAt[i]!;
    const others: VecXZ[] = [...sorted.filter((d) => d !== c).map((d) => d.target), ...avoid];
    const { cut, push, drift } = clearCut(c.target, side, sign, others);
    const look = up(c.target, PUSH_LOOK);
    keys.push({ at, location: cut, facing: up(c.target, FUNNEL_LOOK), ease: 0 });
    keys.push({ at: at + 1, location: push, facing: look, ease: (hit - at - 1) / 20 });
    keys.push({ at: hit, location: push, facing: c.target, ease: 0, impact: true });
    joltAndDrift(keys, hit, i + 1 < cuts.length ? cutAt[i + 1]! : aerialAt, push, look, drift, up(c.target, DRIFT_LOOK));
  });
  // Toma aérea: detrás del jugador (del lado contrario al brote), alta, y se eleva despacio.
  const center = centroid(sorted.map((d) => d.target));
  const away = (angleTo(center, viewer.eye) * Math.PI) / 180;
  const behind = (back: number, h: number): Vec3 => ({
    x: viewer.eye.x + Math.cos(away) * back,
    y: viewer.eye.y + h,
    z: viewer.eye.z + Math.sin(away) * back,
  });
  keys.push({ at: aerialAt, location: behind(AERIAL_BACK, AERIAL_HEIGHT), facing: center, ease: 0 });
  keys.push({ at: aerialAt + 1, location: behind(AERIAL_BACK + AERIAL_PULL, AERIAL_HEIGHT + AERIAL_RISE), facing: center, ease: (AERIAL_HOLD - 1) / 20 });
  keys.push(backToViewer(aerialAt + AERIAL_HOLD, viewer, RETURN_EASE));
  return finish(keys);
}
