import { test } from "node:test";
import assert from "node:assert/strict";
import { createRng } from "../src/core/random.ts";
import { DAY_TICKS, isDue, nextNaturalStormTime, pickNaturalIntensity } from "../src/core/scheduler.ts";

test("frecuente schedules between 1 and 2.5 days ahead", () => {
  for (let seed = 0; seed < 200; seed++) {
    const t = nextNaturalStormTime(1000, "frecuente", createRng(seed));
    assert.ok(t >= 1000 + 1 * DAY_TICKS && t <= 1000 + 2.5 * DAY_TICKS, `t=${t}`);
  }
});

test("rara schedules between 5 and 9 days ahead", () => {
  for (let seed = 0; seed < 200; seed++) {
    const t = nextNaturalStormTime(0, "rara", createRng(seed));
    assert.ok(t >= 5 * DAY_TICKS && t <= 9 * DAY_TICKS, `t=${t}`);
  }
});

test("scheduled times are whole ticks", () => {
  assert.ok(Number.isInteger(nextNaturalStormTime(123, "normal", createRng(1))));
});

test("natural intensity follows 55/33/12 weights", () => {
  const rng = createRng(99);
  const counts = { debil: 0, fuerte: 0, extrema: 0 };
  const n = 20000;
  for (let i = 0; i < n; i++) counts[pickNaturalIntensity(rng)]++;
  assert.ok(Math.abs(counts.debil / n - 0.55) < 0.02);
  assert.ok(Math.abs(counts.fuerte / n - 0.33) < 0.02);
  assert.ok(Math.abs(counts.extrema / n - 0.12) < 0.02);
});

test("isDue compares against the scheduled tick", () => {
  assert.equal(isDue(100, undefined), false);
  assert.equal(isDue(99, 100), false);
  assert.equal(isDue(100, 100), true);
  assert.equal(isDue(500, 100), true);
});
