import type { Vector3 } from "@minecraft/server";

/** Núcleos de Tormenta cargados (se reportan solos con su onTick cada 10 ticks). */
export interface CoreInfo {
  readonly key: string;
  readonly dimId: string;
  readonly location: Vector3;
  readonly seen: number;
}

const cores = new Map<string, CoreInfo>();
/** Si un núcleo deja de reportarse (roto o fuera de distancia), se olvida. */
const STALE_TICKS = 40;

export function coreKey(dimId: string, l: Vector3): string {
  return `${dimId}|${l.x}|${l.y}|${l.z}`;
}

export function registerCore(dimId: string, location: Vector3, now: number): void {
  const key = coreKey(dimId, location);
  cores.set(key, { key, dimId, location: { x: location.x, y: location.y, z: location.z }, seen: now });
}

export function getActiveCores(now: number): CoreInfo[] {
  const out: CoreInfo[] = [];
  for (const [key, c] of cores) {
    if (now - c.seen > STALE_TICKS) cores.delete(key);
    else out.push(c);
  }
  return out;
}
