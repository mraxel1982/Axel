import type { Vec3 } from "./bolt.ts";
import { range, type Rng } from "./random.ts";

/** Centella (rayo en bola): flota, deambula y se acerca poco a poco a su objetivo. */
export interface BallState {
  readonly pos: Vec3;
  readonly vel: Vec3;
  readonly age: number;
  readonly life: number;
}

export interface BallTuning {
  /** Bloques por tick. */
  maxSpeed: number;
  accel: number;
  wander: number;
}

const TUNING: BallTuning = { maxSpeed: 0.12, accel: 0.012, wander: 0.02 };

export function steerBall(b: BallState, target: Vec3 | undefined, rng: Rng, t: BallTuning = TUNING): BallState {
  let vx = b.vel.x + range(rng, -t.wander, t.wander);
  let vy = b.vel.y + range(rng, -t.wander, t.wander) * 0.5;
  let vz = b.vel.z + range(rng, -t.wander, t.wander);
  if (target) {
    const dx = target.x - b.pos.x;
    const dy = target.y - b.pos.y;
    const dz = target.z - b.pos.z;
    const d = Math.hypot(dx, dy, dz);
    if (d > 1e-6) {
      vx += (dx / d) * t.accel;
      vy += (dy / d) * t.accel;
      vz += (dz / d) * t.accel;
    }
  }
  const s = Math.hypot(vx, vy, vz);
  if (s > t.maxSpeed) {
    const k = t.maxSpeed / s;
    vx *= k;
    vy *= k;
    vz *= k;
  }
  return {
    pos: { x: b.pos.x + vx, y: b.pos.y + vy, z: b.pos.z + vz },
    vel: { x: vx, y: vy, z: vz },
    age: b.age + 1,
    life: b.life,
  };
}

export function ballExpired(b: BallState): boolean {
  return b.age >= b.life;
}
