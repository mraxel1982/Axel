import { system, WeatherType, world, type Player } from "@minecraft/server";
import { furyLevel, gustLevel, gustPush, nextGust, type Gust } from "../core/gusts.ts";
import { eventTag, formatDuration, phaseLabel, progressBar } from "../core/hud.ts";
import { spiderDelay } from "../core/lightningFx.ts";
import { PROFILES, type Intensity, type IntensityProfile } from "../core/intensity.ts";
import {
  elapsedForIntensity,
  flashesAllowed,
  nextPhaseElapsed,
  nextStrikeDelay,
  phaseAt,
  phaseStart,
  strikeRingFor,
  totalTicks,
  vanillaWeather,
  type Phase,
  type PhaseInfo,
  type VanillaWeather,
} from "../core/phases.ts";
import { chance, int, mathRng, range } from "../core/random.ts";
import type { Settings } from "../core/settings.ts";
import { CALM_TICKS, calmInfo, dueWave, hailStrength, planStorm } from "../core/stormPlan.ts";
import { wavesBefore, type StormSource, type StormState } from "../core/stormState.ts";
import { pickTallest, randomPointInRing, shouldStrikePlayer, type ColumnSample } from "../core/targeting.ts";
import {
  ambientLoops,
  cloudFlash,
  creakAround,
  debrisAround,
  furyAround,
  leavesAround,
  puddlesAround,
  rainAround,
  spiderBolt,
  updateWind,
  windGust,
  type Wind,
} from "./ambience.ts";
import { ballCount, ballSpawnPoint, ballsTick, clearBalls, spawnBall } from "./ballLightning.ts";
import { isFilming } from "./cinema.ts";
import { OVERWORLD_ID, SOUNDS } from "./constants.ts";
import { getActiveCores } from "./coreRegistry.ts";
import { applyFog, clearFog, desiredFogLevel } from "./fog.ts";
import { hailAround } from "./hail.ts";
import { findRod } from "./lightningRods.ts";
import { guard, isUnloadedError, log, logError } from "./log.ts";
import { getSettings, loadStormState, saveStormState } from "./persist.ts";
import { isVulnerable, overworld, shelterOf, topBlockY } from "./players.ts";
import { clearSkies, skyTick } from "./sky.ts";
import { performStrike } from "./strike.ts";
import { activeTornadoes, liftAll, startWave, tornadoCount, tornadoNearLevel } from "./tornado.ts";

type EndReason = "fin" | "detenida";

/** La calma tensa antes de una oleada de tornados. */
interface Calm {
  /** Oleada del plan (undefined = oleada extra pedida con el comando). */
  readonly wave: number | undefined;
  readonly count: number;
  readonly until: number;
  readonly anchorId: string;
}

/** Ticks mínimos entre dos rayos cualesquiera (para que no caigan todos juntos). */
const MIN_STRIKE_GAP = 4;
/** Columnas que se prueban para cada rayo; gana la más alta. */
const COLUMNS_BY_QUALITY = { baja: 3, normal: 4, alta: 6, maxima: 8 } as const;
/** Oleada extra (comando "oleada") cuando el plan ya no tiene: dos tornados. */
const EXTRA_WAVE_COUNT = 2;
/** Con tantos tornados en la oleada el aviso dice "¡BROTE DE TORNADOS!". */
const OUTBREAK_TITLE_FROM = 3;
/** Granizo forzado con el comando: 30 s. */
const FORCED_HAIL_TICKS = 600;

class StormController {
  private state: StormState | undefined;
  private profile: IntensityProfile = PROFILES.fuerte;
  private lastPhase: Phase | undefined;
  /** La tormenta viene de un mundo guardado: su primera fase se avisa como "en curso", sin título. */
  private resuming = false;
  private weather: VanillaWeather | undefined;
  private calm: Calm | undefined;
  private hailUntil = 0;
  /** Próximo rayo por jugador; "armed" = ya toca un rayo de verdad (no solo revisar la fase). */
  private readonly nextStrike = new Map<string, { tick: number; armed: boolean }>();
  private readonly nextCloud = new Map<string, number>();
  private readonly nextSpider = new Map<string, number>();
  private readonly lastHit = new Map<string, number>();
  private readonly nextCoreStrike = new Map<string, number>();
  private readonly wind: Wind = { angle: Math.random() * Math.PI * 2, speed: 0 };
  /** Ráfaga de huracán en curso o la que sigue. */
  private gust: Gust | undefined;
  private lastStrikeTick = -1000;
  /** Rayos que han caído en esta tormenta (para el comando de estado). */
  private strikes = 0;
  /** Para que la barra no tape un mensaje recién mostrado. */
  private hudPausedUntil = 0;
  /** Hay granizo ahora (para avisar cuando empieza). */
  private hailing = false;
  private readonly endListeners: ((reason: EndReason) => void)[] = [];
  private readonly startListeners: (() => void)[] = [];

  onEnd(listener: (reason: EndReason) => void): void {
    this.endListeners.push(listener);
  }

  /** Antes de que empiece (o cambie de fuerza) una tormenta: así una tormenta nueva detiene el Apagón. */
  onStart(listener: () => void): void {
    this.startListeners.push(listener);
  }

  isActive(): boolean {
    return this.state !== undefined;
  }

  strikeCount(): number {
    return this.strikes;
  }

  intensity(): Intensity | undefined {
    return this.state?.intensity;
  }

  phaseInfo(): PhaseInfo | undefined {
    return this.state ? phaseAt(this.state.elapsed, this.profile) : undefined;
  }

  remainingTicks(): number {
    return this.state ? Math.max(0, totalTicks(this.profile) - this.state.elapsed) : 0;
  }

  isCalm(): boolean {
    return this.calm !== undefined;
  }

  /** Fuerza del granizo en este momento (0 si no hay). */
  hailNow(info: PhaseInfo | undefined = this.phaseInfo()): number {
    if (!this.state || !info || this.calm) return 0;
    const forced = system.currentTick < this.hailUntil ? 1 : 0;
    return Math.max(forced, hailStrength(this.state.plan, info, this.profile.stormTicks));
  }

  /** Oleadas que ya bajaron / oleadas del plan. */
  waves(): { fired: number; planned: number } {
    return { fired: this.state?.wavesFired ?? 0, planned: this.state?.plan.tornadoes.length ?? 0 };
  }

  /**
   * Inicia una tormenta (empieza con las nubes). Si ya hay una: las naturales no la reemplazan; desde
   * el menú o el bloque se cambia la fuerza sin regresar de fase.
   */
  start(intensity: Intensity, source: StormSource): boolean {
    const profile = PROFILES[intensity];
    if (this.state && source === "natural") return false;
    for (const l of this.startListeners) {
      try {
        l();
      } catch (e) {
        logError("inicio:aviso", e);
      }
    }
    if (this.state) {
      const elapsed = elapsedForIntensity(this.state.elapsed, this.profile, profile);
      const plan = planStorm(profile, mathRng);
      this.state = { intensity, elapsed, source, plan, wavesFired: wavesBefore(plan, intensity, elapsed) };
      this.profile = profile;
      this.lastPhase = phaseAt(elapsed, profile).phase;
      this.resuming = false;
      this.calm = undefined;
      this.weather = undefined;
      this.nextStrike.clear();
      this.title(`${profile.color}§lTormenta ${profile.label}`, "§7La tormenta cambia de fuerza");
      saveStormState(this.state);
      log(`tormenta cambiada a ${intensity} (${source})`);
      return true;
    }
    const plan = planStorm(profile, mathRng);
    this.state = { intensity, elapsed: 0, source, plan, wavesFired: 0 };
    this.profile = profile;
    this.lastPhase = undefined;
    this.resuming = false;
    this.weather = undefined;
    this.calm = undefined;
    this.hailUntil = 0;
    this.hailing = false;
    this.strikes = 0;
    this.resetTimers();
    clearSkies();
    saveStormState(this.state);
    const waves = plan.tornadoes.map((w) => w.count).join("+") || "0";
    log(`tormenta iniciada: ${intensity} (${source}), granizo ${plan.hail.length}, tornados ${waves}`);
    return true;
  }

  stop(reason: EndReason): void {
    if (!this.state) return;
    const intensity = this.state.intensity;
    this.state = undefined;
    this.lastPhase = undefined;
    this.weather = undefined;
    this.calm = undefined;
    this.hailUntil = 0;
    this.hailing = false;
    this.resetTimers();
    clearBalls();
    clearSkies();
    liftAll();
    saveStormState(undefined);
    try {
      overworld().setWeather(WeatherType.Clear, int(mathRng, 6000, 18000));
    } catch (e) {
      logError("clima", e);
    }
    for (const p of world.getAllPlayers()) {
      try {
        clearFog(p);
        if (reason === "fin") {
          p.onScreenDisplay.setTitle("§aLa tormenta ha pasado", { fadeInDuration: 10, stayDuration: 50, fadeOutDuration: 20, subtitle: "§7El cielo se despeja" });
        } else {
          p.onScreenDisplay.setActionBar("§7Tormenta detenida");
        }
      } catch (e) {
        logError("fin:jugador", e);
      }
    }
    log(`tormenta terminada: ${intensity} (${reason})`);
    for (const l of this.endListeners) {
      try {
        l(reason);
      } catch (e) {
        logError("fin:aviso", e);
      }
    }
  }

  /** "Adelantar fase": salta al inicio de la fase que sigue. Devuelve la fase nueva. */
  advancePhase(): Phase | undefined {
    if (!this.state) return undefined;
    const elapsed = nextPhaseElapsed(this.state.elapsed, this.profile);
    return this.jumpTo(elapsed);
  }

  /** Para pruebas: directo al inicio de la tormenta. */
  skipToStorm(): boolean {
    if (!this.state) return false;
    this.jumpTo(phaseStart("tormenta", this.profile));
    return true;
  }

  private jumpTo(elapsed: number): Phase {
    const s = this.state!;
    // El siguiente tick suma uno: así la fase empieza justo en su inicio y se anuncia.
    s.elapsed = Math.max(0, elapsed - 1);
    const phase = phaseAt(elapsed, this.profile).phase;
    s.wavesFired = Math.max(s.wavesFired, wavesBefore(s.plan, s.intensity, elapsed));
    if (phase !== "tormenta") this.calm = undefined;
    this.nextStrike.clear();
    saveStormState(s);
    log(`tormenta adelantada a: ${phase}`);
    return phase;
  }

  /** Para pruebas y para grabar: la siguiente oleada de tornados ya (con su calma). */
  forceWave(near?: Player): string {
    const s = this.state;
    if (!s) return "no hay tormenta";
    if (this.phaseInfo()?.phase !== "tormenta") return "los tornados solo bajan en la fase de tormenta (usa adelantar)";
    if (this.calm) return "ya viene una oleada";
    const anchor = near?.dimension.id === OVERWORLD_ID ? near : overworld().getPlayers()[0];
    if (!anchor) return "no hay nadie en el mundo normal";
    const planned = s.plan.tornadoes[s.wavesFired];
    this.startCalm(planned ? s.wavesFired : undefined, planned?.count ?? EXTRA_WAVE_COUNT, anchor, system.currentTick);
    return `oleada de ${planned?.count ?? EXTRA_WAVE_COUNT} tornados en ${CALM_TICKS / 20} s`;
  }

  /** Para pruebas: granizo 30 s. */
  forceHail(): boolean {
    if (!this.state) return false;
    this.hailUntil = system.currentTick + FORCED_HAIL_TICKS;
    return true;
  }

  /** Al cargar el mundo: si se cerró a media tormenta, sigue donde iba (los tornados no se guardan). */
  resume(): void {
    const saved = loadStormState();
    if (!saved) return;
    this.state = saved;
    this.profile = PROFILES[saved.intensity];
    this.lastPhase = undefined;
    this.resuming = true;
    this.weather = undefined;
    this.calm = undefined;
    this.resetTimers();
    log(`tormenta reanudada: ${saved.intensity} en el tick ${saved.elapsed}`);
  }

  /** Un jugador entra al mundo: niebla correcta (o ninguna). */
  syncPlayer(player: Player): void {
    clearFog(player);
    this.nextStrike.delete(player.id);
    this.nextCloud.delete(player.id);
    this.nextSpider.delete(player.id);
    if (this.state) player.onScreenDisplay.setActionBar(`${this.profile.color}Hay una tormenta ${this.profile.label.toLowerCase()} en curso`);
  }

  forgetPlayer(id: string): void {
    this.nextStrike.delete(id);
    this.nextCloud.delete(id);
    this.nextSpider.delete(id);
    this.lastHit.delete(id);
  }

  /** Corre cada tick. */
  tick(): void {
    if (!this.state) return;
    this.state.elapsed++;
    const info = phaseAt(this.state.elapsed, this.profile);
    if (info.phase !== this.lastPhase) {
      const resumed = this.resuming;
      this.resuming = false;
      this.lastPhase = info.phase;
      if (info.phase === "terminada") {
        this.stop("fin");
        return;
      }
      this.onPhase(info.phase, resumed);
    }
    const now = system.currentTick;
    const settings = getSettings();
    const players = overworld().getPlayers();
    this.wavesTick(info, now, players);
    // Durante la calma la lluvia y el viento casi se detienen.
    const weather = this.calm ? calmInfo(info) : info;
    const hail = this.hailNow(info);
    if (hail > 0 && !this.hailing && this.profile.bigHail) this.title("§b§l¡Granizo grande!", "§7Ponte a cubierto");
    this.hailing = hail > 0;
    if (!this.gust || now >= this.gust.end) this.gust = nextGust(now, mathRng);
    const gust = this.calm ? 0 : gustLevel(now, this.gust);
    const fury = this.calm ? 0 : furyLevel(this.profile, info, gust);
    // Con cada ráfaga el viento sopla más (gotas más inclinadas, más basura y hojas volando).
    const gusty: Wind = { angle: this.wind.angle, speed: this.wind.speed * (1 + 0.35 * gust) };
    const gustStarts = !this.calm && now === this.gust.start + 1;
    // Cielo verde en la calma antes de los tornados: entra en un segundo.
    const green = this.calm ? Math.min(1, (now - (this.calm.until - CALM_TICKS)) / 20) : 0;

    if (now % 20 === 0) {
      updateWind(this.wind, this.profile, weather);
      this.applyWeather(info, now % 600 === 0);
      this.updateFogAndHud(info, hail, now, settings);
      this.maybeSpawnBall(info, players, now);
      this.coreStrikes(info, now);
    }
    if (now % 100 === 0) saveStormState(this.state);
    if (gust > 0 && now % 10 === 0) this.gustShove(players, now, gust);

    for (const p of players) {
      try {
        skyTick(p, now, weather, this.wind, settings.calidad, green);
        if (now % 2 === 0) {
          rainAround(p, now, weather, this.wind, settings.calidad);
          furyAround(p, now, fury, gusty, settings.calidad);
        }
        hailAround(p, now, hail, this.wind, settings, this.profile);
        if (now % 10 === 0) {
          debrisAround(p, now, weather, gusty, settings.calidad);
          leavesAround(p, now, gusty, settings.calidad);
          creakAround(p, now, gusty);
          puddlesAround(p, now, weather, settings.calidad);
        }
        if (now % 5 === 0) ambientLoops(p, now, weather, this.wind, hail, fury, tornadoNearLevel(p.id));
        if (now % 100 === 0 || gustStarts) windGust(p, now, gustStarts ? gusty : this.wind);
        this.cloudTimer(p, info, now);
        this.spiderTimer(p, info, now);
        this.strikeTimer(p, info, now);
      } catch (e) {
        logError("tormenta:jugador", e);
      }
    }
    ballsTick(now, settings.calidad);
  }

  /**
   * Empujón de la ráfaga (cada 0.5 s mientras dura) a los jugadores expuestos en survival o aventura:
   * bajo techo, bajo tierra o durante una cinemática no empuja.
   */
  private gustShove(players: Player[], now: number, gust: number): void {
    const push = gustPush(this.wind, gust, this.profile);
    if (push.x === 0 && push.z === 0) return;
    for (const p of players) {
      try {
        if (!isVulnerable(p) || isFilming(p.id)) continue;
        const { shelter } = shelterOf(p, now);
        if (shelter.sheltered || shelter.underground) continue;
        p.applyKnockback({ x: push.x, z: push.z }, push.y);
      } catch (e) {
        if (!isUnloadedError(e)) logError("tormenta:rafaga", e);
      }
    }
  }

  // --------------------------------------------------------------------------- fases

  private onPhase(phase: Phase, resumed: boolean): void {
    log(`fase ${phase}${resumed ? " (reanudada)" : ""}`);
    const label = `${this.profile.color}${this.profile.label}`;
    if (resumed) {
      this.actionBar(`§7Tormenta ${label}§7 en curso`);
      return;
    }
    if (phase === "nubes") {
      this.title("§7§lSe nubla el cielo", `§7Se acerca una tormenta ${label}`);
    } else if (phase === "llovizna") {
      this.actionBar("§7Empieza a chispear... el viento sube");
    } else if (phase === "tormenta") {
      this.title(`${this.profile.color}§l¡Llegó la tormenta!`, "§7Busca refugio bajo techo");
    } else if (phase === "alejandose") {
      this.actionBar("§7La tormenta se está alejando...");
    }
  }

  /** Clima de Minecraft de cada momento; solo manda el cambio (y lo renueva de vez en cuando). */
  private applyWeather(info: PhaseInfo, renew: boolean): void {
    const want = vanillaWeather(info);
    if (want === this.weather && !renew) return;
    this.weather = want;
    const type = want === "tormenta" ? WeatherType.Thunder : want === "lluvia" ? WeatherType.Rain : WeatherType.Clear;
    try {
      overworld().setWeather(type, this.remainingTicks() + 200);
    } catch (e) {
      logError("clima", e);
    }
  }

  private title(title: string, subtitle: string): void {
    for (const p of overworld().getPlayers()) {
      p.onScreenDisplay.setTitle(title, { fadeInDuration: 10, stayDuration: 60, fadeOutDuration: 20, subtitle });
    }
  }

  private actionBar(text: string): void {
    this.hudPausedUntil = system.currentTick + 60;
    for (const p of overworld().getPlayers()) p.onScreenDisplay.setActionBar(text);
  }

  private updateFogAndHud(info: PhaseInfo, hail: number, now: number, settings: Settings): void {
    const tag = eventTag(this.calm !== undefined || activeTornadoes() > 0, hail > 0);
    const hud =
      `${this.profile.color}Tormenta ${this.profile.label} §7· ${phaseLabel(info.phase)}${tag ? ` ${tag}§7` : ""} · ` +
      `${formatDuration(this.remainingTicks())} ${progressBar(1 - info.totalProgress, 16)}`;
    for (const p of world.getAllPlayers()) {
      try {
        const inOverworld = p.dimension.id === OVERWORLD_ID;
        const underground = inOverworld && shelterOf(p, now).shelter.underground;
        const near = inOverworld ? tornadoNearLevel(p.id) : 0;
        applyFog(p, desiredFogLevel(p.dimension.id, info, underground), this.calm !== undefined, near, underground || !inOverworld);
        if (inOverworld && settings.mostrarBarra && now >= this.hudPausedUntil && !isFilming(p.id)) p.onScreenDisplay.setActionBar(hud);
      } catch (e) {
        logError("niebla", e);
      }
    }
  }

  // --------------------------------------------------------------------------- tornados

  private wavesTick(info: PhaseInfo, now: number, players: Player[]): void {
    const s = this.state!;
    if (this.calm) {
      if (now >= this.calm.until) this.releaseWave(players);
      return;
    }
    const due = dueWave(s.plan, info, s.wavesFired);
    if (due === undefined) return;
    // Sin nadie en el mundo normal, la oleada espera.
    const anchor = players[int(mathRng, 0, Math.max(0, players.length - 1))];
    if (!anchor) return;
    this.startCalm(due, s.plan.tornadoes[due]!.count, anchor, now);
  }

  /** Calma tensa: niebla verdosa, sirena, "¡TORNADO!", aullido, y la lluvia casi se detiene. */
  private startCalm(wave: number | undefined, count: number, anchor: Player, now: number): void {
    this.calm = { wave, count, until: now + CALM_TICKS, anchorId: anchor.id };
    for (const p of overworld().getPlayers()) {
      try {
        p.onScreenDisplay.setTitle(count >= OUTBREAK_TITLE_FROM ? "§4§l¡BROTE DE TORNADOS!" : "§4§l¡TORNADO!", {
          fadeInDuration: 5,
          stayDuration: 80,
          fadeOutDuration: 20,
          subtitle: "§7Busca refugio bajo tierra",
        });
        p.playSound(SOUNDS.sirena, { volume: 1 });
        p.playSound(SOUNDS.calma, { volume: 0.9 });
        p.playSound(SOUNDS.aullido, { volume: 0.7, pitch: 0.8 });
      } catch (e) {
        logError("tornado:aviso", e);
      }
    }
    // La niebla verdosa entra ya, sin esperar a la revisión de cada segundo.
    const info = this.phaseInfo();
    if (info) this.updateFogAndHud(info, 0, now, getSettings());
    log(`aviso de tornado: ${count} (oleada ${wave === undefined ? "extra" : wave + 1})`);
  }

  private releaseWave(players: Player[]): void {
    const c = this.calm!;
    this.calm = undefined;
    const anchor = players.find((p) => p.id === c.anchorId) ?? players[0];
    if (anchor) startWave(anchor, c.count, this.wind.angle, this.profile.tornadoChase);
    const s = this.state!;
    if (c.wave !== undefined) {
      s.wavesFired = Math.max(s.wavesFired, c.wave + 1);
      saveStormState(s);
    }
  }

  // --------------------------------------------------------------------------- rayos

  private resetTimers(): void {
    this.nextStrike.clear();
    this.nextCloud.clear();
    this.nextCoreStrike.clear();
  }

  private strikeTimer(player: Player, info: PhaseInfo, now: number): void {
    const timer = this.nextStrike.get(player.id);
    if (timer && now < timer.tick) return;
    if (timer?.armed) {
      if (now - this.lastStrikeTick < MIN_STRIKE_GAP) return;
      this.strikeNear(player, info, now);
    }
    const delay = nextStrikeDelay(info, this.profile, mathRng);
    // Sin rayos en esta fase (nubes o ya muy débil): se vuelve a revisar en 2 s.
    this.nextStrike.set(player.id, delay === null ? { tick: now + 40, armed: false } : { tick: now + delay, armed: true });
  }

  private strikeNear(player: Player, info: PhaseInfo, now: number): void {
    const settings = getSettings();
    const { shelter } = shelterOf(player, now);
    const exposure = { exposed: !shelter.sheltered, vulnerable: isVulnerable(player), lastHitTick: this.lastHit.get(player.id) };
    this.lastStrikeTick = now;
    // En la llovizna los rayos caen lejos: nunca directo.
    if (
      info.phase !== "llovizna" &&
      settings.rayosAJugadores &&
      shouldStrikePlayer(exposure, now, this.profile.directHitChance * info.strength, mathRng)
    ) {
      this.lastHit.set(player.id, now);
      const l = player.location;
      log(`rayo directo a ${player.name}`);
      if (performStrike(player.dimension, { x: l.x, y: l.y, z: l.z }, { terrain: settings.danoTerreno, quality: settings.calidad })) this.strikes++;
      return;
    }
    if (this.groundStrike(player, info, settings)) this.multiStrike(player, info);
  }

  /** Rayo a la columna más alta de unas cuantas al azar alrededor del jugador (o a un pararrayos). */
  private groundStrike(player: Player, info: PhaseInfo, settings: Settings): boolean {
    const dim = player.dimension;
    const samples: ColumnSample[] = [];
    const [minR, maxR] = strikeRingFor(info, this.profile);
    for (let i = 0; i < COLUMNS_BY_QUALITY[settings.calidad]; i++) {
      const pt = randomPointInRing(player.location, minR, maxR, mathRng);
      const y = topBlockY(dim, pt.x, pt.z);
      if (y !== undefined) samples.push({ x: Math.floor(pt.x), y, z: Math.floor(pt.z) });
    }
    const best = pickTallest(samples, mathRng);
    if (!best) return false;
    const rod = findRod(dim, best);
    // De vez en cuando, un rayo gigante (3 % en la Fuerte, 6 % en la Extrema).
    const big = !rod && chance(mathRng, this.profile.giantChance);
    if (big) log(`rayo gigante en ${best.x} ${best.y} ${best.z}`);
    const ok = rod
      ? performStrike(dim, { x: rod.x + 0.5, y: rod.y + 1, z: rod.z + 0.5 }, { terrain: false, absorbed: true, quality: settings.calidad })
      : performStrike(dim, { x: best.x + 0.5, y: best.y + 1, z: best.z + 0.5 }, { big, terrain: settings.danoTerreno, quality: settings.calidad });
    if (ok) this.strikes++;
    return ok;
  }

  /** A veces caen 2-3 rayos casi al mismo tiempo (más en Extrema). */
  private multiStrike(player: Player, info: PhaseInfo): void {
    if (!chance(mathRng, this.profile.multiStrikeChance * info.strength)) return;
    let delay = 0;
    for (let i = int(mathRng, 1, 2); i > 0; i--) {
      delay += int(mathRng, 2, 7);
      system.runTimeout(
        guard("rayo:múltiple", () => {
          const now = this.phaseInfo();
          if (!now || !player.isValid || player.dimension.id !== OVERWORLD_ID) return;
          this.groundStrike(player, now, getSettings());
        }),
        delay,
      );
    }
  }

  private cloudTimer(player: Player, info: PhaseInfo, now: number): void {
    const due = this.nextCloud.get(player.id);
    if (due !== undefined && now < due) return;
    if (due !== undefined && flashesAllowed(info)) {
      cloudFlash(player, now, getSettings().calidad, info.phase !== "tormenta");
    }
    const [min, max] = this.profile.cloudFlashInterval;
    this.nextCloud.set(player.id, now + Math.round(range(mathRng, min, max) / Math.max(info.strength, 0.35)));
  }

  /** Rayos araña: al final de las nubes, en la llovizna y en la tormenta (no en la calma tensa). */
  private spiderTimer(player: Player, info: PhaseInfo, now: number): void {
    const due = this.nextSpider.get(player.id);
    if (due !== undefined && now < due) return;
    const delay = this.calm ? null : spiderDelay(info, this.profile, mathRng);
    if (due !== undefined && delay !== null) spiderBolt(player, now, getSettings().calidad);
    this.nextSpider.set(player.id, now + (delay ?? 40));
  }

  /** El Núcleo atrae rayos cada cierto tiempo mientras hay tormenta. */
  private coreStrikes(info: PhaseInfo, now: number): void {
    if (info.phase !== "tormenta") return;
    const settings = getSettings();
    for (const core of getActiveCores(now)) {
      if (core.dimId !== OVERWORLD_ID) continue;
      const due = this.nextCoreStrike.get(core.key);
      if (due === undefined) {
        this.nextCoreStrike.set(core.key, now + int(mathRng, 60, 200));
        continue;
      }
      if (now < due) continue;
      this.nextCoreStrike.set(core.key, now + Math.round(range(mathRng, 200, 420) / info.strength));
      const l = core.location;
      log(`rayo al núcleo en ${l.x} ${l.y} ${l.z}`);
      if (performStrike(overworld(), { x: l.x + 0.5, y: l.y + 1, z: l.z + 0.5 }, { terrain: false, absorbed: true, quality: settings.calidad })) this.strikes++;
    }
  }

  private maybeSpawnBall(info: PhaseInfo, players: Player[], now: number): void {
    if (info.phase !== "tormenta" || players.length === 0) return;
    if (ballCount() >= this.profile.maxBalls) return;
    // ballPerMinute repartido en revisiones cada segundo.
    if (!chance(mathRng, (this.profile.ballPerMinute / 60) * info.strength)) return;
    const player = players[int(mathRng, 0, players.length - 1)]!;
    if (shelterOf(player, now).shelter.underground) return;
    const at = ballSpawnPoint(player.dimension, player.location);
    if (at) spawnBall(player.dimension, at);
  }
}

export const storm = new StormController();

/** Para los comandos de prueba. */
export function stormStatus(): string {
  const info = storm.phaseInfo();
  const intensity = storm.intensity();
  if (!info || !intensity) return `sin tormenta · tornados ${tornadoCount()}`;
  const w = storm.waves();
  return (
    `${intensity} · ${info.phase} ${Math.round(info.phaseProgress * 100)}% · fuerza ${info.strength.toFixed(2)} · ` +
    `quedan ${formatDuration(storm.remainingTicks())} · rayos ${storm.strikeCount()} · centellas ${ballCount()} · ` +
    `granizo ${storm.hailNow(info).toFixed(2)} · tornados ${tornadoCount()} · oleadas ${w.fired}/${w.planned}` +
    (storm.isCalm() ? " · ¡aviso de tornado!" : "")
  );
}

export const tickStorm = guard("tormenta", () => storm.tick());
