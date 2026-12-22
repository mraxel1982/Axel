"""Cómo entran a escena las plataformas de ABISMO.

En vez de que el juego las desvanezca en la orilla, cada cosa se arma por partes frente al jugador:
los postes salen del agua, las tablas caen una por una al ritmo, los corales se abren, los cristales
se juntan como un vidrio que se rompe al revés.

Reglas que se cumplen solas:
- La caja de choque NO se mueve: solo se anima el dibujo.
- Toda pieza queda en su lugar por lo menos SETTLE segundos antes de que llegues a ella.
- Los tiempos caen en la rejilla de la canción (cuartos u octavos de beat).
Cada pieza guarda su punto de partida en su propia posición, así basta un trigger para traerla.
"""
from __future__ import annotations

import math

from ab_kit import *  # noqa: F401,F403
from ab_kit import rng
from gdlevel import ELASTIC_OUT  # noqa: F401
import ab_kit as AK
import ab_song
import ab_sync as SY

# Los tiempos de las entradas están escritos en beats de la primera canción (0.48 s). Con otra canción se usa un
# "beat local" que dura casi lo mismo pero cae exacto en su rejilla: 3 octavos de la de 190 BPM (0.47 s).
R = 1.0 if SONG == "close" else 1.5
SPB = ab_song.SPB * R
FINE = 1.0 if SONG == "close" else 4 / 3    # un cuarto de beat pasa a ser un octavo de la canción (1/3 de beat local)


def X(k):
    return ab_song.X(k * R)


def K(x):
    return ab_song.K(x) / R


def sec(b):
    return b * SPB


def speed_at(k):
    return ab_song.speed_at(k * R)


def zone(k):
    """Beat local -> beat de escena: en qué parte del viaje va."""
    return ab_song.scene_of(k * R)


def scene_loop(maker, k0, k1):
    return AK.scene_loop(maker, k0 * R, k1 * R)

SETTLE = .42 if SONG == "close" else .24                        # segundos que la pieza lleva quieta cuando llegas
AHEAD = 418.0                       # unidades que se ven delante del jugador (zoom 1)
FINAL: dict[int, tuple] = {}        # id(objeto) -> (objeto, x, y, escala x, escala y) ya en su lugar
LOG: list[tuple] = []               # (beat inicio, beat fin, x izquierda, qué) para las revisiones
W = 1.05                            # empalme


def grid(k, step=.25):
    step *= FINE
    return math.ceil(k / step - 1e-6) * step


def slot(x, step=.25, ahead=AHEAD):
    """Beat en que algo en x asoma por la derecha de la pantalla, llevado a la rejilla."""
    return grid(K(x - ahead), step)


def sky(y):
    """Cuánto hay que subir algo que está en y para que espere escondido arriba de la pantalla."""
    return 372.0 - y


def under(y):
    """Cuánto hay que bajarlo (negativo) para que espere escondido bajo el suelo."""
    return -(y + 52.0)


def quarter(k):
    """Ancho de un cuarto de beat a la velocidad de ese momento (lo que mide una tabla)."""
    from ab_song import VEL
    return VEL[speed_at(k)] * SPB / 4 * FINE


def _news(i0):
    return [o for o in L.objects[i0:] if o.get(36) != 1]


PELIGRO = SETTLE if SONG == "close" else .5     # los peligros se ven quietos medio segundo antes de que llegues
INICIO = .05 if SONG == "close" else ab_song.K(8) / R      # lo más temprano que puede empezar algo


def _latest(objs, beats, settle=None):
    """Último beat en que puede empezar para quedar quieta a tiempo."""
    left = 1e9
    for o in objs:
        _, x, _, sx, sy = FINAL[id(o)] if id(o) in FINAL else (o, o[2], 0, o.get(128, 1), o.get(129, 1))
        w, h = HALF_SIZE.get(o[1], (15, 15))
        a = math.radians(o.get(6, 0))
        left = min(left, x - abs(w * sx * math.cos(a)) - abs(h * sy * math.sin(a)))
    return K(left) - (settle or SETTLE) / SPB - beats, left


HALF_SIZE = {1764: (4, 4), 1202: (15, 1.5), 1836: (7.5, 7.5), 1888: (8, 8), 1886: (8, 8), 1887: (8, 8)}   # los brillos cuentan por su centro


def _keep(objs):
    for o in objs:
        FINAL.setdefault(id(o), (o, o[2], o[3], o.get(128, 1), o.get(129, 1)))


VIAJES: dict[int, tuple] = {}       # grupo de una pieza que llega -> (dx, dy) desde donde viene


def montar(objs, piezas, x, y, up=True):
    """Lo que va encima de una plataforma llega montado en el pedazo que tiene debajo (x, y = punto de apoyo)."""
    mejor = None
    for o in piezas:
        gs = [g for g in o.get(57, ()) if g in VIAJES]
        if not gs or id(o) not in FINAL:
            continue
        _, ox, oy, sx, sy = FINAL[id(o)]
        w, h = HALF_SIZE.get(o[1], (15, 15))
        orilla = oy + h * abs(sy) * (1 if up else -1)
        d = max(0, abs(ox - x) - w * abs(sx)) + abs(orilla - y)
        if mejor is None or d < mejor[0]:
            mejor = (d, gs)
    if mejor is None or mejor[0] > 12:
        return False
    _keep(objs)
    dx, dy = (sum(VIAJES[g][i] for g in mejor[1]) for i in (0, 1))
    for o in objs:
        o[57] = list(o.get(57, [])) + mejor[1]
        o[2], o[3] = round(o[2] + dx, 2), round(o[3] + dy, 2)
    return True


class part:
    """with part(dx, dy, k): lo que se dibuje adentro llega desde (dx, dy) a partir del beat k.

    ease_x distinto de ease: la pieza viaja en curva (dos movimientos a la vez)."""

    def __init__(self, dx=0.0, dy=0.0, k=0.0, beats=.6, ease=BACK_OUT, ease_x=None, free=False, what="", settle=None):
        self.a = (dx, dy, k, beats, ease, ease_x, free, what)
        self.settle = settle

    def __enter__(self):
        self.i0 = len(L.objects)
        return self

    def __exit__(self, et, *_):
        if et:
            return False
        dx, dy, k, beats, ease, ease_x, free, what = self.a
        beats *= SY.FAST
        objs = _news(self.i0)
        if not objs:
            return False
        _keep(objs)
        last, left = _latest(objs, beats, self.settle)
        k = SY.on_hit(k, beats, ease, 1e9 if free else last, R)
        if not free:
            k = min(k, last)
        k = max(k, INICIO)
        LOG.append((k, k + beats, left, what or "pieza", free))
        g = self.g = L.new_group()
        for o in objs:
            o[57] = list(o.get(57, [])) + [g]
            o[2], o[3] = round(o[2] + dx, 2), round(o[3] + dy, 2)
        VIAJES[g] = (dx, dy)
        x = max(P0, X(k))
        if ease_x is None or not dx or not dy:
            move(g, -dx, -dy, sec(beats), x=x, easing=ease)
        else:
            move(g, -dx, 0, sec(beats), x=x, easing=ease_x)
            move(g, 0, -dy, sec(beats), x=x, easing=ease)
        return False


class grow:
    """with grow(cx, cy, k): lo de adentro crece desde el punto (cx, cy) (parejo, sin deformarse)."""

    def __init__(self, cx, cy, k=0.0, beats=.55, ease=BACK_OUT, s0=.08, free=False, groups=None, what="", settle=None):
        self.a = (cx, cy, k, beats, ease, s0, free, groups or [], what)
        self.settle = settle

    def __enter__(self):
        self.i0 = len(L.objects)
        return self

    def __exit__(self, et, *_):
        if et:
            return False
        cx, cy, k, beats, ease, s0, free, groups, what = self.a
        beats *= SY.FAST
        objs = _news(self.i0)
        if not objs:
            return False
        _keep(objs)
        last, left = _latest(objs, beats, self.settle)
        k = SY.on_hit(k, beats, ease, 1e9 if free else last, R)
        if not free:
            k = min(k, last)
        k = max(k, INICIO)
        LOG.append((k, k + beats, left, what or "brote", free))
        g, ga = L.new_group(), L.new_group()
        for o in objs:
            o[57] = list(o.get(57, [])) + [g]
            o[2], o[3] = round(cx + (o[2] - cx) * s0, 3), round(cy + (o[3] - cy) * s0, 3)
            o[128], o[129] = round(o.get(128, 1) * s0, 4), round(o.get(129, 1) * s0, 4)
        put(1764, cx, cy, C_HIDE, sx=.2, sy=.2, layer=B5, z=-60, groups=[ga] + list(groups))
        scale(g, ga, 1 / s0, sec(beats), x=max(P0, X(k)), easing=ease)
        return False


class lit:
    """with lit(k): una luz apagada que titila y se prende en el beat k."""

    def __init__(self, k, flicker=True):
        self.k, self.flicker = k, flicker

    def __enter__(self):
        self.i0 = len(L.objects)
        return self

    def __exit__(self, et, *_):
        if et:
            return False
        objs = _news(self.i0)
        if not objs:
            return False
        g = L.new_group()
        for o in objs:
            o[57] = list(o.get(57, [])) + [g]
        k = max(.1, self.k)
        alpha(g, 0, 0, x=P0)
        alpha(g, 1, .03, x=max(P0 + 1, X(k)))
        if self.flicker:
            alpha(g, .15, .05, x=max(P0 + 2, X(k + .12)))
            alpha(g, 1, .12, x=max(P0 + 3, X(k + .27)))
        return False


def splash(x, k, h=54.0, spread=26.0, ch=C_FOAM, n=2, layer=B1, z=9, size=(3, 8), y=-14.0):
    """Gotas que saltan y caen: empiezan y terminan escondidas bajo la línea del suelo."""
    if k < .1:
        return
    for i in range(n):
        g = L.new_group()
        d = -1 if i % 2 else 1
        for j in range(3):
            r = rng.uniform(*size)
            oval(x + d * rng.uniform(1, 9), y + rng.uniform(-12, 4), r, r * 1.15, ch, layer=layer, z=z, groups=[g])
        hh, tt = h * rng.uniform(.7, 1.15), rng.uniform(.2, .27)
        move(g, d * spread * .5, hh, tt, x=X(k), easing=SINE_OUT)
        move(g, d * spread * .5, -hh - 30, tt * 1.3, x=X(k) + tt * 1.03 * (X(k + 1) - X(k)) / SPB, easing=EASE_IN)


def puff(x, y, k, n=4, r=(26, 70), size=(5, 13), ch=C_BUB, layer=B1, z=8, rise=0.0, groups=None):
    """Nubecita de burbujas o polvo que se abre en un golpe y se apaga."""
    g = [L.new_group() for _ in range(n)]
    for i, gg in enumerate(g):
        a = 2 * math.pi * (i + rng.uniform(0, .6)) / n
        for _ in range(2):
            d = rng.uniform(*size)
            oval(x + rng.uniform(-8, 8), y + rng.uniform(-6, 6), d, d, ch, layer=layer, z=z, groups=[gg] + list(groups or []), hd=i % 2 == 1)
        rr = rng.uniform(*r)
        alpha(gg, 0, 0, x=P0)
        alpha(gg, 1, .02, x=X(k))
        move(gg, rr * math.cos(a), rr * math.sin(a) + rise, .5, x=X(k), easing=SINE_OUT)
        alpha(gg, 0, .34, x=X(k + .3))


# ============================== revisiones ==============================
def report():
    late = [e for e in LOG if not e[4] and K(e[2]) - e[1] < SETTLE / SPB - .01]
    unseen = [e for e in LOG if e[1] < K(e[2] - 470) and e[2] > 700]
    start = [e for e in LOG if e[0] < .1]
    print(f"  entradas {len(LOG)}: tarde {len(late)}, terminan antes de verse {len(unseen)}, ya puestas al empezar {len(start)}")
    if late:
        raise SystemExit(f"piezas que terminan de llegar cuando ya estás encima: {late[:4]}")
    return unseen


def _inside_piece(o, fin, px, py):
    """¿El punto (px, py) queda dentro del dibujo de esta pieza ya colocada?"""
    _, x, y, sx, sy = fin
    a = math.radians(o.get(6, 0))
    dx, dy = px - x, py - y
    lx, ly = dx * math.cos(a) - dy * math.sin(a), dx * math.sin(a) + dy * math.cos(a)
    lx, ly = lx / sx, ly / sy
    if o.get(4):
        lx = -lx
    if o.get(5):
        ly = -ly
    oid = o[1]
    if oid == 211:
        return abs(lx) <= 15 and abs(ly) <= 15
    if oid == 693:
        return abs(lx) <= 15.5 and abs(ly) <= 15.5 and ly <= lx + .6
    if oid == 1764:
        return lx * lx + ly * ly <= 16.5
    if oid == 1837:
        return abs(lx) <= 15 and abs(ly) <= 15 and math.hypot(lx - 15, ly + 15) <= 30
    if oid == 1202:
        return abs(lx) <= 15 and abs(ly) <= 1.5
    return False


def check_cover(c, roles_free=("jelly", "clam", "lily")):
    """Lo que choca debe verse: cada caja del recorrido tiene que estar cubierta por su dibujo."""
    ok_ch = [o for o in L.objects if o.get(36) != 1 and o.get(134) == 1 and o[1] in (211, 693, 1764, 1837, 1202) and not see_through(o.get(21))
             and o.get(21) != C_HIDE and o.get(24) in (B1, B2, T1)]
    cells = {}
    for o in ok_ch:
        f = FINAL.get(id(o), (o, o[2], o[3], o.get(128, 1), o.get(129, 1)))
        r = {211: 21.3, 693: 21.3, 1764: 5.7, 1837: 21.3, 1202: 15.1}[o[1]] * max(f[3], f[4])
        for cx in range(int((f[1] - r) // 60), int((f[1] + r) // 60) + 1):
            cells.setdefault(cx, []).append((o, f, r))
    bad = []
    for it in c.world.items:
        if it["id"] != 1 or it.get("role") in roles_free:
            continue
        g = set(it["fg"])
        for ax, ay in ((-10, 11), (10, 11), (0, 0), (-10, -10), (10, -10)):
            px, py = it["fx"] + ax, it["fy"] + ay
            if not it["fg"] and not 3 < py < 312:
                continue
            for o, f, r in cells.get(int(px // 60), ()):
                if abs(f[1] - px) <= r and abs(f[2] - py) <= r and g <= set(o.get(57, ())) and (g or not ANIMATED & set(o.get(57, ()))) \
                        and _inside_piece(o, f, px, py):
                    break
            else:
                bad.append((round(K(it["x"]), 2), it["x"], it["y"], ax, ay, it.get("role")))
    # y cada pico también: por lo menos su base tiene que verse
    for it in c.world.items:
        if it["id"] not in (8, 39, 103, 392):
            continue
        d = -1 if it.get("flip") else 1
        for ax, ay in ((0, -8), (0, -3), (5, -10), (-5, -10), (0, -12)):
            px, py = it["fx"] + ax, it["fy"] + ay * d
            if any(abs(f[1] - px) <= r and abs(f[2] - py) <= r and _inside_piece(o, f, px, py) for o, f, r in cells.get(int(px // 60), ())):
                break
        else:
            bad.append((round(K(it["x"]), 2), it["x"], it["y"], "pico", it.get("role")))
    return bad


ANIMATED: set[int] = set()          # grupos de las cajas que se mueven con el recorrido (los llena ab_look)
