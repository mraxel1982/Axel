import type { IntensityProfile } from "./intensity.ts";

/** Piedras de granizo por ráfaga (cada 2 ticks) con el granizo al máximo y calidad normal. */
const HAIL_PER_BURST = 16;
/** Ticks entre golpes con el granizo al máximo. */
const HIT_INTERVAL = 60;
const MIN_HURT_STRENGTH = 0.3;

export function hailBurstCount(strength: number, qualityMul: number): number {
  if (strength <= 0) return 0;
  return Math.max(0, Math.round(HAIL_PER_BURST * strength * qualityMul));
}

/** Golpe del granizo a toda fuerza: daño y ticks entre golpes (granizo grande en la Extrema). */
export function hailHit(p: IntensityProfile): { amount: number; interval: number } {
  return p.bigHail ? { amount: 2, interval: 30 } : { amount: 1, interval: 40 };
}

/**
 * ¿Toca que el granizo golpee a un jugador expuesto? Cada `interval` ticks a toda fuerza, más
 * espaciado si el granizo es más débil; el granizo muy ligero no lastima.
 */
export function hailDamageDue(lastHit: number | undefined, now: number, strength: number, interval = HIT_INTERVAL): boolean {
  if (strength < MIN_HURT_STRENGTH) return false;
  return lastHit === undefined || now - lastHit >= interval / strength;
}

/** Probabilidad de que el granizo grande rompa un vidrio expuesto revisado. */
export const GLASS_CHANCE = 0.25;

const GLASS = /^minecraft:(?!hard_)(?:[a-z_]+_stained_glass|glass)(?:_pane)?$/;

/** Vidrio que el granizo grande puede romper: bloques y paneles, normales o de color (no el polarizado). */
export function isBreakableGlass(typeId: string): boolean {
  return GLASS.test(typeId);
}
