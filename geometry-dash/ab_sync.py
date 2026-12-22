"""Sincronía y tensión de la versión de la canción 80273 (ABISMO ORBIT V2).

Todo sale de la medición de la canción (ab_song.acc: qué tan fuerte pega cada corchea):
- las entradas de las plataformas TERMINAN en un golpe, no empiezan en él (ver on_hit);
- al caer en una plataforma, ésta destella y cede un poco; al dejarla, el piso se derrumba detrás del jugador;
- el agua, la vida y la lava laten con cada golpe según su fuerza, y la cámara da un empujoncito en los más fuertes;
- antes de cada parte nueva la imagen se cierra y se oscurece, y en el golpe se abre de sopetón.
Nada de esto mueve las cajas de choque.
"""
from __future__ import annotations

import bisect

import ab_song
from ab_kit import *  # noqa: F401,F403
from ab_kit import rng
import ab_kit as AK
import remaster_kit as RK
from gdlevel import T4
from ab_song import VEL, acc, speed_at as spd

C_VIG, C_STREAK = 96, 97
OFF = SONG == "close"

# ============================== entradas que terminan en un golpe ==============================
FAST = 1.0 if OFF else .74          # con esta canción todo llega más rápido
REACH = {BACK_OUT: .37, BOUNCE_OUT: .364, EXPO_OUT: .36, ELASTIC_OUT: .12, SINE_OUT: .8}    # fracción en que la pieza toca su lugar por primera vez


def on_hit(k, beats, ease, last, r):
    """Beat local de inicio para que la pieza llegue a su lugar en el golpe más fuerte que tenga cerca. r: beats por beat local."""
    if OFF:
        return k
    f = REACH.get(ease, .9) * beats * r
    arr, best = k * r + f, None
    j = int((arr - .2) * 2)
    for q in range(j, j + 5):
        t = q / 2
        if t < arr - .2 or (t - f) / r > last + .02:
            continue
        s = acc(t) - 1.1 * abs(t - arr)
        if best is None or s > best[0]:
            best = (s, t)
    return k if best is None else (best[1] - f) / r


# ============================== plataformas: caída, golpe y derrumbe ==============================
PARTS: list[tuple] = []             # (plataforma, sus dibujos)


def register(s, i0):
    if not OFF:
        PARTS.append((s, [o for o in L.objects[i0:] if o.get(36) != 1]))


def _touch(c, s):
    """x donde el jugador cae sobre la plataforma y x donde la deja (None si nunca la pisa)."""
    xs = _touch.xs
    if not xs:
        xs.extend(t[0] for t in c.trace)
    i, j = bisect.bisect_left(xs, s["x0"] - 14), bisect.bisect_right(xs, s["x1"] + 14)
    top = s["top"] * 30.0
    on = []
    for q in range(i, min(j, len(xs))):
        x, y, mode, g = c.trace[q]
        yy = top if not s["anim"] else None
        d = (y - yy) * (1 if g > 0 else -1) if yy is not None else None
        if d is not None and 6 < d < 15.6 and q and abs(c.trace[q - 1][1] - y) < .6:
            on.append(x)
    return (on[0], on[-1]) if on else (None, None)


_touch.xs = []
FALL = {"pier", "pier2", "crate", "roof", "plank", "deck", "coral", "coral2", "arch", "arch2", "crystal", "boat", "buoy", "sinkpier", "island", "overhang"}


TRAMOS = {"pier", "pier2", "crate", "roof", "plank", "crystal", "sinkpier"}


def react(c, last_k=424.0):
    """Cada plataforma responde: destella y cede al caer, y se derrumba por tramos cuando ya pasaste."""
    import ab_enter as EN
    n_hit = n_fall = 0
    for s, objs in PARTS:
        if not objs:
            continue
        xa, xb = _touch(c, s)
        d = -1 if s["hang"] else 1
        if xa is not None and s["role"] not in ("jelly", "lily"):
            g = L.new_group()
            for o in objs:
                o[57] = list(o.get(57, [])) + [g]
            v = VEL[spd(ab_song.K(xa))]
            trig(1006, xa, k51=g, k52=1, k45=0, k46=.03, k47=.24, k48=1, k49=hsv(s=.82, v=1.42))
            move(g, 0, -4 * d, .05, x=xa, easing=SINE_OUT)
            move(g, 0, 4 * d, .16, x=xa + .055 * v, easing=SINE_IN_OUT)
            n_hit += 1
        if s["role"] not in FALL or ab_song.K(s["x1"]) > last_k:
            continue
        # lo que está hecho de tablas o cristales se cae por tramos, cuando el jugador ya dejó cada uno; lo demás, entero
        m = max(1, round((s["x1"] - s["x0"]) / 84)) if s["role"] in TRAMOS else 1
        alto = max([EN.FINAL.get(id(o), (o, 0, o[3]))[2] for o in objs] + [s["top"] * 30.0])
        w = (s["x1"] - s["x0"]) / m
        seg_ = [[] for _ in range(m)]
        for o in objs:
            fx = EN.FINAL.get(id(o), (o, o[2]))[1]
            seg_[min(m - 1, max(0, int((fx - s["x0"]) / w)))].append(o)
        for i, os_ in enumerate(seg_):
            if not os_:
                continue
            g = L.new_group()
            for o in os_:
                o[57] = list(o.get(57, [])) + [g]
            xr = s["x0"] + w * (i + 1)
            x = max(xr, xb or 0) + 20 if i == m - 1 else xr + 20
            move(g, 0, -(min(alto, 520) + 110), .46 + .05 * (i % 3), x=x, easing=EASE_IN)
            n_fall += 1
    print(f"  plataformas que responden al caer {n_hit}, tramos que se derrumban {n_fall}")


# ============================== el agua, la luz y la cámara laten con la canción ==============================
# (beat, zoom, beats que tarda): cerrado = tensión, abierto de golpe = entra la parte nueva
CAMERA = [(-3.9, 1.1, 2), (5, 1.0, 5), (14, .97, .8), (29.5, 1.2, 3.8), (33.5, .92, .5), (60.5, 1.05, 3), (64, .95, .5), (90.5, 1.07, 3.2), (94, .98, .5),
          (124.5, 1.07, 3.3), (128, .94, .5), (155, 1.08, 4.6), (160, .96, .6), (188.5, 1.07, 3.2), (192, .92, .5), (218.6, 1.13, 5), (224, .96, .5),
          (238, 1.05, 3.6), (242, .92, .5), (254.5, 1.05, 3.2), (258, .95, .5), (270.5, 1.04, 3.2), (274, .88, .5), (286.3, 1.04, 3.4), (290, .97, .6),
          (300, .92, 4), (310.5, 1.02, 3), (314.5, 1.24, 4.8), (320, .92, .4), (332.5, 1.04, 3.2), (336, .92, .5), (348, 1.08, 3.7), (352, .93, .4),
          (372, 1.05, 3.6), (376, .84, .6), (394, .95, 3.6), (398, .92, .5), (410, 1.0, 3), (418, .94, 4)]
DROPS = (33.5, 64, 94, 128, 160, 192, 224, 242, 258, 274, 290, 320, 336, 352, 376, 398, 414)     # aquí entra algo nuevo
NAVES = ((64, 96), (242, 290), (336, 352), (376, 398))      # donde hay que medir bien: la cámara casi no brinca


# Partes con techo (nave, bola, ovni, ola, araña, swing). El juego dibuja el techo y el piso FIJOS en la pantalla: si la
# cámara se aleja, el nivel se encoge pero el techo no, y todo lo que cuelga de él queda flotando más abajo. Ahí el zoom es 1.
TECHOS = ((63.8, 96), (128, 160), (191.8, 224), (242, 290), (319.95, 352), (376, 398))


def _in(k, spans):
    return any(a <= k < b for a, b in spans)


def _camara():
    out = [t for t in CAMERA if not _in(t[0], TECHOS)]
    for a, b in TECHOS:
        out.append((a, 1.0, .5))
        if not any(abs(t[0] - b) < .01 for t in out):
            out.append((b, .98, .5))
    return sorted(out)


def camera():
    pasos = _camara()
    for k, z, b in pasos:
        zoom(z, sec(b), ab_song.X(k), easing=EASE_OUT if b < 1 else SINE_IN_OUT)
    last = -9.0
    for q in range(0, 836):
        k = q / 2
        if acc(k) < 7 or k - last < 2:
            continue
        i = max((j for j, t in enumerate(pasos) if t[0] <= k), default=0)
        ka, z, b = pasos[i]
        nxt = pasos[i + 1][0] if i + 1 < len(pasos) else 999
        if _in(k, TECHOS):
            continue
        if k < ka + b + .1 or k + 1 > nxt:                   # la cámara va en camino: no se le interrumpe
            continue
        p = 1.012 if _in(k, NAVES) else 1.03
        zoom(round(z * p, 3), .03, ab_song.X(k), easing=EASE_OUT)
        zoom(z, .22, ab_song.X(k) + 1 + .035 * VEL[spd(k)], easing=SINE_OUT)
        last = k
    for k in DROPS:
        shake(3, .2, ab_song.X(k))
    for q in range(0, 836):                                  # los golpes más secos, con un temblorcito
        k = q / 2
        if acc(k) == 8 and all(abs(k - d) > 3 for d in DROPS) and not _in(k, NAVES) and q % 4 == 0:
            shake(1.5, .1, ab_song.X(k))


def beats():
    """Cada corchea late según su fuerza: el agua con los golpes, la vida con la melodía, la luz cálida con los graves."""
    n = 0
    for q in range(-2, 836):
        k = q / 2
        x = ab_song.X(k)
        if x < P0 + 2:
            continue
        a, m, g = acc(k), acc(k, "melodia"), acc(k, "graves")
        if a >= 5:
            RK.pulse_hsv(C_TOP, hsv(s=.92, v=round(1.12 + .07 * (a - 4), 2)), .01, .02, .2, x=x)
            n += 1
        if a >= 7:
            RK.pulse_hsv(BG, hsv(s=.95, v=round(1.1 + .06 * (a - 6), 2)), .01, .02, .2, x=x)
            n += 1
        if m >= 6:
            RK.pulse_hsv(C_LIFE if q % 4 < 2 else C_LIFE2, hsv(s=.78, v=1.36), .01, .03, .22, x=x)
            n += 1
        if g >= 6 or (a >= 6 and k < 30):
            RK.pulse_hsv(C_WARM, hsv(s=.8, v=1.4), .01, .03, .26, x=x)
            n += 1
        if a >= 7 and spd(k) >= 2:
            RK.pulse_hsv(C_HAZ, hsv(s=.7, v=1.35), .01, .02, .2, x=x)
            n += 1
    print(f"  latidos con la canción {n}")


# ============================== tensión ==============================
def tension(scene_layer):
    """Orillas que se oscurecen: cierran antes de cada parte y laten como un corazón en la fosa."""
    L.set_channel(C_VIG, (3, 5, 16), 1, False)
    L.set_channel(C_STREAK, WHITE, .5, True, copy=C_TOP, hsv=hsv(s=.4))
    lay = scene_layer("orillas", 0, 330, enter="none", exit="stay", drop=0)
    g = L.new_group()
    for rel, w in ((-46, 330), (762, 210)):
        for yy in (-40, 120, 280, 440):
            glow(lay.bx(rel), yy, w, 330, C_VIG, layer=T4, z=58, groups=[lay.g, g], fixed=True)
    alpha(g, 0, 0, x=P0)

    def va(k, v, b):
        alpha(g, v, sec(b), x=ab_song.X(k))
    for d in DROPS:                                          # se cierra... y se abre en el golpe
        if d in (414, 398):
            continue
        n = 3.2 if d != 320 else 5.2
        va(d - n, .8 if d in (33.5, 224, 320, 352) else .55, n - .1)
        va(d, .12 if 224 <= d < 290 else 0, .35)
    for k in range(226, 238, 2):                             # corazón: tu-tum
        va(k, .6, .08)
        va(k + .12, .25, .3)
        va(k + .5, .6, .08)
        va(k + .62, .12, .9)
    for k in range(260, 270, 2):
        va(k, .45, .08)
        va(k + .12, .12, .8)
    # rayas de velocidad: burbujas que se estiran cuando el nivel acelera
    for i, (a, b) in enumerate(((34, 63), (128.3, 157), (242.3, 257), (274.3, 289), (376.3, 397.5))):
        ls = scene_layer(f"rayas {i}", ab_song.Hit(a), ab_song.Hit(b), enter="cut", exit="cut")
        gs = [L.new_group() for _ in range(3)]
        for j in range(12):
            y = 14 + 292 * ((j * 7) % 12 + rng.uniform(.1, .9)) / 12
            ln = rng.uniform(60, 130)
            xx = ls.bx(820 + rng.uniform(0, 240))
            rect(xx, y, xx + ln, y + rng.uniform(1.2, 2.4), C_STREAK, layer=B4, z=5, **ls.plane(gs[j % 3]).kw(), hd=True)
        per = .62 if b < 300 else .46
        for j, gg in enumerate(gs):
            AK.scene_loop(lambda x, gg=gg, j=j: RK.flow(gg, -1250, 0, per + .11 * j, delay=.13 * j, kick_x=x), a, b)


# ============================== lo que te persigue en la subida ==============================
def chase(scene_layer, octo_arm):
    """352-376: el pulpo regresa por ti. Sus brazos entran por la izquierda y dan un zarpazo en cada golpe fuerte."""
    lay = scene_layer("persecución", ab_song.Hit(351), ab_song.Hit(380), enter="cut", exit="cut")
    ink = L.new_group()
    for yy in (0, 90, 180, 270, 360):
        glow(lay.bx(-60 + 14 * (yy % 4)), yy, 330, 230, C_VIG, layer=B4, z=6, **lay.plane(ink).kw())
    arms = [([(-150, 226), (-70, 252), (10, 246), (78, 214), (132, 214), (170, 244), (150, 274), (122, 262)], 62, -7),
            ([(-150, 120), (-60, 146), (20, 128), (92, 134), (150, 118), (186, 138), (178, 170), (150, 166)], 66, -5),
            ([(-150, 18), (-70, 30), (4, 22), (70, 48), (126, 36), (158, 60), (142, 88), (116, 76)], 62, -7)]
    hits = [k / 2 for k in range(706, 751) if acc(k / 2) >= 7]
    gs = []
    for pts, w0, z in arms:
        g = L.new_group()
        wave = [L.new_group() for _ in range(5)]
        i0 = len(L.objects)
        octo_arm(lay, 0, pts, w0, z, (g,), wave)
        for o in L.objects[i0:]:
            o[2] = round(o[2] - 300, 2)
        for q, w_ in enumerate(wave):
            AK.scene_loop(lambda x, w_=w_, q=q: bob(w_, (2, 4, 7, 10, 13)[q], sec(2), dx=(.5, 1, 2, 3, 4)[q], delay=sec(.12) * q, kick_x=x), 352, 378)
        gs.append(g)
    for o in L.objects:
        if ink in o.get(57, ()) and o.get(36) != 1:
            o[2] = round(o[2] - 200, 2)
    X_ = ab_song.X
    move(ink, 200, 0, sec(4), x=X_(352), easing=SINE_OUT)
    for i, g in enumerate(gs):
        move(g, 170 + 14 * i, 0, sec(1.6), x=X_(352 + .5 * i), easing=BACK_OUT)
    pos = 0
    for n, k in enumerate(h for h in hits if h >= 354.5 or h == 354):
        i = (1, 0, 2)[n % 3]
        move(gs[i], 118, 0, .09, x=X_(k), easing=EASE_OUT)           # zarpazo justo en el golpe
        move(gs[i], -100, 0, sec(1.6), x=X_(k + .5), easing=SINE_IN_OUT)
        pos += 1
    for i, g in enumerate(gs):                               # la nave sale disparada: ya no te alcanza
        move(g, -520, 40 * (i - 1), .55, x=X_(376), easing=EASE_IN)
    move(ink, -520, 0, .6, x=X_(376), easing=EASE_IN)
    print(f"  persecución: {pos} zarpazos en {hits}")


def build(c, scene_layer, octo_arm):
    react(c)
    camera()
    beats()
    tension(scene_layer)
    chase(scene_layer, octo_arm)
