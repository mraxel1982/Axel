import { test } from "node:test";
import assert from "node:assert/strict";
import { generateBolt, type BoltSegment, segmentParticle } from "../src/core/bolt.ts";
import { createRng } from "../src/core/random.ts";

const start = { x: 10, y: 120, z: -4 };
const end = { x: 14, y: 64, z: 2 };
const main = (segs: BoltSegment[]) => segs.filter((s) => !s.branch);
const same = (a: { x: number; y: number; z: number }, b: { x: number; y: number; z: number }) =>
  Math.abs(a.x - b.x) < 1e-9 && Math.abs(a.y - b.y) < 1e-9 && Math.abs(a.z - b.z) < 1e-9;

test("main channel starts at start and ends at end", () => {
  const segs = main(generateBolt(start, end, createRng(1)));
  assert.ok(segs.length > 0);
  assert.ok(same(segs[0]!.a, start));
  assert.ok(same(segs[segs.length - 1]!.b, end));
});

test("main channel is continuous", () => {
  const segs = main(generateBolt(start, end, createRng(2)));
  for (let i = 1; i < segs.length; i++) assert.ok(same(segs[i - 1]!.b, segs[i]!.a), `gap at ${i}`);
});

test("main channel has 2^generations segments", () => {
  const segs = main(generateBolt(start, end, createRng(3), { generations: 4 }));
  assert.equal(segs.length, 16);
});

test("never exceeds 120 segments and all coordinates are finite", () => {
  for (let seed = 0; seed < 30; seed++) {
    const segs = generateBolt(start, end, createRng(seed), { generations: 6, branchChance: 1 });
    assert.ok(segs.length <= 120, `seed ${seed}: ${segs.length}`);
    for (const s of segs) for (const v of [s.a.x, s.a.y, s.a.z, s.b.x, s.b.y, s.b.z, s.width]) assert.ok(Number.isFinite(v));
  }
});

test("branchChance 0 produces no branches", () => {
  const segs = generateBolt(start, end, createRng(4), { branchChance: 0 });
  assert.equal(segs.filter((s) => s.branch).length, 0);
});

test("branches are thinner than the main channel", () => {
  const segs = generateBolt(start, end, createRng(5), { branchChance: 1 });
  const branches = segs.filter((s) => s.branch);
  assert.ok(branches.length > 0);
  for (const b of branches) assert.ok(b.width < 1);
  for (const m of main(segs)) assert.equal(m.width, 1);
});

test("same seed gives the same bolt, different seed a different one", () => {
  assert.deepEqual(generateBolt(start, end, createRng(6)), generateBolt(start, end, createRng(6)));
  assert.notDeepEqual(generateBolt(start, end, createRng(6)), generateBolt(start, end, createRng(7)));
});

test("segmentParticle centers the particle and uses half the length", () => {
  const p = segmentParticle({ a: { x: 0, y: 0, z: 0 }, b: { x: 0, y: 4, z: 0 }, width: 1, branch: false });
  assert.deepEqual(p.center, { x: 0, y: 2, z: 0 });
  assert.deepEqual(p.dir, { x: 0, y: 1, z: 0 });
  assert.equal(p.halfLength, 2);
});

test("segmentParticle handles a zero-length segment", () => {
  const p = segmentParticle({ a: { x: 1, y: 1, z: 1 }, b: { x: 1, y: 1, z: 1 }, width: 1, branch: false });
  assert.equal(p.halfLength, 0);
  assert.deepEqual(p.dir, { x: 0, y: -1, z: 0 });
});
