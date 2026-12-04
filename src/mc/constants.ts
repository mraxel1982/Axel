/**
 * Identificadores compartidos con el paquete de recursos.
 * tools/check_packs.py lee PARTICLES, FOG_IDS, SOUNDS e ICONS y verifica que existan en el RP.
 */

export const LOG_PREFIX = "[Desastres]";
export const OVERWORLD_ID = "minecraft:overworld";

export const CORE_BLOCK = "desastres:nucleo_tormenta";
export const CORE_COMPONENT = "desastres:nucleo_tormenta";

export const PARTICLES = {
  rayoNucleo: "desastres:rayo_nucleo",
  rayoHalo: "desastres:rayo_halo",
  chispas: "desastres:chispas",
  humo: "desastres:humo",
  brasas: "desastres:brasas",
  onda: "desastres:onda",
  destello: "desastres:destello",
  lluvia: "desastres:lluvia",
  viento: "desastres:viento",
  arco: "desastres:arco",
  centellaNucleo: "desastres:centella_nucleo",
  centellaAura: "desastres:centella_aura",
  carga: "desastres:carga",
  aguaElectrica: "desastres:agua_electrica",
} as const;

export const FOG_IDS = ["desastres:tormenta_1", "desastres:tormenta_2", "desastres:tormenta_3"] as const;
/** Id propio con el que se apila nuestra niebla, para quitar solo la nuestra. */
export const FOG_STACK_ID = "desastres_tormenta";

export const SOUNDS = {
  truenoCercano: "desastres.trueno.cercano",
  truenoLejano: "desastres.trueno.lejano",
  viento: "desastres.viento",
  chispa: "desastres.chispa",
  zumbido: "desastres.zumbido",
  centella: "desastres.centella",
} as const;

export const ICONS = {
  debil: "textures/ui/desastres/debil",
  fuerte: "textures/ui/desastres/fuerte",
  extrema: "textures/ui/desastres/extrema",
  detener: "textures/ui/desastres/detener",
  ajustes: "textures/ui/desastres/ajustes",
} as const;

/** Propiedades dinámicas guardadas en el mundo. */
export const PROPS = {
  storm: "desastres:tormenta",
  settings: "desastres:ajustes",
  nextNatural: "desastres:siguiente_natural",
} as const;

/** Todas las variantes de pararrayos; las que no existan en la versión del juego se ignoran. */
export const LIGHTNING_RODS = [
  "minecraft:lightning_rod",
  "minecraft:exposed_lightning_rod",
  "minecraft:weathered_lightning_rod",
  "minecraft:oxidized_lightning_rod",
  "minecraft:waxed_lightning_rod",
  "minecraft:waxed_exposed_lightning_rod",
  "minecraft:waxed_weathered_lightning_rod",
  "minecraft:waxed_oxidized_lightning_rod",
] as const;

/** Entidades que no reciben daño ni cuentan como objetivo (objetos tirados, orbes, etc.). */
export const IGNORED_ENTITIES = ["minecraft:item", "minecraft:xp_orb", "minecraft:lightning_bolt", "minecraft:arrow"];
