import { system, WeatherType, world, type Player } from "@minecraft/server";
import { formatDuration, phaseLabel, progressBar } from "../core/hud.ts";
import { PROFILES, type Intensity, type IntensityProfile } from "../core/intensity.ts";
import { nextStrikeDelay, phaseAt, totalTicks, type Phase, type PhaseInfo } from "../core/phases.ts";
import { chance, int, mathRng, range } from "../core/random.ts";
import type { StormSource, StormState } from "../core/stormState.ts";
import { pickTallest, randomPointInRing, shouldStrikePlayer, type ColumnSample } from "../core/targeting.ts";
import { cloudFlash, debrisAround, rainAround, updateWind, windGust, type Wind } from "./ambience.ts";
import { ballCount, ballSpawnPoint, ballsTick, clearBalls, spawnBall } from "./ballLightning.ts";
import { OVERWORLD_ID } from "./constants.ts";
import { applyFog, clearFog, desiredFogLevel } from "./fog.ts";
import { findRod } from "./lightningRods.ts";
import { guard, log, logError } from "./log.ts";
import { getSettings, loadStormState, saveStormState } from "./persist.ts";
import { isVulnerable, overworld, shelterOf, topBlockY } from "./players.ts";
import { getActiveCores } from "./coreRegistry.ts";
import { performStrike } from "./strike.ts";

type EndReason = "fin" | "detenida";

interface MutableState {
  intensity: Intensity;
  elapsed: number;
  source: StormSource;
}

/** Ticks mínimos entre dos rayos cualesquiera (para que no caigan todos juntos). */
const MIN_STRIKE_GAP = 4;
/** Columnas que se prueban para cada rayo; gana la más alta. */
const COLUMNS_BY_QUALITY = { baja: 3, normal: 4, alta: 6 } as const;

class StormController {
  private state: MutableState | undefined;
  private profile: IntensityProfile = PROFILES.fuerte;
  private lastPhase: Phase | undefined;
  /** Próximo rayo por jugador; "armed" = ya toca un rayo de verdad (no solo revisar la fase). */
  private readonly nextStrike = new Map<string, { tick: number; armed: boolean }>();
  private readonly nextCloud = new Map<string, number>();
  private readonly lastHit = new Map<string, number>();
  private readonly nextCoreStrike = new Map<string, number>();
  private readonly wind: Wind = { angle: Math.random() * Math.PI * 2, speed: 0 };
  private lastStrikeTick = -1000;
  /** Rayos que han caído en esta tormenta (para el comando de estado). */
  private strikes = 0;
  /** Para que el HUD no tape un mensaje recién mostrado. */
  private hudPausedUntil = 0;
  private readonly endListeners: ((reason: EndReason) => void)[] = [];

  onEnd(listener: (reason: EndReason) => void): void {
    this.endListeners.push(listener);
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

  /**
   * Inicia una tormenta. Si ya hay una: las naturales no la reemplazan; desde el menú o el bloque
   * se cambia la fuerza sin repetir el aviso si la tormenta ya había llegado.
   */
  start(intensity: Intensity, source: StormSource): boolean {
    const profile = PROFILES[intensity];
    if (this.state) {
      if (source === "natural") return false;
      const phase = this.phaseInfo()?.phase;
      const elapsed = phase === "aviso" ? Math.min(this.state.elapsed, profile.warningTicks) : profile.warningTicks;
      this.state = { intensity, elapsed, source };
      this.profile = profile;
      this.lastPhase = phaseAt(elapsed, profile).phase;
      this.applyWeather(this.lastPhase);
      this.nextStrike.clear();
      this.title(`${profile.color}§lTormenta ${profile.label}`, "§7La tormenta cambia de fuerza");
      saveStormState(this.state);
      log(`tormenta cambiada a ${intensity} (${source})`);
      return true;
    }
    this.state = { intensity, elapsed: 0, source };
    this.profile = profile;
    this.lastPhase = undefined;
    this.strikes = 0;
    this.resetTimers();
    saveStormState(this.state);
    log(`tormenta iniciada: ${intensity} (${source})`);
    return true;
  }

  stop(reason: EndReason): void {
    if (!this.state) return;
    const intensity = this.state.intensity;
    this.state = undefined;
    this.lastPhase = undefined;
    this.resetTimers();
    clearBalls();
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

  /** Para pruebas: salta el aviso y va directo a la tormenta. */
  skipWarning(): boolean {
    if (!this.state || this.phaseInfo()?.phase !== "aviso") return false;
    this.state.elapsed = this.profile.warningTicks - 1;
    return true;
  }

  /** Al cargar el mundo: si se cerró a media tormenta, sigue donde iba. */
  resume(): void {
    const saved: StormState | undefined = loadStormState();
    if (!saved) return;
    this.state = { intensity: saved.intensity, elapsed: saved.elapsed, source: saved.source };
    this.profile = PROFILES[saved.intensity];
    this.lastPhase = undefined;
    this.resetTimers();
    log(`tormenta reanudada: ${saved.intensity} en el tick ${saved.elapsed}`);
  }

  /** Un jugador entra al mundo: niebla correcta (o ninguna). */
  syncPlayer(player: Player): void {
    clearFog(player);
    this.nextStrike.delete(player.id);
    this.nextCloud.delete(player.id);
    if (this.state) player.onScreenDisplay.setActionBar(`${this.profile.color}Hay una tormenta ${this.profile.label.toLowerCase()} en curso`);
  }

  forgetPlayer(id: string): void {
    this.nextStrike.delete(id);
    this.nextCloud.delete(id);
    this.lastHit.delete(id);
  }

  /** Corre cada tick. */
  tick(): void {
    if (!this.state) return;
    this.state.elapsed++;
    const info = phaseAt(this.state.elapsed, this.profile);
    if (info.phase !== this.lastPhase) {
      const first = this.lastPhase === undefined;
      this.lastPhase = info.phase;
      if (info.phase === "terminada") {
        this.stop("fin");
        return;
      }
      this.onPhase(info.phase, first);
    }
    const now = system.currentTick;
    const settings = getSettings();
    const players = overworld().getPlayers();

    if (now % 20 === 0) {
      updateWind(this.wind, this.state.intensity, info);
      this.updateFogAndHud(info, now);
      this.maybeSpawnBall(info, players, now);
      this.coreStrikes(info, now);
    }
    if (now % 600 === 0) this.applyWeather(info.phase);
    if (now % 100 === 0) saveStormState(this.state);

    for (const p of players) {
      try {
        if (now % 2 === 0) rainAround(p, now, info, this.wind, settings.calidad);
        if (now % 10 === 0) debrisAround(p, now, info, this.wind, settings.calidad);
        if (now % 100 === 0) windGust(p, now, this.wind);
        this.cloudTimer(p, info, now);
        this.strikeTimer(p, info, now);
      } catch (e) {
        logError("tormenta:jugador", e);
      }
    }
    ballsTick(now, settings.calidad);
  }

  // --------------------------------------------------------------------------- fases

  private onPhase(phase: Phase, resumed: boolean): void {
    this.applyWeather(phase);
    const label = `${this.profile.color}${this.profile.label}`;
    if (resumed && phase !== "aviso") {
      this.actionBar(`§7Tormenta ${label}§7 en curso`);
      return;
    }
    if (phase === "aviso") {
      this.title("§e§lTormenta eléctrica", `§7Se acerca una tormenta ${label}`);
      for (const p of overworld().getPlayers()) cloudFlash(p, system.currentTick, getSettings().calidad, true);
    } else if (phase === "tormenta") {
      this.title(`${this.profile.color}§l¡Llegó la tormenta!`, "§7Busca refugio bajo techo");
    } else if (phase === "disipacion") {
      this.actionBar("§7La tormenta se está alejando...");
    }
  }

  private applyWeather(phase: Phase): void {
    const dim = overworld();
    const remaining = this.remainingTicks() + 200;
    if (phase === "tormenta") dim.setWeather(WeatherType.Thunder, remaining);
    else if (phase === "aviso" || phase === "disipacion") dim.setWeather(WeatherType.Rain, remaining);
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

  private updateFogAndHud(info: PhaseInfo, now: number): void {
    const hud =
      `${this.profile.color}Tormenta ${this.profile.label} §7· ${phaseLabel(info.phase)} · ` +
      `${formatDuration(this.remainingTicks())} ${progressBar(1 - info.totalProgress, 16)}`;
    for (const p of world.getAllPlayers()) {
      try {
        const inOverworld = p.dimension.id === OVERWORLD_ID;
        const underground = inOverworld && shelterOf(p, now).shelter.underground;
        applyFog(p, desiredFogLevel(p.dimension.id, info, underground));
        if (inOverworld && now >= this.hudPausedUntil) p.onScreenDisplay.setActionBar(hud);
      } catch (e) {
        logError("niebla", e);
      }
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
    // Sin rayos en esta fase (aviso o ya muy débil): se vuelve a revisar en 2 s.
    this.nextStrike.set(player.id, delay === null ? { tick: now + 40, armed: false } : { tick: now + delay, armed: true });
  }

  private strikeNear(player: Player, info: PhaseInfo, now: number): void {
    const settings = getSettings();
    const dim = player.dimension;
    const { shelter } = shelterOf(player, now);
    const exposure = { exposed: !shelter.sheltered, vulnerable: isVulnerable(player), lastHitTick: this.lastHit.get(player.id) };
    this.lastStrikeTick = now;
    if (settings.rayosAJugadores && shouldStrikePlayer(exposure, now, this.profile.directHitChance * info.strength, mathRng)) {
      this.lastHit.set(player.id, now);
      const l = player.location;
      log(`rayo directo a ${player.name}`);
      if (performStrike(dim, { x: l.x, y: l.y, z: l.z }, { terrain: settings.danoTerreno, quality: settings.calidad })) this.strikes++;
      return;
    }
    const samples: ColumnSample[] = [];
    const [minR, maxR] = this.profile.strikeRadius;
    for (let i = 0; i < COLUMNS_BY_QUALITY[settings.calidad]; i++) {
      const pt = randomPointInRing(player.location, minR, maxR, mathRng);
      const y = topBlockY(dim, pt.x, pt.z);
      if (y !== undefined) samples.push({ x: Math.floor(pt.x), y, z: Math.floor(pt.z) });
    }
    const best = pickTallest(samples, mathRng);
    if (!best) return;
    const rod = findRod(dim, best);
    const ok = rod
      ? performStrike(dim, { x: rod.x + 0.5, y: rod.y + 1, z: rod.z + 0.5 }, { terrain: false, absorbed: true, quality: settings.calidad })
      : performStrike(dim, { x: best.x + 0.5, y: best.y + 1, z: best.z + 0.5 }, { terrain: settings.danoTerreno, quality: settings.calidad });
    if (ok) this.strikes++;
  }

  private cloudTimer(player: Player, info: PhaseInfo, now: number): void {
    const due = this.nextCloud.get(player.id);
    if (due !== undefined && now < due) return;
    if (due !== undefined && info.strength > 0.05) {
      cloudFlash(player, now, getSettings().calidad, info.phase !== "tormenta");
    }
    const [min, max] = this.profile.cloudFlashInterval;
    this.nextCloud.set(player.id, now + Math.round(range(mathRng, min, max) / Math.max(info.strength, 0.35)));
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
  if (!info || !intensity) return "sin tormenta";
  return (
    `${intensity} · ${info.phase} · fuerza ${info.strength.toFixed(2)} · quedan ${formatDuration(storm.remainingTicks())} · ` +
    `rayos ${storm.strikeCount()} · centellas ${ballCount()}`
  );
}

export const tickStorm = guard("tormenta", () => storm.tick());
