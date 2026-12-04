import { BlockTypes, BlockVolume, type Dimension, type Vector3 } from "@minecraft/server";
import { LIGHTNING_RODS } from "./constants.ts";
import { log } from "./log.ts";
import { topBlockY } from "./players.ts";

/** Radio horizontal en el que un pararrayos desvía el rayo. */
export const ROD_RADIUS = 16;

let knownRods: string[] | undefined;

/** Solo las variantes que existen en esta versión del juego (las demás harían fallar la búsqueda). */
function rodTypes(): string[] {
  if (!knownRods) {
    knownRods = LIGHTNING_RODS.filter((id) => BlockTypes.get(id) !== undefined);
    log(`pararrayos reconocidos: ${knownRods.length}`);
  }
  return knownRods;
}

/**
 * Busca el pararrayos más alto (y luego el más cercano) que tenga cielo abierto encima.
 * Devuelve la posición del bloque del pararrayos.
 */
export function findRod(dim: Dimension, around: Vector3): Vector3 | undefined {
  const types = rodTypes();
  if (types.length === 0) return undefined;
  const { min, max } = dim.heightRange;
  const x = Math.floor(around.x);
  const y = Math.floor(around.y);
  const z = Math.floor(around.z);
  const from = { x: x - ROD_RADIUS, y: Math.max(min, y - 8), z: z - ROD_RADIUS };
  const to = { x: x + ROD_RADIUS, y: Math.min(max - 1, y + 24), z: z + ROD_RADIUS };
  if (from.y > to.y) return undefined;
  const found = dim.getBlocks(new BlockVolume(from, to), { includeTypes: types }, true);
  const candidates: { loc: Vector3; score: number }[] = [];
  for (const loc of found.getBlockLocationIterator()) {
    candidates.push({ loc: { x: loc.x, y: loc.y, z: loc.z }, score: loc.y * 4 - Math.hypot(loc.x - x, loc.z - z) });
  }
  candidates.sort((a, b) => b.score - a.score);
  for (const c of candidates) {
    // Un pararrayos bajo techo no atrae rayos.
    if (topBlockY(dim, c.loc.x, c.loc.z) === c.loc.y) return c.loc;
  }
  return undefined;
}
