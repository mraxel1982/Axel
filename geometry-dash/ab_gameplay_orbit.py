"""ABISMO con la canción 80273 (190 BPM), segunda versión: más rápido, más difícil y un toque por golpe.

La canción alterna dos maneras de golpear (ver ab_song): en las partes A y C el golpe cae en los
beats pares; en las partes B todo va a contratiempo (33.5, 34.5...) y cada frase termina con un
descanso de seis beats. Los toques van donde suena la melodía; los descansos preparan el siguiente golpe.

  -2- 33  cubo   MUELLE      A   1x y 2x; muelles que caen detrás de ti
  33- 64  cubo   ARRECIFE    B   3x, escaleras de coral
  64- 96  nave   ARRECIFE    B   3x, puertas y puntas al ritmo
  96-128  robot  NAUFRAGIO   A   2x
 128-160  bola   NAUFRAGIO   A   3x
 160-192  cubo   MEDUSAS     B   2x, rebotes a contratiempo
 192-224  ovni   MEDUSAS     B   3x (el pulpo)
 224-242  cubo   FOSA        C   2x en mini
 242-258  nave   FOSA        C   3x
 258-290  ola    CAZADOR     C   2x y 3x
 290-320  cubo   BALLENAS    B   2x; al abrirse el ojo, 0.5x
 320-352  araña y swing  CRISTAL  B   3x
 352-376  cubo   ASCENSO     A   3x, el pulpo te persigue
 376-398  nave   SUPERFICIE  A   4x
 398-430  cubo   AMANECER    3x y 2x hasta el cierre
"""
from __future__ import annotations

import ab_physics as ph
from ab_course import Course, mv
from ab_song import X, T, K, SPB, speed_at


def mvs(k, beats, *a, **kw):
    """Movimiento cuya duración va en beats de escena (1.5 de los de esta canción)."""
    return mv(k, beats * 1.5, *a, **kw)


MONEDA = 1.5                        # tamaño de las monedas (también crece lo que se puede tocar)
MONEDA1 = (2930, 58)


# ============================================================ -5-33: el muelle (1x; 2x desde el 14)
def muelle(c: Course):
    c.click(-1); c.under(-1, .43, 1)
    c.click(.5); c.under(.5, 1.93, 1)
    c.click(2); c.under(2, 3.43, 2)
    c.click(3.5); c.under(3.5, 4.93, 2)
    c.click(6)
    s = c.land(1, until=8.5, role="crate")
    c.click(8.5)
    c.land(3, until=10, role="pier")
    c.click(10)
    c.land(4, until=11.5, role="pier")
    c.click(11.5)
    c.land(4, until=13, role="pier")
    c.click(13)
    b = c.land(6, until=14, role="pier")
    c.spikes(s["x1"] + 15, b["x1"] + 60)                      # agua con erizos debajo del muelle
    c.to(13.8)
    c.speed(14, 2)                                           # aquí acelera
    c.click(14)
    boat = c.land(1, until=16.5, role="boat", anim=[mv(15.2, 2.0, 0, 30, "sine")])
    c.click(16.5)
    c.land(3, until=18, role="crate")
    c.click(18)
    c.land(5, until=19.5, role="pier", canto=True)
    c.click(19.5)
    up = c.land(6, until=21, role="pier", tail=3)             # el que no salta aquí cae al camino de abajo
    c.spikes(boat["x1"] + 20, up["x1"] - 20)
    f = c.fork("bajo el techo")
    c.click(21)
    c.land(8, until=22, role="roof", lead=3, tail=3)
    c.click(22)
    c.land(5, until=24.5, role="pier")

    def low(c):
        c.coin(1, MONEDA1[0], MONEDA1[1], s=MONEDA)          # en el hueco por donde caes, entre el toldo y el muelle
        c.click(23)
        c.under(23, 24.43, 1)
        c.click(25.5)
        c.under(25.5, 26.93, 1)
        c.pad(27.9, "red")
    c.click(24.5)
    c.land(5, until=26, role="pier", canto=True)
    c.click(26)
    c.land(6, until=27.5, role="pier", tail=4)
    c.click(27.5)
    c.land(5, until=29.5, role="pier", lead=2)
    c.to(29.5)
    c.branch(f, low, 29.5)
    c.click(29.5)
    c.struct(c.predict(h=5).x - 22, 18, 5, role="sinkpier", anim=[mv(31, 2.4, 0, -150, "in")])
    c.to(33.5)


# ============================================================ 33-64: arrecife (3x): escaleras de coral
def arrecife(c: Course):
    c.speed(33.5, 3)
    c.click(33.5)
    c.orb(34.5, "yellow")
    c.land(4, until=35.5, role="coral", lead=1, canto=True)
    c.click(35.5)
    c.orb(36.5, "blue")                                      # de cabeza: la escalera baja por el arco
    c.land(9, until=37.5, role="arch")
    c.click(37.5)
    c.land(7, until=38.5, role="arch")
    c.click(38.5)
    c.land(5, until=39.5, role="arch", canto=True)
    c.click(39.5)
    c.orb(40.5, "blue")
    c.land(1, until=41.5, role="coral", canto=True)
    c.click(41.5)
    c.orb(42.5, "pink")
    c.land(3, until=44.5, role="coral", canto=True)
    c.click(44.5)
    c.orb(45.5, "black")                                     # te clava al fondo
    c.to(46.5)
    c.click(46.5); c.under(46.5, 47.93, 3)
    c.click(48.5)
    c.land(2, until=49.5, role="coral")
    c.click(49.5)
    c.jelly(50.5, "pink", wide=1)
    c.orb(51.5, "pink")
    c.orb(52.5, "black")
    c.land(1, until=53.5, role="coral")
    c.click(53.5)
    c.land(3, until=54.5, role="coral")
    c.click(54.5)
    c.land(5, until=55.5, role="coral", canto=True)
    c.click(55.5, 3)
    c.orb(56, "pink", hold=4)
    c.land(5, until=57.5, role="coral", lead=4, canto=True)
    c.click(57.5)
    c.orb(58.5, "black")
    c.land(1, until=60.5, role="coral", canto=True)
    c.click(60.5)
    c.orb(61.5, "yellow")
    c.land(4, until=62.5, role="coral")
    c.click(62.5)
    c.to(63.8)
    for a, b in ((34.6, 36.8), (38, 40.3), (42.1, 42.9), (48.9, 52.3), (54.1, 58.6), (61.3, 63.6)):
        c.hz(a, b, step=58)


# ============================================================ 64-96: arrecife en nave (3x)
def dientes(c, k0, k1, role="coralgate", gap=35, n=1, tip=True, skip=()):
    """Un diente en cada curva del vuelo: abajo donde la nave toca fondo, arriba donde llega más alto."""
    for k, y, d in c.turns(k0, k1):
        if not any(a <= k <= b for a, b in skip):
            c.pillar(k, n, below=gap if d < 0 else None, above=gap if d > 0 else None, role=role, tip=tip)


def puertas(c, ks, role="coralgate", gap=44, n=1, tip=False, mueve=(), cells=3):
    """Una puerta en cada golpe: la cruzas justo cuando suena. mueve: las que se cierran de golpe frente a ti."""
    for k in ks:
        kw = {"anim_lo": sube(k, cells, .8, .9), "anim_hi": baja(k, cells, .8, .9)} if k in mueve else {}
        c.pillar(k, n, below=gap, above=gap, role=role, tip=tip, **kw)


def puntas(c, ks, role, gap=48, n=1):
    """Entre puerta y puerta, una punta sola del lado hacia donde vas: obliga a tocar en el golpe siguiente."""
    for k in ks:
        a, b = c.ys(k - .5, k + .5)
        arriba = c.ys(k + .1, k + .5)[1] > c.ys(k - .5, k - .1)[1]
        c.pillar(k, n, below=None if arriba else gap, above=gap if arriba else None, role=role)


def nave_arrecife(c: Course):
    c.portal(63.8, "ship")
    a = [(64.5, 150), (65.5, 165), (67.5, 100), (69.5, 185), (71.5, 110), (73.5, 170), (74.5, 180)]
    alto = [(75.5, 205), (76.5, 225), (77.5, 232), (78.5, 232), (80.5, 228), (81.5, 230), (82.5, 232), (83.5, 225)]
    b = [(84.5, 210), (86.5, 110), (87.5, 130), (88.5, 150), (89.5, 175), (91.5, 95), (92.5, 120), (93.5, 140), (94.5, 120)]
    c.struct(X(78.4), 13, 6, depth=1, role="island", solid_all=True)
    f = c.fork("por debajo de la isla")
    c.pilot(a + alto + b, 95.6, vend=-3)
    bajo = [(76.5, 120), (77.5, 84), (78.5, 80), (80.5, 84), (81.5, 84), (82.5, 88), (83.5, 110)]
    c.branch(f, lambda c: (c.coin(2, X(77.95), 90, s=MONEDA), c.pilot(a + bajo + [(84.5, 150), (86.5, 110)], 87.5)), 87.5)
    c.cave(65.2, 95.6, [(64, 150), (75, 150), (96, 140)], [(64, 135), (74, 122), (78, 144), (84, 144), (88, 122), (96, 122)], role="reef")
    dientes(c, 65, 76)
    puertas(c, (65.5, 69.5, 73.5), gap=20, tip=True)
    puertas(c, (86.5, 88.5), gap=34, tip=True, mueve=(88.5,))
    puertas(c, (91.5, 93.5), gap=20, tip=True, mueve=(93.5,))
    puntas(c, (84.5, 87.5), role="coralgate")                 # por aquí sale también el camino de la moneda: más ancho
    puntas(c, (67.5, 71.5, 74.5, 89.5, 92.5, 94.5), role="coralgate", gap=28)
    dientes(c, 85, 95, skip=((86.4, 87.6), (92, 92.9)))


# ============================================================ 96-128: el barco hundido (robot, 2x)
def naufragio(c: Course):
    c.speed(96, 2)
    c.portal(96.05, "robot")
    mast = 9
    # (golpe, cuadros que se mantiene, altura a la que caes, hasta cuándo, pieza)
    for k, hold, h, hasta, role in ((98, 4, 1, 99, "deck"), (99, 4, 2, 100, "deck"), (100, 12, 4, 102, "deck"), (102, 4, 5, 103, "deck"),
                                    (103, 4, 6, 104, "deck"), (104, 5, 5, 105.5, "deck"), (105.5, 5, 4, 107, "deck"), (107, 3, 1, 109, "deck"),
                                    (109, 17, 4, 112, "mast"), (112, 10, 6, 113.5, "deck"), (113.5, 5, 5, 115, "deck"), (115, 4, 6, 116, "deck"),
                                    (116, 3, 2, 118, "deck"), (118, 4, 3, 119, "deck"), (119, 4, 4, 120, "deck"), (120, 5, 3, 121.5, "deck"),
                                    (121.5, 5, 2, 123, "deck"), (123, 4, 3, 124, "deck"), (124, 4, 4, 125, "deck"), (125, 4, 5, 126, "deck")):
        c.click(k, hold, "salto alto" if hold > 9 else "saltito" if hold < 5 else "medio")
        kw = {"anim": [mv(107.6, 1.9, 0, -mast * 30, "in")], "shift": mast} if role == "mast" else {}
        c.land(h, until=hasta, role=role, tail=7, canto=hasta in (104, 105.5, 120, 121.5), **kw)
    c.click(126, 3, "saltito")
    c.to(128)
    c.hz(99.8, 127, step=52)


# ============================================================ 128-160: la bodega (bola, 3x)
def bola(c: Course):
    c.portal(128, "ball")
    c.speed(128, 3)
    c.to(129.5)
    # (golpe, altura a la que se pega): tres bloques en medio beat, cinco en uno
    pasos = [(129.5, 5), (131, 0), (132, 4), (133, 0), (134, 4), (135, 1), (136, 6), (137.5, 3), (139, 7), (140, 3), (141, 7), (142, 2), (144, 6),
             (145.5, 3), (147, 7), (148, 3), (149, 7), (150, 4), (151, 8), (152, 3), (153.5, 6), (155, 2), (156, 6), (157, 2), (158, 5), (159, 0)]
    for (k, h), (k2, _) in zip(pasos, pasos[1:] + [(160.4, 0)]):
        c.click(k, 2, "sube" if c.p.g > 0 else "baja")
        if 0 < h < 8:
            c.land(h, until=k2, role="plank", hang=c.p.g < 0, tail=7, lead=5,
                   canto=k2 in (136, 137.5, 140, 142, 145.5, 148, 150, 152, 153.5, 157))
    c.to(159.9)
    c.hz(134.8, 157.8, step=60)
    c.hz(129.6, 151.2, h=8, up=True, step=60)
    c.hz(152.8, 158.8, h=8, up=True, step=60)


# ============================================================ 160-192: jardín de medusas (cubo, 2x)
def medusas(c: Course):
    c.portal(159.9, "cube")
    c.speed(160, 2)
    # medusas = pads (rebotas sin tocar); "o-" = burbujas que se tocan en el aire (ajuste = cuadros adelante)
    c.click(161.5)
    rebotes(c, (162.5, "pink", 1), (163.5, "o-pink", 0), (164.5, "pink", 1), (165.5, "o-black", 0))
    c.land(1, until=166.5, role="coral")
    c.click(166.5)
    rebotes(c, (167.5, "yellow", 1), (168.5, "o-pink", 0), (169.5, "o-black", 0))
    c.land(1, until=170.5, role="coral", lead=5, canto=True)
    c.click(170.5)
    c.land(1, until=172.5, role="coral", canto=True)
    c.click(172.5)
    c.land(3, until=173.5, role="coral")
    c.click(173.5)
    c.land(5, until=174.5, role="coral", canto=True)
    c.click(174.5)
    c.land(1, until=176.5, role="coral")
    c.click(176.5)
    rebotes(c, (177.5, "pink", 1), (178.5, "o-pink", 0), (179.5, "pink", 1), (180.5, "o-pink", 0), (181.5, "o-black", 0))
    c.land(1, until=182.5, role="coral")
    c.click(182.5)
    rebotes(c, (183.5, "pink", 2), (184.5, "o-yellow", 0), (185.5, "o-black", 0))
    c.land(1, until=186.5, role="coral", lead=5, canto=True)
    c.click(186.5)
    c.land(1, until=188.5, role="coral", canto=True)
    c.click(188.5)
    c.land(3, until=189.5, role="coral", canto=True)
    c.click(189.5)
    c.orb(190.5, "pink")
    c.hz(161.9, 190.8, step=66)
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


# ============================================================ 192-224: el pulpo (ovni, 3x)
def ovni(c: Course):
    """Un toque por nota. Los portales de gravedad son los brazos: te jalan arriba y abajo."""
    c.portal(191.8, "ufo")
    c.speed(192, 3)
    notas = [193.5 + j for j in range(10)] + [204.5, 205.5, 206.5, 208.5, 209.5, 210.5, 211.5, 212.5, 213.5, 214, 214.5, 215.5, 216.5, 217.5, 218.5,
                                              220.5, 221.5, 222.5]
    tira = {197: True, 201: False, 207.4: True, 211: False, 213: True, 217: False}
    for k in sorted(notas + list(tira)):
        if k in tira:
            c.to(k - .02)
            c.grav(k, tira[k], round(c.p.y))
            c.to(k)
        else:
            c.click(k, 2, "toque")
    c.to(224)
    # abajo una anémona en un golpe, arriba un tentáculo en el siguiente
    for i, k in enumerate((194.5, 195.5, 196.5, 198.5, 199.5, 201.5, 202.5, 205.5, 206.5, 209.5, 210.5, 212.5, 213.5, 215.5, 216.5, 218.5, 221.5)):
        fuerte = k in (195.5, 199.5, 206.5, 210.5, 213.5, 216.5, 221.5)
        if i % 2 == 0 or fuerte and k not in (213.5, 216.5):                             # en los golpes fuertes, de los dos lados
            c.pillar(k, 1, below=18, role="anemone", anim_lo=sube(k, 4, .8, .7) if fuerte else None)
        if i % 2 or fuerte and k not in (213.5, 216.5):
            c.pillar(k + .5, 1, above=19, role="tentacle", anim_hi=baja(k + .5, 4, .8, .7) if fuerte else None)
    c.guard(194, 223)


# ============================================================ 224-242: la fosa (cubo mini, 2x): latido
def fosa(c: Course):
    """tu-tum, tu-tum: saltas en el golpe y tocas la burbuja en el eco."""
    c.portal(223.9, "cube")
    c.size(224.4, True)
    c.speed(224, 2)
    c.click(226, 3)
    c.orb(226.5, "pink", hold=4)
    c.land(1, until=228, role="vent", lead=7, tail=6, anim=sube(227.4, 3, .9, .3), geyser=226.6)
    c.click(228, 3)
    c.orb(228.5, "yellow", hold=4)
    c.land(3, until=230, role="basalt", lead=7, tail=6, canto=True)
    c.click(230, 3)
    c.orb(230.5, "pink", hold=4)
    c.land(4, until=232, role="basalt", lead=7, tail=6)
    c.click(232, 3)
    c.orb(232.5, "black", hold=4)                                    # el eco te clava hasta abajo
    c.land(1, until=234, role="vent", lead=7, tail=6, anim=sube(233.4, 3, .9, .3), geyser=232.6)
    c.click(234, 3)
    c.orb(234.5, "yellow", hold=4)
    c.land(3, until=236, role="basalt", lead=7, tail=6, canto=True)
    c.click(236, 3)                                             # la corriente te pega al techo de roca
    c.orb(236.5, "blue", hold=4)
    c.land(9, until=238, role="overhang", lead=7, tail=6, hang=True, canto=True)
    c.click(238, 3)
    c.orb(238.5, "pink", hold=4)
    c.land(8, until=240, role="overhang", lead=7, tail=6, hang=True, canto=True)
    c.click(240, 3)
    c.orb(240.5, "blue", hold=4)
    c.hz(226.6, 240.9)
    c.to(242)


def nave_fosa(c: Course):
    c.speed(242, 3)
    c.size(241.8, False)
    c.portal(242.1, "ship")
    c.pilot([(243, 130), (244, 110), (244.5, 125), (246, 215), (248, 120), (248.5, 130), (250, 205), (252, 110), (252.5, 125), (254, 210), (256, 140),
             (256.5, 165)], 257.9, vend=0, yend=225)
    puertas(c, (244, 246, 248, 250, 252, 254, 256), role="column", gap=24, n=2, mueve=(246, 250, 254), cells=4)
    puntas(c, (245, 247, 249, 251, 253, 255), role="fang", gap=30)


# ============================================================ 258-290: el cazador (ola; 2x y luego 3x)
def cazador(c: Course):
    c.speed(258, 2)
    c.portal(258.05, "wave")
    # tu-tum: dos cambios rápidos en el golpe y su eco, y un tramo largo mientras respira
    a = [258.5, 259, 260, 260.5, 261, 262, 262.5, 263, 264, 264.5, 265, 266, 266.5, 267, 268, 268.5, 269, 269.5, 270, 270.5, 271, 272, 272.5, 273]
    b = [274, 274.5, 275, 276, 276.5, 277, 278, 278.5, 279, 280, 280.5, 281, 282, 282.5, 283, 283.5, 284, 285, 285.5, 286, 287, 288, 289]
    c.wave(a, 274)
    c.speed(274, 3)
    c.wave(b, 289.8)
    for i, (k, y, d) in enumerate(c.turns(258.6, 289.6)):    # un colmillo en cada curva; los de los golpes se cierran frente a ti
        if 268.2 < k < 270.9 or 282.2 < k < 283.9:
            continue
        muerde = {"anim_lo": sube(k, 4, .8, .7), "anim_hi": baja(k, 4, .8, .7)} if i % 3 == 0 else {}
        c.pillar(k, 1, below=22 if d < 0 else None, above=22 if d > 0 else None, role="fang", **muerde)
    c.follow(267.8, 271.1, [(267.8, 74), (268.6, 58), (270.4, 58), (271.1, 74)], role="trench", quant=1)
    c.follow(281.8, 284.2, [(281.8, 88), (282.4, 70), (283.6, 70), (284.2, 88)], role="trench", quant=1)


# ============================================================ 290-314: ballenas (cubo, 2x)
def ballenas(c: Course):
    c.portal(289.8, "cube")
    c.speed(290, 2)
    c.land(1, until=291.5, role="turtle")
    c.click(291.5)
    c.land(3, until=292.5, role="turtle")
    c.click(292.5)
    c.orb(293.5, "pink")
    w = c.land(3, until=298, role="whale", tail=1, anim=[mv(294.9, 2.0, 0, 30, "sine")])
    c.click(295.5); c.barn(295.5, w, dk=.7)
    c.to(296.95)
    c.pad(297.5, "yellow", h=4)                              # el chorro de la ballena te lanza
    f = c.fork("debajo de las tortugas")
    c.orb(298.5, "pink")
    c.land(5, until=300.5, role="turtle", canto=True)
    c.click(300.5)
    c.land(7, until=301.5, role="turtle", lead=5)
    c.click(301.5)
    c.orb(302.5, "black")
    c.land(3, until=304.5, role="turtle")
    c.canto(304.5, 3)
    c.click(304.5)
    c.land(5, until=305.5, role="turtle", canto=True)
    c.click(305.5)
    c.orb(306.5, "black")
    c.land(4, until=307.5, role="turtle", lead=5, canto=True)
    c.click(307.5)
    c.land(6, until=308.5, role="turtle", canto=True)
    c.click(308.5)
    c.orb(309.5, "black")
    fin = c.land(4, until=310.5, role="turtle", lead=5)
    c.to(310.5)

    # camino del fondo: no tocas la burbuja rosa y caes derecho sobre la moneda, a la vista entre la ballena y la tortuga
    def fondo(c):
        q = c.predict(k=299.12)
        c.coin(3, q.x, q.y - 12, s=MONEDA)
        c.click(301.5); c.under(301.5, 302.93, 1)
        c.click(305.1); c.under(305.1, 306.5, 1)
        c.click(306.5)
        q = c.predict(h=1)
        n = int((fin["x0"] - q.x + 34) // 30)
        c.struct(fin["x0"] - 30 * n, n, 1, role="turtle", anim=[mv(308.4, 1, 0, 90, "sine")])
    c.branch(f, fondo, 310.5)
    c.canto(310.5, 4)
    c.click(310.5)
    c.land(6, until=311.5, role="turtle", canto=True)
    c.click(311.5)
    c.orb(312.5, "black")
    c.land(4, until=318.4, role="manta", lead=5, tail=3, anim=[mv(314.6, 3.4, 0, -60, "sine")])
    c.to(314.4)


# ============================================================ 314-320: el ojo (0.5x): todo se detiene
def ojo(c: Course):
    c.speed(314.5, .5)
    m = next(s for s in reversed(c.structs) if s["role"] == "manta")
    c.click(316.5); c.barn(316.5, m, dk=.7)
    c.to(320)


# ============================================================ 320-336: cristal (araña, 3x)
def cristal(c: Course):
    c.portal(319.95, "spider")
    c.speed(320, 3)
    pasos = ((321.5, 5), (322.5, 0), (323.5, 7), (324.5, 2), (325.5, 8), (326.5, 3), (327.5, 7), (328, 3), (328.5, 8), (329.5, 1), (330.5, 6),
             (332.5, 2), (333.5, 7), (334.5, 3))
    sig = [k for k, _ in pasos] + [335.6, 340]
    for i, (k, h) in enumerate(pasos):
        c.tele(k, h, sig[i + 1], tope=h > 0 and i < len(pasos) - 1 and sig[i + 2] - sig[i + 1] >= 1 and sig[i + 1] - k >= 1)
    c.to(335.7)


# ============================================================ 336-352: cristal (swing, 3x)
def swing(c: Course):
    c.portal(335.8, "swing")
    c.size(336.1, True)
    c.taps((337.5, 338.5, 339.5, 340.5, 341.5, 342.5, 343.5, 344, 344.5, 345.5, 346.5, 348.5, 349.5, 350.5), 351.8)
    c.item(ph.SPIKE, X(344.72), 285, flip=True)              # sin esto se podía ir resbalando por el techo
    for i, (k, y, d) in enumerate(c.turns(336.6, 351)):
        mueve = {"anim_lo": sube(k, 4, .8, .7), "anim_hi": baja(k, 4, .8, .7)} if i % 3 == 1 else {}
        c.pillar(k, 1, below=74 if d < 0 else None, above=52 if d > 0 else None, role="shard", **mueve)
    puntas(c, (339.5, 342.5, 344, 346.5, 348.5), role="shard", gap=56)
    c.guard(340, 350.8, lo=110, hi=195)


# ============================================================ 352-376: el ascenso (cubo, rampas de corriente, 3x)
def arma(k, cells=5):
    """La plataforma sube desde abajo y encaja justo antes de que caigas en ella."""
    return [(T(-6), 0.0, 0, -30.0 * cells, "io", None), mv(k - 1.9, 1.3, 0, 30.0 * cells, "out")]


def ascenso(c: Course):
    c.portal(351.85, "cube")
    c.size(352.2, False)
    c.click(353.5, 3)
    c.orb(354, "dash", hold=26, angle=28)                    # rampa de corriente: mantienes y te lleva
    c.to(355.4)
    c.land(5, until=357, role="coral2", anim=arma(355.8), lead=3, canto=True)
    c.click(357)
    c.orb(358, "black")
    c.land(1, until=359, role="coral2", anim=arma(358.7), lead=5)
    c.click(359)
    c.land(3, until=360, role="coral2", anim=arma(359.9), canto=True)
    c.click(360)
    c.land(4, until=361.5, role="coral2", anim=arma(361.2), canto=True)
    c.click(361.5, 3)
    c.orb(362, "dash", hold=24, angle=18)
    c.to(363.3)
    c.land(6, until=365, role="coral2", anim=arma(363.8), canto=True)
    c.click(365)
    c.orb(366, "blue")
    c.land(11, until=368, role="arch2", tail=5, canto=True)
    c.click(368, 3)
    c.orb(368.5, "dash", hold=22, angle=-24)
    c.to(369.7)
    c.orb(370, "blue")
    c.land(2, until=371, role="coral2", anim=arma(370.6), lead=5, canto=True)
    c.click(371)
    c.orb(372, "pink")
    c.land(4, until=373.5, role="coral2", anim=arma(373.2), canto=True)
    c.click(373.5, 3)
    c.orb(374, "dash", hold=24, angle=10)
    c.hz(354.6, 375.4, step=60)
    c.to(375.8)


# ============================================================ 376-398: a la superficie (nave, 4x)
def superficie(c: Course):
    c.speed(376, 4)
    c.portal(376, "ship")
    c.pilot([(377, 150), (378, 160), (379.5, 220), (381, 180), (382.5, 90), (384, 130), (385.5, 215), (387, 170), (388.5, 85), (390, 120), (391, 160),
             (392, 200), (393.5, 200), (395, 110), (396, 120)], 397.6, vend=-2, yend=150)
    puertas(c, (378, 381, 384, 386, 387, 390, 392, 394, 395), role="reef2", gap=28, n=2, mueve=(381, 386, 390, 394), cells=3)


# ============================================================ 398-430: amanecer (cubo; 3x y luego 2x)
def amanecer(c: Course):
    c.speed(398, 3)
    c.portal(398, "cube")
    c.land(1, until=400, role="boat")
    c.click(400)
    c.land(1, until=401.5, role="pier2", lead=5)
    c.click(401.5)
    c.land(3, until=402.5, role="buoy", lead=5)
    c.click(402.5)
    c.land(5, until=403.5, role="pier2", canto=True)
    c.click(403.5)
    c.land(7, until=404.5, role="pier2")
    c.canto(404.5, 7)
    c.click(404.5)
    c.jelly(406, "yellow", role="lily")
    c.orb(407.5, "black")
    c.land(4, until=409.5, role="pier2", lead=5)
    c.click(409.5)
    c.land(6, until=411, role="pier2")
    c.canto(410.98, 6)
    c.click(411)
    c.land(5, until=412.5, role="pier2")
    c.canto(412.5, 5)
    c.click(412.5)
    c.orb(413.5, "black")
    c.speed(414, 2)
    s = c.land(3, until=418, role="boat", anim=[mv(415, 1.7, 0, -60, "sine")])
    c.click(416.5); c.barn(416.5, s, dk=.7)
    c.click(418)
    c.land(1, until=422, role="boat", lead=5)
    c.click(422); c.under(422, 423.43, 1)
    c.click(424); c.under(424, 425.42, 2)
    c.click(425.5)
    c.land(1, until=427, role="pier2", lead=5)
    c.click(427)
    c.land(2, until=429.3, role="pier2", lead=5, tail=0)
    c.to(429.2)


SECCIONES = (muelle, arrecife, nave_arrecife, naufragio, bola, medusas, ovni, fosa, nave_fosa, cazador, ballenas, ojo, cristal, swing, ascenso, superficie, amanecer)


SALTO = {1: 134, 2: 166, 3: 202, 4: 248, 0.5: 110}      # lo que avanza un salto de cubo a cada velocidad


TECHO = {"ship": 300.0, "ufo": 300.0, "wave": 300.0, "swing": 300.0, "spider": 270.0}


def cerrar(c: Course):
    """Cierra los atajos: pone picos en el piso (y en el techo, donde hay) si ningún camino pasa cerca, para que no se
    pueda pasar corriendo por debajo ni pegado arriba."""
    caminos = [(x, y, m) for x, y, m, _ in c.trace]
    modo = {int(x // 10): m for x, _, m, _ in c.trace}
    c.mode_at = lambda x: modo.get(int(x // 10))
    for r in c.routes:                                       # los caminos de las monedas también se respetan, y 2 beats más
        p = ph.P(x=0.0)
        todos = {f for f, h in c.holds.items() if h and not r["f0"] <= f < r["f1"]} | r["holds"]
        for f in range(min(c.f, r["f1"] + 400)):
            p = ph.frame(p, f in todos, c.world)
            if f >= r["f0"]:
                caminos.append((p.x, p.y, p.mode))
            if f >= r["f1"] and abs(p.y - c.trace[f + 1][1]) < .5:
                break
    c.cerrados = 0
    for arriba in (False, True):
        cerca, techo = {}, {}                                # lo que pasa más pegado a esa orilla, cada 10 unidades
        for x, y, m in caminos:
            j = int(x // 10)
            t = TECHO.get(m)
            techo[j] = t if t and techo.get(j, t) else None
            aire = {"swing": 34, "ufo": 14, "ship": 8}.get(m, 0)  # donde se vuela, más espacio para corregir
            d = (y if not arriba else (t or 0) - y) - (5 if m == "wave" else 15) - aire
            cerca[j] = min(d, cerca.get(j, 1e9))
        ocupado = []
        for it in c.world.items:
            if it["id"] in ph.ORBS:
                continue
            w, h = ph.BOX[it["id"]]
            an_ = it.get("anim") or ()
            dx, dy = [a[2] for a in an_], [a[3] for a in an_]
            y0, y1 = it["y"] - h / 2 + sum(min(0, d) for d in dy), it["y"] + h / 2 + sum(max(0, d) for d in dy)
            if (y1 > (242 if TECHO.get(c.mode_at(it["x"])) == 270 else 266) if arriba else y0 < 28):
                ocupado.append((it["x"] - w / 2 + sum(min(0, d) for d in dx), it["x"] + w / 2 + sum(max(0, d) for d in dx)))
        ocupado.sort()

        def libre(x):
            js = range(int((x - 62) // 10), int((x + 62) // 10) + 1)
            return all(cerca.get(j, 1e9) > 37 for j in js) and not any(a - 17 < x < b + 17 for a, b in ocupado) \
                and (not arriba or len({techo.get(j) for j in js}) == 1 and techo.get(js[0]))

        def pon(x, par=False):
            y = techo[int(x // 10)] - 15 if arriba else 15
            c.item(ph.SPIKE, x, y, cierre=2 if par else 1, **({"flip": True} if arriba else {}))
            c.cerrados += 1
        x, fin = 300.0, c.trace[-1][0] - 60
        while x < fin:
            if libre(x) and libre(x + 30):
                pon(x)
                pon(x + 30, True)
                x += SALTO[speed_at(K(x))] * .62
            elif libre(x) and not libre(x - 30):             # huecos chicos entre plataformas: uno solo
                pon(x)
                x += 40
            else:
                x += 6


def respaldos(c: Course):
    """Nadie se salta un portal: copias que no se ven, de piso a techo, en la misma columna que el que sí se ve.
    La altura del portal decide dónde queda el piso de la nave y los demás: solo se usan alturas que dan el mismo."""
    for it in list(c.world.items):
        modo = ph.PORTALS.get(it["id"])
        if modo is None and it["id"] not in ph.SPEED_IDS:
            continue
        z = ph.ZONE.get(modo)
        alto = ph.BOX[it["id"]][1] - 4
        n = int(400 // alto) + 1
        ys = [43 + alto * i for i in range(n)]
        if z:
            assert it["y"] < z / 2 + 30, (modo, it["y"])
            ys = [y for y in ys if y < z / 2 + 28] + [z / 2 + 28]
        for y in ys:
            if abs(y - it["y"]) > 6:
                c.item(it["id"], it["x"], y, oculto=True)
        if z:                                                # más arriba ya cambiaría el piso: ahí va una copia más grande
            s = 2.4
            c.item(it["id"], it["x"] + ph.BOX[it["id"]][0] * (s - 1) / 2, z / 2 + 28, oculto=True, s=s)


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
    if upto > len(SECCIONES):
        cerrar(c)
        respaldos(c)
    return c


if __name__ == "__main__":
    import sys
    from ab_course import draw
    c = build(tolerant=True)
    print(draw(c, float(sys.argv[1]), float(sys.argv[2]), sys.argv[3]), [(round(K(x), 2), o) for x, o in c.p.log][-6:])
    print("portales sin tocar:", c.missed())
