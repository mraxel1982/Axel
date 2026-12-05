import { chance, int, range, type Rng } from "./random.ts";
import type { Destruction, Quality } from "./settings.ts";

export interface Vec3 {
  readonly x: number;
  readonly y: number;
  readonly z: number;
}

export interface VecXZ {
  readonly x: number;
  readonly z: number;
}

// ----------------------------------------------------------------------------- vida

/** El embudo tarda 1.5 s en llegar al suelo; al final se hace cuerda y se recoge en 4.5 s. */
export const DESCEND_TICKS = 30;
export const LIFT_TICKS = 90;

export type TornadoStage = "bajando" | "activo" | "subiendo" | "fin";

export function tornadoStage(age: number, activeTicks: number): TornadoStage {
  if (age < DESCEND_TICKS) return "bajando";
  if (age < DESCEND_TICKS + activeTicks) return "activo";
  if (age < DESCEND_TICKS + activeTicks + LIFT_TICKS) return "subiendo";
  return "fin";
}

/** Valor de la propiedad `desastres:fase` que lee el cliente para animar. */
export function stageCode(stage: TornadoStage): 0 | 1 | 2 {
  return stage === "bajando" ? 0 : stage === "activo" ? 1 : 2;
}

/** 35-70 s tocando el suelo. */
export function rollActiveTicks(rng: Rng): number {
  return int(rng, 700, 1400);
}

/** Tamaño al nacer: las partículas pegadas al embudo están calibradas para este rango. */
export const SCALE_RANGE: readonly [number, number] = [0.9, 1.25];

export function rollScale(rng: Rng): number {
  return range(rng, SCALE_RANGE[0], SCALE_RANGE[1]);
}

/** Entre un tornado y el siguiente de la misma oleada: 0.6-1.8 s (un brote, no uno por uno). */
export function waveGapTicks(rng: Rng): number {
  return int(rng, 12, 36);
}

/** Nunca más de estos tornados a la vez (tres oleadas del brote extremo encimadas). */
export const MAX_TORNADOES = 12;

/** Cada cuántos ticks se busca el suelo bajo el tornado. */
export const GROUND_CHECK_INTERVAL = 4;
const BASE_FOLLOW = 0.3;
const BASE_MAX_STEP = 0.6;

/** La base sigue al suelo poco a poco (sin saltos al pasar por escalones o zanjas). */
export function smoothBaseY(current: number, ground: number): number {
  const d = ground - current;
  if (Math.abs(d) <= 0.1) return ground;
  return current + Math.max(-BASE_MAX_STEP, Math.min(BASE_MAX_STEP, d * BASE_FOLLOW));
}

// ----------------------------------------------------------------------------- movimiento

export interface TornadoMotion {
  readonly x: number;
  readonly z: number;
  /** Rumbo en radianes (0 = +x, π/2 = +z). */
  readonly heading: number;
  /** Bloques por tick. */
  readonly speed: number;
  readonly targetX: number;
  readonly targetZ: number;
  readonly retargetIn: number;
}

/** Nunca se aleja más de esto del jugador "ancla" (los chunks deben estar cargados). */
export const LEASH = 64;
const MAX_TURN = 0.07;
/** Bloques por tick: 2.4-5.6 bloques/s (correr apenas alcanza). */
const SPEED: readonly [number, number] = [0.12, 0.28];
/** El que persigue apunta adonde estará su presa dentro de tantos ticks... */
const CHASE_LEAD = 20;
/** ...y vuelve a decidir cada 2-5 s (sin presa, cada 10-20 s como siempre). */
const CHASE_RETARGET: readonly [number, number] = [40, 100];
const WANDER_RETARGET: readonly [number, number] = [200, 400];
const TURN_NOISE = 0.012;
const TARGET_RING: readonly [number, number] = [6, 34];
const TARGET_REACHED = 4;
/** El destino se da por perdido si el ancla lo deja a más de esto fuera del anillo. */
const TARGET_DRIFT_MARGIN = 6;
/** Con otros tornados el anillo de destinos crece 2 bloques por cada uno, hasta 50, para que quepan... */
const TARGET_RING_PER_TORNADO = 2;
const TARGET_RING_MAX = 50;
/** ...y cada uno escoge un destino a 24 bloques o más de los otros y de sus destinos (de 8 intentos). */
const TARGET_CLEARANCE = 24;
const TARGET_TRIES = 8;
/** Un tornado a menos de esto (bloques) hace que el otro se desvíe... */
const SEPARATION = 24;
/** ...con este peso frente a las ganas de llegar a su destino. */
const SEPARATION_WEIGHT = 6;

function pointNear(anchor: VecXZ, rng: Rng, outer = TARGET_RING[1]): VecXZ {
  const a = range(rng, 0, Math.PI * 2);
  const r = range(rng, TARGET_RING[0], outer);
  return { x: anchor.x + Math.cos(a) * r, z: anchor.z + Math.sin(a) * r };
}

/** Otro tornado: dónde está y, si se sabe, adónde va. */
export interface Neighbor extends VecXZ {
  readonly targetX?: number;
  readonly targetZ?: number;
}

function ringOuter(others: number): number {
  return others === 0 ? TARGET_RING[1] : Math.min(TARGET_RING_MAX, TARGET_RING[1] + TARGET_RING_PER_TORNADO * others);
}

/** Qué tan lejos queda `p` del tornado (o del destino de tornado) más cercano. */
function clearance(p: VecXZ, others: readonly Neighbor[]): number {
  let gap = Infinity;
  for (const o of others) {
    gap = Math.min(gap, Math.hypot(p.x - o.x, p.z - o.z));
    if (o.targetX !== undefined && o.targetZ !== undefined) gap = Math.min(gap, Math.hypot(p.x - o.targetX, p.z - o.targetZ));
  }
  return gap;
}

/** Destino alrededor del ancla; con otros tornados, el más despejado de unos cuantos intentos. */
function wanderTarget(anchor: VecXZ, rng: Rng, others: readonly Neighbor[]): VecXZ {
  if (others.length === 0) return pointNear(anchor, rng);
  const outer = ringOuter(others.length);
  let best = pointNear(anchor, rng, outer);
  let bestGap = clearance(best, others);
  for (let i = 1; i < TARGET_TRIES && bestGap < TARGET_CLEARANCE; i++) {
    const p = pointNear(anchor, rng, outer);
    const gap = clearance(p, others);
    if (gap > bestGap) {
      best = p;
      bestGap = gap;
    }
  }
  return best;
}

/**
 * Hacia dónde quiere ir: a su destino, pero se aparta de los tornados a menos de 24 bloques (más
 * entre más cerca). Al que tiene enfrente lo rodea siempre por el mismo lado, así dos que vienen de
 * frente se cruzan sin chocar.
 */
function steer(m: TornadoMotion, targetX: number, targetZ: number, others: readonly Neighbor[]): number {
  const dx = targetX - m.x;
  const dz = targetZ - m.z;
  const hx = Math.cos(m.heading);
  const hz = Math.sin(m.heading);
  let ax = 0;
  let az = 0;
  for (const o of others) {
    const ox = m.x - o.x;
    const oz = m.z - o.z;
    const d = Math.hypot(ox, oz);
    if (d >= SEPARATION) continue;
    const w = ((SEPARATION - d) / SEPARATION) ** 2;
    const ux = d > 1e-6 ? ox / d : -hx;
    const uz = d > 1e-6 ? oz / d : -hz;
    // Qué tanto lo tiene enfrente (0 = a un lado o atrás) y de qué lado: se va al lado contrario.
    const ahead = Math.max(0, -(ux * hx + uz * hz));
    const side = hx * -uz - hz * -ux > 0 ? 1 : -1;
    ax += w * (ux + ahead * side * hz);
    az += w * (uz - ahead * side * hx);
  }
  if (ax === 0 && az === 0) return Math.atan2(dz, dx);
  const len = Math.hypot(dx, dz) || 1;
  return Math.atan2(dz / len + SEPARATION_WEIGHT * az, dx / len + SEPARATION_WEIGHT * ax);
}

function wrapAngle(a: number): number {
  return Math.atan2(Math.sin(a), Math.cos(a));
}

export function newMotion(at: VecXZ, anchor: VecXZ, rng: Rng): TornadoMotion {
  const t = pointNear(anchor, rng);
  return {
    x: at.x,
    z: at.z,
    heading: Math.atan2(t.z - at.z, t.x - at.x),
    speed: range(rng, SPEED[0], SPEED[1]),
    targetX: t.x,
    targetZ: t.z,
    retargetIn: int(rng, WANDER_RETARGET[0], WANDER_RETARGET[1]),
  };
}

/** El jugador al que persigue: dónde está y su velocidad (bloques/tick). */
export interface Prey {
  readonly x: number;
  readonly z: number;
  readonly vx: number;
  readonly vz: number;
}

/** Persigue a jugadores a esta distancia o menos (bloques). */
export const CHASE_RANGE = 64;

/** Un jugador que podría ser presa; `exposed` = en survival o aventura, a cielo abierto. */
export interface PreyCandidate extends Prey {
  readonly exposed: boolean;
}

/** El jugador expuesto más cercano a `from`, a CHASE_RANGE o menos. */
export function pickPrey(from: VecXZ, candidates: readonly PreyCandidate[]): Prey | undefined {
  let best: Prey | undefined;
  let bestD = CHASE_RANGE;
  for (const c of candidates) {
    if (!c.exposed) continue;
    const d = Math.hypot(c.x - from.x, c.z - from.z);
    if (d <= bestD) {
      best = { x: c.x, z: c.z, vx: c.vx, vz: c.vz };
      bestD = d;
    }
  }
  return best;
}

/**
 * Un tick de movimiento: serpentea hacia un punto alrededor del ancla y lo cambia cada 10-20 s.
 * Con presa, cada cambio de rumbo va hacia ella con probabilidad `chase` (adelantándose a su
 * movimiento) y decide cada 2-5 s. Sin presa o sin probabilidad se mueve igual que siempre.
 * Con otros tornados (`others`) escoge destinos lejos de ellos y se aparta si se le acercan.
 */
export function stepMotion(
  m: TornadoMotion,
  anchor: VecXZ,
  rng: Rng,
  prey?: Prey,
  chase = 0,
  others: readonly Neighbor[] = [],
): TornadoMotion {
  let { targetX, targetZ, retargetIn } = m;
  retargetIn -= 1;
  const outer = ringOuter(others.length);
  const toTarget = Math.hypot(targetX - m.x, targetZ - m.z);
  const targetFromAnchor = Math.hypot(targetX - anchor.x, targetZ - anchor.z);
  const fromAnchor = Math.hypot(m.x - anchor.x, m.z - anchor.z);
  if (
    retargetIn <= 0 ||
    toTarget < TARGET_REACHED ||
    targetFromAnchor > outer + TARGET_DRIFT_MARGIN ||
    (fromAnchor > LEASH && targetFromAnchor > outer)
  ) {
    if (prey && chase > 0) {
      if (chance(rng, chase)) {
        targetX = prey.x + prey.vx * CHASE_LEAD;
        targetZ = prey.z + prey.vz * CHASE_LEAD;
      } else {
        const t = wanderTarget(anchor, rng, others);
        targetX = t.x;
        targetZ = t.z;
      }
      retargetIn = int(rng, CHASE_RETARGET[0], CHASE_RETARGET[1]);
    } else {
      const t = wanderTarget(anchor, rng, others);
      targetX = t.x;
      targetZ = t.z;
      retargetIn = int(rng, WANDER_RETARGET[0], WANDER_RETARGET[1]);
    }
  }
  const desired = steer(m, targetX, targetZ, others);
  const diff = wrapAngle(desired - m.heading);
  const turn = Math.max(-MAX_TURN, Math.min(MAX_TURN, diff + range(rng, -TURN_NOISE, TURN_NOISE)));
  const heading = wrapAngle(m.heading + turn);
  return {
    x: m.x + Math.cos(heading) * m.speed,
    z: m.z + Math.sin(heading) * m.speed,
    heading,
    speed: m.speed,
    targetX,
    targetZ,
    retargetIn,
  };
}

/** El ancla se fue muy lejos (teletransporte, cambio de dimensión...): el tornado se levanta. */
export function isStranded(m: TornadoMotion, anchor: VecXZ): boolean {
  return Math.hypot(m.x - anchor.x, m.z - anchor.z) > LEASH * 2;
}

/** Los tornados de una oleada bajan a esta distancia del ancla (bloques). */
const WAVE_RING: readonly [number, number] = [24, 60];
/** ...en un abanico de ±2.2 rad alrededor de la dirección de donde viene la tormenta... */
const WAVE_SPREAD = 2.2;
/** ...y nunca a menos de esto uno de otro. */
const WAVE_MIN_GAP = 22;
const WAVE_ATTEMPTS = 40;

function ringPoint(anchor: VecXZ, angle: number, r: number): VecXZ {
  return { x: anchor.x + Math.cos(angle) * r, z: anchor.z + Math.sin(angle) * r };
}

function gapTo(points: readonly VecXZ[], p: VecXZ): number {
  return points.reduce((g, q) => Math.min(g, Math.hypot(p.x - q.x, p.z - q.z)), Infinity);
}

/**
 * Dónde bajan los tornados de una oleada: a 24-60 bloques del ancla, del lado de donde viene la
 * tormenta (±2.2 rad), separados al menos 22 bloques entre sí y de los que ya están abajo (`avoid`).
 * Si el abanico se llena se usa todo el anillo, y si aun así no cabe, el punto del anillo más alejado
 * de los demás.
 */
export function waveSpawnPoints(anchor: VecXZ, count: number, windAngle: number, rng: Rng, avoid: readonly VecXZ[] = []): VecXZ[] {
  const points: VecXZ[] = [];
  const upwind = windAngle + Math.PI;
  for (let i = 0; i < count; i++) {
    const taken = points.concat(avoid);
    let found: VecXZ | undefined;
    for (let attempt = 0; attempt < WAVE_ATTEMPTS * 2 && !found; attempt++) {
      const spread = attempt < WAVE_ATTEMPTS ? range(rng, -WAVE_SPREAD, WAVE_SPREAD) : range(rng, -Math.PI, Math.PI);
      const p = ringPoint(anchor, upwind + spread, range(rng, WAVE_RING[0], WAVE_RING[1]));
      if (gapTo(taken, p) >= WAVE_MIN_GAP) found = p;
    }
    if (!found) {
      let bestGap = -1;
      for (let a = 0; a < 72; a++) {
        for (let r = WAVE_RING[0]; r <= WAVE_RING[1]; r += 4) {
          const p = ringPoint(anchor, upwind + (a * Math.PI) / 36, r);
          const gap = gapTo(taken, p);
          if (gap > bestGap) {
            bestGap = gap;
            found = p;
          }
        }
      }
    }
    points.push(found!);
  }
  return points;
}

export interface WaveDrop {
  /** Ticks desde que empieza la oleada. */
  readonly delay: number;
  readonly point: VecXZ;
}

/**
 * La oleada completa: dónde baja cada tornado y cuándo (el primero ya, los demás cada 0.6-1.8 s),
 * lejos de los tornados que ya andan abajo (`avoid`).
 */
export function planWave(anchor: VecXZ, count: number, windAngle: number, rng: Rng, avoid: readonly VecXZ[] = []): WaveDrop[] {
  let delay = 0;
  return waveSpawnPoints(anchor, count, windAngle, rng, avoid).map((point, i) => {
    if (i > 0) delay += waveGapTicks(rng);
    return { delay, point };
  });
}

// ----------------------------------------------------------------------------- fuerzas

/** Radio del núcleo destructivo (bloques). */
export function coreRadius(scale: number): number {
  return 3.5 * scale;
}

/** Hasta dónde jala el viento del tornado: cinco veces el núcleo (bloques). */
export function windReach(scale: number): number {
  return 5 * coreRadius(scale);
}

/**
 * Empujón del viento para una entidad en `rel` (posición relativa a la base del tornado):
 * la jala hacia el centro, la hace girar en sentido antihorario (visto desde arriba) y la levanta
 * dentro del núcleo (0.18 en la orilla, 0.28 en el eje). undefined si está fuera de su alcance.
 */
export function windForce(rel: Vec3, scale: number): Vec3 | undefined {
  const r = coreRadius(scale);
  const reach = windReach(scale);
  const d = Math.hypot(rel.x, rel.z);
  if (d > reach || rel.y < -3 || rel.y > 40) return undefined;
  const f = 1 - d / reach;
  const lift = d < r ? 0.18 + 0.1 * (1 - d / r) : 0.04 * f;
  if (d < 0.01) return { x: 0, y: lift, z: 0 };
  const inX = -rel.x / d;
  const inZ = -rel.z / d;
  // Antihorario visto desde arriba (x al este, z al sur): del este hacia el norte.
  const tanX = rel.z / d;
  const tanZ = -rel.x / d;
  const pull = 0.08 + 0.17 * f;
  const swirl = 0.24 * f;
  return { x: inX * pull + tanX * swirl, y: lift, z: inZ * pull + tanZ * swirl };
}

/** Cada cuántos ticks empuja a las entidades (el empujón lleva el viento de esos ticks). */
export const PUSH_INTERVAL = 2;
/** Más arriba de esto (bloques sobre la base) ya no sube a los jugadores. */
export const PLAYER_LIFT_CAP = 30;
/** Más arriba de esto, dentro del núcleo, el tornado avienta al jugador hacia afuera (la caída casi siempre mata). */
export const FLING_HEIGHT = 18;

/** Impulso para un mob (`applyImpulse`) cada PUSH_INTERVAL ticks. */
export function mobImpulse(f: Vec3): Vec3 {
  return { x: f.x * PUSH_INTERVAL, y: f.y * PUSH_INTERVAL, z: f.z * PUSH_INTERVAL };
}

/** Empujón para un jugador (`applyKnockback`) cada PUSH_INTERVAL ticks. */
export function playerKnockback(f: Vec3, relY: number): { x: number; z: number; y: number } {
  return { x: f.x * PUSH_INTERVAL, z: f.z * PUSH_INTERVAL, y: relY < PLAYER_LIFT_CAP ? f.y * PUSH_INTERVAL : 0 };
}

/** ¿Ya va tan alto dentro del núcleo que el tornado lo avienta? Nunca más arriba del tope de subida. */
export function shouldFling(rel: Vec3, scale: number): boolean {
  return Math.hypot(rel.x, rel.z) <= coreRadius(scale) && rel.y > FLING_HEIGHT && rel.y <= PLAYER_LIFT_CAP;
}

/** El aventón (`applyKnockback`): 2.2-2.8 hacia afuera del eje y 0.5-0.7 hacia arriba. */
export function flingVelocity(rel: Vec3, rng: Rng): { x: number; z: number; y: number } {
  const d = Math.hypot(rel.x, rel.z);
  const a = d < 0.01 ? range(rng, 0, Math.PI * 2) : Math.atan2(rel.z, rel.x);
  const h = range(rng, 2.2, 2.8);
  return { x: Math.cos(a) * h, z: Math.sin(a) * h, y: range(rng, 0.5, 0.7) };
}

/** El núcleo pega un corazón cada medio segundo. */
export const CORE_DAMAGE = 2;
export const CORE_DAMAGE_INTERVAL = 10;

/** ¿Está dentro del núcleo (donde pega)? Del suelo hasta 30 bloques arriba. */
export function inCore(rel: Vec3, scale: number): boolean {
  return Math.hypot(rel.x, rel.z) <= coreRadius(scale) && rel.y >= -1 && rel.y <= 30;
}

/** En creativo o espectador nadie sale volando (para poder grabar). */
export function canBePushed(gameMode: string): boolean {
  const g = gameMode.toLowerCase();
  return g === "survival" || g === "adventure";
}

/** Velocidad inicial (bloques/tick) de un escombro arrancado en `rel`. */
export function launchVelocity(rel: Vec3, scale: number, rng: Rng): Vec3 {
  const d = Math.hypot(rel.x, rel.z);
  const outX = d < 0.01 ? 1 : rel.x / d;
  const outZ = d < 0.01 ? 0 : rel.z / d;
  const out = range(rng, 0.35, 0.8) * Math.sqrt(scale);
  const spin = range(rng, 0.2, 0.55);
  return {
    x: outX * out + outZ * spin,
    y: range(rng, 0.45, 0.95),
    z: outZ * out - outX * spin,
  };
}

// ----------------------------------------------------------------------------- bloques

export type BlockCategory =
  | "hojas"
  | "planta"
  | "tronco"
  | "madera"
  | "tierra"
  | "arena"
  | "nieve"
  | "vidrio"
  | "lana"
  | "piedra"
  | "metal"
  | "otro";

const PROTECTED = new Set([
  "air", "cave_air", "void_air", "water", "flowing_water", "lava", "flowing_lava", "bedrock", "barrier",
  "command_block", "chain_command_block", "repeating_command_block", "structure_block", "structure_void", "jigsaw",
  "portal", "end_portal", "end_portal_frame", "end_gateway", "obsidian", "crying_obsidian", "reinforced_deepslate",
  "mob_spawner", "trial_spawner", "vault", "beacon", "conduit", "border_block", "allow", "deny", "light_block",
  "moving_block", "piston_arm_collision", "sticky_piston_arm_collision", "respawn_anchor", "lodestone",
  // Contenedores y bloques que guardan cosas.
  "chest", "trapped_chest", "ender_chest", "barrel", "shulker_box", "undyed_shulker_box", "hopper", "dispenser",
  "dropper", "furnace", "lit_furnace", "blast_furnace", "lit_blast_furnace", "smoker", "lit_smoker", "brewing_stand",
  "crafter", "decorated_pot", "chiseled_bookshelf", "lectern", "jukebox", "frame", "glow_frame", "flower_pot",
  "campfire", "soul_campfire", "beehive", "bee_nest", "suspicious_sand", "suspicious_gravel", "cauldron",
  "bed", "seagrass", "kelp", "kelp_plant", "sea_pickle", "bubble_column",
]);

const WOOD_SPECIES = ["oak", "spruce", "birch", "jungle", "acacia", "dark_oak", "mangrove", "cherry", "bamboo", "crimson", "warped", "pale_oak"];

const PLANTS = new Set([
  "short_grass", "tall_grass", "tallgrass", "fern", "large_fern", "deadbush", "dead_bush", "double_plant",
  "dandelion", "poppy", "red_flower", "yellow_flower", "blue_orchid", "allium", "azure_bluet", "oxeye_daisy", "cornflower",
  "lily_of_the_valley", "wither_rose", "sunflower", "lilac", "rose_bush", "peony", "sweet_berry_bush", "vine",
  "glow_lichen", "moss_carpet", "pale_moss_carpet", "pale_hanging_moss", "wheat", "carrots", "potatoes", "beetroot",
  "pumpkin_stem", "melon_stem", "reeds", "sugar_cane", "bamboo", "bamboo_sapling", "cactus", "waterlily", "lily_pad",
  "brown_mushroom", "red_mushroom", "crimson_fungus", "warped_fungus", "crimson_roots", "warped_roots", "nether_sprouts",
  "hanging_roots", "spore_blossom", "big_dripleaf", "small_dripleaf_block", "pink_petals", "torchflower", "pitcher_plant",
  "cave_vines", "cave_vines_body_with_berries", "cave_vines_head_with_berries", "twisting_vines", "weeping_vines",
  "firefly_bush", "bush", "leaf_litter", "short_dry_grass", "tall_dry_grass", "cactus_flower", "wildflowers",
  "open_eyeblossom", "closed_eyeblossom", "azalea", "flowering_azalea", "cocoa", "torchflower_crop", "pitcher_crop",
]);

const SOILS = new Set([
  "dirt", "coarse_dirt", "grass_block", "grass", "grass_path", "dirt_path", "podzol", "mycelium", "dirt_with_roots", "rooted_dirt",
  "mud", "clay", "farmland", "moss_block", "pale_moss_block", "packed_mud", "soul_soil",
]);

const SANDS = new Set(["sand", "red_sand", "gravel", "soul_sand"]);
const SNOWS = new Set(["snow", "snow_layer", "powder_snow"]);
const ICES = new Set(["ice", "packed_ice", "blue_ice", "frosted_ice"]);
const METALS = new Set([
  "iron_block", "gold_block", "diamond_block", "emerald_block", "netherite_block", "raw_iron_block", "raw_gold_block",
  "iron_bars", "iron_trapdoor", "anvil", "chipped_anvil", "damaged_anvil", "chain", "iron_chain", "heavy_core",
]);
const WOODEN_THINGS = new Set([
  "crafting_table", "bookshelf", "ladder", "scaffolding", "composter", "loom", "cartography_table", "fletching_table",
  "smithing_table", "note_block", "noteblock", "fence", "fence_gate", "trapdoor", "wooden_slab", "wooden_button",
  "wooden_pressure_plate", "standing_sign", "wall_sign", "oak_sign",
]);
const STONE_WORDS = [
  "stone", "cobble", "brick", "deepslate", "terracotta", "concrete", "quartz", "tuff", "basalt", "blackstone", "_ore",
  "prismarine", "purpur", "calcite", "granite", "diorite", "andesite", "dripstone", "amethyst", "end_stone", "netherrack",
  "magma", "obsidian",
];

/** Categoría de daño de un bloque, o "intocable" si el tornado nunca lo toca. */
export function classifyBlock(typeId: string): BlockCategory | "intocable" {
  const colon = typeId.indexOf(":");
  const ns = colon >= 0 ? typeId.slice(0, colon) : "minecraft";
  const id = colon >= 0 ? typeId.slice(colon + 1) : typeId;
  if (ns === "desastres") return "intocable";
  if (PROTECTED.has(id) || id.startsWith("light_block") || id.endsWith("shulker_box") || id.endsWith("_door") || id.endsWith("_bed")) {
    return "intocable";
  }
  if (id.endsWith("leaves") || id.startsWith("leaves") || id.startsWith("azalea_leaves")) return "hojas";
  if (PLANTS.has(id) || id.endsWith("_sapling") || id === "sapling" || id.endsWith("_tulip") || id.endsWith("_flower")) return "planta";
  if (SOILS.has(id)) return "tierra";
  if (SANDS.has(id) || id.endsWith("concrete_powder")) return "arena";
  if (SNOWS.has(id)) return "nieve";
  if (ICES.has(id) || id.includes("glass")) return "vidrio";
  if (id.includes("wool") || id.endsWith("carpet")) return "lana";
  if (
    id.endsWith("_log") || id === "log" || id === "log2" || id.endsWith("_wood") || id.endsWith("_hyphae") ||
    id === "mangrove_roots" || id === "muddy_mangrove_roots" || id === "bamboo_block" ||
    ((id.endsWith("_stem")) && (id.includes("crimson") || id.includes("warped")))
  ) {
    return "tronco";
  }
  if (METALS.has(id) || id.includes("copper") || id.endsWith("lightning_rod")) return "metal";
  if (STONE_WORDS.some((w) => id.includes(w))) return "piedra";
  if (id.includes("planks") || id.startsWith("wooden_") || WOODEN_THINGS.has(id) || WOOD_SPECIES.some((s) => id.startsWith(`${s}_`) || id.startsWith(`stripped_${s}`))) {
    return "madera";
  }
  return "otro";
}

const RESISTANCE: Readonly<Record<BlockCategory, number>> = {
  hojas: 1,
  planta: 1,
  vidrio: 0.9,
  nieve: 0.9,
  lana: 0.8,
  madera: 0.55,
  tronco: 0.55,
  arena: 0.3,
  tierra: 0.25,
  piedra: 0.12,
  metal: 0.06,
  otro: 0.35,
};

const NATURAL: ReadonlySet<BlockCategory> = new Set(["hojas", "planta", "tronco", "tierra", "arena", "nieve"]);

/** Árboles, pasto, tierra, arena y nieve: lo que se rompe con «Solo naturaleza». */
export function isNatural(cat: BlockCategory): boolean {
  return NATURAL.has(cat);
}

/**
 * Probabilidad de arrancar un bloque de la categoría dada cuando el muestreo lo toca.
 * `radial` = distancia al eje / radio del núcleo (0 en el centro, 1 en el borde).
 */
export function ripProbability(cat: BlockCategory, mode: Destruction, radial: number): number {
  if (mode === "nada") return 0;
  if (mode === "naturaleza" && !NATURAL.has(cat)) return 0;
  const edge = Math.max(0, Math.min(1, radial));
  return RESISTANCE[cat] * (1 - 0.4 * edge);
}

/** Textura del escombro: 0 tierra, 1 pasto, 2 piedra, 3 madera, 4 tronco, 5 hojas, 6 arena, 7 vidrio, 8 lana, 9 ladrillo, 10 metal, 11 nieve. */
export function debrisKind(typeId: string, cat: BlockCategory): number {
  const id = typeId.slice(typeId.indexOf(":") + 1);
  switch (cat) {
    case "tierra":
      return id === "grass_block" || id === "moss_block" || id === "podzol" || id === "mycelium" ? 1 : 0;
    case "piedra":
      return id.includes("brick") ? 9 : 2;
    case "madera":
      return 3;
    case "tronco":
      return 4;
    case "hojas":
    case "planta":
      return 5;
    case "arena":
      return 6;
    case "vidrio":
      return 7;
    case "lana":
      return 8;
    case "metal":
      return 10;
    case "nieve":
      return 11;
    default:
      return 2;
  }
}

const PARTIAL_WORDS = [
  "slab", "stairs", "fence", "wall", "pane", "door", "trapdoor", "button", "pressure_plate", "sign", "torch", "rail",
  "carpet", "bars", "chain", "ladder", "scaffolding", "path", "farmland", "layer", "lantern", "candle", "head", "skull",
  "banner", "bed", "pot", "sapling", "flower", "plate", "rod",
];

/** ¿Se puede volver a colocar como bloque al caer? Solo bloques completos y sencillos. */
export function landsAsBlock(typeId: string, cat: BlockCategory): boolean {
  if (!["tierra", "arena", "piedra", "tronco", "madera", "lana"].includes(cat)) return false;
  const id = typeId.slice(typeId.indexOf(":") + 1);
  return !PARTIAL_WORDS.some((w) => id.includes(w));
}

const SCOUR: Readonly<Record<string, string>> = {
  "minecraft:grass_block": "minecraft:dirt",
  "minecraft:podzol": "minecraft:dirt",
  "minecraft:mycelium": "minecraft:dirt",
  "minecraft:moss_block": "minecraft:dirt",
};

/** El pasto que el tornado no arranca queda raspado (tierra). */
export function scourTo(typeId: string): string | undefined {
  return SCOUR[typeId];
}

/** Al buscar el suelo bajo el tornado se ignoran árboles, plantas y construcciones ligeras. */
export function isGroundSkippable(typeId: string): boolean {
  const id = typeId.slice(typeId.indexOf(":") + 1);
  if (id === "air" || id === "cave_air" || id === "void_air") return true;
  const cat = classifyBlock(typeId);
  return cat !== "intocable" && cat !== "tierra" && cat !== "arena" && cat !== "piedra" && cat !== "nieve";
}

// ----------------------------------------------------------------------------- muestreo

/** Altura (sobre la base) hasta donde arranca bloques: árboles y casas. */
export const RIP_HEIGHT = 12;
/** Si el pasto no sale volando, muchas veces queda raspado (tierra): el rastro del tornado. */
const SCOUR_CHANCE = 0.6;

/**
 * Bloque (relativo a la base) que revisa la muestra número `i` del tick: las pares en el suelo
 * (de un bloque abajo a uno arriba), las nones a lo alto de la columna; parejo por área en el núcleo.
 */
export function sampleOffset(scale: number, i: number, rng: Rng): Vec3 {
  const r = coreRadius(scale) * Math.sqrt(rng.next());
  const a = range(rng, 0, Math.PI * 2);
  const y = i % 2 === 0 ? int(rng, -1, 1) : int(rng, 2, RIP_HEIGHT);
  return { x: Math.cos(a) * r, y, z: Math.sin(a) * r };
}

export type SampleOutcome = "arrancar" | "raspar" | "nada";

/** Qué le pasa al bloque que tocó la muestra (`roll` en [0, 1)). Con "nada" nunca cambia un bloque. */
export function sampleOutcome(typeId: string, cat: BlockCategory, mode: Destruction, radial: number, roll: number): SampleOutcome {
  if (mode === "nada") return "nada";
  const p = ripProbability(cat, mode, radial);
  if (roll < p) return "arrancar";
  if (scourTo(typeId) !== undefined && roll < p + (1 - p) * SCOUR_CHANCE) return "raspar";
  return "nada";
}

// ----------------------------------------------------------------------------- escombros

/** De los bloques simples que caen, estos se vuelven a colocar (campo de escombros). */
export const LAND_CHANCE = 0.4;

export function debrisLands(typeId: string, cat: BlockCategory, roll: number): boolean {
  return landsAsBlock(typeId, cat) && roll < LAND_CHANCE;
}

/** Pedacitos al romperse: 0 madera, 1 tierra, 2 piedra, 3 hojas (atlas de `escombro_choque`). */
export function shatterKind(cat: BlockCategory): 0 | 1 | 2 | 3 {
  switch (cat) {
    case "madera":
    case "tronco":
      return 0;
    case "tierra":
    case "arena":
    case "nieve":
      return 1;
    case "hojas":
    case "planta":
    case "lana":
      return 3;
    default:
      return 2;
  }
}

/** Tamaño del escombro volador (`desastres:tam`, 0.3-1.5): hojas chicas, troncos grandes. */
export function debrisSize(cat: BlockCategory, rng: Rng): number {
  switch (cat) {
    case "hojas":
    case "planta":
      return range(rng, 0.35, 0.6);
    case "tronco":
      return range(rng, 0.8, 1.2);
    default:
      return range(rng, 0.55, 0.95);
  }
}

// ----------------------------------------------------------------------------- presupuesto

const SAMPLES: Readonly<Record<Quality, number>> = { baja: 5, normal: 8, alta: 11, maxima: 16 };
const DEBRIS: Readonly<Record<Quality, number>> = { baja: 20, normal: 40, alta: 60, maxima: 90 };

/** Bloques del núcleo que se revisan por tick y por tornado. */
export function samplesPerTick(q: Quality): number {
  return SAMPLES[q];
}

/** Escombros voladores (entidades) que puede haber a la vez en todo el mundo. */
export function debrisBudget(q: Quality): number {
  return DEBRIS[q];
}

/** Modelo del tornado (`desastres:detalle`): 0 sencillo, 1 completo, 2 con todas las capas (Máxima). */
export function detailLevel(q: Quality): 0 | 1 | 2 {
  return q === "baja" ? 0 : q === "maxima" ? 2 : 1;
}

// ----------------------------------------------------------------------------- sensaciones

/** Al tocar el suelo arranca de golpe: tantas veces las muestras de un tick y tantos escombros. */
export const TOUCHDOWN_BURST = 6;

/** Bajo tierra los temblores se sienten a la mitad. */
export const UNDERGROUND_SHAKE = 0.5;
const SHAKE_MAX = 1.2;
const SHAKE_NEAR = 12;
const SHAKE_FAR = 120;

/** Temblor de cámara al tocar el suelo: 1.2 hasta 12 bloques, baja parejo y nada desde 120. */
export function touchdownShake(distance: number, underground = false): number {
  if (distance >= SHAKE_FAR) return 0;
  const near = Math.min(1, 1 - (distance - SHAKE_NEAR) / (SHAKE_FAR - SHAKE_NEAR));
  return SHAKE_MAX * near * (underground ? UNDERGROUND_SHAKE : 1);
}

const BOOM_MAX = 1.6;
const BOOM_FULL = 32;
const BOOM_FAR = 160;

/** Volumen del golpe grave del toque: completo hasta 32 bloques y se apaga hasta 160. */
export function impactVolume(distance: number): number {
  if (distance >= BOOM_FAR) return 0;
  return BOOM_MAX * Math.min(1, (BOOM_FAR - distance) / (BOOM_FAR - BOOM_FULL));
}

// ----------------------------------------------------------------------------- temblores y rayos cercanos

/** Cada cuántos ticks se renueva el temblor continuo cerca de un tornado. */
export const TREMOR_INTERVAL = 20;
const TREMOR_MAX = 0.2;
const TREMOR_NEAR = 10;
const TREMOR_FAR = 35;

/** Temblor continuo del suelo cerca de un tornado activo: suave (0.2) hasta 10 bloques, nada desde 35. */
export function tremorIntensity(distance: number, underground = false): number {
  if (distance >= TREMOR_FAR) return 0;
  const near = Math.min(1, 1 - (distance - TREMOR_NEAR) / (TREMOR_FAR - TREMOR_NEAR));
  return TREMOR_MAX * near * (underground ? UNDERGROUND_SHAKE : 1);
}

const NEAR_ROAR_FULL = 10;
const NEAR_ROAR_FAR = 70;

/** Qué tanto envuelve el rugido cercano (cama estéreo): 1 hasta 10 bloques, nada desde 70. */
export function nearRoar(distance: number): number {
  if (distance >= NEAR_ROAR_FAR) return 0;
  return Math.min(1, (NEAR_ROAR_FAR - distance) / (NEAR_ROAR_FAR - NEAR_ROAR_FULL));
}

/** Alrededor de cada tornado caen rayos cada 4-10 s... */
export function nearbyStrikeTicks(rng: Rng): number {
  return int(rng, 80, 200);
}

/** ...a 12-40 bloques de su base. */
export function nearbyStrikePoint(base: VecXZ, rng: Rng): VecXZ {
  const a = range(rng, 0, Math.PI * 2);
  const r = range(rng, 12, 40);
  return { x: base.x + Math.cos(a) * r, z: base.z + Math.sin(a) * r };
}

/**
 * Cada tornado ruge cada 4.5-7.5 s al azar (ticks): si todos rugieran al mismo ritmo, los que bajan juntos
 * sonarían juntos para siempre.
 */
export const ROAR_GAP: readonly [number, number] = [90, 150];
/** Entre dos rugidos que oye un mismo jugador pasan al menos 1.5 s (ticks), vengan de donde vengan. */
export const ROAR_MIN_GAP = 30;
/** Cada jugador solo oye rugir a los tornados más cercanos. */
export const ROAR_NEAREST = 3;

export function nextRoarDelay(rng: Rng): number {
  return int(rng, ROAR_GAP[0], ROAR_GAP[1]);
}

/** ¿Ya puede oír otro rugido este jugador? `lastHeard` es el tick del último que oyó. */
export function roarGateOpen(lastHeard: number | undefined, now: number): boolean {
  return lastHeard === undefined || now - lastHeard >= ROAR_MIN_GAP;
}

/** Índices de las `max` distancias más chicas, de la más cercana a la más lejana. */
export function nearestIndexes(distances: readonly number[], max = ROAR_NEAREST): number[] {
  return distances
    .map((d, i) => [d, i] as const)
    .sort((a, b) => a[0] - b[0] || a[1] - b[1])
    .slice(0, max)
    .map(([, i]) => i);
}

/** Volumen del rugido según la distancia (0 a partir de ~110 bloques). */
export function roarVolume(distance: number): number {
  return Math.max(0, Math.min(1.4, 1.6 - distance / 70));
}
