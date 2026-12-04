import type { IntensityProfile } from "./intensity.ts";
import type { PhaseInfo } from "./phases.ts";
import { int, range, type Rng } from "./random.ts";

/** Lo que va a pasar en la fase tormenta (en avance 0..1 de esa fase). Se sortea al iniciar. */
export interface StormPlan {
  readonly tornadoes: readonly { readonly at: number; readonly count: number }[];
  readonly hail: readonly { readonly start: number; readonly end: number }[];
}

/** El granizo entra y sale en 5 s. */
const HAIL_RAMP_TICKS = 100;
/** Nunca más allá del final de la fase. */
const MAX_END = 0.98;
const MAX_TORNADOES_PER_WAVE = 5;

export function planStorm(p: IntensityProfile, rng: Rng): StormPlan {
  const tornadoes = p.tornadoWaves
    .map((w) => ({ at: range(rng, w.window[0], w.window[1]), count: int(rng, w.count[0], w.count[1]) }))
    .sort((a, b) => a.at - b.at);
  const hail = p.hail.map((h) => {
    const start = range(rng, h.window[0], h.window[1]);
    const ticks = range(rng, h.seconds[0], h.seconds[1]) * 20;
    return { start, end: Math.min(MAX_END, start + ticks / p.stormTicks) };
  });
  return { tornadoes, hail };
}

function isFraction(v: unknown): v is number {
  return typeof v === "number" && Number.isFinite(v) && v >= 0 && v <= 1;
}

/** Valida un plan leído del mundo. */
export function isStormPlan(x: unknown): x is StormPlan {
  if (typeof x !== "object" || x === null) return false;
  const d = x as Record<string, unknown>;
  if (!Array.isArray(d["tornadoes"]) || !Array.isArray(d["hail"])) return false;
  const wavesOk = (d["tornadoes"] as unknown[]).every((w) => {
    if (typeof w !== "object" || w === null) return false;
    const r = w as Record<string, unknown>;
    const c = r["count"];
    return isFraction(r["at"]) && Number.isInteger(c) && (c as number) >= 1 && (c as number) <= MAX_TORNADOES_PER_WAVE;
  });
  const hailOk = (d["hail"] as unknown[]).every((h) => {
    if (typeof h !== "object" || h === null) return false;
    const r = h as Record<string, unknown>;
    return isFraction(r["start"]) && isFraction(r["end"]) && (r["start"] as number) < (r["end"] as number);
  });
  return wavesOk && hailOk;
}

/** Fuerza del granizo ahora (0..1), con entrada y salida suaves. */
export function hailStrength(plan: StormPlan, info: PhaseInfo, stormTicks: number): number {
  if (info.phase !== "tormenta") return 0;
  const p = info.phaseProgress;
  const ramp = HAIL_RAMP_TICKS / stormTicks;
  let best = 0;
  for (const h of plan.hail) {
    if (p < h.start || p > h.end) continue;
    best = Math.max(best, Math.min(1, (p - h.start) / ramp, (h.end - p) / ramp));
  }
  return best;
}

/** Índice de la oleada que toca lanzar ahora, si hay una pendiente. */
export function dueWave(plan: StormPlan, info: PhaseInfo, wavesFired: number): number | undefined {
  if (info.phase !== "tormenta") return undefined;
  const wave = plan.tornadoes[wavesFired];
  if (!wave || info.phaseProgress < wave.at) return undefined;
  return wavesFired;
}

/** La calma tensa antes de que bajen los tornados: 6 s. */
export const CALM_TICKS = 120;
const CALM_RAIN = 0.3;
const CALM_WIND = 0.4;

/** Durante la calma la lluvia y el viento casi se detienen (el cielo sigue negro y los rayos siguen). */
export function calmInfo(info: PhaseInfo): PhaseInfo {
  return { ...info, rain: info.rain * CALM_RAIN, wind: info.wind * CALM_WIND };
}
