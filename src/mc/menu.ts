import { GameMode, system, type Player } from "@minecraft/server";
import { ActionFormData, FormCancelationReason, ModalFormData } from "@minecraft/server-ui";
import { eventTag, formatDuration, phaseLabel } from "../core/hud.ts";
import { PROFILES } from "../core/intensity.ts";
import { FREQUENCIES } from "../core/scheduler.ts";
import { DESTRUCTIONS, QUALITIES, type Settings } from "../core/settings.ts";
import { blackout } from "./blackout.ts";
import { ICONS } from "./constants.ts";
import { guard, logError } from "./log.ts";
import { daysUntilNatural, rescheduleNatural } from "./natural.ts";
import { getSettings, saveSettings } from "./persist.ts";
import { storm } from "./storm.ts";
import { tornadoCount } from "./tornado.ts";

const FREQUENCY_LABELS = ["Rara (cada 5-9 días)", "Normal (cada 2.5-5 días)", "Frecuente (cada 1-2.5 días)"];
const QUALITY_LABELS = ["Baja (para celular)", "Normal", "Alta", "Máxima (todo al máximo)"];
const DESTRUCTION_LABELS = ["Todo (también casas)", "Solo naturaleza (árboles, pasto y tierra)", "Nada (solo empujan)"];

function statusText(): string {
  const info = storm.phaseInfo();
  const intensity = storm.intensity();
  const lines: string[] = [];
  if (info && intensity) {
    const p = PROFILES[intensity];
    const tag = eventTag(storm.isCalm() || tornadoCount() > 0, storm.hailNow(info) > 0);
    lines.push(
      `§fEstado: ${p.color}Tormenta ${p.label}§f · ${phaseLabel(info.phase)}${tag ? ` ${tag}§f` : ""} · quedan ${formatDuration(storm.remainingTicks())}`,
    );
  } else if (blackout.isActive()) {
    lines.push("§fEstado: §4El Apagón§f · una tormenta nueva o «Detener» lo terminan");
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
  const form = new ActionFormData().title("§l§bNúcleo de Tormenta").body(statusText());
  const actions: (() => void)[] = [];
  const add = (text: string, icon: string, action: () => void): void => {
    form.button(text, icon);
    actions.push(action);
  };
  add("§2Tormenta Débil\n§8Nubes, llovizna y pocos rayos", ICONS.debil, () => storm.start("debil", "menu"));
  add("§6Tormenta Fuerte\n§8Granizo y 1-2 tornados", ICONS.fuerte, () => storm.start("fuerte", "menu"));
  add("§4Tormenta Extrema\n§8Todo al máximo: 3-5 tornados", ICONS.extrema, () => storm.start("extrema", "menu"));
  if (storm.isActive()) {
    add("§1Adelantar fase\n§8Pasa a lo que sigue", ICONS.adelantar, () => {
      const phase = storm.advancePhase();
      if (phase) player.onScreenDisplay.setActionBar(`§bAhora: ${phase === "terminada" ? "la tormenta termina" : phaseLabel(phase)}`);
    });
  }
  add("§0Detener tormenta", ICONS.detener, () => {
    if (storm.isActive()) {
      storm.stop("detenida");
    } else if (blackout.isActive()) {
      blackout.stop("menú");
      player.onScreenDisplay.setActionBar("§7Apagón detenido");
    } else {
      player.onScreenDisplay.setActionBar("§7No hay ninguna tormenta");
    }
  });
  add("§0Ajustes", ICONS.ajustes, () => openSettings(player));
  showWithRetry(
    () => form.show(player),
    guard("menú:respuesta", (r) => {
      if (r.canceled || r.selection === undefined) return;
      actions[r.selection]?.();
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
    .dropdown("Lo que destruyen los tornados y el Apagón", DESTRUCTION_LABELS, { defaultValueIndex: DESTRUCTIONS.indexOf(s.destruccionTornado) })
    .toggle("El granizo lastima (survival, a cielo abierto)", { defaultValue: s.granizoLastima })
    .toggle("Toma de cine del Núcleo en creativo", { defaultValue: s.tomasDeCine })
    .toggle("Mostrar la barra de la tormenta abajo", { defaultValue: s.mostrarBarra })
    .toggle("El Apagón al terminar la tormenta", { defaultValue: s.apagon })
    .submitButton("Guardar");
  showWithRetry(
    () => form.show(player),
    guard("ajustes:respuesta", (r) => {
      const v = r.formValues;
      if (r.canceled || !v) return;
      const bool = (i: number, fallback: boolean): boolean => (typeof v[i] === "boolean" ? (v[i] as boolean) : fallback);
      const next: Settings = {
        naturales: bool(0, s.naturales),
        frecuencia: (typeof v[1] === "number" && FREQUENCIES[v[1]]) || s.frecuencia,
        danoTerreno: bool(2, s.danoTerreno),
        rayosAJugadores: bool(3, s.rayosAJugadores),
        calidad: (typeof v[4] === "number" && QUALITIES[v[4]]) || s.calidad,
        destruccionTornado: (typeof v[5] === "number" && DESTRUCTIONS[v[5]]) || s.destruccionTornado,
        granizoLastima: bool(6, s.granizoLastima),
        tomasDeCine: bool(7, s.tomasDeCine),
        mostrarBarra: bool(8, s.mostrarBarra),
        apagon: bool(9, s.apagon),
      };
      saveSettings(next);
      if (next.frecuencia !== s.frecuencia || (next.naturales && !s.naturales)) rescheduleNatural();
      player.onScreenDisplay.setActionBar("§aAjustes guardados");
    }),
  );
}
