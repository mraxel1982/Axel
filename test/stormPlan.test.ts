import { test } from "node:test";
import assert from "node:assert/strict";
import { PROFILES } from "../src/core/intensity.ts";
import { phaseAt, phaseStart } from "../src/core/phases.ts";
import { createRng } from "../src/core/random.ts";
import { CALM_TICKS, calmInfo, dueWave, hailStrength, isStormPlan, planStorm, type StormPlan } from "../src/core/stormPlan.ts";

test("a weak storm has no hail and no tornadoes", () => {
  const plan = planStorm(PROFILES.debil, createRng(1));
  assert.deepEqual(plan, { tornadoes: [], hail: [] });
});

test("a strong storm plans one hail episode and one wave of 1-2 tornadoes", () => {
  for (let seed = 1; seed < 60; seed++) {
    const plan = planStorm(PROFILES.fuerte, createRng(seed));
    assert.equal(plan.hail.length, 1);
    assert.equal(plan.tornadoes.length, 1);
    const w = plan.tornadoes[0]!;
    assert.ok(w.at >= 0.45 && w.at <= 0.75, `at ${w.at}`);
    assert.ok(w.count >= 1 && w.count <= 2);
    const h = plan.hail[0]!;
    assert.ok(h.start >= 0.25 && h.start <= 0.4);
    const seconds = ((h.end - h.start) * PROFILES.fuerte.stormTicks) / 20;
    assert.ok(seconds >= 29.9 && seconds <= 45.1, `seconds ${seconds}`);
  }
});

test("an extreme storm plans two hail episodes and 3-5 tornadoes in two waves", () => {
  for (let seed = 1; seed < 60; seed++) {
    const plan = planStorm(PROFILES.extrema, createRng(seed));
    assert.equal(plan.hail.length, 2);
    assert.equal(plan.tornadoes.length, 2);
    const total = plan.tornadoes.reduce((n, w) => n + w.count, 0);
    assert.ok(total >= 3 && total <= 5, `total ${total}`);
    assert.ok(plan.tornadoes[0]!.at < plan.tornadoes[1]!.at);
    for (const h of plan.hail) assert.ok(h.end <= 0.98 && h.start < h.end);
  }
});

test("isStormPlan validates stored plans", () => {
  assert.equal(isStormPlan(planStorm(PROFILES.extrema, createRng(5))), true);
  assert.equal(isStormPlan({ tornadoes: [], hail: [] }), true);
  assert.equal(isStormPlan({ tornadoes: [{ at: 2, count: 1 }], hail: [] }), false);
  assert.equal(isStormPlan({ tornadoes: [{ at: 0.5, count: 0 }], hail: [] }), false);
  assert.equal(isStormPlan({ tornadoes: [], hail: [{ start: 0.5, end: 0.4 }] }), false);
  assert.equal(isStormPlan({ tornadoes: "x", hail: [] }), false);
  assert.equal(isStormPlan(null), false);
});

const P = PROFILES.fuerte;
const plan: StormPlan = { tornadoes: [{ at: 0.5, count: 2 }, { at: 0.7, count: 1 }], hail: [{ start: 0.3, end: 0.4 }] };
const stormAt = (progress: number) => phaseAt(phaseStart("tormenta", P) + Math.round(progress * P.stormTicks), P);

test("hail strength is 0 outside its episode and ramps in and out over 5 s", () => {
  assert.equal(hailStrength(plan, stormAt(0.2), P.stormTicks), 0);
  assert.equal(hailStrength(plan, stormAt(0.45), P.stormTicks), 0);
  assert.equal(hailStrength(plan, stormAt(0.35), P.stormTicks), 1);
  const edge = hailStrength(plan, stormAt(0.3 + 50 / P.stormTicks), P.stormTicks);
  assert.ok(edge > 0.4 && edge < 0.6, `edge ${edge}`);
  assert.equal(hailStrength(plan, phaseAt(100, P), P.stormTicks), 0);
});

test("dueWave fires each wave once, in order, only during the storm phase", () => {
  assert.equal(dueWave(plan, stormAt(0.4), 0), undefined);
  assert.equal(dueWave(plan, stormAt(0.5), 0), 0);
  assert.equal(dueWave(plan, stormAt(0.6), 1), undefined);
  assert.equal(dueWave(plan, stormAt(0.75), 1), 1);
  assert.equal(dueWave(plan, stormAt(0.9), 2), undefined);
  assert.equal(dueWave(plan, phaseAt(0, P), 0), undefined);
});

test("the tense calm before the tornadoes lasts 6 s and quiets the rain and wind", () => {
  assert.equal(CALM_TICKS, 120);
  const X = PROFILES.extrema;
  const info = phaseAt(phaseStart("tormenta", X) + 2000, X);
  const calm = calmInfo(info);
  assert.ok(calm.rain < info.rain * 0.5 && calm.rain > 0, `rain ${calm.rain}`);
  assert.ok(calm.wind < info.wind * 0.6 && calm.wind > 0, `wind ${calm.wind}`);
  assert.equal(calm.phase, info.phase);
  assert.equal(calm.darkness, info.darkness, "the sky stays dark");
  assert.equal(calm.strength, info.strength);
});
