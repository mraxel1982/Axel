import { test } from "node:test";
import assert from "node:assert/strict";
import { PROFILES } from "../src/core/intensity.ts";
import { phaseAt, phaseStart, type Phase } from "../src/core/phases.ts";
import {
  classifyShelter,
  desiredFogLevel,
  puddleLift,
  puddlesPerSecond,
  RAIN_PER_BURST,
  rainBurstCount,
  rainMix,
  wetness,
} from "../src/core/environment.ts";

const P = PROFILES.fuerte;
const peak = phaseAt(3000 + 1800, P); // fase "tormenta", ya en su punto más fuerte

test("desiredFogLevel is 0 outside the overworld", () => {
  assert.equal(desiredFogLevel("minecraft:nether", peak), 0);
  assert.equal(desiredFogLevel("minecraft:the_end", peak), 0);
});

test("desiredFogLevel is 0 without a storm", () => {
  assert.equal(desiredFogLevel("minecraft:overworld", undefined), 0);
});

test("desiredFogLevel is 0 underground", () => {
  assert.equal(desiredFogLevel("minecraft:overworld", peak, true), 0);
});

test("desiredFogLevel follows the phase in the overworld", () => {
  assert.equal(desiredFogLevel("minecraft:overworld", peak), 6);
  assert.equal(desiredFogLevel("minecraft:overworld", phaseAt(0, P)), 0);
  assert.equal(desiredFogLevel("minecraft:overworld", phaseAt(900, P)), 2);
});

test("classifyShelter: open sky when nothing is above the head", () => {
  assert.deepEqual(classifyShelter(65.6, 63), { sheltered: false, underground: false });
  assert.deepEqual(classifyShelter(65.6, undefined), { sheltered: false, underground: false });
});

test("classifyShelter: a roof shelters but is not underground", () => {
  assert.deepEqual(classifyShelter(65.6, 68), { sheltered: true, underground: false });
});

test("classifyShelter: deep cover counts as underground", () => {
  assert.deepEqual(classifyShelter(30.6, 70), { sheltered: true, underground: true });
});

test("rainBurstCount scales with strength and quality and is 0 when calm", () => {
  assert.equal(rainBurstCount(0, 1), 0);
  assert.equal(rainBurstCount(1, 1), 28);
  assert.equal(rainBurstCount(1, 0.4), 11);
  assert.ok(rainBurstCount(0.5, 1) < rainBurstCount(1, 1));
});

test("rainMix: drizzle when it barely rains, downpour when it pours", () => {
  assert.deepEqual(rainMix(0, 1), { drizzle: 0, rain: 0 });
  const drizzle = rainMix(0.25, 1);
  assert.ok(drizzle.drizzle > 10 && drizzle.rain === 0, JSON.stringify(drizzle));
  const mid = rainMix(0.55, 1);
  assert.ok(mid.drizzle > 0 && mid.rain > 0, JSON.stringify(mid));
  assert.deepEqual(rainMix(1, 1), { drizzle: 0, rain: RAIN_PER_BURST });
  assert.ok(rainMix(1, 0.4).rain < rainMix(1, 1).rain);
});

test("wetness and puddles grow through the storm", () => {
  const durations: Record<Phase, number> = {
    nubes: P.cloudsTicks,
    llovizna: P.drizzleTicks,
    tormenta: P.stormTicks,
    alejandose: P.leavingTicks,
    terminada: 1,
  };
  const at = (phase: Phase, k: number) => phaseAt(phaseStart(phase, P) + Math.round(k * durations[phase]), P);
  assert.equal(wetness(at("nubes", 0.9)), 0);
  const drizzle = wetness(at("llovizna", 0.8));
  const early = wetness(at("tormenta", 0.1));
  const late = wetness(at("tormenta", 0.7));
  assert.ok(drizzle > 0 && drizzle < early, `drizzle ${drizzle} early ${early}`);
  assert.ok(early < late, `early ${early} late ${late}`);
  assert.equal(late, 1);
  assert.ok(wetness(at("alejandose", 0.5)) < 1);
  assert.equal(wetness(at("terminada", 0)), 0);
  assert.equal(puddlesPerSecond(0, 1), 0);
  assert.equal(puddlesPerSecond(0.1, 1), 0, "a few drops make no puddles");
  assert.ok(puddlesPerSecond(0.5, 1) > 0);
  assert.ok(puddlesPerSecond(1, 1) > puddlesPerSecond(0.5, 1));
  assert.ok(Math.abs(puddlesPerSecond(1, 2.4) - 2.4 * puddlesPerSecond(1, 1)) < 1e-9);
});

test("puddles sit on the ground, never on water, leaves or thin blocks", () => {
  assert.equal(puddleLift("minecraft:grass_block"), 1);
  assert.equal(puddleLift("minecraft:stone"), 1);
  // Bajo el pasto alto el charco queda en el suelo, no encima de la planta.
  assert.equal(puddleLift("minecraft:short_grass"), 0);
  assert.equal(puddleLift("minecraft:poppy"), 0);
  for (const id of ["minecraft:water", "minecraft:lava", "minecraft:oak_leaves", "minecraft:glass_pane", "minecraft:oak_fence", "minecraft:snow_layer", "minecraft:torch"]) {
    assert.equal(puddleLift(id), undefined, id);
  }
});

