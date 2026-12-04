import { EasingType, HudVisibility, InputPermissionCategory, system, type Player } from "@minecraft/server";
import type { Shot, Viewer } from "../core/cinema.ts";
import { PROPS } from "./constants.ts";
import { guard, logError } from "./log.ts";

/**
 * Tomas de cine (solo creativo): cámara libre con suavizado, sin control de cámara ni movimiento y sin
 * HUD mientras dura. El jugador queda marcado para devolverle todo aunque se cierre el mundo a la mitad.
 */

/** Tomas en curso: jugador → tareas programadas. */
const active = new Map<string, number[]>();

const FREE_CAMERA = "minecraft:free";

export function viewerOf(player: Player): Viewer {
  return { eye: player.getHeadLocation(), look: player.getViewDirection() };
}

export function isFilming(playerId: string): boolean {
  return active.has(playerId);
}

function lockPlayer(player: Player, locked: boolean): void {
  player.inputPermissions.setPermissionCategory(InputPermissionCategory.Camera, !locked);
  player.inputPermissions.setPermissionCategory(InputPermissionCategory.Movement, !locked);
  player.onScreenDisplay.setHudVisibility(locked ? HudVisibility.Hide : HudVisibility.Reset);
}

/** Devuelve la cámara normal, el control y el HUD, y borra la marca. */
export function restoreView(player: Player): void {
  for (const step of [
    () => player.camera.clear(),
    () => lockPlayer(player, false),
    () => player.setDynamicProperty(PROPS.shot, undefined),
  ]) {
    // Cada paso por separado: si uno falla, los demás igual se hacen.
    try {
      step();
    } catch (e) {
      logError("cine:restaurar", e);
    }
  }
}

/** Corre la toma; false si el jugador ya está en otra. */
export function playShot(player: Player, shot: Shot): boolean {
  if (active.has(player.id)) return false;
  player.setDynamicProperty(PROPS.shot, true);
  const runs: number[] = [];
  active.set(player.id, runs);
  try {
    lockPlayer(player, true);
    for (const key of shot.keys) {
      const apply = (): void => {
        if (!player.isValid) return;
        player.camera.setCamera(FREE_CAMERA, {
          location: key.location,
          facingLocation: key.facing,
          easeOptions: { easeTime: key.ease, easeType: EasingType.InOutSine },
        });
      };
      if (key.at <= 0) apply();
      else runs.push(system.runTimeout(guard("cine:toma", apply), key.at));
    }
  } catch (e) {
    logError("cine:empezar", e);
    endShot(player.id);
    restoreView(player);
    return false;
  }
  runs.push(
    system.runTimeout(
      guard("cine:fin", () => {
        active.delete(player.id);
        if (player.isValid) restoreView(player);
      }),
      shot.endAt,
    ),
  );
  return true;
}

function endShot(playerId: string): void {
  for (const run of active.get(playerId) ?? []) system.clearRun(run);
  active.delete(playerId);
}

/** Al aparecer: si quedó una toma a medias (se salió o se cerró el mundo), se le devuelve todo. */
export function restoreIfMarked(player: Player): void {
  if (active.has(player.id)) return;
  if (player.getDynamicProperty(PROPS.shot) === true) restoreView(player);
}

export function forgetCinema(playerId: string): void {
  endShot(playerId);
}
