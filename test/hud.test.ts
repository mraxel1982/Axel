import { test } from "node:test";
import assert from "node:assert/strict";
import { formatDuration, phaseLabel, progressBar } from "../src/core/hud.ts";

test("progressBar fills proportionally and clamps", () => {
  assert.equal(progressBar(0.5, 10), "§b|||||§8|||||");
  assert.equal(progressBar(0, 4), "§b§8||||");
  assert.equal(progressBar(2, 4), "§b||||§8");
  assert.equal(progressBar(-1, 4), "§b§8||||");
});

test("formatDuration shows minutes and seconds, rounding seconds up", () => {
  assert.equal(formatDuration(2500), "2:05");
  assert.equal(formatDuration(0), "0:00");
  assert.equal(formatDuration(19), "0:01");
  assert.equal(formatDuration(-40), "0:00");
  assert.equal(formatDuration(1200), "1:00");
});

test("phase labels in Spanish", () => {
  assert.equal(phaseLabel("aviso"), "Se acerca");
  assert.equal(phaseLabel("tormenta"), "En curso");
  assert.equal(phaseLabel("disipacion"), "Se aleja");
  assert.equal(phaseLabel("terminada"), "Terminada");
});
