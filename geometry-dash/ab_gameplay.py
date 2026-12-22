"""ABISMO: el recorrido completo (solo lo que se toca). Cada función es una escena.

 0-32   cubo   MUELLE      cajas, un bote que sube con la ola, camino por arriba o por abajo
 32-48  cubo   ARRECIFE    2x: orbes, pads y un tramo de cabeza bajo un arco de coral
 48-64  nave   ARRECIFE    cueva con curvas largas y una roca en medio: arriba o abajo
 64-80  robot  NAUFRAGIO   saltos de distinta altura, caída al casco, palanca que abre la compuerta
 80-96  bola   NAUFRAGIO   cambia entre piso, techo y tablas; una tabla sube con la bola encima
 96-112 cubo   MEDUSAS     rebota de medusa en medusa, con burbujas para alcanzar la siguiente
112-128 ovni   MEDUSAS     medusas que suben y bajan
128-144 cubo   FOSA        mini: los géiseres levantan las rocas contigo encima
144-160 nave   FOSA        2x: columnas que se abren justo cuando llegas
160-192 ola    CAZADOR     persecución; a la mitad acelera a 2x
192-224 cubo   BALLENAS    0.5x: viajas en el lomo de las ballenas
224-240 araña  CRISTAL     2x: repisas a distinta altura
240-256 swing  CRISTAL
256-272 cubo   ASCENSO     corrientes (orbes de impulso) y clímax
272-288 nave   ASCENSO     3x hacia la superficie
288-318 cubo   AMANECER    boyas y botes, tranquilo
"""
from __future__ import annotations

import ab_physics as ph
from ab_course import Course, mv
from ab_song import X, T, K, SPB


# ============================================================ 0-32: el muelle
def muelle(c: Course):
    c.click(6); c.under(6, 6.95, 1)
    c.click(8)
    s = c.land(1, until=10, role="crate")
    c.click(10)
    a = c.land(2, until=13, role="pier")
    c.click(13)
    b = c.land(2, until=15, role="pier")
    c.spikes(s["x1"] + 15, b["x1"] + 95)                      # agua con erizos debajo del muelle
    c.click(15)
    boat = c.land(1, until=18, role="boat", anim=[mv(16.1, 1.6, 0, 60, "sine")])
    c.click(18)
    up = c.land(4, until=20, role="pier", tail=3)             # el que no salta cae al camino de abajo
    c.spikes(boat["x1"] + 20, up["x1"] - 20)
    f = c.fork("bajo el techo")
    c.click(20)
    c.land(5, until=22, role="roof", lead=3, tail=5)
    c.click(22)
    c.land(4, until=24, role="pier", tail=3)
    # camino de abajo: si no saltas, caes al agua bajita, pasas por debajo del techo y una boya
    # te regresa arriba

    def low(c):
        c.click(21.5)
        c.under(21.5, 22.45, 1)
        q = c.predict(k=21.95)
        c.coin(1, q.x, q.y + 6)
        c.pad(24.35, "yellow")
    c.click(24)
    c.land(3, until=26, role="pier")
    c.to(26)
    c.branch(f, low, 26)
    c.click(26)
    c.struct(c.predict(h=4).x - 40, 28, 4, role="sinkpier", anim=[mv(28.4, 2.9, 0, -120, "io")])
    c.to(32)


# ============================================================ 32-48: arrecife (2x)
def arrecife(c: Course):
    c.speed(32, 2)
    c.click(33); c.under(33, 33.95, 2)
    c.click(34)
    c.orb(34.72, "yellow")
    c.land(2, until=36, role="coral")
    c.click(36)
    a = c.land(3, until=37, role="coral")
    c.jelly(37.9, "pink")
    c.land(3, until=40, role="coral", lead=1)
    c.click(39.5)
    c.orb(39.95, "blue")                                    # de cabeza, por debajo del arco
    arch = c.land(9, until=43.6, role="arch")
    c.click(41)
    c.to(42)
    c.click(42)
    c.spikes(X(41.45) - 15, X(41.45) + 15, y=255, flip=True)
    c.click(43)
    c.orb(43.5, "blue")
    c.land(2, until=45, role="coral")
    c.click(45)
    c.orb(45.5, "pink")
    c.land(3, until=47, role="coral")
    c.click(47)
    c.to(47.8)
    _erizos_arrecife(c)


def _erizos_arrecife(c):
    for a, b in ((35.6, 37.4), (38.4, 40.2), (41, 43.4), (44.6, 47.4)):
        c.hz(a, b, step=58)


def nave_arrecife(c: Course):
    c.portal(47.8, "ship")
    path = [(48, 150), (50, 105), (52, 190), (54, 120), (56, 150), (60, 150), (62, 200), (64, 75)]
    gap = [(48, 110), (50, 75), (54, 72), (55.5, 100), (56.5, 135), (59, 135), (60.5, 85), (62, 72), (64, 70)]
    c.cave(48.6, 63.8, path, gap, role="reef")
    c.struct(X(56.4), 14, 6, depth=2, role="island", solid_all=True)
    f = c.fork("por debajo de la isla")
    c.fly(63.6, [(48, 150), (50, 105), (52, 190), (54, 125), (56.3, 232), (58.8, 232), (60, 170), (62, 200), (64, 80)])
    c.branch(f, lambda c: (c.coin(2, X(57.6), 62), c.fly(60, [(48, 150), (50, 105), (52, 190), (54, 120), (56, 65),
                                                             (58.8, 65), (60, 170)])), 60)


# ============================================================ 64-80: el barco hundido (robot)
def naufragio(c: Course):
    c.speed(64, 1)
    c.portal(64.05, "robot")
    c.to(66)
    c.click(66, 3, "saltito"); c.under(66, 66.6, 1, small=True)
    c.click(67, 17, "salto alto")
    c.land(3, until=69, role="deck")
    c.click(69, 10, "medio")
    c.land(5, until=70.4, role="deck")                      # se acaba la cubierta: caes al casco
    c.to(71.6)
    c.click(72, 3, "saltito"); c.under(72, 72.6, 1, small=True)
    mast = 9
    c.click(73, 17, "salto alto")
    c.land(3, until=75, role="mast", anim=[mv(71, 1.5, 0, -mast * 30, "in")], shift=mast)
    c.spikes(X(73.9), X(75.4))
    c.click(75, 8, "medio")
    c.land(4, until=76.5, role="deck", lead=3)
    c.click(76.5, 14, "salto alto")
    c.land(6, until=78, role="deck")
    c.click(78, 5, "medio")
    c.land(5, until=79, role="deck")
    c.to(80)
    c.hz(67.9, 70.9, step=48)
    c.hz(76, 79.3, step=48)


def bola(c: Course):
    c.portal(80, "ball")
    c.hz(82.75, 84.3)
    c.click(82, 2, "sube")
    c.click(84, 2, "baja")
    c.land(4, until=85.5, role="plank", hang=False)
    c.hz(84.75, 85.6, h=8, up=True)
    c.click(85.5, 2, "sube")
    c.click(87, 2, "baja")
    c.hz(87.6, 89.2, h=8, up=True)
    c.click(88, 2, "sube")
    c.land(3, until=89, role="plank")
    c.click(89, 2, "baja")
    c.hz(88.35, 88.85)
    c.click(90, 2, "sube")
    c.hz(90.7, 91.6)
    c.to(91.2)
    c.click(91.5, 2, "baja")
    c.land(2, until=93.5, role="lift", hang=False, anim=[mv(92.3, 1.3, 0, 90, "sine")])
    c.click(93.75, 2, "sube")
    c.hz(92.0, 93.2, h=8, up=True)
    c.click(94.5, 2, "baja")
    c.land(5, until=95.9, role="plank", hang=False)
    c.hz(93.8, 96.4)
    c.to(96)


# ============================================================ 96-112: jardín de medusas (cubo)
def medusas(c: Course):
    c.portal(95.9, "cube")
    for k, kind in ((96.5, "pink"), (97.25, "o-pink"), (98, "yellow"), (99, "o-yellow"), (100, "pink"),
                    (101, "o-red"), (102, "pink"), (103, "o-yellow"), (104, "yellow"), (105, "o-pink"),
                    (106, "yellow"), (107, "o-yellow"), (108, "pink"), (109, "o-red"), (110, "pink"),
                    (111, "o-yellow")):
        if kind.startswith("o-"):
            c.orb(k, kind[2:], ahead=2 if k in (101, 103, 109, 111) else 0)      # burbuja: tocar en el aire
        else:
            c.jelly(k, kind, wide=1 if k in (102, 110) else 0)       # tras la burbuja roja, una medusa más grande
    c.hz(96.7, 112.2, step=74)
    c.to(111.8)


def sube(k, cells=3, beats=1.2, early=0.9):
    """Animación de una columna de abajo que emerge y queda lista antes de que llegues."""
    return [mv(k - early - beats, beats, 0, 0, "io")] if cells == 0 else \
        [(T(-5), 0.0, 0, -30.0 * cells, "io", None), mv(k - early - beats, beats, 0, 30.0 * cells, "io")]


def baja(k, cells=3, beats=1.2, early=0.9):
    return [(T(-5), 0.0, 0, 30.0 * cells, "io", None), mv(k - early - beats, beats, 0, -30.0 * cells, "io")]


def ovni(c: Course):
    c.portal(111.8, "ufo")
    c.taps((112.6, 113.25, 114, 115, 116, 117.25, 118.5, 119.25, 120, 120.75, 121.5, 123, 124.5, 125.25,
            126, 127), 128)
    c.pillar(113.3, 1, above=34, role="tentacle")
    c.pillar(114.55, 1, below=28, role="anemone")
    c.pillar(116.6, 2, above=30, role="tentacle", anim_hi=baja(116.6, 3))
    c.pillar(117.8, 1, below=30, role="anemone")
    c.pillar(118.8, 1, above=30, role="tentacle")
    c.pillar(120.4, 2, below=28, role="anemone", anim_lo=sube(120.4, 3))
    c.pillar(122.1, 1, below=36, role="anemone")
    c.pillar(124.1, 2, above=30, role="tentacle", anim_hi=baja(124.1, 4))
    c.pillar(125.7, 1, below=34, role="anemone")
    c.pillar(126.7, 1, above=34, role="tentacle")


# ============================================================ 128-144: la fosa (cubo mini, géiseres)
def fosa(c: Course):
    c.portal(127.9, "cube")
    c.size(128.3, True)
    c.to(129.4)
    c.click(130); c.under(130, 130.72, 1)
    c.click(131)
    c.land(1, until=132.5, role="vent", lead=3, tail=3, anim=[mv(131.75, 0.65, 0, 90, "out")], geyser=131.75)
    c.click(132.5)
    c.land(5, until=134, role="basalt", lead=3, tail=2)
    c.hz(133, 137.2)
    c.click(133.5)
    c.land(5, until=134.5, role="basalt", lead=3, tail=3)
    c.click(134.5)
    c.land(3, until=136, role="vent", lead=4, tail=3, anim=[mv(135.3, 0.65, 0, 90, "out")], geyser=135.3)
    c.click(136)
    c.orb(136.5, "yellow")
    c.land(6, until=138, role="basalt", lead=3, tail=3)
    c.click(138)                                            # la corriente te pega al techo de roca
    c.orb(138.45, "blue")
    c.land(10, until=140.9, role="overhang", lead=4, tail=2, hang=True)
    c.click(139.5)
    c.under(139.5, 140.2, 1, y=285, flip=True)
    c.click(140.5)
    c.orb(140.95, "green")
    c.land(5, until=144.1, role="basalt", lead=4, tail=0)
    c.to(143.9)


def nave_fosa(c: Course):
    c.speed(144, 2)
    c.size(143.8, False)
    c.portal(144.1, "ship")
    g = [(144, 160), (145, 170), (146.7, 85), (148.6, 215), (149.6, 200), (151, 95), (152.4, 200), (153.4, 215),
         (154.8, 85), (155.6, 80), (157.2, 220), (158, 215), (160, 95)]
    c.fly(159.5, g)
    for k, n, lo, hi, al, ah in ((145.6, 1, None, 50, None, 0), (146.6, 2, None, 46, None, 4), (147.7, 1, 50, None, 0, None),
                                 (148.7, 3, 46, None, 4, None), (149.9, 1, 52, 52, 0, 0), (151, 2, 50, 48, 2, 4),
                                 (152.3, 1, 50, None, 0, None), (153.3, 3, 46, None, 4, None), (154.2, 1, 54, 54, 0, 0),
                                 (155.2, 3, None, 46, None, 5), (156.3, 1, 54, 54, 0, 0), (157.4, 3, 46, 56, 5, 0),
                                 (159, 2, None, 50, None, 3)):
        c.pillar(k, n, below=lo, above=hi, role="column", tip=False, anim_lo=sube(k, al) if al else None,
                 anim_hi=baja(k, ah) if ah else None)


# ============================================================ 160-192: el cazador (ola)
def zigzag(k, *durs):
    out = [k]
    for d in durs:
        k += d
        out.append(round(k, 3))
    return out


def cazador(c: Course):
    c.speed(160, 1)
    c.portal(160.05, "wave")
    c.wave(zigzag(160.25, .75, .5, 1, 1, .5, .75, 1.25, 1, .5, .5, .5, .5, .25, .25, .25, .25, 1, .5, .25, .75, .5,
                  .5, .75, .75), 175.85)
    c.speed(175.95, 2)
    c.wave(zigzag(177, .5, .5, 1, .75, .25, .5, .5, .5, .75, .75, .5, .5, 1, .5, .5, .5, .5, .5, .5, .75, .75, .5, .75, .5, .25), 191.7)
    # abierto con colmillos -> pasillo -> colmillos -> pasillo rápido -> mandíbulas que se cierran
    for k, n, lo, hi, al, ah in ((161, 1, 40, None, 0, 0), (161.5, 1, None, 40, 0, 0), (162.5, 2, 44, None, 3, 0),
                                 (163.5, 1, None, 40, 0, 0), (164.75, 2, None, 40, 0, 3), (166, 2, 44, None, 4, 0),
                                 (171, 2, 40, None, 3, 0), (172.5, 1, None, 36, 0, 0), (173.4, 1, 36, None, 0, 0),
                                 (174.25, 1, 36, None, 0, 0), (175, 2, None, 40, 0, 3),
                                 (183.5, 2, 44, None, 4, 0), (184, 2, None, 44, 0, 4), (185, 2, 44, None, 5, 0),
                                 (185.5, 1, None, 44, 0, 0), (186.5, 1, None, 44, 0, 0), (187.5, 2, None, 44, 0, 4),
                                 (188.75, 3, None, 44, 0, 4), (189.5, 1, 44, None, 0, 0), (190.75, 2, 44, None, 4, 0)):
        c.pillar(k, n, below=lo, above=hi, role="fang", anim_lo=sube(k, al, early=.6) if al else None,
                 anim_hi=baja(k, ah, early=.6) if ah else None)
    c.follow(167.2, 170.4, [(167.2, 64), (168, 50), (170, 46), (170.4, 64)], role="trench", quant=1)
    c.follow(176.6, 182.8, [(176.6, 80), (177.5, 56), (182, 56), (182.8, 80)], role="trench", quant=1)


# ============================================================ 192-224: ballenas (0.5x, tranquilo)
def ballenas(c: Course):
    c.speed(191.95, 0.5)
    c.portal(191.9, "cube")
    c.land(2, until=195, role="turtle", anim=[mv(193.2, 1.5, 0, 60, "sine")])
    c.click(195)
    w = c.land(5, until=203, role="whale", tail=1, anim=[mv(196.4, 2, 0, 60, "sine"), mv(200.4, 2, 0, -90, "sine")])
    c.click(198); c.barn(198, w)
    c.click(200); c.barn(200, w)
    c.to(203)
    f = c.fork("la perla y la almeja")
    c.click(203)
    c.orb(203.65, "yellow")
    c.land(6, until=206, role="turtle", lead=7, anim=[mv(204.6, 1.2, 0, 30, "sine")])
    c.click(206)
    c.land(8, until=208, role="turtle", lead=4)
    c.click(208)
    c.land(8, until=210, role="turtle", lead=4, tail=1, anim=[mv(208.9, 2, 0, -90, "sine")])
    c.click(210)
    fin = c.land(5, until=212, role="turtle", lead=3, tail=6)
    c.to(212)

    # camino del fondo: te dejas caer, tocas la perla (orbe) y la almeja suelta la moneda
    def fondo(c):
        c.click(205.25); c.under(205.25, 206.15, 1)
        c.orb(205.75, "toggle", event="perla")
        q = c.predict(k=207.75)
        c.item(ph.COIN, q.x, q.y + 110, coin=3, anim=[mv(0, 1.4, 0, -110, "io", ev="perla")], role="clam")
        c.click(208.5)
        q = c.predict(h=1)
        n = int((fin["x0"] - q.x + 34) // 30)
        c.struct(fin["x0"] - 30 * n, n, 1, role="turtle", anim=[mv(209.65, 1, 0, 120, "sine")])
    c.branch(f, fondo, 212)
    c.click(212)
    m = c.land(5, until=221, role="manta", lead=4, tail=3,
               anim=[mv(212.9, 2.2, 0, 60, "sine"), mv(216.2, 4.3, 0, -120, "sine")])
    c.click(214.5)
    c.click(216); c.barn(216, m)
    c.click(218); c.barn(218, m)
    c.to(223)
    c.hz(212.7, 220.9, step=66)
    c.click(223); c.under(223, 223.9, 1)


# ============================================================ 224-240: cristal (araña, 2x)
def cristal(c: Course):
    c.speed(224, 2)
    c.portal(224.4, "spider")
    c.to(225)
    c.tele(225, 5, 226)
    c.tele(226, 0, 227)
    c.tele(227, 7, 227.75)
    c.tele(227.75, 3, 229)
    c.tele(229, 7, 230)
    c.tele(230, 1, 230.75)
    c.tele(230.75, 5, 231.5)
    c.tele(231.5, 0, 232.5)
    c.tele(232.5, 4, 233)
    c.tele(233, 1, 234)
    c.tele(234, 7, 235)
    c.tele(235, 4, 235.75)
    c.tele(235.75, 8, 237)
    c.tele(237, 2, 238)
    c.tele(238, 6, 239)
    c.tele(239, 3, 239.8)
    for a, b in ((225.45, 225.75), (227.45, 229.3), (232.65, 233.1), (234.45, 235.3), (236, 236.7), (238.4, 238.9)):
        c.hz(a, b)
    for a, b, h, up in ((226.35, 226.75, 8, True), (229.4, 229.6, 3, False), (231.2, 231.4, 1, False),
                        (233.35, 233.7, 8, True)):
        c.hz(a, b, h=h, up=up) if up else None
    c.to(239.8)


# ============================================================ 240-256: cristal (swing)
def swing(c: Course):
    c.portal(239.9, "swing")
    c.taps((240.75, 241.5, 242.5, 243.25, 244, 245, 246, 246.5, 247, 248, 249, 249.75, 250.5, 251.5, 252.25, 253,
            254, 255), 255.8)
    for k, n, lo, hi, al, ah in ((241.2, 1, None, 40, 0, 0), (242.6, 2, None, 44, 0, 3), (243.7, 1, 40, None, 0, 0),
                                 (245.7, 2, 54, None, 3, 0), (247.2, 1, 40, 40, 0, 0), (248.2, 3, 46, None, 4, 0),
                                 (249.6, 1, 44, 44, 0, 0), (251, 3, None, 44, 0, 4), (252.6, 1, None, 40, 0, 0),
                                 (253.4, 1, 36, None, 0, 0), (254.4, 2, None, 44, 0, 3)):
        c.pillar(k, n, below=lo, above=hi, role="shard", anim_lo=sube(k, al) if al else None,
                 anim_hi=baja(k, ah) if ah else None)


# ============================================================ 256-272: el ascenso (cubo, corrientes)
def ascenso(c: Course):
    c.portal(255.9, "cube")
    c.to(256.6)
    c.click(257)
    c.under(257, 258.6, 6)
    c.orb(257.5, "dash", hold=20, angle=32)                 # mantener: la corriente te lleva
    c.to(258.3)
    c.land(4, until=260, role="coral2", anim=arma(258.3))
    c.click(260)
    c.orb(260.7, "yellow")
    c.land(6, until=262, role="coral2", anim=arma(261.3))
    c.click(262)
    c.orb(262.5, "dash", hold=24, angle=-15)
    c.to(263.4)
    c.land(4, until=265, role="coral2", anim=arma(263.6))
    c.click(265)
    c.orb(265.5, "green")
    c.land(9, until=267, role="arch2", tail=5)
    c.click(267)
    c.orb(267.5, "dash", hold=20, angle=-14)
    c.orb(268.5, "blue")
    c.land(3, until=270, role="coral2", anim=arma(268.8))
    c.click(270)
    c.land(2, until=271, role="coral2", anim=arma(270.6))
    c.pad(271, "yellow", h=2)
    c.hz(258.7, 271.6, step=60)
    c.to(271.8)


def arma(k, cells=5):
    """La plataforma sube desde abajo y encaja justo antes de que caigas en ella."""
    return [(T(-5), 0.0, 0, -30.0 * cells, "io", None), mv(k - 1.9, 1.5, 0, 30.0 * cells, "out")]


# ============================================================ 272-288: a la superficie (nave 3x)
def superficie(c: Course):
    c.speed(272, 3)
    c.portal(272, "ship")
    g = [(272, 165), (273.4, 215), (275, 90), (276.8, 210), (278.3, 100), (279.6, 170), (281.5, 80), (283.5, 215),
         (285, 110), (286.5, 205), (288, 150)]
    c.cave(273.3, 279, g, [(272, 150), (273.4, 146), (274.2, 112), (275.2, 96), (277, 96), (279, 84)], role="reef2", quant=2)
    c.fly(279, g)
    c.fly(287.5, g)
    for k, n, lo, hi, al, ah in ((280.2, 2, 62, 62, 3, 3), (281.4, 3, None, 60, 0, 4), (282.6, 1, 72, 72, 0, 0),
                                 (283.6, 3, 74, None, 4, 0), (285, 2, None, 62, 0, 3), (286.4, 3, 62, None, 4, 0)):
        c.pillar(k, n, below=lo, above=hi, role="reef2", tip=False, anim_lo=sube(k, al) if al else None,
                 anim_hi=baja(k, ah) if ah else None)


# ============================================================ 288-318: amanecer (cubo, calma)
def amanecer(c: Course):
    c.speed(288, 1)
    c.portal(288, "cube")
    c.land(1, until=290.5, role="boat")
    c.click(290.5)
    c.land(2, until=292.5, role="buoy", lead=5, anim=[mv(291.3, .5, 0, -10, "sine"), mv(291.8, .7, 0, 10, "sine")])
    c.click(292.5)
    c.land(3, until=294, role="pier2", lead=5)
    c.jelly(294.8, "yellow", role="lily")
    c.land(4, until=297, role="pier2")
    c.click(297)
    c.orb(297.75, "pink")
    c.land(5, until=300, role="pier2")
    c.click(300)
    s = c.land(5, until=304.5, role="boat", anim=[mv(301.2, 3, 0, -90, "sine")])
    c.click(302.5); c.barn(302.5, s)
    c.click(304.5)
    c.land(1, until=306.5, role="boat", lead=5)
    c.click(306.5); c.under(306.5, 307.5, 1)
    c.click(308.5); c.under(308.5, 309.45, 2)
    c.click(310.5)
    c.land(1, until=318.1, role="pier2", lead=5, tail=0)
    c.to(318)


SECCIONES = (muelle, arrecife, nave_arrecife, naufragio, bola, medusas, ovni, fosa, nave_fosa, cazador, ballenas, cristal, swing, ascenso, superficie, amanecer)


def build(upto=99, tolerant=False):
    c = Course()
    for i, fn in enumerate(SECCIONES[:upto]):
        try:
            fn(c)
        except (RuntimeError, ValueError) as e:
            if not tolerant:
                raise
            print("ERROR en", fn.__name__, e)
            break
    return c


if __name__ == "__main__":
    import sys
    from ab_course import draw
    c = build(tolerant=True)
    print(draw(c, float(sys.argv[1]), float(sys.argv[2]), sys.argv[3]), [(round(K(x), 2), o) for x, o in c.p.log][-6:])
    print("portales sin tocar:", c.missed())
