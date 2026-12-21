"""Gameplay del remaster (solo lo que se toca: bloques, picos, orbes, pads y portales).

Todo va al ritmo de "Close to Me" (126 BPM) a velocidad 1x: el beat k cae en x = close_to_me.X(k).
Los saltos se colocan para que el clic ideal caiga en un golpe de la canción (beats y, en los
drops, el cuarto dieciseisavo de los beats impares).

Recorrido (una escena por frase de la canción):
   0- 32  cubo tranquilo (Neon City)            160-192  ola (Overdrive Warning)
  32- 48  cubo con orbes (drop 1)                192-224  ovni suave (Orbital + NEON CORE)
  48- 64  nave entre torres                      224-240  araña (drop 2, Dimensional)
  64- 80  bola (Moon District)                   240-256  swing
  80- 96  ovni                                   256-272  cubo del clímax
  96-128  robot (Neon Entertainment)             272-288  nave final
 128-160  nave entre máquinas (Industrial)       288-320  cubo final y logo

Este archivo solo describe posiciones. neon_overdrive_remaster.py las convierte en objetos y
sim_remaster.py las prueba con física.
"""
from __future__ import annotations

import physics as ph
from close_to_me import X, BEAT

SECTIONS = [
    (0, 48, "cube"),
    (48, 64, "ship"),
    (64, 80, "ball"),
    (80, 96, "ufo"),
    (96, 128, "robot"),
    (128, 160, "ship"),
    (160, 192, "wave"),
    (192, 224, "ufo"),
    (224, 240, "spider"),
    (240, 256, "swing"),
    (256, 272, "cube"),
    (272, 288, "ship"),
    (288, 318, "cube"),
]
END_K = 318
END_X = X(END_K)

PORTAL_OF = {"cube": ph.P_CUBE, "ship": ph.P_SHIP, "ball": ph.P_BALL, "ufo": ph.P_UFO,
             "wave": ph.P_WAVE, "robot": ph.P_ROBOT, "spider": ph.P_SPIDER, "swing": ph.P_SWING}


class Gameplay:
    def __init__(self):
        self.items: list[dict] = []
        # clics "ideales" para el simulador: (beat, tipo, cuadros que se mantiene)
        self.clicks: list[tuple[float, str, int]] = []
        # guías para los voladores: (beat inicial, beat final, [(x, y)])
        self.guides: dict[int, list] = {}
        # dónde está cada portal de modo (beat, modo) para la deco
        self.portals: list[tuple[float, str]] = []

    # --- primitivas ---------------------------------------------------------
    def add(self, kind, oid, x, y, **extra):
        item = {"kind": kind, "id": oid, "x": round(x, 2), "y": round(y, 2)}
        item.update(extra)
        self.items.append(item)
        return item

    def block(self, x, y, role="solid"):
        return self.add("block", ph.BLOCK, x, y, role=role)

    def spike(self, x, y=15, flip=False):
        return self.add("spike", ph.SPIKE, x, y, flip=flip)

    def orb(self, oid, x, y):
        return self.add("orb", oid, x, y)

    def pad(self, oid, x, y=None, flip=False):
        if y is None:
            y = 2 if oid == ph.YELLOW_PAD else 3
        return self.add("pad", oid, x, y, flip=flip)

    def portal(self, oid, x, y):
        return self.add("portal", oid, x, y)

    def portal_stack(self, oid, x, ys):
        for y in ys:
            self.portal(oid, x, y)

    def click(self, k, what="jump", hold=3):
        self.clicks.append((k, what, hold))

    def row(self, x0, x1, y, kind="block", flip=False, role="solid"):
        """Fila de bloques (o picos) con centros desde x0 hasta <= x1 cada 30 unidades."""
        x = x0
        out = []
        while x <= x1 + 0.01:
            out.append(self.block(x, y, role=role) if kind == "block" else self.spike(x, y, flip=flip))
            x += 30
        return out

    def column(self, x, cells, role="solid"):
        for c in cells:
            self.block(x, 15 + 30 * c, role=role)

    def mode_portal(self, k, mode, ys=(45, 135), dx=0.0):
        self.portal_stack(PORTAL_OF[mode], X(k) + dx, ys)
        self.portals.append((k + dx / BEAT, mode))

    # --- cubo / robot -------------------------------------------------------
    def single(self, k, y=15, hold=3):
        self.spike(X(k) + 67, y)
        self.click(k, hold=hold)

    def double(self, k, y=15):
        self.spike(X(k) + 52, y)
        self.spike(X(k) + 82, y)
        self.click(k)

    def triple(self, k):
        for dx in (37, 67, 97):
            self.spike(X(k) + dx)
        self.click(k)

    def box(self, k, n=1, h=1):
        start = X(k) + 67 - 15 * (n - 1)
        for i in range(n):
            for c in range(h):
                self.block(start + 30 * i, 15 + 30 * c)
        self.click(k)

    def orb_cell(self, k, orb=ph.YELLOW_ORB, dk=0.5, y=80, spikes=(60, 200)):
        """Salto en k (beat par) y orbe en k+0.5, cuando el cubo va en lo alto del salto
        (el '#.#.' de los drops), con picos debajo."""
        self.click(k)
        self.orb(orb, X(k + dk), y)
        self.click(k + dk, "orb")
        x = X(k) + spikes[0]
        while x <= X(k) + spikes[1]:
            self.spike(x)
            x += 30

    def platform(self, k_up, k_down, cells=1, spikes_after=None, x_end=None):
        """Plataforma de 'cells' bloques de alto: se sube con el salto en k_up y se baja en k_down
        (con picos después del borde)."""
        x0 = X(k_up) + 90
        x1 = X(k_down) + 25 if x_end is None else x_end
        if spikes_after is None:
            spikes_after = cells + 1
        for c in range(cells):
            self.row(x0, x1, 15 + 30 * c)
        self.click(k_up)
        for i in range(spikes_after):
            self.spike(X(k_down) + 55 + 30 * i)
        self.click(k_down)

    # --- robot ---------------------------------------------------------------
    # Medidas sacadas de la física (ver sim_remaster.py): el robot sube ~5 unidades por cuadro
    # mientras se mantiene el botón (hasta 17 cuadros) y luego cae con gravedad x0.9.
    def robot_hop(self, k, hold=7):
        """Saltito sobre un pico (mantener ~7 cuadros)."""
        self.spike(X(k) + 72)
        self.click(k, hold=hold)

    def robot_tower(self, k, cells):
        """Torre de bocinas de 1 bloque de ancho: 2 bloques (mantener 10) o 3 (mantener 15)."""
        c = X(k) + {2: 100, 3: 135}[cells]
        for cell in range(cells):
            self.block(c, 15 + 30 * cell, role="stage")
        self.click(k, hold={2: 10, 3: 15}[cells])

    def robot_stairs(self, k, n):
        """Escalera de n escalones, uno por beat. Al final se baja caminando."""
        for i in range(1, n + 1):
            x0, x1 = X(k + i - 1) + 62 + 15, X(k + i) + 62 - 15
            for cell in range(i):
                self.row(x0, x1, 15 + 30 * cell, role="stage")
            self.click(k + i - 1, hold=6)

    def robot_orb(self, k):
        """Salto en k (beat par) y orbe amarillo en k+0.5, en lo alto del salto, sobre picos."""
        self.click(k, hold=6)
        self.orb(ph.YELLOW_ORB, X(k + 0.5), 63)
        self.click(k + 0.5, "orb", hold=3)
        for dx in range(70, 201, 30):
            self.spike(X(k) + dx)


def build() -> Gameplay:
    g = Gameplay()
    cube_intro(g)
    cube_drop(g)
    ship_city(g)
    ball_moon(g)
    ufo_moon(g)
    robot_show(g)
    ship_industrial(g)
    wave_warning(g)
    ufo_orbital(g)
    spider_dimension(g)
    swing_dimension(g)
    cube_climax(g)
    ship_final(g)
    cube_finale(g)
    return g


# =============================== 0-32: cubo tranquilo ===============================
def cube_intro(g: Gameplay):
    # la intro marca los beats impares
    for k in (7, 9):
        g.single(k)
    g.double(11)
    g.box(13, 1)
    g.single(15)
    g.platform(17, 19, cells=1)
    g.single(21)
    g.double(23)
    g.box(25, 2)
    g.single(26.5)                     # .##. del beat 26
    # el respiro (k28-30, sin bajo): pad amarillo que te avienta sobre un foso de picos
    g.pad(ph.YELLOW_PAD, X(28.25))
    for dx in range(30, 131, 30):
        g.spike(X(28.25) + dx)
    g.single(30)


# =============================== 32-48: drop 1 (cubo) ===============================
def cube_drop(g: Gameplay):
    # drop: golpes fuertes en cada beat, en el medio de los pares y en el cuarto de los impares
    g.single(32)                       # el golpe del drop
    g.double(33.75)
    g.box(35.75, 2)
    g.orb_cell(38)                     # 38 y 38.5
    g.platform(40, 42, cells=1)
    g.double(43.75)
    g.orb_cell(46)                     # 46 y 46.5
    g.mode_portal(48, "ship")


# =============================== 48-64: nave entre torres ===============================
def ship_gates(g: Gameplay, k0, k1, gates, ceil=True, role="solid"):
    """Compuertas de 2 bloques de ancho. (beat, celda_baja, celda_alta): hueco entre
    y=30*celda_baja y y=30*celda_alta. Techo de bloques en la celda 9 (270..300)."""
    if ceil:
        g.row(X(k0) + 45, X(k1) - 45, 285, role="ceiling")
    pts = []
    for k, lo, hi in gates:
        for col in (0, 30):
            x = X(k) + col
            for cell in range(0, lo):
                g.block(x, 15 + 30 * cell, role=role)
            for cell in range(hi, 9):
                g.block(x, 15 + 30 * cell, role=role)
        pts.append((X(k) + 15, 15 * (lo + hi)))
    g.guides.setdefault(k0, []).extend(pts)


def portal_gate(g: Gameplay, k, mode, top_cells=(6, 7, 8, 9), ys=(45, 135)):
    """Compuerta justo antes de un portal: deja libre solo y=0..180 para que el jugador toque sí o
    sí uno de los portales apilados (bajos, así el juego calcula igual los límites de la zona)."""
    for col in (-45, -15):
        for cell in top_cells:
            g.block(X(k) + col, 15 + 30 * cell, role="gate")
    g.mode_portal(k, mode, ys=ys)


def ship_city(g: Gameplay):
    ship_gates(g, 48, 64, [
        (50, 1, 6), (51, 2, 7), (52, 3, 8), (53, 2, 7), (54, 0, 5), (55, 1, 6), (56, 3, 8),
        (57, 4, 9), (58, 2, 7), (59, 0, 5), (60, 2, 7), (61, 3, 8), (62, 1, 6),
    ], role="tower")
    g.mode_portal(64, "ball", ys=(45, 105))


# =============================== 64-80: bola ===============================
def ball_section(g: Gameplay, k0, k1, taps, ceil_cell=5, next_mode="ufo"):
    ceil_y = 15 + 30 * ceil_cell
    g.row(X(k0) + 45, X(k1) - 75, ceil_y, role="ceiling")
    side = "floor"
    for i, k in enumerate(taps):
        nxt = taps[i + 1] if i + 1 < len(taps) else k + 2
        x = X(k) + 75
        while x <= X(nxt) + 0.01:
            if side == "floor":
                g.spike(x, 15)
            else:
                g.spike(x, ceil_y - 30, flip=True)
            x += 30
        g.click(k, "flip")
        side = "ceiling" if side == "floor" else "floor"
    g.portal_stack(ph.P_GRAV_NORMAL, X(k1 - 1) + 40, [45, 120])


def ball_moon(g: Gameplay):
    ball_section(g, 64, 80, taps=[66, 67, 69, 70, 72, 73, 75, 76, 77])
    portal_gate(g, 80, "ufo")


# =============================== 80-96: ovni ===============================
def ufo_moon(g: Gameplay):
    ship_gates(g, 80, 96, [
        (82, 1, 6), (83, 3, 8), (84, 1, 6), (85, 4, 9), (86, 2, 7), (87, 0, 5), (88, 2, 7),
        (89, 4, 9), (90, 1, 6), (91, 3, 8), (92, 1, 6), (93, 2, 7), (94, 0, 5),
    ], role="moon")
    portal_gate(g, 96, "robot")


# =============================== 96-128: robot ===============================
def robot_show(g: Gameplay):
    # patrón del drop (#+#+ / #..#): golpes en cada beat y en el cuarto dieciseisavo de los impares
    g.robot_hop(98)
    g.robot_hop(99.75)
    g.robot_tower(101, 2)
    g.robot_tower(103, 3)
    g.robot_stairs(105, 3)          # 105, 106, 107 y se baja caminando
    g.robot_hop(110)
    g.robot_orb(112)                # 112 y 112.5
    g.robot_tower(115, 2)
    g.robot_tower(117, 3)
    g.robot_hop(119)
    g.robot_stairs(121, 2)          # 121, 122
    g.robot_hop(125)
    g.robot_hop(127)
    g.mode_portal(128, "ship")


# =============================== 128-160: nave industrial ===============================
def tunnel(g: Gameplay, k0, k1, floors, gap=4, role="tunnel"):
    """Túnel de nave: piso y techo de una capa de bloques con hueco de 'gap' bloques."""
    pts = []
    for i, (k, f) in enumerate(floors):
        kn = floors[i + 1][0] if i + 1 < len(floors) else k1
        x = X(k)
        end = X(kn) - 15 if i + 1 < len(floors) else X(k1) - 60
        while x <= end + 0.01:
            if f > 0:
                g.block(x, 15 + 30 * (f - 1), role=role)
            c = f + gap
            if c < 9:
                g.block(x, 15 + 30 * c, role=role)
            x += 30
        pts.append((X(k) + 60, 30 * f + 15 * gap))
    g.guides.setdefault(k0, []).extend(pts)


def ship_industrial(g: Gameplay):
    g.row(X(128) + 45, X(160) - 45, 285, role="ceiling")
    ship_gates(g, 128, 160, [
        (130, 2, 7), (131, 3, 8), (132, 1, 6), (133, 2, 7), (134, 4, 9), (135, 2, 7),
        (136, 0, 5), (137, 2, 7), (138, 3, 8), (139, 1, 6), (140, 3, 8), (141, 2, 7),
    ], ceil=False, role="machine")
    tunnel(g, 128, 160, [(143, 2), (145, 3), (147, 4), (149, 3), (151, 2), (153, 3), (155, 2),
                         (157, 1)], gap=4)
    portal_gate(g, 160, "wave", top_cells=(6, 7, 8))


# =============================== 160-192: ola ===============================
def wave_corridor(g: Gameplay, pts, h, x_from, x_to, role="wave"):
    """Paredes de bloques a +-h (vertical) de la línea central, en columnas de 30."""
    fn = ph.guide_fn(pts)
    x = x_from
    while x <= x_to:
        ys = [fn(x - 15 + i * 7.5) for i in range(5)]
        lo, hi = min(ys) - h, max(ys) + h
        for c in range(0, max(0, int(lo // 30))):
            g.block(x, 15 + 30 * c, role=role)
        for c in range(max(int(-(-hi // 30)), 0), 9):
            g.block(x, 15 + 30 * c, role=role)
        x += 30


# Golpes del groove (cada 4 beats: .++. / +.#. / .+.. / #..#): la ola cambia de dirección en
# +0.5, +1.5, +2.25, +3.0 y +3.75 de cada grupo de 4 beats.
WAVE_TURN_OFFSETS = (0.5, 1.5, 2.25, 3.0, 3.75)


def wave_warning(g: Gameplay):
    g.row(X(160) + 45, X(192) - 45, 285, role="ceiling")
    turns = [160 + 4 * n + off for n in range(7) for off in WAVE_TURN_OFFSETS] + [188.5]
    y = 75.0
    pts = [(X(turns[0]), y)]
    for i in range(len(turns) - 1):
        d = 1 if i % 2 == 0 else -1
        y += d * (X(turns[i + 1]) - X(turns[i]))
        pts.append((X(turns[i + 1]), y))
    lo = min(v for _, v in pts)
    hi = max(v for _, v in pts)
    assert lo >= 60 and hi <= 240, (lo, hi)
    wave_corridor(g, pts, 58, X(161), X(188.5))
    g.guides[160] = [(X(160) + 20, 90.0)] + pts + [(X(189.5), 90.0)]
    g.wave_turns = turns
    portal_gate(g, 192, "ufo", top_cells=(6, 7, 8))


# =============================== 192-224: ovni suave ===============================
def ufo_orbital(g: Gameplay):
    ship_gates(g, 192, 224, [
        (194, 1, 7), (196, 3, 9), (198, 1, 7), (200, 2, 8), (202, 0, 6), (204, 2, 8),
        (206, 3, 9), (208, 1, 7), (210, 2, 8), (212, 0, 6), (214, 2, 8),
    ], role="orbital")
    # 216-223: espacio abierto (el NEON CORE colapsa y la pantalla se apaga en 220-222)
    portal_gate(g, 224, "spider", top_cells=(5, 6, 7, 8), ys=(45, 105))


# =============================== 224-240: araña ===============================
def spider_section(g: Gameplay, k0, k1, taps, ceil_cell=5, margin=40):
    """Araña entre el piso y un techo de bloques. Cada clic la teletransporta al otro lado.
    Picos en el lado del que se sale (desde X(k)+margin) hasta X(siguiente)-margin."""
    ceil_y = 15 + 30 * ceil_cell
    g.row(X(k0) + 45, X(k1) - 45, ceil_y, role="ceiling")
    side = "floor"
    for i, k in enumerate(taps):
        nxt = taps[i + 1] if i + 1 < len(taps) else k1
        x = X(k) + margin
        while x <= X(nxt) - margin + 0.01:
            if side == "floor":
                g.spike(x, 15)
            else:
                g.spike(x, ceil_y - 30, flip=True)
            x += 30
        g.click(k, "tp")
        side = "ceiling" if side == "floor" else "floor"
    return side


def spider_dimension(g: Gameplay):
    # drop 2: golpe en cada beat y en el cuarto dieciseisavo de los impares (#+#+ / #..#)
    side = spider_section(g, 224, 240, taps=[225, 226, 227, 227.75, 229, 230, 231, 231.75,
                                             233, 234, 235, 235.75, 237, 238], margin=45)
    assert side == "floor"
    portal_gate(g, 240, "swing", top_cells=(6, 7, 8))


# =============================== 240-256: swing ===============================
def swing_dimension(g: Gameplay):
    ship_gates(g, 240, 256, [
        (242, 3, 9), (243, 0, 6), (244, 3, 9), (245, 0, 6), (246, 2, 8), (247, 1, 7), (248, 3, 9),
        (249, 0, 6), (250, 3, 9), (251, 1, 7), (252, 2, 8), (253, 0, 6),
    ], role="dimension")
    # el swing puede salir con la gravedad volteada: portal de gravedad normal junto al de cubo
    g.portal_stack(ph.P_GRAV_NORMAL, X(256) - 30, [45, 135])
    portal_gate(g, 256, "cube")


# =============================== 256-272: cubo del clímax ===============================
def cube_climax(g: Gameplay):
    # 256-263 relleno (+++.), 264-271 vuelve el patrón del drop
    g.single(257)
    g.single(258.75)
    g.orb_cell(260)                    # 260 y 260.5
    g.single(262.25)                   # +#+. del beat 262
    g.platform(264, 266, cells=2)
    g.double(267.75)
    g.single(269.75)
    g.mode_portal(272, "ship")


# =============================== 272-288: nave final ===============================
def ship_final(g: Gameplay):
    ship_gates(g, 272, 288, [
        (274, 2, 7), (275, 4, 9), (276, 1, 6), (277, 3, 8), (278, 0, 5), (279, 2, 7), (280, 4, 9),
        (281, 2, 7), (282, 0, 5), (283, 3, 8), (284, 1, 6), (285, 2, 7),
    ], role="hyper")
    portal_gate(g, 288, "cube")


# =============================== 288-318: cubo final ===============================
def cube_finale(g: Gameplay):
    # el outro va a medio tiempo: golpes en los beats impares
    g.single(289)
    g.single(291)
    g.double(293)
    g.single(295)
    g.box(297, 1)
    g.single(299)
    # 301-318: sin obstáculos (se apaga la ciudad y aparece el logo)
