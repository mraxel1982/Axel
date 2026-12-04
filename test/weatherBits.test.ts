import { test } from "node:test";
import assert from "node:assert/strict";
import { hailBurstCount, hailDamageDue } from "../src/core/hail.ts";
import { LEADER_FRAMES, leaderFrames } from "../src/core/leader.ts";
import { MIN_LEAF_WIND, isGrassPlant, leafColor, leafColumns, leafCount } from "../src/core/leaves.ts";

test("leaf colors follow the kind of tree", () => {
  const oak = leafColor("minecraft:oak_leaves")!;
  const cherry = leafColor("minecraft:cherry_leaves")!;
  const spruce = leafColor("minecraft:spruce_leaves")!;
  assert.ok(oak[1] > oak[0] && oak[1] > oak[2], "oak is green");
  assert.ok(cherry[0] > cherry[1], "cherry is pink");
  assert.ok(spruce[1] < oak[1], "spruce is darker");
  assert.ok(leafColor("minecraft:pale_oak_leaves"));
  assert.ok(leafColor("minecraft:azalea_leaves_flowered"));
  assert.ok(leafColor("minecraft:some_new_leaves"), "unknown leaves get a default green");
  assert.equal(leafColor("minecraft:stone"), undefined);
  for (const c of [oak, cherry, spruce]) for (const v of c) assert.ok(v >= 0 && v <= 1);
});

test("grass plants are recognised", () => {
  assert.equal(isGrassPlant("minecraft:short_grass"), true);
  assert.equal(isGrassPlant("minecraft:tall_grass"), true);
  assert.equal(isGrassPlant("minecraft:fern"), true);
  assert.equal(isGrassPlant("minecraft:grass_block"), false);
});

test("hail bursts scale with strength and quality", () => {
  assert.equal(hailBurstCount(0, 1), 0);
  assert.equal(hailBurstCount(1, 1), 16);
  assert.ok(hailBurstCount(1, 0.4) < hailBurstCount(1, 1));
  assert.ok(hailBurstCount(0.5, 1) < hailBurstCount(1, 1));
});

test("hail hurts every few seconds, more often when it is stronger", () => {
  assert.equal(hailDamageDue(undefined, 100, 0.2), false, "light hail never hurts");
  assert.equal(hailDamageDue(undefined, 100, 1), true);
  assert.equal(hailDamageDue(100, 130, 1), false);
  assert.equal(hailDamageDue(100, 160, 1), true);
  assert.equal(hailDamageDue(100, 160, 0.5), false);
  assert.equal(hailDamageDue(100, 220, 0.5), true);
});

test("the stepped leader reveals every segment once, from the top down", () => {
  const tops = [100, 30, 92, 60, 61, 5, 75];
  const frames = leaderFrames(tops, 100, 0, 5);
  assert.equal(frames.length, 5);
  const all = frames.flat().sort((a, b) => a - b);
  assert.deepEqual(all, [0, 1, 2, 3, 4, 5, 6]);
  assert.ok(frames[0]!.includes(0) && frames[0]!.includes(2));
  assert.ok(frames[4]!.includes(5));
  const frameOf = (i: number) => frames.findIndex((f) => f.includes(i));
  for (let i = 0; i < tops.length; i++)
    for (let j = 0; j < tops.length; j++) if (tops[i]! > tops[j]!) assert.ok(frameOf(i) <= frameOf(j));
  assert.deepEqual(leaderFrames([], 100, 0, 4), [[], [], [], []]);
});

test("leaves: more columns with better quality, more leaves with more wind, none in a breeze", () => {
  assert.ok(leafColumns(1.6) > leafColumns(1) && leafColumns(0.4) >= 1);
  assert.equal(leafCount(MIN_LEAF_WIND - 0.01, 1), 0);
  assert.ok(leafCount(1.2, 1) > leafCount(0.5, 1) && leafCount(0.5, 1) >= 1);
  assert.ok(leafCount(1.2, 1.6) > leafCount(1.2, 1));
});

test("the stepped leader takes LEADER_FRAMES ticks before the bright stroke", () => {
  assert.equal(LEADER_FRAMES, 5);
  const frames = leaderFrames([100, 80, 60, 40, 20], 100, 0, LEADER_FRAMES);
  assert.equal(frames.length, LEADER_FRAMES);
});
