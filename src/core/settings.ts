import { isFrequency, type Frequency } from "./scheduler.ts";

export type Quality = "baja" | "normal" | "alta";

export const QUALITIES: readonly Quality[] = ["baja", "normal", "alta"];

/** Qué tanto destruyen los tornados. */
export type Destruction = "todo" | "naturaleza" | "nada";

export const DESTRUCTIONS: readonly Destruction[] = ["todo", "naturaleza", "nada"];

export function isDestruction(value: unknown): value is Destruction {
  return value === "todo" || value === "naturaleza" || value === "nada";
}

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
  /** Todo (casas incluidas), solo naturaleza, o nada. */
  destruccionTornado: Destruction;
  /** El granizo quita un poco de vida a quien está a cielo abierto (survival). */
  granizoLastima: boolean;
  /** Tomas de cámara de cine en creativo (Núcleo y tornados). */
  tomasDeCine: boolean;
  /** Barra de la tormenta abajo de la pantalla. */
  mostrarBarra: boolean;
}

export const DEFAULT_SETTINGS: Readonly<Settings> = Object.freeze({
  naturales: true,
  frecuencia: "normal",
  danoTerreno: true,
  rayosAJugadores: true,
  calidad: "normal",
  destruccionTornado: "todo",
  granizoLastima: true,
  tomasDeCine: true,
  mostrarBarra: true,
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
  if (isDestruction(d["destruccionTornado"])) result.destruccionTornado = d["destruccionTornado"];
  if (typeof d["granizoLastima"] === "boolean") result.granizoLastima = d["granizoLastima"];
  if (typeof d["tomasDeCine"] === "boolean") result.tomasDeCine = d["tomasDeCine"];
  if (typeof d["mostrarBarra"] === "boolean") result.mostrarBarra = d["mostrarBarra"];
  return result;
}

export function serializeSettings(s: Settings): string {
  return JSON.stringify(s);
}
