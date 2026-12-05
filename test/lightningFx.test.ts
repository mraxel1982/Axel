import { test } from "node:test";
import assert from "node:assert/strict";
import { generateBolt } from "../src/core/bolt.ts";
import { PROFILES } from "../src/core/intensity.ts";
import { SCREEN_FLASH_COOLDOWN, restrikeDelays, revealTicks, screenFlashDue, skyFlash, spiderDelay, spiderEndpoints } from "../src/core/lightningFx.ts";
import type { PhaseInfo } from "../src/core/phases.ts";
import { createRng } from "../src/core/random.ts";

test("restrikes come 2–3 times within 9 ticks", () => {
  const counts = new Set<number>();
  for (let seed = 1; seed < 200; seed++) {
    const d = restrikeDelays(createRng(seed));
    counts.add(d.length);
    assert.ok(d.length >= 2 && d.length <= 3, `length ${d.length}`);
    for (let i = 0; i < d.length; i++) {
      assert.ok(d[i]! >= 2 && d[i]! <= 9, `delay ${d[i]}`);
      if (i > 0) assert.ok(d[i]! > d[i - 1]!, `not increasing: ${d.join(",")}`);
    }
  }
  assert.deepEqual([...counts].sort(), [2, 3]);
});

test("a spider bolt reveals from its start over the duration", () => {
  const [a, b] = spiderEndpoints({ x: 0, y: 100, z: 0 }, 0.3, 120);
  const segments = generateBolt(a, b, createRng(5), { generations: 6, branchChance: 0.5, branchLength: 0.3 });
  const ticks = revealTicks(segments, 14);
  assert.equal(ticks.length, segments.length);
  assert.equal(ticks[0], 0);
  assert.equal(Math.max(...ticks), 14);
  for (const t of ticks) assert.ok(Number.isInteger(t) && t >= 0 && t <= 14, `tick ${t}`);
  // El canal principal se dibuja en orden, del principio al final.
  const main = segments.map((s, i) => ({ s, t: ticks[i]! })).filter(({ s }) => !s.branch);
  for (let i = 1; i < main.length; i++) assert.ok(main[i]!.t >= main[i - 1]!.t, `main goes back at ${i}`);
  // Una rama no aparece antes que el punto del canal de donde sale.
  segments.forEach((s, i) => {
    if (!s.branch) return;
    const from = segments.findIndex((m) => !m.branch && Math.hypot(m.b.x - s.a.x, m.b.y - s.a.y, m.b.z - s.a.z) < 1e-6);
    if (from >= 0) assert.ok(ticks[i]! >= ticks[from]!, `branch ${i} before its origin`);
  });
});

test("spider endpoints are level, centered and as long as asked", () => {
  const c = { x: 10, y: 110, z: -4 };
  const [a, b] = spiderEndpoints(c, Math.PI / 3, 90);
  assert.ok(Math.abs(Math.hypot(b.x - a.x, b.z - a.z) - 90) < 1e-9);
  assert.equal(a.y, 110);
  assert.equal(b.y, 110);
  assert.ok(Math.abs((a.x + b.x) / 2 - c.x) < 1e-9 && Math.abs((a.z + b.z) / 2 - c.z) < 1e-9);
});

test("the screen flashes white only for a strike within 10 blocks, and briefly", () => {
  // La pantalla entera se pinta de un color sólido: un rayo lejano no debe taparla.
  const close = skyFlash(4)!;
  assert.deepEqual([close.r, close.g, close.b], [1, 1, 1]);
  assert.ok(close.hold > 0 && close.hold <= 0.08, `hold ${close.hold}`);
  assert.ok(skyFlash(10) !== undefined);
  assert.equal(skyFlash(10.5), undefined);
  assert.equal(skyFlash(32), undefined);
  assert.equal(skyFlash(100), undefined);
});

test("the screen flashes at most once every 5 s", () => {
  assert.equal(SCREEN_FLASH_COOLDOWN, 100);
  assert.equal(screenFlashDue(undefined, 50), true, "first flash");
  assert.equal(screenFlashDue(1000, 1099), false);
  assert.equal(screenFlashDue(1000, 1100), true);
});

function info(phase: PhaseInfo["phase"], phaseProgress: number, strength: number): PhaseInfo {
  return { phase, phaseProgress, totalProgress: 0.5, strength, darkness: 1, cover: 1, rain: 1, wind: 1 };
}

test("spider bolts crawl from the end of the clouds phase through the storm", () => {
  const rng = createRng(3);
  assert.equal(spiderDelay(info("nubes", 0.3, 0), PROFILES.extrema, rng), null);
  assert.equal(spiderDelay(info("alejandose", 0.5, 0.5), PROFILES.extrema, rng), null);
  for (let i = 0; i < 100; i++) {
    const full = spiderDelay(info("tormenta", 0.5, 1), PROFILES.extrema, rng)!;
    assert.ok(full >= 80 && full <= 240, `full ${full}`);
    const strong = spiderDelay(info("tormenta", 0.5, 1), PROFILES.fuerte, rng)!;
    assert.ok(strong >= 160 && strong <= 400, `strong ${strong}`);
    // Al final de las nubes (y en la llovizna) salen la mitad de seguido.
    const late = spiderDelay(info("nubes", 0.9, 0), PROFILES.extrema, rng)!;
    assert.ok(late >= 160 && late <= 480, `late ${late}`);
  }
});
