/** Generador de números aleatorios intercambiable (Math.random en el juego, semilla fija en pruebas). */
export interface Rng {
  /** Número en [0, 1). */
  next(): number;
}

/** mulberry32: rápido y determinista. */
export function createRng(seed: number): Rng {
  let s = seed >>> 0;
  return {
    next() {
      s = (s + 0x6d2b79f5) >>> 0;
      let t = s;
      t = Math.imul(t ^ (t >>> 15), t | 1);
      t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    },
  };
}

export const mathRng: Rng = { next: () => Math.random() };

export function range(rng: Rng, min: number, max: number): number {
  return min + (max - min) * rng.next();
}

/** Entero en [min, max] (ambos incluidos). */
export function int(rng: Rng, min: number, max: number): number {
  return min + Math.floor(rng.next() * (max - min + 1));
}

export function chance(rng: Rng, p: number): boolean {
  return rng.next() < p;
}

export function pick<T>(rng: Rng, items: readonly T[]): T {
  if (items.length === 0) throw new Error("pick: lista vacía");
  return items[Math.floor(rng.next() * items.length)] as T;
}

/** Elige una clave con probabilidad proporcional a su peso (los pesos <= 0 nunca salen). */
export function weighted<K extends string>(rng: Rng, weights: Record<K, number>): K {
  const entries = (Object.entries(weights) as [K, number][]).filter(([, w]) => w > 0);
  if (entries.length === 0) throw new Error("weighted: sin pesos positivos");
  const total = entries.reduce((sum, [, w]) => sum + w, 0);
  let r = rng.next() * total;
  for (const [key, w] of entries) {
    if (r < w) return key;
    r -= w;
  }
  return entries[entries.length - 1]![0];
}
