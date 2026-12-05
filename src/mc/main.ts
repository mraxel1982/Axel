import { system, world } from "@minecraft/server";
import { forgetAmbience } from "./ambience.ts";
import { blackout, tickBlackout } from "./blackout.ts";
import { forgetCinema, restoreIfMarked } from "./cinema.ts";
import { CORE_COMPONENT } from "./constants.ts";
import { onDebrisHitBlock, onDebrisHitEntity, sweepDebris } from "./debris.ts";
import { registerDebugCommands } from "./debug.ts";
import { forgetFog } from "./fog.ts";
import { forgetHail } from "./hail.ts";
import { guard, log, logError } from "./log.ts";
import { naturalTick, onStormEnded } from "./natural.ts";
import { onEntityLoaded, removeLoadedOrphans } from "./orphans.ts";
import { getSettings } from "./persist.ts";
import { forgetPlayerShelter } from "./players.ts";
import { forgetSky } from "./sky.ts";
import { storm, tickStorm } from "./storm.ts";
import { coreComponent } from "./stormCore.ts";
import { tickTornadoes } from "./tornado.ts";

// El componente del bloque se registra al arrancar, antes de que cargue el mundo.
system.beforeEvents.startup.subscribe((ev) => {
  ev.blockComponentRegistry.registerCustomComponent(CORE_COMPONENT, coreComponent);
});

function init(): void {
  const s = getSettings();
  // Tornados, escombros y auras que quedaron de antes de cerrar el mundo.
  guard("huérfanos", removeLoadedOrphans)();
  world.afterEvents.entityLoad.subscribe(guard("huérfanos:carga", (ev) => onEntityLoaded(ev.entity)));
  // Si se cerró el mundo a media apagón: vuelve la hora (a cada jugador se le quita lo demás al entrar).
  guard("apagón:limpieza", () => blackout.cleanupLeftovers())();
  storm.resume();
  storm.onEnd(guard("fin:natural", onStormEnded));
  // Al terminar sola una tormenta se va la luz; una tormenta nueva lo detiene.
  storm.onEnd(guard("fin:apagón", (reason) => (reason === "fin" ? blackout.startAfterStorm() : undefined)));
  storm.onStart(guard("inicio:apagón", () => blackout.stop("tormenta")));
  system.runInterval(tickStorm, 1);
  system.runInterval(tickBlackout, 1);
  system.runInterval(guard("tornados", tickTornadoes), 1);
  system.runInterval(guard("escombros", sweepDebris), 20);
  system.runInterval(guard("natural", naturalTick), 200);
  world.afterEvents.projectileHitBlock.subscribe(guard("escombro:bloque", onDebrisHitBlock));
  world.afterEvents.projectileHitEntity.subscribe(guard("escombro:entidad", onDebrisHitEntity));
  world.afterEvents.playerSpawn.subscribe(
    guard("jugador:entra", (ev) => {
      // Si una toma de cine quedó a medias (se cerró el mundo), se le devuelve la cámara y el control.
      restoreIfMarked(ev.player);
      if (ev.initialSpawn) storm.syncPlayer(ev.player);
      blackout.onPlayerSpawn(ev.player, ev.initialSpawn);
    }),
  );
  world.afterEvents.playerLeave.subscribe(
    guard("jugador:sale", (ev) => {
      storm.forgetPlayer(ev.playerId);
      forgetFog(ev.playerId);
      forgetPlayerShelter(ev.playerId);
      forgetSky(ev.playerId);
      forgetAmbience(ev.playerId);
      forgetHail(ev.playerId);
      forgetCinema(ev.playerId);
      blackout.forgetPlayer(ev.playerId);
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
