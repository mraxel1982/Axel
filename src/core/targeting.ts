import { chance, pick, range, type Rng } from "./random.ts";

export interface ColumnSample {
  readonly x: number;
  readonly y: number;
  readonly z: number;
}

/** Daño de un rayo (además prende fuego) a quien esté a cielo abierto dentro de STRIKE_RADIUS. */
export const STRIKE_DAMAGE = 7;
export const STRIKE_RADIUS = 3;

/** Velocidad del sonido: 343 m/s = 17.15 bloques por tick. */
export const SOUND_BLOCKS_PER_TICK = 17.15;

/** El rayo busca lo más alto: devuelve la columna más alta (empates al azar). */
export function pickTallest(samples: readonly ColumnSample[], rng: Rng): ColumnSample | undefined {
  if (samples.length === 0) return undefined;
  let maxY = -Infinity;
  for (const s of samples) maxY = Math.max(maxY, s.y);
  return pick(rng, samples.filter((s) => s.y === maxY));
}

/** Retraso del trueno: primero se ve el rayo, luego se oye. */
export function thunderDelayTicks(distance: number): number {
  if (!(distance > 0)) return 0;
  return Math.min(200, Math.round(distance / SOUND_BLOCKS_PER_TICK));
}

export function thunderVolume(distance: number): number {
  const d = Math.max(0, distance);
  return Math.max(0.12, 1 / (1 + d / 48));
}

export interface StrikeFeedback {
  readonly flash: boolean;
  readonly shake: number;
  readonly crack: boolean;
}

/** Qué siente un jugador según qué tan lejos cayó el rayo. */
export function strikeFeedback(distance: number): StrikeFeedback {
  return {
    flash: distance <= 16,
    shake: distance <= 12 ? 0.6 : distance <= 36 ? 0.25 : 0,
    crack: distance <= 48,
  };
}

/** Punto uniforme dentro del anillo [minR, maxR] alrededor de `center`. */
export function randomPointInRing(
  center: { readonly x: number; readonly z: number },
  minR: number,
  maxR: number,
  rng: Rng,
): { x: number; z: number } {
  const r = Math.sqrt(range(rng, minR * minR, maxR * maxR));
  const angle = range(rng, 0, Math.PI * 2);
  return { x: center.x + r * Math.cos(angle), z: center.z + r * Math.sin(angle) };
}

export interface PlayerExposure {
  /** Nada entre el jugador y el cielo. */
  readonly exposed: boolean;
  /** Survival o aventura. */
  readonly vulnerable: boolean;
  readonly lastHitTick?: number | undefined;
}

/** ¿Este rayo va directo al jugador? */
export function shouldStrikePlayer(
  p: PlayerExposure,
  now: number,
  probability: number,
  rng: Rng,
  cooldownTicks = 600,
): boolean {
  if (!p.exposed || !p.vulnerable) return false;
  if (p.lastHitTick !== undefined && now - p.lastHitTick < cooldownTicks) return false;
  return chance(rng, probability);
}
