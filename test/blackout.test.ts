import { test } from "node:test";
import assert from "node:assert/strict";
import { createRng } from "../src/core/random.ts";
import {
  ALARM_EVERY,
  ANGRY_CHANCE,
  BLINK_COOLDOWN,
  BLINK_DISTANCE,
  CATCH_UP_DISTANCE,
  CHASE_TICKS,
  CLEAR_VIEW,
  FADES,
  INTRO,
  PHANTOM_ANCHOR,
  SCARE_DISTANCE,
  SHADOW,
  VICTIM_SWITCH_MARGIN,
  WARMUP_TICKS,
  blinkOffset,
  canBeChased,
  chaseSpeed,
  countdownLabel,
  creatureVolume,
  decoyGap,
  decoyOffset,
  flickerChance,
  glitchAmount,
  glitchText,
  heartbeatGap,
  heartbeatVolume,
  isCaught,
  isKillable,
  nextLunge,
  parseBlackout,
  phantomEyes,
  pickVictim,
  proximityShake,
  restoredTimeOfDay,
  rollKind,
  scarePosition,
  serializeBlackout,
  shadowDebrisVelocity,
  shadowRipChance,
  shadowSampleOffset,
  shadowSamples,
  shouldBlink,
  stepToward,
  whisperGap,
  type SavedBlackout,
} from "../src/core/blackout.ts";

const SPRINT = 5.6;
const near = (a: number, b: number, eps = 1e-9): boolean => Math.abs(a - b) <= eps;
const len3 = (v: { x: number; y: number; z: number }): number => Math.hypot(v.x, v.y, v.z);
const visible = (s: string): string => s.replace(/§./g, "");

test("the angry shadow comes once every ten blackouts", () => {
  assert.equal(ANGRY_CHANCE, 0.1);
  const rng = createRng(1);
  let angry = 0;
  for (let i = 0; i < 10000; i++) if (rollKind(rng) === "enojado") angry++;
  assert.ok(angry >= 800 && angry <= 1200, `angry ${angry}/10000`);
});

test("the intro runs in order: cut, voice, laugh, alarm, chase", () => {
  for (const f of INTRO.flickers) assert.ok(f < INTRO.cut, `flicker ${f}`);
  assert.ok(INTRO.cut < INTRO.voice);
  // La segunda frase cae justo a los 2.4 s de la voz (así está hecho el sonido).
  assert.equal(INTRO.voicePart2 - INTRO.voice, 48);
  assert.ok(INTRO.voicePart2 < INTRO.laugh);
  const lastBeat = INTRO.laughBeats[INTRO.laughBeats.length - 1]!;
  assert.ok(INTRO.laugh + lastBeat < INTRO.laughEnd);
  for (const f of INTRO.laughFlashes) assert.ok(INTRO.laughBeats.includes(f), `flash ${f} is not on a beat`);
  assert.ok(INTRO.laughEnd < INTRO.alarm && INTRO.alarm < INTRO.title && INTRO.title < INTRO.chase);
  // Los destellos de la alarma van con cada grito de la sirena (11 ticks), y la alarma se repite entera.
  for (let i = 1; i < INTRO.alarmPulses.length; i++) assert.equal(INTRO.alarmPulses[i]! - INTRO.alarmPulses[i - 1]!, 11);
  assert.equal(ALARM_EVERY % 11, 0);
  assert.equal(CHASE_TICKS, 2400);
});

test("blackout fades are only black or dark red", () => {
  const names = Object.keys(FADES);
  assert.deepEqual(names.sort(), ["alarmPulse", "cut", "eyesClose", "flicker", "laughFlash", "scare", "survive"]);
  for (const [name, f] of Object.entries(FADES)) {
    assert.equal(f.color.green, 0, `${name} green`);
    assert.equal(f.color.blue, 0, `${name} blue`);
    assert.ok(f.color.red >= 0 && f.color.red <= 0.35, `${name} red ${f.color.red}`);
    for (const t of [f.fadeInTime, f.holdTime, f.fadeOutTime]) assert.ok(t >= 0 && t <= 10, `${name} time ${t}`);
  }
});

test("the normal shadow is a bit slower than a sprint, the angry one a bit faster", () => {
  const slower = SPRINT - SHADOW.normal.base;
  const faster = SHADOW.enojado.base - SPRINT;
  assert.ok(slower > 0 && slower <= 1, `normal ${SHADOW.normal.base}`);
  assert.ok(faster > 0 && faster <= 1, `angry ${SHADOW.enojado.base}`);
  assert.ok(SHADOW.enojado.catchRadius > SHADOW.normal.catchRadius);
  assert.ok(SHADOW.enojado.breakRadius > SHADOW.normal.breakRadius);
});

test("it lunges, catches up from far away and starts slow", () => {
  const late = WARMUP_TICKS + 100;
  assert.ok(near(chaseSpeed("normal", 10, false, late), 4.9 / 20));
  assert.ok(near(chaseSpeed("normal", 10, true, late), 8.5 / 20));
  assert.ok(near(chaseSpeed("enojado", 10, false, late), 6.3 / 20));
  assert.ok(near(chaseSpeed("enojado", 10, true, late), 10.5 / 20));
  // Lejos alcanza, haya arranque o no.
  assert.ok(near(chaseSpeed("normal", CATCH_UP_DISTANCE + 1, false, late), 9 / 20));
  assert.ok(near(chaseSpeed("normal", 80, true, late), 9 / 20));
  assert.ok(near(chaseSpeed("enojado", 80, false, late), 12 / 20));
  assert.ok(near(chaseSpeed("normal", CATCH_UP_DISTANCE, false, late), 4.9 / 20), "at exactly 40 it is not far yet");
  // Los primeros 3 s, a la mitad.
  assert.ok(near(chaseSpeed("normal", 10, false, 0), 4.9 / 40));
  assert.ok(near(chaseSpeed("enojado", 80, true, WARMUP_TICKS - 1), 12 / 40));
  assert.ok(near(chaseSpeed("normal", 10, false, WARMUP_TICKS), 4.9 / 20));
  // Los arranques llegan cada 7-13 s (normal) o 5-9 s (enojada).
  const rng = createRng(5);
  for (let i = 0; i < 200; i++) {
    const n = nextLunge(1000, "normal", rng) - 1000;
    const a = nextLunge(1000, "enojado", rng) - 1000;
    assert.ok(Number.isInteger(n) && n >= 140 && n <= 260, `normal ${n}`);
    assert.ok(Number.isInteger(a) && a >= 100 && a <= 180, `angry ${a}`);
  }
});

test("a step never overshoots the target", () => {
  assert.deepEqual(stepToward({ x: 0, y: 0, z: 0 }, { x: 10, y: 0, z: 0 }, 3), { x: 3, y: 0, z: 0 });
  assert.deepEqual(stepToward({ x: 0, y: 0, z: 0 }, { x: 1, y: 0, z: 0 }, 3), { x: 1, y: 0, z: 0 });
  assert.deepEqual(stepToward({ x: 2, y: 3, z: 4 }, { x: 2, y: 3, z: 4 }, 1), { x: 2, y: 3, z: 4 });
  const s = stepToward({ x: 0, y: 64, z: 0 }, { x: 30, y: 40, z: -40 }, 0.5);
  assert.ok(near(Math.hypot(s.x, s.y - 64, s.z), 0.5));
  assert.ok(s.x > 0 && s.y < 64 && s.z < 0);
});

test("it blinks back when you get too far, but not again right away", () => {
  assert.equal(shouldBlink(BLINK_DISTANCE + 1, 1000, undefined), true);
  assert.equal(shouldBlink(BLINK_DISTANCE - 1, 1000, undefined), false);
  assert.equal(shouldBlink(150, 1000, 1000 - BLINK_COOLDOWN + 1), false);
  assert.equal(shouldBlink(150, 1000, 1000 - BLINK_COOLDOWN), true);
});

test("it reappears behind you more often than in front", () => {
  const rng = createRng(9);
  const heading = { x: 0.6, z: 0.8 };
  let behind = 0;
  for (let i = 0; i < 1000; i++) {
    const o = blinkOffset(heading, rng);
    const r = Math.hypot(o.x, o.z);
    assert.ok(r >= 45 && r <= 55, `radius ${r}`);
    const cos = (o.x * heading.x + o.z * heading.z) / r;
    const angle = (Math.acos(Math.max(-1, Math.min(1, cos))) * 180) / Math.PI;
    if (cos < 0) {
      behind++;
      assert.ok(angle >= 130 - 1e-6, `behind but ${angle}° from the heading`);
    } else {
      assert.ok(angle <= 40 + 1e-6, `in front but ${angle}° off`);
    }
  }
  assert.ok(behind >= 550 && behind <= 650, `behind ${behind}/1000`);
  // Sin dirección (parado): igual sale a 45-55 bloques.
  const still = blinkOffset({ x: 0, z: 0 }, rng);
  assert.ok(Math.hypot(still.x, still.z) >= 45);
});

test("it catches you closer when calm, from further when angry", () => {
  assert.equal(isCaught("normal", 1.7), true);
  assert.equal(isCaught("normal", 2.0), false);
  assert.equal(isCaught("enojado", 2.0), true);
  assert.equal(isCaught("enojado", 2.5), false);
});

test("it keeps its victim unless someone else is much closer", () => {
  const from = { x: 0, y: 64, z: 0 };
  const at = (x: number) => ({ x, y: 64, z: 0 });
  assert.equal(pickVictim([], from), undefined);
  assert.equal(pickVictim([{ id: "a", pos: at(30) }, { id: "b", pos: at(20) }], from), "b");
  assert.equal(pickVictim([{ id: "a", pos: at(30) }, { id: "b", pos: at(20) }], from, "a"), "a");
  assert.equal(pickVictim([{ id: "a", pos: at(30) }, { id: "b", pos: at(30 - VICTIM_SWITCH_MARGIN) }], from, "a"), "a");
  assert.equal(pickVictim([{ id: "a", pos: at(30) }, { id: "b", pos: at(30 - VICTIM_SWITCH_MARGIN - 1) }], from, "a"), "b");
  // La víctima se fue (otra dimensión, salió): el más cercano.
  assert.equal(pickVictim([{ id: "b", pos: at(70) }, { id: "c", pos: at(50) }], from, "a"), "c");
});

test("creative players get the scare but do not die; spectators are ignored", () => {
  for (const mode of ["survival", "Survival", "adventure", "Adventure"]) assert.equal(isKillable(mode), true, mode);
  for (const mode of ["creative", "Creative", "spectator", "Spectator"]) assert.equal(isKillable(mode), false, mode);
  for (const mode of ["survival", "adventure", "creative", "Creative"]) assert.equal(canBeChased(mode), true, mode);
  for (const mode of ["spectator", "Spectator"]) assert.equal(canBeChased(mode), false, mode);
});

test("the heart beats faster and louder as it gets closer", () => {
  assert.equal(heartbeatGap(200), 26);
  assert.equal(heartbeatGap(70), 26);
  assert.equal(heartbeatGap(6), 7);
  assert.equal(heartbeatGap(0), 7);
  assert.ok(heartbeatGap(38) > 7 && heartbeatGap(38) < 26);
  assert.ok(near(heartbeatVolume(200), 0.35));
  assert.ok(near(heartbeatVolume(0), 1));
  for (let d = 0; d < 100; d++) {
    assert.ok(Number.isInteger(heartbeatGap(d)), `gap at ${d}`);
    assert.ok(heartbeatGap(d + 1) >= heartbeatGap(d), `faster further away at ${d}`);
    assert.ok(heartbeatVolume(d + 1) <= heartbeatVolume(d), `louder further away at ${d}`);
    assert.ok(heartbeatVolume(d) >= 0.35 && heartbeatVolume(d) <= 1);
  }
});

test("the angry roar is loud even far away", () => {
  assert.equal(creatureVolume("normal", 5), 1);
  assert.equal(creatureVolume("enojado", 5), 1);
  assert.ok(creatureVolume("normal", 100) >= 0.3 - 1e-9);
  assert.equal(creatureVolume("normal", 111), 0);
  assert.equal(creatureVolume("normal", 150), 0);
  for (const d of [20, 60, 100, 150, 160]) assert.ok(creatureVolume("enojado", d) >= 0.8, `angry at ${d}`);
  assert.ok(creatureVolume("enojado", 60) > creatureVolume("normal", 60));
  for (let d = 0; d < 170; d++) {
    assert.ok(creatureVolume("normal", d + 1) <= creatureVolume("normal", d));
    assert.ok(creatureVolume("enojado", d + 1) <= creatureVolume("enojado", d));
  }
});

test("shaking stays gentle and only when it is close", () => {
  for (let d = 0; d < 40; d += 0.5) {
    assert.ok(proximityShake("normal", d) <= 0.22 + 1e-9);
    assert.ok(proximityShake("enojado", d) <= 0.32 + 1e-9);
  }
  assert.ok(near(proximityShake("normal", 2), 0.22));
  assert.ok(near(proximityShake("enojado", 3), 0.32));
  assert.equal(proximityShake("normal", 15), 0);
  assert.equal(proximityShake("enojado", 15), 0);
  assert.ok(proximityShake("normal", 8) > 0 && proximityShake("normal", 8) < 0.22);
});

test("the screen flickers more the closer it gets", () => {
  assert.equal(flickerChance("normal", 31), 0);
  assert.equal(flickerChance("enojado", 31), 0);
  assert.ok(near(flickerChance("normal", 4), 0.35));
  assert.ok(near(flickerChance("enojado", 2), 0.5));
  for (let d = 0; d < 40; d++) assert.ok(flickerChance("normal", d + 1) <= flickerChance("normal", d));
  assert.ok(flickerChance("enojado", 15) > flickerChance("normal", 15));
});

test("whispers and fake eyes come every few seconds, whispers more often when angry", () => {
  const rng = createRng(13);
  for (let i = 0; i < 300; i++) {
    const n = whisperGap("normal", rng);
    const a = whisperGap("enojado", rng);
    const d = decoyGap(rng);
    assert.ok(Number.isInteger(n) && n >= 200 && n <= 500, `normal ${n}`);
    assert.ok(Number.isInteger(a) && a >= 120 && a <= 300, `angry ${a}`);
    assert.ok(Number.isInteger(d) && d >= 300 && d <= 600, `decoy ${d}`);
  }
});

test("fake eyes open away from where it really is", () => {
  const rng = createRng(21);
  for (let i = 0; i < 500; i++) {
    const a = rng.next() * Math.PI * 2;
    const toward = { x: Math.cos(a), z: Math.sin(a) };
    const o = decoyOffset(toward, rng);
    const r = Math.hypot(o.x, o.z);
    assert.ok(r >= 15 && r <= 30, `distance ${r}`);
    const cos = (o.x * toward.x + o.z * toward.z) / r;
    const angle = (Math.acos(Math.max(-1, Math.min(1, cos))) * 180) / Math.PI;
    assert.ok(angle >= 70 - 1e-6, `only ${angle}° from the shadow`);
  }
});

test("far eyes are drawn close to you in its direction, near ones are not", () => {
  const eye = { x: 0, y: 70, z: 0 };
  assert.equal(phantomEyes(eye, { x: 0, y: 70, z: 15 }, CLEAR_VIEW.normal), undefined);
  assert.equal(phantomEyes(eye, { x: 0, y: 70, z: 22 }, CLEAR_VIEW.enojado), undefined);
  const far = phantomEyes(eye, { x: 30, y: 70, z: 40 }, CLEAR_VIEW.normal);
  assert.ok(far, "far eyes are drawn");
  assert.ok(near(len3({ x: far.at.x - eye.x, y: far.at.y - eye.y, z: far.at.z - eye.z }), PHANTOM_ANCHOR));
  assert.ok(near(far.at.x / far.at.z, 30 / 40), "in its direction");
  assert.ok(near(far.scale, PHANTOM_ANCHOR / 50), `scale ${far.scale}`);
  assert.ok(CLEAR_VIEW.enojado > CLEAR_VIEW.normal);
});

test("the countdown reads like a clock and glitches when it is near", () => {
  assert.equal(countdownLabel(2400), "2:00");
  assert.equal(countdownLabel(2399), "2:00");
  assert.equal(countdownLabel(2380), "1:59");
  assert.equal(countdownLabel(1400), "1:10");
  assert.equal(countdownLabel(1), "0:01");
  assert.equal(countdownLabel(0), "0:00");
  assert.equal(countdownLabel(-5), "0:00");
  assert.equal(glitchAmount(26), 0);
  assert.ok(near(glitchAmount(5), 0.5));
  assert.ok(near(glitchAmount(2), 0.5));
  assert.ok(glitchAmount(15) > 0 && glitchAmount(15) < 0.5);
  const rng = createRng(4);
  const text = "§cSobrevive §f1:47";
  assert.equal(glitchText(text, 0, rng), text);
  for (let i = 0; i < 50; i++) {
    const g = glitchText(text, 0.5, rng);
    assert.equal(visible(g).length, visible(text).length, g);
  }
  const g = glitchText("Sobrevive 1:47 Sobrevive 1:47", 0.5, rng);
  assert.notEqual(visible(g), "Sobrevive 1:47 Sobrevive 1:47");
  assert.equal(visible(g)[9], " ", "spaces stay");
});

test("the time of day comes back as if nothing happened", () => {
  assert.equal(restoredTimeOfDay(6000, 2700, true), 8700);
  assert.equal(restoredTimeOfDay(6000, 2700, false), 6000);
  assert.equal(restoredTimeOfDay(23000, 2700, true), 1700);
  assert.equal(restoredTimeOfDay(500, -40, true), 500);
  for (const [saved, elapsed] of [[0, 0], [23999, 1], [12000, 48000]] as const) {
    const t = restoredTimeOfDay(saved, elapsed, true);
    assert.ok(Number.isInteger(t) && t >= 0 && t < 24000, `${t}`);
  }
});

test("a saved blackout survives a reload and junk is ignored", () => {
  const saved: SavedBlackout = { kind: "enojado", timeOfDay: 6123, cycle: true, startedAt: 4567 };
  assert.deepEqual(parseBlackout(serializeBlackout(saved)), saved);
  assert.equal(parseBlackout(undefined), undefined);
  assert.equal(parseBlackout(42), undefined);
  assert.equal(parseBlackout("no es json"), undefined);
  assert.equal(parseBlackout(JSON.stringify({ ...saved, kind: "morado" })), undefined);
  assert.equal(parseBlackout(JSON.stringify({ ...saved, timeOfDay: "noche" })), undefined);
  assert.equal(parseBlackout(JSON.stringify({ ...saved, timeOfDay: 30000 })), undefined);
  assert.equal(parseBlackout(JSON.stringify({ ...saved, cycle: "sí" })), undefined);
  assert.equal(parseBlackout(JSON.stringify({ kind: "normal" })), undefined);
  assert.equal(parseBlackout("null"), undefined);
});

test("it tears through stone too, but respects the destruction setting", () => {
  assert.ok(near(shadowRipChance("piedra", "todo", 0), 0.95));
  assert.ok(near(shadowRipChance("metal", "todo", 1), 0.6));
  assert.ok(near(shadowRipChance("piedra", "todo", 5), 0.6), "radial is clamped");
  assert.equal(shadowRipChance("piedra", "naturaleza", 0), 0);
  assert.equal(shadowRipChance("madera", "naturaleza", 0), 0);
  assert.ok(near(shadowRipChance("tierra", "naturaleza", 0), 0.95));
  assert.ok(near(shadowRipChance("hojas", "naturaleza", 0.5), 0.775));
  for (const cat of ["piedra", "tierra", "hojas", "metal"] as const) assert.equal(shadowRipChance(cat, "nada", 0), 0);
});

test("more samples with higher quality and when angry", () => {
  assert.equal(shadowSamples("baja", "normal"), 6);
  assert.equal(shadowSamples("normal", "normal"), 10);
  assert.equal(shadowSamples("alta", "normal"), 14);
  assert.equal(shadowSamples("maxima", "normal"), 18);
  for (const q of ["baja", "normal", "alta", "maxima"] as const) {
    const angry = shadowSamples(q, "enojado");
    assert.ok(Number.isInteger(angry));
    assert.equal(angry, Math.round(shadowSamples(q, "normal") * 1.6), q);
  }
});

test("samples stay inside the ball, leaning forward", () => {
  const rng = createRng(31);
  const forward = { x: 0, y: 0, z: 1 };
  const radius = 3;
  let ahead = 0;
  for (let i = 0; i < 1000; i++) {
    const o = shadowSampleOffset(radius, forward, rng);
    assert.ok(len3({ x: o.x, y: o.y, z: o.z - 0.5 * radius }) <= radius + 1e-9, `outside ${JSON.stringify(o)}`);
    ahead += o.z;
  }
  assert.ok(ahead / 1000 > 0.3 * radius, `mean forward ${ahead / 1000}`);
});

test("debris flies outward, forward and up", () => {
  const rng = createRng(41);
  for (let i = 0; i < 300; i++) {
    const v = shadowDebrisVelocity({ x: 2, y: -1, z: 0 }, { x: 0, y: 0, z: 1 }, rng);
    assert.ok(v.x >= 0.35 && v.x <= 0.8, `out ${v.x}`);
    assert.ok(v.z >= 0.25 && v.z <= 0.55, `forward ${v.z}`);
    assert.ok(v.y >= 0.35 && v.y <= 0.8, `up ${v.y}`);
  }
  // Justo en el eje: igual sale para algún lado.
  const v = shadowDebrisVelocity({ x: 0, y: 1, z: 0 }, { x: 1, y: 0, z: 0 }, rng);
  assert.ok(Number.isFinite(v.x) && Number.isFinite(v.z) && v.y > 0);
});

test("the scare puts its face right in front of your eyes", () => {
  const eye = { x: 10, y: 65.62, z: -4 };
  const faceHeight = 3.2;
  const o = scarePosition(eye, { x: 0, y: 0, z: 1 }, faceHeight);
  assert.ok(near(o.x, 10) && near(o.y, 65.62 - faceHeight) && near(o.z, -4 + SCARE_DISTANCE));
  // Mirando hacia abajo y de lado: la cara sigue a 1.35 bloques sobre la línea de la mirada.
  const view = { x: 0.5, y: -0.5, z: Math.SQRT1_2 };
  const p = scarePosition(eye, view, faceHeight);
  const face = { x: p.x - eye.x, y: p.y + faceHeight - eye.y, z: p.z - eye.z };
  assert.ok(near(len3(face), SCARE_DISTANCE));
  assert.ok(near(face.x / SCARE_DISTANCE, 0.5) && near(face.y / SCARE_DISTANCE, -0.5));
  assert.equal(SCARE_DISTANCE, 1.35);
});
