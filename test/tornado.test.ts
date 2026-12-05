import { test } from "node:test";
import assert from "node:assert/strict";
import { createRng } from "../src/core/random.ts";
import {
  CORE_DAMAGE,
  CHASE_RANGE,
  CORE_DAMAGE_INTERVAL,
  DESCEND_TICKS,
  FLING_HEIGHT,
  LAND_CHANCE,
  LEASH,
  LIFT_TICKS,
  MAX_TORNADOES,
  PLAYER_LIFT_CAP,
  PUSH_INTERVAL,
  RIP_HEIGHT,
  ROAR_GAP,
  ROAR_MIN_GAP,
  ROAR_NEAREST,
  SCALE_RANGE,
  canBePushed,
  debrisLands,
  flingVelocity,
  pickPrey,
  shouldFling,
  windReach,
  debrisSize,
  inCore,
  mobImpulse,
  playerKnockback,
  rollScale,
  sampleOffset,
  sampleOutcome,
  shatterKind,
  smoothBaseY,
  waveGapTicks,
  classifyBlock,
  coreRadius,
  debrisBudget,
  detailLevel,
  debrisKind,
  isGroundSkippable,
  isStranded,
  landsAsBlock,
  launchVelocity,
  newMotion,
  planWave,
  ripProbability,
  nearestIndexes,
  nextRoarDelay,
  roarGateOpen,
  roarVolume,
  rollActiveTicks,
  samplesPerTick,
  scourTo,
  stageCode,
  stepMotion,
  touchdownShake,
  TOUCHDOWN_BURST,
  UNDERGROUND_SHAKE,
  impactVolume,
  nearRoar,
  nearbyStrikePoint,
  nearbyStrikeTicks,
  tremorIntensity,
  tornadoStage,
  waveSpawnPoints,
  windForce,
  type TornadoMotion,
} from "../src/core/tornado.ts";

test("a tornado descends for 1.5 s, stays active, then ropes out for 4.5 s", () => {
  assert.equal(DESCEND_TICKS, 30);
  assert.equal(LIFT_TICKS, 90);
  assert.equal(tornadoStage(719, 600), "subiendo");
  assert.equal(tornadoStage(720, 600), "fin");
  assert.equal(tornadoStage(0, 600), "bajando");
  assert.equal(tornadoStage(29, 600), "bajando");
  assert.equal(tornadoStage(30, 600), "activo");
  assert.equal(tornadoStage(629, 600), "activo");
  assert.equal(tornadoStage(630, 600), "subiendo");
  assert.deepEqual(["bajando", "activo", "subiendo", "fin"].map((s) => stageCode(s as never)), [0, 1, 2, 2]);
});

test("active time is 35–70 s", () => {
  const rng = createRng(4);
  let min = Infinity;
  let max = -Infinity;
  for (let i = 0; i < 400; i++) {
    const t = rollActiveTicks(rng);
    assert.ok(t >= 700 && t <= 1400, `ticks ${t}`);
    min = Math.min(min, t);
    max = Math.max(max, t);
  }
  assert.ok(max - min > 400, `spread ${min}..${max}`);
});

test("motion wanders around the anchor without leaving the leash and turns smoothly", () => {
  const rng = createRng(7);
  const anchor = { x: 100, z: -40 };
  let m = newMotion({ x: 140, z: -40 }, anchor, rng);
  let path = 0;
  for (let i = 0; i < 5000; i++) {
    const next = stepMotion(m, anchor, rng);
    const turn = Math.abs(Math.atan2(Math.sin(next.heading - m.heading), Math.cos(next.heading - m.heading)));
    assert.ok(turn <= 0.07 + 1e-9, `turn ${turn}`);
    path += Math.hypot(next.x - m.x, next.z - m.z);
    m = next;
    assert.ok(Math.hypot(m.x - anchor.x, m.z - anchor.z) <= LEASH + 12, `step ${i}`);
  }
  assert.ok(path > 400, `path ${path}`);
  assert.ok(m.speed >= 0.12 && m.speed <= 0.28);
  assert.equal(LEASH, 64);
});

test("speed stays within 0.12–0.28", () => {
  const speeds: number[] = [];
  for (let seed = 0; seed < 300; seed++) {
    const rng = createRng(seed);
    let m = newMotion({ x: 0, z: 0 }, { x: 0, z: 0 }, rng);
    speeds.push(m.speed);
    for (let i = 0; i < 20; i++) m = stepMotion(m, { x: 0, z: 0 }, rng, { x: 3, z: 3, vx: 0.2, vz: 0 }, 0.7);
    assert.equal(m.speed, speeds[speeds.length - 1], "a tornado keeps its speed");
  }
  assert.ok(Math.min(...speeds) >= 0.12 && Math.max(...speeds) <= 0.28);
  assert.ok(Math.min(...speeds) < 0.15 && Math.max(...speeds) > 0.25, "the whole range is used");
});

test("a chasing tornado retargets ahead of its prey", () => {
  const anchor = { x: 0, z: 0 };
  const prey = { x: 5, z: -4, vx: 0.2, vz: 0.1 };
  const m = { ...newMotion({ x: 30, z: 0 }, anchor, createRng(3)), retargetIn: 1 };
  const next = stepMotion(m, anchor, createRng(9), prey, 1);
  assert.ok(Math.abs(next.targetX - 9) < 1e-9, `target x ${next.targetX}`);
  assert.ok(Math.abs(next.targetZ - -2) < 1e-9, `target z ${next.targetZ}`);
  assert.ok(next.retargetIn >= 40 && next.retargetIn <= 100, "a chaser changes course every 2–5 s");
  let chased = 0;
  for (let seed = 0; seed < 400; seed++) {
    const n = stepMotion(m, anchor, createRng(seed), prey, 0.5);
    if (Math.abs(n.targetX - 9) < 1e-9 && Math.abs(n.targetZ - -2) < 1e-9) chased++;
  }
  assert.ok(chased > 160 && chased < 240, `chased ${chased} of 400`);
});

test("the prey is the nearest exposed player within 64 blocks", () => {
  assert.equal(CHASE_RANGE, 64);
  const from = { x: 0, z: 0 };
  const far = { x: 65, z: 0, vx: 0, vz: 0, exposed: true };
  const roofed = { x: 5, z: 0, vx: 0, vz: 0, exposed: false };
  const near = { x: 0, z: 30, vx: 0.1, vz: 0, exposed: true };
  const nearer = { x: -20, z: 0, vx: 0, vz: 0.2, exposed: true };
  assert.deepEqual(pickPrey(from, [far, roofed, near, nearer]), { x: -20, z: 0, vx: 0, vz: 0.2 });
  assert.equal(pickPrey(from, [far, roofed]), undefined, "too far or under a roof");
  assert.equal(pickPrey(from, []), undefined);
});

test("without prey or chance it wanders like before", () => {
  const anchor = { x: 100, z: -40 };
  const prey = { x: 110, z: -35, vx: 0.2, vz: 0 };
  let a = newMotion({ x: 140, z: -40 }, anchor, createRng(21));
  let b = a;
  let c = a;
  const ra = createRng(5);
  const rb = createRng(5);
  const rc = createRng(5);
  for (let i = 0; i < 3000; i++) {
    a = stepMotion(a, anchor, ra);
    b = stepMotion(b, anchor, rb, prey, 0);
    c = stepMotion(c, anchor, rc, undefined, 0.7);
    assert.deepEqual(b, a, `no chance, step ${i}`);
    assert.deepEqual(c, a, `no prey, step ${i}`);
  }
  assert.ok(a.retargetIn >= 0 && a.retargetIn <= 400);
});

test("tornadoes keep apart while they wander", () => {
  const rng = createRng(11);
  const anchor = { x: 0, z: 0 };
  let ms: TornadoMotion[] = [];
  // Brote de la Extrema: tres oleadas (3, 4 y 5), sin presa.
  for (const count of [3, 4, 5]) for (const d of planWave(anchor, count, 0.4, rng, ms)) ms.push(newMotion(d.point, anchor, rng));
  let close = 0;
  let pairs = 0;
  let minLate = Infinity;
  for (let t = 0; t < 1200; t++) {
    const before = ms;
    ms = before.map((m, i) => stepMotion(m, anchor, rng, undefined, 0, before.filter((_, j) => j !== i)));
    for (let i = 0; i < ms.length; i++) {
      for (let j = i + 1; j < ms.length; j++) {
        const d = Math.hypot(ms[i]!.x - ms[j]!.x, ms[i]!.z - ms[j]!.z);
        pairs++;
        if (d < 10) close++;
        if (t >= 200) minLate = Math.min(minLate, d);
      }
    }
  }
  assert.ok(close / pairs < 0.02, `${((100 * close) / pairs).toFixed(1)} % of pairs closer than 10 blocks`);
  assert.ok(minLate >= 5, `closest pair ${minLate.toFixed(1)} blocks`);
  for (const m of ms) assert.ok(Math.hypot(m.x, m.z) <= LEASH + 12, "still on the leash");
});

test("a new wave lands clear of the tornadoes already down", () => {
  const down = [{ x: 30, z: 5 }, { x: -20, z: 40 }, { x: 5, z: -45 }];
  for (let seed = 1; seed < 40; seed++) {
    for (const d of planWave({ x: 0, z: 0 }, 4, seed * 0.7, createRng(seed), down)) {
      for (const p of down) assert.ok(Math.hypot(d.point.x - p.x, d.point.z - p.z) >= 22, `seed ${seed}: lands on a tornado`);
    }
  }
});

test("a tornado far from its anchor is stranded", () => {
  const rng = createRng(1);
  const m = newMotion({ x: 0, z: 0 }, { x: 0, z: 0 }, rng);
  assert.equal(isStranded(m, { x: 30, z: 0 }), false);
  assert.equal(isStranded(m, { x: LEASH * 2 + 1, z: 0 }), true);
});

test("wave spawn points sit 24–60 blocks away and 22 apart", () => {
  for (let seed = 1; seed < 120; seed++) {
    const rng = createRng(seed);
    const anchor = { x: 10, z: 10 };
    const wind = (seed * 0.7) % (Math.PI * 2);
    const pts = waveSpawnPoints(anchor, 5, wind, rng);
    assert.equal(pts.length, 5);
    for (const p of pts) {
      const d = Math.hypot(p.x - anchor.x, p.z - anchor.z);
      assert.ok(d >= 24 - 1e-9 && d <= 60 + 1e-9, `d ${d}`);
    }
    for (let i = 0; i < pts.length; i++)
      for (let j = i + 1; j < pts.length; j++) {
        const gap = Math.hypot(pts[i]!.x - pts[j]!.x, pts[i]!.z - pts[j]!.z);
        assert.ok(gap >= 22, `seed ${seed}: gap ${gap}`);
      }
  }
});

test("planWave delays add up from 0", () => {
  for (let seed = 1; seed < 60; seed++) {
    const rng = createRng(seed);
    const plan = planWave({ x: 0, z: 0 }, 4, 1, rng);
    assert.equal(plan.length, 4);
    assert.equal(plan[0]!.delay, 0);
    for (let i = 1; i < plan.length; i++) {
      const gap = plan[i]!.delay - plan[i - 1]!.delay;
      assert.ok(gap >= 12 && gap <= 36, `gap ${gap}`);
    }
    for (const { point } of plan) {
      const d = Math.hypot(point.x, point.z);
      assert.ok(d >= 24 - 1e-9 && d <= 60 + 1e-9, `d ${d}`);
    }
  }
  assert.deepEqual(planWave({ x: 0, z: 0 }, 0, 1, createRng(1)), []);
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
  assert.equal(windForce({ x: windReach(scale) + 0.5, y: 0, z: 0 }, scale), undefined);
  assert.equal(windForce({ x: 2, y: 41, z: 0 }, scale), undefined);
  assert.equal(windForce({ x: 2, y: -4, z: 0 }, scale), undefined);
  assert.ok(windForce({ x: 0, y: 2, z: 0 }, scale)!.y > 0, "on the axis it only lifts");
  assert.ok(coreRadius(1.3) > coreRadius(1));
});

test("wind force pulls harder, spins faster and lifts higher", () => {
  assert.equal(windReach(1), 5 * coreRadius(1));
  assert.ok(windForce({ x: windReach(1) - 0.2, y: 0, z: 0 }, 1));
  // A 7 bloques de un tornado de escala 1: f = 1 - 7/17.5 = 0.6.
  const f = windForce({ x: 7, y: 0, z: 0 }, 1)!;
  assert.ok(Math.abs(f.x - -(0.08 + 0.17 * 0.6)) < 1e-9, `pull ${f.x}`);
  assert.ok(Math.abs(f.z - -0.24 * 0.6) < 1e-9, `swirl ${f.z}`);
  assert.ok(Math.abs(f.y - 0.04 * 0.6) < 1e-9, `lift outside ${f.y}`);
  assert.ok(Math.abs(windForce({ x: 0, y: 5, z: 0 }, 1)!.y - 0.28) < 1e-9, "0.28 on the axis");
  assert.ok(Math.abs(windForce({ x: coreRadius(1) / 2, y: 5, z: 0 }, 1)!.y - 0.23) < 1e-9, "0.23 halfway out");
  assert.ok(windForce({ x: coreRadius(1) - 0.01, y: 5, z: 0 }, 1)!.y >= 0.18, "at least 0.18 in the core");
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
  const qs = ["baja", "normal", "alta", "maxima"] as const;
  assert.deepEqual(qs.map(samplesPerTick), [5, 8, 11, 16]);
  assert.deepEqual(qs.map(debrisBudget), [20, 40, 60, 90]);
  assert.deepEqual(qs.map(detailLevel), [0, 1, 1, 2]);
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

test("touchdown shake and boom fade with distance", () => {
  assert.equal(touchdownShake(0), 1.2);
  assert.equal(touchdownShake(12), 1.2);
  assert.ok(Math.abs(touchdownShake(66) - 0.6) < 1e-9, `mid ${touchdownShake(66)}`);
  assert.equal(touchdownShake(120), 0);
  assert.equal(touchdownShake(300), 0);
  for (let d = 0; d < 130; d += 2) assert.ok(touchdownShake(d + 2) <= touchdownShake(d), `rises at ${d}`);
  assert.ok(impactVolume(10) >= impactVolume(80) && impactVolume(80) > impactVolume(150));
  assert.ok(impactVolume(150) > 0, "still heard at 150");
  assert.equal(impactVolume(160), 0);
  assert.equal(impactVolume(400), 0);
  assert.equal(TOUCHDOWN_BURST, 6);
  // El rugido no cambia.
  assert.ok(roarVolume(10) > roarVolume(60));
  assert.equal(roarVolume(200), 0);
});

test("underground feels half", () => {
  assert.equal(UNDERGROUND_SHAKE, 0.5);
  for (const d of [0, 12, 40, 90, 119]) assert.ok(Math.abs(touchdownShake(d, true) - touchdownShake(d) * 0.5) < 1e-12, `d ${d}`);
  assert.equal(touchdownShake(130, true), 0);
});

test("tornadoes are born at a scale the attached particles are calibrated for", () => {
  const rng = createRng(4);
  assert.deepEqual(SCALE_RANGE, [0.9, 1.25]);
  for (let i = 0; i < 200; i++) {
    const s = rollScale(rng);
    assert.ok(s >= 0.9 && s <= 1.25, `scale ${s}`);
  }
});

test("tornadoes of a wave come down 0.6–1.8 s apart and never more than twelve at once", () => {
  const rng = createRng(5);
  for (let i = 0; i < 200; i++) {
    const g = waveGapTicks(rng);
    assert.ok(Number.isInteger(g) && g >= 12 && g <= 36, `gap ${g}`);
  }
  assert.equal(MAX_TORNADOES, 12);
});

test("pushes every other tick carry two ticks of wind", () => {
  assert.equal(PUSH_INTERVAL, 2);
  const f = { x: 0.1, y: 0.15, z: -0.05 };
  assert.deepEqual(mobImpulse(f), { x: 0.2, y: 0.3, z: -0.1 });
});

test("players are lifted up to 30 blocks", () => {
  assert.equal(PLAYER_LIFT_CAP, 30);
  const f = { x: 0.1, y: 0.25, z: -0.05 };
  assert.deepEqual(playerKnockback(f, 2), { x: 0.2, z: -0.1, y: 0.5 });
  assert.equal(playerKnockback(f, 29.5).y, 0.5, "still rising just under the cap");
  const high = playerKnockback(f, 30.5);
  assert.equal(high.y, 0, "no more lift above the cap");
  assert.equal(high.x, 0.2, "still swirls");
});

test("fling only above 18 blocks inside the core", () => {
  assert.equal(FLING_HEIGHT, 18);
  assert.equal(shouldFling({ x: 1, y: 18.5, z: 0 }, 1), true);
  assert.equal(shouldFling({ x: 1, y: 17.5, z: 0 }, 1), false, "too low");
  assert.equal(shouldFling({ x: coreRadius(1) + 0.5, y: 25, z: 0 }, 1), false, "outside the core");
  assert.equal(shouldFling({ x: 1, y: PLAYER_LIFT_CAP + 0.5, z: 0 }, 1), false, "never above the lift cap");
  for (let seed = 0; seed < 50; seed++) {
    const v = flingVelocity({ x: 1, y: 20, z: 1 }, createRng(seed));
    const h = Math.hypot(v.x, v.z);
    assert.ok(h >= 2.2 && h <= 2.8, `horizontal ${h}`);
    assert.ok((v.x + v.z) / (h * Math.SQRT2) > 0.999, "straight outward");
    assert.ok(v.y >= 0.5 && v.y <= 0.7, `up ${v.y}`);
    const axis = flingVelocity({ x: 0, y: 20, z: 0 }, createRng(seed));
    const ha = Math.hypot(axis.x, axis.z);
    assert.ok(ha >= 2.2 - 1e-9 && ha <= 2.8 + 1e-9, "on the axis it picks some direction");
  }
});

test("the core hurts one heart every half second", () => {
  assert.equal(CORE_DAMAGE, 2);
  assert.equal(CORE_DAMAGE_INTERVAL, 10);
  assert.equal(CORE_DAMAGE_INTERVAL % PUSH_INTERVAL, 0, "the hit lands on a push tick");
  assert.equal(inCore({ x: 1, y: 0, z: 1 }, 1), true);
  assert.equal(inCore({ x: 3.4, y: 2, z: 0 }, 1), true);
  assert.equal(inCore({ x: 3.6, y: 2, z: 0 }, 1), false);
  assert.equal(inCore({ x: 0, y: -2, z: 0 }, 1), false, "below the ground");
  assert.equal(inCore({ x: 0, y: 31, z: 0 }, 1), false, "far up the funnel");
});

test("destruction samples fill the core, half at the ground and half up the column", () => {
  const rng = createRng(6);
  let ground = 0;
  for (let i = 0; i < 400; i++) {
    const o = sampleOffset(1.2, i, rng);
    assert.ok(Math.hypot(o.x, o.z) <= 3.5 * 1.2 + 1e-9, "inside the core");
    assert.ok(Number.isInteger(o.y) && o.y >= -1 && o.y <= RIP_HEIGHT, `height ${o.y}`);
    if (o.y <= 1) ground++;
  }
  assert.ok(ground >= 180 && ground <= 240, `ground samples ${ground}`);
});

test("a sample rips, scours grass to dirt or leaves the block", () => {
  assert.equal(sampleOutcome("minecraft:oak_leaves", "hojas", "todo", 0, 0.99), "arrancar");
  assert.equal(sampleOutcome("minecraft:grass_block", "tierra", "todo", 0, 0.1), "arrancar");
  assert.equal(sampleOutcome("minecraft:grass_block", "tierra", "todo", 0, 0.5), "raspar");
  assert.equal(sampleOutcome("minecraft:grass_block", "tierra", "todo", 0, 0.97), "nada");
  assert.equal(sampleOutcome("minecraft:stone", "piedra", "todo", 0, 0.5), "nada");
  assert.equal(sampleOutcome("minecraft:stone", "piedra", "todo", 0, 0.05), "arrancar");
  assert.equal(sampleOutcome("minecraft:grass_block", "tierra", "naturaleza", 0, 0.5), "raspar");
  assert.equal(sampleOutcome("minecraft:oak_planks", "madera", "naturaleza", 0, 0.01), "nada");
  for (const roll of [0, 0.3, 0.6, 0.99]) {
    assert.equal(sampleOutcome("minecraft:grass_block", "tierra", "nada", 0, roll), "nada", "nada never changes blocks");
  }
});

test("40 % of simple full blocks land back as blocks", () => {
  assert.equal(LAND_CHANCE, 0.4);
  assert.equal(debrisLands("minecraft:cobblestone", "piedra", 0.39), true);
  assert.equal(debrisLands("minecraft:cobblestone", "piedra", 0.41), false);
  assert.equal(debrisLands("minecraft:oak_slab", "madera", 0), false);
  assert.equal(debrisLands("minecraft:oak_leaves", "hojas", 0), false);
});

test("shattered debris uses the wood, dirt, stone or leaf pieces", () => {
  assert.equal(shatterKind("madera"), 0);
  assert.equal(shatterKind("tronco"), 0);
  assert.equal(shatterKind("tierra"), 1);
  assert.equal(shatterKind("arena"), 1);
  assert.equal(shatterKind("nieve"), 1);
  assert.equal(shatterKind("piedra"), 2);
  assert.equal(shatterKind("metal"), 2);
  assert.equal(shatterKind("vidrio"), 2);
  assert.equal(shatterKind("otro"), 2);
  assert.equal(shatterKind("hojas"), 3);
  assert.equal(shatterKind("planta"), 3);
  assert.equal(shatterKind("lana"), 3);
});

test("debris size stays in the entity's range, leaves smaller than logs", () => {
  const rng = createRng(7);
  let leaves = 0;
  let logs = 0;
  for (let i = 0; i < 100; i++) {
    const a = debrisSize("hojas", rng);
    const b = debrisSize("tronco", rng);
    for (const s of [a, b]) assert.ok(s >= 0.3 && s <= 1.5, `size ${s}`);
    leaves += a;
    logs += b;
  }
  assert.ok(leaves < logs);
});

test("the base follows the ground smoothly", () => {
  assert.equal(smoothBaseY(64, 64), 64);
  const up = smoothBaseY(64, 70);
  assert.ok(up > 64 && up - 64 <= 0.6, `step ${up - 64}`);
  const down = smoothBaseY(70, 69);
  assert.ok(down < 70 && down > 69);
  assert.equal(smoothBaseY(64, 64.05), 64.05, "snaps when close");
});

test("each tornado roars every 4.5-7.5 s, never on a fixed beat", () => {
  assert.deepEqual(ROAR_GAP, [90, 150]);
  const rng = createRng(77);
  const seen = new Set<number>();
  for (let i = 0; i < 300; i++) {
    const d = nextRoarDelay(rng);
    assert.ok(Number.isInteger(d) && d >= 90 && d <= 150, `delay ${d}`);
    seen.add(d);
  }
  assert.ok(seen.size > 20, `only ${seen.size} different delays`);
});

test("a player never hears two roars less than 1.5 s apart", () => {
  assert.equal(ROAR_MIN_GAP, 30);
  assert.equal(roarGateOpen(undefined, 500), true);
  assert.equal(roarGateOpen(471, 500), false);
  assert.equal(roarGateOpen(470, 500), true);
});

test("only the three nearest tornadoes roar for a player", () => {
  assert.equal(ROAR_NEAREST, 3);
  assert.deepEqual(nearestIndexes([50, 10, 80, 30, 5]), [4, 1, 3]);
  assert.deepEqual(nearestIndexes([7]), [0]);
  assert.deepEqual(nearestIndexes([]), []);
});

test("the ground trembles a little near a tornado", () => {
  assert.equal(tremorIntensity(0), 0.2);
  assert.equal(tremorIntensity(10), 0.2);
  assert.ok(Math.abs(tremorIntensity(22.5) - 0.1) < 1e-9, `mid ${tremorIntensity(22.5)}`);
  assert.equal(tremorIntensity(35), 0);
  assert.equal(tremorIntensity(200), 0);
  for (let d = 0; d < 70; d += 1) assert.ok(tremorIntensity(d + 1) <= tremorIntensity(d), `rises at ${d}`);
  // Bajo tierra, a la mitad.
  for (const d of [0, 20, 45]) assert.ok(Math.abs(tremorIntensity(d, true) - tremorIntensity(d) * 0.5) < 1e-12);
});

test("the near roar grows as it approaches", () => {
  assert.equal(nearRoar(0), 1);
  assert.equal(nearRoar(10), 1);
  assert.ok(Math.abs(nearRoar(40) - 0.5) < 1e-9, `mid ${nearRoar(40)}`);
  assert.equal(nearRoar(70), 0);
  assert.equal(nearRoar(300), 0);
  for (let d = 0; d < 80; d += 1) assert.ok(nearRoar(d + 1) <= nearRoar(d), `rises at ${d}`);
});

test("nearby strikes every 4–10 s, 12–40 blocks away", () => {
  const rng = createRng(12);
  let min = Infinity;
  let max = -Infinity;
  for (let i = 0; i < 400; i++) {
    const t = nearbyStrikeTicks(rng);
    assert.ok(Number.isInteger(t) && t >= 80 && t <= 200, `ticks ${t}`);
    min = Math.min(min, t);
    max = Math.max(max, t);
    const base = { x: 30, z: -12 };
    const p = nearbyStrikePoint(base, rng);
    const d = Math.hypot(p.x - base.x, p.z - base.z);
    assert.ok(d >= 12 - 1e-9 && d <= 40 + 1e-9, `distance ${d}`);
  }
  assert.ok(max - min > 80, `spread ${min}..${max}`);
});

