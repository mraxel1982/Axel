"""NEON OVERDRIVE V3 — ULTIMATE REMASTER (sincronizado con "Close to Me" de my!lane, 126 BPM).

Corre:  python3 neon_overdrive_remaster.py   -> escribe NEON_OVERDRIVE_V3_ULTIMATE_REMASTER.gmd

El .gmd trae Animation Warrior Theme como canción (Newgrounds 80273). Con el mod Jukebox se cambia por
Close to Me desde el segundo 0, sin offset: así todo queda en ritmo.

Archivos:
  close_to_me.py        mapa musical (beats, partes de la canción)
  gameplay_r.py         recorrido (bloques, picos, orbes, portales) - lo prueba sim_remaster.py
  remaster_kit.py       herramientas (piezas, colores, triggers, capas por escena)
  remaster_style.py     estilo del gameplay (neón con volumen, paredes de la ola, portales)
  remaster_pieces.py    edificios 3D, autopistas, bocinas, reactores, planetas, cubos y túneles
  remaster_focals.py    piezas centrales, NEON CORE, logo, atmósfera y cortinas
  remaster_scenes.py    las 10 escenas, transiciones, deco cercana y efectos con la música
  neon_font.py          letra de neón propia para letreros y logo
"""
from __future__ import annotations

import sys
from pathlib import Path

import gameplay_r as GR
import remaster_kit as RK
import remaster_scenes as SC
import remaster_style as ST
from close_to_me import X
from remaster_kit import *  # noqa: F401,F403

OUT = Path(__file__).with_name("NEON_OVERDRIVE_V3_ULTIMATE_REMASTER.gmd")
SYNC_DOC = Path(__file__).with_name("SYNC_TABLE.md")

# ============================== paletas por escena ==============================
# (beat, paleta, duración del cambio en beats). Cada escena: un color dominante (cielo + neón),
# uno o dos secundarios (acento), uno de contraste (luz cálida) y el del horizonte.
P_DARK = palette((6, 2, 18), (0, 110, 130), (120, 20, 90), (150, 100, 40), (110, 25, 70))
P_CITY_IN = palette((14, 4, 36), (0, 225, 255), (255, 40, 190), (255, 190, 70), (255, 60, 150))
P_BREATH = palette((8, 2, 24), (0, 170, 200), (200, 30, 150), (220, 150, 60), (180, 40, 110))
P_CITY = palette((24, 2, 48), (0, 240, 255), (255, 30, 200), (255, 170, 40), (255, 40, 140))
P_MOON = palette((3, 10, 42), (40, 150, 255), (0, 255, 230), (210, 230, 255), (40, 80, 255))
P_FUN = palette((26, 0, 38), (255, 0, 200), (0, 230, 255), (255, 120, 255), (150, 30, 255))
P_INDUS = palette((4, 22, 12), (90, 255, 40), (255, 150, 0), (200, 255, 120), (20, 170, 70))
P_INDUS_DIM = palette((2, 10, 6), (40, 120, 20), (140, 80, 0), (120, 150, 70), (10, 80, 35))
P_WARN = palette((40, 2, 6), (255, 30, 50), (255, 200, 0), (255, 100, 50), (200, 10, 20))
P_ORBIT = palette((6, 4, 26), (120, 90, 255), (0, 255, 255), (255, 255, 255), (80, 40, 200))
P_OVER = palette((18, 2, 22), (255, 60, 120), (255, 220, 0), (255, 140, 80), (200, 30, 90))
P_DIM_A = palette((2, 2, 10), (0, 255, 240), (255, 0, 220), (255, 255, 255), (60, 0, 120))
P_DIM_B = palette((6, 0, 12), (255, 0, 220), (0, 255, 240), (255, 255, 255), (0, 60, 120))
P_HYPER = palette((36, 0, 40), (255, 60, 180), (255, 190, 0), (255, 140, 40), (255, 60, 60))
P_DUSK = palette((40, 10, 60), (255, 120, 200), (0, 220, 255), (255, 170, 90), (255, 90, 90))
P_NIGHT = palette((8, 2, 20), (200, 90, 170), (0, 170, 210), (255, 150, 80), (150, 50, 80))

PALETTES = [
    (0, P_DARK, 0),
    (4, P_CITY_IN, 20),        # la ciudad se va encendiendo con la intro
    (27.5, P_BREATH, 0.5),     # respiro antes del drop
    (32, P_CITY, 0),           # drop: de golpe con el destello
    (63.6, P_MOON, 0),         # detrás de las compuertas cerradas
    (95, P_FUN, 1.0),          # barrido de energía
    (127.6, P_INDUS, 0),       # detrás de las persianas
    (155, P_INDUS_DIM, 3.0),   # se va el bajo: la planta se apaga poco a poco
    (159.6, P_WARN, 0),        # durante el apagón
    (191, P_ORBIT, 2.5),       # salida al espacio, gradual
    (208, P_OVER, 1.0),        # sobrecarga del NEON CORE
    (224, P_DIM_A, 0),         # destello del drop 2
    (240, P_DIM_B, 0.5),       # el mundo dimensional se invierte
    (255.6, P_HYPER, 0.4),     # anillo giratorio
    (288, P_DUSK, 3.0),        # el final se apaga poco a poco
    (304, P_NIGHT, 12.0),
]

# Reactor del Industrial Core y NEON CORE (canal propio)
REACT_STATES = [
    (0, (30, 50, 30), 0), (129, (90, 255, 40), 3.0), (136, (150, 255, 90), 2.0),
    (152, (255, 90, 40), 1.5), (157.9, (255, 255, 255), 0.2), (159.6, (20, 20, 20), 0),
    (192, (20, 12, 40), 0), (194, (90, 70, 200), 4.0), (206, (170, 150, 255), 2.0),
    (208, (255, 40, 100), 1.0), (218.9, (255, 255, 255), 0.2), (220, (140, 100, 255), 0.6),
    (223, (255, 255, 255), 0.9),
]


def setup_channels():
    first = PALETTES[0][1]
    for ch, (op, blend) in BASE_STYLE.items():
        rgb = first.get(ch, REACT_STATES[0][1])
        L.set_channel(ch, rgb, op, blend)
    for ch, (rgb, op, blend) in FIXED.items():
        L.set_channel(ch, rgb, op, blend)
    for ch, (src, h, op, blend) in COPIES.items():
        L.set_channel(ch, WHITE, op, blend, copy=src, hsv=h)


def palette_triggers():
    current = dict(PALETTES[0][1])
    for k, pal, beats in PALETTES[1:]:
        x = X(k)
        for ch, rgb in pal.items():
            if current.get(ch) != rgb:
                color(ch, rgb, sec(beats), x)
                current[ch] = rgb
    for k, rgb, beats in REACT_STATES[1:]:
        color(C_REACT, rgb, sec(beats), X(k))


# ============================== armado ==============================
def build():
    setup_channels()
    g = GR.build()
    occ = ST.Occupancy(g)
    ST.place_gameplay(g)
    shared = {}
    stats = SC.build_all(g, occ, shared)
    stats["bloques"] = ST.style_blocks(g, occ, shared["style"])
    stats["ola"] = ST.wave_walls(g)
    stats["picos"] = ST.style_spikes(g)
    stats["orbes"] = ST.style_orbs(g)
    stats["portales"] = ST.portal_gates(g)
    layer_triggers()
    palette_triggers()
    stats["triggers_sin_uso"] = prune_dead_triggers()
    # marca invisible del final: el juego calcula el largo del nivel con el objeto más lejano,
    # así el nivel termina junto con la canción (sin "solo alto detalle", para que el modo de
    # bajo detalle no cambie el largo)
    put(1764, X(318.0), -300, C_HIDE, sx=0.3, sy=0.3, layer=B5, z=-60)
    return g, stats


def write_sync_table():
    rows = sorted(SYNC, key=lambda r: r[0])
    lines = ["# Tabla de sincronización — NEON OVERDRIVE V3 ULTIMATE REMASTER", "",
             "Canción: Close to Me (my!lane), 126 BPM. Beat k = 0.280 s + k × 0.476 s.",
             "", "| Tiempo | Beat | Sección | Evento musical | Animación | Efecto | Cámara | Trigger |",
             "|---|---|---|---|---|---|---|---|"]
    for k, section, music, anim, eff, cam, trig_ in rows:
        t = 0.280 + k * 60.0 / 126.0
        lines.append(f"| {int(t // 60)}:{t % 60:05.2f} | {k:g} | {section} | {music} | {anim} | "
                     f"{eff} | {cam} | {trig_} |")
    SYNC_DOC.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    g, stats = build()
    check_collisions(g.items)
    check_rotation_safety()
    check_alpha_groups()
    OUT.write_text(L.to_gmd(), encoding="utf-8")
    write_sync_table()
    ntrig = sum(1 for o in L.objects if o.get(36) == 1)
    nhd = sum(1 for o in L.objects if o.get(HIGH_DETAIL))
    print(f"objetos: {len(L.objects)}  (triggers: {ntrig}, gameplay: {len(g.items)}, "
          f"solo alto detalle: {nhd}, grupos: {L.next_group - 1})")
    print(" ", stats)
    print(f"escrito: {OUT}  ({OUT.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    sys.exit(main())
