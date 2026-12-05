import { SKY_RADIUS } from "./clouds.ts";
import type { FogLevel, PhaseInfo } from "./phases.ts";
import { int, range, type Rng } from "./random.ts";
import { coreRadius, type Vec3, type VecXZ } from "./tornado.ts";

// ----------------------------------------------------------------------------- destellos de transformador

/** Cada tornado en el suelo revienta un "transformador" cada 5-12 s (ticks)... */
const POWER_FLASH_GAP: readonly [number, number] = [100, 240];
/** ...y, si arranca un bloque de construcción, la siguiente ráfaga llega en 3-12 ticks. */
const POWER_FLASH_HURRY: readonly [number, number] = [3, 12];
/** Ticks entre los destellos de una misma ráfaga. */
const BURST_GAP: readonly [number, number] = [3, 8];
/** Los destellos se ven y se oyen hasta aquí (bloques). */
export const POWER_FLASH_VIEW = 160;
/** A esta distancia o menos el chasquido suena completo. */
const POWER_FLASH_FULL = 24;
const POWER_FLASH_QUIET = 0.15;

export function nextPowerFlash(now: number, rng: Rng): number {
  return now + int(rng, POWER_FLASH_GAP[0], POWER_FLASH_GAP[1]);
}

/** Arrancó un bloque de construcción: la siguiente ráfaga se adelanta (nunca se atrasa). */
export function hurryPowerFlash(next: number, now: number, rng: Rng): number {
  return Math.min(next, now + int(rng, POWER_FLASH_HURRY[0], POWER_FLASH_HURRY[1]));
}

/** Ticks de cada destello de una ráfaga, desde la ráfaga: 1 a 3, con 3-8 ticks entre uno y otro. */
export function powerFlashBurst(rng: Rng): number[] {
  const r = rng.next();
  const n = r < 0.4 ? 1 : r < 0.75 ? 2 : 3;
  const ticks = [0];
  for (let i = 1; i < n; i++) ticks.push(ticks[i - 1]! + int(rng, BURST_GAP[0], BURST_GAP[1]));
  return ticks;
}

/** Dónde revienta: alrededor de la base, entre medio y 1.6 núcleos del centro, a poca altura. */
export function powerFlashPoint(base: Vec3, scale: number, rng: Rng): Vec3 {
  const a = range(rng, 0, Math.PI * 2);
  const r = range(rng, 0.5, 1.6) * coreRadius(scale);
  return { x: base.x + Math.cos(a) * r, y: base.y + 1 + range(rng, 0, 4 * scale), z: base.z + Math.sin(a) * r };
}

export interface Rgb {
  readonly r: number;
  readonly g: number;
  readonly b: number;
}

/** Casi siempre azul-verde (el color de un transformador que revienta); a veces azul-violeta. */
export function powerFlashColor(rng: Rng): Rgb {
  if (rng.next() < 0.8) return { r: range(rng, 0.25, 0.5), g: 1, b: range(rng, 0.75, 0.95) };
  return { r: range(rng, 0.5, 0.65), g: range(rng, 0.55, 0.7), b: 1 };
}

/** Bloques de construcción (casas, cercas, ventanas): si el tornado arranca uno, revienta algo pronto. */
export function isBuildingBlock(cat: string): boolean {
  return cat === "madera" || cat === "metal" || cat === "vidrio" || cat === "lana";
}

/** Volumen del chasquido: completo hasta 24 bloques, baja hasta 0.15 a 160 y nada más lejos. */
export function powerFlashVolume(distance: number): number {
  if (distance > POWER_FLASH_VIEW) return 0;
  if (distance <= POWER_FLASH_FULL) return 1;
  return 1 - (1 - POWER_FLASH_QUIET) * ((distance - POWER_FLASH_FULL) / (POWER_FLASH_VIEW - POWER_FLASH_FULL));
}

// ----------------------------------------------------------------------------- neblina de polvo

export type DustLevel = 0 | 1 | 2 | 3;

/** Escalones de la neblina de polvo (tornadoNearLevel: unos 52, 37 y 22 bloques)... */
const DUST_STEPS: readonly number[] = [0.3, 0.55, 0.8];
/** ...y para bajar de uno hay que quedar este tanto abajo de él (así no parpadea en el límite). */
const DUST_HYSTERESIS = 0.05;

/**
 * Polvo según qué tan cerca está el tornado (`near` = tornadoNearLevel, 1 encima, 0 a 70 bloques).
 * `previous` es el nivel que ya tenía el jugador.
 */
export function dustFogLevel(near: number, underground: boolean, previous: DustLevel = 0): DustLevel {
  if (underground) return 0;
  let level = 0;
  DUST_STEPS.forEach((step, i) => {
    if (near >= step - (previous > i ? DUST_HYSTERESIS : 0)) level = i + 1;
  });
  return level as DustLevel;
}

export type FogPick =
  | { readonly kind: "tormenta"; readonly level: Exclude<FogLevel, 0> }
  | { readonly kind: "tornado" }
  | { readonly kind: "polvo"; readonly level: Exclude<FogLevel, 0>; readonly dust: Exclude<DustLevel, 0> };

/**
 * Qué niebla le toca: el polvo de un tornado cercano gana (en la versión de la oscuridad de la
 * tormenta), luego la verdosa de la calma, luego la de la tormenta. undefined = ninguna.
 */
export function fogChoice(level: FogLevel, calm: boolean, dust: DustLevel): FogPick | undefined {
  if (dust > 0) return { kind: "polvo", level: level > 0 ? (level as Exclude<FogLevel, 0>) : 1, dust: dust as Exclude<DustLevel, 0> };
  if (level === 0) return undefined;
  if (calm) return { kind: "tornado" };
  return { kind: "tormenta", level };
}

// ----------------------------------------------------------------------------- pared de lluvia

/** La lluvia cuelga tanto detrás del borde de las nubes (en fracciones del radio del cielo)... */
const WALL_BEHIND_EDGE = 0.25;
/** ...y solo se dibuja entre 40 y 160 bloques (más cerca ya está por llegar la llovizna). */
const WALL_RANGE: readonly [number, number] = [40, 160];
const WALL_DEPTH = 8;
const WALL_SIDE = 90;
const WALL_PER_CALL = 3;

/**
 * Cortinas de la pared de lluvia, como desplazamientos desde el jugador. Mientras llegan las nubes
 * cuelgan detrás del frente, contra el viento; mientras se aleja, detrás del borde de atrás, a favor
 * del viento. 3 por llamada en calidad Normal (más con más calidad).
 */
export function rainWallPoints(info: PhaseInfo, windAngle: number, qualityMul: number, rng: Rng): VecXZ[] {
  let along: number;
  if (info.phase === "nubes") along = -(-1 + 2 * info.cover - WALL_BEHIND_EDGE) * SKY_RADIUS;
  else if (info.phase === "alejandose") along = (1 - 2 * info.cover + WALL_BEHIND_EDGE) * SKY_RADIUS;
  else return [];
  if (along < WALL_RANGE[0] || along > WALL_RANGE[1]) return [];
  const sign = info.phase === "nubes" ? -1 : 1;
  const n = Math.max(1, Math.min(6, Math.round(WALL_PER_CALL * qualityMul)));
  const c = Math.cos(windAngle);
  const s = Math.sin(windAngle);
  const points: VecXZ[] = [];
  for (let i = 0; i < n; i++) {
    const a = sign * (along + range(rng, -WALL_DEPTH, WALL_DEPTH));
    const side = range(rng, -WALL_SIDE, WALL_SIDE);
    points.push({ x: a * c - side * s, z: a * s + side * c });
  }
  return points;
}

// ----------------------------------------------------------------------------- arcoíris y rayos de sol

/** Qué tanto sale el sol: nada hasta la mitad de "Se aleja", completo desde el 75 %. */
export function afterStormLight(info: PhaseInfo): number {
  if (info.phase !== "alejandose") return 0;
  return Math.max(0, Math.min(1, (info.phaseProgress - 0.45) / 0.3));
}

/** Hacia dónde está el sol (dirección horizontal unitaria) y qué tan alto (grados). */
export interface SunView {
  readonly x: number;
  readonly z: number;
  readonly elevation: number;
}

/**
 * El sol según la hora del mundo (0 = amanecer, 6000 = mediodía, 12000 = atardecer): sale por el
 * este (+x) y se mete por el oeste. undefined de noche.
 */
export function sunAt(timeOfDay: number): SunView | undefined {
  const t = ((timeOfDay % 24000) + 24000) % 24000;
  if (t > 12000) return undefined;
  return { x: t < 6000 ? 1 : -1, z: 0, elevation: Math.sin((Math.PI * t) / 12000) * 90 };
}

/** El arcoíris se dibuja a esta distancia del jugador (bloques; más lejos lo taparía la niebla). */
export const RAINBOW_DISTANCE = 80;

/** Centro del arcoíris respecto a los ojos del jugador: del lado contrario al sol, más bajo si el sol está alto. */
export function rainbowPlacement(sun: SunView): { dx: number; dz: number; dy: number } {
  return { dx: -sun.x * RAINBOW_DISTANCE, dz: -sun.z * RAINBOW_DISTANCE, dy: -6 - 22 * Math.sin((sun.elevation * Math.PI) / 180) };
}

/** Un haz de sol entre las nubes: a 25-70 bloques, del lado del sol (±70°). */
export function sunRayPoint(sun: SunView, rng: Rng): VecXZ {
  const a = Math.atan2(sun.z, sun.x) + range(rng, -1, 1) * ((70 * Math.PI) / 180);
  const r = range(rng, 25, 70);
  return { x: Math.cos(a) * r, z: Math.sin(a) * r };
}
