import { MolangVariableMap, system, world, type Player, type Vector3 } from "@minecraft/server";
import {
  ALARM_EVERY,
  CHASE_TICKS,
  CLEAR_VIEW,
  FADES,
  HUM_EVERY,
  INTRO,
  NO_VICTIM_TICKS,
  ROAR_EVERY,
  SHADOW,
  SPAWN_AHEAD,
  canBeChased,
  countdownLabel,
  creatureVolume,
  decoyGap,
  decoyOffset,
  flickerChance,
  glitchAmount,
  glitchText,
  heartbeatGap,
  heartbeatVolume,
  isCaught,
  isKillable,
  phantomEyes,
  pickVictim,
  proximityShake,
  restoredTimeOfDay,
  rollKind,
  whisperGap,
  type Fade,
  type SavedBlackout,
  type ShadowKind,
} from "../core/blackout.ts";
import { chance, mathRng, range } from "../core/random.ts";
import { QUALITY_MULTIPLIER, type Settings } from "../core/settings.ts";
import { FOG_APAGON, OVERWORLD_ID, PARTICLES, SOUNDS } from "./constants.ts";
import { shake, soundAnchor } from "./feedback.ts";
import { clearBlackoutFog, setBlackoutFog } from "./fog.ts";
import { log, logError } from "./log.ts";
import { getSettings, loadBlackout, saveBlackout } from "./persist.ts";
import { distance, overworld, shelterOf, topBlockY } from "./players.ts";
import {
  EYE_COLOR,
  blinkShadow,
  dissolveShadow,
  eyesOf,
  moveShadow,
  removeShadow,
  ripAround,
  scareWith,
  shadowGroundFx,
  spawnShadow,
  type Shadow,
} from "./shadow.ts";
import { storm } from "./storm.ts";

/**
 * El Apagón en el juego: la línea de tiempo del intro (sonidos, cortes negros y ojos), la persecución
 * (la criatura y el ambiente de cada jugador) y los dos finales. Es uno para todo el mundo; el ambiente
 * es por jugador y solo en el mundo normal. Cualquier final (o un error) devuelve la hora y quita la
 * niebla y la oscuridad; si se cierra el mundo a la mitad, se arregla al cargar.
 */

export type BlackoutSource = "tormenta" | "comando";
type Result = "sobrevivieron" | "atrapó";

/** Al terminar la tormenta, 3 s para leer «La tormenta ha pasado» antes de que se vaya la luz. */
const PRE_ROLL = 60;
const MIDNIGHT = 18000;
/** La noche, la niebla y la oscuridad llegan 2 ticks después del clac, ya con la pantalla negra. */
const DARKEN_AT = INTRO.cut + 2;
/** Los ojos del intro se abren a esta distancia frente a cada jugador, un poco arriba de sus ojos. */
const INTRO_EYES_AHEAD = 7;
const INTRO_EYES_UP = 0.8;
/** Medio ancho de la partícula de ojos con escala 1: así sus ojos quedan a ±0.3 bloques, como en el dibujo. */
const EYES_HALF_WIDTH = 0.6;
/** Las partículas de ojos se lanzan cada 2 ticks y duran 0.18 s: se encadenan sin parpadeo (part_apagon.py). */
const EYES_EVERY = 2;
const EYES_LIFE = 0.18;
/** La oscuridad dura 13 s y se renueva cada 10 s. */
const DARKNESS_TICKS = 260;
const DARKNESS_EVERY = 200;
/** Marca de quien recibió la oscuridad: para quitársela aunque se haya salido a la mitad. */
const DARK_TAG = "desastres_apagon";
/** El dron (8.5 s) se repite cada 8 s. */
const DRONE_EVERY = 160;
/** La alarma suena completa en el intro y más bajito durante la persecución. */
const ALARM_VOLUME = { intro: 1, chase: 0.55 };
/** Niebla de cada versión, en bloques (igual que tools/gen_fogs.py): cuánto tapa a la criatura. */
const FOG_RANGE: Readonly<Record<ShadowKind, readonly [number, number]>> = { normal: [5, 30], enojado: [4, 34] };
/** Ojos falsos: cuánto duran (ticks) y cuánto tardan en abrir y en cerrar. */
const DECOY_TICKS = 34;
const DECOY_BLINK = 6;
/** Distancias a las que intenta aparecer frente a la víctima (las negativas: detrás). */
const SPAWN_TRIES = [SPAWN_AHEAD, 40, 25, 12, -SPAWN_AHEAD, -40, -25];
/** Sonidos que se repiten: se callan al final. */
const LOOPS = [SOUNDS.apagonAlarma, SOUNDS.apagonDron, SOUNDS.apagonZumbido, SOUNDS.apagonRugido, SOUNDS.apagonLatido, SOUNDS.apagonSusurro];

/** Finales, en ticks desde que empiezan. */
const SURVIVED = { silence: 30, lightBack: 50, flicker2: 55, fade: 64, restore: 68, title: 70, end: 110 };
const CAUGHT = { hold: 18, kill: 20, remove: 22, restore: 24, title: 50, end: 90 };

/** Lo de cada jugador en el mundo normal. */
interface Watcher {
  heartbeat: number;
  whisper: number;
  decoy: number;
  decoyAt: Vector3 | undefined;
  decoyStart: number;
  /** Cuándo renovar la oscuridad (0 = ya). */
  darkness: number;
  /** Dónde se abren los ojos del intro para este jugador. */
  introEyes: Vector3 | undefined;
}

interface Ending {
  readonly result: Result;
  readonly start: number;
  last: number;
  readonly victim: Player | undefined;
  readonly victimName: string;
  readonly killable: boolean;
}

interface Run {
  readonly kind: ShadowKind;
  readonly saved: SavedBlackout;
  /** Tick del sistema en que empieza la línea de tiempo (después de la espera). */
  readonly t0: number;
  /** Último tick de la línea de tiempo ya hecho (así ningún momento se salta ni se repite). */
  last: number;
  /** Ya es de noche y hay niebla y oscuridad. */
  dark: boolean;
  restored: boolean;
  shadow: Shadow | undefined;
  victimId: string | undefined;
  /** Desde cuándo no hay a quién perseguir (o dónde ponerla). */
  lonelySince: number | undefined;
  /** En ticks de la línea de tiempo. */
  nextAlarm: number;
  nextDrone: number;
  /** En ticks del sistema. */
  nextHum: number;
  chaseLogged: boolean;
  ending: Ending | undefined;
  readonly watchers: Map<string, Watcher>;
  /** Jugadores a los que se les puso niebla u oscuridad (para quitárselas si se van a otra dimensión). */
  readonly darkened: Set<string>;
}

function vars(values: Record<string, number>): MolangVariableMap {
  const m = new MolangVariableMap();
  for (const [k, v] of Object.entries(values)) m.setFloat(`variable.${k}`, v);
  return m;
}

function fade(p: Player, f: Fade): void {
  try {
    p.camera.fade({ fadeColor: f.color, fadeTime: { fadeInTime: f.fadeInTime, holdTime: f.holdTime, fadeOutTime: f.fadeOutTime } });
  } catch {
    // Sin fundido si la cámara no está disponible.
  }
}

function play(p: Player, id: string, volume = 1, pitch = 1, location?: Vector3): void {
  try {
    p.playSound(id, location ? { location, volume, pitch } : { volume, pitch });
  } catch {
    // Un jugador que se acaba de ir.
  }
}

function title(p: Player, text: string, subtitle: string): void {
  try {
    p.onScreenDisplay.setTitle(text, { fadeInDuration: 6, stayDuration: 50, fadeOutDuration: 20, subtitle });
  } catch {
    // Un jugador que se acaba de ir.
  }
}

/** Calla los sonidos que se repiten. */
function silence(p: Player): void {
  for (const id of LOOPS) {
    try {
      p.runCommand(`stopsound @s ${id}`);
    } catch {
      // Sin ese sonido sonando: no importa.
    }
  }
}

function isAlive(p: Player): boolean {
  try {
    const health = p.getComponent("minecraft:health");
    return !health || health.currentValue > 0;
  } catch {
    return false;
  }
}

function inOverworld(p: Player): boolean {
  try {
    return p.dimension.id === OVERWORLD_ID;
  } catch {
    return false;
  }
}

function lerp(a: number, b: number, k: number): number {
  return a + (b - a) * Math.max(0, Math.min(1, k));
}

/** Qué tan abiertos están los ojos del intro: se abren con la voz, se entrecierran con «...pero yo no» y se cierran al acabar la risa. */
function introOpen(t: number): number {
  if (t < INTRO.voice) return 0;
  if (t < INTRO.voicePart2) return lerp(0, 1, (t - INTRO.voice) / 10);
  if (t < INTRO.laughEnd) return lerp(1, 0.55, (t - INTRO.voicePart2) / 6);
  return lerp(0.55, 0, (t - INTRO.laughEnd) / 5);
}

/** Un par de ojos que solo ve `p` (a pocos bloques de él, del tamaño que tendrían más lejos). */
function drawEyes(p: Player, at: Vector3, size: number, kind: ShadowKind, alpha: number, open: number, life = EYES_LIFE): void {
  const c = EYE_COLOR[kind];
  try {
    p.spawnParticle(PARTICLES.apagonOjos, at, vars({ ox: 0, oy: 0, oz: 0, size, r: c.r, g: c.g, b: c.b, alpha, open, life }));
  } catch {
    // Un jugador que se acaba de ir.
  }
}

function flatView(p: Player): { x: number; z: number } {
  const v = p.getViewDirection();
  const flat = Math.hypot(v.x, v.z);
  return flat < 1e-3 ? { x: 0, z: 1 } : { x: v.x / flat, z: v.z / flat };
}

class BlackoutController {
  private run: Run | undefined;

  isActive(): boolean {
    return this.run !== undefined;
  }

  /** Al terminar sola una tormenta: si toca, se va la luz (3 s después, para leer «La tormenta ha pasado»). */
  startAfterStorm(): void {
    if (this.run || !getSettings().apagon) return;
    if (overworld().getPlayers().length === 0) return;
    this.begin(rollKind(mathRng), "tormenta", PRE_ROLL);
  }

  /** Para el comando. Devuelve la respuesta. */
  start(kind: ShadowKind, source: BlackoutSource): string {
    if (this.run) return "apagón: ya hay uno";
    if (storm.isActive()) return "apagón: hay una tormenta (detenla primero)";
    this.begin(kind, source, 0);
    return `apagón ${kind}: empieza`;
  }

  /** Se acaba ya, sin títulos: con el comando, una tormenta nueva, si no hay a quién perseguir o por un error. */
  stop(reason: string): void {
    const run = this.run;
    if (!run) return;
    this.run = undefined;
    if (run.shadow) removeShadow(run.shadow);
    for (const p of world.getAllPlayers()) silence(p);
    this.restore(run);
    log(`apagón terminó: detenido (${reason})`);
  }

  status(): string {
    const run = this.run;
    if (!run) return "apagón: no hay";
    const t = system.currentTick - run.t0;
    let stage: string;
    let detail: string;
    if (run.ending) {
      stage = "final";
      detail = run.ending.result === "atrapó" ? `atrapó a ${run.ending.victimName}` : "sobrevivieron";
    } else if (t < INTRO.chase) {
      stage = "intro";
      detail = t < 0 ? `empieza en ${-t} ticks` : `tick ${t}/${INTRO.chase}`;
    } else {
      stage = "persecución";
      const s = run.shadow;
      const victim = world.getAllPlayers().find((p) => p.id === run.victimId);
      detail =
        `quedan ${countdownLabel(CHASE_TICKS - (t - INTRO.chase))} · ` +
        (s ? `rotos ${s.broken}` + (victim ? ` · persigue a ${victim.name} a ${distance(victim.location, s.pos).toFixed(0)} bloques` : "") : "sin criatura");
    }
    return `estado: apagón ${run.kind} · ${stage} · ${detail}`;
  }

  /** Al cargar el mundo: si se cerró a media apagón, se devuelve la hora (los jugadores se arreglan al entrar). */
  cleanupLeftovers(): void {
    const saved = loadBlackout();
    if (!saved) return;
    try {
      world.setTimeOfDay(restoredTimeOfDay(saved.timeOfDay, 0, saved.cycle));
    } catch (e) {
      logError("apagón:hora", e);
    }
    saveBlackout(undefined);
    log("apagón: se limpió lo que quedó de antes");
  }

  /** Al entrar al mundo o reaparecer: el ambiente si hay apagón; si no, nada de lo que pudo quedar. */
  onPlayerSpawn(p: Player, initial: boolean): void {
    const run = this.run;
    if (!run) {
      this.undark(p);
      return;
    }
    // La niebla y la oscuridad se le vuelven a poner en el siguiente tick (al morir se pierden los efectos).
    try {
      clearBlackoutFog(p);
    } catch (e) {
      logError("apagón:entra", e);
    }
    const w = run.watchers.get(p.id);
    if (w) w.darkness = 0;
    if (initial && run.dark && !run.ending) {
      try {
        p.onScreenDisplay.setActionBar("§4Se fue la luz...");
      } catch {
        // Sin aviso.
      }
    }
  }

  forgetPlayer(id: string): void {
    this.run?.watchers.delete(id);
    this.run?.darkened.delete(id);
  }

  /** Corre cada tick. */
  tick(): void {
    const run = this.run;
    if (!run) return;
    const now = system.currentTick;
    if (run.ending) {
      this.endingTick(run, run.ending, now);
      return;
    }
    const t = now - run.t0;
    const from = run.last;
    if (t <= from) return;
    run.last = t;
    if (t < 0) return;
    const at = (x: number): boolean => from < x && x <= t;
    const all = world.getAllPlayers();
    const here = all.filter(inOverworld);
    this.leaveOthersAlone(run, all);
    if (at(DARKEN_AT)) this.darken(run);
    this.loops(run, here, t);
    // El último destello de la sirena ya cae en la persecución.
    for (const x of INTRO.alarmPulses) if (at(INTRO.alarm + x)) for (const p of here) fade(p, FADES.alarmPulse);
    if (t < INTRO.chase) {
      this.intro(run, here, t, at);
      for (const p of here) this.keepDark(run, p, this.watcher(run, p, now), now);
      return;
    }
    this.chase(run, here, t, now);
  }

  // --------------------------------------------------------------------------- inicio y fin

  private begin(kind: ShadowKind, source: BlackoutSource, preRoll: number): void {
    const now = system.currentTick;
    const saved: SavedBlackout = { kind, timeOfDay: world.getTimeOfDay(), cycle: world.gameRules.doDayLightCycle, startedAt: now };
    saveBlackout(saved);
    this.run = {
      kind,
      saved,
      t0: now + preRoll,
      last: -preRoll - 1,
      dark: false,
      restored: false,
      shadow: undefined,
      victimId: undefined,
      lonelySince: undefined,
      nextAlarm: INTRO.alarm,
      nextDrone: DARKEN_AT,
      nextHum: 0,
      chaseLogged: false,
      ending: undefined,
      watchers: new Map(),
      darkened: new Set(),
    };
    log(`apagón empieza: ${kind} (${source})`);
  }

  private darken(run: Run): void {
    run.dark = true;
    try {
      world.setTimeOfDay(MIDNIGHT);
    } catch (e) {
      logError("apagón:hora", e);
    }
  }

  /** Vuelve la hora (la de antes más lo que duró) y se quitan la niebla y la oscuridad a todos, en cualquier dimensión. */
  private restore(run: Run): void {
    if (run.restored) return;
    run.restored = true;
    if (run.dark) {
      try {
        world.setTimeOfDay(restoredTimeOfDay(run.saved.timeOfDay, system.currentTick - run.saved.startedAt, run.saved.cycle));
      } catch (e) {
        logError("apagón:hora", e);
      }
    }
    for (const p of world.getAllPlayers()) this.undark(p);
    run.darkened.clear();
    try {
      saveBlackout(undefined);
    } catch (e) {
      logError("apagón:guardar", e);
    }
  }

  private undark(p: Player): void {
    try {
      clearBlackoutFog(p);
      if (p.hasTag(DARK_TAG)) {
        p.removeEffect("darkness");
        p.removeTag(DARK_TAG);
      }
    } catch (e) {
      logError("apagón:luz", e);
    }
  }

  private finish(result: Result): void {
    this.run = undefined;
    log(`apagón terminó: ${result}`);
  }

  // --------------------------------------------------------------------------- jugadores

  private watcher(run: Run, p: Player, now: number): Watcher {
    let w = run.watchers.get(p.id);
    if (!w) {
      w = {
        heartbeat: now + 10,
        whisper: now + whisperGap(run.kind, mathRng),
        decoy: now + decoyGap(mathRng),
        decoyAt: undefined,
        decoyStart: 0,
        darkness: 0,
        introEyes: undefined,
      };
      run.watchers.set(p.id, w);
    }
    return w;
  }

  /** Noche, niebla y oscuridad para quien está en el mundo normal (sin repetir comandos). */
  private keepDark(run: Run, p: Player, w: Watcher, now: number): void {
    if (!run.dark) return;
    try {
      const chasing = system.currentTick - run.t0 >= INTRO.chase;
      setBlackoutFog(p, chasing ? FOG_APAGON[run.kind] : FOG_APAGON.negro);
      run.darkened.add(p.id);
      if (now >= w.darkness) {
        w.darkness = now + DARKNESS_EVERY;
        p.addEffect("darkness", DARKNESS_TICKS, { amplifier: 0, showParticles: false });
        p.addTag(DARK_TAG);
      }
    } catch (e) {
      logError("apagón:oscuro", e);
    }
  }

  /** Quien se fue a otra dimensión no tiene el ambiente: se le quitan la niebla y la oscuridad. */
  private leaveOthersAlone(run: Run, all: readonly Player[]): void {
    if (run.darkened.size === 0) return;
    for (const p of all) {
      if (!run.darkened.has(p.id) || inOverworld(p)) continue;
      run.darkened.delete(p.id);
      run.watchers.delete(p.id);
      this.undark(p);
    }
  }

  // --------------------------------------------------------------------------- intro

  /** La alarma y el dron se repiten hasta el final. */
  private loops(run: Run, players: readonly Player[], t: number): void {
    if (run.dark && t >= run.nextDrone) {
      run.nextDrone = t + DRONE_EVERY;
      for (const p of players) play(p, SOUNDS.apagonDron, 0.8);
    }
    if (t >= run.nextAlarm) {
      run.nextAlarm = t + ALARM_EVERY;
      const volume = t < INTRO.chase ? ALARM_VOLUME.intro : ALARM_VOLUME.chase;
      for (const p of players) play(p, SOUNDS.apagonAlarma, volume);
    }
  }

  private intro(run: Run, players: readonly Player[], t: number, at: (x: number) => boolean): void {
    const each = (fn: (p: Player) => void): void => {
      for (const p of players) fn(p);
    };
    if (at(0)) each((p) => play(p, SOUNDS.apagonCorte));
    for (const x of INTRO.flickers) if (at(x)) each((p) => fade(p, FADES.flicker));
    if (at(INTRO.cut)) each((p) => fade(p, FADES.cut));
    if (at(INTRO.voice)) each((p) => play(p, SOUNDS.apagonVoz));
    if (at(INTRO.laugh)) each((p) => play(p, SOUNDS.apagonRisa));
    for (const beat of INTRO.laughBeats) {
      if (!at(INTRO.laugh + beat)) continue;
      each((p) => {
        shake(p, 0.12, 0.2);
        this.flashIntroEyes(run, p, t);
      });
    }
    for (const x of INTRO.laughFlashes) if (at(INTRO.laugh + x)) each((p) => fade(p, FADES.laughFlash));
    if (at(INTRO.laughEnd)) each((p) => fade(p, FADES.eyesClose));
    if (at(INTRO.title)) each((p) => title(p, "§4§lEL APAGÓN", "§cCorre."));
    if (t >= INTRO.voice && t <= INTRO.laughEnd + 5 && t % EYES_EVERY === 0) each((p) => this.introEyes(run, p, t));
  }

  /** Dónde se abren los ojos del intro para `p`: frente a él cuando empieza a hablar la voz (o al llegar). */
  private introAnchor(run: Run, p: Player): Vector3 {
    const w = this.watcher(run, p, system.currentTick);
    if (!w.introEyes) {
      const head = p.getHeadLocation();
      const h = flatView(p);
      w.introEyes = { x: head.x + h.x * INTRO_EYES_AHEAD, y: head.y + INTRO_EYES_UP, z: head.z + h.z * INTRO_EYES_AHEAD };
    }
    return w.introEyes;
  }

  private introEyes(run: Run, p: Player, t: number): void {
    const open = introOpen(t);
    if (open <= 0.01) return;
    const ph = phantomEyes(p.getHeadLocation(), this.introAnchor(run, p), 0);
    if (!ph) return;
    const alpha = t >= INTRO.voicePart2 ? 1 : 0.8;
    drawEyes(p, ph.at, EYES_HALF_WIDTH * SHADOW[run.kind].scale * ph.scale, run.kind, alpha, open);
  }

  /** Con cada «ja», los ojos destellan (otra partícula encima: es aditiva, brilla el doble). */
  private flashIntroEyes(run: Run, p: Player, t: number): void {
    const open = introOpen(t);
    if (open <= 0.01) return;
    const ph = phantomEyes(p.getHeadLocation(), this.introAnchor(run, p), 0);
    if (!ph) return;
    drawEyes(p, ph.at, EYES_HALF_WIDTH * SHADOW[run.kind].scale * ph.scale * 1.12, run.kind, 0.9, open, 0.24);
  }

  // --------------------------------------------------------------------------- persecución

  private chase(run: Run, players: readonly Player[], t: number, now: number): void {
    const ct = t - INTRO.chase;
    if (ct >= CHASE_TICKS) {
      this.beginEnding(run, "sobrevivieron", now, undefined);
      return;
    }
    const settings = getSettings();
    const candidates = players.filter((p) => isAlive(p) && canBeChased(p.getGameMode()));
    let s = run.shadow;
    if (s && !s.entity.isValid) {
      // El juego la descargó (se quedó lejos de todos): vuelve a aparecer frente a su víctima.
      removeShadow(s);
      s = run.shadow = undefined;
    }
    if (!s) s = run.shadow = this.spawnFor(run, candidates);
    const victimId = s && pickVictim(candidates.map((p) => ({ id: p.id, pos: p.location })), s.pos, run.victimId);
    const victim = victimId === undefined ? undefined : candidates.find((p) => p.id === victimId);
    for (const p of players) this.keepDark(run, p, this.watcher(run, p, now), now);
    if (!s || !victim) {
      run.lonelySince ??= now;
      if (now - run.lonelySince >= NO_VICTIM_TICKS) this.stop("nadie");
      return;
    }
    run.lonelySince = undefined;
    run.victimId = victim.id;
    blinkShadow(s, victim, now);
    const d = moveShadow(s, victim.location, now, ct);
    if (isCaught(run.kind, d)) {
      this.beginEnding(run, "atrapó", now, victim);
      return;
    }
    ripAround(s, s.forward, settings, players);
    if (ct % 4 === 0) shadowGroundFx(s, players, settings.calidad);
    if (now >= run.nextHum) {
      run.nextHum = now + (run.kind === "enojado" ? ROAR_EVERY : HUM_EVERY);
      this.creatureSound(run, s, players);
    }
    for (const p of players) {
      try {
        this.ambience(run, s, p, this.watcher(run, p, now), now, ct, settings);
      } catch (e) {
        logError("apagón:ambiente", e);
      }
    }
  }

  /** La pone a ~55 bloques frente a una víctima (en el suelo; bajo tierra, a su altura). */
  private spawnFor(run: Run, candidates: readonly Player[]): Shadow | undefined {
    if (candidates.length === 0) return undefined;
    const victim = candidates[Math.floor(mathRng.next() * candidates.length)]!;
    const dim = victim.dimension;
    const h = flatView(victim);
    const underground = shelterOf(victim, system.currentTick).shelter.underground;
    for (const ahead of SPAWN_TRIES) {
      const x = victim.location.x + h.x * ahead;
      const z = victim.location.z + h.z * ahead;
      const top = underground ? undefined : topBlockY(dim, x, z);
      if (!underground && top === undefined) continue;
      const y = top === undefined ? victim.location.y : top + 1;
      const s = spawnShadow(dim, { x, y, z }, run.kind);
      if (!s) continue;
      run.victimId = victim.id;
      run.nextHum = system.currentTick;
      if (!run.chaseLogged) {
        run.chaseLogged = true;
        log("apagón: persecución");
      }
      return s;
    }
    return undefined;
  }

  /** El zumbido (normal) o el rugido (enojada), desde donde está y más fuerte entre más cerca. */
  private creatureSound(run: Run, s: Shadow, players: readonly Player[]): void {
    const id = run.kind === "enojado" ? SOUNDS.apagonRugido : SOUNDS.apagonZumbido;
    for (const p of players) {
      const head = p.getHeadLocation();
      const eyes = eyesOf(s, head);
      const volume = creatureVolume(run.kind, distance(head, eyes));
      if (volume > 0) play(p, id, volume, 1, soundAnchor(p, eyes));
    }
  }

  /** Latidos, susurros, ojos (lejanos y falsos), parpadeos, temblor, la cuenta y la ceniza. */
  private ambience(run: Run, s: Shadow, p: Player, w: Watcher, now: number, ct: number, settings: Settings): void {
    const head = p.getHeadLocation();
    const eyes = eyesOf(s, head);
    const d = distance(p.location, s.pos);
    if (now >= w.heartbeat) {
      w.heartbeat = now + heartbeatGap(d);
      play(p, SOUNDS.apagonLatido, heartbeatVolume(d));
    }
    if (now >= w.whisper) {
      w.whisper = now + whisperGap(run.kind, mathRng);
      this.whisper(p, head);
    }
    this.decoy(run, s, p, w, head, now);
    if (now % EYES_EVERY === 0) this.farEyes(run, p, head, eyes);
    if (now % 10 === 0 && chance(mathRng, flickerChance(run.kind, d))) fade(p, FADES.flicker);
    if (now % 20 === 0) {
      const amount = proximityShake(run.kind, d);
      if (amount > 0.01) shake(p, amount, 1.1);
      const ash = Math.max(2, Math.round(8 * QUALITY_MULTIPLIER[settings.calidad]));
      p.spawnParticle(PARTICLES.apagonCeniza, head, vars({ count: ash, radius: 9 }));
    }
    if (now % 5 === 0) {
      p.onScreenDisplay.setActionBar(glitchText(`§4Sobrevive §c${countdownLabel(CHASE_TICKS - ct)}`, glitchAmount(d), mathRng));
    }
  }

  /** Un susurro a 3-6 bloques, casi siempre por detrás. */
  private whisper(p: Player, head: Vector3): void {
    const h = flatView(p);
    const facing = Math.atan2(h.z, h.x);
    const a = chance(mathRng, 0.7) ? facing + Math.PI + range(mathRng, -1, 1) : range(mathRng, 0, Math.PI * 2);
    const r = range(mathRng, 3, 6);
    const at = { x: head.x + Math.cos(a) * r, y: head.y + range(mathRng, -0.5, 1), z: head.z + Math.sin(a) * r };
    play(p, SOUNDS.apagonSusurro, range(mathRng, 0.7, 1), range(mathRng, 0.85, 1.05), at);
  }

  /** Lejos, la niebla negra la tapa: sus ojos se dibujan cerca del jugador, más fuertes entre más la tapa. */
  private farEyes(run: Run, p: Player, head: Vector3, eyes: Vector3): void {
    const ph = phantomEyes(head, eyes, CLEAR_VIEW[run.kind]);
    if (!ph) return;
    const [start, end] = FOG_RANGE[run.kind];
    const hidden = Math.max(0, Math.min(1, (distance(head, eyes) - start) / (end - start)));
    drawEyes(p, ph.at, EYES_HALF_WIDTH * SHADOW[run.kind].scale * ph.scale, run.kind, hidden, 1);
  }

  /** De vez en cuando se abren unos ojos en otra dirección (con un susurro) y se cierran. */
  private decoy(run: Run, s: Shadow, p: Player, w: Watcher, head: Vector3, now: number): void {
    if (!w.decoyAt) {
      if (now < w.decoy) return;
      const off = decoyOffset({ x: s.pos.x - p.location.x, z: s.pos.z - p.location.z }, mathRng);
      w.decoyAt = { x: p.location.x + off.x, y: head.y + range(mathRng, 0.8, 2.6), z: p.location.z + off.z };
      w.decoyStart = now;
      play(p, SOUNDS.apagonSusurro, 0.55, range(mathRng, 0.7, 0.85), soundAnchor(p, w.decoyAt));
    }
    const age = now - w.decoyStart;
    if (age >= DECOY_TICKS) {
      w.decoyAt = undefined;
      w.decoy = now + decoyGap(mathRng);
      return;
    }
    if (now % EYES_EVERY !== 0) return;
    const ph = phantomEyes(head, w.decoyAt, 0);
    if (!ph) return;
    const open = Math.min(1, age / DECOY_BLINK, (DECOY_TICKS - age) / DECOY_BLINK);
    drawEyes(p, ph.at, EYES_HALF_WIDTH * SHADOW[run.kind].scale * ph.scale, run.kind, 0.85, open);
  }

  // --------------------------------------------------------------------------- finales

  private beginEnding(run: Run, result: Result, now: number, victim: Player | undefined): void {
    run.ending = {
      result,
      start: now,
      last: 0,
      victim,
      victimName: victim?.name ?? "",
      killable: victim ? isKillable(victim.getGameMode()) : false,
    };
    if (result === "sobrevivieron") {
      if (run.shadow) dissolveShadow(run.shadow);
      run.shadow = undefined;
      return;
    }
    log(`apagón: atrapó a ${victim?.name ?? "?"}`);
    if (run.shadow && victim) scareWith(run.shadow, victim);
  }

  private endingTick(run: Run, e: Ending, now: number): void {
    const f = now - e.start;
    const from = e.last;
    if (f <= from) return;
    e.last = f;
    const at = (x: number): boolean => from < x && x <= f;
    const here = world.getAllPlayers().filter(inOverworld);
    if (e.result === "sobrevivieron") {
      if (at(SURVIVED.silence)) for (const p of world.getAllPlayers()) silence(p);
      if (at(SURVIVED.lightBack)) {
        for (const p of here) {
          play(p, SOUNDS.apagonVuelve);
          fade(p, FADES.flicker);
        }
      }
      if (at(SURVIVED.flicker2)) for (const p of here) fade(p, FADES.flicker);
      if (at(SURVIVED.fade)) for (const p of here) fade(p, FADES.survive);
      if (at(SURVIVED.restore)) this.restore(run);
      if (at(SURVIVED.title)) for (const p of here) title(p, "§aSobreviviste al Apagón", "§7...por ahora");
      if (at(SURVIVED.end)) this.finish("sobrevivieron");
      return;
    }
    const victim = e.victim?.isValid ? e.victim : undefined;
    // El susto dura menos de 1 s: la cara se queda pegada a la suya aunque se mueva.
    if (f < CAUGHT.hold && run.shadow && victim) scareWith(run.shadow, victim);
    if (at(CAUGHT.hold)) for (const p of here) fade(p, FADES.scare);
    if (at(CAUGHT.kill) && victim && e.killable) {
      try {
        victim.kill();
      } catch (err) {
        logError("apagón:muerte", err);
      }
    }
    if (at(CAUGHT.remove)) {
      if (run.shadow) removeShadow(run.shadow);
      run.shadow = undefined;
      for (const p of world.getAllPlayers()) silence(p);
    }
    if (at(CAUGHT.restore)) this.restore(run);
    if (at(CAUGHT.title)) {
      for (const p of here) {
        if (p.id === victim?.id) {
          if (!e.killable) title(p, "§4Te atrapó", "§7...esta vez solo fue un susto");
        } else {
          title(p, "§4El Apagón", `§catrapó a ${e.victimName}`);
        }
      }
    }
    if (at(CAUGHT.end)) this.finish("atrapó");
  }
}

export const blackout = new BlackoutController();

/** Corre cada tick. Si algo falla, el Apagón se acaba y todo vuelve a como estaba (nunca se queda a oscuras). */
export function tickBlackout(): void {
  try {
    blackout.tick();
  } catch (e) {
    logError("apagón", e);
    blackout.stop("error");
  }
}
