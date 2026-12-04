import { GameMode, world, type Dimension, type Player, type Vector3 } from "@minecraft/server";
import { classifyShelter, type Shelter } from "../core/environment.ts";

interface ShelterCache {
  readonly tick: number;
  readonly shelter: Shelter;
  /** Altura del bloque más alto de la columna (o undefined). */
  readonly topY: number | undefined;
}

const cache = new Map<string, ShelterCache>();

export function overworld(): Dimension {
  return world.getDimension("overworld");
}

/** Altura del bloque más alto en (x, z), o undefined si la columna no está cargada o está vacía. */
export function topBlockY(dim: Dimension, x: number, z: number): number | undefined {
  try {
    return dim.getTopmostBlock({ x: Math.floor(x), z: Math.floor(z) })?.location.y;
  } catch {
    return undefined;
  }
}

/** ¿El jugador tiene techo? ¿Está bajo tierra? (se recalcula cada 10 ticks como máximo). */
export function shelterOf(player: Player, now: number): ShelterCache {
  const c = cache.get(player.id);
  if (c && now - c.tick < 10) return c;
  const head = player.getHeadLocation();
  const topY = topBlockY(player.dimension, head.x, head.z);
  const fresh = { tick: now, shelter: classifyShelter(head.y, topY), topY };
  cache.set(player.id, fresh);
  return fresh;
}

export function forgetPlayerShelter(id: string): void {
  cache.delete(id);
}

/** Survival o aventura: puede recibir daño. */
export function isVulnerable(player: Player): boolean {
  const mode = player.getGameMode();
  return mode === GameMode.Survival || mode === GameMode.Adventure;
}

export function distance(a: Vector3, b: Vector3): number {
  return Math.hypot(a.x - b.x, a.y - b.y, a.z - b.z);
}
