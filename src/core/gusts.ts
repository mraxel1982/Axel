import type { IntensityProfile } from "./intensity.ts";
import type { PhaseInfo } from "./phases.ts";
import { int, type Rng } from "./random.ts";

/** Una ráfaga de huracán: de `start` a `end` (ticks del servidor). */
export interface Gust {
  readonly start: number;
  readonly end: number;
}

/** La siguiente ráfaga llega en 6-14 s y dura 2-4 s. */
const GUST_GAP: readonly [number, number] = [120, 280];
const GUST_LENGTH: readonly [number, number] = [40, 80];
/** La ráfaga entra y sale en medio segundo. */
const GUST_RAMP_TICKS = 10;

export function nextGust(now: number, rng: Rng): Gust {
  const start = now + int(rng, GUST_GAP[0], GUST_GAP[1]);
  return { start, end: start + int(rng, GUST_LENGTH[0], GUST_LENGTH[1]) };
}

/** Qué tan fuerte sopla la ráfaga ahora, 0..1. */
export function gustLevel(now: number, g: Gust): number {
  if (now <= g.start || now >= g.end) return 0;
  return Math.min(1, (now - g.start) / GUST_RAMP_TICKS, (g.end - now) / GUST_RAMP_TICKS);
}

/**
 * Lluvia de huracán, 0..1: solo en la fase de tormenta, crece cuando la tormenta pasa de media
 * fuerza a fuerza completa, y cada ráfaga la sube del 55 % al 100 %.
 */
export function furyLevel(p: IntensityProfile, info: PhaseInfo, gust: number): number {
  if (info.phase !== "tormenta" || p.furyMax <= 0) return 0;
  const ramp = Math.max(0, Math.min(1, (info.strength - 0.5) / 0.5));
  const g = Math.max(0, Math.min(1, gust));
  return p.furyMax * ramp * (0.55 + 0.45 * g);
}

/** Empujón de una ráfaga a un jugador expuesto: a favor del viento y un poquito hacia arriba. */
export function gustPush(
  wind: { readonly angle: number; readonly speed: number },
  gust: number,
  p: IntensityProfile,
): { x: number; z: number; y: number } {
  const g = Math.max(0, Math.min(1, gust));
  if (g <= 0 || p.gustPush <= 0 || wind.speed <= 0) return { x: 0, z: 0, y: 0 };
  const force = p.gustPush * wind.speed * g;
  return { x: Math.cos(wind.angle) * force, z: Math.sin(wind.angle) * force, y: 0.05 * g };
}
