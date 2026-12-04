import { MolangVariableMap, type Player, type Vector3 } from "@minecraft/server";
import { generateBolt } from "../core/bolt.ts";
import { rainBurstCount } from "../core/environment.ts";
import type { Intensity } from "../core/intensity.ts";
import type { PhaseInfo } from "../core/phases.ts";
import { mathRng, range } from "../core/random.ts";
import { QUALITY_MULTIPLIER, type Quality } from "../core/settings.ts";
import { drawBolt } from "./boltRender.ts";
import { PARTICLES, SOUNDS } from "./constants.ts";
import { playThunder } from "./feedback.ts";
import { shelterOf } from "./players.ts";

/** Viento: cambia de dirección poco a poco durante la tormenta. */
export interface Wind {
  angle: number;
  /** 0..~1.5 */
  speed: number;
}

const WIND_BY_INTENSITY: Readonly<Record<Intensity, number>> = { debil: 0.45, fuerte: 0.85, extrema: 1.35 };

export function updateWind(wind: Wind, intensity: Intensity, info: PhaseInfo): void {
  wind.angle += range(mathRng, -0.06, 0.06);
  wind.speed = WIND_BY_INTENSITY[intensity] * info.strength;
}

function windVector(wind: Wind): { wx: number; wz: number } {
  return { wx: Math.cos(wind.angle) * wind.speed, wz: Math.sin(wind.angle) * wind.speed };
}

/** Lluvia densa y en diagonal alrededor de un jugador (solo él la ve). Llamar cada 2 ticks. */
export function rainAround(player: Player, now: number, info: PhaseInfo, wind: Wind, quality: Quality): void {
  const { shelter, topY } = shelterOf(player, now);
  if (shelter.underground) return;
  // Un poco menos en el aviso; al máximo en la tormenta.
  const strength = info.phase === "aviso" ? 0.35 + info.strength : info.strength;
  const count = rainBurstCount(Math.min(1, strength), QUALITY_MULTIPLIER[quality]);
  if (count <= 0) return;
  const head = player.getHeadLocation();
  const vel = player.getVelocity();
  const { wx, wz } = windVector(wind);
  const slant = 0.35;
  // Arriba del techo (si hay) para que la lluvia choque con él y no caiga adentro de la casa.
  const y = Math.min(player.dimension.heightRange.max - 1, Math.max(head.y + 11, (topY ?? -Infinity) + 1.5));
  const at: Vector3 = {
    // Se corre contra el viento para que la lluvia inclinada caiga sobre el jugador, y hacia donde camina.
    x: head.x - wx * slant * 11 + vel.x * 10,
    y,
    z: head.z - wz * slant * 11 + vel.z * 10,
  };
  const vars = new MolangVariableMap();
  vars.setFloat("variable.count", count);
  vars.setFloat("variable.radius", 11);
  vars.setFloat("variable.wx", wx * slant);
  vars.setFloat("variable.wz", wz * slant);
  player.spawnParticle(PARTICLES.lluvia, at, vars);
}

/** Hojas y polvo que vuelan con las ráfagas. Llamar cada 10 ticks. */
export function debrisAround(player: Player, now: number, info: PhaseInfo, wind: Wind, quality: Quality): void {
  if (info.phase !== "tormenta" || wind.speed < 0.5) return;
  if (shelterOf(player, now).shelter.underground) return;
  const count = Math.round(5 * wind.speed * QUALITY_MULTIPLIER[quality]);
  if (count <= 0) return;
  const { wx, wz } = windVector(wind);
  const p = player.location;
  const vars = new MolangVariableMap();
  vars.setFloat("variable.count", count);
  vars.setFloat("variable.wx", wx);
  vars.setFloat("variable.wz", wz);
  player.spawnParticle(PARTICLES.viento, { x: p.x - wx * 8, y: p.y + 2, z: p.z - wz * 8 }, vars);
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

/** Relámpago entre las nubes, lejos del jugador, con su trueno retrasado (solo él lo ve). */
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
    const glow = new MolangVariableMap();
    glow.setFloat("variable.size", range(mathRng, 14, 26));
    try {
      player.spawnParticle(PARTICLES.destello, center, glow);
    } catch {
      // Chunk sin cargar: solo se oye el trueno.
    }
  }
  playThunder(player, center, { close: false, muffled: underground, boost: 0.8 });
}
