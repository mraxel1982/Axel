import { isIntensity, PROFILES, type Intensity } from "./intensity.ts";
import { phaseAt, phaseStart, totalTicks } from "./phases.ts";
import type { Rng } from "./random.ts";
import { isStormPlan, planStorm, type StormPlan } from "./stormPlan.ts";

export type StormSource = "natural" | "bloque" | "menu" | "debug";

export interface StormState {
  intensity: Intensity;
  /** Ticks desde que empezaron a llegar las nubes. */
  elapsed: number;
  source: StormSource;
  /** Granizo y oleadas de tornados sorteados al iniciar. */
  plan: StormPlan;
  /** Oleadas de tornados que ya salieron. */
  wavesFired: number;
}

const VERSION = 2;
/** Duraciones de la v1, para convertir tormentas guardadas con la versión anterior. */
const V1_WARNING = 600;
const V1_FADE: Readonly<Record<Intensity, number>> = { debil: 600, fuerte: 600, extrema: 700 };

function isSource(value: unknown): value is StormSource {
  return value === "natural" || value === "bloque" || value === "menu" || value === "debug";
}

/** Oleadas cuyo momento ya pasó en `elapsed` (para no lanzarlas todas de golpe al reanudar). */
export function wavesBefore(plan: StormPlan, intensity: Intensity, elapsed: number): number {
  const info = phaseAt(elapsed, PROFILES[intensity]);
  if (info.phase === "nubes" || info.phase === "llovizna") return 0;
  if (info.phase !== "tormenta") return plan.tornadoes.length;
  return plan.tornadoes.filter((w) => w.at < info.phaseProgress).length;
}

/** Convierte el avance de una tormenta v1 al de la v2 (misma fase y mismo avance dentro de ella). */
function migrateElapsed(intensity: Intensity, e: number): number {
  const p = PROFILES[intensity];
  if (e < V1_WARNING) return Math.round((e / V1_WARNING) * p.cloudsTicks);
  if (e < V1_WARNING + p.stormTicks) return phaseStart("tormenta", p) + (e - V1_WARNING);
  const fade = V1_FADE[intensity];
  const inFade = e - V1_WARNING - p.stormTicks;
  if (inFade < fade) return phaseStart("alejandose", p) + Math.round((inFade / fade) * p.leavingTicks);
  return totalTicks(p);
}

/** Lee el estado guardado en el mundo (v2, o v1 convertido); undefined si está dañado. */
export function parseStormState(raw: unknown, rng: Rng): StormState | undefined {
  if (typeof raw !== "string") return undefined;
  let data: unknown;
  try {
    data = JSON.parse(raw);
  } catch {
    return undefined;
  }
  if (typeof data !== "object" || data === null) return undefined;
  const d = data as Record<string, unknown>;
  const elapsed = d["elapsed"];
  const intensity = d["intensity"];
  const source = d["source"];
  if (!isIntensity(intensity) || !isSource(source)) return undefined;
  if (typeof elapsed !== "number" || !Number.isFinite(elapsed) || elapsed < 0) return undefined;
  const whole = Math.floor(elapsed);

  if (d["v"] === undefined) {
    const migrated = migrateElapsed(intensity, whole);
    const plan = planStorm(PROFILES[intensity], rng);
    return { intensity, elapsed: migrated, source, plan, wavesFired: wavesBefore(plan, intensity, migrated) };
  }
  if (d["v"] !== VERSION) return undefined;
  const plan = d["plan"];
  const fired = d["wavesFired"];
  if (!isStormPlan(plan)) return undefined;
  if (!Number.isInteger(fired) || (fired as number) < 0 || (fired as number) > plan.tornadoes.length) return undefined;
  return { intensity, elapsed: whole, source, plan, wavesFired: fired as number };
}

export function serializeStormState(s: StormState): string {
  return JSON.stringify({ v: VERSION, intensity: s.intensity, elapsed: s.elapsed, source: s.source, plan: s.plan, wavesFired: s.wavesFired });
}
