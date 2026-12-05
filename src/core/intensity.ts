export type Intensity = "debil" | "fuerte" | "extrema";

export const INTENSITIES: readonly Intensity[] = ["debil", "fuerte", "extrema"];

/** Oleada de tornados: empieza en algún punto de `window` (avance de la fase tormenta). */
export interface TornadoWave {
  readonly window: readonly [number, number];
  readonly count: readonly [number, number];
}

/** Granizo: empieza en algún punto de `window` y dura `seconds`. */
export interface HailWindow {
  readonly window: readonly [number, number];
  readonly seconds: readonly [number, number];
}

export interface IntensityProfile {
  readonly id: Intensity;
  /** Nombre para mostrar. */
  readonly label: string;
  /** Código de color de Minecraft (§x). */
  readonly color: string;
  /** Llegan las nubes. */
  readonly cloudsTicks: number;
  /** Chispea. */
  readonly drizzleTicks: number;
  /** Tormenta completa (rayos, granizo, tornados). */
  readonly stormTicks: number;
  /** Se aleja y se despeja. */
  readonly leavingTicks: number;
  /** Multiplica la fuerza del viento. */
  readonly windScale: number;
  /** Oscuridad máxima del cielo (0..1). */
  readonly maxDarkness: number;
  /** Probabilidad de que un rayo venga con otros 1-2 casi al mismo tiempo. */
  readonly multiStrikeChance: number;
  readonly tornadoWaves: readonly TornadoWave[];
  readonly hail: readonly HailWindow[];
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
  /** Lluvia de huracán a toda fuerza y en plena ráfaga, 0..1 (0 = no hay). */
  readonly furyMax: number;
  /** Fuerza del empujón de las ráfagas al jugador expuesto (0 = no empujan). */
  readonly gustPush: number;
  /** Ticks entre rayos araña (horizontales bajo las nubes) con la tormenta a toda fuerza. */
  readonly spiderInterval: readonly [number, number];
  /** Probabilidad de que un rayo a tierra sea gigante. */
  readonly giantChance: number;
  /** Granizo grande: piedras más grandes, más daño, empujoncito y rompe vidrios. */
  readonly bigHail: boolean;
  /** Probabilidad de que un cambio de rumbo del tornado vaya hacia el jugador expuesto más cercano. */
  readonly tornadoChase: number;
}

export const PROFILES: Readonly<Record<Intensity, IntensityProfile>> = {
  debil: {
    id: "debil",
    label: "Débil",
    color: "§a",
    cloudsTicks: 1800,
    drizzleTicks: 1200,
    stormTicks: 2400,
    leavingTicks: 1200,
    strikeInterval: [60, 120],
    directHitChance: 0.06,
    cloudFlashInterval: [40, 100],
    ballPerMinute: 0.15,
    maxBalls: 1,
    strikeRadius: [10, 56],
    windScale: 0.55,
    maxDarkness: 0.85,
    multiStrikeChance: 0,
    tornadoWaves: [],
    hail: [],
    furyMax: 0,
    gustPush: 0,
    spiderInterval: [500, 900],
    giantChance: 0,
    bigHail: false,
    tornadoChase: 0,
  },
  fuerte: {
    id: "fuerte",
    label: "Fuerte",
    color: "§6",
    cloudsTicks: 1800,
    drizzleTicks: 1200,
    stormTicks: 3600,
    leavingTicks: 1200,
    strikeInterval: [30, 70],
    directHitChance: 0.13,
    cloudFlashInterval: [25, 70],
    ballPerMinute: 0.35,
    maxBalls: 2,
    strikeRadius: [8, 48],
    windScale: 0.85,
    maxDarkness: 0.95,
    multiStrikeChance: 0.05,
    tornadoWaves: [
      { window: [0.35, 0.55], count: [1, 2] },
      { window: [0.6, 0.85], count: [2, 3] },
    ],
    hail: [{ window: [0.25, 0.4], seconds: [30, 45] }],
    furyMax: 0.6,
    gustPush: 0.35,
    spiderInterval: [160, 400],
    giantChance: 0.03,
    bigHail: false,
    tornadoChase: 0.5,
  },
  extrema: {
    id: "extrema",
    label: "Extrema",
    color: "§c",
    cloudsTicks: 1800,
    drizzleTicks: 1200,
    stormTicks: 4800,
    leavingTicks: 1200,
    strikeInterval: [10, 30],
    directHitChance: 0.22,
    cloudFlashInterval: [12, 40],
    ballPerMinute: 0.7,
    maxBalls: 3,
    strikeRadius: [4, 36],
    windScale: 1.25,
    maxDarkness: 1,
    multiStrikeChance: 0.12,
    tornadoWaves: [
      { window: [0.25, 0.4], count: [2, 3] },
      { window: [0.45, 0.6], count: [3, 4] },
      { window: [0.68, 0.85], count: [3, 5] },
    ],
    hail: [
      { window: [0.18, 0.32], seconds: [30, 50] },
      { window: [0.55, 0.7], seconds: [30, 50] },
    ],
    furyMax: 1,
    gustPush: 0.5,
    spiderInterval: [80, 240],
    giantChance: 0.06,
    bigHail: true,
    tornadoChase: 0.7,
  },
};

export function isIntensity(value: unknown): value is Intensity {
  return value === "debil" || value === "fuerte" || value === "extrema";
}
