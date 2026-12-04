/**
 * Líder escalonado: reparte los segmentos de un rayo en `frames` cuadros según la altura de su
 * extremo superior, para dibujarlo bajando por partes antes de la descarga brillante.
 * Devuelve, por cuadro, los índices de los segmentos que aparecen en ese cuadro.
 */
export function leaderFrames(tops: readonly number[], startY: number, groundY: number, frames: number): number[][] {
  const out: number[][] = Array.from({ length: frames }, () => []);
  const span = Math.max(1e-6, startY - groundY);
  tops.forEach((top, i) => {
    const f = Math.floor(((startY - top) / span) * frames);
    out[Math.max(0, Math.min(frames - 1, f))]!.push(i);
  });
  return out;
}

/** Ticks que tarda el líder en bajar antes de la descarga brillante. */
export const LEADER_FRAMES = 5;
