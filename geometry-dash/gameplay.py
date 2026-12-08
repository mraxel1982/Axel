"""Gameplay de NEON OVERDRIVE (solo lo que se puede tocar: bloques, picos, orbes, pads, portales).

Todo va sincronizado a la canción oficial Electroman Adventures a velocidad 1x.
La rejilla de tiempos sale del nivel oficial: el beat k cae en x = 39.72 + 108.851*k.
Los saltos se colocan para que el clic "ideal" caiga justo en un beat.

Este archivo solo describe posiciones. neon_overdrive.py las convierte en objetos del juego
y sim.py las usa para comprobar con física que todo se puede pasar.
"""
from __future__ import annotations

BX0, BEAT = 39.72, 108.851


def X(k: float) -> float:
    return BX0 + BEAT * k


# Secciones: (beat inicial, beat final, modo)
SECTIONS = [
    (0, 32, "cube"),
    (32, 64, "ship"),
    (64, 80, "cube"),
    (80, 96, "ball"),
    (96, 112, "cube"),
    (112, 128, "wave"),
    (128, 144, "ship"),
    (144, 160, "ufo"),
    (160, 176, "ship"),
    (176, 208, "cube"),
    (208, 224, "ball"),
    (224, 241, "cube"),
]

END_X = X(241)

# IDs de objetos de gameplay
BLOCK, SPIKE = 1, 8
YELLOW_PAD, BLUE_PAD = 35, 67
YELLOW_ORB, BLUE_ORB = 36, 84
P_CUBE, P_SHIP, P_BALL, P_UFO, P_WAVE = 12, 13, 47, 111, 660
P_GRAV_NORMAL, P_GRAV_FLIP = 10, 11

PORTAL_MODE = {P_CUBE: "cube", P_SHIP: "ship", P_BALL: "ball", P_UFO: "ufo", P_WAVE: "wave"}


class Gameplay:
    def __init__(self):
        self.items: list[dict] = []
        # clics "ideales" (beat) para el simulador: (beat, tipo)
        self.clicks: list[tuple[float, str]] = []
        # zonas de vuelo: (beat inicial, beat final, función centro(x) -> y) para guiar al simulador
        self.guides: list[tuple[float, float, list]] = []

    # --- primitivas ---------------------------------------------------------
    def add(self, kind, oid, x, y, **extra):
        item = {"kind": kind, "id": oid, "x": round(x, 2), "y": round(y, 2)}
        item.update(extra)
        self.items.append(item)
        return item

    def block(self, x, y, role="solid"):
        return self.add("block", BLOCK, x, y, role=role)

    def spike(self, x, y=15, flip=False):
        return self.add("spike", SPIKE, x, y, flip=flip)

    def orb(self, oid, x, y):
        return self.add("orb", oid, x, y)

    def pad(self, oid, x, y=None):
        if y is None:
            y = 2 if oid == YELLOW_PAD else 3
        return self.add("pad", oid, x, y)

    def portal(self, oid, x, y):
        return self.add("portal", oid, x, y)

    def portal_stack(self, oid, x, ys):
        for y in ys:
            self.portal(oid, x, y)

    def click(self, k, what="jump"):
        self.clicks.append((k, what))

    # --- patrones de cubo ---------------------------------------------------
    def single(self, k):
        self.spike(X(k) + 67)
        self.click(k)

    def double(self, k):
        self.spike(X(k) + 52)
        self.spike(X(k) + 82)
        self.click(k)

    def box(self, k, n=1):
        """Bloque(s) de 1 de alto en el piso que hay que saltar."""
        start = X(k) + 67 - 15 * (n - 1)
        for i in range(n):
            self.block(start + 30 * i, 15)
        self.click(k)

    def row(self, x0, x1, y, kind="block", flip=False):
        """Fila de bloques (o picos) con centros desde x0 hasta <= x1 cada 30 unidades."""
        x = x0
        out = []
        while x <= x1 + 0.01:
            if kind == "block":
                out.append(self.block(x, y))
            else:
                out.append(self.spike(x, y, flip=flip))
            x += 30
        return out


def build() -> Gameplay:
    g = Gameplay()

    # ===================== 1) CUBO INTRO [0, 32) =====================
    for k in (8, 10, 12):
        g.single(k)
    g.double(14)
    g.box(16, 1)
    g.double(18)
    g.box(20, 2)
    g.double(22)
    g.single(24)
    g.single(26)
    g.double(28)
    g.single(30)
    g.portal_stack(P_SHIP, X(32), [45, 135])

    # ===================== 2) NAVE [32, 64) =====================
    ship_gates(g, 32, 64, [
        (34, 2, 8), (36, 1, 6), (38, 3, 8), (40, 1, 6), (42, 2, 7), (44, 4, 9), (46, 2, 7),
        (48, 0, 5), (50, 3, 8), (52, 1, 6), (54, 4, 9), (56, 2, 7), (58, 0, 5), (60, 3, 8),
        (62, 2, 7),
    ])
    g.portal_stack(P_CUBE, X(64), [45, 135, 225])

    # ===================== 3) CUBO [64, 80) =====================
    g.single(66)
    # pad amarillo sobre fila de picos
    g.pad(YELLOW_PAD, X(68))
    for dx in (45, 75, 105, 135):
        g.spike(X(68) + dx)
    g.single(70)
    # plataforma de 1 de alto (k72 subir, k74 bajar sobre picos)
    g.row(X(72) + 90, X(74) + 25, 15)
    g.click(72)
    for dx in (55, 85):
        g.spike(X(74) + dx)
    g.click(74)
    # salto + orbe amarillo
    g.single(76)
    g.orb(YELLOW_ORB, X(77), 60)
    g.click(77, "orb")
    for dx in (-15, 15, 45, 75):
        g.spike(X(77) + dx)
    g.portal_stack(P_BALL, X(80), [45, 105])

    # ===================== 4) BOLA [80, 96) =====================
    ball_section(g, 80, 96, taps=[82, 84, 86, 88, 90, 92], ceil_cell=5)

    # ===================== 5) CUBO [96, 112) =====================
    g.double(98)
    # escaleras: k100, k102, k104 suben un bloque cada una
    for i, k in enumerate((100, 102, 104)):
        top_cell = i  # celda superior de este escalón
        x0, x1 = X(k) + 90, X(k + 2) + 25
        for cell in range(top_cell + 1):
            g.row(x0, x1, 15 + 30 * cell)
        g.click(k)
    for dx in (60, 90, 120):
        g.spike(X(106) + dx)
    g.click(106)
    g.single(108)
    g.orb(YELLOW_ORB, X(109), 60)
    g.click(109, "orb")
    for dx in (-15, 15, 45, 75):
        g.spike(X(109) + dx)
    g.portal_stack(P_WAVE, X(112), [45, 135])

    # ===================== 6) OLA [112, 128) =====================
    wave_section(g, 112, 128)

    # ===================== 7) NAVE [128, 144) =====================
    ship_gates(g, 128, 144, [
        (130, 3, 7), (132, 1, 5), (134, 4, 8), (136, 2, 6), (138, 5, 9), (140, 2, 6), (142, 2, 6),
    ])
    portal_gate(g, 144, P_UFO)

    # ===================== 8) OVNI [144, 160) =====================
    ship_gates(g, 144, 160, [
        (146, 2, 7), (148, 4, 9), (150, 1, 6), (152, 3, 8), (154, 0, 5), (156, 3, 8), (158, 1, 6),
    ])
    portal_gate(g, 160, P_SHIP)

    # ===================== 9) NAVE TÚNEL [160, 176) =====================
    tunnel_section(g, 160, 176, floors=[(162, 2), (164, 3), (166, 4), (168, 3), (170, 2), (172, 1), (174, 0)])
    g.portal_stack(P_CUBE, X(176), [45, 105])

    # ===================== 10) CUBO CLÍMAX [176, 208) =====================
    g.pad(YELLOW_PAD, X(178))
    for dx in (45, 75, 105, 135):
        g.spike(X(178) + dx)
    g.single(180)
    # salto + doble orbe
    g.single(182)
    g.orb(YELLOW_ORB, X(183), 60)
    g.click(183, "orb")
    g.orb(YELLOW_ORB, X(184), 96)
    g.click(184, "orb")
    g.row(X(183) - 15, X(185) + 15, 15, kind="spike")
    # pad azul -> correr por el techo con gravedad invertida
    g.pad(BLUE_PAD, X(187))
    g.row(X(187) - 15, X(193) + 45, 195)          # techo
    g.spike(X(189) + 67, 165, flip=True)
    g.click(189)
    g.spike(X(191) + 52, 165, flip=True)
    g.spike(X(191) + 82, 165, flip=True)
    g.click(191)
    g.portal_stack(P_GRAV_NORMAL, X(193) + 30, [150, 75])
    g.double(196)
    g.single(198)
    g.box(200, 2)
    g.double(202)
    g.pad(YELLOW_PAD, X(204))
    for dx in (45, 75, 105, 135):
        g.spike(X(204) + dx)
    g.single(206)
    g.portal_stack(P_BALL, X(208), [45, 105])

    # ===================== 11) BOLA [208, 224) =====================
    ball_section(g, 208, 224, taps=[210, 212, 214, 216, 218, 220], ceil_cell=4)

    # ===================== 12) CUBO FINAL [224, 241) =====================
    g.single(226)
    g.single(228)
    g.double(230)
    g.single(232)
    return g


def ship_gates(g: Gameplay, k0, k1, gates, mode="ship"):
    """Compuertas: columnas de 2 bloques de ancho. (beat, celda_baja, celda_alta): hueco entre
    y=30*celda_baja y y=30*celda_alta. Techo de bloques en la celda 9 (270..300)."""
    g.row(X(k0) + 45, X(k1) - 45, 285)
    guide = []
    for k, lo, hi in gates:
        for col in (0, 30):
            x = X(k) + col
            for cell in range(0, lo):
                g.block(x, 15 + 30 * cell)
            for cell in range(hi, 9):
                g.block(x, 15 + 30 * cell)
        guide.append((X(k), 15 * (lo + hi)))
    g.guides.append((k0, k1, guide))


def ball_section(g: Gameplay, k0, k1, taps, ceil_cell):
    """Bola entre el piso (y=0) y un techo de bloques en ceil_cell. Cada toque cambia de lado.
    Picos en el lado del que se acaba de salir, desde X(k)+75 hasta X(siguiente toque)."""
    ceil_y = 15 + 30 * ceil_cell
    spike_ceiling_y = ceil_y - 30
    g.row(X(k0) + 45, X(k1) - 75, ceil_y)
    side = "floor"
    for i, k in enumerate(taps):
        nxt = taps[i + 1] if i + 1 < len(taps) else k + 2
        x = X(k) + 75
        while x <= X(nxt) + 0.01:
            if side == "floor":
                g.spike(x, 15)
            else:
                g.spike(x, spike_ceiling_y, flip=True)
            x += 30
        g.click(k, "flip")
        side = "ceiling" if side == "floor" else "floor"
    # al final: portales de gravedad normal (por si acaso) y portal de cubo
    g.portal_stack(P_GRAV_NORMAL, X(k1 - 1) + 40, [45, 120])
    g.portal_stack(P_CUBE, X(k1) + 40, [45, 135])


def wave_section(g: Gameplay, k0, k1):
    """Ola entre el piso y un techo de bloques en la celda 8 (240..270). Pilares alternados."""
    g.row(X(k0) + 45, X(k1) - 45, 255)
    guide = []
    for i, k in enumerate(range(k0 + 2, k1, 2)):
        for col in (0, 30):
            x = X(k) + col
            if i % 2 == 0:  # pilar de abajo + pico arriba
                for cell in (0, 1, 2):
                    g.block(x, 15 + 30 * cell)
                g.spike(x, 105)
            else:  # pilar de arriba + pico abajo (invertido)
                for cell in (5, 6, 7):
                    g.block(x, 15 + 30 * cell)
                g.spike(x, 135, flip=True)
        guide.append((X(k), 175 if i % 2 == 0 else 65))
    g.guides.append((k0, k1, guide))
    portal_gate(g, k1, P_SHIP, top_cells=(6, 7, 8))


def portal_gate(g: Gameplay, k, oid, top_cells=(6, 7, 8, 9)):
    """Compuerta justo antes de un portal de modo volador: deja libre solo y=0..180, para que el
    jugador toque sí o sí uno de los dos portales apilados (y=45 y y=135, ambos bajos, así el
    juego calcula los límites de la zona siempre igual)."""
    for col in (-45, -15):
        for cell in top_cells:
            g.block(X(k) + col, 15 + 30 * cell)
    g.portal_stack(oid, X(k), [45, 135])


def tunnel_section(g: Gameplay, k0, k1, floors):
    """Túnel de nave: piso y techo de una capa de bloques, hueco de 4 bloques (120)."""
    g.row(X(k0) + 45, X(k1) - 45, 285)
    guide = []
    for i, (k, f) in enumerate(floors):
        kn = floors[i + 1][0] if i + 1 < len(floors) else k1
        x = X(k)
        end = X(kn) - 15 if i + 1 < len(floors) else X(k1) - 60
        while x <= end + 0.01:
            if f > 0:
                g.block(x, 15 + 30 * (f - 1), role="tunnel")
            c = f + 4
            if c < 9:
                g.block(x, 15 + 30 * c, role="tunnel")
            x += 30
        guide.append((X(k) + 60, 30 * f + 60))
    g.guides.append((k0, k1, guide))
