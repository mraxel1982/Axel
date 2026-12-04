import { test } from "node:test";
import assert from "node:assert/strict";
import { PROFILES, isIntensity } from "../src/core/intensity.ts";

test("profiles carry the spec durations", () => {
  assert.equal(PROFILES.debil.warningTicks, 600);
  assert.equal(PROFILES.debil.peakTicks, 2400);
  assert.equal(PROFILES.fuerte.peakTicks, 3600);
  assert.equal(PROFILES.extrema.peakTicks, 4800);
  assert.equal(PROFILES.extrema.fadeTicks, 700);
  assert.deepEqual(PROFILES.extrema.strikeInterval, [12, 36]);
  assert.equal(PROFILES.extrema.maxBalls, 3);
});

test("stronger storms strike more often", () => {
  assert.ok(PROFILES.fuerte.strikeInterval[1] < PROFILES.debil.strikeInterval[1]);
  assert.ok(PROFILES.extrema.strikeInterval[1] < PROFILES.fuerte.strikeInterval[1]);
});

test("isIntensity accepts only known ids", () => {
  assert.equal(isIntensity("fuerte"), true);
  assert.equal(isIntensity("x"), false);
  assert.equal(isIntensity(3), false);
  assert.equal(isIntensity(undefined), false);
});
