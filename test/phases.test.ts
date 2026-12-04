import { test } from "node:test";
import assert from "node:assert/strict";
import { PROFILES } from "../src/core/intensity.ts";
import { fogLevelFor, nextStrikeDelay, phaseAt, totalTicks } from "../src/core/phases.ts";
import { createRng } from "../src/core/random.ts";

const P = PROFILES.debil; // 600 aviso, 2400 tormenta, 600 disipacion

test("totalTicks adds the three phases", () => {
  assert.equal(totalTicks(P), 3600);
});

test("phase boundaries", () => {
  assert.equal(phaseAt(0, P).phase, "aviso");
  assert.equal(phaseAt(599, P).phase, "aviso");
  assert.equal(phaseAt(600, P).phase, "tormenta");
  assert.equal(phaseAt(600, P).phaseProgress, 0);
  assert.equal(phaseAt(2999, P).phase, "tormenta");
  assert.equal(phaseAt(3000, P).phase, "disipacion");
  assert.equal(phaseAt(3600, P).phase, "terminada");
  assert.equal(phaseAt(99999, P).phase, "terminada");
});

test("totalProgress goes from 0 to 1", () => {
  assert.equal(phaseAt(0, P).totalProgress, 0);
  assert.equal(phaseAt(1800, P).totalProgress, 0.5);
  assert.equal(phaseAt(3600, P).totalProgress, 1);
});

test("strength ramps up in aviso, peaks in tormenta and fades out", () => {
  assert.equal(phaseAt(0, P).strength, 0);
  assert.ok(phaseAt(599, P).strength <= 0.3);
  assert.equal(phaseAt(1800, P).strength, 1);
  assert.ok(phaseAt(3300, P).strength > 0.4 && phaseAt(3300, P).strength < 0.6);
  assert.ok(phaseAt(3590, P).strength < 0.05);
  assert.equal(phaseAt(3600, P).strength, 0);
});

test("fog level rises and falls in steps", () => {
  const levels = [60, 400, 1800, 3100, 3500, 3600].map((t) => fogLevelFor(phaseAt(t, P)));
  assert.deepEqual(levels, [1, 2, 3, 2, 1, 0]);
});

test("no ground strikes during aviso or after the end", () => {
  const rng = createRng(1);
  assert.equal(nextStrikeDelay(phaseAt(100, P), P, rng), null);
  assert.equal(nextStrikeDelay(phaseAt(3600, P), P, rng), null);
  assert.equal(nextStrikeDelay(phaseAt(3595, P), P, rng), null);
});

test("strike delay at full strength stays within the profile interval", () => {
  const rng = createRng(2);
  for (let i = 0; i < 200; i++) {
    const d = nextStrikeDelay(phaseAt(1800, P), P, rng);
    assert.ok(d !== null && d >= P.strikeInterval[0] && d <= P.strikeInterval[1], `delay ${d}`);
  }
});

test("strike delay grows when the storm weakens", () => {
  const rng = createRng(3);
  const info = phaseAt(3300, P); // strength ~0.5
  for (let i = 0; i < 100; i++) {
    const d = nextStrikeDelay(info, P, rng);
    assert.ok(d !== null && d >= P.strikeInterval[0] / info.strength - 1);
  }
});
