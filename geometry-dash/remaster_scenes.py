"""Escenas del remaster: capas por escena, transiciones distintas, deco cercana y efectos con la
música. Cada escena anota sus momentos en la tabla de sincronización (note)."""
from __future__ import annotations

import math

import gameplay_r as GR
import neon_font as NF
import remaster_focals as FO
import remaster_pieces as PI
from close_to_me import X, BEAT, SPEED
from remaster_kit import *  # noqa: F401,F403

# ============================== cámara: qué se ve en cada modo ==============================
VIEW = {"cube": (-91, 229), "robot": (-91, 229), "ship": (-10, 310), "ufo": (-10, 310),
        "wave": (-10, 310), "swing": (-10, 310), "ball": (-40, 280), "spider": (-40, 280)}


def mode_at(k):
    for k0, k1, m in GR.SECTIONS:
        if k0 <= k < k1:
            return m
    return "cube"


def xk(k):
    return X(k)


def dark_blinkers(n, kick_x, lo=0.15, periods=(0.9, 1.3, 1.7, 2.3)):
    """Parpadeos que empiezan apagados (opacidad 0) y se encienden al llegar a kick_x."""
    gs = blinkers(n, lo=lo, periods=periods, kick_x=kick_x)
    for g in gs:
        alpha(g, 0, 0, x=P0)
    return gs


def flicker_on(grp, x, final=1.0):
    """Encendido de neón con titileo (1 -> 0.3 -> 1)."""
    alpha(grp, final, 0.03, x=x)
    alpha(grp, 0.3 * final, 0.04, x=x + 15)
    alpha(grp, final, 0.05, x=x + 30)


def raise_group(grp, dy, k_start, beats, easing=EASE_OUT):
    """El grupo espera dy abajo y sube en k_start (para revelar partes de una escena)."""
    move(grp, 0, -dy, 0, x=P0)
    move(grp, 0, dy, sec(beats), x=X(k_start), easing=easing)


# ============================== cielo global ==============================
def global_sky():
    """Brillo del horizonte, estrellas y niebla: fijos a la pantalla todo el nivel."""
    lay = Layer("cielo", -1, 319, mod=1.0, enter="none", exit="stay", drop=0.0)
    starsg = L.new_group()     # las estrellas se pueden esconder (moviéndolas) en algunas escenas
    tw = blinkers(3, lo=0.2, periods=(1.1, 1.7, 2.5))
    n = FO.sky_glow(lay, 30, h=200)
    n += FO.sky_glow(lay, 4, h=34, step=105, w=220, z=-44)
    n += FO.stars(lay, 110, 105, 470, tw, extra=starsg)
    n += FO.haze(lay)
    return {"stars": starsg, "n": n}


# ============================== deco cercana (fija al mundo) ==============================
def street_lamp(x, h, light=None):
    """Poste con lámpara: cono de luz, charco de luz en el piso y destello horizontal."""
    rect(x - 2, 0, x + 2, h, C_NEAR, layer=B3, z=-5)
    rect(x - 2, h - 2, x + 26, h + 2, C_NEAR, layer=B3, z=-5)
    rect(x + 14, h - 7, x + 32, h + 1, C_NEAR, layer=B3, z=-4)
    seg(x + 2, 0, x + 2, h, C_LINE2, oid=1753, layer=B2, z=-12)
    bx, by = x + 23, h - 9
    grp = [light] if light else None
    dot(bx, by, 5, C_HOTL, layer=B2, z=-9, groups=grp)
    glow(bx, by, 30, 30, C_HOTG, oid=1886, layer=B2, z=-10, groups=grp)
    cone(bx, by - 2, by - 4, 0.42 * by, C_HOTB, layer=B2, z=-14, groups=grp, hd=True)
    glow(bx, 4, 130, 16, C_HOTG, layer=B2, z=-13, groups=grp)
    glow(bx, by, 170, 6, C_HOTG2, layer=B2, z=-11, groups=grp, hd=True)
    return 11


def neon_sign(x, y, word, grp, tube=C_ACCL, posts=True):
    """Letrero de neón con la letra propia: caja oscura, marco con esquinas cortadas, palabra y
    halo. 'grp' controla el encendido/parpadeo."""
    size = 26.0
    w = NF.text_width(word, size) + 0.18 * size + 30
    h = size + 22
    x0, x1, y0, y1 = x - w / 2, x + w / 2, y - h / 2, y + h / 2
    if posts:
        for px in (x0 + 12, x1 - 12):
            rect(px - 2, 0, px + 2, y0, C_NEAR, layer=B3, z=-5)
    rect(x0, y0, x1, y1, C_NEAR, layer=B3, z=-3)
    n = 3 + NF.neon_box(x0, y0, x1, y1, tube, cut=7, layer=B2, z=-10, groups=[grp])
    n += NF.neon_text(word, x, y, size, tube=tube, halo=C_ACCG if tube == C_ACCL else C_GLOW,
                      thick=1.1, layer=B2, z=-8, groups=[grp])
    glow(x, y, w * 1.6, h * 2.4, C_ACCG if tube == C_ACCL else C_GLOW, layer=B3, z=-14, groups=[grp])
    glow(x, 4, w * 1.3, 14, C_ACCG if tube == C_ACCL else C_GLOW, layer=B2, z=-13, groups=[grp], hd=True)
    return n + 2


def pillar(x, w, h, lights):
    rect(x - w / 2, 0, x + w / 2, h, C_NEAR, layer=B3, z=-4)
    seg(x - w / 2, 0, x - w / 2, h, C_LINE2, oid=468, layer=B2, z=-12)
    seg(x + w / 2, 0, x + w / 2, h, C_LINE2, oid=468, layer=B2, z=-12)
    seg(x - w / 2 - 6, h, x + w / 2 + 6, h, C_LINE, layer=B2, z=-12)
    seg(x - w / 2 - 6, h, x + w / 2 + 6, h, C_CORE, oid=1753, layer=B2, z=-11)
    put(1011, x, h - 14, C_GLOW2, sx=w / 30, sy=1.0, fy=True, layer=B2, z=-13)
    glow(x, h, w * 2.6, 56, C_GLOW, layer=B2, z=-14, hd=True)
    yy, i = 25.0, 0
    while yy < h - 15:
        dot(x, yy, 4, C_ACCL, layer=B2, z=-10, groups=[lights[i % len(lights)]], hd=True)
        yy += 25
        i += 1
    return 8 + i


def arch(x, r):
    ring(x, 0, r, C_LINE2, parts=(0, 1), layer=B2, z=-12)
    ring(x, 0, r - 11, C_ACCD, parts=(0, 1), layer=B2, z=-12)
    glow(x, r - 6, 2.0 * r, 60, C_GLOW2, layer=B2, z=-13, hd=True)
    return 5


def holo_panel(x, y, w, h, grp=None, word=None):
    """Panel holográfico flotante (detrás del gameplay)."""
    gl = [grp] if grp else None
    put(1011, x, y, C_ACCG, sx=w / 30, sy=h / 29.5, layer=B2, z=-14, groups=gl)
    n = 1 + NF.neon_box(x - w / 2, y - h / 2, x + w / 2, y + h / 2, C_ACCD, cut=4, thick=0.8,
                        layer=B2, z=-12, groups=gl)
    for i in range(3):
        yy = y + h / 2 - 8 - i * 7
        if yy < y - h / 2 + 5:
            break
        seg(x - w / 2 + 6, yy, x - w / 2 + 6 + (w - 12) * rng.uniform(0.3, 0.9), yy, C_ACCL,
            oid=1754, thick=1.2, layer=B2, z=-11, groups=gl)
        n += 1
    if word:
        n += NF.neon_text(word, x, y - h * 0.18, min(10.0, h * 0.3), tube=C_ACCL, halo=None, thick=0.6,
                          layer=B2, z=-10, groups=gl)
    return n


def near_city(occ, k0, k1, words, lights, lamp_light, sign_groups, step=(150, 230), clear_to=None):
    """Calle de la ciudad (solo donde el cubo va bajo): faroles, letreros, pilares y arcos.
    clear_to: antes de esa x solo se dejan los arcos (lo alto taparía el logo de la intro)."""
    n = 0
    x = X(k0) + 60
    wi = 0
    while x < X(k1) - 120:
        r = rng.random()
        mark, x_here, n_here, tall = len(L.objects), x, n, True
        low = occ.max_y(x - 50, x + 50) <= 15
        if r < 0.3 and occ.free(x, 34) and low:
            n += street_lamp(x, rng.choice((112, 128, 142)), lamp_light)
            x += rng.uniform(*step)
        elif r < 0.55 and occ.max_y(x - 95, x + 95) <= 15:
            word = words[wi % len(words)]
            n += neon_sign(x, rng.choice((150, 162, 174)), word, sign_groups[wi % len(sign_groups)])
            wi += 1
            x += rng.uniform(260, 340)
        elif r < 0.75 and occ.free(x, 40) and low:
            n += pillar(x, rng.choice((24, 30, 36)), rng.choice((90, 115, 140)), lights)
            x += rng.uniform(*step)
        elif r < 0.85 and occ.free(x, 80) and low:
            n += arch(x, rng.choice((60, 75, 90)))
            x += rng.uniform(*step)
            tall = False
        else:
            x += 80
        if clear_to is not None and tall and x_here < clear_to:
            del L.objects[mark:]          # (los números al azar ya se usaron: lo demás no cambia)
            n = n_here
    return n


# ============================== escena 1-2: NEON CITY ==============================
def scene_city(occ, curtains, shared):
    """Intro (0-32): la ciudad aparece por partes y el sol sale. Drop (32-64): todo se enciende
    con una onda expansiva; en la nave (48) la cámara se abre."""
    k_end = 63.6        # las puertas de la transición se cierran en 63.5
    n = 0
    # ---- logo de entrada (fijo a la pantalla, se enciende letra por letra) ----
    lay_logo = Layer("logo_intro", -1, 8.5, mod=1.0, enter="cut", exit="lift", exit_beats=1.5)
    frame_g, sub_g = L.new_group(), L.new_group()
    c, letters = FO.logo(lay_logo.plane(), lay_logo.bx(390), 140, 44, sub="V3 ULTIMATE REMASTER",
                         frame_g=frame_g, sub_g=sub_g)
    n += c
    for g in letters + [frame_g, sub_g]:
        alpha(g, 0, 0, x=P0)
    alpha(frame_g, 1, sec(2), x=X(0))
    for i, g in enumerate(letters[:4]):
        flicker_on(g, X(1 + 0.5 * i))
    for i, g in enumerate(letters[4:]):
        flicker_on(g, X(3 + 0.25 * i))
    alpha(sub_g, 1, sec(1), x=X(5.5))
    for g in letters + [frame_g, sub_g]:
        alpha(g, 0, sec(1), x=X(8))
    note(0, "Neon City (intro)", "Primer beat", "El marco del logo NEON OVERDRIVE aparece",
         "Letras encendiéndose una por una con titileo", "", "alpha (un grupo por letra)")
    note(3, "Neon City (intro)", "Golpes de la intro", "OVERDRIVE se enciende letra por letra", "", "",
         "alpha")

    # ---- sol (fijo a la pantalla) que sale durante la intro ----
    lay_sun = Layer("sol_ciudad", -1, k_end, mod=1.0, enter="cut", exit="cut")
    sunrise = L.new_group()
    c, sgr = FO.sun(lay_sun.plane(sunrise), lay_sun.bx(560), 128, 92, kick_x=X(4))
    n += c
    raise_group(sunrise, 330, 4, 22, easing=SINE_IN_OUT)
    move(sunrise, 0, 52, sec(1.5), x=X(47.25), easing=EASE_IN_OUT)       # la nave ve más arriba
    shock = FO.shockwaves(lay_sun.plane(sunrise), lay_sun.bx(560), 128, 92)
    note(4, "Neon City (intro)", "La intro sube de intensidad", "El sol synthwave sale despacio detrás de la ciudad",
         "Halo y anillos que giran", "", "move (22 beats, suave) + rotate")

    # ---- ciudad lejana: dos filas que suben por partes ----
    lay_far = Layer("ciudad_lejana", -1, k_end, mod=0.9, enter="cut", exit="cut")
    back, front = L.new_group(), L.new_group()
    lights_far = dark_blinkers(4, X(20), lo=0.25)
    reds = blinkers(2, lo=0.0, periods=(1.2, 1.9), kick_x=X(12))
    n += PI.far_row(lay_far, "city", None, None, hs=1.2, ch=C_FAR, extra=back, lit=False)
    n += PI.far_row(lay_far, "city", lights_far, reds, hs=0.8, ch=C_FARD, extra=front,
                    gap=(10, 20, 30, 45))
    raise_group(back, 300, 6, 3)
    raise_group(front, 300, 10, 3)
    note(6, "Neon City (intro)", "Golpe fuerte (beat par)", "La fila de edificios lejanos sube", "", "",
         "move (EASE_OUT)")
    note(10, "Neon City (intro)", "Golpe fuerte", "La segunda fila de edificios sube", "", "", "move")
    note(20, "Neon City (intro)", "Entra la melodía", "Se encienden las ventanas lejanas", "Parpadeos", "",
         "alpha (bucles)")

    # ---- estructuras medias: autopista y torres con volumen ----
    lay_mid = Layer("ciudad_media", -1, k_end, mod=0.65, enter="cut", exit="cut")
    midrise = L.new_group()
    lights_mid = dark_blinkers(3, X(24), lo=0.15, periods=(0.7, 1.1, 1.6))
    reds_mid = blinkers(2, lo=0.0, periods=(1.0, 1.6), kick_x=X(16))
    lanes = [L.new_group(), L.new_group()]
    flow(lanes[0], 60, 0, 0.8, kick_x=X(16))
    flow(lanes[1], -60, 0, 0.55, kick_x=X(16))
    boards = L.new_group()
    alpha(boards, 0, 0, x=P0)
    pl = lay_mid.plane(midrise)
    x0, x1 = lay_mid.span()
    n += PI.highway(pl, lay_mid.bx(x0), lay_mid.bx(x1), 92, lanes)
    x = x0 + rng.uniform(0, 40)
    i = 0
    while x < x1:
        w, gap = PI.tower3d(pl, lay_mid.bx(x), 0.82, lights_mid, reds_mid, i, words=PI.WORDS_CITY,
                            flick=boards)
        x += w + gap
        i += 1
    raise_group(midrise, 360, 14, 3)
    flicker_on(boards, X(24))
    note(14, "Neon City (intro)", "Golpe fuerte", "Suben las torres y la autopista", "Autos de luz corriendo",
         "", "move + move en bucle")
    note(24, "Neon City (intro)", "Antes del respiro", "Se encienden ventanas y anuncios", "Titileo de neón",
         "", "alpha")

    # ---- drop: reflectores y ecualizador ----
    lay_drop = Layer("ciudad_drop", 31.5, k_end, mod=1.0, enter="rise", exit="cut", enter_beats=1.0)
    n += FO.searchlights(lay_drop, ((120, 72), (430, 96), (760, 110)), kick_x=X(32))
    eqg = [L.new_group() for _ in range(4)]
    n += FO.eq_bars(lay_drop, eqg)
    shared["eq_city"] = FO.eq_banks(eqg)
    n += FO.particles(lay_drop, "dust", kick_x=X(32))
    n += FO.particles(lay_drop, "bokeh", groups_n=3, per=4, kick_x=X(32), y0=20, y1=160)

    # ---- transición 32: onda expansiva ----
    curtains.flash(32, peak=0.75, fade_beats=1.2)
    spawn(shock, x=X(32))
    shake(2.4, 0.35, x=X(32))
    zoom(1.06, sec(3.5), X(28.2), easing=EASE_IN)
    zoom(0.94, sec(1.0), X(32), easing=EASE_OUT)
    zoom(1.0, sec(2.0), X(34), easing=EASE_IN_OUT)
    zoom(0.9, sec(1.5), X(47.25), easing=EASE_IN_OUT)
    note(28, "Neon City (intro)", "Respiro (sin bajo)", "Todo se atenúa", "", "Zoom lento hacia adentro (1.06)",
         "zoom + color")
    note(32, "Neon City (drop 1)", "DROP 1", "Onda expansiva desde el sol; reflectores y ecualizador",
         "Destello del fondo, temblor", "Zoom hacia afuera (0.94)", "alpha + spawn + shake + zoom")
    note(48, "Neon City (drop 1)", "Nueva frase", "La nave despega; el sol sube con la cámara", "",
         "Zoom 0.9", "move + zoom")

    # ---- deco cercana ----
    lamp_light = L.new_group()
    lights = blinkers(3, lo=0.2, periods=(0.6, 0.95, 1.4))
    signs = [L.new_group() for _ in range(5)]
    for j, g in enumerate(signs):
        alpha(g, 0, 0, x=P0)
    words = ["NEON", "24H", "DRIVE", "NIGHT", "TURBO"]
    n += near_city(occ, 2, 47, words, lights, lamp_light, signs, clear_to=X(9))   # el logo se va en 9
    # los letreros se encienden con titileo poco antes de que lleguen a la pantalla
    for j, g in enumerate(signs):
        flicker_on(g, X(6 + 3 * j))
    shared["city_signs"] = signs
    return n


# ============================== transición 64: puertas ==============================
def doors_transition(k_close=62.5, k_shut=63.5, k_open=64.0):
    """Dos compuertas enormes cierran el fondo (detrás del gameplay) y se abren en otro distrito."""
    lay = Layer("puertas", k_close - 1.0, k_open + 1.6, mod=1.0, enter="cut", exit="cut")
    gl, gr = L.new_group(), L.new_group()
    W = 560.0
    mid = 430.0
    n = 0
    for grp, x0, side in ((gl, mid - W - 600, -1), (gr, mid + 600, 1)):
        pl = lay.plane(grp)
        bx0 = lay.bx(x0)
        for cx in range(4):
            for cy in range(3):
                rect(bx0 + cx * 140, -140 + cy * 190, bx0 + (cx + 1) * 140 + 1, -140 + (cy + 1) * 190 + 1,
                     C_FAR if (cx + cy) % 2 else C_FARD, layer=B3, z=34, **pl.kw())
                n += 1
            if 0 < cx:   # juntas verticales entre placas
                seg(bx0 + cx * 140, -140, bx0 + cx * 140, 430, C_LINE2, oid=1753, layer=B2, z=36,
                    **pl.kw())
                n += 1
        for yy in (-60, 40, 140, 240, 340):
            rect(bx0, yy - 5, bx0 + W, yy + 5, C_MID, layer=B3, z=35, **pl.kw())
            seg(bx0, yy + 5, bx0 + W, yy + 5, C_LINE2, oid=1753, layer=B2, z=36, **pl.kw())
            for rx in range(30, int(W), 70):   # remaches
                dot(bx0 + rx, yy, 2.2, C_MIDLIT, layer=B2, z=37, hd=True, **pl.kw())
                n += 1
            n += 2
        edge_x = bx0 + (W if side < 0 else 0)
        n += PI.hazard_stripes(pl, edge_x - 34 if side < 0 else edge_x, -140,
                               edge_x if side < 0 else edge_x + 34, 430, ch=C_HOTL, step=26,
                               layer=B2, z=36)
        seg(edge_x, -140, edge_x, 430, C_LINE, layer=B2, z=37, **pl.kw())
        seg(edge_x, -140, edge_x, 430, C_CORE, oid=1753, layer=B2, z=38, **pl.kw())
        # medio emblema en cada puerta: N a la izquierda, O a la derecha
        ex = edge_x + side * 70
        ring(edge_x, 100, 64, C_LINE, parts=((0, 3) if side < 0 else (1, 2)), layer=B2, z=36, **pl.kw())
        n += NF.neon_text("N" if side < 0 else "O", ex, 100, 50, tube=C_ACCL, halo=C_ACCG, thick=1.5,
                          layer=B2, z=37, groups=pl.groups, fixed=True)
        # letrero del distrito al que se entra (mitad en cada puerta)
        n += NF.neon_text("MOON" if side < 0 else "DISTRICT", edge_x + side * (130 if side < 0 else 190),
                          250, 26, tube=C_HOTL, halo=C_HOTG, thick=1.1, layer=B2, z=37,
                          groups=pl.groups, fixed=True)
        n += 6
    close_t = sec(k_shut - k_close)
    move(gl, 600, 0, close_t, x=X(k_close), easing=EASE_IN)
    move(gr, -600, 0, close_t, x=X(k_close), easing=EASE_IN)
    move(gl, -620, 0, sec(1.2), x=X(k_open), easing=EASE_OUT)
    move(gr, 620, 0, sec(1.2), x=X(k_open), easing=EASE_OUT)
    shake(1.6, 0.25, x=X(k_shut))
    note(k_close, "Transición 1", "Final del drop 1", "Dos compuertas cierran el fondo", "", "", "move (EASE_IN)")
    note(k_shut, "Transición 1", "Golpe", "Las compuertas chocan; cambia el distrito detrás", "Temblor",
         "", "shake + cambio de capas")
    note(k_open, "Moon District", "Nueva frase", "Las compuertas se abren y revelan el distrito lunar", "",
         "", "move (EASE_OUT)")
    return n


# ============================== armado de todas las escenas ==============================
def style_groups():
    """Grupos de animación que usa el estilo de los bloques (ventanas, bocinas, flechas, flujo)."""
    win = blinkers(3, lo=0.25, periods=(0.8, 1.2, 1.7))
    woof = L.new_group()
    chev = runners(3, BEAT / SPEED * 3, lo=0.15)
    fl = L.new_group()
    flow(fl, 60, 0, 0.5)
    return {"win": win, "woof": woof, "chev": chev, "flow": fl}


def build_all(g, occ, shared):
    stats = {}
    shared["style"] = style_groups()
    sky = global_sky()
    shared["sky"] = sky
    curtains = FO.Curtains()
    shared["curtains"] = curtains
    stats["ciudad"] = scene_city(occ, curtains, shared)
    stats["puertas"] = doors_transition()
    import remaster_scenes_mid as MID
    stats["luna"] = MID.scene_moon(occ, curtains, shared)
    stats["barrido"] = MID.energy_sweep(95.0)
    stats["show"] = MID.scene_fun(occ, curtains, shared)
    stats["persianas"] = MID.shutters_transition()
    stats["industria"] = MID.scene_industrial(occ, curtains, shared)
    stats["alerta"] = MID.scene_warning(occ, curtains, shared)
    # las estrellas se esconden en la planta y en la alerta (cielo con humo y rojo)
    move(sky["stars"], 0, -1000, 0, x=X(127.6))
    move(sky["stars"], 0, 600, 0, x=X(190.5))
    move(sky["stars"], 0, 400, sec(3), x=X(191), easing=EASE_OUT)
    import remaster_scenes_end as END
    stats["orbita"] = END.scene_orbital(occ, curtains, shared)
    stats["dimension"] = END.scene_dimension(occ, curtains, shared)
    stats["anillo"] = END.ring_transition()
    stats["hiper"] = END.scene_hyper(occ, curtains, shared)
    stats["final"] = END.scene_finale(occ, curtains, shared)
    END.global_beats(shared)
    return stats
