import { test } from "node:test";
import assert from "node:assert/strict";
import { createRng } from "../src/core/random.ts";
import {
  DESCEND_TICKS,
  LEASH,
  LIFT_TICKS,
  canBePushed,
  classifyBlock,
  coreRadius,
  debrisBudget,
  debrisKind,
  isGroundSkippable,
  isStranded,
  landsAsBlock,
  launchVelocity,
  newMotion,
  ripProbability,
  roarVolume,
  rollActiveTicks,
  samplesPerTick,
  scourTo,
  stageCode,
  stepMotion,
  touchdownShake,
  tornadoStage,
  waveSpawnPoints,
  windForce,
} from "../src/core/tornado.ts";

test("a tornado descends for 2 s, stays active, then lifts for 2.5 s", () => {
  assert.equal(DESCEND_TICKS, 40);
  assert.equal(LIFT_TICKS, 50);
  assert.equal(tornadoStage(0, 600), "bajando");
  assert.equal(tornadoStage(39, 600), "bajando");
  assert.equal(tornadoStage(40, 600), "activo");
  assert.equal(tornadoStage(639, 600), "activo");
  assert.equal(tornadoStage(640, 600), "subiendo");
  assert.equal(tornadoStage(689, 600), "subiendo");
  assert.equal(tornadoStage(690, 600), "fin");
  assert.deepEqual(["bajando", "activo", "subiendo", "fin"].map((s) => stageCode(s as never)), [0, 1, 2, 2]);
});

test("active time is 30-55 s", () => {
  const rng = createRng(4);
  for (let i = 0; i < 200; i++) {
    const t = rollActiveTicks(rng);
    assert.ok(t >= 600 && t <= 1100, `ticks ${t}`);
  }
});

test("motion wanders around the anchor without leaving the leash and turns smoothly", () => {
  const rng = createRng(7);
  const anchor = { x: 100, z: -40 };
  let m = newMotion({ x: 140, z: -40 }, anchor, rng);
  let path = 0;
  for (let i = 0; i < 5000; i++) {
    const next = stepMotion(m, anchor, rng);
    const turn = Math.abs(Math.atan2(Math.sin(next.heading - m.heading), Math.cos(next.heading - m.heading)));
    assert.ok(turn <= 0.05 + 1e-9, `turn ${turn}`);
    path += Math.hypot(next.x - m.x, next.z - m.z);
    m = next;
    assert.ok(Math.hypot(m.x - anchor.x, m.z - anchor.z) <= LEASH + 12, `step ${i}`);
  }
  assert.ok(path > 400, `path ${path}`);
  assert.ok(m.speed >= 0.1 && m.speed <= 0.2);
});

test("a tornado far from its anchor is stranded", () => {
  const rng = createRng(1);
  const m = newMotion({ x: 0, z: 0 }, { x: 0, z: 0 }, rng);
  assert.equal(isStranded(m, { x: 30, z: 0 }), false);
  assert.equal(isStranded(m, { x: LEASH * 2 + 1, z: 0 }), true);
});

test("wave spawn points sit 26-44 blocks away and apart from each other", () => {
  for (let seed = 1; seed < 40; seed++) {
    const rng = createRng(seed);
    const anchor = { x: 10, z: 10 };
    const pts = waveSpawnPoints(anchor, 3, 1.2, rng);
    assert.equal(pts.length, 3);
    for (const p of pts) {
      const d = Math.hypot(p.x - anchor.x, p.z - anchor.z);
      assert.ok(d >= 26 - 1e-9 && d <= 44 + 1e-9, `d ${d}`);
    }
    for (let i = 0; i < pts.length; i++)
      for (let j = i + 1; j < pts.length; j++) assert.ok(Math.hypot(pts[i]!.x - pts[j]!.x, pts[i]!.z - pts[j]!.z) >= 14);
  }
});

test("wind force pulls inward, spins counter-clockwise and lifts in the core", () => {
  const scale = 1;
  const east = windForce({ x: 6, y: 1, z: 0 }, scale)!;
  assert.ok(east.x < 0, "pulls toward the axis");
  assert.ok(east.z < 0, "counter-clockwise seen from above: east moves north");
  const core = windForce({ x: 1, y: 1, z: 0 }, scale)!;
  assert.ok(core.y >= 0.12, `lift ${core.y}`);
  assert.ok(east.y < core.y);
  const near = windForce({ x: 6, y: 0, z: 0 }, scale)!;
  const far = windForce({ x: 12, y: 0, z: 0 }, scale)!;
  assert.ok(Math.hypot(near.x, near.z) > Math.hypot(far.x, far.z));
  assert.equal(windForce({ x: 4 * coreRadius(scale) + 0.5, y: 0, z: 0 }, scale), undefined);
  assert.equal(windForce({ x: 2, y: 41, z: 0 }, scale), undefined);
  assert.equal(windForce({ x: 2, y: -4, z: 0 }, scale), undefined);
  assert.ok(windForce({ x: 0, y: 2, z: 0 }, scale)!.y > 0, "on the axis it only lifts");
  assert.ok(coreRadius(1.3) > coreRadius(1));
});

test("only survival and adventure players are pushed", () => {
  assert.equal(canBePushed("Survival"), true);
  assert.equal(canBePushed("Adventure"), true);
  assert.equal(canBePushed("survival"), true);
  assert.equal(canBePushed("Creative"), false);
  assert.equal(canBePushed("Spectator"), false);
});

test("protected blocks and containers are never touched", () => {
  const ids = [
    "minecraft:air", "minecraft:water", "minecraft:lava", "minecraft:bedrock", "minecraft:barrier",
    "minecraft:command_block", "minecraft:structure_block", "minecraft:jigsaw", "minecraft:portal",
    "minecraft:end_portal_frame", "minecraft:obsidian", "minecraft:crying_obsidian", "minecraft:reinforced_deepslate",
    "minecraft:mob_spawner", "minecraft:trial_spawner", "minecraft:vault", "minecraft:beacon", "minecraft:conduit",
    "minecraft:chest", "minecraft:trapped_chest", "minecraft:ender_chest", "minecraft:barrel", "minecraft:red_shulker_box",
    "minecraft:undyed_shulker_box", "minecraft:hopper", "minecraft:dispenser", "minecraft:dropper", "minecraft:furnace",
    "minecraft:lit_blast_furnace", "minecraft:smoker", "minecraft:brewing_stand", "minecraft:crafter", "minecraft:decorated_pot",
    "minecraft:chiseled_bookshelf", "minecraft:lectern", "minecraft:jukebox", "minecraft:frame", "minecraft:glow_frame",
    "minecraft:flower_pot", "minecraft:campfire", "minecraft:beehive", "minecraft:bee_nest", "minecraft:bed",
    "minecraft:oak_door", "minecraft:iron_door", "minecraft:wooden_door", "minecraft:light_block_7", "minecraft:border_block",
    "minecraft:allow", "minecraft:deny", "minecraft:suspicious_sand", "minecraft:seagrass", "minecraft:kelp",
    "desastres:nucleo_tormenta",
  ];
  for (const id of ids) assert.equal(classifyBlock(id), "intocable", id);
});

test("blocks fall into the right damage category", () => {
  const cases: Record<string, string> = {
    "minecraft:oak_leaves": "hojas",
    "minecraft:azalea_leaves_flowered": "hojas",
    "minecraft:short_grass": "planta",
    "minecraft:tall_grass": "planta",
    "minecraft:poppy": "planta",
    "minecraft:oak_sapling": "planta",
    "minecraft:pumpkin_stem": "planta",
    "minecraft:oak_log": "tronco",
    "minecraft:stripped_birch_log": "tronco",
    "minecraft:crimson_stem": "tronco",
    "minecraft:oak_planks": "madera",
    "minecraft:spruce_stairs": "madera",
    "minecraft:oak_fence": "madera",
    "minecraft:crafting_table": "madera",
    "minecraft:glass": "vidrio",
    "minecraft:red_stained_glass_pane": "vidrio",
    "minecraft:ice": "vidrio",
    "minecraft:white_wool": "lana",
    "minecraft:red_carpet": "lana",
    "minecraft:moss_carpet": "planta",
    "minecraft:grass_block": "tierra",
    "minecraft:dirt": "tierra",
    "minecraft:farmland": "tierra",
    "minecraft:sand": "arena",
    "minecraft:gravel": "arena",
    "minecraft:red_concrete_powder": "arena",
    "minecraft:snow_layer": "nieve",
    "minecraft:stone": "piedra",
    "minecraft:cobblestone": "piedra",
    "minecraft:stone_bricks": "piedra",
    "minecraft:brick_block": "piedra",
    "minecraft:iron_ore": "piedra",
    "minecraft:iron_block": "metal",
    "minecraft:copper_block": "metal",
    "minecraft:iron_bars": "metal",
    "minecraft:torch": "otro",
    "minecraft:rail": "otro",
  };
  for (const [id, cat] of Object.entries(cases)) assert.equal(classifyBlock(id), cat, id);
});

test("rip probability follows the resistances and the destruction setting", () => {
  const p = (cat: Parameters<typeof ripProbability>[0], mode: Parameters<typeof ripProbability>[1] = "todo") => ripProbability(cat, mode, 0);
  assert.equal(p("hojas"), 1);
  assert.equal(p("planta"), 1);
  assert.equal(p("vidrio"), 0.9);
  assert.equal(p("lana"), 0.8);
  assert.equal(p("madera"), 0.55);
  assert.equal(p("tronco"), 0.55);
  assert.equal(p("arena"), 0.3);
  assert.equal(p("tierra"), 0.25);
  assert.equal(p("piedra"), 0.12);
  assert.equal(p("metal"), 0.06);
  assert.equal(p("otro"), 0.35);
  // Solo naturaleza: árboles y suelo sí, construcciones no.
  assert.equal(p("hojas", "naturaleza"), 1);
  assert.equal(p("tronco", "naturaleza"), 0.55);
  assert.equal(p("tierra", "naturaleza"), 0.25);
  assert.equal(p("madera", "naturaleza"), 0);
  assert.equal(p("vidrio", "naturaleza"), 0);
  assert.equal(p("piedra", "naturaleza"), 0);
  for (const cat of ["hojas", "madera", "tierra"] as const) assert.equal(p(cat, "nada"), 0);
  // Más fuerte en el centro del remolino.
  assert.ok(ripProbability("madera", "todo", 1) < ripProbability("madera", "todo", 0));
});

test("debris kinds pick a texture for each kind of block", () => {
  const k = (id: string) => debrisKind(id, classifyBlock(id) as never);
  assert.equal(k("minecraft:dirt"), 0);
  assert.equal(k("minecraft:grass_block"), 1);
  assert.equal(k("minecraft:cobblestone"), 2);
  assert.equal(k("minecraft:oak_planks"), 3);
  assert.equal(k("minecraft:oak_log"), 4);
  assert.equal(k("minecraft:oak_leaves"), 5);
  assert.equal(k("minecraft:sand"), 6);
  assert.equal(k("minecraft:glass"), 7);
  assert.equal(k("minecraft:white_wool"), 8);
  assert.equal(k("minecraft:stone_bricks"), 9);
  assert.equal(k("minecraft:iron_block"), 10);
  assert.equal(k("minecraft:snow_layer"), 11);
});

test("only simple full blocks land back as blocks", () => {
  const lands = (id: string) => landsAsBlock(id, classifyBlock(id) as never);
  for (const id of ["minecraft:dirt", "minecraft:grass_block", "minecraft:cobblestone", "minecraft:oak_planks", "minecraft:oak_log", "minecraft:white_wool", "minecraft:sand"])
    assert.equal(lands(id), true, id);
  for (const id of ["minecraft:oak_slab", "minecraft:oak_stairs", "minecraft:oak_fence", "minecraft:oak_leaves", "minecraft:glass", "minecraft:torch", "minecraft:red_carpet", "minecraft:snow_layer", "minecraft:poppy", "minecraft:iron_bars", "minecraft:cobblestone_wall", "minecraft:farmland"])
    assert.equal(lands(id), false, id);
});

test("grass the tornado does not rip is scoured to dirt", () => {
  assert.equal(scourTo("minecraft:grass_block"), "minecraft:dirt");
  assert.equal(scourTo("minecraft:podzol"), "minecraft:dirt");
  assert.equal(scourTo("minecraft:mycelium"), "minecraft:dirt");
  assert.equal(scourTo("minecraft:stone"), undefined);
});

test("trees and buildings are skipped when looking for the ground", () => {
  for (const id of ["minecraft:air", "minecraft:oak_leaves", "minecraft:oak_log", "minecraft:short_grass", "minecraft:oak_planks", "minecraft:glass"])
    assert.equal(isGroundSkippable(id), true, id);
  for (const id of ["minecraft:grass_block", "minecraft:stone", "minecraft:sand", "minecraft:water", "minecraft:snow"])
    assert.equal(isGroundSkippable(id), false, id);
});

test("budgets scale with quality", () => {
  assert.deepEqual([samplesPerTick("baja"), samplesPerTick("normal"), samplesPerTick("alta")], [5, 8, 11]);
  assert.deepEqual([debrisBudget("baja"), debrisBudget("normal"), debrisBudget("alta")], [20, 40, 60]);
});

test("debris is flung outward, around and up", () => {
  const rng = createRng(9);
  for (let i = 0; i < 50; i++) {
    const v = launchVelocity({ x: 2, y: 3, z: 0 }, 1, rng);
    assert.ok(v.y > 0.3, `up ${v.y}`);
    assert.ok(v.x > 0, `outward ${v.x}`);
    assert.ok(Math.hypot(v.x, v.y, v.z) < 2.5);
  }
});

test("touchdown shake and roar fade with distance", () => {
  assert.ok(touchdownShake(10) > touchdownShake(50));
  assert.equal(touchdownShake(100), 0);
  assert.ok(touchdownShake(10) <= 0.8);
  assert.ok(roarVolume(10) > roarVolume(60));
  assert.equal(roarVolume(200), 0);
});
