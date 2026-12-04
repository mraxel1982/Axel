import { isFrequency, type Frequency } from "./scheduler.ts";

export type Quality = "baja" | "normal" | "alta";

export const QUALITIES: readonly Quality[] = ["baja", "normal", "alta"];

export interface Settings {
  /** Tormentas que llegan solas. */
  naturales: boolean;
  frecuencia: Frequency;
  /** Pasto quemado, arena a vidrio, agua electrificada. */
  danoTerreno: boolean;
  /** Los rayos pueden caer directo sobre jugadores expuestos. */
  rayosAJugadores: boolean;
  /** Cantidad de partículas. */
  calidad: Quality;
}

export const DEFAULT_SETTINGS: Readonly<Settings> = Object.freeze({
  naturales: true,
  frecuencia: "normal",
  danoTerreno: true,
  rayosAJugadores: true,
  calidad: "normal",
});

export const QUALITY_MULTIPLIER: Readonly<Record<Quality, number>> = { baja: 0.4, normal: 1, alta: 1.6 };

export function isQuality(value: unknown): value is Quality {
  return value === "baja" || value === "normal" || value === "alta";
}

/** Lee los ajustes guardados; cualquier valor inválido o faltante usa el predeterminado. */
export function parseSettings(raw: unknown): Settings {
  const result: Settings = { ...DEFAULT_SETTINGS };
  if (typeof raw !== "string") return result;
  let data: unknown;
  try {
    data = JSON.parse(raw);
  } catch {
    return result;
  }
  if (typeof data !== "object" || data === null || Array.isArray(data)) return result;
  const d = data as Record<string, unknown>;
  if (typeof d["naturales"] === "boolean") result.naturales = d["naturales"];
  if (isFrequency(d["frecuencia"])) result.frecuencia = d["frecuencia"];
  if (typeof d["danoTerreno"] === "boolean") result.danoTerreno = d["danoTerreno"];
  if (typeof d["rayosAJugadores"] === "boolean") result.rayosAJugadores = d["rayosAJugadores"];
  if (isQuality(d["calidad"])) result.calidad = d["calidad"];
  return result;
}

export function serializeSettings(s: Settings): string {
  return JSON.stringify(s);
}
