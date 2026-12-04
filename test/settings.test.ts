import { test } from "node:test";
import assert from "node:assert/strict";
import { DEFAULT_SETTINGS, QUALITY_MULTIPLIER, parseSettings, serializeSettings } from "../src/core/settings.ts";

test("defaults match the spec", () => {
  assert.deepEqual(DEFAULT_SETTINGS, {
    naturales: true,
    frecuencia: "normal",
    danoTerreno: true,
    rayosAJugadores: true,
    calidad: "normal",
  });
  assert.deepEqual(QUALITY_MULTIPLIER, { baja: 0.4, normal: 1, alta: 1.6 });
});

test("missing or corrupt data gives defaults", () => {
  assert.deepEqual(parseSettings(undefined), DEFAULT_SETTINGS);
  assert.deepEqual(parseSettings("garbage"), DEFAULT_SETTINGS);
  assert.deepEqual(parseSettings(42), DEFAULT_SETTINGS);
  assert.deepEqual(parseSettings("[1,2]"), DEFAULT_SETTINGS);
});

test("valid fields are merged over the defaults", () => {
  assert.deepEqual(parseSettings('{"calidad":"alta","naturales":false}'), {
    ...DEFAULT_SETTINGS,
    calidad: "alta",
    naturales: false,
  });
});

test("invalid field values are ignored", () => {
  assert.deepEqual(parseSettings('{"frecuencia":"siempre","danoTerreno":"si"}'), DEFAULT_SETTINGS);
});

test("serialize and parse round-trip", () => {
  const s = { naturales: false, frecuencia: "rara", danoTerreno: false, rayosAJugadores: false, calidad: "baja" } as const;
  assert.deepEqual(parseSettings(serializeSettings(s)), s);
});

test("parseSettings returns a fresh object", () => {
  const s = parseSettings(undefined);
  s.naturales = false;
  assert.equal(DEFAULT_SETTINGS.naturales, true);
});
