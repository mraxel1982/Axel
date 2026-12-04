import { test } from "node:test";
import assert from "node:assert/strict";
import { parseStormState, serializeStormState } from "../src/core/stormState.ts";

test("parses a valid state", () => {
  assert.deepEqual(parseStormState('{"intensity":"fuerte","elapsed":120,"source":"natural"}'), {
    intensity: "fuerte",
    elapsed: 120,
    source: "natural",
  });
});

test("rejects garbage", () => {
  assert.equal(parseStormState(undefined), undefined);
  assert.equal(parseStormState("not json"), undefined);
  assert.equal(parseStormState('{"intensity":"x","elapsed":1,"source":"natural"}'), undefined);
  assert.equal(parseStormState('{"intensity":"debil","elapsed":-1,"source":"natural"}'), undefined);
  assert.equal(parseStormState('{"intensity":"debil","elapsed":"5","source":"natural"}'), undefined);
  assert.equal(parseStormState('{"intensity":"debil","elapsed":5,"source":"otro"}'), undefined);
});

test("elapsed is floored to whole ticks", () => {
  assert.equal(parseStormState('{"intensity":"debil","elapsed":10.7,"source":"menu"}')!.elapsed, 10);
});

test("round-trip", () => {
  const s = { intensity: "extrema", elapsed: 999, source: "bloque" } as const;
  assert.deepEqual(parseStormState(serializeStormState(s)), s);
});
