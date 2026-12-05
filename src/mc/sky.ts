import { MolangVariableMap, world, type Player, type Vector3 } from "@minecraft/server";
import {
  alongWind,
  cloudBaseY,
  cloudCluster,
  cloudClustersPerSecond,
  cloudCovers,
  cloudDriftSpeed,
  cloudShade,
  CURTAIN_DISTANCE,
  CURTAIN_INTERVAL_TICKS,
  curtainCount,
  cloudLifeRange,
  deckSheetsPerSecond,
  deckY,
  JOIN_BOOST,
  JOIN_BOOST_TICKS,
  scudPerSecond,
  SKY_RADIUS,
  splitForEmitter,
} from "../core/clouds.ts";
import type { PhaseInfo } from "../core/phases.ts";
import { int, mathRng, range } from "../core/random.ts";
import { QUALITY_MULTIPLIER, type Quality } from "../core/settings.ts";
import { afterStormLight, rainbowPlacement, rainWallPoints, sunAt, sunRayPoint, type SunView } from "../core/visuals.ts";
import type { Wind } from "./ambience.ts";
import { PARTICLES } from "./constants.ts";
import { shelterOf } from "./players.ts";

/**
 * Cielo de nubes por jugador (cada quien ve el suyo): racimos de bolas de nube y láminas oscuras
 * que llegan desde contra el viento, derivan con él y se oscurecen poco a poco; cortinas de lluvia
 * a lo lejos y brillos de relámpago dentro de las nubes.
 */

interface SkyState {
  /** Racimos acumulados (fracción) por crear. */
  acc: number;
  /** Láminas del techo y jirones acumulados (fracción) por crear. */
  deckAcc: number;
  scudAcc: number;
  boostUntil: number;
  nextCurtain: number;
  /** Siguiente tanda de la pared de lluvia, siguiente arcoíris y haces de sol acumulados. */
  nextWall: number;
  nextRainbow: number;
  rayAcc: number;
}

/** Cada cuánto se agregan cortinas a la pared de lluvia (ticks). */
const RAIN_WALL_EVERY = 40;
/** Un arcoíris dura 30 s y sale otro cada 21 s: se enciman al desvanecerse y nunca parpadea. */
const RAINBOW_EVERY = 420;
const RAINBOW_LIFE = 30;
/** Medio alto del arcoíris (bloques; el ancho es el doble). */
const RAINBOW_HALF_HEIGHT = 36;
/** Haces de sol por segundo con el cielo ya despejándose (calidad Normal). */
const SUN_RAYS_PER_SECOND = 0.7;

/** El techo es más oscuro que las nubes de abajo; los jirones, todavía más. */
const DECK_SHADE = 0.7;
const SCUD_SHADE = 0.6;
/** Medio ancho de cada lámina del techo (28 bloques de lado). */
const DECK_SHEET_HALF = 14;
/** El techo no se pone si queda a menos de esto sobre el jugador (p. ej. en una montaña muy alta). */
const DECK_MIN_ABOVE = 12;
/** Color del cielo verde antes de los tornados. */
const GREEN_SKY = { r: 0.2, g: 0.42, b: 0.3 } as const;

/** Gris del cielo, teñido de verde según `tint` (0..1). */
function skyColor(gray: number, tint: number): { r: number; g: number; b: number } {
  const t = Math.max(0, Math.min(1, tint));
  return { r: gray + (GREEN_SKY.r - gray) * t, g: gray + (GREEN_SKY.g - gray) * t, b: gray + (GREEN_SKY.b - gray) * t };
}

function newSky(now: number): SkyState {
  return { acc: 0, deckAcc: 0, scudAcc: 0, boostUntil: now + JOIN_BOOST_TICKS, nextCurtain: now + 20, nextWall: now + 10, nextRainbow: now, rayAcc: 0 };
}

const skies = new Map<string, SkyState>();

function vars(values: Record<string, number>): MolangVariableMap {
  const m = new MolangVariableMap();
  for (const [k, v] of Object.entries(values)) m.setFloat(`variable.${k}`, v);
  return m;
}

function trySpawn(player: Player, effect: string, at: Vector3, v: MolangVariableMap): boolean {
  try {
    player.spawnParticle(effect, at, v);
    return true;
  } catch {
    // Chunk sin cargar o fuera del mundo: esa nube no sale.
    return false;
  }
}

/** Altura del suelo bajo el jugador (no la del jugador: si vuela, las nubes no lo siguen). */
function groundOf(player: Player, now: number): number {
  const feet = Math.floor(player.location.y);
  const top = shelterOf(player, now).topY;
  return top === undefined ? feet : Math.min(feet, top);
}

/** Al entrar al mundo o al reanudar la tormenta: el cielo se llena rápido unos segundos. */
export function boostSky(playerId: string, now: number): void {
  const s = skies.get(playerId);
  if (s) s.boostUntil = now + JOIN_BOOST_TICKS;
  else skies.set(playerId, newSky(now));
}

export function forgetSky(playerId: string): void {
  skies.delete(playerId);
}

export function clearSkies(): void {
  skies.clear();
}

/**
 * Corre cada tick por cada jugador del Overworld mientras hay tormenta. `tint` (0..1) tiñe de
 * verde el techo y los jirones (la calma antes de los tornados).
 */
export function skyTick(player: Player, now: number, info: PhaseInfo, wind: Wind, quality: Quality, tint = 0): void {
  let s = skies.get(player.id);
  if (!s) {
    // Primera vez que lo vemos en esta tormenta: le llenamos el cielo rápido.
    s = newSky(now);
    skies.set(player.id, s);
  }
  if (shelterOf(player, now).shelter.underground) return;
  const q = QUALITY_MULTIPLIER[quality];
  const boost = now < s.boostUntil ? JOIN_BOOST : 1;
  s.acc += cloudClustersPerSecond(info, q, boost) / 20;
  for (let i = 0; i < 3 && s.acc >= 1; i++) {
    s.acc -= 1;
    spawnCluster(player, now, info, wind);
  }
  if (s.acc > 3) s.acc = 0;
  // En la calma el techo se renueva rápido para que el verde se note.
  s.deckAcc += (deckSheetsPerSecond(info, q) * boost * (tint > 0 ? 3 : 1)) / 20;
  for (let i = 0; i < 4 && s.deckAcc >= 1; i++) {
    s.deckAcc -= 1;
    spawnDeckSheet(player, now, info, wind, tint);
  }
  if (s.deckAcc > 4) s.deckAcc = 0;
  s.scudAcc += scudPerSecond(info, q) / 20;
  for (let i = 0; i < 2 && s.scudAcc >= 1; i++) {
    s.scudAcc -= 1;
    spawnScud(player, now, info, wind, tint);
  }
  if (s.scudAcc > 2) s.scudAcc = 0;
  if (now >= s.nextCurtain) {
    s.nextCurtain = now + CURTAIN_INTERVAL_TICKS;
    spawnCurtains(player, now, info, wind, q);
  }
  if (now >= s.nextWall) {
    s.nextWall = now + RAIN_WALL_EVERY;
    spawnRainWall(player, now, info, wind, q);
  }
  const light = afterStormLight(info);
  if (light > 0) afterStormSky(player, now, s, light, q);
}

function spawnCluster(player: Player, now: number, info: PhaseInfo, wind: Wind): void {
  const p = player.location;
  // Punto al azar del disco del cielo, parejo por área.
  const r = SKY_RADIUS * Math.sqrt(mathRng.next());
  const a = range(mathRng, 0, Math.PI * 2);
  const dx = Math.cos(a) * r;
  const dz = Math.sin(a) * r;
  if (!cloudCovers(alongWind(dx, dz, wind.angle, SKY_RADIUS), info)) return;
  const c = cloudCluster(info, mathRng);
  const base = cloudBaseY(groundOf(player, now), player.dimension.heightRange.max);
  const split = splitForEmitter(dx, dz);
  const drift = { wx: Math.cos(wind.angle), wz: Math.sin(wind.angle), ws: cloudDriftSpeed(wind.speed) };
  const at = { x: p.x + split.ex, y: base + range(mathRng, 4, 12), z: p.z + split.ez };
  const ok = trySpawn(
    player,
    PARTICLES.nubeBola,
    at,
    vars({ ox: split.ox, oy: 0, oz: split.oz, spread: c.spread, count: c.count, size: c.size, shade: c.shade, alpha: c.alpha, life: c.life, ...drift }),
  );
  if (!ok) return;
  // Lámina plana y más oscura debajo del racimo: la base de la nube.
  trySpawn(
    player,
    PARTICLES.nubeBase,
    { x: at.x, y: base, z: at.z },
    vars({ ox: split.ox, oy: 0, oz: split.oz, spread: c.spread * 0.4, count: 1, size: c.size, shade: c.shade, alpha: c.alpha * 0.8, life: c.life, ...drift }),
  );
}

/**
 * Lámina plana y oscura del techo de nubes (arriba de nuestras nubes, abajo de las vanilla). Llega
 * desde contra el viento igual que las nubes. Las verdes de la calma van un poco abajo y duran poco.
 */
function spawnDeckSheet(player: Player, now: number, info: PhaseInfo, wind: Wind, tint: number): void {
  const p = player.location;
  const y = deckY(cloudBaseY(groundOf(player, now), player.dimension.heightRange.max));
  if (y <= p.y + DECK_MIN_ABOVE) return;
  const r = SKY_RADIUS * Math.sqrt(mathRng.next());
  const a = range(mathRng, 0, Math.PI * 2);
  const dx = Math.cos(a) * r;
  const dz = Math.sin(a) * r;
  if (!cloudCovers(alongWind(dx, dz, wind.angle, SKY_RADIUS), info)) return;
  const split = splitForEmitter(dx, dz);
  const green = tint > 0;
  const c = skyColor(cloudShade(info.darkness) * DECK_SHADE, tint);
  const [lo, hi] = cloudLifeRange(info);
  trySpawn(
    player,
    PARTICLES.techoNube,
    { x: p.x + split.ex, y: y + range(mathRng, -1.5, 1.5) - (green ? 2.5 : 0), z: p.z + split.ez },
    vars({
      ox: split.ox,
      oy: 0,
      oz: split.oz,
      spread: 4,
      count: 1,
      size: DECK_SHEET_HALF,
      ...c,
      alpha: green ? 0.7 : 0.95,
      life: green ? range(mathRng, 10, 16) : range(mathRng, lo, hi),
      wx: Math.cos(wind.angle),
      wz: Math.sin(wind.angle),
      ws: cloudDriftSpeed(wind.speed) * 0.8,
    }),
  );
}

/** Jirones: pedazos de nube bajos y oscuros que llegan de contra el viento y cruzan rápido por encima. */
function spawnScud(player: Player, now: number, info: PhaseInfo, wind: Wind, tint: number): void {
  const p = player.location;
  const base = cloudBaseY(groundOf(player, now), player.dimension.heightRange.max);
  const r = range(mathRng, 20, 90);
  const a = wind.angle + Math.PI + range(mathRng, -1.1, 1.1);
  const split = splitForEmitter(Math.cos(a) * r, Math.sin(a) * r);
  const c = skyColor(cloudShade(info.darkness) * SCUD_SHADE, tint);
  trySpawn(
    player,
    PARTICLES.jiron,
    { x: p.x + split.ex, y: Math.max(p.y + 14, base - range(mathRng, 10, 22)), z: p.z + split.ez },
    vars({
      ox: split.ox,
      oy: 0,
      oz: split.oz,
      spread: 6,
      count: int(mathRng, 1, 3),
      size: range(mathRng, 5, 9),
      ...c,
      alpha: range(mathRng, 0.55, 0.8),
      life: range(mathRng, 10, 16),
      wx: Math.cos(wind.angle),
      wz: Math.sin(wind.angle),
      ws: cloudDriftSpeed(wind.speed) * 2.5 + 3,
    }),
  );
}

function spawnCurtains(player: Player, now: number, info: PhaseInfo, wind: Wind, q: number): void {
  const n = curtainCount(info, q, mathRng);
  if (n === 0) return;
  const p = player.location;
  const ground = groundOf(player, now);
  const base = cloudBaseY(ground, player.dimension.heightRange.max);
  const half = (base - ground) / 2;
  for (let i = 0; i < n; i++) {
    const r = range(mathRng, CURTAIN_DISTANCE[0], CURTAIN_DISTANCE[1]);
    const a = range(mathRng, 0, Math.PI * 2);
    const split = splitForEmitter(Math.cos(a) * r, Math.sin(a) * r);
    trySpawn(
      player,
      PARTICLES.cortina,
      { x: p.x + split.ex, y: ground + half, z: p.z + split.ez },
      vars({
        ox: split.ox,
        oy: 0,
        oz: split.oz,
        spread: 8,
        count: int(mathRng, 1, 3),
        size: half,
        shade: cloudShade(info.darkness),
        alpha: 0.22 + 0.3 * info.rain,
        life: range(mathRng, 6, 10),
        wx: Math.cos(wind.angle),
        wz: Math.sin(wind.angle),
        ws: cloudDriftSpeed(wind.speed) * 0.8,
      }),
    );
  }
}

/** La pared de lluvia: cortinas oscuras bajo el frente que llega (o bajo la tormenta que se va). */
function spawnRainWall(player: Player, now: number, info: PhaseInfo, wind: Wind, q: number): void {
  const points = rainWallPoints(info, wind.angle, q, mathRng);
  if (points.length === 0) return;
  const p = player.location;
  const ground = groundOf(player, now);
  const base = cloudBaseY(ground, player.dimension.heightRange.max);
  const half = (base - ground) / 2;
  for (const off of points) {
    const split = splitForEmitter(off.x, off.z);
    trySpawn(
      player,
      PARTICLES.cortina,
      { x: p.x + split.ex, y: ground + half, z: p.z + split.ez },
      vars({
        ox: split.ox,
        oy: 0,
        oz: split.oz,
        spread: 10,
        count: int(mathRng, 2, 3),
        size: half,
        shade: cloudShade(Math.max(info.darkness, 0.75)),
        alpha: range(mathRng, 0.45, 0.6),
        life: range(mathRng, 7, 10),
        wx: Math.cos(wind.angle),
        wz: Math.sin(wind.angle),
        ws: cloudDriftSpeed(wind.speed) * 0.8,
      }),
    );
  }
}

/** Ya que se va la tormenta (de día): el arcoíris del lado contrario al sol y haces de sol entre las nubes. */
function afterStormSky(player: Player, now: number, s: SkyState, light: number, q: number): void {
  const sun = sunAt(world.getTimeOfDay());
  if (!sun) return;
  if (now >= s.nextRainbow) {
    s.nextRainbow = now + RAINBOW_EVERY;
    spawnRainbow(player, sun, light);
  }
  s.rayAcc += (SUN_RAYS_PER_SECOND * light * q) / 20;
  if (s.rayAcc < 1) return;
  s.rayAcc = Math.min(s.rayAcc - 1, 1);
  spawnSunRay(player, now, sun, light);
}

function spawnRainbow(player: Player, sun: SunView, light: number): void {
  const eye = player.getHeadLocation();
  const place = rainbowPlacement(sun);
  const split = splitForEmitter(place.dx, place.dz);
  trySpawn(
    player,
    PARTICLES.arcoiris,
    { x: eye.x + split.ex, y: eye.y + place.dy + RAINBOW_HALF_HEIGHT, z: eye.z + split.ez },
    vars({ ox: split.ox, oy: 0, oz: split.oz, size: RAINBOW_HALF_HEIGHT, alpha: 0.3 + 0.2 * light, life: RAINBOW_LIFE }),
  );
}

function spawnSunRay(player: Player, now: number, sun: SunView, light: number): void {
  const p = player.location;
  const off = sunRayPoint(sun, mathRng);
  const ground = groundOf(player, now);
  const half = (cloudBaseY(ground, player.dimension.heightRange.max) - ground) / 2;
  const split = splitForEmitter(off.x, off.z);
  trySpawn(
    player,
    PARTICLES.rayoSol,
    { x: p.x + split.ex, y: ground + half, z: p.z + split.ez },
    vars({
      ox: split.ox,
      oy: 0,
      oz: split.oz,
      size: half,
      width: range(mathRng, 2.5, 5),
      alpha: 0.14 + 0.12 * light,
      life: range(mathRng, 6, 10),
      tilt: range(mathRng, -8, 8),
    }),
  );
}

/** Comando de prueba: el arcoíris y unos haces de sol ya. false si es de noche. */
export function previewAfterStorm(player: Player, now: number): boolean {
  const sun = sunAt(world.getTimeOfDay());
  if (!sun) return false;
  spawnRainbow(player, sun, 1);
  for (let i = 0; i < 6; i++) spawnSunRay(player, now, sun, 1);
  return true;
}

/** Comando de prueba: la pared de lluvia enfrente del jugador, como si llegara la tormenta. */
export function previewRainWall(player: Player, now: number): void {
  const view = player.getViewDirection();
  // El viento sopla desde donde mira el jugador hacia él: la pared queda enfrente.
  const wind = { angle: Math.atan2(-view.z, -view.x), speed: 0.6 };
  const front: PhaseInfo = { phase: "nubes", phaseProgress: 0.3, totalProgress: 0.1, strength: 0, darkness: 0.4, cover: 0.25, rain: 0, wind: 0.5 };
  for (let i = 0; i < 3; i++) spawnRainWall(player, now, front, wind, 1);
}

/** Brillo de relámpago dentro de las nubes en `center` (solo lo ve `player`). */
export function cloudGlow(player: Player, center: Vector3, size: number): void {
  const p = player.location;
  const split = splitForEmitter(center.x - p.x, center.z - p.z);
  trySpawn(player, PARTICLES.nubeBrillo, { x: p.x + split.ex, y: center.y, z: p.z + split.ez }, vars({ ox: split.ox, oy: 0, oz: split.oz, size }));
}
