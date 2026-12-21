"""Piezas de decoración del remaster (edificios en 3D, autopistas, bocinas, reactores, planetas,
cubos y túneles en perspectiva...). Cada función recibe un Plane (grupos de la capa) y regresa
lo que ocupa, para que las escenas las acomoden.

Orden de capas (dentro de una capa el juego dibuja lo que tiene blending DEBAJO de lo normal):
  B5  cielo, piezas centrales (sol, luna...) y ciudad lejana
  B4  luces lejanas | estructuras medias
  B3  luces medias | estructuras cercanas
  B2  luces cercanas, partículas, cortinas de transición (encima de todo el fondo)
  B1  gameplay y sus brillos      T1 contornos de neón      T2 primer plano
"""
from __future__ import annotations

import math

from remaster_kit import *  # noqa: F401,F403
import neon_font as NF

WORDS_CITY = ["NEON", "24H", "DRIVE", "NIGHT"]
WORDS_FUN = ["BASS", "FLOW", "BEAT", "MAX"]
WORDS_HYPER = ["HYPER", "MAX", "FLOW", "TURBO"]


# ============================== utilidades ==============================
def center_obj(x, y, pl, cgrp, layer=B5):
    """Punto invisible que sirve de centro para girar un grupo."""
    put(1764, x, y, C_HIDE, sx=0.3, sy=0.3, layer=layer, z=-60, **pl.kw(cgrp))


def red_light(pl, x, y, reds, i, size=4.0, layer=B4):
    g = reds[i % len(reds)] if reds else None
    dot(x, y, size, C_RED, layer=layer, z=-26, **pl.kw(g))
    glow(x, y, 7 * size, 7 * size, C_REDG, oid=1887, layer=layer, z=-27, **pl.kw(g))


def windows_grid(pl, x0, x1, y0, y1, ch, groups, cw=11.0, rh=13.0, density=0.5, layer=B3, z=-12,
                 sx=0.6, sy=0.45):
    """Ventanas en filas: tramos encendidos (no al azar una por una: se ve como oficinas)."""
    cols, rows = int((x1 - x0) // cw), int((y1 - y0) // rh)
    if cols < 1 or rows < 1:
        return 0
    ox = x0 + ((x1 - x0) - cols * cw) / 2 + cw / 2
    n = 0
    for r in range(rows):
        if rng.random() > density * 1.6:
            continue
        c0 = rng.randrange(cols)
        c1 = min(cols, c0 + rng.choice((2, 3, 4, cols)))
        g = groups[(r * 7 + c0) % len(groups)] if groups else None
        for c in range(c0, c1):
            if rng.random() < 0.8:
                put(917, ox + c * cw, y0 + rh / 2 + r * rh, ch, sx=sx, sy=sy, layer=layer, z=z,
                    hd=True, **pl.kw(g))
                n += 1
    return n


# ============================== cajas en 3D (proyección oblicua) ==============================
def box3d(pl, x0, y0, w, h, d, front, side, top, edge=None, layer=B4, z=-10, edge_layer=None,
          top_face=True, side_face=True):
    """Caja con volumen: frente, cara lateral (derecha) y cara de arriba, con la profundidad
    hacia arriba a la derecha (igual que el volumen de los bloques del gameplay).
    edge: canal para las aristas de luz (opcional)."""
    dx = dy = d * 0.7071
    rect(x0, y0, x0 + w, y0 + h, front, layer=layer, z=z, **pl.kw())
    if side_face:
        para_v(x0 + w, y0, y0 + h, dx, dy, side, layer=layer, z=z - 1, **pl.kw())
    if top_face:
        para_h(x0, x0 + w, y0 + h, dx, dy, top, layer=layer, z=z - 1, **pl.kw())
    n = 1 + (3 if side_face else 0) + (3 if top_face else 0)
    if edge is not None:
        el = edge_layer if edge_layer is not None else layer
        lines = [(x0, y0 + h, x0 + w, y0 + h), (x0 + w, y0, x0 + w, y0 + h),
                 (x0 + w, y0 + h, x0 + w + dx, y0 + h + dy)]
        if top_face:
            lines += [(x0, y0 + h, x0 + dx, y0 + h + dy), (x0 + dx, y0 + h + dy, x0 + w + dx, y0 + h + dy)]
        if side_face:
            lines += [(x0 + w + dx, y0 + dy, x0 + w + dx, y0 + h + dy)]
        for a, b, c, e in lines:
            seg(a, b, c, e, edge, oid=1753, thick=1.2, layer=el, z=z + 2, **pl.kw())
        n += len(lines)
    return n


# ============================== ciudad lejana ==============================
def far_piece(pl, x, style, lights, reds, smoke, i, hs=1.0, ch=C_FAR, base=-10.0, lit=True):
    """Una pieza de la ciudad lejana; devuelve el ancho que ocupa. lit=False: solo silueta (para la
    fila de atrás: sus luces irían en una capa de encima y se verían sobre la fila de enfrente)."""
    if style in ("city", "clouds", "dusk"):
        w = rng.choice((36, 48, 60, 76, 92))
        h = rng.choice((60, 80, 100, 125, 150, 175)) * hs
        rect(x, base, x + w, h, ch, layer=B5, z=-20, **pl.kw())
        top = h
        if rng.random() < 0.55:                       # escalonado (setback)
            iw = w * rng.choice((0.5, 0.65))
            ih = rng.choice((14, 22, 32)) * hs
            ox = x + rng.choice(((w - iw) / 2, 0.0, w - iw))
            rect(ox, top, ox + iw, top + ih, ch, layer=B5, z=-20, **pl.kw())
            top += ih
            if rng.random() < 0.5:
                rect(ox + iw * 0.3, top, ox + iw * 0.7, top + 10 * hs, ch, layer=B5, z=-20, **pl.kw())
                top += 10 * hs
        if rng.random() < 0.45:                       # antena con luz roja
            ax, ah = x + w * rng.uniform(0.3, 0.7), rng.choice((20, 30, 44)) * hs
            seg(ax, top, ax, top + ah, ch, oid=1753, thick=1.5, layer=B5, z=-20, **pl.kw())
            if lit:
                red_light(pl, ax, top + ah, reds, i)
        # ventanas lejanas: columnas de puntos
        col = x + rng.uniform(5, 9)
        while lit and col < x + w - 4:
            if rng.random() < 0.42:
                y = 12.0
                while y < h - 10:
                    if rng.random() < 0.6:
                        put(917, col, y, C_FARLIT, sx=0.4, sy=0.32, layer=B4, z=-28, hd=True,
                            **pl.kw(lights[int(col + y) % len(lights)] if lights else None))
                    y += 9
            col += 9
        if style == "clouds" and rng.random() < 0.5:
            cy = rng.uniform(30, 80) * hs
            for _ in range(3):
                ww = rng.uniform(70, 150)
                glow(x + rng.uniform(-30, w + 30), cy + rng.uniform(-14, 14), ww,
                     ww * rng.uniform(0.28, 0.42), C_CLOUD, layer=B5, z=-16, **pl.kw())
        return w
    if style == "industry":
        r = rng.random()
        if r < 0.35:   # chimenea con humo
            w, h = rng.choice((12, 16, 20)), rng.choice((110, 135, 160)) * hs
            rect(x, base, x + w, h, ch, layer=B5, z=-20, **pl.kw())
            rect(x - 2, h - 6, x + w + 2, h, C_FARD, layer=B5, z=-19, **pl.kw())
            for t in (0.35, 0.6):
                rect(x - 1, h * t - 2, x + w + 1, h * t + 2, C_FARD, layer=B5, z=-19, **pl.kw())
            if lit:
                red_light(pl, x + w / 2, h + 3, reds, i, size=3.5)
            if smoke and lit:
                for j in range(3):
                    ww = 26 + 10 * j
                    glow(x + w / 2 + 6 * j, h + 14 + 16 * j, ww, ww * 0.7, C_SMOKE, layer=B5, z=-18,
                         hd=True, **pl.kw(smoke[(i + j) % len(smoke)]))
            return w
        if r < 0.55:   # tanque
            w = rng.choice((40, 50, 60))
            h = rng.choice((35, 45)) * hs
            rect(x, base, x + w, h, ch, layer=B5, z=-20, **pl.kw())
            disc(x + w / 2, h, w / 2, ch, parts=(0, 1), layer=B5, z=-20, **pl.kw())
            return w
        w = rng.choice((60, 80, 110))   # nave industrial con techo de dientes
        h = rng.choice((40, 55, 70)) * hs
        rect(x, base, x + w, h, ch, layer=B5, z=-20, **pl.kw())
        t = 0.0
        while t + 20 <= w:
            tri(x + t, h, x + t + 20, h + 14, "bl", ch, layer=B5, z=-20, **pl.kw())
            t += 20
        return w
    if style == "spires":
        w = rng.choice((8, 10, 14, 18, 28))
        h = (rng.choice((100, 130, 160, 190)) if w < 25 else rng.choice((50, 70))) * hs
        rect(x, base, x + w, h, ch, layer=B5, z=-20, **pl.kw())
        if w < 25:
            tri(x, h, x + w / 2, h + w * 1.2, "br", ch, layer=B5, z=-20, **pl.kw())
            tri(x + w / 2, h, x + w, h + w * 1.2, "bl", ch, layer=B5, z=-20, **pl.kw())
            if lit:
                dot(x + w / 2, h + w * 1.2 + 3, 3.5, C_FARLIT, layer=B4, z=-27,
                    **pl.kw(lights[i % len(lights)] if lights else None))
        return w
    if style == "domes":
        r = rng.choice((22, 30, 40))
        w = 2 * r
        rect(x, base, x + w, 14, ch, layer=B5, z=-20, **pl.kw())
        disc(x + r, 14, r, ch, parts=(0, 1), layer=B5, z=-20, **pl.kw())
        if rng.random() < 0.6:
            ax = x + r
            seg(ax, 14 + r, ax, 14 + r + 26, ch, oid=1753, thick=1.5, layer=B5, z=-20, **pl.kw())
            if lit:
                dot(ax, 14 + r + 26, 4, C_FARLIT, layer=B4, z=-27,
                    **pl.kw(lights[i % len(lights)] if lights else None))
        return w
    # bunkers (alerta): bloques bajos con luces rojas
    w = rng.choice((70, 90, 120))
    h = rng.choice((40, 55, 70)) * hs
    rect(x, base, x + w, h, ch, layer=B5, z=-20, **pl.kw())
    rect(x + w * 0.4, h, x + w * 0.6, h + 10, ch, layer=B5, z=-20, **pl.kw())
    if lit:
        red_light(pl, x + w * 0.5, h + 13, reds, i, size=4.5)
    return w


def far_row(lay, style, lights=None, reds=None, smoke=None, hs=1.0, ch=C_FAR, gap=(0, 0, 6, 12, 20),
            base=-10.0, extra=None, lit=True):
    """Llena el ancho que se ve de una capa con piezas lejanas. extra: grupo adicional."""
    pl = lay.plane(extra)
    x, end = lay.span()
    x += rng.uniform(0, 25)
    i = 0
    while x < end:
        w = far_piece(pl, lay.bx(x), style, lights, reds, smoke, i, hs=hs, ch=ch, base=base, lit=lit)
        x += w + rng.choice(gap)
        i += 1
    return i


# ============================== estructuras medias ==============================
def billboard(pl, cx, cy, w, word, tube=C_ACCL, flick=None, layer=B4):
    """Anuncio con marco de neón y palabra en letra de neón."""
    h = 34.0
    for px in (cx - w * 0.3, cx + w * 0.3):
        rect(px - 1.5, cy - h / 2 - 16, px + 1.5, cy - h / 2, C_MID, layer=layer, z=-9, **pl.kw())
    rect(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, C_MIDD, layer=layer, z=-9, **pl.kw())
    put(1011, cx, cy, C_ACCG, sx=(w - 6) / 30, sy=(h - 6) / 29.5, layer=B3, z=-11, **pl.kw())
    NF.neon_box(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, C_ACCD, cut=5, layer=B3, z=-10,
                groups=pl.groups + ([flick] if flick else []), fixed=pl.fixed)
    n = 0
    if word:
        size = min(16.0, (w - 14) / max(1.0, NF.text_width(word, 1.0) + 0.2))
        n += NF.neon_text(word, cx, cy, size, tube=tube, halo=None, thick=0.8, layer=B3, z=-8,
                          slant=0.15, groups=pl.groups + ([flick] if flick else []), fixed=pl.fixed)
    glow(cx, cy, w * 1.5, h * 2.4, C_GLOW2, layer=B3, z=-14, hd=True, **pl.kw())
    return n + 14


def antenna(pl, x, yb, h, reds, i, ch=C_MID):
    seg(x, yb, x, yb + h, ch, oid=1202, thick=0.7, layer=B4, z=-9, **pl.kw())
    for t in (0.4, 0.7):
        seg(x - 7 * (1 - t), yb + h * t, x + 7 * (1 - t), yb + h * t, ch, oid=1753, thick=1.4,
            layer=B4, z=-9, **pl.kw())
    red_light(pl, x, yb + h + 2, reds, i, layer=B3)


def tower3d(pl, x, hs, lights, reds, i, words=None, flick=None, w=None, h=None, depth=None,
            crown=None):
    """Torre con volumen: frente con ventanas, cara lateral oscura, azotea, aristas de luz y
    remate (anuncio, antena, aguja o tanque). Devuelve (ancho, espacio)."""
    w = w or rng.choice((60, 72, 86, 100, 116))
    h = (h or rng.choice((110, 135, 160, 185, 210))) * hs
    d = depth or rng.choice((18, 24, 30))
    yb = -10.0
    box3d(pl, x, yb, w, h + 10, d, C_MID, C_MIDD, C_FACE_TOP, edge=C_MIDLIT, layer=B4, z=-10,
          edge_layer=B3)
    # franjas de pisos y ventanas
    yy = yb + 38 + rng.choice((0, 15, 30))
    while yy < yb + h - 20:
        rect(x + 3, yy - 2, x + w - 3, yy + 2, C_MIDD, layer=B4, z=-9, **pl.kw())
        yy += rng.choice((45, 60, 75))
    windows_grid(pl, x + 6, x + w - 6, yb + 22, yb + h - 6, C_WIN, lights,
                 density=rng.choice((0.2, 0.3, 0.4)))
    top = yb + h + 10
    dxy = d * 0.7071
    kind = crown or rng.choice(("board", "antenna", "spire", "tank", "none"))
    if kind == "board" and words and w >= 70:
        n_word = words[i % len(words)]
        billboard(pl, x + w / 2 + dxy / 2, top + dxy + 30, w * 0.9, n_word, flick=flick)
    elif kind == "antenna":
        antenna(pl, x + w * rng.uniform(0.35, 0.65) + dxy / 2, top + dxy / 2,
                rng.choice((30, 45, 60)) * (0.6 + 0.4 * hs), reds, i)
    elif kind == "spire":
        sw = w * 0.36
        sx0 = x + (w - sw) / 2 + dxy / 2
        rect(sx0, top + dxy / 2, sx0 + sw, top + dxy / 2 + 16, C_MID, layer=B4, z=-9, **pl.kw())
        tri(sx0, top + dxy / 2 + 16, sx0 + sw / 2, top + dxy / 2 + 60 * hs, "br", C_MID, layer=B4,
            z=-9, **pl.kw())
        tri(sx0 + sw / 2, top + dxy / 2 + 16, sx0 + sw, top + dxy / 2 + 60 * hs, "bl", C_MIDD,
            layer=B4, z=-9, **pl.kw())
        red_light(pl, sx0 + sw / 2, top + dxy / 2 + 62 * hs, reds, i, layer=B3)
    elif kind == "tank":
        r = rng.choice((12, 15))
        cx = x + w * rng.uniform(0.3, 0.7) + dxy / 2
        yb2 = top + dxy / 2
        for px in (cx - r * 0.7, cx + r * 0.7):
            rect(px - 1, yb2, px + 1, yb2 + 12, C_MID, layer=B4, z=-9, **pl.kw())
        rect(cx - r, yb2 + 12, cx + r, yb2 + 12 + r * 1.4, C_MID, layer=B4, z=-9, **pl.kw())
        disc(cx, yb2 + 12 + r * 1.4, r, C_MID, parts=(0, 1), layer=B4, z=-9, **pl.kw())
    glow(x + w, yb + h * 0.6, 44, h * 1.1, C_GLOW2, layer=B3, z=-15, hd=True, **pl.kw())
    return w + dxy, rng.choice((16, 28, 44, 64))


def highway(pl, x0, x1, deck, lanes, ch=C_MID, chd=C_MIDD, lit=C_MIDLIT, every=260.0):
    """Autopista elevada: tablero con barandal, columnas, lámparas y luces de autos que corren."""
    n = 0
    for a, b in [(x0 + i * 240.0, min(x1, x0 + (i + 1) * 240.0)) for i in range(int((x1 - x0) // 240) + 1)]:
        if b - a < 2:
            continue
        rect(a, deck - 10, b, deck + 3, ch, layer=B4, z=-10, **pl.kw())
        seg(a, deck + 3, b, deck + 3, lit, oid=1202, layer=B3, z=-10, **pl.kw())
        seg(a, deck - 10, b, deck - 10, lit, oid=1753, layer=B3, z=-10, **pl.kw())
        seg(a, deck + 11, b, deck + 11, chd, oid=1753, thick=1.3, layer=B4, z=-9, **pl.kw())
        n += 4
        t = a
        while t < b:
            seg(t, deck + 3, t, deck + 11, chd, oid=1753, layer=B4, z=-9, **pl.kw())
            t += 24
            n += 1
    px = x0 + every / 2
    while px < x1:
        rect(px - 9, -10, px + 9, deck - 10, ch, layer=B4, z=-10, **pl.kw())
        rect(px - 16, deck - 17, px + 16, deck - 10, chd, layer=B4, z=-9, **pl.kw())
        seg(px + 9, -10, px + 9, deck - 17, lit, oid=1753, layer=B3, z=-10, **pl.kw())
        for lx in (px - 60, px + 60):
            dot(lx, deck - 13, 3, C_HOTL, layer=B3, z=-9, **pl.kw())
            glow(lx, deck - 40, 34, 58, C_HOTG2, layer=B3, z=-12, hd=True, **pl.kw())
        px += every
        n += 7
    if lanes:
        t = x0 + 10
        while t < x1 - 10:
            dot(t, deck + 7, 3.2, C_HOTL, layer=B3, z=-8, hd=True, **pl.kw(lanes[0]))
            glow(t, deck + 7, 26, 10, C_HOTG, oid=1887, layer=B3, z=-9, hd=True, **pl.kw(lanes[0]))
            dot(t + 30, deck + 7, 3.2, C_RED, layer=B3, z=-8, hd=True, **pl.kw(lanes[1]))
            glow(t + 30, deck + 7, 22, 9, C_REDG, oid=1887, layer=B3, z=-9, hd=True, **pl.kw(lanes[1]))
            t += 60
            n += 4
    return n


def walkway(pl, xa, xb, y, runner_groups=None, ch=C_MID, lit=C_ACCD):
    """Pasarela entre torres: tubo con barandal y luces que corren."""
    rect(xa, y - 5, xb, y + 3, ch, layer=B4, z=-8, **pl.kw())
    seg(xa, y + 3, xb, y + 3, lit, oid=468, layer=B3, z=-8, **pl.kw())
    seg(xa, y + 12, xb, y + 12, ch, oid=1753, layer=B4, z=-8, **pl.kw())
    t = xa + 12
    i = 0
    while t < xb - 6:
        seg(t, y + 3, t, y + 12, ch, oid=1753, layer=B4, z=-8, **pl.kw())
        if runner_groups:
            dot(t, y - 1, 3, C_ACCL, layer=B3, z=-7, hd=True, **pl.kw(runner_groups[i % len(runner_groups)]))
        t += 18
        i += 1
    return 3 + 2 * i


# ---------------- entretenimiento ----------------
def speaker_stack(pl, x, hs, woof, w=None):
    w = (w or rng.choice((60, 72))) * (0.75 + 0.25 * hs)
    h1, h2 = w * 1.05, w * 0.85
    n = 0
    for y0, hh in ((-10.0, h1 + 10), (h1, h2)):
        box3d(pl, x, y0, w, hh, 14, C_MID, C_MIDD, C_FACE_TOP, edge=C_MIDLIT, layer=B4, z=-10,
              edge_layer=B3, top_face=(y0 > 0))
        cx, cy = x + w / 2, y0 + hh / 2 + (5 if y0 < 0 else 0)
        r = w * 0.32
        disc(cx, cy, r, C_MIDD, layer=B4, z=-8, **pl.kw())
        ring(cx, cy, r, C_ACCD, layer=B3, z=-9, **pl.kw(woof))
        ring(cx, cy, r * 0.62, C_ACCD, oid=1836, layer=B3, z=-9, **pl.kw(woof))
        dot(cx, cy, r * 0.45, C_ACCD, layer=B3, z=-8, **pl.kw(woof))
        n += 20
    return w + 10, rng.choice((50, 80, 120))


def video_screen(pl, cx, cy, w, h, bars):
    """Pantalla gigante con ecualizador: las barras están en 4 grupos que suben con el beat."""
    rect(cx - w / 2 - 6, cy - h / 2 - 6, cx + w / 2 + 6, cy + h / 2 + 6, C_MIDD, layer=B4, z=-10, **pl.kw())
    rect(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, C_FG, layer=B4, z=-9, **pl.kw())
    NF.neon_box(cx - w / 2 - 3, cy - h / 2 - 3, cx + w / 2 + 3, cy + h / 2 + 3, C_LINE2, cut=6,
                layer=B3, z=-10, groups=pl.groups, fixed=pl.fixed)
    nb = int(w // 12)
    n = 20
    for i in range(nb):
        bx = cx - w / 2 + 6 + i * 12
        grp = bars[(i * 5 + i // 3) % len(bars)]
        for j in range(int(h // 9) - 1):
            y = cy - h / 2 + 6 + j * 9
            ch = C_ACCL if j < 3 else (C_LINE if j < 6 else C_HOTL)
            put(917, bx, y, ch, sx=0.55, sy=0.4, layer=B3, z=-8, hd=j > 1,
                **pl.kw(grp if j >= 1 else None))
            n += 1
    glow(cx, cy, w * 1.4, h * 1.6, C_GLOW2, layer=B3, z=-14, hd=True, **pl.kw())
    return n


def truss(pl, x0, x1, y, h=14.0, ch=C_MIDD):
    """Viga de escenario (celosía)."""
    hseg_ = [(x0, y, x1, y), (x0, y + h, x1, y + h)]
    for a, b, c, d in hseg_:
        for i in range(int((x1 - x0) // 200) + 1):
            s, e = x0 + i * 200, min(x1, x0 + (i + 1) * 200)
            if e - s > 1:
                seg(s, b, e, d, ch, oid=1753, thick=1.6, layer=B4, z=-8, **pl.kw())
    t, up = x0, True
    while t + h <= x1:
        seg(t, y if up else y + h, t + h, y + h if up else y, ch, oid=1753, layer=B4, z=-8, **pl.kw())
        t += h
        up = not up
    return int((x1 - x0) / h) + 4


# ---------------- industria ----------------
def turbine(pl, cx, cy, r, spin_dir=1):
    """Turbina: carcasa, engrane que gira solo y aro de luz."""
    disc(cx, cy, r + 8, C_MIDD, layer=B4, z=-10, **pl.kw())
    ring(cx, cy, r + 8, C_MIDLIT, oid=1836, layer=B3, z=-9, **pl.kw())
    put(86 if spin_dir > 0 else 87, cx, cy, C_MID, sx=r / 46, sy=r / 46, layer=B4, z=-9, **pl.kw())
    disc(cx, cy, r * 0.22, C_MIDD, layer=B4, z=-8, **pl.kw())
    dot(cx, cy, r * 0.16, C_ACCL, layer=B3, z=-8, **pl.kw())
    glow(cx, cy, 2.4 * r, 2.4 * r, C_GLOW2, layer=B3, z=-14, hd=True, **pl.kw())
    return 12


def pipe_run(pl, x0, x1, y, r, flow_g=None, ch=C_MID, chd=C_MIDD):
    """Tubo horizontal con uniones y luces que corren por dentro."""
    n = 0
    for a in range(int((x1 - x0) // 220) + 1):
        s, e = x0 + a * 220, min(x1, x0 + (a + 1) * 220)
        if e - s < 2:
            continue
        rect(s, y - r, e, y + r, ch, layer=B4, z=-9, **pl.kw())
        seg(s, y + r - 0.5, e, y + r - 0.5, C_MIDLIT, oid=1753, layer=B3, z=-9, **pl.kw())
        n += 2
    t = x0 + 30
    while t < x1 - 10:
        rect(t - 5, y - r - 3, t + 5, y + r + 3, chd, layer=B4, z=-8, **pl.kw())
        t += 70
        n += 1
    if flow_g:
        t = x0 + 15
        while t < x1 - 15:
            dot(t, y, r * 0.9, C_ACCL, layer=B3, z=-8, hd=True, **pl.kw(flow_g))
            t += 60
            n += 1
    return n


def cooling_tower(pl, x, w, h, steam):
    """Torre de enfriamiento (trapecio con cintura) con vapor."""
    mid = h * 0.62
    trap_h(x, x + w, -10, x + w * 0.18, x + w * 0.82, mid, C_MID, layer=B4, z=-10, **pl.kw())
    trap_h(x + w * 0.18, x + w * 0.82, mid, x + w * 0.1, x + w * 0.9, h, C_MID, layer=B4, z=-10, **pl.kw())
    seg(x + w * 0.1, h, x + w * 0.9, h, C_MIDLIT, oid=468, layer=B3, z=-9, **pl.kw())
    for t in (0.25, 0.45):
        y = h * t
        seg(x + w * (0.05 + 0.13 * t / 0.62), y, x + w * (0.95 - 0.13 * t / 0.62), y, C_MIDD,
            oid=1753, thick=1.4, layer=B4, z=-9, **pl.kw())
    if steam:
        for j in range(3):
            ww = w * (0.6 + 0.25 * j)
            glow(x + w / 2 + 5 * j, h + 16 + 18 * j, ww, ww * 0.6, C_SMOKE, layer=B4, z=-8, hd=True,
                 **pl.kw(steam[j % len(steam)]))
    return 10


def chimney(pl, x, w, h, smoke, reds, i):
    rect(x, -10, x + w, h, C_MID, layer=B4, z=-10, **pl.kw())
    seg(x + w - 0.6, -10, x + w - 0.6, h, C_MIDLIT, oid=1753, layer=B3, z=-10, **pl.kw())
    for t in (0.3, 0.55, 0.8):
        rect(x - 2, h * t - 3, x + w + 2, h * t + 3, C_MIDD, layer=B4, z=-9, **pl.kw())
    red_light(pl, x + w / 2, h + 4, reds, i, layer=B3)
    if smoke:
        for j in range(3):
            ww = 22 + 10 * j
            glow(x + w / 2 + 4 * j, h + 14 + 15 * j, ww, ww * 0.7, C_SMOKE, layer=B4, z=-8, hd=True,
                 **pl.kw(smoke[(i + j) % len(smoke)]))
    return 9


# ---------------- alerta ----------------
def hazard_stripes(pl, x0, y0, x1, y1, ch=C_ACCD, step=16.0, layer=B3, z=-8, hd=False):
    """Franjas de peligro en diagonal dentro de una caja (líneas inclinadas recortadas)."""
    n = 0
    t = x0 - (y1 - y0)
    while t < x1:
        a = (max(t, x0), y0 + max(0.0, x0 - t))
        bx = t + (y1 - y0)
        b = (min(bx, x1), y1 - max(0.0, bx - x1))
        if b[0] - a[0] > 1:
            seg(a[0], a[1], b[0], b[1], ch, oid=1202, thick=1.6, layer=layer, z=z, hd=hd, **pl.kw())
            n += 1
        t += step
    return n


def warning_panel(pl, cx, cy, w, h, word, flash=None, sub=None):
    """Panel de emergencia: caja oscura, franjas de peligro arriba y abajo, palabra en neón."""
    rect(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, C_MIDD, layer=B4, z=-9, **pl.kw())
    n = 1
    for y0, y1 in ((cy + h / 2 - 9, cy + h / 2 - 2), (cy - h / 2 + 2, cy - h / 2 + 9)):
        n += hazard_stripes(pl, cx - w / 2 + 3, y0, cx + w / 2 - 3, y1, step=12)
    gl = pl.groups + ([flash] if flash else [])
    NF.neon_box(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, C_RED, cut=5, layer=B3, z=-10,
                groups=gl, fixed=pl.fixed)
    size = min(h * 0.36, (w - 16) / max(1.0, NF.text_width(word, 1.0) + 0.2))
    n += NF.neon_text(word, cx, cy + (4 if sub else 0), size, tube=C_RED, halo=None, thick=0.8,
                      layer=B3, z=-8, slant=0.12, groups=gl, fixed=pl.fixed)
    if sub:
        n += NF.neon_text(sub, cx, cy - h * 0.25, size * 0.45, tube=C_ACCL, halo=None, thick=0.6,
                          layer=B3, z=-8, slant=0.1, groups=pl.groups, fixed=pl.fixed)
    glow(cx, cy, w * 1.4, h * 1.8, C_REDG, layer=B3, z=-14, hd=True, **pl.kw(flash))
    return n + 18


def lightning(pl, x, y0, y1, grp, jag=14.0, ch=C_WHITE):
    """Rayo (línea quebrada) que solo se ve cuando su grupo se enciende."""
    pts = [(x, y1)]
    y = y1
    while y > y0 + 20:
        y -= rng.uniform(18, 34)
        pts.append((x + rng.uniform(-jag, jag), max(y, y0)))
    for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
        seg(xa, ya, xb, yb, C_ACCL, oid=468, thick=1.6, layer=B3, z=-7, **pl.kw(grp))
        seg(xa, ya, xb, yb, ch, oid=1753, layer=B3, z=-6, **pl.kw(grp))
    glow(x, (y0 + y1) / 2, 60, y1 - y0, C_ACCG, layer=B3, z=-12, hd=True, **pl.kw(grp))
    return 2 * len(pts) + 1


def beacon(pl, x, y, i, size=1.0, layer=B3, kick_x=P0):
    """Luz giratoria: haz de brillos redondos que gira sobre el foco (seguro al girar)."""
    c, b = L.new_group(), L.new_group()
    put(1764, x, y, C_HIDE, sx=0.3, sy=0.3, layer=layer, z=-30, **pl.kw(c))
    dot(x, y, 5 * size, C_RED, layer=layer, z=-8, **pl.kw())
    glow(x, y, 30 * size, 30 * size, C_REDG, oid=1886, layer=layer, z=-12, **pl.kw())
    for ang in (0, 180):
        glow_chain(x, y, ang, 150 * size, 10 * size, 44 * size, C_REDG, n=6, layer=layer, z=-13,
                   **pl.kw(b))
    loop(1.1, lambda g: rotate(b, c, 180, 1.1, group=g), kick_x=kick_x, kick_delay=0.13 * (i % 5))
    return 16


# ---------------- espacio ----------------
def planet(pl, cx, cy, R, tilt=-14.0, moon=True):
    """Planeta con anillos: nebulosa, mitad de atrás del anillo detrás del planeta y mitad de
    enfrente delante, bandas y una luna."""
    for ox, oy, w, h, ch in ((-1.6, 0.6, 5.0, 3.0, C_HORIZ2), (1.4, -0.5, 4.0, 2.6, C_ACCG),
                             (0.2, 1.0, 3.4, 2.0, C_HORIZ2)):
        glow(cx + ox * R, cy + oy * R, w * R, h * R, ch, layer=B5, z=-38, hd=True, **pl.kw())
    glow(cx, cy, 2.4 * R, 2.4 * R, C_HOTG2, layer=B5, z=-36, **pl.kw())
    for q in (0, 1):
        ellipse_arc(cx, cy, 2.05 * R, 0.42 * R, q, C_RINGP, tilt=tilt, layer=B5, z=-32, **pl.kw())
    disc(cx, cy, R, C_PLANET, layer=B5, z=-31, **pl.kw())
    disc(cx - 0.17 * R, cy - 0.1 * R, 0.8 * R, C_PLANETD, layer=B5, z=-30, **pl.kw())
    for oy, w in ((0.25, 1.4), (-0.15, 1.6), (-0.45, 1.1)):
        glow(cx - 0.1 * R, cy + oy * R, w * R, 0.12 * R, C_PLANET, layer=B5, z=-29, ohsv=hsv(v=0.6),
             **pl.kw())
    for q in (2, 3):
        ellipse_arc(cx, cy, 2.05 * R, 0.42 * R, q, C_RINGP, tilt=tilt, layer=B5, z=-28, **pl.kw())
    n = 18
    if moon:
        mx, my, mr = cx - 2.3 * R, cy + 0.9 * R, 0.2 * R
        disc(mx, my, mr, C_SUN, oid=1838, layer=B5, z=-31, **pl.kw())
        disc(mx - 0.25 * mr, my + 0.1 * mr, 0.72 * mr, C_MOOND, oid=1838, layer=B5, z=-30, **pl.kw())
        glow(mx, my, 4 * mr, 4 * mr, C_HOTG2, layer=B5, z=-35, **pl.kw())
        n += 9
    return n


def ring_station(pl, cx, cy, r, spin_g, center_g, layer=B4):
    """Estación orbital: anillo de puntos que gira, rayos fijos y núcleo."""
    center_obj(cx, cy, pl, center_g, layer=layer)
    for i in range(20):
        a = 2 * math.pi * i / 20
        put(917, cx + r * math.cos(a), cy + r * math.sin(a), C_MIDLIT if i % 5 else C_ACCL,
            sx=0.5 if i % 5 else 0.8, sy=0.5 if i % 5 else 0.8, rot=45, layer=layer, z=-9,
            **pl.kw(spin_g))
    for a in (0, 90, 180, 270):
        ra = math.radians(a)
        seg(cx, cy, cx + (r - 4) * math.cos(ra), cy + (r - 4) * math.sin(ra), C_MIDD, oid=1753,
            thick=1.5, layer=layer, z=-10, **pl.kw())
    disc(cx, cy, r * 0.25, C_MIDD, layer=layer, z=-9, **pl.kw())
    dot(cx, cy, r * 0.15, C_ACCL, layer=B3, z=-8, **pl.kw())
    glow(cx, cy, r * 2.6, r * 2.6, C_GLOW2, layer=B3, z=-14, hd=True, **pl.kw())
    return 30


# ---------------- perspectiva (un punto de fuga) ----------------
def persp_cube(pl, cx, cy, s, vpx, vpy, depth=0.32, faces=True, edge=C_EDGE3D, layer=B4, z=-10):
    """Cubo en perspectiva de un punto: cara frontal (cuadrado) y la cara de atrás más chica hacia
    el punto de fuga; se dibujan las caras laterales que se ven (trapecios) y las aristas."""
    h = s / 2
    fx0, fx1, fy0, fy1 = cx - h, cx + h, cy - h, cy + h

    def back(px, py):
        return px + (vpx - px) * depth, py + (vpy - py) * depth

    bx0, by0 = back(fx0, fy0)
    bx1, by1 = back(fx1, fy1)
    n = 0
    if faces:
        # cara de arriba (si el punto de fuga está arriba del cubo) o de abajo
        if vpy > fy1:
            trap_h(fx0, fx1, fy1, bx0, bx1, by1, C_FACE_TOP, layer=layer, z=z - 1, **pl.kw())
            n += 3
        elif vpy < fy0:
            trap_h(bx0, bx1, by0, fx0, fx1, fy0, C_FACE_SIDE, layer=layer, z=z - 1, **pl.kw())
            n += 3
        if vpx > fx1:
            trap_v(fy0, fy1, fx1, by0, by1, bx1, C_FACE_SIDE, layer=layer, z=z - 1, **pl.kw())
            n += 3
        elif vpx < fx0:
            trap_v(by0, by1, bx0, fy0, fy1, fx0, C_FACE_SIDE, layer=layer, z=z - 1, **pl.kw())
            n += 3
        rect(fx0, fy0, fx1, fy1, C_FACE_FRONT, layer=layer, z=z, **pl.kw())
        n += 1
    corners = [(fx0, fy0), (fx1, fy0), (fx1, fy1), (fx0, fy1)]
    bcorners = [back(px, py) for px, py in corners]
    polyline(corners, edge, closed=True, oid=1753, thick=1.3, layer=layer, z=z + 2, **pl.kw())
    polyline(bcorners, edge, closed=True, oid=1753, thick=1.0, layer=layer, z=z - 2, **pl.kw())
    for (ax, ay), (bx, by) in zip(corners, bcorners):
        seg(ax, ay, bx, by, edge, oid=1753, thick=1.0, layer=layer, z=z + 1, **pl.kw())
    return n + 12


def tunnel_frames(lay, vpx, vpy, n, groups, w0=70.0, h0=48.0, grow=1.55, ch=C_LINE, core=C_CORE,
                  diamond=False, extra=None):
    """Túnel hacia un punto de fuga: marcos concéntricos (cada uno en su grupo, para la onda de
    luz que 'avanza') y líneas de perspectiva desde las esquinas."""
    cnt = 0
    frames = []
    w, h = w0, h0
    for i in range(n):
        if diamond:
            pts = [(vpx, vpy + h), (vpx + w, vpy), (vpx, vpy - h), (vpx - w, vpy)]
        else:
            pts = [(vpx - w, vpy - h), (vpx + w, vpy - h), (vpx + w, vpy + h), (vpx - w, vpy + h)]
        g = groups[i % len(groups)]
        polyline(pts, ch, closed=True, thick=1.0 + 0.25 * i, layer=B4, z=-12 + i,
                 **lay.plane(g, extra).kw())
        polyline(pts, core, closed=True, oid=1753, thick=0.8, layer=B4, z=-11 + i, hd=True,
                 **lay.plane(g, extra).kw())
        frames.append(pts)
        cnt += 8
        w *= grow
        h *= grow
    outer = frames[-1]
    for (ax, ay), (bx, by) in zip(frames[0], outer):
        seg(ax, ay, bx, by, C_LINE2, oid=1753, thick=1.2, layer=B4, z=-14, **lay.plane(extra).kw())
        cnt += 1
    return cnt, frames
