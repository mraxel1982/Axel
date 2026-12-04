import { Player, system, type Dimension, type Vector3 } from "@minecraft/server";
import { isIntensity } from "../core/intensity.ts";
import { ballSpawnPoint, spawnBall } from "./ballLightning.ts";
import { findRod } from "./lightningRods.ts";
import { guard, log } from "./log.ts";
import { forceNaturalNow } from "./natural.ts";
import { getSettings } from "./persist.ts";
import { overworld, topBlockY } from "./players.ts";
import { storm, stormStatus } from "./storm.ts";
import { performStrike } from "./strike.ts";

/**
 * Comandos de prueba (requieren permisos de operador):
 *   /scriptevent desastres:tormenta <debil|fuerte|extrema|detener|estado|saltar>
 *   /scriptevent desastres:rayo [x y z]
 *   /scriptevent desastres:centella [x y z]
 *   /scriptevent desastres:natural ahora
 */

function reply(source: unknown, text: string): void {
  log(text);
  if (source instanceof Player) source.sendMessage(`§b[Desastres]§r ${text}`);
}

function parseXYZ(message: string): Vector3 | undefined {
  const parts = message.trim().split(/\s+/).map(Number);
  if (parts.length !== 3 || parts.some((n) => !Number.isFinite(n))) return undefined;
  return { x: parts[0]!, y: parts[1]!, z: parts[2]! };
}

/** Dónde actuar: coordenadas dadas, o frente a quien ejecutó el comando, o el primer jugador. */
function placeFor(source: unknown, message: string): { dim: Dimension; at: Vector3 } | undefined {
  const xyz = parseXYZ(message);
  if (xyz) return { dim: source instanceof Player ? source.dimension : overworld(), at: xyz };
  const player = source instanceof Player ? source : overworld().getPlayers()[0];
  if (!player) return undefined;
  const view = player.getViewDirection();
  const x = player.location.x + view.x * 12;
  const z = player.location.z + view.z * 12;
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
      } else if (arg === "saltar") {
        reply(source, storm.skipWarning() ? "aviso saltado: llega la tormenta" : "no hay aviso que saltar");
      } else if (arg === "detener") {
        storm.stop("detenida");
        reply(source, "tormenta detenida");
      } else {
        reply(source, `estado: ${stormStatus()}`);
      }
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
