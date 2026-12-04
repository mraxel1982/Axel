import { world } from "@minecraft/server";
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

export function loadStormState(): StormState | undefined {
  return parseStormState(world.getDynamicProperty(PROPS.storm));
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
