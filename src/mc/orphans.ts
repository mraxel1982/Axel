import { world, type Entity } from "@minecraft/server";
import { ENTITIES } from "./constants.ts";
import { isTrackedDebris } from "./debris.ts";
import { log } from "./log.ts";
import { isTrackedShadow } from "./shadow.ts";
import { isTrackedAura } from "./stormCore.ts";
import { isTrackedTornado } from "./tornado.ts";

/**
 * Tornados, escombros, auras y la criatura del Apagón que no maneja este script: quedaron de antes de
 * cerrar el mundo (los tornados y la criatura viven solo en memoria). Se borran al cargar el mundo y
 * cuando carga el chunk donde estaban.
 */

const OWN_ENTITIES = [ENTITIES.tornado, ENTITIES.escombro, ENTITIES.aura, ENTITIES.apagon];
const DIMENSIONS = ["overworld", "nether", "the_end"];

let removed = 0;

/** Cuántos se han borrado desde que cargó el mundo (para el comando de estado). */
export function orphansRemoved(): number {
  return removed;
}

function isOrphan(entity: Entity): boolean {
  switch (entity.typeId) {
    case ENTITIES.tornado:
      return !isTrackedTornado(entity.id);
    case ENTITIES.escombro:
      return !isTrackedDebris(entity.id);
    case ENTITIES.aura:
      return !isTrackedAura(entity.id);
    case ENTITIES.apagon:
      return !isTrackedShadow(entity.id);
    default:
      return false;
  }
}

function removeOrphan(entity: Entity): boolean {
  if (!isOrphan(entity)) return false;
  entity.remove();
  removed++;
  return true;
}

/** Al cargar el mundo: los que ya están en chunks cargados. */
export function removeLoadedOrphans(): void {
  let n = 0;
  for (const id of DIMENSIONS) {
    const dim = world.getDimension(id);
    for (const type of OWN_ENTITIES) {
      for (const entity of dim.getEntities({ type })) if (removeOrphan(entity)) n++;
    }
  }
  if (n > 0) log(`se borraron ${n} tornados/escombros que quedaron de antes`);
}

/** Los que estaban en chunks sin cargar se borran cuando cargan. */
export function onEntityLoaded(entity: Entity): void {
  if (removeOrphan(entity) && entity.typeId === ENTITIES.tornado) log("se borró un tornado que quedó de antes");
}
