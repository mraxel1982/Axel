"""Escenas 7 a 10 del remaster: ORBITAL SYSTEM con el NEON CORE, DIMENSIONAL OVERDRIVE,
FINAL HYPERDRIVE y NEON OVERDRIVE FINAL (logo). Cada escena anota sus momentos (note) para la
tabla de sincronización."""
from __future__ import annotations

import math
import random

import neon_font as NF
import remaster_focals as FO
import remaster_pieces as PI
from close_to_me import X, BEAT, SPEED
from remaster_kit import *  # noqa: F401,F403
from remaster_scenes import dark_blinkers, flicker_on, near_city, street_lamp
from remaster_scenes_mid import drop_hits, fx_group, fire, bg_pulse, flash_alpha, satellite


# ============================== utilidades ==============================
def chase(groups, period, lo=0.1, kick_x=P0):
    """Luz que corre por grupos ya hechos (uno tras otro, en bucle). Regresa el grupo del bucle
    (para detenerlo con stop)."""
    step = period / len(groups)

    def build(g):
        for i, grp in enumerate(groups):
            sub = L.new_group()
            alpha(grp, 1, 0.04, group=sub)
            alpha(grp, lo, period * 0.7, group=sub)
            spawn(sub, step * i, group=g)
    return loop(period, build, kick_x=kick_x)


def shooting_stars(lay, n=3, kick_x=P0, base_period=3.4):
    """Estrellas fugaces que cruzan la parte alta del cielo de vez en cuando."""
    loops = []
    for i in range(n):
        grp = L.new_group()
        pl = lay.plane(grp)
        hx, hy = lay.bx(rng.uniform(620, 1000)), rng.uniform(250, 330)
        th = math.radians(rng.uniform(16, 26))
        tail = rng.choice((70, 95, 120))
        seg(hx, hy, hx + tail * math.cos(th), hy + tail * math.sin(th), C_STAR, oid=1754, thick=1.6,
            layer=B5, z=-26, hd=True, **pl.kw())
        glow(hx, hy, 16, 16, C_STAR, oid=1887, layer=B5, z=-25, hd=True, **pl.kw())
        D = rng.uniform(650, 800)
        dx, dy = -D * math.cos(th), -D * math.sin(th)
        alpha(grp, 0, 0, x=P0)

        def build(g, grp=grp, dx=dx, dy=dy):
            alpha(grp, 1, 0.08, group=g)
            move(grp, dx, dy, 0.8, group=g)
            out, back = L.new_group(), L.new_group()
            alpha(grp, 0, 0.12, group=out)
            spawn(out, 0.66, group=g)
            move(grp, -dx, -dy, 0, group=back)
            spawn(back, 0.85, group=g)
        loops.append(loop(base_period + 1.1 * i, build, kick_x=kick_x, kick_delay=1.3 * i + 0.4))
    return 2 * n, loops


def asteroid(pl, x, y, s, layer=B5, z=-22):
    """Asteroide lejano: tres rocas (cuadros girados) con un punto de luz en el borde."""
    for ox, oy, k, rot in ((0.0, 0.0, 1.0, 17), (0.55, 0.22, 0.62, 41), (-0.5, -0.16, 0.5, 64)):
        put(211, x + ox * s, y + oy * s, C_FARD, sx=k * s / 30, sy=k * s / 30, rot=rot, layer=layer,
            z=z, **pl.kw())
    dot(x - 0.12 * s, y + 0.34 * s, max(2.0, 0.12 * s), C_FARLIT, layer=layer, z=z + 1, **pl.kw())
    return 4


def crystal(pl, x, y, s, grp=None, layer=B4, z=-10):
    """Cristal de energía flotante (rombos de escala pareja: se puede girar)."""
    diamond(x, y, s, C_FACE_SIDE, layer=layer, z=z, **pl.kw(grp))
    diamond(x, y, s * 0.62, C_FACE_TOP, layer=layer, z=z + 1, **pl.kw(grp))
    diamond(x, y, s * 0.26, C_ACCL, layer=layer, z=z + 2, **pl.kw(grp))
    glow(x, y, s * 2.4, s * 2.4, C_ACCG, oid=1886, layer=layer, z=z - 1, hd=True, **pl.kw(grp))
    return 4


def monolith_detail(pl, x0, y0, s):
    """Detalle de la cara frontal de un cubo gigante: marco interior, retícula de luces y un
    circuito que baja en diagonal (las luces van una capa arriba del cuerpo para que se vean).
    Usa su propio azar para no cambiar lo que se genera después."""
    mrng = random.Random(int(x0))
    m = 0.1 * s
    xa, ya, xb, yb = x0 + m, y0 + m, x0 + s - m, y0 + s - m
    n = NF.neon_box(xa, ya, xb, yb, C_MIDLIT, cut=0.08 * s, thick=1.0, layer=B4, z=-26, **pl.kw())
    cols, rows = 4, 3
    for i in range(cols):
        for j in range(rows):
            if mrng.random() < 0.35:
                continue
            put(917, xa + (i + 0.7) * (xb - xa) / (cols + 0.4), yb - (j + 0.7) * 0.42 * (yb - ya) / rows,
                C_FARLIT if (i + j) % 3 else C_ACCL, sx=0.42, sy=0.28, layer=B4, z=-25, **pl.kw())
            n += 1
    ty = ya + 0.42 * (yb - ya)
    pts = [(xa + 6, ty), (xa + 0.35 * s, ty), (xa + 0.5 * s, ya + 10), (xb - 6, ya + 10)]
    polyline(pts, C_ACCD, layer=B4, z=-25, thick=1.2, **pl.kw())
    dot(pts[-1][0], pts[-1][1], 5, C_ACCL, layer=B4, z=-24, **pl.kw())
    return n + 4


def tether(pl, x, y0, y1, flow_g, station_y):
    """Elevador espacial: cable vertical con luces que suben y una estación."""
    seg(x, y0, x, y1, C_FARLIT, oid=1754, thick=1.4, layer=B5, z=-23, **pl.kw())
    n = 1
    for y in range(int(y0), int(y1), 70):
        dot(x, y, 3.2, C_ACCL, layer=B5, z=-22, hd=True, **pl.kw(flow_g))
        n += 1
    PI.box3d(pl, x - 26, station_y - 12, 52, 24, 12, C_FARD, C_FACE_SIDE, C_FACE_TOP, edge=C_FARLIT,
             layer=B5, z=-24)
    for i in range(4):
        dot(x - 18 + 12 * i, station_y, 2.4, C_HOTL, layer=B5, z=-21, **pl.kw())
    return n + 12


# ============================== escena 7: ORBITAL SYSTEM + NEON CORE ==============================
def scene_orbital(occ, curtains, shared):
    """192-224 (ovni, parte melódica): el recorrido sale al espacio. El NEON CORE se activa por
    fases, entra en sobrecarga en 208 y colapsa en 218.9, justo antes del silencio (220-223)."""
    k_on, k_end = 191.5, 223.95
    n = 0
    # ---- cielo: nebulosa, planeta que cruza y estrellas fugaces (fijos a la pantalla) ----
    lay = Layer("orbita_cielo", k_on, k_end, mod=1.0, enter="rise", exit="cut", enter_beats=4.0)
    pl = lay.plane()
    for ox, oy, w, h, ch in ((240, 230, 900, 300, C_HORIZ2), (640, 110, 760, 280, C_GLOW2),
                             (430, 300, 620, 160, C_HOTB), (900, 220, 600, 260, C_HORIZ2)):
        glow(lay.bx(ox), oy, w, h, ch, layer=B5, z=-42, hd=True, **pl.kw())
        n += 1
    drift = L.new_group()
    n += PI.planet(lay.plane(drift), lay.bx(175), 214, 36, tilt=-16, moon=True)
    move(drift, -150, 22, sec(30), x=X(193), easing=SINE_IN_OUT)        # el planeta atraviesa el cielo
    c, star_loops = shooting_stars(lay, 3, kick_x=X(194))
    n += c
    n += FO.particles(lay, "stars", groups_n=3, per=6, kick_x=X(192), y0=30, y1=300)
    note(191.5, "Orbital System", "Termina el groove; entra la parte melódica",
         "El cielo se abre al espacio: nebulosa y un planeta con anillos que sube", "Estrellas fugaces",
         "Zoom 0.85 (espacio amplio)", "move (capa que sube) + color (paleta en 2.5 beats)")

    # ---- lejos: asteroides, un monolito cúbico gigante y elevadores espaciales ----
    lay_far = Layer("orbita_lejos", k_on, k_end, mod=0.9, enter="rise", exit="cut", enter_beats=4.0)
    pl = lay_far.plane()
    x0, x1 = lay_far.span()
    x = x0 + 40
    i = 0
    flow_up = L.new_group()
    flow(flow_up, 0, 70, 0.7, kick_x=X(192))
    while x < x1:
        r = i % 5
        if r in (0, 2, 3):
            n += asteroid(pl, lay_far.bx(x), rng.uniform(40, 250), rng.choice((14, 20, 26)))
            x += rng.uniform(150, 260)
        elif r == 1:
            s = rng.choice((150, 180))
            mx, my = lay_far.bx(x), rng.uniform(20, 70)
            n += PI.box3d(pl, mx, my, s, s, s * 0.45, C_FARD, C_FACE_SIDE, C_FACE_TOP, edge=C_FARLIT,
                          layer=B5, edge_layer=B4, z=-28)
            n += monolith_detail(pl, mx, my, s)
            x += s + 220
        else:
            n += tether(pl, lay_far.bx(x), -60, 380, flow_up, rng.choice((150, 200, 230)))
            x += rng.uniform(260, 340)
        i += 1

    # ---- medio: estaciones orbitales que giran, cristales y satélites ----
    lay_mid = Layer("orbita_medio", k_on, k_end, mod=0.65, enter="rise", exit="cut", enter_beats=4.0)
    pl = lay_mid.plane()
    x0, x1 = lay_mid.span()
    x = x0 + 120
    i = 0
    bobs = [L.new_group() for _ in range(3)]
    for j, g in enumerate(bobs):
        bob(g, 9 + 3 * j, 1.6 + 0.45 * j, delay=0.3 * j, kick_x=X(192))
    while x < x1:
        r = i % 3
        if r == 0:
            spin, cen = L.new_group(), L.new_group()
            rad = rng.choice((26, 32, 38))
            n += PI.ring_station(pl, lay_mid.bx(x), rng.choice((70, 200, 235)), rad, spin, cen)
            spin_loop(spin, cen, 90 if i % 2 else -90, rng.choice((2.6, 3.4)), kick_x=X(192))
            x += rng.uniform(300, 420)
        elif r == 1:
            for _ in range(rng.choice((2, 3))):
                n += crystal(pl, lay_mid.bx(x + rng.uniform(-40, 40)), rng.uniform(40, 250),
                             rng.choice((12, 16, 20)), grp=bobs[rng.randrange(3)])
            x += rng.uniform(220, 320)
        else:
            n += satellite(pl, lay_mid.bx(x), rng.uniform(150, 250), rng.choice((0.8, 1.0)))
            x += rng.uniform(260, 360)
        i += 1

    # ---- el NEON CORE (fijo a la pantalla, a la derecha del jugador) ----
    lay_core = Layer("neon_core", k_on, k_end, mod=1.0, enter="cut", exit="cut")
    pl = lay_core.plane()
    cx, cy, R = lay_core.bx(545), 150, 40
    mark = len(L.objects)
    c, G = FO.neon_core(pl, cx, cy, R, kick_x=X(192))
    n += c
    # el núcleo va delante de estaciones, cristales y cubos (que pasan por esa zona de la pantalla)
    for o in L.objects[mark:]:
        if o.get(36) != 1 and o.get(24) == B5:
            o[24], o[25] = B3, o.get(25, 0) + 30
    parts = ([G[k] for k in ("halo", "frame", "core", "r1", "r2", "r3", "orbit", "warn", "rem")]
             + G["lines"] + G["panels"] + G["arms"])
    for g in parts:
        alpha(g, 0, 0, x=P0)
    loops = []
    # FASE 1: ACTIVATION (192-207): se arma pieza por pieza en cada compás
    alpha(G["frame"], 1, sec(2.0), x=X(192))
    for i, g in enumerate(G["arms"]):
        flicker_on(g, X(192.5 + 0.25 * i))
    flicker_on(G["core"], X(193), 0.9)
    flicker_on(G["r3"], X(194))
    flicker_on(G["r2"], X(196))
    loops.append(spin_loop(G["r2"], G["c2"], 90, sec(8), kick_x=X(196)))
    flicker_on(G["r1"], X(198))
    loops.append(spin_loop(G["r1"], G["c1"], -90, sec(12), kick_x=X(198)))
    for g in G["lines"]:
        alpha(g, 0.1, 0, x=X(199.9))
    lines_loop = chase(G["lines"][::-1], sec(1.0), lo=0.1, kick_x=X(200))   # la energía entra
    loops.append(lines_loop)
    signs = ((-1, 1), (1, 1), (-1, -1), (1, -1))
    for i, g in enumerate(G["panels"]):
        sx_, sy_ = signs[i]
        move(g, sx_ * 70, sy_ * 40, 0, x=P0)
        move(g, -sx_ * 70, -sy_ * 40, sec(2.0), x=X(202 + 0.5 * i), easing=EASE_OUT)
        alpha(g, 1, sec(1.0), x=X(202 + 0.5 * i))
        loops += list(bob(g, 7, 1.3 + 0.25 * i, kick_x=X(204.5 + 0.5 * i)))
    alpha(G["halo"], 1, sec(3.0), x=X(204))
    alpha(G["orbit"], 1, sec(2.0), x=X(204))
    note(192, "NEON CORE: ACTIVATION", "Bajo largo y melodía (sin golpes)",
         "Aparece el marco del reactor; los 8 brazos se encienden uno por uno", "Titileo de neón", "",
         "alpha (un grupo por pieza)")
    note(194, "NEON CORE: ACTIVATION", "Compás 2", "Se enciende el anillo de puntos", "", "", "alpha")
    note(196, "NEON CORE: ACTIVATION", "Compás 3", "El anillo de arcos se enciende y empieza a girar", "",
         "", "alpha + rotate (bucle)")
    note(198, "NEON CORE: ACTIVATION", "Compás 4", "El anillo de rombos gira al revés", "", "",
         "rotate (bucle)")
    note(200, "NEON CORE: ACTIVATION", "Compás 5", "Líneas de energía corren hacia el núcleo",
         "Luz que avanza (cada beat)", "", "spawn + alpha (bucle)")
    note(202, "NEON CORE: ACTIVATION", "Compás 6", "Llegan los paneles flotantes y se quedan flotando",
         "", "", "move (EASE_OUT) + move (bucle)")
    note(204, "NEON CORE: ACTIVATION", "Compás 7", "Se enciende el halo; partículas en órbita",
         "El canal del núcleo sube a violeta brillante", "", "alpha + color (C_REACT)")

    # FASE 2: OVERLOAD (208-218): todo se acelera; la tensión sube hasta el colapso
    loops.append(spin_loop(G["r2"], G["c2"], 90, sec(2.5), kick_x=X(208)))     # se suma al giro
    loops.append(spin_loop(G["r1"], G["c1"], -90, sec(3.5), kick_x=X(208)))
    loops.append(spin_loop(G["r3"], G["c3"], 90, sec(4.0), kick_x=X(208)))
    loops.append(spin_loop(G["r2"], G["c2"], 90, sec(1.2), kick_x=X(214)))
    loops.append(spin_loop(G["r1"], G["c1"], -90, sec(1.6), kick_x=X(214)))
    warn_loop = pingpong(sec(0.5), lambda g: alpha(G["warn"], 1, 0.04, group=g),
                         lambda g: alpha(G["warn"], 0.15, sec(0.4), group=g), kick_x=X(208))
    loops += list(warn_loop)
    beat = fx_group(lambda g: pulse_hsv(C_REACT, hsv(s=0.55, v=1.8), 0, 0.05, sec(0.8), group=g))
    halo_beat = flash_alpha(G["halo"], 0.75, hold=0.05, fout=sec(0.8))
    heart = [208, 210, 212, 214, 215, 216, 216.5, 217, 217.5, 218, 218.25, 218.5, 218.75]
    fire(beat, heart)
    fire(halo_beat, heart)
    # chispas que salen del núcleo
    spark_groups = []
    for j in range(3):
        sg = L.new_group()
        spark_groups.append(sg)
        for _ in range(6):
            a = rng.uniform(0, 2 * math.pi)
            r = R * rng.uniform(0.6, 1.6)
            dot(cx + r * math.cos(a), cy + r * math.sin(a), rng.choice((2.2, 3.0)), C_HOTL, layer=B3,
                z=8, hd=True, **pl.kw(sg))
            n += 1
        alpha(sg, 0, 0, x=P0)
        alpha(sg, 1, 0, x=X(208) + 20 * j)
        loops += list([rise_fade(sg, 110, 0.9, delay=0.3 * j, kick_x=X(208))])
    # el núcleo tiembla en los últimos compases
    jitter = pingpong(0.06, lambda g: move(G["core"], 3, 2, 0.06, group=g),
                      lambda g: move(G["core"], -3, -2, 0.06, group=g), kick_x=X(216))
    loops += list(jitter)
    shake(1.0, 0.3, x=X(208))
    shake(0.6, sec(2.6), x=X(216.2), interval=0.05)
    note(208, "NEON CORE: OVERLOAD", "Segunda mitad de la melodía",
         "Los anillos se aceleran; letrero OVERLOAD parpadeando; chispas del núcleo",
         "Paleta rosa y amarilla; el núcleo late cada 2 beats", "Zoom 0.92",
         "rotate (bucles extra) + alpha + pulse + color")
    note(214, "NEON CORE: OVERLOAD", "La melodía sube", "Los anillos giran todavía más rápido", "",
         "", "rotate (bucles extra)")
    note(216, "NEON CORE: OVERLOAD", "Últimos compases", "El núcleo tiembla; los latidos se aceleran",
         "Temblor suave continuo", "", "move (bucle) + shake")

    # FASE 3: COLLAPSE (218.9): el núcleo estalla y todo sale volando
    kc = 218.9
    curtains.flash(kc, peak=0.95, fade_beats=1.4, attack=0.18)
    shake(3.0, 0.5, x=X(kc))
    for g in loops:
        stop(g, x=X(kc) - 4)
    for i, g in enumerate(G["arms"]):
        a = math.radians(22.5 + 45 * i)
        move(g, 280 * math.cos(a), 280 * math.sin(a), sec(1.4), x=X(kc), easing=EASE_OUT)
        alpha(g, 0, sec(1.4), x=X(kc))
    alpha(G["frame"], 0, sec(0.5), x=X(kc))
    for key, s_, ctr in (("r1", 2.4, "c1"), ("r2", 3.0, "c2"), ("r3", 1.9, "c3")):
        scale(G[key], G[ctr], s_, sec(1.2), x=X(kc), easing=EASE_OUT)
        alpha(G[key], 0, sec(1.1), x=X(kc))
    for i, g in enumerate(G["panels"]):
        sx_, sy_ = signs[i]
        move(g, sx_ * 320, sy_ * 190, sec(1.4), x=X(kc), easing=EASE_OUT)
        alpha(g, 0, sec(1.2), x=X(kc))
    for g in G["lines"]:
        alpha(g, 0, 0.2, x=X(kc))
        alpha(g, 0, 0, x=X(kc) + 40)
    alpha(G["warn"], 0, 0.1, x=X(kc) + 2)
    for sg in spark_groups:
        alpha(sg, 0, 0.2, x=X(kc) + 2)
    alpha(G["orbit"], 0, sec(0.6), x=X(kc))
    alpha(G["halo"], 0, sec(2.0), x=X(kc) + 2)
    alpha(G["core"], 0, sec(1.0), x=X(kc) + 2)
    alpha(G["rem"], 1, 0, x=X(kc))
    zoom(0.8, sec(1.5), X(219), easing=EASE_OUT)
    note(kc, "NEON CORE: COLLAPSE", "Fin de la melodía", "El núcleo estalla: brazos, anillos y paneles salen volando",
         "Destello blanco, temblor fuerte", "Zoom hacia afuera (0.8)", "move + scale + alpha + shake")

    # silencio (220-223): apagón total; solo queda una chispa que late
    curtains.blackout(219.6, 223.95, fade_in=0.6, fade_out=0.1)
    rem_beat = flash_alpha(G["rem"], 0.35, hold=0.05, fout=sec(0.7))
    alpha(G["rem"], 0.35, sec(0.8), x=X(219.3))
    fire(rem_beat, [221, 222, 223, 223.5, 223.75])
    # la chispa cae despacio, como una brasa (y queda libre del techo bajo que viene)
    for g in (G["rem"], G["center"]):
        move(g, 0, -48, sec(3.0), x=X(219.6), easing=EASE_IN_OUT)
    scale(G["rem"], G["center"], 2.2, sec(0.95), x=X(223), easing=EASE_IN)
    zoom(1.05, sec(0.95), X(223), easing=EASE_IN)
    note(220, "Silencio", "Casi silencio total", "Apagón del fondo; solo late lo que quedó del núcleo",
         "La ausencia de efectos como pausa", "", "alpha (cortina negra)")
    note(223, "Silencio", "Golpes de entrada", "La chispa late cada vez más rápido y crece",
         "", "Zoom hacia adentro (1.05)", "alpha + scale + zoom")

    # cámara y paleta de la escena
    zoom(0.85, sec(2.0), X(191.5))
    zoom(0.92, sec(2.0), X(208))
    zoom(0.88, sec(3.0), X(214))
    return n


# ============================== escena 8: DIMENSIONAL OVERDRIVE ==============================
def scene_dimension(occ, curtains, shared):
    """224-256 (drop 2): un mundo abstracto en 3D. Araña (224-240): túnel rectangular que avanza
    hacia un punto de fuga, con cubos en perspectiva. Swing (240-256): el mundo se invierte en
    un piso y un techo de rejilla con un portal de rombos que gira."""
    k_on, k_mid, k_end = 223.95, 240.0, 255.6
    n = 0
    hits = drop_hits(224, 256)
    strong = [k for k, s in hits if s]
    soft = [k for k, s in hits if not s]

    # ---------- A: túnel (araña) ----------
    lay = Layer("dim_tunel", k_on, k_mid, mod=1.0, enter="cut", exit="cut")
    vx, vy = lay.bx(470), 112
    tun, cg = L.new_group(), L.new_group()
    PI.center_obj(vx, vy, lay.plane(), cg)
    waves = [L.new_group() for _ in range(7)]
    c, frames = PI.tunnel_frames(lay, vx, vy, 7, waves, w0=62, h0=40, grow=1.55, ch=C_ACCD, core=C_ACCL,
                                 extra=tun)
    n += c
    for g in waves:
        alpha(g, 0.3, 0, x=P0)
    wave_loop = chase(waves, sec(1.0), lo=0.3, kick_x=X(224))
    adv = scale_flow(tun, cg, 1.55, sec(2.0), kick_x=X(224))
    glow(vx, vy, 260, 200, C_ACCG, layer=B5, z=-30, **lay.plane().kw())
    dot(vx, vy, 6, C_WHITE, layer=B4, z=-5, **lay.plane().kw())
    n += 2
    flash_tun = fx_group(lambda g: pulse(tun, (255, 255, 255), 0, 0.03, 0.25, group=g, is_group=True))
    fire(flash_tun, strong)
    # cubos en perspectiva arriba del techo de la araña (lejos del recorrido)
    top = L.new_group()
    pl = lay.plane(top)
    for rel, cy, s in ((40, 236, 46), (150, 205, 38), (262, 250, 52), (640, 214, 44), (760, 250, 56),
                       (880, 206, 40), (990, 240, 50)):
        dist = math.hypot(lay.bx(rel) - vx, cy - vy)
        n += PI.persp_cube(pl, lay.bx(rel), cy, s, vx, vy, depth=min(0.3, 0.8 * s / dist), layer=B4,
                           z=-10)
    move(top, 0, 320, 0, x=P0)
    move(top, 0, -320, sec(1.0), x=X(224), easing=EASE_OUT)
    # cubitos que salen del punto de fuga hacia la pantalla (solo por arriba)
    flyers = []
    for j, (tx, ty) in enumerate(((-560, 250), (560, 240), (-380, 300), (420, 310))):
        fg, fc = L.new_group(), L.new_group()
        d = math.hypot(tx, ty)
        ux, uy = tx / d, ty / d
        px, py = vx + ux * 70, vy + uy * 70
        n += PI.persp_cube(lay.plane(fg), px, py, 16, vx, vy, depth=0.18, layer=B4, z=-9)
        PI.center_obj(px, py, lay.plane(fg), fc)      # centro propio: viaja con el cubito
        alpha(fg, 0, 0, x=P0)

        def build(g, fg=fg, fc=fc, tx=tx, ty=ty):
            alpha(fg, 1, 0.1, group=g)
            move(fg, tx, ty, sec(1.6), group=g, easing=EASE_IN)
            scale(fg, fc, 2.6, sec(1.6), group=g, easing=EASE_IN)
            out, back = L.new_group(), L.new_group()
            alpha(fg, 0, sec(0.3), group=out)
            spawn(out, sec(1.3), group=g)
            move(fg, -tx, -ty, 0, group=back)
            scale(fg, fc, 1 / 2.6, 0, group=back)
            spawn(back, sec(1.65), group=g)
        flyers.append(loop(sec(2.0), build, kick_x=X(224), kick_delay=sec(0.5 * j)))
    note(224, "Dimensional Overdrive", "DROP 2", "Destello: aparece un túnel en 3D que avanza hacia el punto de fuga",
         "Cubos en perspectiva caen desde arriba; cubitos vuelan hacia la pantalla",
         "Zoom 1.05 -> 1.0", "scale (bucle infinito) + move + alpha")
    note(225, "Dimensional Overdrive", "Golpes del drop", "Una onda de luz recorre el túnel cada beat",
         "El túnel destella en cada golpe fuerte", "", "alpha (bucle) + pulse")

    # ---------- B: rejilla invertida (swing) ----------
    layb = Layer("dim_rejilla", k_mid - 0.05, k_end, mod=1.0, enter="cut", exit="cut")
    hx, hy = layb.bx(470), 150
    plb = layb.plane()
    rows = [L.new_group() for _ in range(6)]
    # líneas que salen del horizonte (piso y techo)
    for sgn in (-1, 1):
        y_end = hy + sgn * 260
        for t in range(-9, 10):
            xe = hx + t * 150
            seg(hx + t * 10, hy + sgn * 4, xe, y_end, C_ACCD, oid=1753, thick=1.0, layer=B5, z=-30,
                **plb.kw())
            n += 1
        # líneas horizontales con perspectiva: cada vez más separadas hacia la cámara
        d = 6.0
        i = 0
        while d < 270:
            y = hy + sgn * d
            seg(hx - 1100, y, hx + 1100, y, C_LINE2, oid=1753, thick=1.0 + 0.04 * d / 10, layer=B5,
                z=-29, **plb.kw(rows[i % 6]))
            d *= 1.42
            i += 1
            n += 1
    for g in rows:
        alpha(g, 0.25, 0, x=P0)
    row_loop = chase(rows, sec(1.0), lo=0.25, kick_x=X(240))       # el piso "corre" hacia la cámara
    glow(hx, hy, 1400, 60, C_HORIZ, layer=B5, z=-31, **plb.kw())
    glow(hx, hy, 300, 300, C_GLOW2, layer=B5, z=-32, **plb.kw())
    n += 2
    # portal de rombos en el horizonte (gira y late)
    pc, pa, pb = L.new_group(), L.new_group(), L.new_group()
    PI.center_obj(hx, hy, plb, pc)
    n += 1
    for i in range(16):
        a = 2 * math.pi * i / 16
        diamond(hx + 58 * math.cos(a), hy + 58 * math.sin(a), 9 if i % 2 else 13, C_ACCL, layer=B4,
                z=-8, **plb.kw(pa))
        n += 1
    ring(hx, hy, 74, C_LINE, parts=(0, 2), layer=B4, z=-8, **plb.kw(pb))
    ring(hx, hy, 40, C_LINE, oid=1836, parts=(1, 3), layer=B4, z=-8, **plb.kw(pb))
    for i in range(12):
        a = 2 * math.pi * i / 12
        dot(hx + 92 * math.cos(a), hy + 92 * math.sin(a), 4, C_HOTL, layer=B4, z=-8, **plb.kw(pb))
    n += 16
    loops_b = [spin_loop(pa, pc, 90, sec(4), kick_x=X(240)), spin_loop(pb, pc, -90, sec(2.5), kick_x=X(240))]
    portal_beat = fx_group(lambda g: (scale(pa, pc, 1.18, 0.05, group=g, easing=EASE_OUT),
                                      spawn(_shrink(pa, pc, 1 / 1.18), 0.06, group=g)))
    fire(portal_beat, [k for k in strong if k >= 240])
    # cubos de alambre a los lados del portal
    for rel, y, s in ((300, 60, 40), (640, 60, 40), (330, 245, 34), (610, 245, 34)):
        dist = math.hypot(layb.bx(rel) - hx, y - hy)
        n += PI.persp_cube(plb, layb.bx(rel), y, s, hx, hy, depth=min(0.35, 0.9 * s / dist), faces=False,
                           edge=C_ACCD, layer=B4, z=-12)
    note(240, "Dimensional Overdrive (invertido)", "Nueva frase del drop",
         "El mundo se invierte: piso y techo de rejilla hacia un portal de rombos que gira",
         "Destello, paleta invertida (magenta)", "Zoom 0.9", "rotate (bucles) + alpha (bucle) + color")

    # golpes, cámara y transiciones
    curtains.flash(224, peak=0.95, fade_beats=1.5)
    shake(2.5, 0.4, x=X(224))
    zoom(1.0, sec(0.5), X(224), easing=EASE_OUT)
    fire(bg_pulse(1.9, fout=0.3), strong)
    curtains.flash(240, peak=0.7, fade_beats=1.0)
    shake(1.4, 0.25, x=X(240))
    zoom(0.9, sec(1.0), X(240))
    for g in [wave_loop, adv] + flyers:
        stop(g, x=X(k_mid) + 4)
    return n


def _shrink(target, center, s):
    """Grupo que regresa una escala (para pulsos de tamaño)."""
    g = L.new_group()
    scale(target, center, s, 0.18, group=g, easing=EASE_IN_OUT)
    return g


# ============================== transición 255.6: anillo giratorio ==============================
def ring_transition(k_in=253.5, k_split=255.6):
    """Un anillo gigante aparece, da una vuelta completa y se parte en dos: detrás está el
    hiperimpulso."""
    lay = Layer("anillo", k_in - 0.2, k_split + 1.6, mod=1.0, enter="cut", exit="cut")
    cx, cy, R = lay.bx(372), 150, 220
    c, top, bot = L.new_group(), L.new_group(), L.new_group()
    pl = lay.plane()
    PI.center_obj(cx, cy, pl, c)
    n = 1
    ring(cx, cy, R, C_LINE, parts=(0, 1), layer=B2, z=20, **pl.kw(top))
    ring(cx, cy, R, C_LINE, parts=(2, 3), layer=B2, z=20, **pl.kw(bot))
    for i in range(64):
        a = 2 * math.pi * (i + 0.5) / 64
        y = cy + (R - 26) * math.sin(a)
        dot(cx + (R - 26) * math.cos(a), y, 3.2, C_HOTL, layer=B2, z=21, **pl.kw(top if y >= cy else bot))
    n += 68
    for i in range(40):
        a = 2 * math.pi * (i + 0.5) / 40
        x, y = cx + (R + 22) * math.cos(a), cy + (R + 22) * math.sin(a)
        grp = top if y >= cy else bot
        if i % 5 == 0:
            diamond(x, y, 16, C_ACCL, layer=B2, z=22, **pl.kw(grp))
        else:
            dot(x, y, 4, C_CORE, layer=B2, z=22, **pl.kw(grp))
        n += 1
    for g in (top, bot):
        alpha(g, 0, 0, x=P0)
        alpha(g, 1, sec(0.8), x=X(k_in))
        rotate(g, c, 360, sec(k_split - k_in - 0.1), x=X(k_in), easing=EASE_IN_OUT)
    move(top, 0, 460, sec(1.0), x=X(k_split), easing=EASE_IN)
    move(bot, 0, -460, sec(1.0), x=X(k_split), easing=EASE_IN)
    note(k_in, "Transición 7", "Fin del drop 2", "Un anillo gigante aparece y da una vuelta completa",
         "", "", "alpha + rotate (360)")
    note(k_split, "Final Hyperdrive", "Relleno antes de la última subida",
         "El anillo se parte en dos y revela el hiperimpulso", "Destello suave", "", "move (EASE_IN)")
    return n


# ============================== escena 9: FINAL HYPERDRIVE ==============================
def scene_hyper(occ, curtains, shared):
    """256-288: regreso a la ciudad, pero en hiperimpulso. Relleno (256-263) y clímax (264-287)
    con todo encendido; nave desde 272."""
    k_on, k_ship, k_end = 255.6, 272.0, 287.6
    n = 0
    hits = drop_hits(264, 288)
    strong = [k for k, s in hits if s]
    # ---- sol del hiperimpulso (fijo) ----
    lay = Layer("hiper_sol", k_on, k_end, mod=1.0, enter="rise", exit="sink", enter_beats=3.0,
                exit_beats=1.0)
    sun_g = L.new_group()
    c, gr = FO.hyper_sun(lay.plane(sun_g), lay.bx(565), 116, 86, kick_x=X(256))
    n += c
    move(sun_g, 0, 66, sec(1.5), x=X(271.25), easing=EASE_IN_OUT)
    shock = FO.shockwaves(lay.plane(sun_g), lay.bx(565), 116, 86)
    fire(shock, [264, 268, 272, 276, 280, 284])
    note(256, "Final Hyperdrive", "Relleno", "Sale un sol enorme con rayos de velocidad y espirales",
         "Ciudad lejana brillante", "", "move (sube) + rotate (bucles)")

    # ---- lejos: ciudad brillante ----
    lay_far = Layer("hiper_lejos", k_on, k_end, mod=0.9, enter="rise", exit="sink", enter_beats=3.0)
    lights = dark_blinkers(4, X(257), lo=0.3, periods=(0.5, 0.7, 0.9, 1.1))
    reds = blinkers(2, lo=0.0, periods=(0.6, 0.9), kick_x=X(256))
    n += PI.far_row(lay_far, "city", None, None, hs=0.8, ch=C_FAR, lit=False)
    n += PI.far_row(lay_far, "city", lights, reds, hs=0.6, ch=C_FARD, gap=(8, 16, 28))

    # ---- medio: autopista rápida y torres con letreros HYPER / MAX / FLOW / TURBO ----
    lay_mid = Layer("hiper_medio", k_on, k_end, mod=0.65, enter="rise", exit="sink", enter_beats=2.5)
    pl = lay_mid.plane()
    lights_mid = dark_blinkers(3, X(257), lo=0.2, periods=(0.45, 0.7, 1.0))
    reds_mid = blinkers(2, lo=0.0, periods=(0.5, 0.8), kick_x=X(256))
    lanes = [L.new_group(), L.new_group()]
    flow(lanes[0], 60, 0, 0.32, kick_x=X(256))
    flow(lanes[1], -60, 0, 0.24, kick_x=X(256))
    boards = L.new_group()
    alpha(boards, 0, 0, x=P0)
    x0, x1 = lay_mid.span()
    n += PI.highway(pl, lay_mid.bx(x0), lay_mid.bx(x1), 92, lanes)
    x = x0 + rng.uniform(0, 30)
    i = 0
    while x < x1:
        w, gap = PI.tower3d(pl, lay_mid.bx(x), 0.62, lights_mid, reds_mid, i,
                            words=PI.WORDS_HYPER if i % 3 == 0 else None, flick=boards)
        x += w + gap
        i += 1
    flicker_on(boards, X(258))
    note(258, "Final Hyperdrive", "Relleno", "Torres con letreros HYPER, MAX, FLOW y TURBO; autopista a toda velocidad",
         "Titileo de neón", "", "alpha + move (bucles rápidos)")

    # ---- cerca: calle con letreros (solo en el cubo) ----
    lamp_light = L.new_group()
    near_lights = blinkers(3, lo=0.25, periods=(0.4, 0.6, 0.85), kick_x=X(256))
    signs = [L.new_group() for _ in range(4)]
    for g in signs:
        alpha(g, 0, 0, x=P0)
        flicker_on(g, X(256.5))
    mark = len(L.objects)
    n += near_city(occ, 256.5, 271, PI.WORDS_HYPER, near_lights, lamp_light, signs)
    reveal(mark, X(255.6))       # aparecen con el destello, no antes sobre la rejilla

    # ---- clímax: reflectores, ecualizador y partículas (fijos) ----
    lay_drop = Layer("hiper_drop", 263.5, k_end, mod=1.0, enter="rise", exit="cut", enter_beats=1.0)
    n += FO.searchlights(lay_drop, ((90, 70), (330, 98), (620, 84), (860, 112)), period=1.9,
                         kick_x=X(264))
    eqg = [L.new_group() for _ in range(4)]
    n += FO.eq_bars(lay_drop, eqg)
    banks = FO.eq_banks(eqg)
    for k, s in hits:
        spawn(banks[4] if (s and int(k) % 4 == 0) else banks[int(k * 4) % 4], x=X(k))
    n += FO.particles(lay_drop, "sparks", groups_n=3, per=6, kick_x=X(264))
    n += FO.particles(lay_drop, "bokeh", groups_n=3, per=4, kick_x=X(264), y0=40, y1=220)
    note(264, "Final Hyperdrive (clímax)", "CLÍMAX", "Reflectores, ecualizador y ondas del sol cada 4 beats",
         "Destello, temblor, pulsos del cielo en cada golpe", "Zoom 0.95", "spawn + move + pulse + shake")

    # ---- nave (272-288): líneas de velocidad (fijas) ----
    lay_st = Layer("hiper_rayas", 271.6, k_end, mod=1.0, enter="cut", exit="cut")
    for j in range(4):
        sg = L.new_group()
        y = 30 + 62 * j
        for rel in range(-200, 1300, 400):
            put(1754, lay_st.bx(rel + 90 * j), y + rng.uniform(-14, 14), C_LINE2,
                sx=rng.choice((50, 70, 90)) / 30, sy=1.3, layer=B2, z=-6, hd=True, **lay_st.plane(sg).kw())
            n += 1
        flow(sg, -400, 0, 0.3 + 0.04 * j, kick_x=X(272), delay=0.07 * j)
    note(272, "Final Hyperdrive (nave)", "Clímax, segunda mitad", "La nave entra a toda velocidad: líneas de velocidad",
         "El sol sube con la cámara", "Zoom 0.88", "move (bucles) + zoom")

    # ---- golpes y cámara ----
    zoom(1.0, sec(1.0), X(255.6))
    curtains.flash(255.6, peak=0.6, fade_beats=1.0)
    curtains.flash(264, peak=0.85, fade_beats=1.2)
    shake(2.2, 0.35, x=X(264))
    zoom(0.95, sec(1.0), X(264), easing=EASE_OUT)
    fire(bg_pulse(1.55, fout=0.3), strong)
    curtains.flash(272, peak=0.6, fade_beats=1.0)
    zoom(0.88, sec(1.5), X(271.25))
    shake(1.6, 0.3, x=X(280))
    zoom(1.0, sec(1.0), X(287.4))
    return n


# ============================== escena 10: NEON OVERDRIVE FINAL ==============================
def scene_finale(occ, curtains, shared):
    """288-318.6 (outro): el mundo se apaga poco a poco. El sol se pone, las luces de la ciudad
    se van apagando, la cámara se abre y aparece el logo."""
    k_on, k_end = 287.6, 318.6
    n = 0
    # ---- sol del atardecer que se pone ----
    lay = Layer("final_sol", k_on, k_end, mod=1.0, enter="cut", exit="stay")
    sun_g = L.new_group()
    n += FO.dusk_sun(lay.plane(sun_g), lay.bx(520), 80, 108)
    move(sun_g, 0, -100, sec(28), x=X(290), easing=SINE_IN_OUT)
    n += FO.particles(lay, "dust", groups_n=3, per=8, kick_x=X(288))
    note(288, "Neon Overdrive Final", "Outro (medio tiempo)", "Atardecer: un sol enorme que se pone despacio",
         "Partículas que se dispersan", "Zoom 1.0", "move (28 beats) + color (paleta en 3 beats)")

    # ---- lejos: ciudad del atardecer; sus ventanas se apagan por grupos ----
    lay_far = Layer("final_lejos", k_on, k_end, mod=0.9, enter="cut", exit="stay")
    wins_far = [L.new_group() for _ in range(5)]
    reds = blinkers(2, lo=0.0, periods=(1.4, 2.1), kick_x=X(288))
    n += PI.far_row(lay_far, "dusk", None, None, hs=0.58, ch=C_FAR, lit=False)      # bajas: el sol manda
    n += PI.far_row(lay_far, "dusk", wins_far, reds, hs=0.46, ch=C_FARD, gap=(12, 24, 40))

    # ---- medio: torres y autopista lenta ----
    lay_mid = Layer("final_medio", k_on, k_end, mod=0.65, enter="cut", exit="stay")
    pl = lay_mid.plane()
    wins_mid = [L.new_group() for _ in range(4)]
    lanes = [L.new_group(), L.new_group()]
    flow(lanes[0], 60, 0, 1.4, kick_x=X(288))
    flow(lanes[1], -60, 0, 1.1, kick_x=X(288))
    x0, x1 = lay_mid.span()
    n += PI.highway(pl, lay_mid.bx(x0), lay_mid.bx(x1), 92, lanes)
    x = x0 + rng.uniform(0, 30)
    i = 0
    while x < x1:
        w, gap = PI.tower3d(pl, lay_mid.bx(x), 0.55, wins_mid, None, i,
                            crown=rng.choice(("antenna", "none", "spire", "tank")))
        x += w + gap + 30
        i += 1
    # las luces se apagan de lejos a cerca; quedan algunas encendidas
    for j, g in enumerate(wins_far[:4]):
        alpha(g, 0.08, sec(1.5), x=X(296 + 2.5 * j))
    for j, g in enumerate(wins_mid[:3]):
        alpha(g, 0.1, sec(1.5), x=X(302 + 3 * j))
    alpha(lanes[0], 0.2, sec(3), x=X(306))
    note(296, "Neon Overdrive Final", "El outro baja", "Las ventanas de la ciudad se apagan por grupos",
         "Quedan algunas luces encendidas", "", "alpha")

    # ---- cerca: faroles que se apagan cuando pasa el jugador ----
    x = X(288.6)
    while x < X(315):
        if occ.free(x, 40):
            lg = L.new_group()
            n += street_lamp(x, rng.choice((112, 128, 142)), lg)
            alpha(lg, 0.12, 0.5, x=x + 50)
            x += rng.uniform(210, 290)
        else:
            x += 60
    note(289, "Neon Overdrive Final", "Outro", "Cada farol se apaga justo después de que pasa el jugador",
         "", "", "alpha (uno por farol)")

    # ---- el logo final (fijo) ----
    lay_logo = Layer("logo_final", 299.0, k_end, mod=1.0, enter="cut", exit="stay")
    frame_g, sub_g = L.new_group(), L.new_group()
    c, letters = FO.logo(lay_logo.plane(), lay_logo.bx(400), 172, 46, sub="THANKS FOR PLAYING",
                         frame_g=frame_g, sub_g=sub_g)
    n += c
    for g in letters + [frame_g, sub_g]:
        alpha(g, 0, 0, x=P0)
    alpha(frame_g, 1, sec(2.0), x=X(300))
    for i, g in enumerate(letters[:4]):
        flicker_on(g, X(301 + 0.5 * i))
    for i, g in enumerate(letters[4:]):
        flicker_on(g, X(303 + 0.25 * i))
    alpha(sub_g, 1, sec(1.5), x=X(306))
    glowb = fx_group(lambda g: (alpha(frame_g, 0.6, 0.05, group=g),
                                spawn(_alpha_to(frame_g, 1, sec(1.2)), 0.06, group=g)))
    fire(glowb, [308, 310, 312, 314])
    for i, g in enumerate(letters[::-1]):
        alpha(g, 0, sec(1.0), x=X(315.5 + 0.12 * i))
    alpha(sub_g, 0, sec(1.0), x=X(315.5))
    alpha(frame_g, 0, sec(1.5), x=X(317))
    note(300, "Neon Overdrive Final", "Frase final", "Aparece el marco del logo NEON OVERDRIVE",
         "", "Zoom 0.8: la cámara presenta la ciudad", "alpha + zoom")
    note(301, "Neon Overdrive Final", "Golpes del outro", "NEON se enciende letra por letra; luego OVERDRIVE",
         "Titileo de neón", "", "alpha (un grupo por letra)")
    note(306, "Neon Overdrive Final", "Outro", "THANKS FOR PLAYING", "", "", "alpha")
    note(315.5, "Neon Overdrive Final", "La canción termina", "El logo se apaga letra por letra y termina el nivel",
         "", "Zoom 0.75", "alpha")

    zoom(0.8, sec(4.0), X(300))
    zoom(0.75, sec(5.0), X(312))
    return n


def _alpha_to(target, a, dur):
    g = L.new_group()
    alpha(target, a, dur, group=g)
    return g


# ============================== golpes globales ==============================
def global_beats(shared):
    """Ecualizador y pulsos del cielo del drop 1 (la ciudad)."""
    banks = shared["eq_city"]
    hits = [(k, s) for k, s in drop_hits(32, 64) if k < 63.4]
    for k, s in hits:
        spawn(banks[4] if (s and int(k) % 8 == 0) else banks[int(k * 4) % 4], x=X(k))
    fire(bg_pulse(1.35, fout=0.3), [k for k, s in hits if s and int(k) % 2 == 0])
    note(32, "Neon City (drop 1)", "Golpes del drop", "El ecualizador salta con cada golpe",
         "El cielo late en los beats pares", "", "spawn + move + pulse")
    return 0
