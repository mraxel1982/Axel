export type Intensity = "debil" | "fuerte" | "extrema";

export const INTENSITIES: readonly Intensity[] = ["debil", "fuerte", "extrema"];

export interface IntensityProfile {
  readonly id: Intensity;
  /** Nombre para mostrar. */
  readonly label: string;
  /** Código de color de Minecraft (§x). */
  readonly color: string;
  readonly warningTicks: number;
  readonly peakTicks: number;
  readonly fadeTicks: number;
  /** Ticks entre rayos a tierra con la tormenta a toda fuerza. */
  readonly strikeInterval: readonly [number, number];
  /** Probabilidad de que un rayo vaya directo a un jugador expuesto. */
  readonly directHitChance: number;
  /** Ticks entre relámpagos entre nubes. */
  readonly cloudFlashInterval: readonly [number, number];
  /** Centellas esperadas por minuto a toda fuerza. */
  readonly ballPerMinute: number;
  readonly maxBalls: number;
  /** Distancia (bloques) de los rayos alrededor del jugador. */
  readonly strikeRadius: readonly [number, number];
}

export const PROFILES: Readonly<Record<Intensity, IntensityProfile>> = {
  debil: {
    id: "debil",
    label: "Débil",
    color: "§a",
    warningTicks: 600,
    peakTicks: 2400,
    fadeTicks: 600,
    strikeInterval: [60, 120],
    directHitChance: 0.04,
    cloudFlashInterval: [40, 100],
    ballPerMinute: 0.15,
    maxBalls: 1,
    strikeRadius: [10, 56],
  },
  fuerte: {
    id: "fuerte",
    label: "Fuerte",
    color: "§6",
    warningTicks: 600,
    peakTicks: 3600,
    fadeTicks: 600,
    strikeInterval: [30, 70],
    directHitChance: 0.07,
    cloudFlashInterval: [25, 70],
    ballPerMinute: 0.35,
    maxBalls: 2,
    strikeRadius: [8, 48],
  },
  extrema: {
    id: "extrema",
    label: "Extrema",
    color: "§c",
    warningTicks: 600,
    peakTicks: 4800,
    fadeTicks: 700,
    strikeInterval: [12, 36],
    directHitChance: 0.11,
    cloudFlashInterval: [12, 40],
    ballPerMinute: 0.7,
    maxBalls: 3,
    strikeRadius: [6, 40],
  },
};

export function isIntensity(value: unknown): value is Intensity {
  return value === "debil" || value === "fuerte" || value === "extrema";
}
