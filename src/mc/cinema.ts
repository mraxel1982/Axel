import { EasingType, HudVisibility, InputPermissionCategory, system, type Player } from "@minecraft/server";
import type { Shot, ShotKey, Viewer } from "../core/cinema.ts";
import { PROPS } from "./constants.ts";
import { shake } from "./feedback.ts";
import { guard, logError } from "./log.ts";

/**
 * Tomas de cine (solo creativo): cámara libre con suavizado, sin control de cámara ni movimiento y sin
 * HUD mientras dura. El jugador queda marcado para devolverle todo aunque se cierre el mundo a la mitad.
 */

/** Tomas en curso: jugador → tareas programadas. */
const active = new Map<string, number[]>();

const FREE_CAMERA = "minecraft:free";

/** Toque de un tornado en la toma: temblor y un velo de polvo café que entra de golpe y se disipa. */
const IMPACT_SHAKE = 0.9;
const IMPACT_SHAKE_SECONDS = 0.5;
const IMPACT_DUST = { red: 0.4, green: 0.31, blue: 0.2 };

function impactHit(player: Player): void {
  shake(player, IMPACT_SHAKE, IMPACT_SHAKE_SECONDS);
  try {
    player.camera.fade({ fadeColor: IMPACT_DUST, fadeTime: { fadeInTime: 0.04, holdTime: 0.06, fadeOutTime: 0.45 } });
  } catch {
    // Sin velo si la cámara no está disponible.
  }
}

/** Mueve la cámara a la llave: de golpe si es un corte (`ease` 0), suavizado si no; el toque no la mueve. */
function applyKey(player: Player, key: ShotKey): void {
  if (key.impact) {
    impactHit(player);
    return;
  }
  player.camera.setCamera(
    FREE_CAMERA,
    key.ease > 0
      ? { location: key.location, facingLocation: key.facing, easeOptions: { easeTime: key.ease, easeType: EasingType.InOutSine } }
      : { location: key.location, facingLocation: key.facing },
  );
}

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
        if (player.isValid) applyKey(player, key);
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
