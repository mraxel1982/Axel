import { test } from "node:test";
import assert from "node:assert/strict";
import { alongWind, cloudBaseY, cloudClustersPerSecond, cloudCovers, cloudLifeRange, cloudShade } from "../src/core/clouds.ts";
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
