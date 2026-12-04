import { isIntensity, type Intensity } from "./intensity.ts";

export type StormSource = "natural" | "bloque" | "menu" | "debug";

export interface StormState {
  intensity: Intensity;
  /** Ticks desde que empezó el aviso. */
  elapsed: number;
  source: StormSource;
}

function isSource(value: unknown): value is StormSource {
  return value === "natural" || value === "bloque" || value === "menu" || value === "debug";
}

/** Lee el estado guardado en el mundo; devuelve undefined si está dañado. */
export function parseStormState(raw: unknown): StormState | undefined {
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
  if (!isIntensity(d["intensity"]) || !isSource(d["source"])) return undefined;
  if (typeof elapsed !== "number" || !Number.isFinite(elapsed) || elapsed < 0) return undefined;
  return { intensity: d["intensity"], elapsed: Math.floor(elapsed), source: d["source"] };
}

export function serializeStormState(s: StormState): string {
  return JSON.stringify({ intensity: s.intensity, elapsed: s.elapsed, source: s.source });
}
