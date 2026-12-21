"""Escenas 3 a 6 del remaster: Moon District, Neon Entertainment, Industrial Core y Overdrive
Warning, con sus transiciones (barrido de energía, persianas, explosión con apagón)."""
from __future__ import annotations

import math

import neon_font as NF
import remaster_focals as FO
import remaster_pieces as PI
from close_to_me import X, BEAT, SPEED
from remaster_kit import *  # noqa: F401,F403
from remaster_scenes import dark_blinkers, flicker_on


# ============================== utilidades de ritmo ==============================
def drop_hits(k0, k1):
    """Golpes del patrón de los drops (#+#+ / #..#): (beat, fuerte). Fuerte = beat entero."""
    out = []
    for k in range(int(k0), int(k1)):
        out.append((float(k), True))
        out.append((k + (0.5 if k % 2 == 0 else 0.75), False))
    return out


def groove_hits(k0, k1):
    """Golpes del groove del Overdrive Warning (cada 4 beats: .++. / +.#. / .+.. / #..#)."""
    out = []
    for n in range(int(k0), int(k1), 4):
        out += [(n + 0.25, False), (n + 0.5, False), (n + 1.0, False), (n + 1.5, True),
                (n + 2.25, False), (n + 3.0, True), (n + 3.75, True)]
    return [(k, s) for k, s in out if k < k1]


def fx_group(build):
    """Grupo de efectos que se lanza con spawn en varios beats."""
    g = L.new_group()
    build(g)
    return g


def fire(g, beats):
    for k in beats:
        spawn(g, x=X(k))


def bg_pulse(v=1.6, fout=0.35):
    """Pulso del cielo (y de todo lo que copia su color): la ciudad 'respira' con el golpe."""
    return fx_group(lambda g: pulse_hsv(BG, hsv(v=v), 0, 0.04, fout, group=g))


def flash_alpha(grp, lo, hold=0.05, fout=0.3):
    """Destello de un grupo: sube a 1 y regresa a 'lo'."""
    def build(g):
        alpha(grp, 1, 0, group=g)
        sub = L.new_group()
        alpha(grp, lo, fout, group=sub)
        spawn(sub, hold, group=g)
    return fx_group(build)


# ============================== escena 3: MOON DISTRICT ==============================
def moon_rooftop(x0, x1, top_y, lights):
    """Encima del techo de la bola: domos, antenas y platos de radar (como una base lunar)."""
    n = 0
    x = x0 + 40
    i = 0
    while x < x1 - 60:
        r = rng.random()
        if r < 0.35:
            rr = rng.choice((16, 22, 28))
            disc(x, top_y, rr, C_NEAR, parts=(0, 1), layer=B3, z=-6)
            ring(x, top_y, rr, C_LINE2, oid=1836, parts=(0, 1), layer=B2, z=-12)
            dot(x, top_y + rr + 4, 3, C_ACCL, layer=B2, z=-10, groups=[lights[i % len(lights)]])
            n += 5
            x += 2 * rr + rng.uniform(40, 90)
        elif r < 0.6:
            h = rng.choice((30, 45, 60))
            seg(x, top_y, x, top_y + h, C_NEAR, oid=1202, thick=0.8, layer=B3, z=-6)
            seg(x - 8, top_y + h * 0.6, x + 8, top_y + h * 0.6, C_NEAR, oid=1753, thick=1.4, layer=B3, z=-6)
            dot(x, top_y + h + 2, 3.5, C_RED, layer=B2, z=-10, groups=[lights[i % len(lights)]])
            glow(x, top_y + h + 2, 20, 20, C_REDG, oid=1887, layer=B2, z=-11, groups=[lights[i % len(lights)]])
            n += 4
            x += rng.uniform(50, 110)
        elif r < 0.8:   # plato de radar (arco relleno inclinado sobre un poste)
            seg(x, top_y, x, top_y + 18, C_NEAR, oid=1202, thick=0.7, layer=B3, z=-6)
            ellipse_arc(x, top_y + 26, 18, 9, 2, C_NEAR, oid=1837, tilt=-25, layer=B3, z=-6)
            ellipse_arc(x, top_y + 26, 18, 9, 3, C_NEAR, oid=1837, tilt=-25, layer=B3, z=-6)
            dot(x + 3, top_y + 30, 3, C_ACCL, layer=B2, z=-10)
            n += 4
            x += rng.uniform(60, 120)
        else:           # módulo con ventanas
            w, h = rng.choice((40, 56)), rng.choice((18, 26))
            rect(x - w / 2, top_y, x + w / 2, top_y + h, C_NEAR, layer=B3, z=-6)
            for j in range(int(w // 12)):
                put(917, x - w / 2 + 8 + j * 12, top_y + h / 2, C_WIN, sx=0.45, sy=0.35, layer=B2,
                    z=-10, hd=True, groups=[lights[(i + j) % len(lights)]])
                n += 1
            n += 1
            x += w + rng.uniform(40, 80)
        i += 1
    return n


def moon_columns(occ, k0, k1, top, lights):
    """Columnas que sostienen el techo de la bola (detrás del gameplay, oscuras)."""
    n = 0
    k = k0 + 1.0
    while k < k1 - 1:
        x = X(k) + 20
        rect(x - 9, 0, x + 9, top, C_NEAR, layer=B3, z=-4)
        rect(x - 13, top - 10, x + 13, top, C_MIDD, layer=B3, z=-3)
        rect(x - 13, 0, x + 13, 8, C_MIDD, layer=B3, z=-3)
        seg(x + 9, 8, x + 9, top - 10, C_LINE2, oid=1753, layer=B2, z=-12)
        for yy in range(30, int(top) - 20, 28):
            dot(x, yy, 3, C_ACCL, layer=B2, z=-10, hd=True, groups=[lights[(yy // 28) % len(lights)]])
            n += 1
        n += 4
        k += 2.0
    return n


def satellite(pl, x, y, s=1.0):
    """Satélite pequeño (caja 3D con paneles solares) para cruzar el cielo."""
    PI.box3d(pl, x - 10 * s, y - 7 * s, 20 * s, 14 * s, 8 * s, C_MID, C_MIDD, C_FACE_TOP,
             edge=C_MIDLIT, layer=B5, z=-24)
    for side in (-1, 1):
        x0 = x + side * 14 * s
        x1 = x + side * 46 * s
        rect(min(x0, x1), y - 5 * s, max(x0, x1), y + 5 * s, C_ACCD, layer=B5, z=-25, **pl.kw())
        seg(min(x0, x1), y, max(x0, x1), y, C_ACCL, oid=1753, layer=B5, z=-23, **pl.kw())
    dot(x, y + 10 * s, 3, C_RED, layer=B5, z=-22, **pl.kw())
    return 16


def scene_moon(occ, curtains, shared):
    k_on, k_end = 63.6, 95.5
    n = 0
    # ---- luna gigante (fija a la pantalla) ----
    lay = Layer("luna", k_on, k_end, mod=1.0, enter="cut", exit="sink", exit_beats=1.0)
    moonup = L.new_group()
    n += FO.moon(lay.plane(moonup), lay.plane(), lay.bx(545), 182, 80, kick_x=X(64))
    move(moonup, 0, 28, sec(1.5), x=X(79.5), easing=EASE_IN_OUT)          # el ovni ve más arriba
    # el bajón de 78-79: la luna se apaga un momento y vuelve con el ovni
    color(C_HOT, (90, 110, 160), sec(0.5), X(78))
    color(C_HOT, (210, 230, 255), sec(1.0), X(79.75))
    # satélite que cruza el cielo
    sat = L.new_group()
    n += satellite(lay.plane(sat), lay.bx(900), 255, 1.0)
    move(sat, -1250, 0, sec(14), x=X(81))
    n += FO.particles(lay, "stars", groups_n=3, per=6, kick_x=X(64), y0=40, y1=260)
    note(64, "Moon District", "Nueva frase", "Se abren las compuertas: luna gigante y distrito azul",
         "Estrellas que titilan, satélites en órbita de la luna", "", "move + rotate (bucle)")
    note(78, "Moon District", "Bajón corto (dip)", "La luz de la luna baja", "", "", "color")
    note(80, "Moon District", "Nueva frase (ovni)", "La luna sube con la cámara; un satélite cruza el cielo",
         "", "Zoom 0.95", "move + zoom")

    # ---- lejos: agujas y domos ----
    lay_far = Layer("luna_lejana", k_on, k_end, mod=0.9, enter="cut", exit="sink")
    tips = blinkers(3, lo=0.2, periods=(1.0, 1.5, 2.1), kick_x=X(64))
    n += PI.far_row(lay_far, "spires", None, None, hs=1.25, ch=C_FAR, gap=(4, 10, 18), lit=False)
    n += PI.far_row(lay_far, "domes", tips, None, hs=1.0, ch=C_FARD, gap=(10, 30, 60, 90))

    # ---- medio: torres azules con pasarelas y luces que corren ----
    lay_mid = Layer("luna_media", k_on, k_end, mod=0.65, enter="cut", exit="sink")
    pl = lay_mid.plane()
    lights_mid = dark_blinkers(3, X(65), lo=0.15, periods=(0.8, 1.2, 1.9))
    reds_mid = blinkers(2, lo=0.0, periods=(1.0, 1.7), kick_x=X(64))
    walk = runners(4, 1.2, lo=0.1, kick_x=X(64))
    x0, x1 = lay_mid.span()
    x = x0 + rng.uniform(0, 30)
    prev = None
    i = 0
    while x < x1:
        hgt = rng.choice((140, 165, 190, 215))
        w, _ = PI.tower3d(pl, lay_mid.bx(x), 1.0, lights_mid, reds_mid, i, h=hgt,
                          crown=rng.choice(("spire", "antenna", "none", "tank", "spire")))
        if prev is not None:
            px, pw, ph = prev
            y = min(ph, hgt) * rng.uniform(0.45, 0.8)
            n += PI.walkway(pl, lay_mid.bx(px + pw), lay_mid.bx(x), y, walk)
        prev = (x, w, hgt)
        x += w + rng.choice((46, 70, 96))
        i += 1
    n += i * 40

    # ---- cerca: columnas bajo el techo de la bola y una base lunar encima ----
    lights = blinkers(3, lo=0.2, periods=(0.7, 1.1, 1.6), kick_x=X(64))
    n += moon_columns(occ, 64, 79, 150, lights)
    n += moon_rooftop(X(64) + 60, X(79) - 40, 180, lights)
    zoom(1.0, sec(1.0), X(63.6))
    zoom(0.95, sec(1.0), X(79.75))
    return n


# ============================== transición 95: barrido de energía ==============================
def energy_sweep(k0=95.0):
    """Una línea de energía cruza la pantalla y cambia la paleta a su paso."""
    lay = Layer("barrido", k0 - 0.6, k0 + 1.6, mod=1.0, enter="cut", exit="cut")
    beam = L.new_group()
    pl = lay.plane(beam)
    bx = lay.bx(980)
    n = 0
    for a, b in ((-120, 120), (120, 360)):
        seg(bx, a, bx, b, C_WHITE, oid=1202, thick=2.2, layer=B2, z=30, **pl.kw())
        seg(bx + 6, a, bx + 6, b, C_ACCL, oid=1202, thick=1.2, layer=B2, z=29, **pl.kw())
        n += 2
    for y in range(-100, 380, 60):
        glow(bx, y, 90, 120, C_ACCG, layer=B2, z=28, **pl.kw())
        glow(bx + 30, y, 160, 90, C_GLOW2, layer=B2, z=27, hd=True, **pl.kw())
        n += 2
    move(beam, -1200, 0, sec(1.0), x=X(k0), easing=EASE_IN_OUT)
    note(k0, "Transición 2", "Fin de la frase", "Una línea de energía barre la pantalla y cambia la paleta",
         "Del azul lunar al magenta", "", "move + color")
    return n


# ============================== escena 4: NEON ENTERTAINMENT ==============================
def scene_fun(occ, curtains, shared):
    k_on, k_end = 95.5, 127.6
    n = 0
    hits = drop_hits(96, 128)
    # ---- visualizador circular gigante (fijo) ----
    lay = Layer("bocina", k_on, k_end, mod=1.0, enter="rise", exit="cut", enter_beats=1.0)
    levels = [L.new_group() for _ in range(3)]
    spin_g, center_g = L.new_group(), L.new_group()
    n += FO.sound_ring(lay.plane(), lay.bx(548), 146, 40, levels, spin_g, center_g, kick_x=X(96))
    for g in levels[1:]:
        alpha(g, 0.15, 0, x=P0)
    big = flash_alpha(levels[2], 0.15, fout=0.25)
    mid = flash_alpha(levels[1], 0.15, fout=0.35)
    fire(big, [k for k, s in hits if s and int(k) % 2 == 0])
    fire(mid, [k for k, s in hits])
    n += FO.particles(lay, "confetti", groups_n=4, per=7, kick_x=X(96), y0=-5, y1=120)
    note(96, "Neon Entertainment", "Vuelve el patrón del drop", "Bocina gigante con barras que saltan",
         "Confeti", "", "alpha en grupos + spawn por golpe")

    # ---- lejos: ciudad con reflectores ----
    lay_far = Layer("show_lejos", k_on, k_end, mod=0.9, enter="rise", exit="cut", enter_beats=1.5)
    lights = blinkers(3, lo=0.2, periods=(0.6, 0.9, 1.3), kick_x=X(96))
    n += PI.far_row(lay_far, "clouds", None, None, hs=0.62, ch=C_FAR, lit=False)
    n += PI.far_row(lay_far, "city", lights, None, hs=0.5, ch=C_FARD, gap=(10, 20, 35))
    n += FO.searchlights(lay_far, ((60, 70), (300, 105), (520, 80), (840, 100)), period=1.9,
                         swing=40, kick_x=X(96))

    # ---- medio: escenario con bocinas, pantallas y vigas de luces ----
    lay_mid = Layer("show_medio", k_on, k_end, mod=0.65, enter="rise", exit="cut", enter_beats=2.0)
    pl = lay_mid.plane()
    woof = shared["style"]["woof"]       # las bocinas de los bloques del robot laten igual
    bars = [L.new_group() for _ in range(4)]
    for g in bars:
        alpha(g, 0.2, 0, x=P0)
    x0, x1 = lay_mid.span()
    x = x0 + 20
    i = 0
    while x < x1:
        if i % 3 == 1:
            w = rng.choice((150, 180))
            n += PI.video_screen(pl, lay_mid.bx(x + w / 2), 120, w, 84, bars)
            for px in (x + 20, x + w - 20):
                rect(lay_mid.bx(px) - 3, -10, lay_mid.bx(px) + 3, 78, C_MIDD, layer=B4, z=-11, **pl.kw())
            x += w + rng.choice((40, 70))
        else:
            w, gap = PI.speaker_stack(pl, lay_mid.bx(x), rng.choice((0.8, 1.0, 1.2)), woof)
            n += 0
            x += w + gap
        i += 1
    # vigas con luces de escenario (conos que destellan con el golpe)
    beams = [L.new_group() for _ in range(2)]
    for g in beams:
        alpha(g, 0.25, 0, x=P0)
    n += PI.truss(pl, lay_mid.bx(x0), lay_mid.bx(x1), 214)
    t = x0 + 60
    j = 0
    while t < x1:
        g = beams[j % 2]
        cx = lay_mid.bx(t)
        rect(cx - 6, 202, cx + 6, 214, C_MIDD, layer=B4, z=-8, **pl.kw())
        cone(cx, 200, 190, 46, C_BEAM, tilt=rng.choice((-14, -6, 6, 14)), layer=B4, z=-30,
             hd=True, **pl.kw(g))
        dot(cx, 200, 6, C_HOTL, layer=B3, z=-8, **pl.kw(g))
        t += rng.choice((110, 150, 190))
        j += 1
        n += 5
    fire(flash_alpha(beams[0], 0.25, fout=0.3), [k for k, s in hits if s and int(k) % 2 == 0])
    fire(flash_alpha(beams[1], 0.25, fout=0.3), [k for k, s in hits if s and int(k) % 2 == 1])
    fire(fx_group(lambda g: pulse(woof, (255, 255, 255), 0, 0.04, 0.22, group=g, is_group=True)),
         [k for k, s in hits])
    bar_fx = [flash_alpha(g, 0.2, hold=0.04, fout=0.3) for g in bars]
    for j, (k, s) in enumerate(hits):
        spawn(bar_fx[j % 4], x=X(k))
        if s:
            spawn(bar_fx[(j + 2) % 4], x=X(k))
    fire(bg_pulse(1.45), [k for k, s in hits if s])
    note(96, "Neon Entertainment", "Cada golpe del drop", "Ecualizadores en pantallas, bocinas y conos de luz",
         "Pulso del fondo en los golpes fuertes", "", "spawn + move + pulse")

    # ---- cerca: letreros BASS / BEAT y torres de luces ----
    signs = [L.new_group() for _ in range(3)]
    for g in signs:
        alpha(g, 0, 0, x=P0)
    words = ["BASS", "BEAT", "FLOW", "MAX"]
    mark = len(L.objects)
    x = X(97)
    wi = 0
    while x < X(126):
        if occ.max_y(x - 90, x + 90) <= 15 and rng.random() < 0.6:
            n += _fun_sign(x, rng.choice((176, 188)), words[wi % 4], signs[wi % 3])
            wi += 1
            x += rng.uniform(380, 520)
        else:
            x += 120
    reveal(mark, X(96))          # que no se asomen apagados sobre la luna
    for j, g in enumerate(signs):
        flicker_on(g, X(96 + j))
    note(96, "Neon Entertainment", "DROP (otra vez)", "Letreros BASS, BEAT y FLOW se encienden con titileo",
         "", "", "alpha")
    note(112, "Neon Entertainment", "Mitad de la frase", "Los reflectores barren más rápido", "", "", "rotate")
    return n


def _fun_sign(x, y, word, grp):
    """Letrero alto del escenario: palabra grande en neón con marco y soporte de viga."""
    size = 30.0
    w = NF.text_width(word, size) + 0.18 * size + 34
    h = size + 24
    rect(x - 2, 0, x + 2, y - h / 2, C_NEAR, layer=B3, z=-5)
    rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2, C_NEAR, layer=B3, z=-3)
    n = 3 + NF.neon_box(x - w / 2, y - h / 2, x + w / 2, y + h / 2, C_LINE, cut=8, layer=B2, z=-10,
                        groups=[grp])
    n += NF.neon_text(word, x, y, size, tube=C_ACCL, halo=C_ACCG, thick=1.2, layer=B2, z=-8,
                      groups=[grp])
    glow(x, y, w * 1.7, h * 2.6, C_GLOW, layer=B3, z=-14, groups=[grp])
    return n + 1


# ============================== transición 127.6: persianas ==============================
def shutters_transition(k_down=126.75, k_shut=127.5, k_up=128.0):
    """Persianas metálicas bajan sobre el fondo y suben ya en la planta industrial."""
    lay = Layer("persianas", k_down - 0.5, k_up + 1.8, mod=1.0, enter="cut", exit="cut")
    slats = L.new_group()
    pl = lay.plane(slats)
    n = 0
    ys = list(range(-110, 350, 52))
    for y in ys:
        for a in range(-80, 960, 260):
            rect(lay.bx(a), y, lay.bx(a + 262), y + 50, C_FAR if (y // 52) % 2 else C_FARD, layer=B3,
                 z=36, **pl.kw())
            n += 1
        hseg_pts = [(lay.bx(-80), y + 50), (lay.bx(960), y + 50)]
        for a in range(-80, 960, 240):
            seg(lay.bx(a), y + 49, lay.bx(a + 240), y + 49, C_LINE, oid=1753, layer=B2, z=36, **pl.kw())
            seg(lay.bx(a), y + 3, lay.bx(a + 240), y + 3, C_MIDLIT, oid=1754, layer=B2, z=36, **pl.kw())
            n += 2
        for a in range(-60, 960, 130):
            dot(lay.bx(a), y + 25, 3, C_HOTL, layer=B2, z=37, hd=True, **pl.kw())
            n += 1
    # franja de peligro en el borde de abajo
    n += PI.hazard_stripes(pl, lay.bx(-80), ys[0] - 22, lay.bx(960), ys[0], ch=C_HOTL, step=26,
                           layer=B2, z=37)
    for a in range(-80, 960, 260):
        rect(lay.bx(a), ys[0] - 22, lay.bx(a + 262), ys[0], C_MIDD, layer=B3, z=37, **pl.kw())
        n += 1
    # letrero del distrito pintado sobre las persianas
    n += NF.neon_box(lay.bx(250), 118, lay.bx(610), 202, C_HOTL, layer=B2, z=38, groups=pl.groups,
                     fixed=True)
    n += NF.neon_text("INDUSTRIAL", lay.bx(430), 175, 30, tube=C_HOTL, halo=C_HOTG, thick=1.2,
                      layer=B2, z=39, groups=pl.groups, fixed=True)
    n += NF.neon_text("CORE", lay.bx(430), 138, 22, tube=C_ACCL, halo=C_ACCG, thick=1.0,
                      layer=B2, z=39, groups=pl.groups, fixed=True)
    lift = 560.0
    move(slats, 0, lift, 0, x=P0)
    move(slats, 0, -lift, sec(k_shut - k_down), x=X(k_down), easing=EASE_IN)
    shake(1.4, 0.2, x=X(k_shut))
    move(slats, 0, lift, sec(1.2), x=X(k_up), easing=EASE_IN)
    note(k_down, "Transición 3", "Final del drop", "Bajan persianas metálicas sobre el fondo", "", "",
         "move (EASE_IN)")
    note(k_up, "Industrial Core", "Parte media (otro color)", "Las persianas suben: planta industrial",
         "Temblor al cerrar", "Zoom 0.9", "move + shake + zoom")
    return n


# ============================== escena 5: INDUSTRIAL CORE ==============================
def scene_industrial(occ, curtains, shared):
    k_on, k_end = 127.6, 159.6
    n = 0
    # ---- atmósfera fija a la pantalla (chispas) ----
    lay = Layer("planta_aire", k_on, k_end, mod=1.0, enter="cut", exit="cut")
    core_g, rings_g = L.new_group(), L.new_group()
    alpha(rings_g, 0.2, 0, x=P0)
    for i, k in enumerate((129, 129.5, 130, 130.5)):
        flicker_on(rings_g, X(k), final=0.4 + 0.2 * i)
    # sobrecarga: los aros parpadean con cada beat
    fire(flash_alpha(rings_g, 0.35, fout=0.25), [152 + 0.5 * i for i in range(12)])
    note(129, "Industrial Core", "Primer golpe pesado", "El reactor arranca: núcleo verde y aros que se encienden",
         "", "", "color (canal propio) + alpha")
    note(152, "Industrial Core", "Antes del bajón", "Sobrecarga: el núcleo pasa a naranja y los aros parpadean",
         "Chispas", "", "color + alpha + partículas")

    # ---- lejos: chimeneas, tanques y naves con humo ----
    lay_far = Layer("planta_lejana", k_on, k_end, mod=0.9, enter="cut", exit="cut")
    smoke = [L.new_group() for _ in range(3)]
    for j, g in enumerate(smoke):
        bob(g, 10, 1.6 + 0.4 * j, kick_x=X(128), dx=-6)
    reds = blinkers(2, lo=0.0, periods=(1.0, 1.4), kick_x=X(128))
    n += PI.far_row(lay_far, "industry", None, None, hs=1.3, ch=C_FAR, lit=False, gap=(0, 10, 20))
    n += PI.far_row(lay_far, "industry", None, reds, smoke=smoke, hs=1.0, ch=C_FARD, gap=(15, 30, 50))

    # ---- medio: torres de enfriamiento, turbinas, tubos, chimeneas y pistones ----
    lay_mid = Layer("planta_media", k_on, k_end, mod=0.65, enter="cut", exit="cut")
    pl = lay_mid.plane()
    steam = [L.new_group() for _ in range(3)]
    for j, g in enumerate(steam):
        bob(g, 14, 1.3 + 0.5 * j, kick_x=X(128), dx=8)
    flow_g = L.new_group()
    flow(flow_g, 60, 0, 0.7, kick_x=X(128))
    pistons = [L.new_group(), L.new_group()]
    x0, x1 = lay_mid.span()
    n += PI.pipe_run(pl, lay_mid.bx(x0), lay_mid.bx(x1), 58, 7, flow_g)
    n += PI.pipe_run(pl, lay_mid.bx(x0), lay_mid.bx(x1), 118, 5, None)
    # reactores (sus estados van en el canal C_REACT, ver REACT_STATES): uno cada ~900 unidades
    slots = []
    rx = x0 + 420
    while rx < x1 - 60:
        slots.append(rx)
        n += FO.reactor(pl, lay_mid.bx(rx), -10, 92, 230, core_g, rings_g, kick_x=X(128),
                        body=B4, light=B3, halo=B5)
        rx += rng.choice((860, 940, 1010))
    x = x0 + 10
    i = 0
    while x < x1:
        near = [sx for sx in slots if sx - 140 < x + 120 and x < sx + 90]
        if near:
            x = near[0] + 100
            continue
        r = i % 4
        if r == 0:
            w, h = rng.choice((90, 110)), rng.choice((150, 180))
            n += PI.cooling_tower(pl, lay_mid.bx(x), w, h, steam)
            x += w + 30
        elif r == 1:
            rr = rng.choice((30, 38))
            n += PI.turbine(pl, lay_mid.bx(x + rr + 8), rng.choice((170, 200)), rr, 1 if i % 2 else -1)
            n += PI.chimney(pl, lay_mid.bx(x + 2 * rr + 30), 16, rng.choice((200, 240)), steam, reds, i)
            x += 2 * rr + 80
        elif r == 2:
            n += _piston(pl, lay_mid.bx(x + 20), pistons[i % 2])
            n += _piston(pl, lay_mid.bx(x + 60), pistons[(i + 1) % 2])
            x += 110
        else:
            w, _ = PI.tower3d(pl, lay_mid.bx(x), 0.9, None, reds, i, w=70, crown="antenna")
            x += w + 40
        i += 1
    # pistones: bajan en el primer beat de cada par (el golpe pesado de esta parte) y suben
    for k in range(128, 156, 2):
        move(pistons[0], 0, -26, sec(0.25), x=X(k), easing=EASE_OUT)
        move(pistons[0], 0, 26, sec(1.2), x=X(k + 0.3), easing=EASE_IN_OUT)
        move(pistons[1], 0, -26, sec(0.25), x=X(k + 1), easing=EASE_OUT)
        move(pistons[1], 0, 26, sec(0.6), x=X(k + 1.3), easing=EASE_IN_OUT)
    n += FO.particles(lay, "sparks", groups_n=3, per=6, kick_x=X(150), y0=0, y1=60)
    note(128, "Industrial Core", "Golpe pesado de cada par (###.)", "Pistones que bajan y suben", "", "",
         "move")

    # ---- momento B: la estructura gigante gira y se abre como túnel (143) ----
    n += mech_iris(142.0, 143.0, k_end)
    zoom(0.9, sec(1.5), X(127.6))
    zoom(0.97, sec(2.0), X(142.5), easing=EASE_IN_OUT)
    zoom(0.9, sec(1.0), X(156), easing=EASE_IN_OUT)
    note(143, "Industrial Core", "Mitad de la frase", "Un anillo mecánico gigante empieza a girar y sus paneles "
         "se abren: el pasillo se vuelve túnel", "", "Zoom 0.97 (más cerca)", "rotate + move")

    # ---- el bajón (155-159): se apagan las luces, el reactor explota y llega el apagón ----
    curtains.flash(158, peak=0.95, fade_beats=1.0)
    shake(3.0, 0.45, x=X(158))
    curtains.blackout(158.6, 160.0, fade_in=0.6, fade_out=0.25)
    note(155, "Industrial Core", "Se apaga el bajo", "Las luces de la planta se apagan poco a poco", "", "",
         "alpha")
    note(158, "Industrial Core", "Golpe final", "El reactor explota en blanco y todo se apaga",
         "Destello blanco + temblor fuerte + apagón", "", "alpha (cortinas) + shake")
    return n


def _piston(pl, x, grp):
    """Pistón: cilindro fijo y vástago con cabeza que baja y sube (grupo grp)."""
    rect(x - 10, -10, x + 10, 120, C_MIDD, layer=B4, z=-10, **pl.kw())
    seg(x + 10, -10, x + 10, 120, C_MIDLIT, oid=1753, layer=B3, z=-10, **pl.kw())
    rect(x - 4, 120, x + 4, 196, C_MID, layer=B4, z=-11, **pl.kw(grp))
    rect(x - 16, 196, x + 16, 214, C_MID, layer=B4, z=-9, **pl.kw(grp))
    put(1011, x, 205, C_ACCG, sx=1.0, sy=0.6, layer=B3, z=-9, **pl.kw(grp))
    n = PI.hazard_stripes(pl, x - 15, 198, x + 15, 212, ch=C_ACCD, step=10, layer=B3, z=-8)
    return n + 5


def mech_iris(k_build, k_open, k_end):
    """Anillo mecánico gigante (fijo a la pantalla) con paneles que se abren como un iris."""
    lay = Layer("iris", k_build, k_end, mod=1.0, enter="rise", exit="cut", enter_beats=1.0)
    c, spin_a, spin_b = L.new_group(), L.new_group(), L.new_group()
    cx, cy, R = lay.bx(430), 150.0, 175.0
    pl = lay.plane()
    PI.center_obj(cx, cy, pl, c, layer=B4)
    n = 1
    for i in range(32):
        a = 2 * math.pi * i / 32
        put(917, cx + R * math.cos(a), cy + R * math.sin(a), C_MIDLIT if i % 4 else C_ACCL,
            sx=0.9 if i % 4 == 0 else 0.55, sy=0.9 if i % 4 == 0 else 0.55, rot=45, layer=B4, z=-6,
            **pl.kw(spin_a))
        n += 1
    ring(cx, cy, R + 16, C_LINE2, parts=(0, 2), layer=B4, z=-7, **pl.kw(spin_b))
    ring(cx, cy, R - 16, C_ACCD, oid=1836, parts=(1, 3), layer=B4, z=-7, **pl.kw(spin_b))
    n += 4
    # paneles del iris (8 cuñas rectangulares que se van hacia afuera)
    panels = []
    for i in range(8):
        a = 2 * math.pi * (i + 0.5) / 8
        g = L.new_group()
        px, py = cx + 0.55 * R * math.cos(a), cy + 0.55 * R * math.sin(a)
        rect(px - 34, py - 34, px + 34, py + 34, C_MIDD, layer=B3, z=-20, **pl.kw(g))
        NF.neon_box(px - 34, py - 34, px + 34, py + 34, C_LINE2, cut=8, thick=0.8, layer=B2, z=-30,
                    groups=pl.groups + [g], fixed=True)
        dot(px, py, 6, C_ACCL, layer=B2, z=-29, **pl.kw(g))
        panels.append((g, math.cos(a), math.sin(a)))
        n += 18
    for g, ca, sa in panels:
        move(g, ca * 260, sa * 260, sec(1.5), x=X(k_open), easing=EASE_IN_OUT)
    spin_loop(spin_a, c, 90, 2.4, kick_x=X(k_open))
    spin_loop(spin_b, c, -90, 3.6, kick_x=X(k_open))
    return n


# ============================== escena 6: OVERDRIVE WARNING ==============================
def scene_warning(occ, curtains, shared):
    k_on, k_end = 159.6, 191.5
    n = 0
    hits = groove_hits(160, 188)
    strong = [k for k, s in hits if s]
    soft = [k for k, s in hits if not s]
    # ---- señal de advertencia gigante (fija) ----
    lay = Layer("alerta", k_on, k_end, mod=1.0, enter="cut", exit="sink", exit_beats=3.0)
    flash_g, beams_g, center_g = L.new_group(), L.new_group(), L.new_group()
    n += FO.warning_sign(lay.plane(), lay.plane(), lay.bx(565), 168, 118, flash_g, beams_g, center_g,
                         kick_x=X(160))
    alpha(flash_g, 0.55, 0, x=P0)
    fire(flash_alpha(flash_g, 0.55, fout=0.3), strong)
    n += FO.particles(lay, "embers", groups_n=4, per=8, kick_x=X(160), y0=-5, y1=80)
    note(160, "Overdrive Warning", "Groove sincopado", "Señal de advertencia gigante con haces que giran",
         "Brasas rojas que suben", "", "rotate (bucle) + partículas")

    # ---- lejos: búnkeres con balizas ----
    lay_far = Layer("alerta_lejos", k_on, k_end, mod=0.9, enter="cut", exit="sink", exit_beats=3.0)
    reds = blinkers(2, lo=0.0, periods=(0.5, 0.75), kick_x=X(160))
    n += PI.far_row(lay_far, "bunkers", None, None, hs=1.4, ch=C_FAR, lit=False, gap=(0, 12))
    n += PI.far_row(lay_far, "bunkers", None, reds, hs=1.0, ch=C_FARD, gap=(20, 40, 70))
    pl = lay_far.plane()
    xb0, xb1 = lay_far.span()
    xb = xb0 + 120
    i = 0
    while xb < xb1:
        n += PI.beacon(pl, lay_far.bx(xb), rng.choice((80, 95)), i, size=1.0, layer=B4, kick_x=X(160))
        xb += rng.uniform(380, 560)
        i += 1

    # ---- medio: paneles de emergencia, barreras y rayos ----
    lay_mid = Layer("alerta_medio", k_on, k_end, mod=0.65, enter="cut", exit="sink", exit_beats=3.0)
    pl = lay_mid.plane()
    pflash = [L.new_group(), L.new_group()]
    bolts = [L.new_group() for _ in range(3)]
    for g in bolts:
        alpha(g, 0, 0, x=P0)
    x0, x1 = lay_mid.span()
    x = x0 + 30
    words = [("WARNING", "OVERDRIVE"), ("DANGER", "MAX"), ("OVERDRIVE", "WARNING"), ("MAX", "DANGER")]
    i = 0
    while x < x1:
        r = i % 3
        if r == 0:
            w = rng.choice((170, 200))
            cy = rng.choice((150, 175, 200))
            for px in (x + 25, x + w - 25):
                rect(lay_mid.bx(px) - 3, -10, lay_mid.bx(px) + 3, cy - 30, C_MIDD, layer=B4, z=-10, **pl.kw())
            wd, sub = words[(i // 3) % len(words)]
            n += PI.warning_panel(pl, lay_mid.bx(x + w / 2), cy, w, 62, wd, flash=pflash[(i // 3) % 2],
                                  sub=sub)
            x += w + rng.choice((60, 90))
        elif r == 1:
            n += PI.lightning(pl, lay_mid.bx(x + 30), 0, rng.choice((250, 290)), bolts[(i // 3) % 3])
            w = 90
            rect(lay_mid.bx(x), -10, lay_mid.bx(x + w), 40, C_MIDD, layer=B4, z=-10, **pl.kw())
            n += 1 + PI.hazard_stripes(pl, lay_mid.bx(x), 22, lay_mid.bx(x + w), 38, ch=C_HOTL, step=14)
            x += w + 50
        else:
            w, _ = PI.tower3d(pl, lay_mid.bx(x), 0.95, None, reds, i, w=76, crown="antenna")
            x += w + 60
        i += 1
    for j, k in enumerate(strong):
        spawn(flash_alpha(bolts[j % 3], 0, hold=0.06, fout=0.18), x=X(k))
    fire(flash_alpha(pflash[0], 0.4, fout=0.25), soft[0::2])
    fire(flash_alpha(pflash[1], 0.4, fout=0.25), soft[1::2])
    for g in pflash:
        alpha(g, 0.4, 0, x=P0)
    fire(bg_pulse(1.7, fout=0.3), strong)
    zoom(0.9, sec(0.5), X(159.8))
    zoom(0.84, sec(0.25), X(176), easing=EASE_OUT)
    zoom(0.9, sec(1.5), X(176.5))
    shake(2.0, 0.3, x=X(160))
    fire(fx_group(lambda g: pulse(BG, (255, 40, 40), 0, 0.1, 0.9, group=g)), [160])
    note(160, "Overdrive Warning", "Vuelve el sonido (golpe)", "Se enciende el mundo rojo", "Pulso rojo y temblor",
         "Zoom 0.9", "pulse + shake")
    note(161.5, "Overdrive Warning", "Golpes fuertes del groove (#)", "Rayos y la señal de advertencia destellan",
         "Pulso del fondo", "", "spawn + alpha + pulse")
    note(176, "Overdrive Warning", "Mitad de la frase", "La cámara da un golpe hacia afuera", "",
         "Zoom 0.84 -> 0.9", "zoom")
    return n
