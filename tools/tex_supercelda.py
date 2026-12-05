"""Texturas de la v2 (supercelda): tornado, nubes, escombros, granizo, hojas... (las llama gen_textures.py).

Todas son procedurales y deterministas (semillas fijas).
"""
from __future__ import annotations

import numpy as np
from PIL import Image, ImageDraw

# Distribución del embudo (la usa también gen_entities.py para los UV).
FUNNEL_W, FUNNEL_H = 256, 512
FUNNEL_BANDS, FUNNEL_BAND_H = 16, 32
# Funda brillante (aditiva) del embudo: mismas bandas, más angosta.
GLOW_W = 128
# Banda de polvo de la base (se repite en horizontal).
DUST_BAND_W, DUST_BAND_H = 256, 64
CLOUD_TEX = 256
CLOUD_TILE = 64
DEBRIS_KINDS = 12


def rgba(arr: np.ndarray) -> Image.Image:
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")


def hex_rgb(h: str) -> np.ndarray:
    h = h.lstrip("#")
    return np.array([int(h[i : i + 2], 16) for i in (0, 2, 4)], dtype=np.float64)


def smoothstep(e0: float, e1: float, x: np.ndarray) -> np.ndarray:
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def lattice(w: int, h: int, cx: int, cy: int, rng: np.random.Generator, wrap_x: bool = False, wrap_y: bool = False) -> np.ndarray:
    """Ruido de valor en [0, 1] con celdas de cx × cy píxeles; opcionalmente repetible en x/y."""
    gw = w // cx if wrap_x else w // cx + 2
    gh = h // cy if wrap_y else h // cy + 2
    grid = rng.random((gh, gw))
    xs = np.arange(w)[None, :] / cx
    ys = np.arange(h)[:, None] / cy
    x0 = np.floor(xs).astype(int)
    y0 = np.floor(ys).astype(int)
    fx = xs - x0
    fy = ys - y0
    fx = fx * fx * (3 - 2 * fx)
    fy = fy * fy * (3 - 2 * fy)
    x1 = (x0 + 1) % gw if wrap_x else x0 + 1
    y1 = (y0 + 1) % gh if wrap_y else y0 + 1
    x0 = x0 % gw if wrap_x else x0
    y0 = y0 % gh if wrap_y else y0
    a = grid[y0, x0] * (1 - fx) + grid[y0, x1] * fx
    b = grid[y1, x0] * (1 - fx) + grid[y1, x1] * fx
    return a * (1 - fy) + b * fy


def fbm(w: int, h: int, cell: int, rng: np.random.Generator, octaves: int = 4, wrap: bool = False) -> np.ndarray:
    total = np.zeros((h, w))
    amp, norm = 1.0, 0.0
    for o in range(octaves):
        c = max(1, cell >> o)
        total += amp * lattice(w, h, c, c, rng, wrap, wrap)
        norm += amp
        amp *= 0.5
    return total / norm


def radial_dist(size: int) -> np.ndarray:
    ys, xs = np.mgrid[0:size, 0:size]
    c = (size - 1) / 2
    return np.hypot(xs - c, ys - c) / (size / 2)


def white(alpha: np.ndarray, shade: np.ndarray | None = None) -> Image.Image:
    h, w = alpha.shape
    rgb = np.full((h, w, 3), 255.0)
    if shade is not None:
        rgb *= np.clip(shade, 0, 1)[..., None]
    return rgba(np.dstack([rgb, np.clip(alpha, 0, 1) * 255]))


# ----------------------------------------------------------------------------- tornado


def tornado_funnel() -> Image.Image:
    """Bandas del embudo (de arriba hacia abajo): gris de nube arriba, polvo café abajo.

    Se repite en horizontal (el render controller la desplaza) y cada banda se desvanece arriba y
    abajo para que los anillos que se enciman no marquen líneas.
    """
    w, h = FUNNEL_W, FUNNEL_H
    rng = np.random.default_rng(301)
    streak = (
        0.5 * lattice(w, h, 8, 48, rng, wrap_x=True)
        + 0.32 * lattice(w, h, 4, 20, rng, wrap_x=True)
        + 0.18 * lattice(w, h, 2, 8, rng, wrap_x=True)
    )
    blob = lattice(w, h, 32, 32, rng, wrap_x=True)
    for y in range(h):  # inclinadas, como si subieran girando
        streak[y] = np.roll(streak[y], int(0.45 * y))
        blob[y] = np.roll(blob[y], int(0.2 * y))
    t = np.linspace(0, 1, h)[:, None, None]
    # v3: más claros (gris y café claro) para que se vea en la oscuridad de la tormenta.
    top, mid, bot = hex_rgb("#6c7078"), hex_rgb("#7a766f"), hex_rgb("#8c7c68")
    base = np.where(t < 0.5, top + (mid - top) * (t / 0.5), mid + (bot - mid) * ((t - 0.5) / 0.5))
    shade = (0.7 + 0.42 * streak + 0.14 * (blob - 0.5))[..., None]
    rgb = base * shade
    alpha = np.clip((streak - 0.26) * 1.9 + 0.32 * blob, 0, 1) * (0.72 + 0.26 * t[..., 0])
    alpha *= band_fade(h)[:, None]
    return rgba(np.dstack([rgb, alpha * 255]))


def band_fade(h: int) -> np.ndarray:
    """Cada banda del embudo se desvanece arriba y abajo (los anillos se enciman sin marcar líneas)."""
    fade = np.zeros(h)
    for j in range(FUNNEL_BANDS):
        rows = np.arange(j * FUNNEL_BAND_H, (j + 1) * FUNNEL_BAND_H)
        local = (rows - j * FUNNEL_BAND_H) / FUNNEL_BAND_H
        fade[rows] = smoothstep(0, 0.16, local) * smoothstep(0, 0.16, 1 - local)
    return fade


def tornado_glow() -> Image.Image:
    """Funda aditiva: rayas verticales tenues gris claro; de noche le da silueta al embudo."""
    w, h = GLOW_W, FUNNEL_H
    rng = np.random.default_rng(305)
    streak = 0.6 * lattice(w, h, 8, 64, rng, wrap_x=True) + 0.4 * lattice(w, h, 3, 24, rng, wrap_x=True)
    for y in range(h):
        streak[y] = np.roll(streak[y], int(0.3 * y))
    k = np.clip((streak - 0.3) * 1.6, 0, 1) * band_fade(h)[:, None]
    rgb = np.dstack([38 * k, 41 * k, 47 * k])
    return rgba(np.dstack([rgb, k * 255]))


def tornado_dust_band() -> Image.Image:
    """Banda de polvo y escombro que gira en la base (se repite en horizontal)."""
    w, h = DUST_BAND_W, DUST_BAND_H
    rng = np.random.default_rng(306)
    n = 0.6 * lattice(w, h, 16, 8, rng, wrap_x=True) + 0.4 * lattice(w, h, 6, 4, rng, wrap_x=True)
    for y in range(h):
        n[y] = np.roll(n[y], int(0.6 * y))
    t = np.linspace(0, 1, h)[:, None]
    alpha = np.clip((n - 0.25) * 1.8, 0, 1) * smoothstep(0, 0.45, t) * smoothstep(1, 0.85, t) * 0.85
    base = hex_rgb("#8a7a66")
    rgb = base * (0.75 + 0.35 * n)[..., None]
    return rgba(np.dstack([rgb, alpha * 255]))


def tornado_cloud() -> Image.Image:
    """Nube pared: 16 manchas de nube oscura (64×64) con borde suave, para planos sueltos."""
    s = CLOUD_TEX
    rng = np.random.default_rng(302)
    n = fbm(s, s, 32, rng, 5, wrap=True)
    detail = fbm(s, s, 8, rng, 3, wrap=True)
    tiles = s // CLOUD_TILE
    d = np.tile(radial_dist(CLOUD_TILE), (tiles, tiles))
    lump = n + 0.35 * (detail - 0.5)
    alpha = np.clip((lump - 0.15) * 2.4 - d**2 * 1.1 + 0.7, 0, 1) * smoothstep(1.02, 0.8, d)
    base = hex_rgb("#3b3e45")
    light = hex_rgb("#6c7079")
    k = np.clip(0.3 + 0.9 * (lump - 0.3), 0, 1)[..., None]
    rgb = base * (1 - k) + light * k
    return rgba(np.dstack([rgb, alpha * 255]))


# ----------------------------------------------------------------------------- escombros


def debris_tile(kind: int) -> Image.Image:
    """Textura 16×16 del cubo de escombro (aproximación propia de cada material)."""
    rng = np.random.default_rng(400 + kind)
    n = lattice(16, 16, 3, 3, rng) * 0.6 + rng.random((16, 16)) * 0.4
    a = np.full((16, 16), 255.0)

    def mix(c1: str, c2: str, m: np.ndarray) -> np.ndarray:
        return hex_rgb(c1) * (1 - m[..., None]) + hex_rgb(c2) * m[..., None]

    if kind == 0:  # tierra
        rgb = mix("#4e3524", "#8a6142", n)
    elif kind == 1:  # pasto con tierra
        rgb = mix("#4e3524", "#8a6142", n)
        top = np.arange(16)[:, None] < 4 + (rng.random((1, 16)) * 3).astype(int)
        rgb[np.broadcast_to(top, (16, 16))] = mix("#3f7a2a", "#74b44a", n)[np.broadcast_to(top, (16, 16))]
    elif kind == 2:  # piedra
        rgb = mix("#5d5d5f", "#9a9a9c", n)
    elif kind == 3:  # tablones
        rgb = mix("#7a5630", "#b88a54", n)
        for y in (3, 7, 11, 15):
            rgb[y] *= 0.62
        for y0, x in ((0, 5), (4, 11), (8, 3), (12, 9)):
            rgb[y0 : y0 + 4, x] *= 0.7
    elif kind == 4:  # tronco
        stripes = lattice(16, 16, 2, 8, rng)
        rgb = mix("#3d2a17", "#6f5232", stripes)
    elif kind == 5:  # hojas (con huecos)
        rgb = mix("#2a5a1c", "#5e9a3a", n)
        a[rng.random((16, 16)) < 0.18] = 0
    elif kind == 6:  # arena
        rgb = mix("#c9b37a", "#ead9a4", n)
    elif kind == 7:  # vidrio
        rgb = np.full((16, 16, 3), 0.0) + hex_rgb("#cfe8f2")
        a[:] = 70
        a[0, :] = a[-1, :] = a[:, 0] = a[:, -1] = 230
        for i in range(3, 7):
            a[i, i + 2] = 200
    elif kind == 8:  # lana
        rgb = mix("#cfcfcf", "#f5f5f5", lattice(16, 16, 2, 2, rng))
    elif kind == 9:  # ladrillo
        rgb = mix("#8a3b2c", "#b5574a", n)
        mortar = np.zeros((16, 16), bool)
        mortar[[3, 7, 11, 15], :] = True
        for row in range(4):
            off = 0 if row % 2 == 0 else 4
            for x in range(off, 16, 8):
                mortar[row * 4 : row * 4 + 4, x] = True
        rgb[mortar] = hex_rgb("#a59d93")
    elif kind == 10:  # metal
        rgb = mix("#8d9196", "#d6d9dd", lattice(16, 16, 8, 2, rng))
        for y, x in ((2, 2), (2, 13), (13, 2), (13, 13)):
            rgb[y, x] = hex_rgb("#5a5e63")
    else:  # nieve
        rgb = mix("#dfe7ee", "#ffffff", n)
    return rgba(np.dstack([rgb, a]))


# ----------------------------------------------------------------------------- aura del Núcleo


def aura() -> Image.Image:
    """64×128: arriba un anillo de energía, abajo una columna de brillo."""
    out = np.zeros((128, 64, 4))
    rng = np.random.default_rng(500)
    d = radial_dist(64)
    noise = lattice(64, 64, 4, 4, rng)
    ring = np.exp(-((d - 0.78) ** 2) / 0.004) * (0.6 + 0.4 * noise) + np.exp(-((d - 0.6) ** 2) / 0.002) * 0.45
    ring *= d < 1
    col = np.array([0.55, 0.9, 1.0]) * 255
    out[:64, :, :3] = col + (255 - col) * np.clip(ring, 0, 1)[..., None] * 0.6
    out[:64, :, 3] = np.clip(ring, 0, 1) * 255
    ys, xs = np.mgrid[0:64, 0:64]
    x = (xs - 31.5) / 32
    y = ys / 63
    beam = np.exp(-(x**2) / 0.05) * (1 - y) ** 0.6 * (0.75 + 0.25 * lattice(64, 64, 2, 6, rng))
    out[64:, :, :3] = col + (255 - col) * np.clip(beam, 0, 1)[..., None] * 0.7
    out[64:, :, 3] = np.clip(beam, 0, 1) * 220
    return rgba(out)


# ----------------------------------------------------------------------------- partículas


def cloud_puffs() -> Image.Image:
    """Atlas 256×256 con 4 bolas de nube (128×128): blancas (se tiñen), más oscuras abajo."""
    out = Image.new("RGBA", (256, 256))
    for i in range(4):
        rng = np.random.default_rng(600 + i)
        s = 128
        n = fbm(s, s, 32, rng, 5)
        d = radial_dist(s)
        ys = np.linspace(0, 1, s)[:, None]
        lump = n + 0.25 * (lattice(s, s, 12, 12, rng) - 0.5)
        alpha = np.clip((lump - 0.25) * 2.6 - (d**2) * 2.2 + 1.05, 0, 1) * smoothstep(1.0, 0.82, d)
        shade = 1.0 - 0.32 * ys - 0.18 * (1 - lump)
        out.paste(white(alpha, np.broadcast_to(shade, (s, s))), ((i % 2) * 128, (i // 2) * 128))
    return out


def cloud_sheet() -> Image.Image:
    rng = np.random.default_rng(610)
    s = 128
    n = fbm(s, s, 32, rng, 5)
    d = radial_dist(s)
    alpha = np.clip((n - 0.2) * 2.0 - d**2 * 1.4 + 0.55, 0, 1) * smoothstep(1.0, 0.8, d) * 0.9
    return white(alpha, 0.9 + 0.1 * n)


def rain_curtain() -> Image.Image:
    rng = np.random.default_rng(620)
    w, h = 64, 256
    streaks = 0.6 * lattice(w, h, 2, 64, rng) + 0.4 * lattice(w, h, 1, 16, rng)
    ys = np.linspace(0, 1, h)[:, None]
    xs = np.linspace(-1, 1, w)[None, :]
    alpha = np.clip(streaks - 0.35, 0, 1) * 1.8 * smoothstep(0, 0.18, ys) * smoothstep(1.0, 0.75, ys) * (1 - np.abs(xs) ** 2)
    return white(np.clip(alpha, 0, 0.85))


SHEET = 128
SHEET_FRAMES = 4


def rain_sheet() -> Image.Image:
    """128×512: lámina de lluvia de huracán (las "olas" que cruzan con el viento), 4 cuadros.

    Miles de rayitas verticales de distinto largo y brillo, agrupadas en manchones (la lluvia viene
    a golpes), sobre un velo muy tenue. El dibujo se repite de arriba abajo y cada cuadro lo baja un
    cuarto: en bucle, las rayitas caen. Los bordes se desvanecen en cada cuadro para que no se note.
    """
    rng = np.random.default_rng(650)
    s = SHEET
    streaks = np.zeros((s, s))
    for _ in range(650):
        x = int(rng.integers(0, s))
        y0 = int(rng.integers(0, s))
        length = int(rng.integers(10, 56))
        k = rng.uniform(0.35, 1.0)
        t = np.arange(length) / max(1, length - 1)
        ys = (y0 + np.arange(length)) % s
        # Cada rayita es más clara al centro y se apaga en las puntas.
        line = k * np.sin(np.pi * t) ** 0.6
        streaks[ys, x] = np.maximum(streaks[ys, x], line)
        streaks[ys, (x + 1) % s] = np.maximum(streaks[ys, (x + 1) % s], line * 0.35)
    clumps = lattice(s, s, 32, 32, rng, wrap_x=True, wrap_y=True)
    veil = 0.16 * lattice(s, s, 16, 16, rng, wrap_x=True, wrap_y=True)
    field = streaks * (0.12 + 1.15 * clumps**1.6) + veil
    xs = np.linspace(-1, 1, s)[None, :]
    ys = np.linspace(0, 1, s)[:, None]
    edges = (1 - np.abs(xs) ** 3) * smoothstep(0, 0.2, ys) * smoothstep(1.0, 0.7, ys)
    frames = [np.roll(field, f * s // SHEET_FRAMES, axis=0) * edges for f in range(SHEET_FRAMES)]
    shades = [np.roll(0.92 + 0.08 * clumps, f * s // SHEET_FRAMES, axis=0) for f in range(SHEET_FRAMES)]
    return white(np.clip(np.vstack(frames), 0, 0.9), np.vstack(shades))


def hailstones() -> Image.Image:
    out = np.zeros((8, 16, 4))
    for i, r in enumerate((3.4, 2.8)):
        ys, xs = np.mgrid[0:8, 0:8]
        d = np.hypot(xs - 3.5, ys - 3.5) / r
        a = np.clip(1.3 - d, 0, 1)
        hi = np.exp(-((xs - 2.3) ** 2 + (ys - 2.3) ** 2) / 2.0)
        rgb = np.dstack([np.full((8, 8), 210.0), np.full((8, 8), 228.0), np.full((8, 8), 240.0)]) + 45 * hi[..., None]
        out[:, i * 8 : i * 8 + 8, :3] = rgb
        out[:, i * 8 : i * 8 + 8, 3] = a * 255
    return rgba(out)


def ice_chip() -> Image.Image:
    a = np.zeros((8, 8))
    for y, x0, x1 in ((1, 3, 4), (2, 2, 5), (3, 2, 6), (4, 1, 6), (5, 2, 5), (6, 3, 4)):
        a[y, x0 : x1 + 1] = 1
    return white(a * 0.9, np.full((8, 8), 0.95))


def leaves() -> Image.Image:
    """32×8: 4 formas de hoja blancas (el color lo pone la partícula)."""
    shapes = [
        ["...##...", "..####..", ".######.", ".######.", "..####..", "...##...", "...#....", "...#...."],
        ["....##..", "...###..", "..####..", ".####...", ".###....", "##......", "#.......", "........"],
        ["..#..#..", ".##..##.", ".######.", "..####..", "..####..", "...##...", "...#....", "........"],
        ["........", "..###...", ".#####..", "#######.", ".#####..", "..###...", "....#...", ".....#.."],
    ]
    out = np.zeros((8, 32, 4))
    for i, rows in enumerate(shapes):
        for y, row in enumerate(rows):
            for x, ch in enumerate(row):
                if ch == "#":
                    vein = 0.82 if x in (3, 4) else 1.0
                    out[y, i * 8 + x] = (255 * vein, 255 * vein, 255 * vein, 255)
    return rgba(out)


def grass_blades() -> Image.Image:
    out = np.zeros((8, 16, 4))
    for x, top in ((2, 0), (4, 1), (5, 3), (10, 1), (12, 0), (13, 2)):
        out[top:, x] = (255, 255, 255, 255)
    return rgba(out)


def dust() -> Image.Image:
    rng = np.random.default_rng(630)
    s = 64
    n = fbm(s, s, 16, rng, 4)
    d = radial_dist(s)
    alpha = np.clip((n - 0.2) * 1.8 - d**2 * 1.5 + 0.7, 0, 1) * smoothstep(1.0, 0.7, d)
    return white(alpha * 0.85, 0.85 + 0.15 * n)


def wisp() -> Image.Image:
    rng = np.random.default_rng(640)
    w, h = 32, 64
    xs = np.linspace(-1, 1, w)[None, :]
    ys = np.linspace(0, 1, h)[:, None]
    n = lattice(w, h, 4, 16, rng)
    alpha = np.exp(-(xs**2) / 0.12) * smoothstep(0, 0.2, ys) * smoothstep(1, 0.7, ys) * (0.5 + 0.5 * n)
    return white(alpha * 0.8)


def splash() -> Image.Image:
    a = np.zeros((16, 16))
    for x, y in ((3, 9), (5, 6), (7, 4), (8, 4), (10, 6), (12, 9), (6, 11), (9, 11), (8, 8), (4, 12), (11, 12)):
        a[y, x] = 1
        if y + 1 < 16:
            a[y + 1, x] = 0.6
    return white(a)


CHUNK_KINDS = 8


def chunks() -> Image.Image:
    """64×8: 8 pedacitos de escombro con color propio: madera, tierra, piedra, hojas (los 4 de la v2)
    y tabla, ladrillo, vidrio y lana."""
    colors = ["#7b5531", "#4e3524", "#7d7d80", "#3f7a2a", "#b08a55", "#8e4434", "#a9d3e0", "#d8d4cc"]
    shapes = [
        ["........", "........", "########", "########", "........", "........", "........", "........"],
        ["........", "..###...", ".#####..", ".######.", "..####..", "...#....", "........", "........"],
        ["........", "...##...", "..####..", ".#####..", ".####...", "..##....", "........", "........"],
        ["........", "...#....", "..###...", ".#####..", "..###...", "...#....", "........", "........"],
        ["........", ".######.", ".######.", "........", "........", "........", "........", "........"],
        ["........", ".####...", ".####...", ".####...", "........", "........", "........", "........"],
        ["........", "....#...", "...##...", "..###...", ".##.....", "........", "........", "........"],
        ["........", "..####..", ".######.", ".######.", "..####..", "........", "........", "........"],
    ]
    out = np.zeros((8, 8 * CHUNK_KINDS, 4))
    for i, rows in enumerate(shapes):
        c = hex_rgb(colors[i])
        for y, row in enumerate(rows):
            for x, ch in enumerate(row):
                if ch == "#":
                    k = 0.8 + 0.2 * ((x + y) % 3) / 2
                    out[y, i * 8 + x, :3] = c * k
                    out[y, i * 8 + x, 3] = 255
    return rgba(out)


def cracks() -> Image.Image:
    """128×128: 4 grietas (2×2) que salen del centro del golpe; oscuras con orilla de tierra clara y
    fondo transparente. Se desvanecen antes de la orilla de cada celda (no se nota el cuadro)."""
    rng = np.random.default_rng(910)
    cell = 64
    out = np.zeros((cell * 2, cell * 2, 4))
    yy, xx = np.mgrid[0:cell, 0:cell]
    r = np.hypot(xx - cell / 2 + 0.5, yy - cell / 2 + 0.5)
    edge = smoothstep(31, 22, r)
    for c in range(4):
        rim = Image.new("L", (cell, cell), 0)
        dark = Image.new("L", (cell, cell), 0)
        dr, dd = ImageDraw.Draw(rim), ImageDraw.Draw(dark)

        def walk(x: float, y: float, a: float, length: float, width: float, branches: bool) -> None:
            # Tramos rectos con quiebres marcados: así se ve tierra partida y no raíces.
            steps = 5
            pts = [(x, y)]
            heading = a
            for k in range(steps):
                a = heading + rng.uniform(-0.75, 0.75)
                x += np.cos(a) * length / steps
                y += np.sin(a) * length / steps
                pts.append((x, y))
                if branches and k in (1, 3) and rng.random() < 0.45:
                    walk(x, y, a + rng.choice([-1, 1]) * rng.uniform(0.7, 1.2), length * rng.uniform(0.25, 0.4), 1, False)
            for k in range(len(pts) - 1):
                w = max(1, round(width * (1 - k / len(pts))))
                dr.line([pts[k], pts[k + 1]], fill=255, width=w + 2)
                dd.line([pts[k], pts[k + 1]], fill=255, width=w)

        n = int(rng.integers(5, 8))
        for k in range(n):
            a = 2 * np.pi * (k + rng.uniform(-0.3, 0.3)) / n
            walk(cell / 2 + rng.uniform(-2, 2), cell / 2 + rng.uniform(-2, 2), a, rng.uniform(17, 29), 3.2, True)
        rim_a = np.asarray(rim, dtype=float) / 255
        dark_a = np.asarray(dark, dtype=float) / 255
        # Tierra hundida en el centro, muy tenue.
        pit = smoothstep(9, 2, r) * 0.35
        alpha = np.clip(np.maximum.reduce([dark_a, rim_a * 0.6, pit]), 0, 1) * edge
        # Orilla de tierra levantada (clara) y la grieta casi negra.
        k = np.clip(dark_a + pit, 0, 1)
        rgb = np.stack([150 - 124 * k, 128 - 108 * k, 100 - 84 * k], axis=-1)
        y0, x0 = (c // 2) * cell, (c % 2) * cell
        out[y0 : y0 + cell, x0 : x0 + cell, :3] = rgb
        out[y0 : y0 + cell, x0 : x0 + cell, 3] = alpha * 255
    return rgba(out)


def all_textures() -> dict[str, Image.Image]:
    """Ruta (sin extensión, relativa al RP) → imagen."""
    tex: dict[str, Image.Image] = {
        "textures/entity/desastres/tornado_embudo": tornado_funnel(),
        "textures/entity/desastres/tornado_nube": tornado_cloud(),
        "textures/entity/desastres/tornado_brillo": tornado_glow(),
        "textures/entity/desastres/tornado_polvo_base": tornado_dust_band(),
        "textures/entity/desastres/aura": aura(),
        "textures/particle/desastres/nube_bola": cloud_puffs(),
        "textures/particle/desastres/nube_base": cloud_sheet(),
        "textures/particle/desastres/cortina": rain_curtain(),
        "textures/particle/desastres/lamina": rain_sheet(),
        "textures/particle/desastres/granizo": hailstones(),
        "textures/particle/desastres/hielo": ice_chip(),
        "textures/particle/desastres/hoja": leaves(),
        "textures/particle/desastres/pasto": grass_blades(),
        "textures/particle/desastres/polvo": dust(),
        "textures/particle/desastres/hilo": wisp(),
        "textures/particle/desastres/salpicadura": splash(),
        "textures/particle/desastres/escombros": chunks(),
        "textures/particle/desastres/grietas": cracks(),
    }
    for k in range(DEBRIS_KINDS):
        tex[f"textures/entity/desastres/escombro_{k}"] = debris_tile(k)
    return tex
