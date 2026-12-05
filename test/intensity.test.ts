import { test } from "node:test";
import assert from "node:assert/strict";
import { PROFILES, isIntensity } from "../src/core/intensity.ts";
import { STRIKE_DAMAGE, STRIKE_RADIUS } from "../src/core/targeting.ts";

test("profiles carry the spec durations", () => {
  for (const p of Object.values(PROFILES)) {
    assert.equal(p.cloudsTicks, 1800);
    assert.equal(p.drizzleTicks, 1200);
    assert.equal(p.leavingTicks, 1200);
  }
  assert.equal(PROFILES.debil.stormTicks, 2400);
  assert.equal(PROFILES.fuerte.stormTicks, 3600);
  assert.equal(PROFILES.extrema.stormTicks, 4800);
  assert.deepEqual(PROFILES.extrema.strikeInterval, [10, 30]);
  assert.equal(PROFILES.extrema.maxBalls, 3);
});

test("only strong and extreme storms bring hail and tornadoes", () => {
  assert.equal(PROFILES.debil.tornadoWaves.length, 0);
  assert.equal(PROFILES.debil.hail.length, 0);
  assert.equal(PROFILES.fuerte.tornadoWaves.length, 2);
  assert.equal(PROFILES.extrema.tornadoWaves.length, 3);
  assert.equal(PROFILES.extrema.hail.length, 2);
  assert.ok(PROFILES.debil.windScale < PROFILES.fuerte.windScale && PROFILES.fuerte.windScale < PROFILES.extrema.windScale);
  assert.equal(PROFILES.extrema.maxDarkness, 1);
});

test("stronger storms strike more often", () => {
  assert.ok(PROFILES.fuerte.strikeInterval[1] < PROFILES.debil.strikeInterval[1]);
  assert.ok(PROFILES.extrema.strikeInterval[1] < PROFILES.fuerte.strikeInterval[1]);
});

test("profiles carry fury and gust push", () => {
  assert.deepEqual(
    [PROFILES.debil.furyMax, PROFILES.fuerte.furyMax, PROFILES.extrema.furyMax],
    [0, 0.6, 1],
  );
  assert.deepEqual(
    [PROFILES.debil.gustPush, PROFILES.fuerte.gustPush, PROFILES.extrema.gustPush],
    [0, 0.35, 0.5],
  );
});

test("mortal direct hit chances", () => {
  assert.deepEqual(
    [PROFILES.debil.directHitChance, PROFILES.fuerte.directHitChance, PROFILES.extrema.directHitChance],
    [0.06, 0.13, 0.22],
  );
  assert.equal(STRIKE_DAMAGE, 7);
  assert.equal(STRIKE_RADIUS, 3);
  assert.deepEqual(
    [PROFILES.debil.giantChance, PROFILES.fuerte.giantChance, PROFILES.extrema.giantChance],
    [0, 0.03, 0.06],
  );
});

test("extreme storms strike more often and closer", () => {
  assert.deepEqual(PROFILES.extrema.strikeInterval, [10, 30]);
  assert.deepEqual(PROFILES.extrema.strikeRadius, [4, 36]);
  assert.deepEqual(PROFILES.debil.spiderInterval, [500, 900]);
  assert.deepEqual(PROFILES.fuerte.spiderInterval, [160, 400]);
  assert.deepEqual(PROFILES.extrema.spiderInterval, [80, 240]);
});

test("isIntensity accepts only known ids", () => {
  assert.equal(isIntensity("fuerte"), true);
  assert.equal(isIntensity("x"), false);
  assert.equal(isIntensity(3), false);
  assert.equal(isIntensity(undefined), false);
});

test("tornadoes chase the nearest exposed player in strong and extreme storms", () => {
  assert.equal(PROFILES.debil.tornadoChase, 0);
  assert.equal(PROFILES.fuerte.tornadoChase, 0.5);
  assert.equal(PROFILES.extrema.tornadoChase, 0.7);
});
