"""Piezas centrales (una por escena), el NEON CORE, el logo y la atmósfera (cielo, estrellas,
partículas, reflectores, ecualizador, cortinas de transición)."""
from __future__ import annotations

import math

from remaster_kit import *  # noqa: F401,F403
import neon_font as NF
from remaster_pieces import center_obj


# ============================== soles, lunas y planetas ==============================
def sun(pl, cx, cy, R, stripes=True, rings=True, kick_x=P0):
    """Sol synthwave: halo en capas, disco de dos tonos, franjas del color del cielo (más gruesas
    hacia abajo), bloom que se derrama sobre la ciudad y dos anillos que giran."""
    glow(cx, cy - 0.1 * R, 4.6 * R, 2.7 * R, C_HORIZ2, layer=B5, z=-36, **pl.kw())
    glow(cx, cy, 2.8 * R, 2.8 * R, C_HOTG2, layer=B5, z=-35, **pl.kw())
    glow(cx, cy, 1.7 * R, 1.7 * R, C_HOTG, layer=B5, z=-34, **pl.kw())
    disc(cx, cy, R, C_SUN, parts=(0, 1), layer=B5, z=-31, **pl.kw())
    disc(cx, cy, R, C_SUNLO, parts=(2, 3), layer=B5, z=-31, **pl.kw())
    n = 11
    if stripes:
        y_top, th, gap = cy - 0.08 * R, 0.035 * R, 0.13 * R
        while True:
            y_bot = y_top - th
            if y_bot < cy - 0.96 * R:
                break
            dy = max(abs(y_top - cy), abs(y_bot - cy))
            half = math.sqrt(max(R * R - dy * dy, 0)) - 0.6
            rect(cx - half, y_bot, cx + half, y_top, C_MASK, layer=B5, z=-30, **pl.kw())
            y_top = y_bot - gap
            gap *= 0.82
            th *= 1.35
            n += 1
    glow(cx, cy + 0.3 * R, 1.7 * R, 1.3 * R, C_HOTG2, layer=B4, z=-40, hd=True, **pl.kw())
    groups = {}
    if rings:
        c, ga, gb = L.new_group(), L.new_group(), L.new_group()
        center_obj(cx, cy, pl, c)
        for i in range(36):
            a = 2 * math.pi * i / 36
            dot(cx + 1.22 * R * math.cos(a), cy + 1.22 * R * math.sin(a), 5.5 if i % 4 == 0 else 3,
                C_HOTL, layer=B5, z=-37, **pl.kw(ga))
        ring(cx, cy, 1.38 * R, C_HOTG, parts=(0, 2), layer=B5, z=-37, **pl.kw(gb))
        spin_loop(ga, c, 90, 14, kick_x=kick_x)
        spin_loop(gb, c, -90, 9, kick_x=kick_x)
        groups = {"center": c, "dots": ga, "arcs": gb}
        n += 40
    return n, groups


def moon(pl, ppl, cx, cy, R, kick_x=P0):
    """Luna creciente: disco iluminado y sombra adentro, cráteres, halo y estrellas que titilan."""
    glow(cx, cy, 3.4 * R, 3.4 * R, C_HORIZ2, layer=B5, z=-36, **pl.kw())
    glow(cx, cy, 2.0 * R, 2.0 * R, C_HOTG2, layer=B5, z=-35, **pl.kw())
    disc(cx, cy, R, C_SUN, layer=B5, z=-31, **pl.kw())
    disc(cx - 0.15 * R, cy + 0.05 * R, 0.83 * R, C_MOOND, layer=B5, z=-30, **pl.kw())
    for ox, oy, rr in ((-0.35, 0.3, 0.16), (-0.1, -0.35, 0.12), (-0.45, -0.15, 0.09), (0.05, 0.25, 0.08),
                       (-0.6, 0.1, 0.06)):
        disc(cx + ox * R, cy + oy * R, rr * R, C_MOOND, oid=1838, layer=B5, z=-29, ohsv=hsv(v=0.72),
             **pl.kw())
    glow(cx + 0.55 * R, cy, 1.1 * R, 2.2 * R, C_HOTG2, layer=B4, z=-40, hd=True, **pl.kw())
    tw = blinkers(2, lo=0.1, periods=(0.8, 1.4), kick_x=kick_x)
    for i in range(10):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(1.5, 2.6) * R
        x, y = cx + r * math.cos(a), cy + r * math.sin(a)
        glow(x, y, 16, 16, C_WHITE, oid=1887, layer=B5, z=-35, **ppl.kw(tw[i % 2]))
        seg(x - 7, y, x + 7, y, C_WHITE, oid=1753, thick=0.8, layer=B5, z=-34, **ppl.kw(tw[i % 2]))
        seg(x, y - 7, x, y + 7, C_WHITE, oid=1753, thick=0.8, layer=B5, z=-34, **ppl.kw(tw[i % 2]))
    # satélites que orbitan (puntos con escala pareja: giran bien)
    c, orb = L.new_group(), L.new_group()
    center_obj(cx, cy, pl, c)
    for i, (rr, d) in enumerate(((1.35, 5), (1.55, 3.5), (1.75, 4))):
        a = 2.1 * i
        dot(cx + rr * R * math.cos(a), cy + rr * R * math.sin(a), d, C_ACCL, layer=B5, z=-33, **pl.kw(orb))
        glow(cx + rr * R * math.cos(a), cy + rr * R * math.sin(a), 18, 18, C_ACCG, oid=1887, layer=B5,
             z=-34, **pl.kw(orb))
    spin_loop(orb, c, 90, 6, kick_x=kick_x)
    return 60


def dusk_sun(pl, cx, cy, R):
    """Sol enorme y bajo del atardecer, con nubes delgadas cruzándolo."""
    glow(cx, cy, 5.0 * R, 2.4 * R, C_HORIZ2, layer=B5, z=-36, **pl.kw())
    glow(cx, cy, 2.5 * R, 2.5 * R, C_HOTG2, layer=B5, z=-35, **pl.kw())
    glow(cx, cy, 1.5 * R, 1.5 * R, C_HOTG, layer=B5, z=-34, **pl.kw())
    disc(cx, cy, R, C_SUN, parts=(0, 1), layer=B5, z=-31, **pl.kw())
    disc(cx, cy, R, C_SUNLO, parts=(2, 3), layer=B5, z=-31, **pl.kw())
    for oy, w, h in ((0.42, 2.3, 0.1), (0.2, 1.9, 0.07), (0.62, 1.4, 0.06), (0.05, 2.6, 0.12)):
        glow(cx + rng.uniform(-0.2, 0.2) * R, cy + oy * R, w * R, h * R, C_CLOUDD, layer=B5, z=-29,
             **pl.kw())
    glow(cx, cy + 0.2 * R, 1.8 * R, 1.0 * R, C_HOTG2, layer=B4, z=-40, hd=True, **pl.kw())
    return 16


def hyper_sun(pl, cx, cy, R, kick_x=P0):
    """Sol del hiperimpulso: sol synthwave + rayos de velocidad + espirales que giran."""
    n, gr = sun(pl, cx, cy, R, kick_x=kick_x)
    for i in range(26):
        a = 2 * math.pi * (i + rng.uniform(-0.3, 0.3)) / 26
        r0, r1 = R * rng.uniform(1.5, 1.8), R * rng.uniform(3.5, 6.0)
        put(1754, cx + (r0 + r1) / 2 * math.cos(a), cy + (r0 + r1) / 2 * math.sin(a), C_HOTG,
            sx=(r1 - r0) / 30, sy=rng.choice((1.0, 1.6)), rot=-math.degrees(a) + 180,
            layer=B5, z=-38, hd=True, **pl.kw())
        n += 1
    for j, (per, sgn, ch) in enumerate(((2.2, 1, C_HOTL), (3.1, -1, C_ACCL))):
        grp = L.new_group()
        for i in range(22):
            r = R * 1.5 + 11 * i
            a = 0.42 * i + j * 2.4
            dot(cx + r * math.cos(a), cy + r * math.sin(a), 2.5 + i * 0.2, ch, layer=B5, z=-37,
                hd=True, **pl.kw(grp))
        spin_loop(grp, gr["center"], 90 * sgn, per, kick_x=kick_x)
        n += 22
    return n, gr


def shockwaves(lay_pl, cx, cy, R, n=6, ch=C_HOTL):
    """Anillos alrededor de (cx,cy) que se encienden uno tras otro hacia afuera. Regresa el grupo
    que hay que 'spawnear' para lanzar la onda."""
    gs = []
    for j in range(n):
        g = L.new_group()
        thin_ring(cx, cy, R * (1.28 + 0.27 * j), ch, n=44, thick=2.2 - 0.25 * j, layer=B5, z=-38,
                  **lay_pl.kw(g))
        alpha(g, 0, 0, x=P0)
        gs.append(g)
    seq = L.new_group()
    for j, g in enumerate(gs):
        on, off = L.new_group(), L.new_group()
        alpha(g, 0.95, 0, group=on)
        spawn(off, 0.06, group=on)
        alpha(g, 0, 0.32, group=off)
        spawn(on, 0.045 * j, group=seq)
    return seq


# ============================== piezas especiales ==============================
def sound_ring(pl, cx, cy, R, levels, spin_g, center_g, kick_x=P0):
    """Visualizador circular: barras alrededor de una bocina gigante. levels: 3 grupos (nivel de
    las barras) que se encienden con el beat."""
    center_obj(cx, cy, pl, center_g)
    glow(cx, cy, 3.2 * R, 3.2 * R, C_GLOW2, layer=B5, z=-37, **pl.kw())
    disc(cx, cy, R, C_MIDD, layer=B5, z=-32, **pl.kw())
    ring(cx, cy, R, C_LINE, layer=B5, z=-31, **pl.kw())
    ring(cx, cy, R * 0.72, C_ACCD, oid=1836, layer=B5, z=-31, **pl.kw())
    disc(cx, cy, R * 0.4, C_DISCO, layer=B5, z=-30, **pl.kw())
    ring(cx, cy, R * 0.4, C_ACCL, oid=1836, layer=B5, z=-29, **pl.kw())
    n = 20
    nb = 40
    for i in range(nb):
        a = 2 * math.pi * i / nb
        ca, sa = math.cos(a), math.sin(a)
        for lv, (r0, r1) in enumerate(((1.08, 1.32), (1.36, 1.6), (1.64, 1.9))):
            ch = (C_ACCL, C_LINE, C_HOTL)[lv]
            seg(cx + R * r0 * ca, cy + R * r0 * sa, cx + R * r1 * ca, cy + R * r1 * sa, ch,
                oid=1202, thick=2.2, layer=B5, z=-33, hd=lv > 0, **pl.kw(levels[lv]))
            n += 1
    for i in range(48):
        a = 2 * math.pi * i / 48
        dot(cx + 2.05 * R * math.cos(a), cy + 2.05 * R * math.sin(a), 4.5 if i % 6 == 0 else 2.4,
            C_ACCL, layer=B5, z=-34, **pl.kw(spin_g))
        n += 1
    spin_loop(spin_g, center_g, -90, 5, kick_x=kick_x)
    return n


def reactor(pl, cx, yb, w, h, core_g, rings_g, kick_x=P0, body=B5, light=B5, halo=B5):
    """Reactor industrial (cilindro en 3D) con ventana del núcleo y aros. Los estados (apagado,
    encendido, sobrecarga) se hacen cambiando el canal C_REACT y la opacidad de core_g.
    body/light/halo: capas del cuerpo (sin blending), de las luces (con blending, deben ir una capa
    encima del cuerpo) y del halo grande (detrás de todo)."""
    x0, x1 = cx - w / 2, cx + w / 2
    top = yb + h
    ry = w * 0.18
    glow(cx, yb + h * 0.55, w * 2.6, h * 1.4, C_REACTG2, layer=halo, z=-38, **pl.kw(core_g))
    rect(x0, yb, x1, top, C_MID, layer=body, z=-32, **pl.kw())
    for q in (0, 1):
        ellipse_arc(cx, top, w / 2, ry, q, C_FACE_TOP, oid=1837, layer=body, z=-31, **pl.kw())
    for q in (2, 3):
        ellipse_arc(cx, top, w / 2, ry, q, C_FACE_TOP, oid=1837, layer=body, z=-31, **pl.kw())
    for q in (2, 3):
        ellipse_arc(cx, yb, w / 2, ry, q, C_MID, oid=1837, layer=body, z=-32, **pl.kw())
    rect(x1 - w * 0.22, yb, x1, top, C_MIDD, layer=body, z=-31, **pl.kw())   # sombra lateral
    # ventana del núcleo
    cw = w * 0.26
    rect(cx - cw / 2, yb + h * 0.12, cx + cw / 2, top - h * 0.1, C_FG, layer=body, z=-30, **pl.kw())
    rect(cx - cw * 0.32, yb + h * 0.15, cx + cw * 0.32, top - h * 0.13, C_REACT, layer=body, z=-29,
         **pl.kw(core_g))
    glow(cx, yb + h * 0.55, cw * 2.2, h * 0.9, C_REACTG, layer=light, z=-36, **pl.kw(core_g))
    # aros horizontales (bandas) y remaches
    n = 16
    for t in (0.22, 0.5, 0.78):
        y = yb + h * t
        rect(x0 - 4, y - 4, x1 + 4, y + 4, C_MIDD, layer=body, z=-28, **pl.kw())
        seg(x0 - 4, y + 4, x1 + 4, y + 4, C_MIDLIT, oid=1753, layer=light, z=-27, **pl.kw())
        for i in range(5):
            dot(x0 + (i + 0.5) * w / 5, y, 3, C_REACTL, layer=light, z=-26, **pl.kw(rings_g))
        n += 7
    # bobinas a los lados
    for side in (-1, 1):
        bx = cx + side * (w / 2 + 16)
        rect(bx - 7, yb, bx + 7, top - 20, C_MIDD, layer=body, z=-33, **pl.kw())
        for j in range(6):
            y = yb + 14 + j * (h - 40) / 6
            rect(bx - 9, y - 2, bx + 9, y + 2, C_REACTL, layer=light, z=-32, **pl.kw(rings_g))
        n += 7
    # tubos que salen arriba
    for side in (-1, 1):
        px = cx + side * w * 0.28
        rect(px - 5, top, px + 5, top + 34, C_MIDD, layer=body, z=-33, **pl.kw())
        rect(px - 8, top + 30, px + 8, top + 36, C_MID, layer=body, z=-32, **pl.kw())
        n += 2
    return n


def warning_sign(pl, ppl, cx, cy, s, flash_g, beams_g, center_g, kick_x=P0):
    """Señal de advertencia gigante (triángulo de neón con '!') con haces giratorios."""
    pts = [(cx, cy + s * 0.62), (cx + s * 0.62, cy - s * 0.42), (cx - s * 0.62, cy - s * 0.42)]
    center_obj(cx, cy, pl, center_g)
    glow(cx, cy, s * 2.8, s * 2.8, C_REDG, layer=B5, z=-37, **ppl.kw(flash_g))
    # relleno oscuro del triángulo
    tri(cx - s * 0.62, cy - s * 0.42, cx, cy + s * 0.62, "br", C_FG, layer=B5, z=-32, **pl.kw())
    tri(cx, cy - s * 0.42, cx + s * 0.62, cy + s * 0.62, "bl", C_FG, layer=B5, z=-32, **pl.kw())
    for i in range(3):
        a, b = pts[i], pts[(i + 1) % 3]
        seg(a[0], a[1], b[0], b[1], C_RED, oid=1202, thick=2.6, layer=B5, z=-30, **ppl.kw(flash_g))
        seg(a[0], a[1], b[0], b[1], C_WHITE, oid=1753, thick=1.6, layer=B5, z=-29, **ppl.kw(flash_g))
    # "!"
    seg(cx, cy + s * 0.32, cx, cy - s * 0.08, C_RED, oid=1202, thick=4.0, layer=B5, z=-30, **ppl.kw(flash_g))
    dot(cx, cy - s * 0.22, s * 0.11, C_RED, layer=B5, z=-30, **ppl.kw(flash_g))
    # haces que giran
    for ang in (0, 120, 240):
        glow_chain(cx, cy, ang, s * 2.4, s * 0.12, s * 0.5, C_REDG, n=8, layer=B5, z=-36,
                   **pl.kw(beams_g))
    spin_loop(beams_g, center_g, 90, 1.4, kick_x=kick_x)
    return 40


# ============================== NEON CORE ==============================
def neon_core(pl, cx, cy, R, kick_x=P0, rem_layer=B1):
    """El NEON CORE: reactor de energía original. Partes en grupos separados para sus fases.
    Regresa un dict de grupos: halo, frame, core, r1, r2, r3, lines (lista), panels (lista),
    arms (lista: los 8 brazos, para que salgan volando), orbit, warn, rem, center.
    rem_layer: capa de lo que queda del núcleo (arriba de las cortinas del apagón)."""
    G = {k: L.new_group() for k in ("halo", "frame", "core", "r1", "r2", "r3", "orbit", "warn",
                                    "rem", "center", "c1", "c2", "c3")}
    center_obj(cx, cy, pl, G["center"])
    for key in ("c1", "c2", "c3"):          # centros propios para los anillos (salen volando)
        center_obj(cx, cy, pl, G[key])
    n = 4
    glow(cx, cy, 5.2 * R, 5.2 * R, C_REACTG2, layer=B5, z=-39, **pl.kw(G["halo"]))
    glow(cx, cy, 3.0 * R, 3.0 * R, C_REACTG, layer=B5, z=-38, **pl.kw(G["halo"]))
    n += 2
    # marco mecánico: 8 brazos con remate (cada brazo en su grupo)
    arms = [L.new_group() for _ in range(8)]
    for i in range(8):
        a = math.radians(22.5 + 45 * i)
        ca, sa = math.cos(a), math.sin(a)
        r0, r1 = 1.95 * R, 2.55 * R
        akw = pl.kw(arms[i])     # (no en "frame": un objeto no puede estar en dos grupos con alpha)
        seg(cx + r0 * ca, cy + r0 * sa, cx + r1 * ca, cy + r1 * sa, C_MIDD, oid=1202, thick=4.5,
            layer=B5, z=-33, **akw)
        seg(cx + r0 * ca, cy + r0 * sa, cx + r1 * ca, cy + r1 * sa, C_MIDLIT, oid=1753, thick=1.2,
            layer=B5, z=-32, **akw)
        diamond(cx + r1 * ca, cy + r1 * sa, 16, C_MIDD, layer=B5, z=-32, **akw)
        dot(cx + r1 * ca, cy + r1 * sa, 6, C_REACTL, layer=B5, z=-31, **akw)
        n += 4
    thin_ring(cx, cy, 1.95 * R, C_MIDLIT, n=48, thick=1.4, layer=B5, z=-33, **pl.kw(G["frame"]))
    n += 48
    # anillo 1: rombos
    for i in range(24):
        a = 2 * math.pi * i / 24
        put(917, cx + 1.7 * R * math.cos(a), cy + 1.7 * R * math.sin(a), C_REACTL,
            sx=0.75 if i % 3 == 0 else 0.45, sy=0.75 if i % 3 == 0 else 0.45, rot=45, layer=B5, z=-30,
            **pl.kw(G["r1"]))
        n += 1
    # anillo 2: arcos
    ring(cx, cy, 1.38 * R, C_LINE, parts=(0, 2), layer=B5, z=-30, **pl.kw(G["r2"]))
    ring(cx, cy, 1.3 * R, C_ACCL, oid=1836, parts=(1, 3), layer=B5, z=-30, **pl.kw(G["r2"]))
    n += 4
    # anillo 3: puntos
    for i in range(16):
        a = 2 * math.pi * i / 16
        dot(cx + 1.05 * R * math.cos(a), cy + 1.05 * R * math.sin(a), 5 if i % 4 == 0 else 3,
            C_ACCL, layer=B5, z=-29, **pl.kw(G["r3"]))
        n += 1
    # núcleo
    disc(cx, cy, 0.72 * R, C_MIDD, layer=B5, z=-28, **pl.kw(G["core"]))
    disc(cx, cy, 0.6 * R, C_REACT, layer=B5, z=-27, **pl.kw(G["core"]))
    disc(cx, cy, 0.36 * R, C_REACTL, oid=1838, layer=B5, z=-26, **pl.kw(G["core"]))
    glow(cx, cy, 0.9 * R, 0.9 * R, C_WHITE, oid=1886, layer=B5, z=-25, **pl.kw(G["core"]))
    n += 13
    # líneas de energía con luces que corren (hacia el núcleo)
    lines = [L.new_group() for _ in range(4)]
    for i in range(8):
        a = math.radians(22.5 + 45 * i)
        for t in range(4):
            r = R * (1.85 - 0.25 * t)
            dot(cx + r * math.cos(a), cy + r * math.sin(a), 3.5, C_REACTL, layer=B5, z=-31,
                hd=True, **pl.kw(lines[t]))
            n += 1
    # paneles flotantes (cajitas 3D)
    panels = [L.new_group() for _ in range(4)]
    for i, (ox, oy) in enumerate(((-2.7, 1.4), (2.6, 1.5), (-2.8, -1.3), (2.7, -1.4))):
        px, py = cx + ox * R, cy + oy * R
        w, h = 0.55 * R, 0.32 * R
        rect(px - w / 2, py - h / 2, px + w / 2, py + h / 2, C_MIDD, layer=B5, z=-30, **pl.kw(panels[i]))
        para_v(px + w / 2, py - h / 2, py + h / 2, 6, 6, C_FACE_SIDE, layer=B5, z=-31, **pl.kw(panels[i]))
        para_h(px - w / 2, px + w / 2, py + h / 2, 6, 6, C_FACE_TOP, layer=B5, z=-31, **pl.kw(panels[i]))
        for j in range(3):
            put(917, px - w / 2 + (j + 0.7) * w / 3.4, py, C_REACTL, sx=0.45, sy=0.3, layer=B5, z=-29,
                **pl.kw(panels[i]))
        n += 10
    # partículas en órbita
    for i in range(18):
        a = 2 * math.pi * i / 18 + rng.uniform(-0.1, 0.1)
        r = R * rng.uniform(2.1, 3.1)
        dot(cx + r * math.cos(a), cy + r * math.sin(a), rng.choice((2, 2.6, 3.4)), C_ACCL, layer=B5,
            z=-34, hd=True, **pl.kw(G["orbit"]))
        n += 1
    spin_loop(G["orbit"], G["center"], 90, 7, kick_x=kick_x)
    # letrero OVERLOAD (solo en la sobrecarga)
    n += NF.neon_text("OVERLOAD", cx, cy - 2.05 * R, 0.36 * R, tube=C_RED, halo=C_REDG, thick=1.0,
                      layer=B5, z=-24, groups=pl.groups + [G["warn"]], fixed=pl.fixed)
    # lo que queda del núcleo (en el silencio antes del drop 2)
    dot(cx, cy, 14, C_WHITE, layer=rem_layer, z=-20, **pl.kw(G["rem"]))
    glow(cx, cy, 130, 130, C_REACTG, layer=rem_layer, z=-21, **pl.kw(G["rem"]))
    n += 2
    G["lines"] = lines
    G["panels"] = panels
    G["arms"] = arms
    return n, G


# ============================== logo ==============================
def logo(pl, cx, cy, size, letter_groups=True, sub=None, frame_g=None, sub_g=None, slant=0.18):
    """Logo NEON OVERDRIVE con la letra de neón: 'NEON' grande, 'OVERDRIVE' abajo, marco con
    esquinas cortadas. Si letter_groups, cada letra va en su propio grupo (para encenderlas una
    por una). Regresa (objetos, [grupos de letras en orden])."""
    n = 0
    letters = []
    top_size, bot_size = size, size * 0.56
    rows = (("NEON", cy + size * 0.42, top_size, C_ACCL, C_ACCG),
            ("OVERDRIVE", cy - size * 0.5, bot_size, C_LINE, C_GLOW))
    for word, y, s, tube, halo in rows:
        wdt = NF.text_width(word, s) + slant * s
        x = cx - wdt / 2
        u = s / NF.H
        for ch_ in word:
            g = L.new_group() if letter_groups else None
            lw = NF.W * u
            n += NF.neon_text(ch_, x + lw / 2 + slant * s / 2, y, s, tube=tube, halo=halo,
                              thick=1.6 if s > 40 else 1.2, layer=B2, z=10,
                              slant=slant, groups=pl.groups + ([g] if g else []), fixed=pl.fixed,
                              shadow=C_FG, shadow_off=(s * 0.05, -s * 0.05))
            if g:
                letters.append(g)
            x += NF.advance(ch_) * u
    # marco
    fw = NF.text_width("OVERDRIVE", bot_size) + size * 0.9
    fh = size * 2.35
    fg = pl.groups + ([frame_g] if frame_g else [])
    n += NF.neon_box(cx - fw / 2, cy - fh / 2, cx + fw / 2, cy + fh / 2, C_HOTL, cut=size * 0.22,
                     thick=1.4, layer=B2, z=8, groups=fg, fixed=pl.fixed)
    for side in (-1, 1):
        y = cy - size * 0.02
        seg(cx + side * fw * 0.08, y, cx + side * fw * 0.47, y, C_HOTL, oid=1753, thick=1.2, layer=B2,
            z=8, groups=fg, fixed=pl.fixed)
    glow(cx, cy, fw * 1.25, fh * 1.4, C_GLOW2, layer=B2, z=2, groups=fg, fixed=pl.fixed)
    n += 3
    if sub:
        sg = pl.groups + ([sub_g] if sub_g else [])
        n += NF.neon_text(sub, cx, cy - fh / 2 - size * 0.32, size * 0.2, tube=C_HOTL, halo=None,
                          thick=0.9, layer=B2, z=9, slant=0.12, groups=sg, fixed=pl.fixed)
    return n, letters


# ============================== atmósfera ==============================
def stars(lay, n, y0, y1, blink, d_choices=(0.25, 0.32, 0.4, 0.55), extra=None, ch=C_STAR):
    x0, x1 = lay.span()
    for i in range(n):
        d = rng.choice(d_choices)
        put(1764, lay.bx(rng.uniform(x0, x1)), rng.uniform(y0, y1), ch, sx=d, sy=d, layer=B5,
            z=-44, hd=(i % 3 != 0), **lay.plane(blink[i % len(blink)] if blink else None, extra).kw())
    return n


def sky_glow(lay, y, h=200.0, step=150.0, ch=C_HORIZ, w=420.0, extra=None, z=-45):
    x0, x1 = lay.span()
    x = x0
    n = 0
    while x < x1:
        glow(lay.bx(x), y, w, h, ch, layer=B5, z=z, **lay.plane(extra).kw())
        x += step
        n += 1
    return n


def haze(lay, y=40.0, extra=None):
    x0, x1 = lay.span()
    x = x0
    n = 0
    while x < x1:
        put(1011, lay.bx(x), y, C_HAZE, sx=8.0, sy=3.0, layer=B4, z=-30, **lay.plane(extra).kw())
        put(1011, lay.bx(x), y - 18, C_HAZE, sx=8.0, sy=1.6, layer=B3, z=-30, **lay.plane(extra).kw())
        x += 230
        n += 2
    return n


def particles(lay, kind, groups_n=4, per=10, kick_x=P0, y0=-5.0, y1=90.0):
    """Partículas que suben y se desvanecen. kind: 'dust', 'sparks', 'embers', 'bokeh', 'confetti',
    'data' (caen), 'stars' (flotan lento)."""
    x0, x1 = lay.span(margin=60)
    n = 0
    for i in range(groups_n):
        grp = L.new_group()
        for _ in range(per):
            x, y = lay.bx(rng.uniform(x0, x1)), rng.uniform(y0, y1)
            if kind == "sparks":
                dot(x, y, rng.choice((2.2, 3, 3.6)), C_HOTL, layer=B2, z=-2, hd=True, **lay.plane(grp).kw())
            elif kind == "embers":
                dot(x, y, rng.choice((2.5, 3.4)), C_RED, layer=B2, z=-2, hd=True, **lay.plane(grp).kw())
            elif kind == "bokeh":
                w = rng.choice((16, 22, 30))
                glow(x, y, w, w, C_GLOW2, oid=1886, layer=B2, z=-4, hd=True, **lay.plane(grp).kw())
            elif kind == "confetti":
                put(917, x, y, rng.choice((C_ACCL, C_LINE, C_HOTL)), sx=0.4, sy=0.4,
                    rot=rng.choice((0, 30, 45, 60)), layer=B2, z=-3, hd=True, **lay.plane(grp).kw())
            elif kind == "data":
                put(917, x, y, C_ACCL, sx=0.3, sy=0.6, layer=B2, z=-2, hd=True, **lay.plane(grp).kw())
            else:   # dust / stars
                d = rng.choice((0.35, 0.45, 0.6))
                put(917, x, y, C_PART, sx=d, sy=d, rot=45, layer=B2, z=-3, hd=True, **lay.plane(grp).kw())
            n += 1
        if kind == "sparks":
            rise_fade(grp, 190, 1.3, delay=0.43 * i, kick_x=kick_x)
        elif kind == "embers":
            rise_fade(grp, 160, 2.0, delay=0.5 * i, kick_x=kick_x, dx=-40)
        elif kind == "data":
            rise_fade(grp, -300, 1.8, delay=0.6 * i, kick_x=kick_x)
        elif kind == "bokeh":
            rise_fade(grp, 120, 7.0, delay=1.7 * i, kick_x=kick_x)
        elif kind == "stars":
            rise_fade(grp, 60, 6.0, delay=1.4 * i, kick_x=kick_x, dx=-30)
        else:
            rise_fade(grp, 260, 4.8, delay=0.95 * i, kick_x=kick_x)
    return n


def searchlights(lay, spots, period=2.8, swing=34, kick_x=P0, ch=C_BEAM, length=560):
    """Reflectores que barren el cielo (haces de brillos redondos: giran bien)."""
    beams = []
    for rel, ang in spots:
        c, b = L.new_group(), L.new_group()
        put(1764, lay.bx(rel), -15, C_HIDE, sx=0.3, sy=0.3, layer=B4, z=-50, **lay.plane(c).kw())
        glow_chain(lay.bx(rel), -15, ang, length, 22, 110, ch, n=10, layer=B4, z=-33, hd=True,
                   **lay.plane(b).kw())
        beams.append((b, c))
    for i, (b, c) in enumerate(beams):
        sgn = 1 if i % 2 == 0 else -1
        pingpong(period,
                 lambda g, b=b, c=c, sgn=sgn: rotate(b, c, swing * sgn, period, group=g, easing=SINE_IN_OUT),
                 lambda g, b=b, c=c, sgn=sgn: rotate(b, c, -swing * sgn, period, group=g, easing=SINE_IN_OUT),
                 kick_x=kick_x)
    return 11 * len(spots)


def eq_bars(lay, groups, x0=-150.0, x1=1150.0, step=22.0):
    """Barras escondidas tras el piso que saltan con el beat (4 grupos)."""
    n = 0
    for i, rel in enumerate(range(int(x0), int(x1), int(step))):
        q = i % 8
        grp = groups[q if q < 4 else 7 - q]
        put(211, lay.bx(rel), -46, C_EQ, sx=0.45, sy=3.0, layer=B3, z=-6, **lay.plane(grp).kw())
        put(211, lay.bx(rel), -0.5, C_CORE, sx=0.45, sy=0.08, layer=B3, z=-5, **lay.plane(grp).kw())
        n += 2
    return n


EQ_PATTERNS = [(40, 18, 30, 12), (18, 36, 14, 28), (30, 12, 40, 20), (14, 28, 20, 38), (58, 52, 58, 52)]


def eq_banks(groups):
    """Lanzadores de 'salto' del ecualizador (uno por patrón)."""
    banks = []
    for amps in EQ_PATTERNS:
        up, down = L.new_group(), L.new_group()
        for grp, a in zip(groups, amps):
            move(grp, 0, a, 0.07, group=up, easing=EASE_OUT)
            move(grp, 0, -a, 0.21, group=down, easing=EASE_IN)
        spawn(down, 0.08, group=up)
        banks.append(up)
    return banks


# ============================== cortinas (transiciones) ==============================
class Curtains:
    """Cortinas que cubren el FONDO (nunca el gameplay: van en B2, debajo de bloques y picos).
    Esperan estacionadas lejos; se acercan solo cuando se usan."""

    def __init__(self):
        self.lay = Layer("cortinas", -1, 319, mod=1.0, enter="none", exit="stay", drop=0.0)
        self.black, self.white = L.new_group(), L.new_group()
        self.park_b, self.park_w = L.new_group(), L.new_group()
        for grp, park, ch, z in ((self.black, self.park_b, C_BLACKOUT, 41), (self.white, self.park_w, C_FLASH, 40)):
            for rx in range(-280, 1400, 280):
                for y in (-200, 80, 360):
                    rect(self.lay.bx(rx), y, self.lay.bx(rx + 282), y + 282, ch, layer=B2, z=z,
                         **self.lay.plane(grp, park).kw())
            alpha(grp, 0, 0, x=P0)
            move(park, 0, -3000, 0, x=P0)

    def _use(self, grp, park, x_in, x_out):
        move(park, 0, 3000, 0, x=x_in)
        move(park, 0, -3000, 0, x=x_out)

    def flash(self, k, peak=0.8, fade_beats=1.0, attack=0.0):
        """Destello blanco del fondo en el beat k."""
        x = X(k)
        self._use(self.white, self.park_w, x - 40 - SPEED * attack, x + SPEED * sec(fade_beats) + 40)
        if attack:
            alpha(self.white, peak, attack, x=x - SPEED * attack)
        else:
            alpha(self.white, peak, 0, x=x)
        alpha(self.white, 0, sec(fade_beats), x=x + 2)

    def blackout(self, k_in, k_out, fade_in=0.5, fade_out=0.25, level=1.0):
        """Apagón del fondo de k_in a k_out (en beats; las rampas en beats)."""
        xi, xo = X(k_in), X(k_out)
        self._use(self.black, self.park_b, xi - 40, xo + SPEED * sec(fade_out) + 40)
        alpha(self.black, level, sec(fade_in), x=xi)
        alpha(self.black, 0, sec(fade_out), x=xo)
