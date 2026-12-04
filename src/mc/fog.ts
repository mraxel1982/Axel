import type { Player } from "@minecraft/server";
import type { FogLevel } from "../core/phases.ts";
import { FOG_IDS, FOG_STACK_ID } from "./constants.ts";

export { desiredFogLevel } from "../core/environment.ts";

/** Nivel de niebla que ya tiene cada jugador (para no repetir comandos). */
const applied = new Map<string, FogLevel>();

function tryCommand(player: Player, command: string): void {
  try {
    player.runCommand(command);
  } catch {
    // "fog remove" falla si no había niebla: no importa.
  }
}

export function applyFog(player: Player, level: FogLevel): void {
  if (applied.get(player.id) === level) return;
  tryCommand(player, `fog @s remove ${FOG_STACK_ID}`);
  if (level > 0) player.runCommand(`fog @s push ${FOG_IDS[level - 1]} ${FOG_STACK_ID}`);
  applied.set(player.id, level);
}

/** Quita nuestra niebla aunque no sepamos si la tenía (p. ej. al entrar al mundo). */
export function clearFog(player: Player): void {
  tryCommand(player, `fog @s remove ${FOG_STACK_ID}`);
  applied.set(player.id, 0);
}

export function forgetFog(id: string): void {
  applied.delete(id);
}
