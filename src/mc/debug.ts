import { Player, system, type Dimension, type Vector3 } from "@minecraft/server";
import { PROFILES, isIntensity } from "../core/intensity.ts";
import { MAX_TORNADOES } from "../core/tornado.ts";
import { phaseLabel } from "../core/hud.ts";
import { rollKind } from "../core/blackout.ts";
import { mathRng } from "../core/random.ts";
import { ballSpawnPoint, spawnBall } from "./ballLightning.ts";
import { blackout } from "./blackout.ts";
import { debrisCount, launchedCount } from "./debris.ts";
import { findRod } from "./lightningRods.ts";
import { guard, log } from "./log.ts";
import { forceNaturalNow } from "./natural.ts";
import { orphansRemoved } from "./orphans.ts";
import { getSettings } from "./persist.ts";
import { overworld, topBlockY } from "./players.ts";
import { storm, stormStatus } from "./storm.ts";
import { performStrike } from "./strike.ts";
import { previewAfterStorm, previewRainWall } from "./sky.ts";
import { forcePowerFlashes, spawnTornado } from "./tornado.ts";

/**
 * Comandos de prueba (requieren permisos de operador):
 *   /scriptevent desastres:tormenta <debil|fuerte|extrema|detener|estado|adelantar|saltar|oleada>
 *   /scriptevent desastres:tornado [x y z]
 *   /scriptevent desastres:granizo
 *   /scriptevent desastres:rayo [x y z]
 *   /scriptevent desastres:centella [x y z]
 *   /scriptevent desastres:natural ahora
 *   /scriptevent desastres:efecto <transformador|arcoiris|pared>
 *   /scriptevent desastres:apagon [normal|enojado|parar|estado]
 */

/** El tornado del comando baja a esta distancia frente al jugador. */
const TORNADO_AHEAD = 28;

function reply(source: unknown, text: string): void {
  log(text);
  if (source instanceof Player) source.sendMessage(`§b[Desastres]§r ${text}`);
}

function parseXYZ(message: string): Vector3 | undefined {
  const parts = message.trim().split(/\s+/).map(Number);
  if (parts.length !== 3 || parts.some((n) => !Number.isFinite(n))) return undefined;
  return { x: parts[0]!, y: parts[1]!, z: parts[2]! };
}

/** Quien ejecutó el comando, o el primer jugador del mundo normal. */
function playerFor(source: unknown): Player | undefined {
  return source instanceof Player ? source : overworld().getPlayers()[0];
}

/** Dónde actuar: coordenadas dadas, o frente a quien ejecutó el comando, o el primer jugador. */
function placeFor(source: unknown, message: string, ahead = 12): { dim: Dimension; at: Vector3 } | undefined {
  const xyz = parseXYZ(message);
  if (xyz) return { dim: source instanceof Player ? source.dimension : overworld(), at: xyz };
  const player = playerFor(source);
  if (!player) return undefined;
  const view = player.getViewDirection();
  const flat = Math.hypot(view.x, view.z) || 1;
  const x = player.location.x + (view.x / flat) * ahead;
  const z = player.location.z + (view.z / flat) * ahead;
  const top = topBlockY(player.dimension, x, z);
  if (top === undefined) return undefined;
  return { dim: player.dimension, at: { x: Math.floor(x) + 0.5, y: top + 1, z: Math.floor(z) + 0.5 } };
}

function handle(id: string, message: string, source: unknown): void {
  const arg = message.trim().toLowerCase();
  switch (id) {
    case "desastres:tormenta":
      if (isIntensity(arg)) {
        storm.start(arg, "debug");
        reply(source, `tormenta ${arg}: ${stormStatus()}`);
      } else if (arg === "adelantar") {
        const phase = storm.advancePhase();
        reply(source, phase ? `fase adelantada: ${phase === "terminada" ? "fin" : phaseLabel(phase)}` : "no hay tormenta");
      } else if (arg === "saltar") {
        reply(source, storm.skipToStorm() ? "saltado a la tormenta" : "no hay tormenta");
      } else if (arg === "oleada") {
        reply(source, storm.forceWave(source instanceof Player ? source : undefined));
      } else if (arg === "detener") {
        storm.stop("detenida");
        reply(source, "tormenta detenida");
      } else {
        reply(source, `estado: ${stormStatus()} · escombros ${debrisCount()}/${launchedCount()} · huérfanos borrados ${orphansRemoved()}`);
      }
      return;
    case "desastres:tornado": {
      const anchor = playerFor(source);
      const place = placeFor(source, message, TORNADO_AHEAD);
      if (!anchor || !place) return reply(source, "tornado: no hay dónde (da coordenadas x y z)");
      // Un tornado a mano persigue como los de la tormenta que haya (sin tormenta, como en la Extrema).
      const chase = PROFILES[storm.intensity() ?? "extrema"].tornadoChase;
      const ok = spawnTornado(place.dim, place.at, anchor, { chase });
      reply(source, ok ? `tornado en ${place.at.x.toFixed(1)} ${place.at.z.toFixed(1)}` : `tornado: no se pudo (solo en el mundo normal, en un lugar cargado y máximo ${MAX_TORNADOES})`);
      return;
    }
    case "desastres:granizo":
      reply(source, storm.forceHail() ? "granizo por 30 s" : "granizo: no hay tormenta");
      return;
    case "desastres:rayo": {
      const place = placeFor(source, message);
      if (!place) return reply(source, "rayo: no hay dónde (da coordenadas x y z)");
      const s = getSettings();
      // Igual que en la tormenta: un pararrayos cercano desvía el rayo.
      const rod = findRod(place.dim, { x: place.at.x, y: place.at.y - 1, z: place.at.z });
      if (rod) {
        performStrike(place.dim, { x: rod.x + 0.5, y: rod.y + 1, z: rod.z + 0.5 }, { terrain: false, absorbed: true, quality: s.calidad });
        reply(source, `rayo desviado al pararrayos en ${rod.x} ${rod.y} ${rod.z}`);
        return;
      }
      performStrike(place.dim, place.at, { terrain: s.danoTerreno, quality: s.calidad });
      reply(source, `rayo en ${place.at.x.toFixed(1)} ${place.at.y.toFixed(1)} ${place.at.z.toFixed(1)}`);
      return;
    }
    case "desastres:centella": {
      const place = placeFor(source, message);
      const at = place && (parseXYZ(message) ? place.at : ballSpawnPoint(place.dim, place.at));
      if (!place || !at) return reply(source, "centella: no hay dónde (da coordenadas x y z)");
      spawnBall(place.dim, at);
      return;
    }
    case "desastres:efecto": {
      const player = playerFor(source);
      if (!player) return reply(source, "efecto: no hay jugador");
      if (arg === "transformador") {
        const n = forcePowerFlashes(placeFor(source, "", 16)?.at);
        reply(source, n > 0 ? `destellos en ${n} tornados` : "destellos frente al jugador");
      } else if (arg === "arcoiris") {
        reply(source, previewAfterStorm(player, system.currentTick) ? "arcoíris y rayos de sol" : "arcoíris: solo de día");
      } else if (arg === "pared") {
        previewRainWall(player, system.currentTick);
        reply(source, "pared de lluvia enfrente");
      } else {
        reply(source, "efecto: transformador, arcoiris o pared");
      }
      return;
    }
    case "desastres:apagon":
      if (arg === "parar") {
        if (!blackout.isActive()) return reply(source, "apagón: no hay");
        blackout.stop("comando");
        reply(source, "apagón detenido");
      } else if (arg === "estado") {
        reply(source, blackout.status());
      } else if (arg === "" || arg === "normal" || arg === "enojado") {
        reply(source, blackout.start(arg === "" ? rollKind(mathRng) : arg, "comando"));
      } else {
        reply(source, "apagón: normal, enojado, parar o estado");
      }
      return;
    case "desastres:natural":
      if (arg === "ahora") {
        forceNaturalNow();
        reply(source, "la tormenta natural llegará en la próxima revisión (máx. 10 s)");
      }
      return;
    default:
  }
}

export function registerDebugCommands(): void {
  system.afterEvents.scriptEventReceive.subscribe(
    guard("comando", (ev) => {
      if (!ev.id.startsWith("desastres:")) return;
      handle(ev.id, ev.message, ev.sourceEntity);
    }),
    { namespaces: ["desastres"] },
  );
}
