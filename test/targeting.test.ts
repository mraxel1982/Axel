import { test } from "node:test";
import assert from "node:assert/strict";
import { createRng } from "../src/core/random.ts";
import {
  pickTallest,
  randomPointInRing,
  shouldStrikePlayer,
  strikeFeedback,
  thunderDelayTicks,
  thunderVolume,
} from "../src/core/targeting.ts";

test("pickTallest returns undefined for no samples", () => {
  assert.equal(pickTallest([], createRng(1)), undefined);
});

test("pickTallest picks the highest column", () => {
  const samples = [
    { x: 0, y: 64, z: 0 },
    { x: 1, y: 80, z: 1 },
    { x: 2, y: 70, z: 2 },
  ];
  assert.deepEqual(pickTallest(samples, createRng(1)), { x: 1, y: 80, z: 1 });
});

test("pickTallest breaks ties among the highest only", () => {
  const samples = [
    { x: 0, y: 90, z: 0 },
    { x: 1, y: 90, z: 1 },
    { x: 2, y: 10, z: 2 },
  ];
  const rng = createRng(2);
  for (let i = 0; i < 30; i++) assert.equal(pickTallest(samples, rng)!.y, 90);
});

test("thunder travels at the speed of sound (17.15 blocks per tick)", () => {
  assert.equal(thunderDelayTicks(343), 20);
  assert.equal(thunderDelayTicks(0), 0);
  assert.equal(thunderDelayTicks(-5), 0);
  assert.equal(thunderDelayTicks(100000), 200);
});

test("thunder volume fades with distance but never below 0.12", () => {
  assert.equal(thunderVolume(0), 1);
  assert.equal(thunderVolume(48), 0.5);
  let prev = 2;
  for (let d = 0; d <= 2000; d += 25) {
    const v = thunderVolume(d);
    assert.ok(v <= prev && v >= 0.12);
    prev = v;
  }
});

test("strike feedback by distance", () => {
  // Solo un rayo cercano sacude la cámara, y poquito (en la Extrema caen casi seguido).
  assert.deepEqual(strikeFeedback(5), { flash: true, shake: 0.3, crack: true });
  assert.deepEqual(strikeFeedback(14), { flash: true, shake: 0.12, crack: true });
  assert.deepEqual(strikeFeedback(30), { flash: false, shake: 0, crack: true });
  assert.deepEqual(strikeFeedback(80), { flash: false, shake: 0, crack: false });
});

test("randomPointInRing stays inside the ring", () => {
  const rng = createRng(3);
  for (let i = 0; i < 200; i++) {
    const p = randomPointInRing({ x: 100, z: -50 }, 10, 20, rng);
    const d = Math.hypot(p.x - 100, p.z + 50);
    assert.ok(d >= 10 - 1e-9 && d <= 20 + 1e-9, `distance ${d}`);
  }
});

test("shouldStrikePlayer requires exposure, vulnerability and a finished cooldown", () => {
  const rng = createRng(4);
  const base = { exposed: true, vulnerable: true, lastHitTick: undefined };
  assert.equal(shouldStrikePlayer(base, 1000, 1, rng), true);
  assert.equal(shouldStrikePlayer({ ...base, exposed: false }, 1000, 1, rng), false);
  assert.equal(shouldStrikePlayer({ ...base, vulnerable: false }, 1000, 1, rng), false);
  assert.equal(shouldStrikePlayer({ ...base, lastHitTick: 900 }, 1000, 1, rng), false);
  assert.equal(shouldStrikePlayer({ ...base, lastHitTick: 300 }, 1000, 1, rng), true);
  assert.equal(shouldStrikePlayer(base, 1000, 0, rng), false);
});
