import { test } from "node:test";
import assert from "node:assert/strict";
import { PROFILES } from "../src/core/intensity.ts";
import {
  elapsedForIntensity,
  flashesAllowed,
  fogLevelFor,
  nextPhaseElapsed,
  nextStrikeDelay,
  phaseAt,
  phaseStart,
  strikeRingFor,
  totalTicks,
  vanillaWeather,
  PHASE_ORDER,
} from "../src/core/phases.ts";
import { createRng } from "../src/core/random.ts";

const P = PROFILES.debil; // 1800 nubes, 1200 llovizna, 2400 tormenta, 1200 se aleja
const X = PROFILES.extrema;

test("totalTicks adds the four phases", () => {
  assert.equal(totalTicks(P), 6600);
  assert.equal(totalTicks(X), 1800 + 1200 + 4800 + 1200);
});

test("phase boundaries follow the spec order", () => {
  assert.deepEqual(PHASE_ORDER, ["nubes", "llovizna", "tormenta", "alejandose", "terminada"]);
  const at = (t: number) => phaseAt(t, P).phase;
  assert.equal(at(0), "nubes");
  assert.equal(at(1799), "nubes");
  assert.equal(at(1800), "llovizna");
  assert.equal(at(2999), "llovizna");
  assert.equal(at(3000), "tormenta");
  assert.equal(at(5399), "tormenta");
  assert.equal(at(5400), "alejandose");
  assert.equal(at(6599), "alejandose");
  assert.equal(at(6600), "terminada");
  assert.equal(at(99999), "terminada");
  assert.equal(phaseAt(3000, P).phaseProgress, 0);
  assert.equal(phaseAt(-5, P).phase, "nubes");
});

test("phaseStart and nextPhaseElapsed jump to each phase", () => {
  assert.equal(phaseStart("nubes", P), 0);
  assert.equal(phaseStart("llovizna", P), 1800);
  assert.equal(phaseStart("tormenta", P), 3000);
  assert.equal(phaseStart("alejandose", P), 5400);
  assert.equal(phaseStart("terminada", P), 6600);
  assert.equal(nextPhaseElapsed(10, P), 1800);
  assert.equal(nextPhaseElapsed(1800, P), 3000);
  assert.equal(nextPhaseElapsed(4000, P), 5400);
  assert.equal(nextPhaseElapsed(6000, P), 6600);
  assert.equal(nextPhaseElapsed(7000, P), 6600);
});

test("the sky darkens through clouds and drizzle and clears at the end", () => {
  const d = (t: number) => phaseAt(t, X).darkness;
  assert.equal(d(0), 0);
  assert.ok(d(900) > 0.15 && d(900) < 0.3, `mid clouds ${d(900)}`);
  assert.ok(d(1799) < d(2400) && d(2400) < d(2999));
  assert.ok(d(3000) >= 0.85 * X.maxDarkness - 1e-9);
  assert.equal(d(3000 + 2400), X.maxDarkness);
  assert.ok(d(7800 + 600) < d(7800 + 10));
  assert.equal(d(9000), 0);
  // La débil nunca llega al negro total.
  assert.ok(phaseAt(4000, P).darkness <= P.maxDarkness);
});

test("cover grows while clouds arrive and shrinks while the storm leaves", () => {
  assert.equal(phaseAt(0, P).cover, 0);
  assert.equal(phaseAt(900, P).cover, 0.5);
  assert.equal(phaseAt(2000, P).cover, 1);
  assert.equal(phaseAt(4000, P).cover, 1);
  assert.equal(phaseAt(6000, P).cover, 0.5);
  assert.equal(phaseAt(6600, P).cover, 0);
});

test("no rain while clouds arrive; drizzle, then heavy rain, then it stops", () => {
  assert.equal(phaseAt(1000, P).rain, 0);
  const drizzle = phaseAt(1900, P).rain;
  assert.ok(drizzle > 0.1 && drizzle < 0.3, `drizzle ${drizzle}`);
  assert.ok(phaseAt(4500, P).rain === 1);
  assert.ok(phaseAt(5500, P).rain > 0.5);
  assert.equal(phaseAt(6500, P).rain, 0);
});

test("wind and strength ramp up and fade", () => {
  const w = (t: number) => phaseAt(t, P).wind;
  const s = (t: number) => phaseAt(t, P).strength;
  assert.ok(w(100) < w(1700) && w(1700) < w(2900) && w(2900) <= w(4000));
  assert.equal(w(4000), 1);
  assert.equal(s(0), 0);
  assert.ok(s(1799) <= 0.2);
  assert.ok(s(2000) >= 0.25 && s(2000) <= 0.5);
  assert.ok(s(3000) >= 0.6 && s(3000) < 0.62);
  assert.equal(s(4500), 1);
  assert.ok(s(6590) < 0.02);
  assert.equal(s(6600), 0);
});

test("fog levels rise to 6 at the peak and fall back to 0", () => {
  const levels = [0, 600, 1500, 2500, 3100, 4500, 7000, 8000, 8600, 9000].map((t) => fogLevelFor(phaseAt(t, X)));
  const peak = levels.indexOf(6);
  assert.ok(peak > 0, `levels ${levels}`);
  for (let i = 1; i <= peak; i++) assert.ok(levels[i]! >= levels[i - 1]!, `up ${levels}`);
  for (let i = peak + 1; i < levels.length; i++) assert.ok(levels[i]! <= levels[i - 1]!, `down ${levels}`);
  assert.equal(levels[0], 0);
  assert.equal(levels[levels.length - 1], 0);
});

test("no ground strikes while clouds arrive or after the end", () => {
  const rng = createRng(1);
  assert.equal(nextStrikeDelay(phaseAt(100, P), P, rng), null);
  assert.equal(nextStrikeDelay(phaseAt(1700, P), P, rng), null);
  assert.equal(nextStrikeDelay(phaseAt(6600, P), P, rng), null);
  assert.equal(nextStrikeDelay(phaseAt(6595, P), P, rng), null);
});

test("strike delay at full strength stays within the profile interval", () => {
  const rng = createRng(2);
  for (let i = 0; i < 200; i++) {
    const d = nextStrikeDelay(phaseAt(4500, P), P, rng);
    assert.ok(d !== null && d >= P.strikeInterval[0] && d <= P.strikeInterval[1], `delay ${d}`);
  }
});

test("strikes during drizzle are rare and far away", () => {
  const rng = createRng(3);
  const info = phaseAt(2000, P);
  for (let i = 0; i < 100; i++) {
    const d = nextStrikeDelay(info, P, rng);
    assert.ok(d !== null && d >= (P.strikeInterval[0] / info.strength) * 2 - 1, `delay ${d}`);
  }
  const [min, max] = strikeRingFor(info, P);
  assert.ok(min >= 30 && max > min);
  assert.deepEqual(strikeRingFor(phaseAt(4500, P), P), P.strikeRadius);
});

test("vanilla weather: clear while clouds arrive, rain from mid-drizzle, thunder in the storm, clear at 60 % of leaving", () => {
  const at = (phase: "nubes" | "llovizna" | "tormenta" | "alejandose", k: number) => vanillaWeather(phaseAt(phaseStart(phase, X) + Math.round(k * phaseLength(phase)), X));
  const phaseLength = (phase: "nubes" | "llovizna" | "tormenta" | "alejandose") =>
    ({ nubes: X.cloudsTicks, llovizna: X.drizzleTicks, tormenta: X.stormTicks, alejandose: X.leavingTicks })[phase];
  assert.equal(at("nubes", 0.1), "despejado");
  assert.equal(at("nubes", 0.95), "despejado");
  assert.equal(at("llovizna", 0.3), "despejado");
  assert.equal(at("llovizna", 0.55), "lluvia");
  assert.equal(at("tormenta", 0.01), "tormenta");
  assert.equal(at("tormenta", 0.99), "tormenta");
  assert.equal(at("alejandose", 0.3), "lluvia");
  assert.equal(at("alejandose", 0.65), "despejado");
  assert.equal(vanillaWeather(phaseAt(totalTicks(X), X)), "despejado");
});

test("cloud flashes start in the second half of the clouds and stop when the storm has faded", () => {
  assert.equal(flashesAllowed(phaseAt(phaseStart("nubes", P) + 300, P)), false);
  assert.equal(flashesAllowed(phaseAt(phaseStart("nubes", P) + 1000, P)), true);
  assert.equal(flashesAllowed(phaseAt(phaseStart("llovizna", P) + 10, P)), true);
  assert.equal(flashesAllowed(phaseAt(phaseStart("tormenta", P) + 10, P)), true);
  assert.equal(flashesAllowed(phaseAt(phaseStart("alejandose", P) + 100, P)), true);
  assert.equal(flashesAllowed(phaseAt(totalTicks(P) - 5, P)), false, "almost no strength left");
});

test("changing the intensity keeps the phase and how far into it the storm is", () => {
  const F = PROFILES.fuerte;
  // A la mitad de la tormenta débil (2400) → a la mitad de la extrema (4800).
  const e = elapsedForIntensity(phaseStart("tormenta", P) + 1200, P, X);
  assert.equal(e, phaseStart("tormenta", X) + 2400);
  const info = phaseAt(e, X);
  assert.equal(info.phase, "tormenta");
  assert.ok(Math.abs(info.phaseProgress - 0.5) < 1e-9);
  // Las nubes duran lo mismo en todas: mismo tick.
  assert.equal(elapsedForIntensity(700, P, F), 700);
  // Al final de todo se queda al final.
  assert.equal(elapsedForIntensity(totalTicks(X), X, P), totalTicks(P));
});
