/**
 * Identificadores compartidos con el paquete de recursos.
 * tools/check_packs.py lee PARTICLES, FOG_*, SOUNDS, ENTITIES, ENTITY_PROPS e ICONS y verifica que existan.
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
  nubeBola: "desastres:nube_bola",
  nubeBase: "desastres:nube_base",
  nubeBrillo: "desastres:nube_brillo",
  cortina: "desastres:cortina",
  llovizna: "desastres:llovizna",
  granizo: "desastres:granizo",
  hoja: "desastres:hoja",
  pasto: "desastres:pasto",
  ondaPolvo: "desastres:onda_polvo",
  grietas: "desastres:grietas",
  columnaPolvo: "desastres:columna_polvo",
  destelloPolvo: "desastres:destello_polvo",
  escombroChoque: "desastres:escombro_choque",
  lider: "desastres:lider",
  lluviaFuria: "desastres:lluvia_furia",
  rafagaLluvia: "desastres:rafaga_lluvia",
  rocio: "desastres:rocio",
  marca: "desastres:marca",
  terrones: "desastres:terrones",
  vapor: "desastres:vapor",
  techoNube: "desastres:techo_nube",
  jiron: "desastres:jiron",
  charco: "desastres:charco",
  charcoOnda: "desastres:charco_onda",
  vidrioTrozos: "desastres:vidrio_trozos",
  transformador: "desastres:transformador",
  transformadorSuelo: "desastres:transformador_suelo",
  transformadorChispas: "desastres:transformador_chispas",
  arcoiris: "desastres:arcoiris",
  rayoSol: "desastres:rayo_sol",
  // El Apagón (las que van pegadas a la criatura las lanza su entidad cliente)
  apagonOjos: "desastres:apagon_ojos",
  apagonRafaga: "desastres:apagon_rafaga",
  apagonCeniza: "desastres:apagon_ceniza",
  apagonGrito: "desastres:apagon_grito",
} as const;

/** Niebla por nivel de oscuridad (índice = nivel - 1). */
export const FOG_IDS = [
  "desastres:tormenta_1",
  "desastres:tormenta_2",
  "desastres:tormenta_3",
  "desastres:tormenta_4",
  "desastres:tormenta_5",
  "desastres:tormenta_6",
] as const;
/** Niebla verdosa de la calma antes de los tornados. */
export const FOG_TORNADO = "desastres:tornado";
/** Polvo cerca de un tornado: índice = (nivel de oscuridad - 1) * 3 + (densidad - 1). */
export const FOG_DUST = [
  "desastres:polvo_1_1",
  "desastres:polvo_1_2",
  "desastres:polvo_1_3",
  "desastres:polvo_2_1",
  "desastres:polvo_2_2",
  "desastres:polvo_2_3",
  "desastres:polvo_3_1",
  "desastres:polvo_3_2",
  "desastres:polvo_3_3",
  "desastres:polvo_4_1",
  "desastres:polvo_4_2",
  "desastres:polvo_4_3",
  "desastres:polvo_5_1",
  "desastres:polvo_5_2",
  "desastres:polvo_5_3",
  "desastres:polvo_6_1",
  "desastres:polvo_6_2",
  "desastres:polvo_6_3",
] as const;
/** Id propio con el que se apila nuestra niebla, para quitar solo la nuestra. */
export const FOG_STACK_ID = "desastres_tormenta";
/** Nieblas del Apagón (en bloques): casi total en el corte, y la de la persecución de cada versión. */
export const FOG_APAGON = {
  negro: "desastres:apagon_negro",
  normal: "desastres:apagon",
  enojado: "desastres:apagon_enojado",
} as const;
/** Pila propia de la niebla del Apagón: se pone y se quita sin tocar la de la tormenta. */
export const FOG_APAGON_STACK = "desastres_apagon";

export const SOUNDS = {
  truenoCercano: "desastres.trueno.cercano",
  truenoLejano: "desastres.trueno.lejano",
  viento: "desastres.viento",
  chispa: "desastres.chispa",
  zumbido: "desastres.zumbido",
  centella: "desastres.centella",
  llovizna: "desastres.llovizna",
  lluvia: "desastres.lluvia",
  lluviaTecho: "desastres.lluvia.techo",
  granizo: "desastres.granizo",
  granizoTecho: "desastres.granizo.techo",
  hojas: "desastres.hojas",
  aullido: "desastres.viento.aullido",
  tornadoRugido: "desastres.tornado.rugido",
  tornadoToque: "desastres.tornado.toque",
  sirena: "desastres.sirena",
  escombro: "desastres.escombro",
  calma: "desastres.calma",
  lluviaFuria: "desastres.lluvia.furia",
  vientoHuracan: "desastres.viento.huracan",
  tornadoCerca: "desastres.tornado.cerca",
  crujido: "desastres.crujido",
  transformador: "desastres.transformador",
  // El Apagón
  apagonCorte: "desastres.apagon.corte",
  apagonVoz: "desastres.apagon.voz",
  apagonRisa: "desastres.apagon.risa",
  apagonAlarma: "desastres.apagon.alarma",
  apagonDron: "desastres.apagon.dron",
  apagonZumbido: "desastres.apagon.zumbido",
  apagonRugido: "desastres.apagon.rugido",
  apagonGrito: "desastres.apagon.grito",
  apagonLatido: "desastres.apagon.latido",
  apagonSusurro: "desastres.apagon.susurro",
  apagonEstatica: "desastres.apagon.estatica",
  apagonDesvanece: "desastres.apagon.desvanece",
  apagonVuelve: "desastres.apagon.vuelve",
} as const;

export const ENTITIES = {
  tornado: "desastres:tornado",
  escombro: "desastres:escombro",
  aura: "desastres:aura",
  apagon: "desastres:apagon",
} as const;

/** Propiedades de las entidades (las lee el paquete de recursos). */
export const ENTITY_PROPS = {
  fase: "desastres:fase",
  escala: "desastres:escala",
  semilla: "desastres:semilla",
  detalle: "desastres:detalle",
  tipo: "desastres:tipo",
  tam: "desastres:tam",
  enojado: "desastres:enojado",
  susto: "desastres:susto",
} as const;

export const ICONS = {
  debil: "textures/ui/desastres/debil",
  fuerte: "textures/ui/desastres/fuerte",
  extrema: "textures/ui/desastres/extrema",
  detener: "textures/ui/desastres/detener",
  ajustes: "textures/ui/desastres/ajustes",
  adelantar: "textures/ui/desastres/adelantar",
} as const;

/** Propiedades dinámicas guardadas en el mundo. */
export const PROPS = {
  storm: "desastres:tormenta",
  settings: "desastres:ajustes",
  nextNatural: "desastres:siguiente_natural",
  /** En el jugador: hay una toma de cine en curso (para devolverle la cámara si se cierra el mundo). */
  shot: "desastres:toma",
  /** El Apagón en curso (versión, hora de antes, si corría el ciclo): para dejar todo como estaba si se cierra el mundo. */
  blackout: "desastres:apagon",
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
/** Familia de todas nuestras entidades (tornado, escombro, aura, apagón): nuestros rayos nunca las lastiman. */
export const OUR_FAMILY = "desastres";
