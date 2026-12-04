import { range, type Rng } from "./random.ts";

export interface Vec3 {
  x: number;
  y: number;
  z: number;
}

export interface BoltSegment {
  readonly a: Vec3;
  readonly b: Vec3;
  /** 1 = canal principal; menor = rama. */
  readonly width: number;
  readonly branch: boolean;
}

export interface BoltOptions {
  /** Subdivisiones del canal principal (2^generations segmentos). */
  generations: number;
  /** Desplazamiento lateral relativo a la longitud de cada segmento. */
  displacement: number;
  /** Probabilidad de que salga una rama de cada punto del canal principal. */
  branchChance: number;
  /** Largo de las ramas relativo a lo que falta del canal. */
  branchLength: number;
  maxSegments: number;
}

const DEFAULTS: BoltOptions = {
  generations: 5,
  displacement: 0.22,
  branchChance: 0.35,
  branchLength: 0.6,
  maxSegments: 120,
};

const BRANCH_WIDTH = 0.45;

const sub = (a: Vec3, b: Vec3): Vec3 => ({ x: a.x - b.x, y: a.y - b.y, z: a.z - b.z });
const add = (a: Vec3, b: Vec3): Vec3 => ({ x: a.x + b.x, y: a.y + b.y, z: a.z + b.z });
const scale = (a: Vec3, k: number): Vec3 => ({ x: a.x * k, y: a.y * k, z: a.z * k });
const dot = (a: Vec3, b: Vec3) => a.x * b.x + a.y * b.y + a.z * b.z;
const length = (a: Vec3) => Math.sqrt(dot(a, a));

/** Vector unitario al azar perpendicular a `dir` (dir no tiene que ser unitario). */
function randomPerpendicular(dir: Vec3, rng: Rng): Vec3 {
  const len = length(dir) || 1;
  const d = scale(dir, 1 / len);
  for (let i = 0; i < 8; i++) {
    const r = { x: range(rng, -1, 1), y: range(rng, -1, 1), z: range(rng, -1, 1) };
    const perp = sub(r, scale(d, dot(r, d)));
    const pl = length(perp);
    if (pl > 1e-3) return scale(perp, 1 / pl);
  }
  return Math.abs(d.y) < 0.9 ? { x: 0, y: 1, z: 0 } : { x: 1, y: 0, z: 0 };
}

/** Puntos de un canal quebrado de `start` a `end` (desplazamiento del punto medio). */
function channel(start: Vec3, end: Vec3, generations: number, displacement: number, rng: Rng): Vec3[] {
  let points: Vec3[] = [{ ...start }, { ...end }];
  for (let g = 0; g < generations; g++) {
    const next: Vec3[] = [points[0]!];
    for (let i = 1; i < points.length; i++) {
      const p = points[i - 1]!;
      const q = points[i]!;
      const seg = sub(q, p);
      const mid = add(p, scale(seg, 0.5));
      const offset = scale(randomPerpendicular(seg, rng), displacement * length(seg) * range(rng, -1, 1));
      next.push(add(mid, offset), q);
    }
    points = next;
  }
  return points;
}

function toSegments(points: Vec3[], width: number, branch: boolean): BoltSegment[] {
  const segs: BoltSegment[] = [];
  for (let i = 1; i < points.length; i++) segs.push({ a: points[i - 1]!, b: points[i]!, width, branch });
  return segs;
}

/**
 * Genera un rayo ramificado de `start` a `end`. El canal principal es continuo y tiene
 * 2^generations segmentos; las ramas se añaden mientras no se pase de `maxSegments`.
 */
export function generateBolt(start: Vec3, end: Vec3, rng: Rng, opts: Partial<BoltOptions> = {}): BoltSegment[] {
  const o: BoltOptions = { ...DEFAULTS, ...opts };
  const mainPoints = channel(start, end, o.generations, o.displacement, rng);
  const segments = toSegments(mainPoints, 1, false);
  const total = length(sub(end, start));
  const branchGenerations = Math.max(1, o.generations - 2);

  for (let i = 1; i < mainPoints.length - 1; i++) {
    if (rng.next() >= o.branchChance) continue;
    const origin = mainPoints[i]!;
    const forward = sub(mainPoints[i + 1]!, mainPoints[i - 1]!);
    const fl = length(forward) || 1;
    const remaining = total * (1 - i / (mainPoints.length - 1));
    const len = Math.max(1, remaining * o.branchLength * range(rng, 0.3, 1));
    const dir = add(scale(forward, 1 / fl), scale(randomPerpendicular(forward, rng), range(rng, 0.5, 1.1)));
    const dl = length(dir) || 1;
    const tip = add(origin, scale(dir, len / dl));
    const branch = toSegments(channel(origin, tip, branchGenerations, o.displacement * 1.2, rng), BRANCH_WIDTH, true);
    if (segments.length + branch.length > o.maxSegments) break;
    segments.push(...branch);
  }
  return segments;
}

export interface SegmentParticle {
  readonly center: Vec3;
  /** Dirección unitaria de a hacia b. */
  readonly dir: Vec3;
  /** Las partículas miden medio tamaño hacia cada lado: el largo total es el doble. */
  readonly halfLength: number;
}

/** Cómo dibujar un segmento con una partícula orientada (centrada y con medio largo). */
export function segmentParticle(seg: BoltSegment): SegmentParticle {
  const dx = seg.b.x - seg.a.x;
  const dy = seg.b.y - seg.a.y;
  const dz = seg.b.z - seg.a.z;
  const len = Math.hypot(dx, dy, dz);
  const center = { x: (seg.a.x + seg.b.x) / 2, y: (seg.a.y + seg.b.y) / 2, z: (seg.a.z + seg.b.z) / 2 };
  if (len < 1e-9) return { center, dir: { x: 0, y: -1, z: 0 }, halfLength: 0 };
  return { center, dir: { x: dx / len, y: dy / len, z: dz / len }, halfLength: len / 2 };
}
