import { test } from "node:test";
import assert from "node:assert/strict";
import { GLASS_CHANCE, hailDamageDue, hailHit, isBreakableGlass } from "../src/core/hail.ts";
import { PROFILES } from "../src/core/intensity.ts";

test("hail hits harder and more often in extreme storms", () => {
  assert.deepEqual(hailHit(PROFILES.fuerte), { amount: 1, interval: 40 });
  assert.deepEqual(hailHit(PROFILES.extrema), { amount: 2, interval: 30 });
  assert.equal(PROFILES.fuerte.bigHail, false);
  assert.equal(PROFILES.extrema.bigHail, true);
  assert.equal(PROFILES.debil.bigHail, false);
  // A toda fuerza: cada 2 s en la Fuerte y cada 1.5 s en la Extrema.
  assert.equal(hailDamageDue(100, 139, 1, 40), false);
  assert.equal(hailDamageDue(100, 140, 1, 40), true);
  assert.equal(hailDamageDue(100, 129, 1, 30), false);
  assert.equal(hailDamageDue(100, 130, 1, 30), true);
  // Más débil, más espaciado; muy débil, nada.
  assert.equal(hailDamageDue(100, 140, 0.5, 30), false);
  assert.equal(hailDamageDue(100, 160, 0.5, 30), true);
  assert.equal(hailDamageDue(undefined, 100, 0.2, 30), false);
});

test("only glass blocks and panes break", () => {
  for (const id of [
    "minecraft:glass",
    "minecraft:glass_pane",
    "minecraft:red_stained_glass",
    "minecraft:light_blue_stained_glass_pane",
  ]) {
    assert.equal(isBreakableGlass(id), true, id);
  }
  for (const id of ["minecraft:tinted_glass", "minecraft:stone", "minecraft:glowstone", "minecraft:hard_glass", "minecraft:air", "glass"]) {
    assert.equal(isBreakableGlass(id), false, id);
  }
  assert.equal(GLASS_CHANCE, 0.25);
});
