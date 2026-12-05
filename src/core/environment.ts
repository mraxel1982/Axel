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

/** Gotas de llovizna por ráfaga cuando chispea (calidad normal). */
export const DRIZZLE_PER_BURST = 24;

function clamp01(x: number): number {
  return Math.max(0, Math.min(1, x));
}

/** Cuánto de la lluvia es llovizna fina (1 cuando apenas llueve, 0 en el aguacero). */
export function drizzleShare(rain: number): number {
  return clamp01((0.75 - rain) / 0.45);
}

/** Cuánto de la lluvia es aguacero (0 al chispear, 1 a toda fuerza). */
export function downpour(rain: number): number {
  return clamp01((rain - 0.3) / 0.7);
}

/**
 * Qué tan mojado está el suelo, 0..1: casi nada con la llovizna, empapado a media tormenta, y se
 * empieza a secar cuando la tormenta se aleja.
 */
export function wetness(info: PhaseInfo): number {
  switch (info.phase) {
    case "llovizna":
      return 0.25 * clamp01(info.phaseProgress);
    case "tormenta":
      return Math.min(1, 0.25 + 1.5 * clamp01(info.phaseProgress));
    case "alejandose":
      return 1 - 0.6 * clamp01(info.phaseProgress);
    default:
      return 0;
  }
}

/** Con el suelo así de mojado empiezan los charcos. */
const PUDDLE_FROM_WETNESS = 0.15;

/** Charcos nuevos por segundo alrededor de un jugador. */
export function puddlesPerSecond(wet: number, qualityMul: number): number {
  if (wet < PUDDLE_FROM_WETNESS) return 0;
  return 1.6 * clamp01(wet) * qualityMul;
}

/** Plantitas que el charco tiene debajo: el agua queda en el suelo, entre ellas. */
const LOW_PLANT = /(?:^|_)(?:grass|fern|dry_grass|tallgrass|poppy|dandelion|tulip|orchid|allium|bluet|daisy|cornflower|lily_of_the_valley|wildflowers|flower|bush|petals|leaf_litter)$/;
/** Superficies donde no se forma un charco (agua, hojas, cosas delgadas o que no son suelo). */
const NO_PUDDLE =
  /(?:water|lava|leaves|pane|fence|wall|torch|lantern|snow_layer|carpet|rail|button|lever|sign|banner|chain|bars|ladder|vine|door|trapdoor|slab|stairs|cactus|bamboo|sugar_cane|kelp|seagrass|lily_pad|candle|head|skull|pointed_dripstone)/;

/**
 * Dónde queda un charco sobre la columna cuyo bloque de más arriba es `typeId`: 1 = encima del
 * bloque, 0 = en el suelo bajo una plantita, undefined = ahí no se forma.
 */
export function puddleLift(typeId: string): 0 | 1 | undefined {
  const name = typeId.slice(typeId.indexOf(":") + 1);
  if (LOW_PLANT.test(name)) return 0;
  if (NO_PUDDLE.test(name)) return undefined;
  return 1;
}

/** Gotas por ráfaga de cada tipo: llovizna cuando llueve poco, aguacero cuando llueve fuerte. */
export function rainMix(rain: number, qualityMultiplier: number): { drizzle: number; rain: number } {
  const drizzle = Math.round(DRIZZLE_PER_BURST * Math.min(1, Math.max(0, rain) / 0.3) * drizzleShare(rain) * qualityMultiplier);
  return { drizzle: Math.max(0, drizzle), rain: rainBurstCount(downpour(rain), qualityMultiplier) };
}
