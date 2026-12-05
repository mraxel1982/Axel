import { downpour, drizzleShare } from "./environment.ts";

/** Sonidos en bucle del ambiente (cada uno se repite encimado con fundido). */
export type LoopSound =
  | "llovizna"
  | "lluvia"
  | "lluviaTecho"
  | "granizo"
  | "granizoTecho"
  | "hojas"
  | "aullido"
  | "lluviaFuria"
  | "vientoHuracan"
  | "tornadoCerca";

/** Duración de cada archivo (tools/gen_sounds.py) en segundos. */
export const LOOP_SECONDS: Readonly<Record<LoopSound, number>> = {
  llovizna: 8,
  lluvia: 8,
  lluviaTecho: 8,
  granizo: 6,
  granizoTecho: 6,
  hojas: 5,
  aullido: 8,
  lluviaFuria: 8,
  vientoHuracan: 8,
  tornadoCerca: 6,
};

/** Los archivos entran y salen en ~1 s: se repiten antes de terminar para que no haya huecos. */
const OVERLAP_SECONDS = 1.2;

export function loopPeriodTicks(sound: LoopSound): number {
  return Math.round((LOOP_SECONDS[sound] - OVERLAP_SECONDS) * 20);
}

export interface LoopInput {
  /** Lluvia de la fase, 0..1. */
  readonly rain: number;
  /** Fuerza del viento, 0..~1.25. */
  readonly wind: number;
  /** Fuerza del granizo, 0..1. */
  readonly hail: number;
  /** Qué tanto hay árboles cerca (fracción de columnas revisadas con hojas), 0..1. */
  readonly leaves: number;
  readonly shelter: { readonly sheltered: boolean; readonly underground: boolean };
  /** Lluvia de huracán (ráfagas), 0..1. */
  readonly fury?: number;
  /** Qué tan cerca está el tornado más cercano, 0..1 (1 = encima). */
  readonly tornadoNear?: number;
}

/** Volumen de cada bucle para un jugador (0 = no suena). */
export function loopVolumes(i: LoopInput): Record<LoopSound, number> {
  const v: Record<LoopSound, number> = {
    llovizna: 0,
    lluvia: 0,
    lluviaTecho: 0,
    granizo: 0,
    granizoTecho: 0,
    hojas: 0,
    aullido: 0,
    lluviaFuria: 0,
    vientoHuracan: 0,
    tornadoCerca: 0,
  };
  const howl = i.wind > 0.6 ? Math.min(1, (i.wind - 0.6) / 0.6) : 0;
  const fury = Math.max(0, Math.min(1, i.fury ?? 0));
  const near = Math.max(0, Math.min(1, i.tornadoNear ?? 0));
  if (i.shelter.underground) {
    v.aullido = howl * 0.12;
    // El tren de carga pasando encima se oye (apagado) hasta en el sótano.
    v.tornadoCerca = near * 0.3;
    return v;
  }
  const drizzle = i.rain > 0 ? 0.7 * Math.min(1, i.rain / 0.3) * drizzleShare(i.rain) : 0;
  const heavy = downpour(i.rain);
  const pour = heavy > 0 ? 0.3 + 0.7 * heavy : 0;
  const hail = Math.max(0, Math.min(1, i.hail));
  const rustle = i.wind >= 0.35 ? 0.8 * Math.max(0, Math.min(1, i.leaves)) * Math.min(1, i.wind) : 0;
  if (i.shelter.sheltered) {
    v.llovizna = drizzle * 0.5;
    v.lluvia = pour * 0.35;
    v.lluviaTecho = Math.min(1, pour + 0.5 * fury);
    v.granizo = hail * 0.3;
    v.granizoTecho = hail;
    v.hojas = rustle * 0.4;
    v.aullido = howl * 0.45;
    v.lluviaFuria = fury * 0.35;
    v.vientoHuracan = fury * 0.9 * 0.5;
    v.tornadoCerca = near * 0.8;
  } else {
    v.llovizna = drizzle;
    v.lluvia = pour;
    v.granizo = hail;
    v.hojas = rustle;
    v.aullido = howl;
    v.lluviaFuria = fury;
    v.vientoHuracan = fury * 0.9;
    v.tornadoCerca = near;
  }
  return v;
}
