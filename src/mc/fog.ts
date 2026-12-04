import type { Player } from "@minecraft/server";
import type { FogLevel } from "../core/phases.ts";
import { FOG_IDS, FOG_STACK_ID, FOG_TORNADO } from "./constants.ts";

export { desiredFogLevel } from "../core/environment.ts";

/** Niebla que ya tiene cada jugador (para no repetir comandos): nivel 0-6 o "tornado". */
const applied = new Map<string, FogLevel | "tornado">();

function tryCommand(player: Player, command: string): void {
  try {
    player.runCommand(command);
  } catch {
    // "fog remove" falla si no había niebla: no importa.
  }
}

/**
 * Pone la niebla del nivel de oscuridad o, durante la calma antes de los tornados, la verdosa.
 * Solo manda comandos si cambió algo.
 */
export function applyFog(player: Player, level: FogLevel, tornado = false): void {
  const want = tornado && level > 0 ? "tornado" : level;
  if (applied.get(player.id) === want) return;
  tryCommand(player, `fog @s remove ${FOG_STACK_ID}`);
  if (want === "tornado") player.runCommand(`fog @s push ${FOG_TORNADO} ${FOG_STACK_ID}`);
  else if (want > 0) player.runCommand(`fog @s push ${FOG_IDS[want - 1]} ${FOG_STACK_ID}`);
  applied.set(player.id, want);
}

/** Quita nuestra niebla aunque no sepamos si la tenía (p. ej. al entrar al mundo). */
export function clearFog(player: Player): void {
  tryCommand(player, `fog @s remove ${FOG_STACK_ID}`);
  applied.set(player.id, 0);
}

export function forgetFog(id: string): void {
  applied.delete(id);
}
