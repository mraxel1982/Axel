import type { Player } from "@minecraft/server";
import type { FogLevel } from "../core/phases.ts";
import { dustFogLevel, fogChoice, type DustLevel, type FogPick } from "../core/visuals.ts";
import { FOG_APAGON_STACK, FOG_DUST, FOG_IDS, FOG_STACK_ID, FOG_TORNADO } from "./constants.ts";

export { desiredFogLevel } from "../core/environment.ts";

/** Niebla que ya tiene cada jugador (para no repetir comandos); "" = ninguna. */
const applied = new Map<string, string>();
/** Polvo que ya tiene cada jugador (para que el nivel no parpadee en el límite). */
const dustOf = new Map<string, DustLevel>();
/** Niebla del Apagón que ya tiene cada jugador ("" = ninguna). */
const blackoutOf = new Map<string, string>();

function tryCommand(player: Player, command: string): void {
  try {
    player.runCommand(command);
  } catch {
    // "fog remove" falla si no había niebla: no importa.
  }
}

function fogId(pick: FogPick | undefined): string {
  if (!pick) return "";
  if (pick.kind === "tornado") return FOG_TORNADO;
  if (pick.kind === "tormenta") return FOG_IDS[pick.level - 1]!;
  return FOG_DUST[(pick.level - 1) * 3 + (pick.dust - 1)]!;
}

/**
 * Pone la niebla que le toca: polvo si hay un tornado cerca (`near`, de tornadoNearLevel), la verdosa
 * durante la calma antes de los tornados, o la del nivel de oscuridad. Solo manda comandos si cambió algo.
 */
export function applyFog(player: Player, level: FogLevel, calm = false, near = 0, underground = false): void {
  const dust = dustFogLevel(near, underground, dustOf.get(player.id) ?? 0);
  dustOf.set(player.id, dust);
  const want = fogId(fogChoice(level, calm, dust));
  if (applied.get(player.id) === want) return;
  tryCommand(player, `fog @s remove ${FOG_STACK_ID}`);
  if (want) player.runCommand(`fog @s push ${want} ${FOG_STACK_ID}`);
  applied.set(player.id, want);
}

/** Quita nuestra niebla aunque no sepamos si la tenía (p. ej. al entrar al mundo). */
export function clearFog(player: Player): void {
  tryCommand(player, `fog @s remove ${FOG_STACK_ID}`);
  applied.set(player.id, "");
  dustOf.set(player.id, 0);
}

/**
 * Niebla del Apagón (o ninguna, con undefined). Va en su propia pila, encima de la de la tormenta: se
 * pone y se quita sin tocarla. Solo manda comandos si cambió.
 */
export function setBlackoutFog(player: Player, id: string | undefined): void {
  const want = id ?? "";
  if (blackoutOf.get(player.id) === want) return;
  tryCommand(player, `fog @s remove ${FOG_APAGON_STACK}`);
  if (want) player.runCommand(`fog @s push ${want} ${FOG_APAGON_STACK}`);
  blackoutOf.set(player.id, want);
}

/** Quita la niebla del Apagón aunque no sepamos si la tenía (al terminar, o al entrar al mundo). */
export function clearBlackoutFog(player: Player): void {
  tryCommand(player, `fog @s remove ${FOG_APAGON_STACK}`);
  blackoutOf.set(player.id, "");
}

export function forgetFog(id: string): void {
  applied.delete(id);
  dustOf.delete(id);
  blackoutOf.delete(id);
}
