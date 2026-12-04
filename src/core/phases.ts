import type { IntensityProfile } from "./intensity.ts";
import { range, type Rng } from "./random.ts";

export type Phase = "aviso" | "tormenta" | "disipacion" | "terminada";

export interface PhaseInfo {
  readonly phase: Phase;
  /** Avance dentro de la fase actual, 0..1. */
  readonly phaseProgress: number;
  /** Avance de toda la tormenta, 0..1. */
  readonly totalProgress: number;
  /** Actividad de la tormenta, 0..1 (multiplica rayos, lluvia, viento...). */
  readonly strength: number;
}

export type FogLevel = 0 | 1 | 2 | 3;

/** Fracción inicial de la fase "tormenta" en la que la fuerza sube de 0.6 a 1. */
const RAMP = 0.15;
/** Por debajo de esta fuerza ya no caen rayos a tierra. */
const MIN_STRIKE_STRENGTH = 0.15;

export function totalTicks(p: IntensityProfile): number {
  return p.warningTicks + p.peakTicks + p.fadeTicks;
}

export function phaseAt(elapsed: number, p: IntensityProfile): PhaseInfo {
  const t = Math.max(0, elapsed);
  const total = totalTicks(p);
  const totalProgress = Math.min(1, t / total);
  if (t < p.warningTicks) {
    const phaseProgress = t / p.warningTicks;
    return { phase: "aviso", phaseProgress, totalProgress, strength: 0.3 * phaseProgress };
  }
  if (t < p.warningTicks + p.peakTicks) {
    const phaseProgress = (t - p.warningTicks) / p.peakTicks;
    const strength = phaseProgress < RAMP ? 0.6 + 0.4 * (phaseProgress / RAMP) : 1;
    return { phase: "tormenta", phaseProgress, totalProgress, strength };
  }
  if (t < total) {
    const phaseProgress = (t - p.warningTicks - p.peakTicks) / p.fadeTicks;
    return { phase: "disipacion", phaseProgress, totalProgress, strength: 1 - phaseProgress };
  }
  return { phase: "terminada", phaseProgress: 1, totalProgress: 1, strength: 0 };
}

export function fogLevelFor(info: PhaseInfo): FogLevel {
  switch (info.phase) {
    case "aviso":
      return info.phaseProgress < 0.5 ? 1 : 2;
    case "tormenta":
      return 3;
    case "disipacion":
      return info.phaseProgress < 0.5 ? 2 : 1;
    case "terminada":
      return 0;
  }
}

/** Ticks hasta el próximo rayo a tierra, o null si en este momento no deben caer. */
export function nextStrikeDelay(info: PhaseInfo, p: IntensityProfile, rng: Rng): number | null {
  if (info.phase === "aviso" || info.phase === "terminada") return null;
  if (info.strength < MIN_STRIKE_STRENGTH) return null;
  const [min, max] = p.strikeInterval;
  return Math.round(range(rng, min, max) / info.strength);
}
