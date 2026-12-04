import { MolangVariableMap, type Player, type Vector3 } from "@minecraft/server";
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
  JOIN_BOOST,
  JOIN_BOOST_TICKS,
  SKY_RADIUS,
  splitForEmitter,
} from "../core/clouds.ts";
import type { PhaseInfo } from "../core/phases.ts";
import { int, mathRng, range } from "../core/random.ts";
import { QUALITY_MULTIPLIER, type Quality } from "../core/settings.ts";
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
  boostUntil: number;
  nextCurtain: number;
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
  else skies.set(playerId, { acc: 0, boostUntil: now + JOIN_BOOST_TICKS, nextCurtain: now + 20 });
}

export function forgetSky(playerId: string): void {
  skies.delete(playerId);
}

export function clearSkies(): void {
  skies.clear();
}

/** Corre cada tick por cada jugador del Overworld mientras hay tormenta. */
export function skyTick(player: Player, now: number, info: PhaseInfo, wind: Wind, quality: Quality): void {
  let s = skies.get(player.id);
  if (!s) {
    // Primera vez que lo vemos en esta tormenta: le llenamos el cielo rápido.
    s = { acc: 0, boostUntil: now + JOIN_BOOST_TICKS, nextCurtain: now + 20 };
    skies.set(player.id, s);
  }
  if (shelterOf(player, now).shelter.underground) return;
  const q = QUALITY_MULTIPLIER[quality];
  s.acc += cloudClustersPerSecond(info, q, now < s.boostUntil ? JOIN_BOOST : 1) / 20;
  for (let i = 0; i < 3 && s.acc >= 1; i++) {
    s.acc -= 1;
    spawnCluster(player, now, info, wind);
  }
  if (s.acc > 3) s.acc = 0;
  if (now >= s.nextCurtain) {
    s.nextCurtain = now + CURTAIN_INTERVAL_TICKS;
    spawnCurtains(player, now, info, wind, q);
  }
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

/** Brillo de relámpago dentro de las nubes en `center` (solo lo ve `player`). */
export function cloudGlow(player: Player, center: Vector3, size: number): void {
  const p = player.location;
  const split = splitForEmitter(center.x - p.x, center.z - p.z);
  trySpawn(player, PARTICLES.nubeBrillo, { x: p.x + split.ex, y: center.y, z: p.z + split.ez }, vars({ ox: split.ox, oy: 0, oz: split.oz, size }));
}
