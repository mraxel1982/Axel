type Rgb = readonly [number, number, number];

const DEFAULT_GREEN: Rgb = [0.33, 0.55, 0.18];

/** Color aproximado de las hojas de cada árbol (en el juego dependen también del bioma). */
const COLORS: readonly (readonly [string, Rgb])[] = [
  ["pale_oak", [0.6, 0.64, 0.56]],
  ["dark_oak", [0.24, 0.44, 0.12]],
  ["oak", DEFAULT_GREEN],
  ["birch", [0.5, 0.65, 0.3]],
  ["spruce", [0.22, 0.38, 0.22]],
  ["jungle", [0.25, 0.6, 0.14]],
  ["acacia", [0.42, 0.56, 0.16]],
  ["mangrove", [0.36, 0.56, 0.2]],
  ["cherry", [0.95, 0.66, 0.8]],
  ["azalea_leaves_flowered", [0.62, 0.52, 0.62]],
  ["azalea", [0.4, 0.6, 0.25]],
];

/** Color (r, g, b en 0..1) de las hojas de un bloque de hojas, o undefined si no es de hojas. */
export function leafColor(typeId: string): Rgb | undefined {
  const id = typeId.slice(typeId.indexOf(":") + 1);
  if (!id.includes("leaves")) return undefined;
  for (const [name, rgb] of COLORS) if (id.includes(name)) return rgb;
  return DEFAULT_GREEN;
}

const GRASS = new Set(["short_grass", "tall_grass", "tallgrass", "fern", "large_fern", "short_dry_grass", "tall_dry_grass"]);

/** Pasto alto o helechos: de ahí salen briznas con el viento. */
export function isGrassPlant(typeId: string): boolean {
  return GRASS.has(typeId.slice(typeId.indexOf(":") + 1));
}

/** Con menos viento que esto no vuelan hojas. */
export const MIN_LEAF_WIND = 0.35;
/** Radio (bloques) en el que se buscan árboles y pasto alrededor del jugador. */
export const LEAF_SAMPLE_RADIUS = 14;

/** Columnas que se revisan cada medio segundo buscando hojas o pasto. */
export function leafColumns(qualityMul: number): number {
  return Math.max(1, Math.round(4 * qualityMul));
}

/** Hojas que se desprenden de una copa encontrada (0 si casi no hay viento). */
export function leafCount(wind: number, qualityMul: number): number {
  if (wind < MIN_LEAF_WIND) return 0;
  return Math.max(1, Math.round((1 + 4 * Math.min(1, wind)) * qualityMul));
}

/** Color de las briznas de pasto (en el juego cambia con el bioma; este es un verde medio). */
export const GRASS_COLOR: Rgb = [0.42, 0.62, 0.22];
