import { EntityDamageCause, MolangVariableMap, type Player } from "@minecraft/server";
import { hailBurstCount, hailDamageDue } from "../core/hail.ts";
import { QUALITY_MULTIPLIER, type Quality } from "../core/settings.ts";
import { burstOrigin, windVector, type Wind } from "./ambience.ts";
import { PARTICLES } from "./constants.ts";
import { isVulnerable, shelterOf } from "./players.ts";

/** Último golpe de granizo a cada jugador (tick). */
const lastHit = new Map<string, number>();

/**
 * Granizo alrededor de un jugador: piedras que rebotan y se despedazan (las ve solo él) y, si el
 * ajuste lo permite, medio corazón de daño de vez en cuando si está a cielo abierto en survival.
 * Llamar cada tick mientras `strength` > 0.
 */
export function hailAround(player: Player, now: number, strength: number, wind: Wind, quality: Quality, hurts: boolean): void {
  if (strength <= 0) return;
  const { shelter } = shelterOf(player, now);
  if (shelter.underground) return;
  if (now % 2 === 0) {
    const count = hailBurstCount(strength, QUALITY_MULTIPLIER[quality]);
    if (count > 0) {
      const slant = 0.2;
      const { wx, wz } = windVector(wind);
      const vars = new MolangVariableMap();
      vars.setFloat("variable.count", count);
      vars.setFloat("variable.radius", 10);
      vars.setFloat("variable.wx", wx * slant);
      vars.setFloat("variable.wz", wz * slant);
      player.spawnParticle(PARTICLES.granizo, burstOrigin(player, now, wind, slant), vars);
    }
  }
  if (!hurts || shelter.sheltered || !isVulnerable(player)) return;
  if (!hailDamageDue(lastHit.get(player.id), now, strength)) return;
  lastHit.set(player.id, now);
  player.applyDamage(1, { cause: EntityDamageCause.fallingBlock });
}

export function forgetHail(id: string): void {
  lastHit.delete(id);
}
