"""ABISMO con la canción 80273 (190 BPM): el mismo viaje, con los toques acomodados a ESTA canción.

La canción alterna dos maneras de golpear (ver ab_song): en las partes A y C el golpe cae en los
beats pares; en las partes B todo va a contratiempo (33.5, 34.5...) y cada frase termina con un
descanso de seis beats. Cada escena toca donde suena la melodía y usa los descansos para viajar.

  -5- 32  cubo   MUELLE      A   el riff: 6, 8.5, 10, 11.5, 14...
  33- 64  cubo   ARRECIFE    B   2x desde que entra la batería
  64- 96  nave   ARRECIFE    B
  96-128  robot  NAUFRAGIO   A   un salto por golpe
 128-160  bola   NAUFRAGIO   A
 160-192  cubo   MEDUSAS     B   rebotes a contratiempo
 192-224  ovni   MEDUSAS     B   (el pulpo)
 224-242  cubo   FOSA        C   mini, géiseres
 242-258  nave   FOSA        C   2x
 258-290  ola    CAZADOR     C
 290-320  cubo   BALLENAS    B   0.5x; el ojo se abre en el descanso
 320-336  araña  CRISTAL     B   2x
 336-352  swing  CRISTAL     B
 352-376  cubo   ASCENSO     A
 376-398  nave   SUPERFICIE  A   3x
 398-430  cubo   AMANECER    lo más brillante de la canción y el cierre
"""
from __future__ import annotations

import ab_physics as ph
from ab_course import Course, mv
from ab_song import X, T, K, SPB


def mvs(k, beats, *a, **kw):
    """Movimiento cuya duración va en beats de escena (1.5 de los de esta canción)."""
    return mv(k, beats * 1.5, *a, **kw)


# ============================================================ -5-32: el muelle
def muelle(c: Course):
    c.click(3.5); c.under(3.5, 4.93, 1)
    c.click(6)
    s = c.land(1, until=8.5, role="crate")
    c.click(8.5)
    a = c.land(2, until=11.5, role="pier")
    c.click(11.5)
    b = c.land(2, until=14, role="pier")
    c.spikes(s["x1"] + 15, b["x1"] + 95)                      # agua con erizos debajo del muelle
    c.click(14)
    boat = c.land(1, until=18, role="boat", anim=[mv(15.5, 2.3, 0, 60, "sine")])
    c.click(18)
    up = c.land(4, until=20.7, role="pier", tail=3)           # el que no salta cae al camino de abajo
    c.spikes(boat["x1"] + 20, up["x1"] - 20)
    f = c.fork("bajo el techo")
    c.click(21)
    c.land(5, until=24.5, role="roof", lead=3, tail=5)
    c.click(24.5)
    c.land(4, until=27, role="pier", tail=3)

    def low(c):
        c.click(23.5)
        c.under(23.5, 24.93, 1)
        q = c.predict(k=24.2)
        c.coin(1, q.x, q.y + 6)
        c.pad(27.6, "yellow")
    c.click(27)
    c.land(3, until=29.5, role="pier")
    c.to(29.5)
    c.branch(f, low, 29.5)
    c.click(29.5)
    c.struct(c.predict(h=4).x - 40, 22, 4, role="sinkpier", anim=[mv(32, 3.6, 0, -120, "io")])
    c.to(33.5)


# ============================================================ 33-64: arrecife (2x)
def arrecife(c: Course):
    c.speed(33.5, 2)
    c.click(35.5); c.under(35.5, 36.93, 2)
    c.click(37.5)
    c.orb(38.5, "yellow")
    c.land(2, until=41.5, role="coral")
    c.click(41.5)
    c.land(3, until=43.2, role="coral")
    c.jelly(44.5, "yellow")
    c.land(3, until=47.5, role="coral", lead=1)
    c.click(47.5)
    c.orb(48.5, "blue")                                      # de cabeza, por debajo del arco
    c.land(9, until=54.5, role="arch")
    c.click(50.5)
    c.spikes(X(51.2) - 15, X(51.2) + 15, y=255, flip=True)
    c.click(52.5)
    c.spikes(X(53.2) - 15, X(53.2) + 15, y=255, flip=True)
    c.click(54.5)
    c.orb(55.5, "blue")
    c.land(2, until=57.5, role="coral")
    c.click(57.5)
    c.orb(58.5, "pink")
    c.land(3, until=62.6, role="coral")
    c.to(63.8)
    for a, b in ((38.4, 41), (43.1, 43.9), (45.2, 47), (48.5, 54), (56, 63)):
        c.hz(a, b, step=58)


# ============================================================ 64-96: arrecife en nave
def nave_arrecife(c: Course):
    c.portal(63.8, "ship")
    path = [(64, 150), (67.5, 100), (71, 200), (74.5, 110), (78, 150), (86, 150), (89.5, 205), (93, 105), (96, 80)]
    gap = [(64, 116), (67.5, 94), (74, 84), (76, 100), (78, 135), (84.5, 135), (87, 88), (90, 72), (96, 70)]
    c.cave(65.2, 95.6, path, gap, role="reef")
    c.struct(X(79.9), 13, 6, depth=2, role="island", solid_all=True)
    f = c.fork("por debajo de la isla")
    c.fly(95.4, [(64, 150), (67.5, 100), (71, 200), (74, 138), (77.6, 232), (83.8, 232), (86.5, 165), (89.5, 205), (93, 108), (96, 80)])
    c.branch(f, lambda c: (c.coin(2, X(81.6), 62), c.fly(86.5, [(64, 150), (67.5, 100), (71, 200), (74.5, 115), (78.6, 65), (83.8, 65), (86.5, 165)])), 86.5)


# ============================================================ 96-128: el barco hundido (robot)
def naufragio(c: Course):
    c.speed(96, 1)
    c.portal(96.05, "robot")
    c.click(98, 3, "saltito"); c.under(98, 98.9, 1, small=True)
    c.click(100, 17, "salto alto")
    c.land(3, until=102, role="deck")
    c.click(102, 10, "medio")
    c.land(5, until=103.3, role="deck")                     # se acaba la cubierta: caes al casco
    c.to(106)
    c.click(106, 3, "saltito"); c.under(106, 106.9, 1, small=True)
    mast = 9
    c.click(108, 17, "salto alto")
    c.land(3, until=110.5, role="mast", anim=[mvs(105, 1.5, 0, -mast * 30, "in")], shift=mast)
    c.spikes(X(109.35), X(111.4))
    c.click(110.5, 8, "medio")
    c.land(4, until=112, role="deck", lead=3)
    c.click(112, 14, "salto alto")
    c.land(6, until=114, role="deck")
    c.click(114, 5, "medio")
    c.land(5, until=116, role="deck")
    c.to(118)
    c.click(118, 3, "saltito"); c.under(118, 118.9, 1, small=True)
    c.click(120, 17, "salto alto")
    c.land(3, until=122, role="deck")
    c.click(122, 3, "saltito")
    c.land(3, until=124, role="deck", lead=2)
    c.click(124, 14, "salto alto")
    c.land(5, until=126, role="deck")
    c.to(128)
    c.hz(101, 103.6, step=48)
    c.hz(111.6, 116.6, step=48)
    c.hz(121.2, 126.4, step=48)


def bola(c: Course):
    c.portal(128, "ball")
    c.click(130, 2, "sube")
    c.hz(131, 133.4)
    c.click(133, 2, "baja")
    c.land(4, until=135, role="plank", hang=False)
    c.hz(134.2, 135.2, h=8, up=True)
    c.click(135, 2, "sube")
    c.click(137, 2, "baja")
    c.hz(138, 140.2, h=8, up=True)
    c.click(138.5, 2, "sube")
    c.land(3, until=140, role="plank")
    c.click(140, 2, "baja")
    c.hz(139.1, 139.8)
    c.click(142, 2, "sube")
    c.hz(143, 144.6)
    c.click(144, 2, "baja")
    c.land(2, until=148, role="lift", hang=False, anim=[mvs(145.5, 1.4, 0, 90, "sine")])
    c.click(148, 2, "sube")
    c.hz(145, 147.2, h=8, up=True)
    c.click(150, 2, "baja")
    c.land(5, until=152, role="plank", hang=False)
    c.hz(148, 153.4)
    c.click(152, 2, "sube")
    c.click(154, 2, "baja")
    c.hz(155, 157.4, h=8, up=True)
    c.click(156, 2, "sube")
    c.land(3, until=158, role="plank")
    c.click(158, 2, "baja")
    c.to(160)


# ============================================================ 160-192: jardín de medusas (cubo)
def medusas(c: Course):
    c.portal(159.9, "cube")
    # La melodía toca 161.5-170.5, descansa, y vuelve a tocar 177.5-186.5: dos cadenas de rebotes, y en el descanso te lleva una manta.
    # (nota, qué, ajuste): medusas = pads (ajuste = más ancha); "o-" = burbujas para tocar en el aire (ajuste = cuadros adelante)
    rebotes(c, (161.5, "yellow", 1), (162.5, "o-red", 2), (164.5, "pink", 0), (165.5, "o-red", 1), (167.5, "pink", 0),
            (168.5, "o-yellow", 0), (169.5, "pink", 1), (170.5, "o-pink", 1))
    c.land(3, until=175.4, role="manta", lead=3, tail=2, anim=[mvs(172.9, 1.6, 0, -60, "sine")])
    rebotes(c, (177.5, "yellow", 0), (178.5, "o-red", 2), (180.5, "pink", 0), (181.5, "o-pink", 0), (182.5, "yellow", 1),
            (184.5, "o-pink", 0), (185.5, "pink", 1), (186.5, "o-yellow", 2))
    c.hz(162.2, 174.6, step=74)
    c.hz(178.4, 187.8, step=74)
    c.to(191.8)


def rebotes(c: Course, *lista):
    for k, kind, var in lista:
        if kind.startswith("o-"):
            c.orb(k, kind[2:], ahead=var)
        else:
            c.jelly(k, kind, wide=var)


def sube(k, cells=3, beats=1.8, early=1.35):
    """Animación de una columna de abajo que emerge y queda lista antes de que llegues."""
    return [(T(-6), 0.0, 0, -30.0 * cells, "io", None), mv(k - early - beats, beats, 0, 30.0 * cells, "io")]


def baja(k, cells=3, beats=1.8, early=1.35):
    return [(T(-6), 0.0, 0, 30.0 * cells, "io", None), mv(k - early - beats, beats, 0, -30.0 * cells, "io")]


def ovni(c: Course):
    c.portal(191.8, "ufo")
    c.taps((193.5, 194.5, 195.5, 196.5, 197.5, 199.5, 200.5, 201.5, 203.5, 205.5, 207.5, 208.5, 210.5, 211.5, 213.5, 214.5, 215.5, 217.5,
            218.5, 219.5, 221.5), 224)
    c.pillar(195.0, 1, above=36, role="tentacle")
    c.pillar(198.2, 2, below=34, role="anemone", anim_lo=sube(198.2, 3))
    c.pillar(199.7, 1, above=34, role="tentacle")
    c.pillar(202.3, 2, below=36, role="anemone")
    c.pillar(203.7, 1, above=32, role="tentacle")
    c.pillar(206.1, 1, below=32, role="anemone")
    c.pillar(207.7, 2, above=32, role="tentacle", anim_hi=baja(207.7, 4))
    c.pillar(210.6, 1, above=34, role="tentacle")
    c.pillar(212.2, 2, below=32, role="anemone", anim_lo=sube(212.2, 3))
    c.pillar(213.7, 2, above=32, role="tentacle", anim_hi=baja(213.7, 4))
    c.pillar(216.2, 1, below=34, role="anemone")
    c.pillar(220.2, 2, below=36, role="anemone", anim_lo=sube(220.2, 4))
    c.pillar(221.7, 1, above=34, role="tentacle")


# ============================================================ 224-242: la fosa (cubo mini, géiseres)
def fosa(c: Course):
    c.portal(223.9, "cube")
    c.size(224.4, True)
    c.click(226); c.under(226, 227.08, 1)
    c.click(228)
    c.land(1, until=230, role="vent", lead=3, tail=3, anim=[mv(229.0, 0.9, 0, 90, "out")], geyser=229.0)
    c.click(230)
    c.land(5, until=232, role="basalt", lead=3, tail=2)
    c.click(232)
    c.land(5, until=234, role="basalt", lead=3, tail=3)
    c.click(234)
    c.land(3, until=236, role="vent", lead=4, tail=3, anim=[mv(235.0, 0.9, 0, 90, "out")], geyser=235.0)
    c.hz(231, 241.4)
    c.click(236)
    c.orb(236.75, "yellow")
    c.land(7, until=238, role="basalt", lead=3, tail=3)
    c.click(238)                                             # la corriente te pega al techo de roca
    c.orb(238.7, "blue")
    c.land(11, until=240.6, role="overhang", lead=4, tail=2, hang=True)
    c.click(240)
    c.orb(240.75, "green")
    c.land(6, until=242.2, role="basalt", lead=4, tail=0)
    c.to(241.9)


def nave_fosa(c: Course):
    c.speed(242, 2)
    c.size(241.8, False)
    c.portal(242.1, "ship")
    g = [(242, 160), (244, 165), (246, 88), (248.6, 212), (250, 200), (252, 95), (254, 205), (256, 95), (257, 120), (258, 165)]
    c.fly(257.4, g)
    for k, n, lo, hi, al, ah in ((244, 1, None, 50, None, 0), (246, 2, None, 46, None, 4), (247.4, 1, 50, None, 0, None),
                                 (248.6, 3, 46, None, 4, None), (250.3, 1, 52, 52, 0, 0), (252, 2, 50, 48, 2, 4),
                                 (254, 3, 46, 54, 4, 0), (256, 3, None, 46, None, 5)):
        c.pillar(k, n, below=lo, above=hi, role="column", tip=False, anim_lo=sube(k, al) if al else None,
                 anim_hi=baja(k, ah) if ah else None)


# ============================================================ 258-290: el cazador (ola)
def cazador(c: Course):
    c.speed(258, 1)
    c.portal(258.05, "wave")
    c.wave((258.5, 260, 261, 262, 262.5, 263, 264, 265.5, 267, 268, 269, 270, 271.5, 272, 272.5), 273.9)
    c.speed(273.95, 2)
    c.wave((275, 276, 276.5, 277, 278, 279.5, 281, 282, 282.5, 283, 284, 285, 286, 286.5, 287, 288, 289), 289.7)
    # abierto con colmillos -> pasillo -> colmillos -> pasillo rápido -> mandíbulas que se cierran
    for k, n, lo, hi, al, ah in ((260, 1, 40, None, 0, 0), (261, 1, None, 40, 0, 0), (262, 1, 40, None, 0, 0), (264, 2, None, 42, 0, 3),
                                 (265.5, 2, 44, None, 4, 0), (267, 2, None, 42, 0, 4), (271.5, 2, None, 42, 0, 4), (273.6, 1, 40, None, 0, 0),
                                 (275, 1, None, 42, 0, 0), (276, 1, 42, None, 0, 0), (278, 2, None, 44, 0, 4), (284, 2, None, 44, 0, 4),
                                 (285, 2, 44, None, 4, 0), (286, 1, None, 44, 0, 0), (288, 2, 44, None, 4, 0), (289, 2, None, 46, 0, 4)):
        c.pillar(k, n, below=lo, above=hi, role="fang", anim_lo=sube(k, al, early=.9) if al else None,
                 anim_hi=baja(k, ah, early=.9) if ah else None)
    c.follow(268, 270.8, [(268, 66), (268.8, 54), (270, 54), (270.8, 66)], role="trench", quant=1)
    c.follow(279.6, 283.2, [(279.6, 80), (280.4, 60), (282.4, 60), (283.2, 80)], role="trench", quant=1)


# ============================================================ 290-320: ballenas (0.5x)
def ballenas(c: Course):
    c.speed(289.95, 0.5)
    c.portal(289.9, "cube")
    c.land(2, until=292.5, role="turtle", anim=[mv(290.7, 1.7, 0, 60, "sine")])
    c.click(292.5)
    w = c.land(5, until=299.5, role="whale", tail=1, anim=[mvs(293.8, 1.6, 0, 30, "sine"), mvs(296.4, 1.8, 0, -60, "sine")])
    c.click(295.5); c.barn(295.5, w, dk=.68)
    c.click(297.5); c.barn(297.5, w, dk=.68)
    c.to(299.5)
    f = c.fork("la perla y la almeja")
    c.click(299.5)
    c.orb(300.5, "yellow")
    c.land(6, until=303.5, role="turtle", lead=7, anim=[mvs(301.8, 1.0, 0, 30, "sine")])
    c.click(303.5)
    c.land(8, until=306.5, role="turtle", lead=4)
    c.click(306.5)
    c.land(8, until=309.5, role="turtle", lead=4, tail=1, anim=[mvs(307.9, 1.8, 0, -90, "sine")])
    c.click(309.5)
    fin = c.land(5, until=312.5, role="turtle", lead=3, tail=6)
    c.to(312.5)

    # camino del fondo: te dejas caer, tocas la perla (orbe) y la almeja suelta la moneda
    def fondo(c):
        c.click(302.5); c.under(302.5, 303.93, 1)
        c.orb(303.25, "toggle", event="perla")
        q = c.predict(k=306.25)
        c.item(ph.COIN, q.x, q.y + 110, coin=3, anim=[mvs(0, 1.4, 0, -110, "io", ev="perla")], role="clam")
        c.click(307.5)
        q = c.predict(h=1)
        n = int((fin["x0"] - q.x + 34) // 30)
        c.struct(fin["x0"] - 30 * n, n, 1, role="turtle", anim=[mvs(309.2, 1, 0, 120, "sine")])
    c.branch(f, fondo, 312.5)
    c.click(312.5)
    m = c.land(5, until=317, role="manta", lead=4, tail=3, anim=[mvs(313.2, 1.1, 0, -60, "sine")])
    c.click(315.5); c.barn(315.5, m, dk=.68)
    c.to(320)
    c.hz(313.4, 317.4, step=66)


# ============================================================ 320-336: cristal (araña, 2x)
def cristal(c: Course):
    c.speed(320, 2)
    c.portal(320.4, "spider")
    pasos = ((321.5, 5), (323.5, 0), (324.5, 7), (325.5, 3), (327.5, 8), (328.5, 1), (329.5, 6), (330.5, 2), (332, 7), (334, 4))
    for (k, h), (k2, _) in zip(pasos, pasos[1:] + ((335.7, 0),)):
        c.tele(k, h, k2)
    for a, b in ((322.1, 323.0), (325.9, 327.1), (330.9, 331.6), (332.4, 333.1)):
        c.hz(a, b)
    c.to(335.7)


# ============================================================ 336-352: cristal (swing)
def swing(c: Course):
    c.portal(335.8, "swing")
    c.taps((337, 338.5, 339.5, 340.5, 342, 343.5, 344.5, 345.5, 347, 348, 349, 350.5), 351.8)
    for k, n, lo, hi, al, ah in ((337.6, 2, None, 46, 0, 0), (339.3, 1, 70, None, 0, 0), (341.1, 2, 46, None, 4, 0), (342.7, 2, None, 42, 0, 3),
                                 (344.1, 1, 56, 62, 0, 0), (346, 3, 46, None, 4, 0), (347.8, 1, None, 42, 0, 0), (349.6, 3, None, 42, 0, 5),
                                 (351.2, 1, 44, None, 0, 0)):
        c.pillar(k, n, below=lo, above=hi, role="shard", anim_lo=sube(k, al) if al else None,
                 anim_hi=baja(k, ah) if ah else None)


# ============================================================ 352-376: el ascenso (cubo, corrientes)
def arma(k, cells=5):
    """La plataforma sube desde abajo y encaja justo antes de que caigas en ella."""
    return [(T(-6), 0.0, 0, -30.0 * cells, "io", None), mvs(k - 2.85, 1.5, 0, 30.0 * cells, "out")]


def ascenso(c: Course):
    c.portal(351.85, "cube")
    c.click(354)
    c.under(354, 356.4, 6)
    c.orb(354.75, "dash", hold=20, angle=32)                 # mantener: la corriente te lleva
    c.to(356)
    c.land(4, until=358, role="coral2", anim=arma(356))
    c.click(358)
    c.orb(359, "yellow")
    c.land(6, until=361, role="coral2", anim=arma(360))
    c.click(361)
    c.orb(361.75, "dash", hold=24, angle=-15)
    c.to(363)
    c.land(4, until=365.5, role="coral2", anim=arma(363.4))
    c.click(365.5)
    c.orb(366.25, "green")
    c.land(9, until=368.5, role="arch2", tail=5)
    c.click(368.5)
    c.orb(369.25, "dash", hold=20, angle=-14)
    c.orb(370.75, "blue")
    c.land(3, until=372.5, role="coral2", anim=arma(371.2))
    c.click(372.5)
    c.land(2, until=374.6, role="coral2", anim=arma(373.4))
    c.pad(374.6, "yellow", h=2)
    c.hz(356.5, 374.8, step=60)
    c.to(375.7)


# ============================================================ 376-398: a la superficie (nave 3x)
def superficie(c: Course):
    c.speed(376, 3)
    c.portal(376, "ship")
    g = [(376, 165), (378, 215), (380.4, 90), (383, 210), (385.2, 100), (387, 170), (389.2, 82), (391.6, 215), (393.6, 110), (395.8, 205), (398, 150)]
    c.cave(377.8, 385.8, g, [(376, 150), (378, 146), (379.2, 112), (380.6, 96), (383, 96), (385.8, 84)], role="reef2", quant=2)
    c.fly(385.8, g)
    c.fly(397.5, g)
    for k, n, lo, hi, al, ah in ((387.6, 2, 62, 62, 3, 3), (389.2, 3, None, 60, 0, 4), (390.4, 1, 72, 72, 0, 0),
                                 (391.8, 3, 74, None, 4, 0), (393.8, 2, None, 62, 0, 3), (395.8, 3, 62, None, 4, 0)):
        c.pillar(k, n, below=lo, above=hi, role="reef2", tip=False, anim_lo=sube(k, al) if al else None,
                 anim_hi=baja(k, ah) if ah else None)


# ============================================================ 398-430: amanecer (cubo)
def amanecer(c: Course):
    c.speed(398, 1)
    c.portal(398, "cube")
    c.land(1, until=402, role="boat")
    c.click(402)
    c.land(2, until=404.5, role="buoy", lead=5, anim=[mvs(403.1, .5, 0, -10, "sine"), mvs(403.8, .6, 0, 10, "sine")])
    c.click(404.5)
    c.land(3, until=406.6, role="pier2", lead=5)
    c.jelly(407.9, "yellow", role="lily")
    c.land(4, until=411, role="pier2")
    c.click(411)
    c.orb(412, "pink")
    c.land(5, until=414, role="pier2")
    c.click(414)
    s = c.land(5, until=418.5, role="boat", anim=[mvs(414.6, 1.1, 0, -60, "sine")])
    c.click(416.5); c.barn(416.5, s, dk=.68)
    c.click(418.5)
    c.land(1, until=422, role="boat", lead=5)
    c.click(422); c.under(422, 423.43, 1)
    c.click(424); c.under(424, 425.42, 2)
    c.click(426)
    c.land(1, until=429.3, role="pier2", lead=5, tail=0)
    c.to(429.2)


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
