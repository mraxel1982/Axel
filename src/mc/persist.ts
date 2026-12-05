import { world } from "@minecraft/server";
import { parseBlackout, serializeBlackout, type SavedBlackout } from "../core/blackout.ts";
import { mathRng } from "../core/random.ts";
import { parseSettings, serializeSettings, type Settings } from "../core/settings.ts";
import { parseStormState, serializeStormState, type StormState } from "../core/stormState.ts";
import { PROPS } from "./constants.ts";

let cachedSettings: Settings | undefined;

export function getSettings(): Settings {
  cachedSettings ??= parseSettings(world.getDynamicProperty(PROPS.settings));
  return cachedSettings;
}

export function saveSettings(settings: Settings): void {
  cachedSettings = { ...settings };
  world.setDynamicProperty(PROPS.settings, serializeSettings(settings));
}

/** Estado guardado (una tormenta de la v1 se convierte y se le sortea un plan nuevo). */
export function loadStormState(): StormState | undefined {
  return parseStormState(world.getDynamicProperty(PROPS.storm), mathRng);
}

export function saveStormState(state: StormState | undefined): void {
  world.setDynamicProperty(PROPS.storm, state ? serializeStormState(state) : undefined);
}

export function loadNextNatural(): number | undefined {
  const v = world.getDynamicProperty(PROPS.nextNatural);
  return typeof v === "number" && Number.isFinite(v) ? v : undefined;
}

export function saveNextNatural(time: number | undefined): void {
  world.setDynamicProperty(PROPS.nextNatural, time);
}

/** El Apagón en curso (para devolver la hora si se cierra el mundo a la mitad). */
export function loadBlackout(): SavedBlackout | undefined {
  return parseBlackout(world.getDynamicProperty(PROPS.blackout));
}

export function saveBlackout(saved: SavedBlackout | undefined): void {
  world.setDynamicProperty(PROPS.blackout, saved ? serializeBlackout(saved) : undefined);
}
