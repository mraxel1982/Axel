import { test } from "node:test";
import assert from "node:assert/strict";
import { PROFILES } from "../src/core/intensity.ts";
import { phaseAt } from "../src/core/phases.ts";
import { classifyShelter, desiredFogLevel, RAIN_PER_BURST, rainBurstCount, rainMix } from "../src/core/environment.ts";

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
