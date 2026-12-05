import { test } from "node:test";
import assert from "node:assert/strict";
import {
  CAMERA_CLEARANCE,
  CORE_SHOT_RANGE,
  SHOT_RANGE,
  aboveTerrain,
  coreShot,
  orbitPoint,
  wantsShot,
  type Shot,
} from "../src/core/cinema.ts";

const viewer = { eye: { x: 0, y: 70.6, z: 0 }, look: { x: 0, y: 0, z: 1 } };
const dist = (a: { x: number; y: number; z: number }, b: { x: number; y: number; z: number }) => Math.hypot(a.x - b.x, a.y - b.y, a.z - b.z);

test("orbitPoint circles a center", () => {
  const c = { x: 10, y: 64, z: -5 };
  const p = orbitPoint(c, 8, 3, 90);
  assert.ok(Math.abs(Math.hypot(p.x - c.x, p.z - c.z) - 8) < 1e-9);
  assert.equal(p.y, 67);
  const q = orbitPoint(c, 8, 3, 0);
  assert.ok(Math.abs(q.x - 18) < 1e-9 && Math.abs(q.z + 5) < 1e-9);
});

function checkShot(shot: Shot): void {
  assert.ok(shot.keys.length >= 3);
  for (let i = 1; i < shot.keys.length; i++) assert.ok(shot.keys[i]!.at > shot.keys[i - 1]!.at);
  for (const k of shot.keys) assert.ok(k.ease > 0);
  const last = shot.keys[shot.keys.length - 1]!;
  assert.deepEqual(last.location, viewer.eye, "ends at the viewer's eyes");
  const f = last.facing;
  assert.ok(f.z > viewer.eye.z && Math.abs(f.x) < 1e-9, "looking where the viewer looked");
  assert.ok(shot.endAt >= last.at + Math.ceil(last.ease * 20));
  assert.ok(shot.endAt <= 20 * 8, "never longer than 8 s");
}

test("the core shot orbits the block during the charge", () => {
  const core = { x: 5.5, y: 64, z: 5.5 };
  const shot = coreShot(core, viewer);
  checkShot(shot);
  for (const k of shot.keys.slice(0, -1)) assert.ok(dist(k.location, core) < 20);
});

test("only creative players with the setting on and close enough get a shot", () => {
  assert.equal(wantsShot("Creative", 40, true), true);
  assert.equal(wantsShot("creative", SHOT_RANGE, true), true);
  assert.equal(wantsShot("Creative", SHOT_RANGE + 1, true), false);
  assert.equal(wantsShot("Creative", 10, false), false, "setting off");
  assert.equal(wantsShot("Survival", 10, true), false);
  assert.equal(wantsShot("Spectator", 10, true), false);
  assert.ok(CORE_SHOT_RANGE >= 8 && CORE_SHOT_RANGE < SHOT_RANGE);
});

test("the camera never sits inside the terrain", () => {
  const core = { x: 5.5, y: 64, z: 5.5 };
  const shot = coreShot(core, viewer);
  // Ladera que sube hacia el oeste; más allá de z = 60 no hay suelo cargado.
  const floor = (x: number, z: number): number | undefined => (z > 60 ? undefined : 72 - 0.6 * x);
  const lifted = aboveTerrain(shot, floor);
  assert.equal(lifted.keys.length, shot.keys.length);
  assert.equal(lifted.endAt, shot.endAt);
  const last = lifted.keys.length - 1;
  assert.deepEqual(lifted.keys[last], shot.keys[last], "the return to the player's eyes stays exact");
  shot.keys.slice(0, last).forEach((k, i) => {
    const l = lifted.keys[i]!;
    assert.equal(l.location.x, k.location.x);
    assert.equal(l.location.z, k.location.z);
    assert.deepEqual(l.facing, k.facing);
    const f = floor(k.location.x, k.location.z);
    assert.equal(l.location.y, f === undefined ? k.location.y : Math.max(k.location.y, f + CAMERA_CLEARANCE), `key ${i}`);
  });
  assert.ok(lifted.keys.some((k, i) => k.location.y > shot.keys[i]!.location.y), "the slope lifts some keys");
});
