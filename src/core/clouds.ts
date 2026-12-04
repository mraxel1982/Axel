import type { PhaseInfo } from "./phases.ts";

/**
 * Posición a lo largo del viento, normalizada a [-1, 1]: -1 es el lado de donde viene el viento
 * (por ahí llegan las nubes), +1 el lado hacia donde va.
 */
export function alongWind(dx: number, dz: number, windAngle: number, radius: number): number {
  const u = (dx * Math.cos(windAngle) + dz * Math.sin(windAngle)) / radius;
  return Math.max(-1, Math.min(1, u));
}

/** ¿Ya hay nubes en ese punto del cielo? Llegan desde contra el viento y se van por el mismo lado. */
export function cloudCovers(u: number, info: PhaseInfo): boolean {
  switch (info.phase) {
    case "nubes":
      return u <= -1 + 2 * info.cover;
    case "alejandose":
      return u >= 1 - 2 * info.cover;
    case "terminada":
      return false;
    default:
      return true;
  }
}

/** Gris de las nubes que nacen ahora: claro al principio, casi negro en la tormenta. */
export function cloudShade(darkness: number): number {
  const d = Math.max(0, Math.min(1, darkness));
  return 0.82 - 0.68 * d;
}

/** Altura de la base de las nubes sobre el suelo del jugador. */
export function cloudBaseY(groundY: number, maxY: number): number {
  return Math.min(maxY - 30, Math.max(groundY + 46, 96));
}

/** Racimos de nubes por segundo para un jugador (boost > 1 justo al entrar, para llenar el cielo). */
export function cloudClustersPerSecond(info: PhaseInfo, qualityMul: number, boost: number): number {
  if (info.phase === "terminada") return 0;
  return 0.85 * qualityMul * boost;
}

/** Vida de cada nube en segundos (más corta al alejarse, para que el cielo se limpie a tiempo). */
export function cloudLifeRange(info: PhaseInfo): readonly [number, number] {
  return info.phase === "alejandose" ? [18, 32] : [30, 58];
}
