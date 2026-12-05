import { chance, int, range, type Rng } from "./random.ts";
import type { Destruction, Quality } from "./settings.ts";
import { isNatural, type BlockCategory, type Vec3, type VecXZ } from "./tornado.ts";

/**
 * El Apagón: al terminar la tormenta se va la luz, una voz habla, se ríe, suena una alarma y una sombra
 * con ojos que brillan persigue al jugador 2 minutos rompiendo todo. Aquí va la lógica pura (probada);
 * lo de Minecraft está en `src/mc/blackout.ts` y `src/mc/shadow.ts`.
 */

export type ShadowKind = "normal" | "enojado";

/** La enojada sale 1 de cada 10 veces. */
export const ANGRY_CHANCE = 0.1;

export function rollKind(rng: Rng): ShadowKind {
  return chance(rng, ANGRY_CHANCE) ? "enojado" : "normal";
}

// ----------------------------------------------------------------------------- línea de tiempo

export interface IntroTimeline {
  /** Parpadeos negros mientras se muere la luz. */
  readonly flickers: readonly number[];
  /** El clac del interruptor: negro de golpe (y, tapado por el negro, noche, niebla y oscuridad). */
  readonly cut: number;
  /** «La tormenta se fue...»: se abren los ojos. */
  readonly voice: number;
  /** «...pero yo no.»: los ojos se entrecierran. Cae a los 2.4 s del sonido de la voz. */
  readonly voicePart2: number;
  /** La risa. */
  readonly laugh: number;
  /** Cada «ja», en ticks desde `laugh` (así está hecha la risa en `tools/snd_apagon.py`). */
  readonly laughBeats: readonly number[];
  /** Los «ja» fuertes: destello rojo oscuro (ticks desde `laugh`). */
  readonly laughFlashes: readonly number[];
  /** Se cierran los ojos: negro. */
  readonly laughEnd: number;
  /** La alarma. */
  readonly alarm: number;
  /** Destellos rojos con los primeros gritos de la sirena (ticks desde `alarm`; uno cada 11 ticks). */
  readonly alarmPulses: readonly number[];
  /** Título «EL APAGÓN» / «Corre.». */
  readonly title: number;
  /** Empieza la persecución. */
  readonly chase: number;
}

/** Ticks desde que empieza el Apagón (20 = 1 s). Van sincronizados con los sonidos de `snd_apagon.py`. */
export const INTRO: IntroTimeline = {
  flickers: [0, 7, 14],
  cut: 26,
  voice: 60,
  voicePart2: 108,
  laugh: 124,
  laughBeats: [0, 6, 12, 17, 22, 26, 30, 34],
  laughFlashes: [0, 12, 22, 34],
  laughEnd: 188,
  alarm: 194,
  alarmPulses: [8, 19, 30, 41],
  title: 206,
  chase: 232,
};

/** La persecución dura 2 minutos. */
export const CHASE_TICKS = 2400;
/** La alarma (6.05 s = 11 gritos de 11 ticks) se repite entera. */
export const ALARM_EVERY = 121;
/** El zumbido de la normal (8 s) y el rugido de la enojada (6 s) se repiten. */
export const HUM_EVERY = 160;
export const ROAR_EVERY = 120;

// ----------------------------------------------------------------------------- pantalla

export interface FadeColor {
  readonly red: number;
  readonly green: number;
  readonly blue: number;
}

export interface Fade {
  readonly color: FadeColor;
  readonly fadeInTime: number;
  readonly holdTime: number;
  readonly fadeOutTime: number;
}

export type FadeName = "flicker" | "cut" | "laughFlash" | "eyesClose" | "alarmPulse" | "scare" | "survive";

const BLACK: FadeColor = { red: 0, green: 0, blue: 0 };
const DARK_RED: FadeColor = { red: 0.3, green: 0, blue: 0 };
const BLOOD_RED: FadeColor = { red: 0.35, green: 0, blue: 0 };

/**
 * Los únicos fundidos de pantalla del Apagón: negro o rojo oscuro (nunca blanco ni azul, la falla de la
 * v3.0.0). Segundos; cada tramo dura 10 s o menos.
 */
export const FADES: Readonly<Record<FadeName, Fade>> = {
  /** Parpadeo de la luz (también cuando la criatura está cerca). */
  flicker: { color: BLACK, fadeInTime: 0.03, holdTime: 0.08, fadeOutTime: 0.12 },
  /** Se va la luz: negro de golpe que se levanta a los ~2.5 s del inicio. */
  cut: { color: BLACK, fadeInTime: 0.05, holdTime: 1.0, fadeOutTime: 0.35 },
  laughFlash: { color: DARK_RED, fadeInTime: 0.04, holdTime: 0.06, fadeOutTime: 0.3 },
  eyesClose: { color: BLACK, fadeInTime: 0.12, holdTime: 0.25, fadeOutTime: 0.35 },
  alarmPulse: { color: BLOOD_RED, fadeInTime: 0.08, holdTime: 0.05, fadeOutTime: 0.3 },
  /** Después del susto: negro. */
  scare: { color: BLACK, fadeInTime: 0.05, holdTime: 2.0, fadeOutTime: 1.2 },
  /** Vuelve la luz: un negro corto que tapa el cambio de hora y se abre despacio. */
  survive: { color: BLACK, fadeInTime: 0.15, holdTime: 0.5, fadeOutTime: 1.6 },
};

// ----------------------------------------------------------------------------- la criatura

export interface ShadowParams {
  /** Velocidad normal (bloques/s; correr = 5.6). */
  readonly base: number;
  /** Velocidad de los arranques de golpe. */
  readonly lunge: number;
  /** Velocidad para alcanzar a quien está lejos (más de CATCH_UP_DISTANCE). */
  readonly catchUp: number;
  /** Cuánto dura un arranque (ticks). */
  readonly lungeTicks: number;
  /** Ticks entre arranques. */
  readonly lungeGap: readonly [number, number];
  /** A esta distancia (bloques) te atrapa. */
  readonly catchRadius: number;
  /** Radio de lo que rompe a su paso. */
  readonly breakRadius: number;
  /** Escombros que avienta por tick (como máximo). */
  readonly debrisPerTick: number;
  /** Tamaño del modelo. */
  readonly scale: number;
  /** Temblor máximo cuando está cerca. */
  readonly shakeMax: number;
}

export const SHADOW: Readonly<Record<ShadowKind, ShadowParams>> = {
  normal: { base: 4.9, lunge: 8.5, catchUp: 9, lungeTicks: 12, lungeGap: [140, 260], catchRadius: 1.8, breakRadius: 2.4, debrisPerTick: 2, scale: 1, shakeMax: 0.22 },
  enojado: { base: 6.3, lunge: 10.5, catchUp: 12, lungeTicks: 14, lungeGap: [100, 180], catchRadius: 2.4, breakRadius: 3.4, debrisPerTick: 4, scale: 1.3, shakeMax: 0.32 },
};

/** Los primeros 3 s de la persecución va a la mitad: da tiempo de echarse a correr. */
export const WARMUP_TICKS = 60;
/** Más lejos que esto, acelera para alcanzarte. */
export const CATCH_UP_DISTANCE = 40;
/** Más lejos que esto, desaparece y reaparece a ~50 bloques... */
export const BLINK_DISTANCE = 90;
/** ...pero no más de una vez cada 10 s. */
export const BLINK_COOLDOWN = 200;
/** Solo cambia de víctima si otro jugador está así de más cerca (bloques). */
export const VICTIM_SWITCH_MARGIN = 15;
/** Aparece a esta distancia frente a la víctima. */
export const SPAWN_AHEAD = 55;
/** Sin nadie a quien perseguir durante 10 s, el Apagón se acaba. */
export const NO_VICTIM_TICKS = 200;

/** Bloques por tick. */
export function chaseSpeed(kind: ShadowKind, distance: number, lunging: boolean, chaseTick: number): number {
  const p = SHADOW[kind];
  const perSecond = distance > CATCH_UP_DISTANCE ? p.catchUp : lunging ? p.lunge : p.base;
  return (perSecond * (chaseTick < WARMUP_TICKS ? 0.5 : 1)) / 20;
}

/** Tick del siguiente arranque. */
export function nextLunge(now: number, kind: ShadowKind, rng: Rng): number {
  const [min, max] = SHADOW[kind].lungeGap;
  return now + int(rng, min, max);
}

/** Avanza `step` bloques en línea recta hacia `to`, sin pasarse. */
export function stepToward(from: Vec3, to: Vec3, step: number): Vec3 {
  const dx = to.x - from.x;
  const dy = to.y - from.y;
  const dz = to.z - from.z;
  const d = Math.hypot(dx, dy, dz);
  if (d <= step) return { x: to.x, y: to.y, z: to.z };
  const k = step / d;
  return { x: from.x + dx * k, y: from.y + dy * k, z: from.z + dz * k };
}

export function shouldBlink(distance: number, now: number, lastBlink: number | undefined): boolean {
  return distance > BLINK_DISTANCE && (lastBlink === undefined || now - lastBlink >= BLINK_COOLDOWN);
}

function unitXZ(v: VecXZ): VecXZ | undefined {
  const d = Math.hypot(v.x, v.z);
  return d < 1e-6 ? undefined : { x: v.x / d, z: v.z / d };
}

const DEG = Math.PI / 180;

/**
 * Dónde reaparece, respecto a la víctima: a 45-55 bloques; 60 % de las veces detrás (±50°) y 40 %
 * enfrente (±40°). `heading` es hacia dónde va o mira la víctima.
 */
export function blinkOffset(heading: VecXZ, rng: Rng): VecXZ {
  const h = unitXZ(heading) ?? { x: 0, z: 1 };
  const base = Math.atan2(h.z, h.x);
  const angle = chance(rng, 0.6) ? base + Math.PI + range(rng, -50, 50) * DEG : base + range(rng, -40, 40) * DEG;
  const r = range(rng, 45, 55);
  return { x: Math.cos(angle) * r, z: Math.sin(angle) * r };
}

export function isCaught(kind: ShadowKind, distance: number): boolean {
  return distance <= SHADOW[kind].catchRadius;
}

function dist(a: Vec3, b: Vec3): number {
  return Math.hypot(a.x - b.x, a.y - b.y, a.z - b.z);
}

/** El más cercano; la víctima de ahora se queda a menos que otro esté VICTIM_SWITCH_MARGIN más cerca. */
export function pickVictim(candidates: readonly { id: string; pos: Vec3 }[], from: Vec3, current?: string): string | undefined {
  let nearest: { id: string; d: number } | undefined;
  let mine: number | undefined;
  for (const c of candidates) {
    const d = dist(c.pos, from);
    if (!nearest || d < nearest.d) nearest = { id: c.id, d };
    if (c.id === current) mine = d;
  }
  if (!nearest) return undefined;
  return current !== undefined && mine !== undefined && mine <= nearest.d + VICTIM_SWITCH_MARGIN ? current : nearest.id;
}

/** Si te atrapa, mueres en survival y aventura; en creativo solo es el susto. */
export function isKillable(gameMode: string): boolean {
  const mode = gameMode.toLowerCase();
  return mode === "survival" || mode === "adventure";
}

/** Persigue a todos menos a los espectadores. */
export function canBeChased(gameMode: string): boolean {
  return gameMode.toLowerCase() !== "spectator";
}

// ----------------------------------------------------------------------------- ambiente

function clamp01(x: number): number {
  return Math.max(0, Math.min(1, x));
}

/** Qué tan cerca está, de 0 (a `far` o más) a 1 (a `close` o menos). */
function closeness(d: number, close: number, far: number): number {
  return clamp01((far - d) / (far - close));
}

/** Ticks entre latidos: 26 (lento) lejos, 7 (desbocado) a 6 bloques o menos. */
export function heartbeatGap(d: number): number {
  return Math.round(26 - 19 * closeness(d, 6, 70));
}

export function heartbeatVolume(d: number): number {
  return 0.35 + 0.65 * closeness(d, 6, 70);
}

/**
 * Volumen de su sonido (desde donde está): el zumbido de la normal se apaga lejos; el rugido de la
 * enojada se oye fuerte casi a cualquier distancia.
 */
export function creatureVolume(kind: ShadowKind, d: number): number {
  if (kind === "normal") return d > 110 ? 0 : 0.3 + 0.7 * closeness(d, 8, 110);
  return d > 160 ? 0 : 0.8 + 0.2 * closeness(d, 8, 160);
}

/** Temblor cuando está cerca: nada a más de 14 bloques, `shakeMax` a 3 o menos. */
export function proximityShake(kind: ShadowKind, d: number): number {
  return d > 14 ? 0 : SHADOW[kind].shakeMax * closeness(d, 3, 14);
}

/** Probabilidad (por revisión) de que la pantalla parpadee: nada a más de 30 bloques. */
export function flickerChance(kind: ShadowKind, d: number): number {
  return d > 30 ? 0 : (kind === "enojado" ? 0.5 : 0.35) * closeness(d, 4, 30);
}

/** Ticks hasta el siguiente susurro. */
export function whisperGap(kind: ShadowKind, rng: Rng): number {
  return kind === "enojado" ? int(rng, 120, 300) : int(rng, 200, 500);
}

/** Ticks hasta los siguientes ojos falsos. */
export function decoyGap(rng: Rng): number {
  return int(rng, 300, 600);
}

/** Dónde abren los ojos falsos, respecto al jugador: a 15-30 bloques y a 70° o más de la criatura. */
export function decoyOffset(towardShadow: VecXZ, rng: Rng): VecXZ {
  const base = Math.atan2(towardShadow.z, towardShadow.x);
  const angle = base + (chance(rng, 0.5) ? 1 : -1) * range(rng, 70, 180) * DEG;
  const r = range(rng, 15, 30);
  return { x: Math.cos(angle) * r, z: Math.sin(angle) * r };
}

/** Los ojos lejanos se dibujan a esta distancia de los ojos del jugador (bloques). */
export const PHANTOM_ANCHOR = 2.2;
/** Hasta esta distancia se ven los ojos de la criatura misma; más lejos, la niebla negra los tapa. */
export const CLEAR_VIEW: Readonly<Record<ShadowKind, number>> = { normal: 20, enojado: 24 };

/**
 * Ojos "fantasma": la niebla negra tapa a la criatura lejana, así que sus ojos se dibujan cerca del
 * jugador, en su dirección y del tamaño que tendrían a esa distancia (`scale` = tamaño aparente / real).
 * undefined si está a la vista.
 */
export function phantomEyes(eye: Vec3, target: Vec3, clear: number): { at: Vec3; scale: number } | undefined {
  const d = dist(eye, target);
  if (d <= clear) return undefined;
  const k = PHANTOM_ANCHOR / d;
  return {
    at: { x: eye.x + (target.x - eye.x) * k, y: eye.y + (target.y - eye.y) * k, z: eye.z + (target.z - eye.z) * k },
    scale: k,
  };
}

// ----------------------------------------------------------------------------- texto

/** "m:ss", redondeando hacia arriba (con 1 tick queda "0:01"). */
export function countdownLabel(ticksLeft: number): string {
  const s = Math.ceil(Math.max(0, ticksLeft) / 20);
  return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`;
}

/** Qué tanto se descompone el texto de la barra: nada a más de 25 bloques, la mitad a 5 o menos. */
export function glitchAmount(d: number): number {
  return d > 25 ? 0 : 0.5 * closeness(d, 5, 25);
}

const GLITCH_CHARS = ["▓", "▒", "░", "█"];

/**
 * Texto que falla: cada letra, con probabilidad `amount`, se vuelve un bloque (▓▒░█) o se revuelve
 * (§k). Mismo largo visible; los espacios y los códigos § se respetan.
 */
export function glitchText(text: string, amount: number, rng: Rng): string {
  if (amount <= 0) return text;
  let out = "";
  let style = "";
  for (let i = 0; i < text.length; i++) {
    const c = text[i]!;
    if (c === "§" && i + 1 < text.length) {
      const code = text[i + 1]!;
      style = code === "r" ? "" : style + c + code;
      out += c + code;
      i++;
      continue;
    }
    if (c === " " || !chance(rng, amount)) {
      out += c;
      continue;
    }
    out += chance(rng, 0.5) ? GLITCH_CHARS[int(rng, 0, GLITCH_CHARS.length - 1)]! : `§k${c}§r${style}`;
  }
  return out;
}

// ----------------------------------------------------------------------------- hora y guardado

/** La hora vuelve como si nada: la que era más lo que duró (si el ciclo de día está prendido). */
export function restoredTimeOfDay(saved: number, elapsed: number, cycle: boolean): number {
  const t = Math.round(saved + (cycle ? Math.max(0, elapsed) : 0)) % 24000;
  return t < 0 ? t + 24000 : t;
}

/** Lo que se guarda en el mundo para devolver la hora aunque se cierre a la mitad. */
export interface SavedBlackout {
  readonly kind: ShadowKind;
  /** La hora que era (0-23999). */
  readonly timeOfDay: number;
  /** Si el ciclo de día estaba prendido. */
  readonly cycle: boolean;
  /** Tick en que empezó (solo vale en la misma sesión: al recargar, los ticks empiezan de cero). */
  readonly startedAt: number;
}

export function serializeBlackout(b: SavedBlackout): string {
  return JSON.stringify({ kind: b.kind, timeOfDay: b.timeOfDay, cycle: b.cycle, startedAt: b.startedAt });
}

export function parseBlackout(raw: unknown): SavedBlackout | undefined {
  if (typeof raw !== "string") return undefined;
  let d: unknown;
  try {
    d = JSON.parse(raw);
  } catch {
    return undefined;
  }
  if (typeof d !== "object" || d === null) return undefined;
  const o = d as Record<string, unknown>;
  const { kind, timeOfDay, cycle, startedAt } = o;
  if (kind !== "normal" && kind !== "enojado") return undefined;
  if (typeof timeOfDay !== "number" || !Number.isFinite(timeOfDay) || timeOfDay < 0 || timeOfDay >= 24000) return undefined;
  if (typeof cycle !== "boolean") return undefined;
  if (typeof startedAt !== "number" || !Number.isFinite(startedAt)) return undefined;
  return { kind, timeOfDay, cycle, startedAt };
}

// ----------------------------------------------------------------------------- destrucción y susto

/**
 * Probabilidad de que rompa un bloque que toca: también piedra y metal (casi todo, más en el centro),
 * pero respeta el ajuste «Lo que destruyen los tornados y el Apagón». `radial`: 0 centro, 1 borde.
 */
export function shadowRipChance(cat: BlockCategory, mode: Destruction, radial: number): number {
  if (mode === "nada") return 0;
  if (mode === "naturaleza" && !isNatural(cat)) return 0;
  return 0.95 - 0.35 * clamp01(radial);
}

const SAMPLES: Readonly<Record<Quality, number>> = { baja: 6, normal: 10, alta: 14, maxima: 18 };

/** Bloques que revisa por tick. */
export function shadowSamples(quality: Quality, kind: ShadowKind): number {
  return Math.round(SAMPLES[quality] * (kind === "enojado" ? 1.6 : 1));
}

function unit3(v: Vec3): Vec3 | undefined {
  const d = Math.hypot(v.x, v.y, v.z);
  return d < 1e-6 ? undefined : { x: v.x / d, y: v.y / d, z: v.z / d };
}

/** Un punto al azar dentro de la bola de `radius`, corrida media bola hacia adelante (lo que va a tocar). */
export function shadowSampleOffset(radius: number, forward: Vec3, rng: Rng): Vec3 {
  const f = unit3(forward) ?? { x: 0, y: 0, z: 0 };
  let x = 0;
  let y = 0;
  let z = 0;
  for (let i = 0; i < 16; i++) {
    x = range(rng, -1, 1);
    y = range(rng, -1, 1);
    z = range(rng, -1, 1);
    if (x * x + y * y + z * z <= 1) break;
    x = y = z = 0;
  }
  const shift = 0.5 * radius;
  return { x: x * radius + f.x * shift, y: y * radius + f.y * shift, z: z * radius + f.z * shift };
}

/** Velocidad del escombro que arranca: hacia afuera 0.35-0.8, hacia adelante 0.25-0.55 y arriba 0.35-0.8. */
export function shadowDebrisVelocity(rel: Vec3, forward: Vec3, rng: Rng): Vec3 {
  let outDir = unitXZ(rel);
  if (!outDir) {
    const a = rng.next() * Math.PI * 2;
    outDir = { x: Math.cos(a), z: Math.sin(a) };
  }
  const f = unitXZ(forward) ?? { x: 0, z: 0 };
  const out = range(rng, 0.35, 0.8);
  const ahead = range(rng, 0.25, 0.55);
  return { x: outDir.x * out + f.x * ahead, y: range(rng, 0.35, 0.8), z: outDir.z * out + f.z * ahead };
}

/** En el susto, su cara queda a esta distancia de tus ojos (bloques). */
export const SCARE_DISTANCE = 1.35;

/** Dónde poner a la criatura para que su cara (a `faceHeight` sobre sus pies) quede justo frente a tus ojos. */
export function scarePosition(eye: Vec3, view: Vec3, faceHeight: number): Vec3 {
  const v = unit3(view) ?? { x: 0, y: 0, z: 1 };
  return { x: eye.x + v.x * SCARE_DISTANCE, y: eye.y + v.y * SCARE_DISTANCE - faceHeight, z: eye.z + v.z * SCARE_DISTANCE };
}
