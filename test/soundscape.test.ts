import { test } from "node:test";
import assert from "node:assert/strict";
import { LOOP_SECONDS, loopPeriodTicks, loopVolumes, type LoopInput } from "../src/core/soundscape.ts";

const open = { sheltered: false, underground: false };
const roof = { sheltered: true, underground: false };
const cave = { sheltered: true, underground: true };
const base: LoopInput = { rain: 0, wind: 0, hail: 0, leaves: 0, shelter: open };

test("loops repeat a bit before they end so the fades overlap", () => {
  for (const [name, seconds] of Object.entries(LOOP_SECONDS)) {
    const period = loopPeriodTicks(name as keyof typeof LOOP_SECONDS);
    assert.ok(period < seconds * 20 && period > seconds * 20 - 40, `${name}: ${period}`);
  }
});

test("calm weather is silent", () => {
  const v = loopVolumes(base);
  assert.ok(Object.values(v).every((x) => x === 0), JSON.stringify(v));
});

test("drizzle outside, downpour outside, and drumming on the roof under a roof", () => {
  const drizzle = loopVolumes({ ...base, rain: 0.25 });
  assert.ok(drizzle.llovizna > 0 && drizzle.lluvia === 0);
  const pour = loopVolumes({ ...base, rain: 1 });
  assert.ok(pour.lluvia > 0.9 && pour.lluviaTecho === 0 && pour.llovizna === 0);
  const inside = loopVolumes({ ...base, rain: 1, shelter: roof });
  assert.ok(inside.lluviaTecho > 0.9 && inside.lluvia < pour.lluvia * 0.5);
});

test("hail sounds different on the ground and on a roof", () => {
  const out = loopVolumes({ ...base, hail: 1 });
  const inside = loopVolumes({ ...base, hail: 1, shelter: roof });
  assert.ok(out.granizo === 1 && out.granizoTecho === 0);
  assert.ok(inside.granizoTecho === 1 && inside.granizo < 0.5);
});

test("leaves rustle only with wind and trees; the wind howls only when it is strong", () => {
  assert.equal(loopVolumes({ ...base, leaves: 1, wind: 0.2 }).hojas, 0);
  assert.ok(loopVolumes({ ...base, leaves: 1, wind: 0.9 }).hojas > 0.5);
  assert.equal(loopVolumes({ ...base, leaves: 0, wind: 0.9 }).hojas, 0);
  assert.equal(loopVolumes({ ...base, wind: 0.5 }).aullido, 0);
  assert.ok(loopVolumes({ ...base, wind: 1.25 }).aullido > 0.9);
  assert.ok(loopVolumes({ ...base, wind: 1.25, shelter: roof }).aullido < 0.6);
});

test("deep underground only a faint howl gets through", () => {
  const v = loopVolumes({ rain: 1, wind: 1.25, hail: 1, leaves: 1, shelter: cave });
  const { aullido, ...rest } = v;
  assert.ok(Object.values(rest).every((x) => x === 0), JSON.stringify(v));
  assert.ok(aullido > 0 && aullido < 0.2);
});

test("hurricane rain and wind beds follow the fury", () => {
  const none = loopVolumes({ ...base, rain: 1, wind: 1.25 });
  assert.equal(none.lluviaFuria, 0);
  assert.equal(none.vientoHuracan, 0);
  const full = loopVolumes({ ...base, rain: 1, wind: 1.25, fury: 1 });
  assert.equal(full.lluviaFuria, 1);
  assert.ok(Math.abs(full.vientoHuracan - 0.9) < 1e-9);
  const half = loopVolumes({ ...base, rain: 1, wind: 1.25, fury: 0.5 });
  assert.ok(Math.abs(half.lluviaFuria - 0.5) < 1e-9 && Math.abs(half.vientoHuracan - 0.45) < 1e-9);
});

test("under a roof the fury drums on the roof", () => {
  const v = loopVolumes({ ...base, fury: 1, shelter: roof });
  assert.ok(Math.abs(v.lluviaFuria - 0.35) < 1e-9, `furia ${v.lluviaFuria}`);
  assert.ok(Math.abs(v.vientoHuracan - 0.45) < 1e-9, `viento ${v.vientoHuracan}`);
  assert.ok(Math.abs(v.lluviaTecho - 0.5) < 1e-9, `techo ${v.lluviaTecho}`);
  assert.ok(loopVolumes({ ...base, rain: 1, fury: 1, shelter: roof }).lluviaTecho <= 1);
});

test("the near-tornado bed grows as it approaches and is muffled underground", () => {
  assert.equal(loopVolumes(base).tornadoCerca, 0);
  assert.ok(Math.abs(loopVolumes({ ...base, tornadoNear: 0.8 }).tornadoCerca - 0.8) < 1e-9);
  assert.ok(Math.abs(loopVolumes({ ...base, tornadoNear: 0.8, shelter: roof }).tornadoCerca - 0.64) < 1e-9);
  assert.ok(Math.abs(loopVolumes({ ...base, tornadoNear: 0.8, shelter: cave }).tornadoCerca - 0.24) < 1e-9);
});

test("underground there is no fury", () => {
  const v = loopVolumes({ ...base, rain: 1, fury: 1, shelter: cave });
  assert.equal(v.lluviaFuria, 0);
  assert.equal(v.vientoHuracan, 0);
});
