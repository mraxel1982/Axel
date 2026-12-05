import { MolangVariableMap, system, type Vector3 } from "@minecraft/server";
import { segmentParticle, type BoltSegment } from "../core/bolt.ts";
import { splitForEmitter } from "../core/clouds.ts";
import { restrikeDelays } from "../core/lightningFx.ts";
import { mathRng } from "../core/random.ts";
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

/** En Máxima los rayos son más gruesos y tienen un resplandor más ancho alrededor del canal. */
const QUALITY_WIDTH: Readonly<Record<Quality, number>> = { baja: 1, normal: 1, alta: 1, maxima: 1.4 };

export interface DrawOptions {
  /**
   * Quien lo ve (solo para rayos que ve un jugador): los segmentos lejanos se crean desde un
   * emisor cercano y la partícula se corre el resto (si no, no se ven).
   */
  readonly near?: Vector3;
  /** Segundos que dura cada segmento (si no, el del estilo). */
  readonly life?: number;
}

export function drawBolt(
  target: ParticleTarget,
  segments: readonly BoltSegment[],
  style: BoltStyle,
  quality: Quality,
  alphaScale = 1,
  opts: DrawOptions = {},
): void {
  const s = STYLES[style];
  const widthMul = QUALITY_WIDTH[quality];
  for (const seg of segments) {
    const p = segmentParticle(seg);
    if (p.halfLength < 0.02) continue;
    const vars = new MolangVariableMap();
    vars.setFloat("variable.dx", p.dir.x);
    vars.setFloat("variable.dy", p.dir.y);
    vars.setFloat("variable.dz", p.dir.z);
    vars.setFloat("variable.len", p.halfLength);
    vars.setFloat("variable.width", seg.width * s.width * widthMul);
    vars.setFloat("variable.life", opts.life ?? s.life * (seg.branch ? 0.75 : 1));
    vars.setFloat("variable.alpha", s.alpha * alphaScale);
    let at: Vector3 = p.center;
    if (opts.near) {
      const split = splitForEmitter(p.center.x - opts.near.x, p.center.z - opts.near.z);
      at = { x: opts.near.x + split.ex, y: p.center.y, z: opts.near.z + split.ez };
      vars.setFloat("variable.ox", split.ox);
      vars.setFloat("variable.oz", split.oz);
    }
    try {
      target.spawnParticle(PARTICLES.rayoNucleo, at, vars);
      // El halo azul es lo más caro: en calidad baja solo en el canal principal.
      if (quality !== "baja" || !seg.branch) target.spawnParticle(PARTICLES.rayoHalo, at, vars);
      if (quality === "maxima" && !seg.branch) {
        // Resplandor ancho y suave alrededor del canal principal.
        vars.setFloat("variable.width", seg.width * s.width * widthMul * 2.2);
        vars.setFloat("variable.alpha", s.alpha * alphaScale * 0.5);
        target.spawnParticle(PARTICLES.rayoHalo, at, vars);
      }
    } catch {
      // Segmento en un chunk sin cargar o fuera del mundo: se omite y se sigue con el resto.
    }
  }
}

/**
 * Un rayo real parpadea: varias descargas de retorno por el mismo canal. Se dibuja completo y
 * luego el canal principal se vuelve a encender 2-3 veces en ~0.4 s; `onRestrike` se llama en
 * cada re-descarga (para su destello).
 */
export function drawFlickeringBolt(
  target: ParticleTarget,
  segments: readonly BoltSegment[],
  style: BoltStyle,
  quality: Quality,
  onRestrike?: (i: number) => void,
  opts: DrawOptions = {},
): void {
  drawBolt(target, segments, style, quality, 1, opts);
  if (quality === "baja") return;
  const main = segments.filter((s) => !s.branch);
  restrikeDelays(mathRng).forEach((delay, i) => {
    system.runTimeout(
      guard("rayo:parpadeo", () => {
        if (target.isValid === false) return;
        drawBolt(target, main, style, quality, 0.9 - i * 0.18, opts);
        onRestrike?.(i);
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
