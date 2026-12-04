import type { Intensity } from "./intensity.ts";
import { range, weighted, type Rng } from "./random.ts";

export type Frequency = "rara" | "normal" | "frecuente";

export const FREQUENCIES: readonly Frequency[] = ["rara", "normal", "frecuente"];

/** Un día de Minecraft. */
export const DAY_TICKS = 24000;

/** Días de juego entre tormentas naturales. */
export const FREQUENCY_DAYS: Readonly<Record<Frequency, readonly [number, number]>> = {
  rara: [5, 9],
  normal: [2.5, 5],
  frecuente: [1, 2.5],
};

export function isFrequency(value: unknown): value is Frequency {
  return value === "rara" || value === "normal" || value === "frecuente";
}

export function nextNaturalStormTime(now: number, frequency: Frequency, rng: Rng): number {
  const [min, max] = FREQUENCY_DAYS[frequency];
  return Math.round(now + range(rng, min, max) * DAY_TICKS);
}

export function pickNaturalIntensity(rng: Rng): Intensity {
  return weighted<Intensity>(rng, { debil: 0.55, fuerte: 0.33, extrema: 0.12 });
}

export function isDue(now: number, scheduled: number | undefined): boolean {
  return scheduled !== undefined && now >= scheduled;
}

/** Sin fecha, o una fecha absurdamente lejana (p. ej. alguien regresó el tiempo): hay que reprogramar. */
export function needsReschedule(now: number, scheduled: number | undefined, frequency: Frequency): boolean {
  if (scheduled === undefined) return true;
  return scheduled - now > FREQUENCY_DAYS[frequency][1] * DAY_TICKS * 1.5;
}
