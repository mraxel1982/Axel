import { world } from "@minecraft/server";
import { PROFILES } from "../core/intensity.ts";
import { totalTicks } from "../core/phases.ts";
import { mathRng } from "../core/random.ts";
import { DAY_TICKS, isDue, needsReschedule, nextNaturalStormTime, pickNaturalIntensity } from "../core/scheduler.ts";
import { blackout } from "./blackout.ts";
import { log } from "./log.ts";
import { getSettings, loadNextNatural, saveNextNatural } from "./persist.ts";
import { overworld } from "./players.ts";
import { storm } from "./storm.ts";

function schedule(from: number): number {
  const next = nextNaturalStormTime(from, getSettings().frecuencia, mathRng);
  saveNextNatural(next);
  log(`próxima tormenta natural en ${((next - world.getAbsoluteTime()) / DAY_TICKS).toFixed(1)} días de juego`);
  return next;
}

/** Revisa si ya toca una tormenta natural. Llamar cada 10 s. */
export function naturalTick(): void {
  const settings = getSettings();
  if (!settings.naturales) return;
  const now = world.getAbsoluteTime();
  const next = loadNextNatural();
  if (needsReschedule(now, next, settings.frecuencia)) {
    schedule(now);
    return;
  }
  // Nunca encima de otra tormenta ni durante el Apagón (lo detendría): espera a la siguiente revisión.
  if (storm.isActive() || blackout.isActive() || !isDue(now, next)) return;
  // Sin nadie en el mundo normal no tiene caso: espera a que alguien salga.
  if (overworld().getPlayers().length === 0) return;
  const intensity = pickNaturalIntensity(mathRng);
  if (storm.start(intensity, "natural")) schedule(now + totalTicks(PROFILES[intensity]));
}

/** Días de juego que faltan para la siguiente tormenta natural (o undefined si no hay fecha). */
export function daysUntilNatural(): number | undefined {
  const next = loadNextNatural();
  if (next === undefined) return undefined;
  return Math.max(0, (next - world.getAbsoluteTime()) / DAY_TICKS);
}

/** Para pruebas: la siguiente revisión arranca una tormenta natural. */
export function forceNaturalNow(): void {
  saveNextNatural(world.getAbsoluteTime());
}

/** Al cambiar la frecuencia: se vuelve a sortear la fecha. */
export function rescheduleNatural(): void {
  schedule(world.getAbsoluteTime());
}

/** Al terminar cualquier tormenta: si la natural ya tocaba, se pospone (no dos tormentas seguidas). */
export function onStormEnded(): void {
  const next = loadNextNatural();
  if (next !== undefined && isDue(world.getAbsoluteTime(), next)) rescheduleNatural();
}
