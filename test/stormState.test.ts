import { test } from "node:test";
import assert from "node:assert/strict";
import { PROFILES } from "../src/core/intensity.ts";
import { phaseAt, phaseStart, totalTicks } from "../src/core/phases.ts";
import { createRng } from "../src/core/random.ts";
import { isStormPlan } from "../src/core/stormPlan.ts";
import { parseStormState, serializeStormState, type StormState } from "../src/core/stormState.ts";

const plan = { tornadoes: [{ at: 0.5, count: 2 }], hail: [{ start: 0.3, end: 0.4 }] };
const v2 = (extra: Record<string, unknown> = {}) =>
  JSON.stringify({ v: 2, intensity: "fuerte", elapsed: 120, source: "natural", plan, wavesFired: 0, ...extra });

test("parses a valid v2 state", () => {
  assert.deepEqual(parseStormState(v2(), createRng(1)), {
    intensity: "fuerte",
    elapsed: 120,
    source: "natural",
    plan,
    wavesFired: 0,
  });
});

test("rejects garbage", () => {
  const rng = createRng(1);
  assert.equal(parseStormState(undefined, rng), undefined);
  assert.equal(parseStormState("not json", rng), undefined);
  assert.equal(parseStormState(v2({ intensity: "x" }), rng), undefined);
  assert.equal(parseStormState(v2({ elapsed: -1 }), rng), undefined);
  assert.equal(parseStormState(v2({ elapsed: "5" }), rng), undefined);
  assert.equal(parseStormState(v2({ source: "otro" }), rng), undefined);
  assert.equal(parseStormState(v2({ plan: { tornadoes: [{ at: 3, count: 1 }], hail: [] } }), rng), undefined);
  assert.equal(parseStormState(v2({ wavesFired: -1 }), rng), undefined);
  assert.equal(parseStormState(v2({ wavesFired: 2 }), rng), undefined);
  assert.equal(parseStormState(v2({ v: 3 }), rng), undefined);
});

test("elapsed is floored to whole ticks", () => {
  assert.equal(parseStormState(v2({ elapsed: 10.7 }), createRng(1))!.elapsed, 10);
});

test("round-trip", () => {
  const s: StormState = { intensity: "extrema", elapsed: 999, source: "bloque", plan, wavesFired: 1 };
  assert.deepEqual(parseStormState(serializeStormState(s), createRng(1)), s);
  assert.equal(JSON.parse(serializeStormState(s)).v, 2);
});

const v1 = (intensity: string, elapsed: number) => JSON.stringify({ intensity, elapsed, source: "menu" });

test("a v1 storm in its warning resumes while the clouds arrive", () => {
  const s = parseStormState(v1("fuerte", 300), createRng(2))!;
  assert.equal(s.elapsed, 900);
  assert.equal(phaseAt(s.elapsed, PROFILES.fuerte).phase, "nubes");
  assert.equal(s.source, "menu");
  assert.ok(isStormPlan(s.plan));
  assert.equal(s.wavesFired, 0);
});

test("a v1 storm at its peak keeps its progress and skips waves already past", () => {
  for (let seed = 1; seed < 30; seed++) {
    const s = parseStormState(v1("fuerte", 600 + 1800), createRng(seed))!;
    const P = PROFILES.fuerte;
    assert.equal(s.elapsed, phaseStart("tormenta", P) + 1800);
    assert.equal(phaseAt(s.elapsed, P).phaseProgress, 0.5);
    assert.equal(s.wavesFired, s.plan.tornadoes.filter((w) => w.at < 0.5).length);
  }
});

test("a v1 storm fading out resumes while it leaves, or ends if it was over", () => {
  const P = PROFILES.fuerte;
  const s = parseStormState(v1("fuerte", 600 + 3600 + 300), createRng(3))!;
  assert.equal(s.elapsed, phaseStart("alejandose", P) + 600);
  assert.equal(s.wavesFired, s.plan.tornadoes.length);
  const done = parseStormState(v1("extrema", 600 + 4800 + 700), createRng(3))!;
  assert.equal(done.elapsed, totalTicks(PROFILES.extrema));
});
