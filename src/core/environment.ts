import { fogLevelFor, type FogLevel, type PhaseInfo } from "./phases.ts";

export const OVERWORLD = "minecraft:overworld";
/** Bloques de techo sobre la cabeza a partir de los cuales el jugador está "bajo tierra". */
export const UNDERGROUND_DEPTH = 10;
/** Gotas por ráfaga de lluvia con la tormenta al máximo y calidad normal. */
export const RAIN_PER_BURST = 28;

/** Nivel de niebla para un jugador: solo en el Overworld, con tormenta y fuera de cuevas. */
export function desiredFogLevel(dimId: string, info: PhaseInfo | undefined, underground = false): FogLevel {
  if (dimId !== OVERWORLD || info === undefined || underground) return 0;
  return fogLevelFor(info);
}

export interface Shelter {
  /** Hay algún bloque sobre la cabeza (techo, árbol, cueva). */
  readonly sheltered: boolean;
  /** Muy cubierto: no se ve el cielo ni la lluvia. */
  readonly underground: boolean;
}

/** `topBlockY` es la altura del bloque más alto de la columna del jugador (o undefined si no hay). */
export function classifyShelter(headY: number, topBlockY: number | undefined): Shelter {
  if (topBlockY === undefined || topBlockY < Math.floor(headY)) return { sheltered: false, underground: false };
  return { sheltered: true, underground: topBlockY - headY > UNDERGROUND_DEPTH };
}

export function rainBurstCount(strength: number, qualityMultiplier: number): number {
  return Math.max(0, Math.round(RAIN_PER_BURST * strength * qualityMultiplier));
}
