/** Piedras de granizo por ráfaga (cada 2 ticks) con el granizo al máximo y calidad normal. */
const HAIL_PER_BURST = 16;
/** Ticks entre golpes con el granizo al máximo. */
const HIT_INTERVAL = 60;
const MIN_HURT_STRENGTH = 0.3;

export function hailBurstCount(strength: number, qualityMul: number): number {
  if (strength <= 0) return 0;
  return Math.max(0, Math.round(HAIL_PER_BURST * strength * qualityMul));
}

/** ¿Toca que el granizo golpee a un jugador expuesto? (más seguido si el granizo es más fuerte) */
export function hailDamageDue(lastHit: number | undefined, now: number, strength: number): boolean {
  if (strength < MIN_HURT_STRENGTH) return false;
  return lastHit === undefined || now - lastHit >= HIT_INTERVAL / strength;
}
