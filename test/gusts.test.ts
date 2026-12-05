import { test } from "node:test";
import assert from "node:assert/strict";
import { furyLevel, gustLevel, gustPush, nextGust } from "../src/core/gusts.ts";
import { PROFILES } from "../src/core/intensity.ts";
import type { PhaseInfo } from "../src/core/phases.ts";
import { createRng } from "../src/core/random.ts";

function storm(strength: number, phase: PhaseInfo["phase"] = "tormenta"): PhaseInfo {
  return { phase, phaseProgress: 0.5, totalProgress: 0.5, strength, darkness: 1, cover: 1, rain: 1, wind: 1 };
}

test("gusts come every 6–14 s and last 2–4 s", () => {
  const rng = createRng(7);
  let minGap = Infinity;
  let maxGap = -Infinity;
  for (let i = 0; i < 400; i++) {
    const now = i * 37;
    const g = nextGust(now, rng);
    const gap = g.start - now;
    const len = g.end - g.start;
    assert.ok(gap >= 120 && gap <= 280, `gap ${gap}`);
    assert.ok(len >= 40 && len <= 80, `len ${len}`);
    minGap = Math.min(minGap, gap);
    maxGap = Math.max(maxGap, gap);
  }
  // No siempre a la misma distancia.
  assert.ok(maxGap - minGap > 100, `spread ${minGap}..${maxGap}`);
});

test("gust level ramps in and out", () => {
  const g = { start: 100, end: 160 };
  assert.equal(gustLevel(90, g), 0);
  assert.equal(gustLevel(100, g), 0);
  assert.equal(gustLevel(105, g), 0.5);
  assert.equal(gustLevel(110, g), 1);
  assert.equal(gustLevel(130, g), 1);
  assert.equal(gustLevel(150, g), 1);
  assert.equal(gustLevel(155, g), 0.5);
  assert.equal(gustLevel(160, g), 0);
  assert.equal(gustLevel(200, g), 0);
});

test("no fury in a weak storm or outside the storm phase", () => {
  assert.equal(furyLevel(PROFILES.debil, storm(1), 1), 0);
  assert.equal(furyLevel(PROFILES.extrema, storm(1, "llovizna"), 1), 0);
  assert.equal(furyLevel(PROFILES.extrema, storm(1, "alejandose"), 1), 0);
  // Con la tormenta aún débil (fuerza ≤ 0.5) todavía no hay furia.
  assert.equal(furyLevel(PROFILES.extrema, storm(0.5), 1), 0);
});

test("fury peaks at furyMax during a gust", () => {
  assert.equal(furyLevel(PROFILES.extrema, storm(1), 1), 1);
  assert.ok(Math.abs(furyLevel(PROFILES.fuerte, storm(1), 1) - 0.6) < 1e-9);
  // Entre ráfagas sigue lloviendo con furia, pero menos.
  assert.ok(Math.abs(furyLevel(PROFILES.extrema, storm(1), 0) - 0.55) < 1e-9);
  // A media subida de la tormenta, la mitad.
  assert.ok(Math.abs(furyLevel(PROFILES.extrema, storm(0.75), 1) - 0.5) < 1e-9);
});

test("the gust push follows the wind and is zero without a gust", () => {
  const east = gustPush({ angle: 0, speed: 1 }, 1, PROFILES.extrema);
  assert.ok(Math.abs(east.x - 0.5) < 1e-9 && Math.abs(east.z) < 1e-9, JSON.stringify(east));
  assert.ok(Math.abs(east.y - 0.05) < 1e-9);
  const south = gustPush({ angle: Math.PI / 2, speed: 1.2 }, 0.5, PROFILES.fuerte);
  assert.ok(Math.abs(south.x) < 1e-9 && Math.abs(south.z - 0.35 * 1.2 * 0.5) < 1e-9, JSON.stringify(south));
  assert.deepEqual(gustPush({ angle: 1, speed: 1 }, 0, PROFILES.extrema), { x: 0, z: 0, y: 0 });
  assert.deepEqual(gustPush({ angle: 1, speed: 1 }, 1, PROFILES.debil), { x: 0, z: 0, y: 0 });
});
