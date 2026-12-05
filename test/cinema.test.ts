import { test } from "node:test";
import assert from "node:assert/strict";
import {
  CAMERA_CLEARANCE,
  CORE_SHOT_RANGE,
  SHOT_RANGE,
  aboveTerrain,
  coreShot,
  orbitPoint,
  outbreakShot,
  tornadoShot,
  wantsShot,
  type Shot,
  type ShotKey,
} from "../src/core/cinema.ts";
import { createRng } from "../src/core/random.ts";
import { DESCEND_TICKS, planWave } from "../src/core/tornado.ts";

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

test("the tornado shot frames the funnel from a distance and comes back", () => {
  const tornado = { x: 40, y: 64, z: 20 };
  const shot = tornadoShot(tornado, viewer);
  checkShot(shot);
  const first = shot.keys[0]!;
  const d = Math.hypot(first.location.x - tornado.x, first.location.z - tornado.z);
  assert.ok(d >= 20 && d <= 40, `distance ${d}`);
  assert.ok(first.facing.y > tornado.y + 5, "looking up the funnel");
});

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

const flat = (a: { x: number; z: number }, b: { x: number; z: number }) => Math.hypot(a.x - b.x, a.z - b.z);
/** Cortes a los tornados (la toma aérea final también es un corte, pero va alta). */
const cutsOf = (shot: Shot): ShotKey[] => shot.keys.filter((k) => k.ease === 0 && !k.impact && k.location.y < viewer.eye.y + 30);
const impactsOf = (shot: Shot): number[] => shot.keys.filter((k) => k.impact).map((k) => k.at);

test("the outbreak shot cuts to each touchdown", () => {
  const drops = [
    { touchAt: 30, target: { x: 40, y: 64, z: 10 } },
    { touchAt: 70, target: { x: -30, y: 65, z: 35 } },
    { touchAt: 110, target: { x: 10, y: 63, z: -45 } },
  ];
  const shot = outbreakShot(drops, viewer);
  const cuts = cutsOf(shot);
  assert.deepEqual(cuts.map((c) => c.at), [0, 52, 92]);
  cuts.forEach((c, i) => {
    const t = drops[i]!.target;
    const d = flat(c.location, t);
    assert.ok(d >= 26 && d <= 36, `cut ${i} distance ${d}`);
    assert.ok(Math.abs(c.location.y - (t.y + 4)) < 1e-9, `cut ${i} height`);
    assert.ok(c.facing.y > t.y + 5, "looks up the funnel");
    assert.ok(flat(c.location, viewer.eye) < flat(t, viewer.eye), "on the viewer's side");
    // Después del corte la cámara se acerca despacio.
    const push = shot.keys.find((k) => k.at > c.at && !k.impact)!;
    assert.ok(push.ease > 0);
    assert.ok(flat(push.location, t) < d && flat(push.location, t) >= 26, `push ${flat(push.location, t)}`);
  });
  assert.deepEqual(impactsOf(shot), [30, 70, 110]);
});

test("a cut keeps the camera clear of the other tornadoes in the wave", () => {
  const a = { x: 40, y: 64, z: 0 };
  // Justo donde iría la cámara del primer corte si no hubiera nada en medio.
  const usual = orbitPoint(a, 34, 4, 180 + 28);
  const b = { x: usual.x, y: 64, z: usual.z };
  const shot = outbreakShot([{ touchAt: 30, target: a }, { touchAt: 90, target: b }], viewer);
  const flat = (p: { x: number; z: number }, q: { x: number; z: number }) => Math.hypot(p.x - q.x, p.z - q.z);
  const [cut, push] = shot.keys;
  assert.ok(flat(cut!.location, b) >= 14, `cut camera ${flat(cut!.location, b).toFixed(1)} blocks from the other tornado`);
  assert.ok(flat(push!.location, b) >= 14, `push camera ${flat(push!.location, b).toFixed(1)} blocks from the other tornado`);
  assert.ok(Math.abs(flat(cut!.location, a) - 34) < 1e-9, "same distance from its own tornado");
});

test("the camera never sits inside the terrain", () => {
  const drops = [
    { touchAt: 30, target: { x: 40, y: 64, z: 10 } },
    { touchAt: 90, target: { x: -35, y: 64, z: 30 } },
  ];
  const shot = outbreakShot(drops, viewer);
  // Ladera que sube hacia el oeste; más allá de z = 60 no hay suelo cargado.
  const floor = (x: number, z: number): number | undefined => (z > 60 ? undefined : 66 - 0.3 * x);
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

test("close touchdowns share a cut", () => {
  const drops = [
    { touchAt: 30, target: { x: 40, y: 64, z: 10 } },
    { touchAt: 45, target: { x: -30, y: 64, z: 35 } },
    { touchAt: 90, target: { x: 10, y: 64, z: -45 } },
  ];
  const shot = outbreakShot(drops, viewer);
  assert.deepEqual(cutsOf(shot).map((c) => c.at), [0, 72]);
  assert.deepEqual(impactsOf(shot), [30, 90]);
});

test("at most five cuts", () => {
  const drops = Array.from({ length: 8 }, (_, i) => ({
    touchAt: 30 + i * 30,
    target: { x: 40 * Math.cos(i), y: 64, z: 40 * Math.sin(i) },
  }));
  const shot = outbreakShot(drops, viewer);
  assert.equal(cutsOf(shot).length, 5);
  assert.equal(impactsOf(shot).length, 5);
});

test("the outbreak shot always ends back at the viewer within 16 s", () => {
  for (let seed = 1; seed < 80; seed++) {
    const rng = createRng(seed);
    const plan = planWave({ x: 0, z: 0 }, 1 + (seed % 5), seed * 0.4, rng);
    const drops = plan.map((d) => ({ touchAt: d.delay + DESCEND_TICKS, target: { x: d.point.x, y: 64, z: d.point.z } }));
    const shot = outbreakShot(drops, viewer);
    for (let i = 1; i < shot.keys.length; i++) assert.ok(shot.keys[i]!.at > shot.keys[i - 1]!.at, `seed ${seed}: keys out of order`);
    const last = shot.keys[shot.keys.length - 1]!;
    assert.deepEqual(last.location, viewer.eye);
    assert.ok(last.ease > 0);
    assert.ok(shot.endAt <= 320, `seed ${seed}: ends at ${shot.endAt}`);
    // Antes de regresar, una toma alta (40 arriba del jugador) que mira el centro de los tornados.
    const aerial = shot.keys[shot.keys.length - 2]!;
    assert.ok(aerial.location.y >= viewer.eye.y + 35, `aerial at ${aerial.location.y}`);
    assert.ok(last.at - aerial.at >= 40, "the aerial view holds");
  }
});


test("the push-in lands on the touchdown, then the camera jolts for four ticks and drifts", () => {
  const drops = [
    { touchAt: 30, target: { x: 40, y: 64, z: 10 } },
    { touchAt: 70, target: { x: -30, y: 65, z: 35 } },
  ];
  const shot = outbreakShot(drops, viewer);
  const cuts = cutsOf(shot);
  shot.keys.forEach((k, i) => {
    if (!k.impact) return;
    const push = shot.keys[i - 1]!;
    assert.ok(Math.abs(push.at + push.ease * 20 - k.at) < 1e-9, "the push ends at the touchdown");
    const jolts = shot.keys.slice(i + 1, i + 5);
    assert.equal(jolts.length, 4);
    jolts.forEach((j, n) => {
      assert.equal(j.at, k.at + 1 + n);
      assert.ok(j.ease > 0 && j.ease <= 0.05 + 1e-9, `jolt ease ${j.ease}`);
      assert.ok(dist(j.location, push.location) <= 1.2, `jolt moves ${dist(j.location, push.location)}`);
    });
    // Cada sacudida es más chica que la anterior.
    for (let n = 1; n < jolts.length; n++)
      assert.ok(dist(jolts[n]!.location, push.location) < dist(jolts[n - 1]!.location, push.location));
    const drift = shot.keys[i + 5]!;
    assert.ok(drift.ease > 0 && !drift.impact);
    const next = shot.keys[i + 6]!;
    assert.ok(Math.abs(drift.at + drift.ease * 20 - next.at) < 1e-9, "the drift lasts until the next cut");
  });
  assert.equal(cuts.length, 2);
});
