import { EntityDamageCause, MolangVariableMap, type Player } from "@minecraft/server";
import { GLASS_CHANCE, hailBurstCount, hailDamageDue, hailHit, isBreakableGlass } from "../core/hail.ts";
import type { IntensityProfile } from "../core/intensity.ts";
import { chance, mathRng, range } from "../core/random.ts";
import { QUALITY_MULTIPLIER, type Settings } from "../core/settings.ts";
import { burstOrigin, windVector, type Wind } from "./ambience.ts";
import { PARTICLES } from "./constants.ts";
import { isVulnerable, shelterOf } from "./players.ts";

/** Último golpe de granizo a cada jugador (tick). */
const lastHit = new Map<string, number>();

/** Tamaño de las piedras del granizo grande (1 = normal). */
const BIG_HAIL_SIZE = 1.8;
/** Empujoncito de cada piedra grande que le pega al jugador. */
const BIG_HAIL_PUSH = 0.22;
/** Cada cuánto se buscan vidrios expuestos que el granizo grande pueda romper, y en qué radio. */
const GLASS_CHECK_TICKS = 40;
const GLASS_COLUMNS = 6;
const GLASS_RADIUS = 16;
/** Con menos fuerza que esto el granizo grande no rompe vidrios. */
const GLASS_MIN_STRENGTH = 0.3;

function vars(values: Record<string, number>): MolangVariableMap {
  const m = new MolangVariableMap();
  for (const [k, v] of Object.entries(values)) m.setFloat(`variable.${k}`, v);
  return m;
}

/**
 * Granizo alrededor de un jugador: piedras que rebotan y se despedazan (las ve solo él; unas se
 * quedan en el suelo) y, si el ajuste lo permite, golpes al jugador expuesto en survival: 1 cada 2 s
 * en la Fuerte, 2 cada 1.5 s con un empujoncito en la Extrema (granizo grande). El granizo grande
 * además rompe vidrios expuestos cerca (con Daño al terreno). Llamar cada tick mientras `strength` > 0.
 */
export function hailAround(player: Player, now: number, strength: number, wind: Wind, settings: Settings, profile: IntensityProfile): void {
  if (strength <= 0) return;
  const { shelter } = shelterOf(player, now);
  if (shelter.underground) return;
  const big = profile.bigHail;
  if (now % 2 === 0) {
    const count = hailBurstCount(strength, QUALITY_MULTIPLIER[settings.calidad]);
    if (count > 0) {
      const slant = 0.2;
      const { wx, wz } = windVector(wind);
      const at = burstOrigin(player, now, wind, slant);
      player.spawnParticle(PARTICLES.granizo, at, vars({ count, radius: 10, wx: wx * slant, wz: wz * slant, size: big ? BIG_HAIL_SIZE : 1 }));
    }
  }
  if (big && settings.danoTerreno && strength >= GLASS_MIN_STRENGTH && now % GLASS_CHECK_TICKS === 0) breakGlass(player);
  if (!settings.granizoLastima || shelter.sheltered || !isVulnerable(player)) return;
  const hit = hailHit(profile);
  if (!hailDamageDue(lastHit.get(player.id), now, strength, hit.interval)) return;
  lastHit.set(player.id, now);
  player.applyDamage(hit.amount, { cause: EntityDamageCause.fallingBlock });
  if (big) player.applyKnockback({ x: Math.cos(wind.angle) * BIG_HAIL_PUSH, z: Math.sin(wind.angle) * BIG_HAIL_PUSH }, 0.02);
}

/** El granizo grande rompe a veces vidrios expuestos (bloques y paneles) cerca del jugador. */
function breakGlass(player: Player): void {
  const dim = player.dimension;
  const p = player.location;
  for (let i = 0; i < GLASS_COLUMNS; i++) {
    const x = Math.floor(p.x + range(mathRng, -GLASS_RADIUS, GLASS_RADIUS));
    const z = Math.floor(p.z + range(mathRng, -GLASS_RADIUS, GLASS_RADIUS));
    try {
      const top = dim.getTopmostBlock({ x, z });
      if (!top || !top.isValid || !isBreakableGlass(top.typeId) || !chance(mathRng, GLASS_CHANCE)) continue;
      const l = top.location;
      top.setType("minecraft:air");
      const center = { x: l.x + 0.5, y: l.y + 0.5, z: l.z + 0.5 };
      dim.playSound("random.glass", center, { volume: 1, pitch: range(mathRng, 0.85, 1.1) });
      dim.spawnParticle(PARTICLES.vidrioTrozos, center, vars({ count: 14 }));
    } catch {
      // Columna sin cargar: se ignora.
    }
  }
}

export function forgetHail(id: string): void {
  lastHit.delete(id);
}
