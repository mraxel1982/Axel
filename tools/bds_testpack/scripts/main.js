// Solo para pruebas en el servidor: crea jugadores simulados (necesita "Beta APIs" en el mundo).
import { system, world } from "@minecraft/server";
import { spawnSimulatedPlayer } from "@minecraft/server-gametest";

const sims = [];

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
