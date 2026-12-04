import { system, world, type Entity } from "@minecraft/server";
import { forgetAmbience } from "./ambience.ts";
import { forgetCinema, restoreIfMarked } from "./cinema.ts";
import { CORE_COMPONENT, ENTITIES } from "./constants.ts";
import { isTrackedDebris, onDebrisHitBlock, onDebrisHitEntity, sweepDebris } from "./debris.ts";
import { registerDebugCommands } from "./debug.ts";
import { forgetFog } from "./fog.ts";
import { forgetHail } from "./hail.ts";
import { guard, log, logError } from "./log.ts";
import { naturalTick, onStormEnded } from "./natural.ts";
import { getSettings } from "./persist.ts";
import { forgetPlayerShelter } from "./players.ts";
import { forgetSky } from "./sky.ts";
import { storm, tickStorm } from "./storm.ts";
import { coreComponent, isTrackedAura } from "./stormCore.ts";
import { isTrackedTornado, tickTornadoes } from "./tornado.ts";

// El componente del bloque se registra al arrancar, antes de que cargue el mundo.
system.beforeEvents.startup.subscribe((ev) => {
  ev.blockComponentRegistry.registerCustomComponent(CORE_COMPONENT, coreComponent);
});

const OWN_ENTITIES = [ENTITIES.tornado, ENTITIES.escombro, ENTITIES.aura];
const DIMENSIONS = ["overworld", "nether", "the_end"];

/** Tornados, escombros y auras que no maneja este script (quedaron de antes de cerrar el mundo). */
function isOrphan(entity: Entity): boolean {
  switch (entity.typeId) {
    case ENTITIES.tornado:
      return !isTrackedTornado(entity.id);
    case ENTITIES.escombro:
      return !isTrackedDebris(entity.id);
    case ENTITIES.aura:
      return !isTrackedAura(entity.id);
    default:
      return false;
  }
}

function removeOrphans(): void {
  let n = 0;
  for (const id of DIMENSIONS) {
    const dim = world.getDimension(id);
    for (const type of OWN_ENTITIES) {
      for (const entity of dim.getEntities({ type })) {
        if (!isOrphan(entity)) continue;
        entity.remove();
        n++;
      }
    }
  }
  if (n > 0) log(`se borraron ${n} tornados/escombros que quedaron de antes`);
}

function init(): void {
  const s = getSettings();
  guard("huérfanos", removeOrphans)();
  // Los que estaban en chunks sin cargar se borran cuando cargan.
  world.afterEvents.entityLoad.subscribe(
    guard("huérfanos:carga", (ev) => {
      if (isOrphan(ev.entity)) ev.entity.remove();
    }),
  );
  storm.resume();
  storm.onEnd(guard("fin:natural", onStormEnded));
  system.runInterval(tickStorm, 1);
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
