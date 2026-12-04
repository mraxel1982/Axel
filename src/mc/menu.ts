import { GameMode, system, type Player } from "@minecraft/server";
import { ActionFormData, FormCancelationReason, ModalFormData } from "@minecraft/server-ui";
import { formatDuration, phaseLabel } from "../core/hud.ts";
import { INTENSITIES, PROFILES } from "../core/intensity.ts";
import { FREQUENCIES } from "../core/scheduler.ts";
import { QUALITIES, type Settings } from "../core/settings.ts";
import { ICONS } from "./constants.ts";
import { guard, logError } from "./log.ts";
import { daysUntilNatural, rescheduleNatural } from "./natural.ts";
import { getSettings, saveSettings } from "./persist.ts";
import { storm } from "./storm.ts";

const FREQUENCY_LABELS = ["Rara (cada 5-9 días)", "Normal (cada 2.5-5 días)", "Frecuente (cada 1-2.5 días)"];
const QUALITY_LABELS = ["Baja (para celular)", "Normal", "Alta"];

function statusText(): string {
  const info = storm.phaseInfo();
  const intensity = storm.intensity();
  const lines: string[] = [];
  if (info && intensity) {
    const p = PROFILES[intensity];
    lines.push(`§fEstado: ${p.color}Tormenta ${p.label}§f · ${phaseLabel(info.phase)} · quedan ${formatDuration(storm.remainingTicks())}`);
  } else {
    lines.push("§fEstado: §aCielo despejado");
  }
  const s = getSettings();
  if (s.naturales) {
    const days = daysUntilNatural();
    lines.push(days === undefined ? "§7Tormentas naturales: activadas" : `§7Próxima tormenta natural: en ~${days.toFixed(1)} días de juego`);
  } else {
    lines.push("§7Tormentas naturales: desactivadas");
  }
  return lines.join("\n");
}

/** Los formularios no abren si el jugador está ocupado (p. ej. con el chat abierto): reintenta un par de veces. */
function showWithRetry<T extends { cancelationReason?: FormCancelationReason }>(
  open: () => Promise<T>,
  handle: (r: T) => void,
  tries = 3,
): void {
  open()
    .then((r) => {
      if (r.cancelationReason === FormCancelationReason.UserBusy && tries > 1) {
        system.runTimeout(() => showWithRetry(open, handle, tries - 1), 10);
        return;
      }
      handle(r);
    })
    .catch((e: unknown) => logError("menú", e));
}

export function openCoreMenu(player: Player): void {
  if (player.getGameMode() !== GameMode.Creative) {
    player.onScreenDisplay.setActionBar("§cSolo en modo creativo");
    return;
  }
  const form = new ActionFormData()
    .title("§l§bNúcleo de Tormenta")
    .body(statusText())
    .button("§2Tormenta Débil\n§8Lluvia y pocos rayos", ICONS.debil)
    .button("§6Tormenta Fuerte\n§8Rayos frecuentes y viento", ICONS.fuerte)
    .button("§4Tormenta Extrema\n§8Caos eléctrico", ICONS.extrema)
    .button("§0Detener tormenta", ICONS.detener)
    .button("§0Ajustes", ICONS.ajustes);
  showWithRetry(
    () => form.show(player),
    guard("menú:respuesta", (r) => {
      if (r.canceled || r.selection === undefined) return;
      const intensity = INTENSITIES[r.selection];
      if (intensity) {
        storm.start(intensity, "menu");
      } else if (r.selection === 3) {
        if (storm.isActive()) storm.stop("detenida");
        else player.onScreenDisplay.setActionBar("§7No hay ninguna tormenta");
      } else if (r.selection === 4) {
        openSettings(player);
      }
    }),
  );
}

function openSettings(player: Player): void {
  const s = getSettings();
  const form = new ModalFormData()
    .title("§lAjustes de las tormentas")
    .toggle("Tormentas naturales (llegan solas en survival)", { defaultValue: s.naturales })
    .dropdown("Frecuencia de las tormentas naturales", FREQUENCY_LABELS, { defaultValueIndex: FREQUENCIES.indexOf(s.frecuencia) })
    .toggle("Daño al terreno (fuego, pasto quemado, arena a vidrio)", { defaultValue: s.danoTerreno })
    .toggle("Rayos directos a jugadores a cielo abierto", { defaultValue: s.rayosAJugadores })
    .dropdown("Calidad de los efectos", QUALITY_LABELS, { defaultValueIndex: QUALITIES.indexOf(s.calidad) })
    .submitButton("Guardar");
  showWithRetry(
    () => form.show(player),
    guard("ajustes:respuesta", (r) => {
      const v = r.formValues;
      if (r.canceled || !v) return;
      const next: Settings = {
        naturales: typeof v[0] === "boolean" ? v[0] : s.naturales,
        frecuencia: (typeof v[1] === "number" && FREQUENCIES[v[1]]) || s.frecuencia,
        danoTerreno: typeof v[2] === "boolean" ? v[2] : s.danoTerreno,
        rayosAJugadores: typeof v[3] === "boolean" ? v[3] : s.rayosAJugadores,
        calidad: (typeof v[4] === "number" && QUALITIES[v[4]]) || s.calidad,
      };
      saveSettings(next);
      if (next.frecuencia !== s.frecuencia || (next.naturales && !s.naturales)) rescheduleNatural();
      player.onScreenDisplay.setActionBar("§aAjustes guardados");
    }),
  );
}
