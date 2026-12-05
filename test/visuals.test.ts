import { test } from "node:test";
import assert from "node:assert/strict";
import type { PhaseInfo, Phase } from "../src/core/phases.ts";
import { createRng } from "../src/core/random.ts";
import { coreRadius } from "../src/core/tornado.ts";
import {
  POWER_FLASH_VIEW,
  RAINBOW_DISTANCE,
  afterStormLight,
  dustFogLevel,
  fogChoice,
  hurryPowerFlash,
  isBuildingBlock,
  nextPowerFlash,
  powerFlashBurst,
  powerFlashColor,
  powerFlashPoint,
  powerFlashVolume,
  rainWallPoints,
  rainbowPlacement,
  sunAt,
  sunRayPoint,
} from "../src/core/visuals.ts";

function info(phase: Phase, over: Partial<PhaseInfo> = {}): PhaseInfo {
  return { phase, phaseProgress: 0.5, totalProgress: 0.5, strength: 1, darkness: 1, cover: 1, rain: 1, wind: 1, ...over };
}

// ----------------------------------------------------------------------------- destellos de transformador

test("each tornado bursts a transformer every 5-12 s, sooner after hitting a building", () => {
  const rng = createRng(3);
  for (let i = 0; i < 200; i++) {
    const next = nextPowerFlash(1000, rng);
    assert.ok(next >= 1100 && next <= 1240, `next ${next}`);
    const hurried = hurryPowerFlash(next, 1000, rng);
    assert.ok(hurried >= 1003 && hurried <= 1012, `hurried ${hurried}`);
  }
  assert.equal(hurryPowerFlash(1005, 1000, createRng(1)), 1005, "never later than already planned");
});

test("a burst is one to three flashes a few ticks apart", () => {
  const rng = createRng(7);
  const sizes = new Set<number>();
  for (let i = 0; i < 300; i++) {
    const burst = powerFlashBurst(rng);
    sizes.add(burst.length);
    assert.equal(burst[0], 0);
    for (let k = 1; k < burst.length; k++) {
      const gap = burst[k]! - burst[k - 1]!;
      assert.ok(gap >= 3 && gap <= 8, `gap ${gap}`);
    }
  }
  assert.deepEqual([...sizes].sort(), [1, 2, 3]);
});

test("flashes pop around the base of the tornado, low to the ground", () => {
  const rng = createRng(11);
  const base = { x: 100, y: 64, z: -20 };
  for (const scale of [0.6, 1, 1.8]) {
    for (let i = 0; i < 100; i++) {
      const p = powerFlashPoint(base, scale, rng);
      const d = Math.hypot(p.x - base.x, p.z - base.z);
      assert.ok(d >= 0.5 * coreRadius(scale) - 1e-9 && d <= 1.6 * coreRadius(scale) + 1e-9, `distance ${d}`);
      assert.ok(p.y >= base.y + 1 && p.y <= base.y + 1 + 4 * scale, `height ${p.y - base.y}`);
    }
  }
});

test("flashes are mostly blue-green, sometimes blue-violet", () => {
  const rng = createRng(5);
  let green = 0;
  for (let i = 0; i < 400; i++) {
    const c = powerFlashColor(rng);
    assert.ok(Math.max(c.r, c.g, c.b) === 1 && c.b >= 0.7, JSON.stringify(c));
    if (c.g >= c.b && c.g > c.r) green++;
  }
  assert.ok(green >= 280 && green < 400, `${green} blue-green of 400`);
});

test("only building blocks hurry the next flash", () => {
  for (const cat of ["madera", "metal", "vidrio", "lana"]) assert.equal(isBuildingBlock(cat), true, cat);
  for (const cat of ["hojas", "planta", "tronco", "tierra", "arena", "nieve", "piedra", "otro"]) assert.equal(isBuildingBlock(cat), false, cat);
});

test("the pop is heard far away, softer with distance", () => {
  assert.equal(powerFlashVolume(10), 1);
  assert.equal(powerFlashVolume(POWER_FLASH_VIEW + 1), 0);
  let last = 2;
  for (let d = 0; d <= POWER_FLASH_VIEW; d += 8) {
    const v = powerFlashVolume(d);
    assert.ok(v <= last && v >= 0.15, `volume ${v} at ${d}`);
    last = v;
  }
});

// ----------------------------------------------------------------------------- neblina de polvo

test("dust fog thickens as a tornado gets closer, never underground", () => {
  assert.equal(dustFogLevel(0, false), 0);
  assert.equal(dustFogLevel(0.29, false), 0);
  assert.equal(dustFogLevel(0.3, false), 1);
  assert.equal(dustFogLevel(0.55, false), 2);
  assert.equal(dustFogLevel(0.8, false), 3);
  assert.equal(dustFogLevel(1, false), 3);
  assert.equal(dustFogLevel(1, true), 0);
});

test("dust fog does not flicker at the edge of a level", () => {
  assert.equal(dustFogLevel(0.52, false, 2), 2, "stays a little below the step");
  assert.equal(dustFogLevel(0.52, false, 1), 1, "but does not climb before it");
  assert.equal(dustFogLevel(0.45, false, 2), 1, "drops once clearly below");
  assert.equal(dustFogLevel(0.27, false, 1), 1);
  assert.equal(dustFogLevel(0.2, false, 3), 0);
  assert.equal(dustFogLevel(0.9, true, 3), 0, "never underground");
});

test("dust beats the calm, the calm beats the plain storm fog", () => {
  assert.deepEqual(fogChoice(4, false, 2), { kind: "polvo", level: 4, dust: 2 });
  assert.deepEqual(fogChoice(4, true, 1), { kind: "polvo", level: 4, dust: 1 });
  assert.deepEqual(fogChoice(0, false, 3), { kind: "polvo", level: 1, dust: 3 }, "dust even without storm fog");
  assert.deepEqual(fogChoice(4, true, 0), { kind: "tornado" });
  assert.deepEqual(fogChoice(4, false, 0), { kind: "tormenta", level: 4 });
  assert.equal(fogChoice(0, true, 0), undefined);
  assert.equal(fogChoice(0, false, 0), undefined);
});

// ----------------------------------------------------------------------------- pared de lluvia

/** Coordenadas a lo largo del viento (+ = hacia donde sopla) y de lado. */
function windFrame(p: { x: number; z: number }, angle: number): { along: number; side: number } {
  return { along: p.x * Math.cos(angle) + p.z * Math.sin(angle), side: -p.x * Math.sin(angle) + p.z * Math.cos(angle) };
}

test("while the clouds arrive, a wall of rain hangs under the front, upwind", () => {
  const rng = createRng(9);
  const wind = 0.7;
  const pts = rainWallPoints(info("nubes", { cover: 0.2, rain: 0 }), wind, 1, rng);
  assert.equal(pts.length, 3);
  for (const p of pts) {
    const f = windFrame(p, wind);
    // Frente en u = -1 + 2·0.2 = -0.6; la lluvia 0.25 más atrás: -0.85 × 120 = -102 bloques.
    assert.ok(f.along >= -110 && f.along <= -94, `along ${f.along}`);
    assert.ok(Math.abs(f.side) <= 90, `side ${f.side}`);
  }
  assert.equal(rainWallPoints(info("nubes", { cover: 0.2, rain: 0 }), wind, 2, rng).length, 6, "more with higher quality");
});

test("no wall when the front is overhead or during the storm itself", () => {
  const rng = createRng(2);
  assert.deepEqual(rainWallPoints(info("nubes", { cover: 0.6 }), 0, 1, rng), [], "front only 6 blocks away");
  assert.deepEqual(rainWallPoints(info("llovizna"), 0, 1, rng), []);
  assert.deepEqual(rainWallPoints(info("tormenta"), 0, 1, rng), []);
  assert.deepEqual(rainWallPoints(info("terminada", { cover: 0 }), 0, 1, rng), []);
});

test("while the storm leaves, the wall goes away downwind", () => {
  const rng = createRng(4);
  const wind = -2;
  const pts = rainWallPoints(info("alejandose", { cover: 0.3 }), wind, 1, rng);
  assert.ok(pts.length > 0);
  for (const p of pts) {
    const f = windFrame(p, wind);
    // Borde de atrás en u = 1 - 2·0.3 = 0.4; la lluvia 0.25 más adelante: 0.65 × 120 = 78 bloques.
    assert.ok(f.along >= 70 && f.along <= 86, `along ${f.along}`);
  }
});

// ----------------------------------------------------------------------------- arcoíris y rayos de sol

test("the light comes out in the second half of the storm leaving", () => {
  assert.equal(afterStormLight(info("tormenta")), 0);
  assert.equal(afterStormLight(info("alejandose", { phaseProgress: 0.3 })), 0);
  assert.ok(afterStormLight(info("alejandose", { phaseProgress: 0.6 })) > 0);
  assert.equal(afterStormLight(info("alejandose", { phaseProgress: 0.8 })), 1);
  assert.equal(afterStormLight(info("terminada")), 0);
});

test("the sun rises in the east, sets in the west, and is gone at night", () => {
  const dawn = sunAt(500)!;
  assert.ok(dawn.x > 0 && dawn.elevation < 20, "morning sun low in the east");
  const noon = sunAt(6000)!;
  assert.ok(noon.elevation > 85);
  const dusk = sunAt(11500)!;
  assert.ok(dusk.x < 0 && dusk.elevation < 20, "evening sun low in the west");
  assert.equal(sunAt(15000), undefined);
  assert.equal(sunAt(23500), undefined);
});

test("the rainbow sits opposite the sun, lower when the sun is high", () => {
  const morning = rainbowPlacement(sunAt(1000)!);
  assert.ok(morning.dx < 0 && morning.dz === 0, "west in the morning");
  assert.ok(Math.abs(Math.hypot(morning.dx, morning.dz) - RAINBOW_DISTANCE) < 1e-9);
  const evening = rainbowPlacement(sunAt(11000)!);
  assert.ok(evening.dx > 0, "east in the evening");
  const noon = rainbowPlacement(sunAt(6000)!);
  assert.ok(noon.dy < morning.dy, "lower at noon");
});

test("sun rays shine down on the sun's side", () => {
  const rng = createRng(8);
  const sun = sunAt(2000)!;
  for (let i = 0; i < 100; i++) {
    const p = sunRayPoint(sun, rng);
    const d = Math.hypot(p.x, p.z);
    assert.ok(d >= 25 && d <= 70, `distance ${d}`);
    assert.ok(p.x / d > Math.cos((70 * Math.PI) / 180) - 1e-9, "toward the sun");
  }
});
