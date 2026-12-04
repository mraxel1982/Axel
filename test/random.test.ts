import { test } from "node:test";
import assert from "node:assert/strict";
import { chance, createRng, int, pick, range, weighted } from "../src/core/random.ts";

test("createRng is deterministic for the same seed", () => {
  const a = createRng(42);
  const b = createRng(42);
  const seqA = Array.from({ length: 5 }, () => a.next());
  const seqB = Array.from({ length: 5 }, () => b.next());
  assert.deepEqual(seqA, seqB);
});

test("createRng yields values in [0, 1)", () => {
  const rng = createRng(7);
  for (let i = 0; i < 1000; i++) {
    const v = rng.next();
    assert.ok(v >= 0 && v < 1, `value out of range: ${v}`);
  }
});

test("range stays within [min, max)", () => {
  const rng = createRng(3);
  for (let i = 0; i < 500; i++) {
    const v = range(rng, 5, 10);
    assert.ok(v >= 5 && v < 10);
  }
});

test("int covers every value of the inclusive range", () => {
  const rng = createRng(11);
  const seen = new Set<number>();
  for (let i = 0; i < 300; i++) {
    const v = int(rng, 1, 3);
    assert.ok(v === 1 || v === 2 || v === 3);
    seen.add(v);
  }
  assert.equal(seen.size, 3);
});

test("chance honours 0 and 1", () => {
  const rng = createRng(5);
  for (let i = 0; i < 100; i++) {
    assert.equal(chance(rng, 0), false);
    assert.equal(chance(rng, 1), true);
  }
});

test("pick returns an element of the array", () => {
  const rng = createRng(9);
  const items = ["a", "b", "c"] as const;
  for (let i = 0; i < 50; i++) assert.ok(items.includes(pick(rng, items)));
});

test("weighted never returns a zero-weight key", () => {
  const rng = createRng(13);
  for (let i = 0; i < 100; i++) assert.equal(weighted(rng, { a: 0, b: 1 }), "b");
});
