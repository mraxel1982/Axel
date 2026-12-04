import { system, world } from "@minecraft/server";
import { CORE_COMPONENT } from "./constants.ts";
import { registerDebugCommands } from "./debug.ts";
import { forgetFog } from "./fog.ts";
import { guard, log, logError } from "./log.ts";
import { naturalTick, onStormEnded } from "./natural.ts";
import { getSettings } from "./persist.ts";
import { forgetPlayerShelter } from "./players.ts";
import { storm, tickStorm } from "./storm.ts";
import { coreComponent } from "./stormCore.ts";

// El componente del bloque se registra al arrancar, antes de que cargue el mundo.
system.beforeEvents.startup.subscribe((ev) => {
  ev.blockComponentRegistry.registerCustomComponent(CORE_COMPONENT, coreComponent);
});

function init(): void {
  const s = getSettings();
  storm.resume();
  storm.onEnd(guard("fin:natural", onStormEnded));
  system.runInterval(tickStorm, 1);
  system.runInterval(guard("natural", naturalTick), 200);
  world.afterEvents.playerSpawn.subscribe(
    guard("jugador:entra", (ev) => {
      if (ev.initialSpawn) storm.syncPlayer(ev.player);
    }),
  );
  world.afterEvents.playerLeave.subscribe(
    guard("jugador:sale", (ev) => {
      storm.forgetPlayer(ev.playerId);
      forgetFog(ev.playerId);
      forgetPlayerShelter(ev.playerId);
    }),
  );
  registerDebugCommands();
  log(`cargado v${__VERSION__} (naturales: ${s.naturales ? "sí" : "no"}, calidad: ${s.calidad})`);
}

world.afterEvents.worldLoad.subscribe(() => {
  try {
    init();
  } catch (e) {
    logError("inicio", e);
  }
});
