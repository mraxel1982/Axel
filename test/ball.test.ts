import { test } from "node:test";
import assert from "node:assert/strict";
import { ballExpired, steerBall, type BallState } from "../src/core/ball.ts";
import { createRng } from "../src/core/random.ts";

const start = (): BallState => ({ pos: { x: 0, y: 70, z: 0 }, vel: { x: 0, y: 0, z: 0 }, age: 0, life: 300 });
const speed = (b: BallState) => Math.hypot(b.vel.x, b.vel.y, b.vel.z);

test("steerBall drifts toward the target", () => {
  const rng = createRng(3);
  const target = { x: 10, y: 70, z: 0 };
  let b = start();
  for (let i = 0; i < 40; i++) b = steerBall(b, target, rng);
  assert.ok(b.pos.x > 1, `x=${b.pos.x}`);
  assert.ok(Math.hypot(target.x - b.pos.x, target.z - b.pos.z) < 10);
});

test("steerBall never exceeds the max speed", () => {
  const rng = createRng(4);
  let b = start();
  for (let i = 0; i < 300; i++) {
    b = steerBall(b, { x: 500, y: 90, z: -500 }, rng);
    assert.ok(speed(b) <= 0.12 + 1e-9, `speed=${speed(b)}`);
  }
});

test("steerBall wanders without a target and ages one tick per step", () => {
  const rng = createRng(5);
  let b = start();
  for (let i = 0; i < 25; i++) b = steerBall(b, undefined, rng);
  assert.equal(b.age, 25);
  assert.ok(speed(b) <= 0.12 + 1e-9);
});

test("ballExpired after its lifetime", () => {
  assert.equal(ballExpired({ ...start(), age: 299 }), false);
  assert.equal(ballExpired({ ...start(), age: 300 }), true);
});
