import type { IntensityProfile } from "./intensity.ts";
import type { PhaseInfo } from "./phases.ts";
import { int, range, type Rng } from "./random.ts";

/** Máxima distancia horizontal de un emisor al jugador: más lejos el chunk puede no simularse. */
export const MAX_EMITTER_DISTANCE = 46;
/** Radio del cielo nublado alrededor de cada jugador. */
export const SKY_RADIUS = 120;
/** Al entrar al mundo o reanudar, el cielo se llena así de más rápido... */
export const JOIN_BOOST = 5;
/** ...durante estos ticks. */
export const JOIN_BOOST_TICKS = 200;
/** Cada cuánto se revisan las cortinas de lluvia lejanas de cada jugador. */
export const CURTAIN_INTERVAL_TICKS = 60;
/** Distancia (bloques) de las cortinas de lluvia. */
export const CURTAIN_DISTANCE: readonly [number, number] = [60, 110];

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

/** Las nubes vanilla están en y=128: el techo siempre queda abajo para taparlas. */
const VANILLA_CLOUDS_Y = 128;

/** Altura del techo de nubes: 16 bloques arriba de la base de las nubes, siempre abajo de y=128. */
export function deckY(cloudBase: number): number {
  return Math.min(VANILLA_CLOUDS_Y - 1, cloudBase + 16);
}

/** Láminas del techo de nubes por segundo (la cobertura la decide cloudCovers, como las nubes). */
export function deckSheetsPerSecond(info: PhaseInfo, qualityMul: number): number {
  if (info.phase === "terminada") return 0;
  return 2.4 * qualityMul;
}

/** Jirones (pedazos de nube bajos que corren con el viento) por segundo: desde la llovizna. */
export function scudPerSecond(info: PhaseInfo, qualityMul: number): number {
  switch (info.phase) {
    case "llovizna":
      return 0.8 * qualityMul * Math.max(0.3, info.rain);
    case "tormenta":
      return 2.2 * qualityMul * Math.max(0.4, info.strength);
    case "alejandose":
      return 2.2 * qualityMul * info.cover;
    default:
      return 0;
  }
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

export interface SkyPlacement {
  /** Emisor, relativo al jugador (siempre a MAX_EMITTER_DISTANCE o menos). */
  readonly ex: number;
  readonly ez: number;
  /** Lo que falta para llegar al punto: se lo suma la partícula (variables ox, oz). */
  readonly ox: number;
  readonly oz: number;
}

/** Separa un punto del cielo (relativo al jugador) en un emisor cercano más un desplazamiento. */
export function splitForEmitter(dx: number, dz: number, maxEmitter = MAX_EMITTER_DISTANCE): SkyPlacement {
  const d = Math.hypot(dx, dz);
  if (d <= maxEmitter) return { ex: dx, ez: dz, ox: 0, oz: 0 };
  const k = maxEmitter / d;
  return { ex: dx * k, ez: dz * k, ox: dx * (1 - k), oz: dz * (1 - k) };
}

export interface CloudCluster {
  /** Bolas de nube en el racimo. */
  readonly count: number;
  /** Medio ancho del racimo (bloques). */
  readonly spread: number;
  /** Medio tamaño de cada bola (bloques). */
  readonly size: number;
  readonly alpha: number;
  /** Segundos de vida. */
  readonly life: number;
  /** Gris al nacer (0 negro, 1 blanco). */
  readonly shade: number;
}

export function cloudCluster(info: PhaseInfo, rng: Rng): CloudCluster {
  const [lo, hi] = cloudLifeRange(info);
  const shade = Math.max(0, Math.min(1, cloudShade(info.darkness) + range(rng, -0.04, 0.04)));
  return {
    count: int(rng, 4, 7),
    spread: range(rng, 9, 15),
    size: range(rng, 7, 14),
    alpha: info.phase === "nubes" ? 0.8 : 0.92,
    life: range(rng, lo, hi),
    shade,
  };
}

/** Fuerza del viento ahora (0..~1.25): la de la fase por la de la intensidad. */
export function windSpeed(p: IntensityProfile, info: PhaseInfo): number {
  return p.windScale * info.wind;
}

/** Bloques por segundo que avanzan las nubes con el viento. */
export function cloudDriftSpeed(wind: number): number {
  return 1 + 2.5 * Math.max(0, wind);
}

/** Cortinas de lluvia lejanas que aparecen en cada revisión (cada 3 s por jugador). */
export function curtainCount(info: PhaseInfo, qualityMul: number, rng: Rng): number {
  if (info.rain < 0.3) return 0;
  const expected = 1.6 * info.rain * qualityMul;
  const n = Math.floor(expected);
  return n + (rng.next() < expected - n ? 1 : 0);
}
