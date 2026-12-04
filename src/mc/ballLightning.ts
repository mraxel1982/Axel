import { EntityDamageCause, MolangVariableMap, Player, world, type Dimension, type Vector3 } from "@minecraft/server";
import { ballExpired, steerBall, type BallState } from "../core/ball.ts";
import { int, mathRng, range } from "../core/random.ts";
import { QUALITY_MULTIPLIER, type Quality } from "../core/settings.ts";
import { IGNORED_ENTITIES, OUR_FAMILY, PARTICLES, SOUNDS } from "./constants.ts";
import { isUnloadedError, log, logError } from "./log.ts";
import { getSettings } from "./persist.ts";
import { distance, topBlockY } from "./players.ts";

/** La centella es un objeto del script (no una entidad): nada se queda guardado si se cierra el mundo. */
interface Ball {
  state: BallState;
  readonly dimId: string;
}

const balls: Ball[] = [];
/** Distancia a la que la centella "huele" a un jugador y lo empieza a seguir. */
const CHASE_RANGE = 20;
const TOUCH_RANGE = 1.2;

export function ballCount(): number {
  return balls.length;
}

export function clearBalls(): void {
  balls.length = 0;
}

export function spawnBall(dim: Dimension, pos: Vector3): void {
  balls.push({
    state: { pos: { ...pos }, vel: { x: 0, y: 0, z: 0 }, age: 0, life: int(mathRng, 400, 700) },
    dimId: dim.id,
  });
  dim.playSound(SOUNDS.centella, pos, { volume: 1 });
  log(`centella en ${pos.x.toFixed(1)} ${pos.y.toFixed(1)} ${pos.z.toFixed(1)}`);
}

/** Lugar para una centella cerca de un punto: flotando 1.5-3 bloques sobre el suelo. */
export function ballSpawnPoint(dim: Dimension, around: Vector3): Vector3 | undefined {
  const angle = range(mathRng, 0, Math.PI * 2);
  const r = range(mathRng, 8, 15);
  const x = around.x + Math.cos(angle) * r;
  const z = around.z + Math.sin(angle) * r;
  const top = topBlockY(dim, x, z);
  if (top === undefined) return undefined;
  return { x, y: top + 1 + range(mathRng, 1.5, 3), z };
}

function isSolid(dim: Dimension, pos: Vector3): boolean {
  try {
    const b = dim.getBlock(pos);
    return b !== undefined && !b.isAir && !b.isLiquid;
  } catch {
    return true; // fuera del mundo o sin cargar: tratarlo como pared
  }
}

function burst(dim: Dimension, pos: Vector3, quality: Quality, violent: boolean): void {
  const mul = QUALITY_MULTIPLIER[quality];
  const sparks = new MolangVariableMap();
  sparks.setFloat("variable.count", Math.round((violent ? 60 : 24) * mul));
  sparks.setFloat("variable.power", violent ? 1.4 : 0.8);
  dim.spawnParticle(PARTICLES.chispas, pos, sparks);
  const glow = new MolangVariableMap();
  glow.setFloat("variable.size", violent ? 3.5 : 2);
  dim.spawnParticle(PARTICLES.destello, pos, glow);
  const arcs = new MolangVariableMap();
  arcs.setFloat("variable.count", Math.round((violent ? 10 : 4) * mul));
  arcs.setFloat("variable.radius", violent ? 1.8 : 1);
  dim.spawnParticle(PARTICLES.arco, pos, arcs);
  dim.playSound(SOUNDS.chispa, pos, { volume: violent ? 1.6 : 0.9, pitch: violent ? 0.7 : 1.2 });
  if (violent) dim.playSound(SOUNDS.truenoCercano, pos, { volume: 0.5, pitch: 1.5 });
}

function explode(dim: Dimension, pos: Vector3, quality: Quality): void {
  burst(dim, pos, quality, true);
  // Con "rayos a jugadores" apagado, la centella tampoco lastima jugadores (solo mobs).
  const hurtPlayers = getSettings().rayosAJugadores;
  for (const e of dim.getEntities({ location: pos, maxDistance: 2.5, excludeTypes: IGNORED_ENTITIES, excludeFamilies: [OUR_FAMILY] })) {
    if (!e.isValid || (!hurtPlayers && e instanceof Player)) continue;
    e.applyDamage(4, { cause: EntityDamageCause.lightning });
  }
}

function tickBall(ball: Ball, now: number, quality: Quality): boolean {
  const dim = world.getDimension(ball.dimId);
  const pos = ball.state.pos;
  // Sigue al jugador más cercano, sin prisa.
  const near = dim.getPlayers({ location: pos, maxDistance: CHASE_RANGE, closest: 1 })[0];
  const target = near ? near.getHeadLocation() : undefined;
  let next = steerBall(ball.state, target, mathRng);
  // Flota: baja si no hay suelo cerca, sube si va rozando el piso.
  const floor = isSolid(dim, { x: next.pos.x, y: next.pos.y - 1.2, z: next.pos.z });
  const vy = next.vel.y + (floor ? 0.008 : -0.004);
  next = { ...next, vel: { ...next.vel, y: vy } };
  if (isSolid(dim, next.pos)) {
    // Rebota contra paredes en lugar de atravesarlas.
    next = { ...next, pos, vel: { x: -next.vel.x * 0.5, y: -next.vel.y * 0.5, z: -next.vel.z * 0.5 } };
  }
  ball.state = next;
  const at = next.pos;

  if (now % 2 === 0) dim.spawnParticle(PARTICLES.centellaNucleo, at);
  if (now % 3 === 0) dim.spawnParticle(PARTICLES.centellaAura, at);
  if (now % 9 === 0) {
    const arcs = new MolangVariableMap();
    arcs.setFloat("variable.count", 2);
    arcs.setFloat("variable.radius", 0.6);
    dim.spawnParticle(PARTICLES.arco, at, arcs);
  }
  if (now % 30 === 0) dim.playSound(SOUNDS.centella, at, { volume: 0.9, pitch: range(mathRng, 0.9, 1.1) });

  if (now % 2 === 0) {
    const touched = dim.getEntities({ location: at, maxDistance: TOUCH_RANGE, excludeTypes: IGNORED_ENTITIES });
    if (touched.length > 0 || (near && distance(near.getHeadLocation(), at) < TOUCH_RANGE)) {
      explode(dim, at, quality);
      return false;
    }
  }
  if (ballExpired(next)) {
    burst(dim, at, quality, false);
    return false;
  }
  return true;
}

/** Mueve y dibuja todas las centellas. Llamar cada tick. */
export function ballsTick(now: number, quality: Quality): void {
  for (let i = balls.length - 1; i >= 0; i--) {
    let alive = false;
    try {
      alive = tickBall(balls[i]!, now, quality);
    } catch (e) {
      // Si se fue a una zona sin cargar, simplemente se desvanece.
      if (!isUnloadedError(e)) logError("centella", e);
    }
    if (!alive) balls.splice(i, 1);
  }
}
