import { system, type Dimension, type Player, type Vector3 } from "@minecraft/server";
import { mathRng, range } from "../core/random.ts";
import { strikeFeedback, thunderDelayTicks, thunderVolume } from "../core/targeting.ts";
import { SOUNDS } from "./constants.ts";
import { guard } from "./log.ts";
import { distance, shelterOf } from "./players.ts";

/** Más allá de esto no se oye ni se ve nada del rayo. */
const MAX_HEAR_DISTANCE = 220;
/** El sonido se coloca cerca del jugador, en la dirección del rayo (así se oye de qué lado viene). */
const SOUND_ANCHOR_DISTANCE = 10;

function flash(player: Player, strength: number): void {
  player.camera.fade({
    fadeColor: { red: 1, green: 1, blue: 1 },
    fadeTime: { fadeInTime: 0.02, holdTime: 0.04 + 0.08 * strength, fadeOutTime: 0.3 + 0.5 * strength },
  });
}

/** Temblor de cámara (comando vanilla). */
export function shake(player: Player, intensity: number, seconds: number): void {
  try {
    player.runCommand(`camerashake add @s ${intensity.toFixed(2)} ${seconds.toFixed(2)} positional`);
  } catch {
    // Sin temblor si el comando no está disponible.
  }
}

/** Punto cercano al jugador en la dirección de `source`: así se oye de qué lado viene el sonido. */
export function soundAnchor(player: Player, source: Vector3): Vector3 {
  const p = player.location;
  const d = distance(p, source);
  if (d <= SOUND_ANCHOR_DISTANCE) return source;
  const k = SOUND_ANCHOR_DISTANCE / d;
  return { x: p.x + (source.x - p.x) * k, y: p.y + (source.y - p.y) * k, z: p.z + (source.z - p.z) * k };
}

/** Trueno con retraso real: primero la luz, luego el sonido. */
export function playThunder(player: Player, source: Vector3, opts: { close: boolean; muffled: boolean; boost?: number }): void {
  const d = distance(player.location, source);
  const delay = thunderDelayTicks(d);
  const volume = Math.min(1.6, thunderVolume(d) * (opts.boost ?? 1) * (opts.muffled ? 0.35 : 1));
  const sound = opts.close ? SOUNDS.truenoCercano : SOUNDS.truenoLejano;
  const pitch = range(mathRng, 0.82, 1.08);
  const play = (): void => {
    if (!player.isValid) return;
    player.playSound(sound, { location: soundAnchor(player, source), volume, pitch });
  };
  if (delay <= 0) play();
  else system.runTimeout(guard("trueno", play), delay);
}

/** Destello, temblor y trueno para cada jugador según su distancia al impacto. */
export function strikeFeedbackAll(dim: Dimension, impact: Vector3, big: boolean): void {
  const now = system.currentTick;
  for (const player of dim.getPlayers()) {
    const d = distance(player.location, impact);
    if (d > MAX_HEAR_DISTANCE) continue;
    const underground = shelterOf(player, now).shelter.underground;
    // Un rayo gigante se siente como si estuviera más cerca.
    const fb = strikeFeedback(big ? d * 0.5 : d);
    if (!underground) {
      if (fb.flash) flash(player, big ? 1 : Math.max(0.3, 1 - d / 16));
      if (fb.shake > 0) shake(player, big ? fb.shake * 1.5 : fb.shake, big ? 0.9 : 0.45);
    }
    playThunder(player, impact, { close: fb.crack, muffled: underground, boost: big ? 1.4 : 1 });
  }
}
