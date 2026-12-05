import type { BoltSegment, Vec3 } from "./bolt.ts";
import type { IntensityProfile } from "./intensity.ts";
import type { PhaseInfo } from "./phases.ts";
import { int, type Rng } from "./random.ts";

/**
 * Re-descargas: el canal principal se vuelve a encender 2-3 veces en ~0.4 s.
 * Devuelve los retrasos (ticks desde la primera descarga), crecientes y dentro de 2..9.
 */
export function restrikeDelays(rng: Rng): number[] {
  const n = int(rng, 2, 3);
  const out: number[] = [];
  let t = int(rng, 2, 3);
  for (let i = 0; i < n; i++) {
    out.push(t);
    t += int(rng, 2, 3);
  }
  return out;
}

const key = (p: Vec3): string => `${p.x},${p.y},${p.z}`;

/**
 * Cuándo se dibuja cada segmento de un rayo que "crece" (rayo araña): según lo que lleva recorrido
 * por el canal desde el primer punto. El primero sale en el tick 0 y el más lejano en `duration`.
 * Las ramas salen de un punto del canal, así que empiezan cuando el canal llega ahí.
 */
export function revealTicks(segments: readonly BoltSegment[], duration: number): number[] {
  if (segments.length === 0) return [];
  const first = segments[0]!.a;
  const reached = new Map<string, number>([[key(first), 0]]);
  const starts: number[] = [];
  for (const s of segments) {
    const fromStart = Math.hypot(s.a.x - first.x, s.a.y - first.y, s.a.z - first.z);
    // Un punto que no conocemos (no debería pasar) cuenta en línea recta desde el principio.
    const d = reached.get(key(s.a)) ?? fromStart;
    starts.push(d);
    const end = d + Math.hypot(s.b.x - s.a.x, s.b.y - s.a.y, s.b.z - s.a.z);
    const known = reached.get(key(s.b));
    if (known === undefined || end < known) reached.set(key(s.b), end);
  }
  const far = Math.max(...starts);
  if (far <= 0) return starts.map(() => 0);
  return starts.map((d) => Math.round((duration * d) / far));
}

/** Destello del cielo para un rayo a esta distancia: blanco cerca, gris azulado tenue lejos. */
export interface SkyFlash {
  readonly r: number;
  readonly g: number;
  readonly b: number;
  /** Segundos que se sostiene el destello. */
  readonly hold: number;
}

/** Hasta aquí el destello es blanco. */
const WHITE_FLASH_DISTANCE = 32;
/** Más allá ya no ilumina el cielo del jugador. */
export const SKY_FLASH_DISTANCE = 150;

export function skyFlash(distance: number): SkyFlash | undefined {
  const d = Math.max(0, distance);
  if (d > SKY_FLASH_DISTANCE) return undefined;
  if (d <= WHITE_FLASH_DISTANCE) return { r: 1, g: 1, b: 1, hold: 0.04 + 0.08 * (1 - d / WHITE_FLASH_DISTANCE) };
  const k = 1 - (d - WHITE_FLASH_DISTANCE) / (SKY_FLASH_DISTANCE - WHITE_FLASH_DISTANCE);
  return { r: 0.3 + 0.32 * k, g: 0.33 + 0.33 * k, b: 0.44 + 0.34 * k, hold: 0 };
}

/** Extremos de un rayo araña: horizontal, centrado en `center`, del largo pedido. */
export function spiderEndpoints(center: Vec3, angle: number, length: number): [Vec3, Vec3] {
  const hx = (Math.cos(angle) * length) / 2;
  const hz = (Math.sin(angle) * length) / 2;
  return [
    { x: center.x - hx, y: center.y, z: center.z - hz },
    { x: center.x + hx, y: center.y, z: center.z + hz },
  ];
}

/** Las nubes que llegan ya traen rayos araña desde aquí (avance de la fase de nubes). */
const SPIDER_FROM_CLOUDS = 0.75;

/**
 * Ticks hasta el próximo rayo araña, o null si en esta fase no hay. En la tormenta salen según el
 * perfil (más seguido mientras más fuerte); al final de las nubes y en la llovizna, la mitad de seguido.
 */
export function spiderDelay(info: PhaseInfo, p: IntensityProfile, rng: Rng): number | null {
  const [min, max] = p.spiderInterval;
  if (info.phase === "tormenta") return Math.round(int(rng, min, max) / Math.max(0.35, info.strength));
  const arriving = (info.phase === "nubes" && info.phaseProgress >= SPIDER_FROM_CLOUDS) || info.phase === "llovizna";
  return arriving ? int(rng, min, max) * 2 : null;
}
