import { test } from "node:test";
import assert from "node:assert/strict";
import { DEFAULT_SETTINGS, QUALITY_MULTIPLIER, parseSettings, serializeSettings } from "../src/core/settings.ts";

test("defaults match the spec", () => {
  assert.deepEqual(DEFAULT_SETTINGS, {
    naturales: true,
    frecuencia: "normal",
    danoTerreno: true,
    rayosAJugadores: true,
    calidad: "maxima",
    destruccionTornado: "todo",
    granizoLastima: true,
    tomasDeCine: true,
    mostrarBarra: true,
    apagon: true,
  });
  assert.deepEqual(QUALITY_MULTIPLIER, { baja: 0.4, normal: 1, alta: 1.6, maxima: 2.4 });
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
  assert.deepEqual(parseSettings('{"destruccionTornado":"mucha","tomasDeCine":1}'), DEFAULT_SETTINGS);
});

test("v1 settings keep their values and get the new defaults", () => {
  const v1 = '{"naturales":false,"frecuencia":"rara","danoTerreno":false,"rayosAJugadores":true,"calidad":"baja"}';
  assert.deepEqual(parseSettings(v1), {
    naturales: false,
    frecuencia: "rara",
    danoTerreno: false,
    rayosAJugadores: true,
    calidad: "baja",
    destruccionTornado: "todo",
    granizoLastima: true,
    tomasDeCine: true,
    mostrarBarra: true,
    apagon: true,
  });
});

test("destruction modes and the new toggles are read", () => {
  for (const mode of ["todo", "naturaleza", "nada"] as const) {
    assert.equal(parseSettings(JSON.stringify({ destruccionTornado: mode })).destruccionTornado, mode);
  }
  const s = parseSettings('{"granizoLastima":false,"tomasDeCine":false,"mostrarBarra":false}');
  assert.equal(s.granizoLastima, false);
  assert.equal(s.tomasDeCine, false);
  assert.equal(s.mostrarBarra, false);
});

test("serialize and parse round-trip", () => {
  const s = {
    naturales: false,
    frecuencia: "rara",
    danoTerreno: false,
    rayosAJugadores: false,
    calidad: "baja",
    destruccionTornado: "naturaleza",
    granizoLastima: false,
    tomasDeCine: false,
    mostrarBarra: false,
    apagon: false,
  } as const;
  assert.deepEqual(parseSettings(serializeSettings(s)), s);
});

test("the blackout after the storm is on by default and is read from the saved settings", () => {
  assert.equal(parseSettings(undefined).apagon, true);
  assert.equal(parseSettings('{"apagon":false}').apagon, false);
  assert.equal(parseSettings('{"apagon":"no"}').apagon, true);
});

test("parseSettings returns a fresh object", () => {
  const s = parseSettings(undefined);
  s.naturales = false;
  assert.equal(DEFAULT_SETTINGS.naturales, true);
});

test("v2 settings move normal quality to maxima and keep baja and alta", () => {
  // En la v1/v2 "normal" era el valor por defecto: nadie lo eligió, así que pasa a Máxima.
  assert.equal(parseSettings('{"calidad":"normal","naturales":false}').calidad, "maxima");
  assert.equal(parseSettings('{"calidad":"normal","naturales":false}').naturales, false);
  assert.equal(parseSettings('{"calidad":"baja"}').calidad, "baja");
  assert.equal(parseSettings('{"calidad":"alta"}').calidad, "alta");
});

test("serialized settings carry v 3, and a v3 normal stays normal", () => {
  const chosen = { ...DEFAULT_SETTINGS, calidad: "normal" as const };
  const raw = serializeSettings(chosen);
  assert.equal(JSON.parse(raw).v, 3);
  assert.equal(parseSettings(raw).calidad, "normal");
  assert.equal(parseSettings(serializeSettings({ ...DEFAULT_SETTINGS })).calidad, "maxima");
});
