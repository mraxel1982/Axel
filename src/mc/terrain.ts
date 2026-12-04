import { EntityDamageCause, MolangVariableMap, system, type Block, type Dimension, type Vector3 } from "@minecraft/server";
import { chance, mathRng } from "../core/random.ts";
import { QUALITY_MULTIPLIER, type Quality } from "../core/settings.ts";
import { IGNORED_ENTITIES, PARTICLES, SOUNDS } from "./constants.ts";
import { guard } from "./log.ts";

/** Qué le hace el rayo a cada bloque de la superficie. */
const SCORCH: Readonly<Record<string, string>> = {
  "minecraft:grass_block": "minecraft:coarse_dirt",
  "minecraft:podzol": "minecraft:coarse_dirt",
  "minecraft:mycelium": "minecraft:coarse_dirt",
  "minecraft:moss_block": "minecraft:coarse_dirt",
  "minecraft:dirt_with_roots": "minecraft:coarse_dirt",
  "minecraft:sand": "minecraft:glass",
  "minecraft:red_sand": "minecraft:orange_stained_glass",
  "minecraft:snow_layer": "minecraft:air",
};

const SAND = new Set(["minecraft:sand", "minecraft:red_sand"]);

function getBlock(dim: Dimension, loc: Vector3): Block | undefined {
  try {
    return dim.getBlock(loc);
  } catch {
    return undefined;
  }
}

function convert(block: Block): void {
  const to = SCORCH[block.typeId];
  if (to) block.setType(to);
}

/**
 * Marca del rayo en el suelo: pasto quemado alrededor y, en arena, un tubo de vidrio
 * hacia abajo (como una fulgurita de verdad).
 */
export function scorchGround(dim: Dimension, struck: Vector3): void {
  const cx = Math.floor(struck.x);
  const cy = Math.floor(struck.y);
  const cz = Math.floor(struck.z);
  for (let dx = -2; dx <= 2; dx++) {
    for (let dz = -2; dz <= 2; dz++) {
      const r = Math.hypot(dx, dz);
      if (r > 2.3 || !chance(mathRng, 1.05 - r / 2.4)) continue;
      // La superficie puede estar un bloque arriba o abajo del impacto.
      for (const dy of [0, -1, 1]) {
        const b = getBlock(dim, { x: cx + dx, y: cy + dy, z: cz + dz });
        if (b && SCORCH[b.typeId]) {
          const wasSand = SAND.has(b.typeId);
          convert(b);
          if (wasSand && r < 0.5) fulgurite(dim, b.location);
          break;
        }
      }
    }
  }
}

function fulgurite(dim: Dimension, top: Vector3): void {
  for (let depth = 1; depth <= 3; depth++) {
    const b = getBlock(dim, { x: top.x, y: top.y - depth, z: top.z });
    if (!b || !SAND.has(b.typeId)) return;
    convert(b);
  }
}

/** ¿El rayo cayó en agua? */
export function isWater(dim: Dimension, struck: Vector3): boolean {
  const b = getBlock(dim, { x: Math.floor(struck.x), y: Math.floor(struck.y), z: Math.floor(struck.z) });
  return !!b && (b.typeId === "minecraft:water" || b.typeId === "minecraft:flowing_water" || b.isWaterlogged);
}

/** Agua electrificada: chispas sobre el agua y daño a quien esté nadando cerca (3 pulsos). */
export function electrifyWater(dim: Dimension, surface: Vector3, quality: Quality): void {
  const mul = QUALITY_MULTIPLIER[quality];
  const pulse = (n: number): void => {
    const vars = new MolangVariableMap();
    vars.setFloat("variable.count", Math.round(30 * mul));
    vars.setFloat("variable.radius", 5);
    dim.spawnParticle(PARTICLES.aguaElectrica, surface, vars);
    dim.playSound(SOUNDS.chispa, surface, { volume: 0.8, pitch: 0.8 + n * 0.15 });
    for (const e of dim.getEntities({ location: surface, maxDistance: 7, excludeTypes: IGNORED_ENTITIES })) {
      if (e.isValid && e.isInWater) e.applyDamage(n === 0 ? 4 : 2, { cause: EntityDamageCause.lightning });
    }
  };
  pulse(0);
  system.runTimeout(guard("agua:pulso", () => pulse(1)), 10);
  system.runTimeout(guard("agua:pulso", () => pulse(2)), 20);
}
