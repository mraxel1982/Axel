import { test } from "node:test";
import assert from "node:assert/strict";
import {
  alongWind,
  cloudBaseY,
  cloudCluster,
  cloudClustersPerSecond,
  cloudCovers,
  cloudDriftSpeed,
  cloudLifeRange,
  cloudShade,
  curtainCount,
  deckSheetsPerSecond,
  deckY,
  MAX_EMITTER_DISTANCE,
  scudPerSecond,
  splitForEmitter,
  windSpeed,
} from "../src/core/clouds.ts";
import { createRng } from "../src/core/random.ts";
import { PROFILES } from "../src/core/intensity.ts";
import { phaseAt, phaseStart } from "../src/core/phases.ts";

const P = PROFILES.fuerte;
const at = (phase: Parameters<typeof phaseStart>[0], k: number) =>
  phaseAt(phaseStart(phase, P) + Math.round(k * (phase === "nubes" ? P.cloudsTicks : phase === "alejandose" ? P.leavingTicks : 100)), P);

test("alongWind is -1 upwind and +1 downwind", () => {
  // Viento hacia +x (ángulo 0): el lado de donde viene es -x.
  assert.equal(alongWind(-40, 0, 0, 40), -1);
  assert.equal(alongWind(40, 0, 0, 40), 1);
  assert.equal(alongWind(0, 25, 0, 40), 0);
  assert.equal(alongWind(-90, 0, 0, 40), -1, "clamped");
  assert.ok(Math.abs(alongWind(0, 40, Math.PI / 2, 40) - 1) < 1e-9);
});

test("arriving clouds cover the upwind side first", () => {
  const early = at("nubes", 0.2);
  assert.equal(cloudCovers(-0.9, early), true);
  assert.equal(cloudCovers(0.5, early), false);
  const late = at("nubes", 0.95);
  assert.equal(cloudCovers(0.8, late), true);
  assert.equal(cloudCovers(0.99, at("llovizna", 0.5)), true);
  assert.equal(cloudCovers(-0.99, at("tormenta", 0.5)), true);
});

test("leaving clouds clear from the upwind side", () => {
  const leaving = at("alejandose", 0.5);
  assert.equal(cloudCovers(-0.6, leaving), false);
  assert.equal(cloudCovers(0.6, leaving), true);
  assert.equal(cloudCovers(0.99, phaseAt(1e9, P)), false);
});

test("cloud shade goes from light gray to almost black", () => {
  assert.ok(Math.abs(cloudShade(0) - 0.82) < 1e-9);
  assert.ok(Math.abs(cloudShade(1) - 0.14) < 1e-9);
  assert.ok(cloudShade(0.5) < cloudShade(0.2));
});

test("cloud base sits well above the ground and below the build limit", () => {
  assert.equal(cloudBaseY(64, 319), 110);
  assert.equal(cloudBaseY(20, 319), 96);
  assert.equal(cloudBaseY(300, 319), 289);
});

test("cloud spawning scales with quality and the join boost, and stops at the end", () => {
  const mid = at("tormenta", 0.5);
  assert.ok(cloudClustersPerSecond(mid, 1, 1) > 0);
  assert.ok(cloudClustersPerSecond(mid, 1.6, 1) > cloudClustersPerSecond(mid, 1, 1));
  assert.equal(cloudClustersPerSecond(mid, 1, 5), cloudClustersPerSecond(mid, 1, 1) * 5);
  assert.equal(cloudClustersPerSecond(phaseAt(1e9, P), 1, 1), 0);
});

test("clouds live shorter while the storm leaves", () => {
  const [min, max] = cloudLifeRange(at("tormenta", 0.5));
  const [lmin, lmax] = cloudLifeRange(at("alejandose", 0.5));
  assert.ok(min >= 30 && max <= 60 && min < max);
  assert.ok(lmax < max && lmin < lmax);
});

test("splitForEmitter keeps the emitter in simulated chunks and the cloud where it belongs", () => {
  const near = splitForEmitter(20, -10);
  assert.deepEqual(near, { ex: 20, ez: -10, ox: 0, oz: 0 });
  const far = splitForEmitter(90, 0);
  assert.ok(Math.hypot(far.ex, far.ez) <= MAX_EMITTER_DISTANCE + 1e-9);
  assert.ok(Math.abs(far.ex + far.ox - 90) < 1e-9 && Math.abs(far.ez + far.oz) < 1e-9);
  const diag = splitForEmitter(-70, 70);
  assert.ok(Math.hypot(diag.ex, diag.ez) <= MAX_EMITTER_DISTANCE + 1e-9);
  assert.ok(Math.abs(diag.ex + diag.ox + 70) < 1e-9 && Math.abs(diag.ez + diag.oz - 70) < 1e-9);
});

test("cloud clusters get darker with the storm and stay within the spec sizes", () => {
  const rng = createRng(4);
  const light = cloudCluster(at("nubes", 0.2), rng);
  const dark = cloudCluster(at("tormenta", 0.5), rng);
  assert.ok(dark.shade < light.shade - 0.3, `${dark.shade} vs ${light.shade}`);
  for (let i = 0; i < 200; i++) {
    const c = cloudCluster(at("tormenta", 0.5), rng);
    assert.ok(c.size >= 7 && c.size <= 14, `size ${c.size}`);
    assert.ok(Number.isInteger(c.count) && c.count >= 4 && c.count <= 7);
    assert.ok(c.life >= 30 && c.life <= 58);
    assert.ok(c.shade >= 0 && c.shade <= 1);
  }
  assert.ok(cloudCluster(at("alejandose", 0.5), rng).life <= 32);
});

test("wind speed follows the profile and the phase; clouds drift faster with more wind", () => {
  const calm = windSpeed(PROFILES.debil, at("nubes", 0));
  const peak = windSpeed(PROFILES.extrema, phaseAt(phaseStart("tormenta", PROFILES.extrema) + 2000, PROFILES.extrema));
  assert.ok(calm > 0 && calm < 0.2, `${calm}`);
  assert.ok(Math.abs(peak - PROFILES.extrema.windScale) < 1e-9);
  assert.ok(cloudDriftSpeed(peak) > cloudDriftSpeed(calm));
});

test("rain curtains only show while it rains and scale with quality", () => {
  const rng = createRng(9);
  assert.equal(curtainCount(at("nubes", 0.9), 1, rng), 0);
  let total = 0;
  for (let i = 0; i < 50; i++) total += curtainCount(at("tormenta", 0.5), 1, rng);
  assert.ok(total > 50, `${total}`);
  let low = 0;
  for (let i = 0; i < 50; i++) low += curtainCount(at("tormenta", 0.5), 0.4, rng);
  assert.ok(low < total);
});

test("the deck sits above the clouds and below y 128", () => {
  assert.equal(deckY(100), 116);
  for (let base = 96; base <= 111; base++) {
    assert.ok(deckY(base) > base, `base ${base}`);
    assert.ok(deckY(base) < 128, `base ${base}`);
  }
  assert.equal(deckY(140), 127);
  assert.equal(deckY(260), 127);
});

test("deck and scud rates follow the phase", () => {
  assert.equal(deckSheetsPerSecond(at("terminada", 0), 1), 0);
  assert.ok(deckSheetsPerSecond(at("nubes", 0.1), 1) > 0);
  assert.ok(deckSheetsPerSecond(at("tormenta", 0.5), 1) > 0);
  assert.ok(deckSheetsPerSecond(at("alejandose", 0.5), 1) > 0);
  assert.ok(Math.abs(deckSheetsPerSecond(at("tormenta", 0.5), 2.4) - 2.4 * deckSheetsPerSecond(at("tormenta", 0.5), 1)) < 1e-9);
  // Los jirones van bajo la tormenta: no antes de la llovizna.
  assert.equal(scudPerSecond(at("nubes", 0.9), 1), 0);
  assert.equal(scudPerSecond(at("terminada", 0), 1), 0);
  const drizzle = scudPerSecond(at("llovizna", 0.5), 1);
  const storm = scudPerSecond(at("tormenta", 0.5), 1);
  assert.ok(drizzle > 0, `drizzle ${drizzle}`);
  assert.ok(storm > drizzle, `storm ${storm} drizzle ${drizzle}`);
  assert.ok(scudPerSecond(at("tormenta", 0.5), 2) > storm);
});

