import type { IntensityProfile } from "./intensity.ts";
import { range, type Rng } from "./random.ts";

export type Phase = "nubes" | "llovizna" | "tormenta" | "alejandose" | "terminada";

export const PHASE_ORDER: readonly Phase[] = ["nubes", "llovizna", "tormenta", "alejandose", "terminada"];

export interface PhaseInfo {
  readonly phase: Phase;
  /** Avance dentro de la fase actual, 0..1. */
  readonly phaseProgress: number;
  /** Avance de toda la tormenta, 0..1. */
  readonly totalProgress: number;
  /** Actividad eléctrica, 0..1 (multiplica rayos y relámpagos). */
  readonly strength: number;
  /** Oscuridad del cielo y de la niebla, 0..1. */
  readonly darkness: number;
  /** Cuánto del cielo cubre el frente de nubes, 0..1 (crece al llegar, baja al alejarse). */
  readonly cover: number;
  /** Lluvia, 0..1 (llovizna ~0.15-0.5, aguacero 1). */
  readonly rain: number;
  /** Viento, 0..1 (antes de multiplicar por la fuerza de la tormenta). */
  readonly wind: number;
}

export type FogLevel = 0 | 1 | 2 | 3 | 4 | 5 | 6;

/** Fracción inicial de la fase "tormenta" en la que todo sube hasta el máximo. */
const RAMP = 0.15;
/** Por debajo de esta fuerza ya no caen rayos a tierra. */
const MIN_STRIKE_STRENGTH = 0.15;
/** En la llovizna los rayos son más raros (multiplica la espera) y caen lejos. */
const DRIZZLE_STRIKE_SLOWDOWN = 2;
const DRIZZLE_STRIKE_MIN_RADIUS = 30;

function durations(p: IntensityProfile): readonly number[] {
  return [p.cloudsTicks, p.drizzleTicks, p.stormTicks, p.leavingTicks];
}

export function totalTicks(p: IntensityProfile): number {
  return p.cloudsTicks + p.drizzleTicks + p.stormTicks + p.leavingTicks;
}

/** Tick (desde el inicio de la tormenta) en que empieza una fase. */
export function phaseStart(phase: Phase, p: IntensityProfile): number {
  const idx = PHASE_ORDER.indexOf(phase);
  return durations(p)
    .slice(0, idx)
    .reduce((a, b) => a + b, 0);
}

/** Para "Adelantar fase": el tick donde empieza la fase que sigue a la actual. */
export function nextPhaseElapsed(elapsed: number, p: IntensityProfile): number {
  const total = totalTicks(p);
  let start = 0;
  for (const d of durations(p)) {
    start += d;
    if (elapsed < start) return start;
  }
  return total;
}

function info(
  phase: Phase,
  phaseProgress: number,
  totalProgress: number,
  v: { strength: number; darkness: number; cover: number; rain: number; wind: number },
): PhaseInfo {
  return { phase, phaseProgress, totalProgress, ...v };
}

export function phaseAt(elapsed: number, p: IntensityProfile): PhaseInfo {
  const t = Math.max(0, elapsed);
  const total = totalTicks(p);
  const totalProgress = Math.min(1, t / total);
  const dark = p.maxDarkness;
  const [clouds, drizzle, storm, leaving] = durations(p) as [number, number, number, number];
  if (t < clouds) {
    const k = t / clouds;
    return info("nubes", k, totalProgress, { strength: 0.2 * k, darkness: 0.45 * k * dark, cover: k, rain: 0, wind: 0.15 + 0.25 * k });
  }
  if (t < clouds + drizzle) {
    const k = (t - clouds) / drizzle;
    return info("llovizna", k, totalProgress, {
      strength: 0.25 + 0.25 * k,
      darkness: (0.45 + 0.25 * k) * dark,
      cover: 1,
      rain: 0.15 + 0.35 * k,
      wind: 0.4 + 0.3 * k,
    });
  }
  if (t < clouds + drizzle + storm) {
    const k = (t - clouds - drizzle) / storm;
    const ramp = Math.min(1, k / RAMP);
    return info("tormenta", k, totalProgress, {
      strength: 0.6 + 0.4 * ramp,
      darkness: (0.85 + 0.15 * ramp) * dark,
      cover: 1,
      rain: 0.75 + 0.25 * ramp,
      wind: 0.75 + 0.25 * ramp,
    });
  }
  if (t < total) {
    const k = (t - clouds - drizzle - storm) / leaving;
    return info("alejandose", k, totalProgress, {
      strength: 1 - k,
      darkness: 0.85 * (1 - k) * dark,
      cover: 1 - k,
      rain: Math.max(0, 0.8 * (1 - k / 0.85)),
      wind: 0.1 + 0.7 * (1 - k),
    });
  }
  return info("terminada", 1, 1, { strength: 0, darkness: 0, cover: 0, rain: 0, wind: 0 });
}

/** Seis niveles de niebla según la oscuridad del cielo (0 = sin niebla). */
export function fogLevelFor(i: PhaseInfo): FogLevel {
  if (i.phase === "terminada" || i.darkness < 0.06) return 0;
  return Math.min(6, 1 + Math.floor(i.darkness * 6)) as FogLevel;
}

/** Ticks hasta el próximo rayo a tierra, o null si en este momento no deben caer. */
export function nextStrikeDelay(i: PhaseInfo, p: IntensityProfile, rng: Rng): number | null {
  if (i.phase === "nubes" || i.phase === "terminada") return null;
  if (i.strength < MIN_STRIKE_STRENGTH) return null;
  const [min, max] = p.strikeInterval;
  const slow = i.phase === "llovizna" ? DRIZZLE_STRIKE_SLOWDOWN : 1;
  return Math.round((range(rng, min, max) / i.strength) * slow);
}

/** Distancia (mín, máx) de los rayos alrededor del jugador: en la llovizna, siempre lejos. */
export function strikeRingFor(i: PhaseInfo, p: IntensityProfile): readonly [number, number] {
  if (i.phase !== "llovizna") return p.strikeRadius;
  return [DRIZZLE_STRIKE_MIN_RADIUS, Math.max(p.strikeRadius[1], DRIZZLE_STRIKE_MIN_RADIUS + 14)];
}

function phaseLength(phase: Phase, p: IntensityProfile): number {
  return durations(p)[PHASE_ORDER.indexOf(phase)] ?? 0;
}

/** Al cambiar la fuerza a media tormenta: misma fase y mismo avance dentro de ella. */
export function elapsedForIntensity(elapsed: number, from: IntensityProfile, to: IntensityProfile): number {
  const i = phaseAt(elapsed, from);
  if (i.phase === "terminada") return totalTicks(to);
  return phaseStart(i.phase, to) + Math.round(i.phaseProgress * phaseLength(i.phase, to));
}

/** Clima de Minecraft que acompaña cada momento de la tormenta. */
export type VanillaWeather = "despejado" | "lluvia" | "tormenta";

/** En la llovizna la lluvia vanilla empieza a la mitad; al alejarse se despeja al 60 %. */
const DRIZZLE_RAIN_FROM = 0.5;
const LEAVING_CLEAR_AT = 0.6;

export function vanillaWeather(i: PhaseInfo): VanillaWeather {
  switch (i.phase) {
    case "llovizna":
      return i.phaseProgress >= DRIZZLE_RAIN_FROM ? "lluvia" : "despejado";
    case "tormenta":
      return "tormenta";
    case "alejandose":
      return i.phaseProgress < LEAVING_CLEAR_AT ? "lluvia" : "despejado";
    default:
      return "despejado";
  }
}

/** Relámpagos entre nubes: desde la segunda mitad de las nubes y mientras a la tormenta le quede fuerza. */
const CLOUD_FLASH_FROM = 0.5;
const MIN_FLASH_STRENGTH = 0.05;

export function flashesAllowed(i: PhaseInfo): boolean {
  if (i.phase === "terminada") return false;
  if (i.phase === "nubes") return i.phaseProgress >= CLOUD_FLASH_FROM;
  return i.strength > MIN_FLASH_STRENGTH;
}
