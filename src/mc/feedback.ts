import { system, type Dimension, type Player, type Vector3 } from "@minecraft/server";
import { skyFlash } from "../core/lightningFx.ts";
import { mathRng, range } from "../core/random.ts";
import { strikeFeedback, thunderDelayTicks, thunderVolume } from "../core/targeting.ts";
import { SOUNDS } from "./constants.ts";
import { guard } from "./log.ts";
import { distance, shelterOf } from "./players.ts";

/** Más allá de esto no se oye ni se ve nada del rayo. */
const MAX_HEAR_DISTANCE = 220;
/** El sonido se coloca cerca del jugador, en la dirección del rayo (así se oye de qué lado viene). */
const SOUND_ANCHOR_DISTANCE = 10;

/** Hasta aquí las re-descargas también vuelven a iluminar la pantalla. */
const RESTRIKE_FLASH_DISTANCE = 32;
/** Retraso (ticks) y giro (grados) de las dos colas del trueno que rueda por el cielo. */
const ROLL_TAILS: readonly { readonly delay: number; readonly sign: number; readonly volume: number }[] = [
  { delay: 12, sign: 1, volume: 0.55 },
  { delay: 26, sign: -1, volume: 0.4 },
];

/**
 * Destello en el cielo de un rayo a `d` bloques: blanco cerca, gris azulado tenue lejos, nada a
 * más de 150. `boost` alarga el destello (rayo gigante).
 */
export function skyFlashFor(player: Player, d: number, boost = 1): void {
  const f = skyFlash(d);
  if (!f) return;
  try {
    player.camera.fade({
      fadeColor: { red: f.r, green: f.g, blue: f.b },
      fadeTime: { fadeInTime: 0.02, holdTime: f.hold * boost, fadeOutTime: (f.hold > 0 ? 0.45 : 0.22) * boost },
    });
  } catch {
    // Sin destello si la cámara no está disponible.
  }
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

/** `source` girado alrededor del jugador (para que el trueno ruede de un lado del cielo al otro). */
function rotatedAround(player: Player, source: Vector3, degrees: number): Vector3 {
  const p = player.location;
  const a = (degrees * Math.PI) / 180;
  const dx = source.x - p.x;
  const dz = source.z - p.z;
  return { x: p.x + dx * Math.cos(a) - dz * Math.sin(a), y: source.y, z: p.z + dx * Math.sin(a) + dz * Math.cos(a) };
}

/**
 * Trueno con retraso real: primero la luz, luego el sonido. Después del golpe, dos colas graves
 * ruedan por el cielo (a 0.6 s y 1.3 s, giradas 35-70° a un lado y al otro).
 */
export function playThunder(player: Player, source: Vector3, opts: { close: boolean; muffled: boolean; boost?: number }): void {
  const d = distance(player.location, source);
  const delay = thunderDelayTicks(d);
  const volume = Math.min(1.6, thunderVolume(d) * (opts.boost ?? 1) * (opts.muffled ? 0.35 : 1));
  const sound = opts.close ? SOUNDS.truenoCercano : SOUNDS.truenoLejano;
  const pitch = range(mathRng, 0.82, 1.08);
  const first = range(mathRng, 0, 1) < 0.5 ? 1 : -1;
  const play = (): void => {
    if (!player.isValid) return;
    player.playSound(sound, { location: soundAnchor(player, source), volume, pitch });
    for (const tail of ROLL_TAILS) {
      const degrees = tail.sign * first * range(mathRng, 35, 70);
      system.runTimeout(
        guard("trueno:cola", () => {
          if (!player.isValid) return;
          const at = soundAnchor(player, rotatedAround(player, source, degrees));
          player.playSound(SOUNDS.truenoLejano, { location: at, volume: volume * tail.volume, pitch: pitch * range(mathRng, 0.78, 0.9) });
        }),
        tail.delay,
      );
    }
  };
  if (delay <= 0) play();
  else system.runTimeout(guard("trueno", play), delay);
}

/** Destello del cielo, temblor y trueno para cada jugador según su distancia al impacto. */
export function strikeFeedbackAll(dim: Dimension, impact: Vector3, big: boolean): void {
  const now = system.currentTick;
  for (const player of dim.getPlayers()) {
    const d = distance(player.location, impact);
    if (d > MAX_HEAR_DISTANCE) continue;
    const underground = shelterOf(player, now).shelter.underground;
    // Un rayo gigante se siente como si estuviera más cerca.
    const felt = big ? d * 0.5 : d;
    const fb = strikeFeedback(felt);
    if (!underground) {
      skyFlashFor(player, felt, big ? 1.6 : 1);
      if (fb.shake > 0) shake(player, big ? fb.shake * 1.5 : fb.shake, big ? 0.9 : 0.45);
    }
    playThunder(player, impact, { close: fb.crack, muffled: underground, boost: big ? 1.4 : 1 });
  }
}

/** Cada re-descarga vuelve a iluminar la pantalla de quien está cerca (a cielo abierto o bajo techo). */
export function restrikeFlashAll(dim: Dimension, impact: Vector3, big: boolean): void {
  const now = system.currentTick;
  for (const player of dim.getPlayers()) {
    const d = distance(player.location, impact) * (big ? 0.5 : 1);
    if (d > RESTRIKE_FLASH_DISTANCE || shelterOf(player, now).shelter.underground) continue;
    skyFlashFor(player, d, 0.7);
  }
}
