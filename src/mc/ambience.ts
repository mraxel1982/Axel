import { MolangVariableMap, type Player, type Vector3 } from "@minecraft/server";
import { generateBolt } from "../core/bolt.ts";
import { windSpeed } from "../core/clouds.ts";
import { rainMix } from "../core/environment.ts";
import type { IntensityProfile } from "../core/intensity.ts";
import { GRASS_COLOR, isGrassPlant, LEAF_SAMPLE_RADIUS, leafColor, leafColumns, leafCount } from "../core/leaves.ts";
import type { PhaseInfo } from "../core/phases.ts";
import { mathRng, range } from "../core/random.ts";
import { QUALITY_MULTIPLIER, type Quality } from "../core/settings.ts";
import { loopPeriodTicks, loopVolumes, type LoopSound } from "../core/soundscape.ts";
import { drawBolt } from "./boltRender.ts";
import { PARTICLES, SOUNDS } from "./constants.ts";
import { playThunder } from "./feedback.ts";
import { shelterOf } from "./players.ts";
import { cloudGlow } from "./sky.ts";

/** Viento: cambia de dirección poco a poco durante la tormenta. */
export interface Wind {
  angle: number;
  /** 0..~1.25 */
  speed: number;
}

export function updateWind(wind: Wind, profile: IntensityProfile, info: PhaseInfo): void {
  wind.angle += range(mathRng, -0.06, 0.06);
  wind.speed = windSpeed(profile, info);
}

export function windVector(wind: Wind): { wx: number; wz: number } {
  return { wx: Math.cos(wind.angle) * wind.speed, wz: Math.sin(wind.angle) * wind.speed };
}

function vars(values: Record<string, number>): MolangVariableMap {
  const m = new MolangVariableMap();
  for (const [k, v] of Object.entries(values)) m.setFloat(`variable.${k}`, v);
  return m;
}

/**
 * De dónde sale una ráfaga de lluvia o granizo para un jugador: arriba de su cabeza o de su techo
 * (así choca con el techo y no cae dentro de la casa), corrida contra el viento para que lo
 * inclinado le caiga encima y hacia donde camina.
 */
export function burstOrigin(player: Player, now: number, wind: Wind, slant: number): Vector3 {
  const { topY } = shelterOf(player, now);
  const head = player.getHeadLocation();
  const vel = player.getVelocity();
  const { wx, wz } = windVector(wind);
  const y = Math.min(player.dimension.heightRange.max - 1, Math.max(head.y + 11, (topY ?? -Infinity) + 1.5));
  return { x: head.x - wx * slant * 11 + vel.x * 10, y, z: head.z - wz * slant * 11 + vel.z * 10 };
}

/** Llovizna fina y aguacero en diagonal alrededor de un jugador (solo él los ve). Llamar cada 2 ticks. */
export function rainAround(player: Player, now: number, info: PhaseInfo, wind: Wind, quality: Quality): void {
  if (shelterOf(player, now).shelter.underground) return;
  const mix = rainMix(info.rain, QUALITY_MULTIPLIER[quality]);
  if (mix.drizzle <= 0 && mix.rain <= 0) return;
  const slant = 0.35;
  const at = burstOrigin(player, now, wind, slant);
  const { wx, wz } = windVector(wind);
  if (mix.rain > 0) player.spawnParticle(PARTICLES.lluvia, at, vars({ count: mix.rain, radius: 11, wx: wx * slant, wz: wz * slant }));
  if (mix.drizzle > 0) player.spawnParticle(PARTICLES.llovizna, at, vars({ count: mix.drizzle, radius: 12, wx, wz }));
}

/** Basura (hojas secas, polvo) que vuela con las ráfagas en plena tormenta. Llamar cada 10 ticks. */
export function debrisAround(player: Player, now: number, info: PhaseInfo, wind: Wind, quality: Quality): void {
  if (info.phase !== "tormenta" || wind.speed < 0.5) return;
  if (shelterOf(player, now).shelter.underground) return;
  const count = Math.round(5 * wind.speed * QUALITY_MULTIPLIER[quality]);
  if (count <= 0) return;
  const { wx, wz } = windVector(wind);
  const p = player.location;
  player.spawnParticle(PARTICLES.viento, { x: p.x - wx * 8, y: p.y + 2, z: p.z - wz * 8 }, vars({ count, wx, wz }));
}

interface PlayerAmbience {
  /** Qué tanto hay árboles alrededor (0..1, suavizado). */
  leaves: number;
  /** Próximo tick en que se repite cada bucle de sonido. */
  next: Partial<Record<LoopSound, number>>;
}

const ambience = new Map<string, PlayerAmbience>();

function stateOf(id: string): PlayerAmbience {
  let s = ambience.get(id);
  if (!s) {
    s = { leaves: 0, next: {} };
    ambience.set(id, s);
  }
  return s;
}

export function forgetAmbience(id: string): void {
  ambience.delete(id);
}

/**
 * Hojas que se desprenden de las copas cercanas (con el color de cada árbol) y briznas de pasto.
 * También mide qué tanto hay árboles alrededor, para el sonido del follaje. Llamar cada 10 ticks.
 */
export function leavesAround(player: Player, now: number, wind: Wind, quality: Quality): void {
  const s = stateOf(player.id);
  if (shelterOf(player, now).shelter.underground) {
    s.leaves = 0;
    return;
  }
  const q = QUALITY_MULTIPLIER[quality];
  const columns = leafColumns(q);
  const count = leafCount(wind.speed, q);
  const dir = { wx: Math.cos(wind.angle), wz: Math.sin(wind.angle) };
  const dim = player.dimension;
  const p = player.location;
  let found = 0;
  for (let i = 0; i < columns; i++) {
    const x = Math.floor(p.x + range(mathRng, -LEAF_SAMPLE_RADIUS, LEAF_SAMPLE_RADIUS));
    const z = Math.floor(p.z + range(mathRng, -LEAF_SAMPLE_RADIUS, LEAF_SAMPLE_RADIUS));
    try {
      const top = dim.getTopmostBlock({ x, z });
      if (!top || !top.isValid) continue;
      const color = leafColor(top.typeId);
      const y = top.location.y;
      if (color) {
        found++;
        if (count > 0) {
          const [r, g, b] = color;
          player.spawnParticle(PARTICLES.hoja, { x: x + 0.5, y: y + 0.3, z: z + 0.5 }, vars({ r, g, b, ...dir, power: wind.speed, count }));
        }
      } else if (count > 0 && isGrassPlant(top.typeId)) {
        const [r, g, b] = GRASS_COLOR;
        player.spawnParticle(PARTICLES.pasto, { x: x + 0.5, y: y + 0.4, z: z + 0.5 }, vars({ r, g, b, ...dir, power: wind.speed, count }));
      }
    } catch {
      // Columna sin cargar: se ignora.
    }
  }
  s.leaves = s.leaves * 0.7 + (found / columns) * 0.3;
}

const LOOP_IDS: Readonly<Record<LoopSound, string>> = {
  llovizna: SOUNDS.llovizna,
  lluvia: SOUNDS.lluvia,
  lluviaTecho: SOUNDS.lluviaTecho,
  granizo: SOUNDS.granizo,
  granizoTecho: SOUNDS.granizoTecho,
  hojas: SOUNDS.hojas,
  aullido: SOUNDS.aullido,
  lluviaFuria: SOUNDS.lluviaFuria,
  vientoHuracan: SOUNDS.vientoHuracan,
  tornadoCerca: SOUNDS.tornadoCerca,
};

/**
 * Sonidos en bucle de cada jugador (lluvia afuera o en el techo, llovizna, granizo, follaje, aullido
 * del viento): cada archivo entra y sale con fundido y se repite encimado. Llamar cada 5 ticks.
 */
export function ambientLoops(player: Player, now: number, info: PhaseInfo, wind: Wind, hail: number): void {
  const s = stateOf(player.id);
  const volumes = loopVolumes({ rain: info.rain, wind: wind.speed, hail, leaves: s.leaves, shelter: shelterOf(player, now).shelter });
  for (const name of Object.keys(volumes) as LoopSound[]) {
    const volume = volumes[name];
    if (volume < 0.02) {
      s.next[name] = 0;
      continue;
    }
    if (now < (s.next[name] ?? 0)) continue;
    player.playSound(LOOP_IDS[name], { volume, pitch: range(mathRng, 0.97, 1.03) });
    s.next[name] = now + loopPeriodTicks(name);
  }
}

/** Ráfaga de viento (sonido). Llamar cada ~5 s. */
export function windGust(player: Player, now: number, wind: Wind): void {
  if (wind.speed < 0.3) return;
  const underground = shelterOf(player, now).shelter.underground;
  player.playSound(SOUNDS.viento, {
    volume: Math.min(1, 0.2 + wind.speed * 0.45) * (underground ? 0.25 : 1),
    pitch: range(mathRng, 0.85, 1.1),
  });
}

/** Relámpago entre las nubes, lejos del jugador, con su brillo y su trueno retrasado (solo él lo ve). */
export function cloudFlash(player: Player, now: number, quality: Quality, distant: boolean): void {
  const underground = shelterOf(player, now).shelter.underground;
  const head = player.getHeadLocation();
  const angle = range(mathRng, 0, Math.PI * 2);
  // No muy lejos: más allá los chunks pueden no estar cargados y la partícula no se crea.
  const dist = distant ? range(mathRng, 38, 56) : range(mathRng, 20, 44);
  const center = {
    x: head.x + Math.cos(angle) * dist,
    y: Math.min(player.dimension.heightRange.max - 2, Math.max(head.y + 35, 120) + range(mathRng, 0, 25)),
    z: head.z + Math.sin(angle) * dist,
  };
  if (!underground) {
    const dir = range(mathRng, 0, Math.PI * 2);
    const half = range(mathRng, 10, 22);
    const a = { x: center.x - Math.cos(dir) * half, y: center.y + range(mathRng, -3, 3), z: center.z - Math.sin(dir) * half };
    const b = { x: center.x + Math.cos(dir) * half, y: center.y + range(mathRng, -6, 2), z: center.z + Math.sin(dir) * half };
    const segments = generateBolt(a, b, mathRng, {
      generations: quality === "baja" ? 3 : 4,
      displacement: 0.18,
      branchChance: 0.3,
      maxSegments: quality === "baja" ? 16 : 48,
    });
    drawBolt(player, segments, "nube", quality);
    cloudGlow(player, center, range(mathRng, 14, 26));
  }
  playThunder(player, center, { close: false, muffled: underground, boost: 0.8 });
}
