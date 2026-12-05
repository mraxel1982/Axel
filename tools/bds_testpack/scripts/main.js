// Solo para pruebas en el servidor: crea jugadores simulados (necesita "Beta APIs" en el mundo).
import { system, world } from "@minecraft/server";
import { spawnSimulatedPlayer } from "@minecraft/server-gametest";

const sims = [];
let fleeing;

function flee(speed) {
  const shadow = world.getDimension("overworld").getEntities({ type: "desastres:apagon" })[0];
  if (!shadow) return;
  for (const p of sims) {
    try {
      const h = p.getComponent("minecraft:health");
      if (!p.isValid || (h && h.currentValue <= 0)) continue;
      const dx = p.location.x - shadow.location.x;
      const dz = p.location.z - shadow.location.z;
      const d = Math.hypot(dx, dz) || 1;
      p.teleport({ x: p.location.x + (dx / d) * speed, y: p.location.y, z: p.location.z + (dz / d) * speed });
    } catch {
      // Se fue.
    }
  }
}

system.afterEvents.scriptEventReceive.subscribe(
  (ev) => {
    try {
      if (ev.id === "prueba:jugador") {
        const [modo, x, y, z] = ev.message.trim().split(/\s+/);
        const loc = { dimension: world.getDimension("overworld"), x: Number(x), y: Number(y), z: Number(z) };
        const p = spawnSimulatedPlayer(loc, `Prueba${sims.length + 1}`, modo === "creativo" ? "Creative" : "Survival");
        sims.push(p);
        console.log(`[Prueba] jugador simulado ${p.name} (${modo}) en ${p.location.x} ${p.location.y} ${p.location.z}`);
      } else if (ev.id === "prueba:vida") {
        for (const p of sims) {
          const h = p.getComponent("minecraft:health");
          console.log(`[Prueba] ${p.name} vida ${h ? h.currentValue : "?"}`);
        }
      } else if (ev.id === "prueba:donde") {
        for (const p of sims) {
          const l = p.location;
          const v = p.getVelocity();
          const h = p.getComponent("minecraft:health");
          console.log(
            `[Prueba] ${p.name} en ${l.x.toFixed(1)} ${l.y.toFixed(1)} ${l.z.toFixed(1)} vel ${v.x.toFixed(2)} ${v.y.toFixed(2)} ${v.z.toFixed(2)} vida ${h ? h.currentValue : "?"}`,
          );
        }
      } else if (ev.id === "prueba:columna") {
        const [x, z] = ev.message.trim().split(/\s+/).map(Number);
        const dim = world.getDimension("overworld");
        let info = "";
        try {
          const b = dim.getTopmostBlock({ x, z });
          info += b ? `top=${b.typeId}@${b.location.y} valid=${b.isValid} air=${b.isAir}` : "top=undefined";
        } catch (e) { info += `top lanza ${e}`; }
        try { const g = dim.getBlock({ x, y: -61, z }); info += ` | getBlock=${g ? g.typeId : "undefined"}`; } catch (e) { info += ` | getBlock lanza ${String(e).slice(0, 60)}`; }
        try { dim.spawnParticle("minecraft:basic_flame_particle", { x, y: -59, z }); info += " | particula ok"; } catch (e) { info += ` | particula lanza ${String(e).slice(0, 60)}`; }
        console.log(`[Prueba] columna ${x} ${z}: ${info}`);
      } else if (ev.id === "prueba:rayo_tornado") {
        // Un rayo justo en cada tornado: no debe lastimarlo ni "matarlo".
        const dim = world.getDimension("overworld");
        const ts = dim.getEntities({ type: "desastres:tornado" });
        for (const t of ts) {
          const l = t.location;
          dim.runCommand(`scriptevent desastres:rayo ${l.x.toFixed(1)} ${l.y.toFixed(1)} ${l.z.toFixed(1)}`);
        }
        console.log(`[Prueba] rayo a ${ts.length} tornados`);
      } else if (ev.id === "prueba:contar") {
        const type = ev.message.trim();
        const n = world.getDimension("overworld").getEntities({ type }).length;
        console.log(`[Prueba] ${type}: ${n}`);
      } else if (ev.id === "prueba:huir") {
        // Los jugadores simulados huyen de la criatura del Apagón (bloques por tick; 0 = se quedan quietos).
        const speed = Number(ev.message.trim()) || 0;
        if (fleeing !== undefined) system.clearRun(fleeing);
        fleeing = undefined;
        if (speed > 0) fleeing = system.runInterval(() => flee(speed), 1);
        console.log(`[Prueba] huyen a ${speed} bloques por tick`);
      } else if (ev.id === "prueba:salir") {
        for (const p of sims.splice(0)) p.disconnect();
        console.log("[Prueba] jugadores simulados fuera");
      }
    } catch (e) {
      console.warn(`[Prueba] error: ${e}`);
    }
  },
  { namespaces: ["prueba"] },
);

// Quién le pega a un jugador (para saber de qué murió).
const source = (s) => `causa=${s.cause} por=${s.damagingEntity?.typeId ?? "-"} proyectil=${s.damagingProjectile?.typeId ?? "-"}`;
world.afterEvents.entityHurt.subscribe(
  (ev) => console.log(`[Prueba] jugador daño ${ev.hurtEntity.name} ${ev.damage.toFixed(1)} ${source(ev.damageSource)}`),
  { entityTypes: ["minecraft:player"] },
);

// Ninguna entidad del add-on debe morir como un mob (animación roja, se cae y polvo de muerte).
// Las muertes de jugadores también se anotan (el Apagón mata a quien atrapa en survival).
world.afterEvents.entityDie.subscribe((ev) => {
  const e = ev.deadEntity;
  if (e.typeId === "minecraft:player") {
    console.log(`[Prueba] jugador muere ${e.name} ${source(ev.damageSource)}`);
    return;
  }
  if (!e.typeId.startsWith("desastres:")) return;
  console.log(`[Prueba] MUERE ${e.typeId} causa=${ev.damageSource.cause}`);
});
