import type { Phase } from "./phases.ts";

/** Barra de progreso estilo Minecraft: llena en aqua, vacía en gris oscuro. */
export function progressBar(fraction: number, width = 20): string {
  const f = Number.isFinite(fraction) ? Math.min(1, Math.max(0, fraction)) : 0;
  const filled = Math.round(f * width);
  return `§b${"|".repeat(filled)}§8${"|".repeat(width - filled)}`;
}

/** "m:ss" redondeando los segundos hacia arriba. */
export function formatDuration(ticks: number): string {
  const secs = Math.max(0, Math.ceil(ticks / 20));
  const m = Math.floor(secs / 60);
  const s = secs % 60;
  return `${m}:${String(s).padStart(2, "0")}`;
}

const LABELS: Readonly<Record<Phase, string>> = {
  nubes: "Nubes",
  llovizna: "Llovizna",
  tormenta: "Tormenta",
  alejandose: "Se aleja",
  terminada: "Terminada",
};

export function phaseLabel(phase: Phase): string {
  return LABELS[phase];
}

/** Aviso extra en la barra cuando hay tornados o granizo. */
export function eventTag(tornado: boolean, hail: boolean): string {
  const parts: string[] = [];
  if (tornado) parts.push("§4§l¡Tornado!§r");
  if (hail) parts.push("§fGranizo");
  return parts.join(" ");
}
