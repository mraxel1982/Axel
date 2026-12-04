import { MolangVariableMap, system, type Vector3 } from "@minecraft/server";
import { segmentParticle, type BoltSegment } from "../core/bolt.ts";
import type { Quality } from "../core/settings.ts";
import { PARTICLES } from "./constants.ts";
import { guard } from "./log.ts";

export type BoltStyle = "suelo" | "nube" | "gigante";

/** Quien dibuja: una dimensión (lo ven todos) o un jugador (solo él). */
export interface ParticleTarget {
  spawnParticle(effectName: string, location: Vector3, molangVariables?: MolangVariableMap): void;
  readonly isValid?: boolean;
}

interface StyleInfo {
  readonly width: number;
  readonly life: number;
  readonly alpha: number;
}

const STYLES: Readonly<Record<BoltStyle, StyleInfo>> = {
  suelo: { width: 1, life: 0.34, alpha: 1 },
  nube: { width: 0.75, life: 0.26, alpha: 0.85 },
  gigante: { width: 2.4, life: 0.6, alpha: 1 },
};

export function drawBolt(
  target: ParticleTarget,
  segments: readonly BoltSegment[],
  style: BoltStyle,
  quality: Quality,
  alphaScale = 1,
): void {
  const s = STYLES[style];
  for (const seg of segments) {
    const p = segmentParticle(seg);
    if (p.halfLength < 0.02) continue;
    const vars = new MolangVariableMap();
    vars.setFloat("variable.dx", p.dir.x);
    vars.setFloat("variable.dy", p.dir.y);
    vars.setFloat("variable.dz", p.dir.z);
    vars.setFloat("variable.len", p.halfLength);
    vars.setFloat("variable.width", seg.width * s.width);
    vars.setFloat("variable.life", s.life * (seg.branch ? 0.75 : 1));
    vars.setFloat("variable.alpha", s.alpha * alphaScale);
    try {
      target.spawnParticle(PARTICLES.rayoNucleo, p.center, vars);
      // El halo azul es lo más caro: en calidad baja solo en el canal principal.
      if (quality !== "baja" || !seg.branch) target.spawnParticle(PARTICLES.rayoHalo, p.center, vars);
    } catch {
      // Segmento en un chunk sin cargar o fuera del mundo: se omite y se sigue con el resto.
    }
  }
}

/**
 * Un rayo real parpadea: varias descargas de retorno por el mismo canal.
 * Se dibuja completo y luego se repite el canal principal un par de veces.
 */
export function drawFlickeringBolt(
  target: ParticleTarget,
  segments: readonly BoltSegment[],
  style: BoltStyle,
  quality: Quality,
): void {
  drawBolt(target, segments, style, quality);
  if (quality === "baja") return;
  const main = segments.filter((s) => !s.branch);
  const repeats = style === "gigante" || quality === "alta" ? [3, 7, 11] : [3, 7];
  repeats.forEach((delay, i) => {
    system.runTimeout(
      guard("rayo:parpadeo", () => {
        if (target.isValid === false) return;
        drawBolt(target, main, style, quality, 0.85 - i * 0.2);
      }),
      delay,
    );
  });
}

/**
 * Líder escalonado: tramos tenues y delgados que bajan antes de la descarga. `life` (segundos) es
 * lo que falta para la descarga brillante, para que no se apaguen antes.
 */
export function drawLeader(target: ParticleTarget, segments: readonly BoltSegment[], life: number): void {
  for (const seg of segments) {
    const p = segmentParticle(seg);
    if (p.halfLength < 0.02) continue;
    const vars = new MolangVariableMap();
    vars.setFloat("variable.dx", p.dir.x);
    vars.setFloat("variable.dy", p.dir.y);
    vars.setFloat("variable.dz", p.dir.z);
    vars.setFloat("variable.len", p.halfLength);
    vars.setFloat("variable.life", life);
    vars.setFloat("variable.alpha", seg.branch ? 0.45 : 0.8);
    try {
      target.spawnParticle(PARTICLES.lider, p.center, vars);
    } catch {
      // Tramo en un chunk sin cargar: se omite.
    }
  }
}
