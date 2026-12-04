import { MolangVariableMap, system, type Block, type BlockCustomComponent, type Dimension, type Vector3 } from "@minecraft/server";
import { chance, mathRng, range } from "../core/random.ts";
import { CORE_BLOCK, OVERWORLD_ID, PARTICLES, SOUNDS } from "./constants.ts";
import { coreKey, registerCore } from "./coreRegistry.ts";
import { guard, log } from "./log.ts";
import { openCoreMenu } from "./menu.ts";
import { getSettings } from "./persist.ts";
import { storm } from "./storm.ts";
import { performStrike } from "./strike.ts";

/** Duración de la carga al colocar el núcleo (3 s). */
const CHARGE_TICKS = 60;
const CHARGE_STEP = 4;
const charging = new Set<string>();

function crystal(l: Vector3): Vector3 {
  return { x: l.x + 0.5, y: l.y + 0.85, z: l.z + 0.5 };
}

function isStillCore(dim: Dimension, l: Vector3): boolean {
  try {
    return dim.getBlock(l)?.typeId === CORE_BLOCK;
  } catch {
    return false;
  }
}

function emit(dim: Dimension, id: string, at: Vector3, values: Record<string, number>): void {
  const vars = new MolangVariableMap();
  for (const [k, v] of Object.entries(values)) vars.setFloat(`variable.${k}`, v);
  dim.spawnParticle(id, at, vars);
}

/** Chispitas en el cristal mientras el núcleo está cargado (más con tormenta). */
function idleEffects(block: Block, dim: Dimension): void {
  const active = storm.isActive();
  const at = crystal(block.location);
  if (chance(mathRng, active ? 0.6 : 0.25)) emit(dim, PARTICLES.arco, at, { count: active ? 3 : 1, radius: 0.35 });
  if (active && chance(mathRng, 0.3)) emit(dim, PARTICLES.carga, at, { count: 5, radius: 1.4 });
  if (chance(mathRng, active ? 0.12 : 0.04)) dim.playSound(SOUNDS.chispa, at, { volume: 0.35, pitch: range(mathRng, 1.1, 1.5) });
}

/**
 * Al colocarlo: se carga 3 s (chispas que se juntan + zumbido), le cae un rayo enorme
 * y empieza una tormenta Fuerte (si no había una).
 */
export function onCorePlaced(block: Block, dim: Dimension): void {
  const l = { ...block.location };
  const key = coreKey(dim.id, l);
  if (charging.has(key) || charging.size >= 3) return;
  charging.add(key);
  const at = crystal(l);
  dim.playSound(SOUNDS.zumbido, at, { volume: 1.2 });
  log(`núcleo colocado en ${l.x} ${l.y} ${l.z}`);
  let t = 0;
  const run = system.runInterval(
    guard("núcleo:carga", () => {
      t += CHARGE_STEP;
      if (!isStillCore(dim, l)) {
        system.clearRun(run);
        charging.delete(key);
        return;
      }
      const k = t / CHARGE_TICKS;
      emit(dim, PARTICLES.carga, at, { count: Math.round(4 + 16 * k), radius: 2.6 - 1.2 * k });
      if (chance(mathRng, 0.3 + 0.7 * k)) emit(dim, PARTICLES.arco, at, { count: Math.round(1 + 4 * k), radius: 0.4 + 0.6 * k });
      if (t < CHARGE_TICKS) return;
      system.clearRun(run);
      charging.delete(key);
      performStrike(dim, { x: l.x + 0.5, y: l.y + 1, z: l.z + 0.5 }, { big: true, terrain: false, absorbed: true, quality: getSettings().calidad });
      log(`núcleo: rayo gigante en ${l.x} ${l.y} ${l.z}`);
      if (dim.id !== OVERWORLD_ID) {
        for (const p of dim.getPlayers({ location: at, maxDistance: 24 })) {
          p.onScreenDisplay.setActionBar("§7La tormenta solo puede formarse en el mundo normal");
        }
        return;
      }
      if (!storm.isActive()) storm.start("fuerte", "bloque");
    }),
    CHARGE_STEP,
  );
}

export const coreComponent: BlockCustomComponent = {
  onTick: guard("núcleo:tick", (ev) => {
    registerCore(ev.dimension.id, ev.block.location, system.currentTick);
    idleEffects(ev.block, ev.dimension);
  }),
  onPlace: guard("núcleo:colocar", (ev) => onCorePlaced(ev.block, ev.dimension)),
  onPlayerInteract: guard("núcleo:menú", (ev) => {
    if (ev.player) openCoreMenu(ev.player);
  }),
};
