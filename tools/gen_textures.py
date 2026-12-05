#!/usr/bin/env python3
"""Genera todas las texturas del add-on (deterministas).

Uso: python3 tools/gen_textures.py
"""
from __future__ import annotations

import math
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import tex_apagon
import tex_supercelda

ROOT = Path(__file__).resolve().parent.parent
RP = ROOT / "packs" / "RP"
BP = ROOT / "packs" / "BP"


def save(img: Image.Image, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path, optimize=True)


def rgba(arr: np.ndarray) -> Image.Image:
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")


def hex_rgb(h: str) -> np.ndarray:
    h = h.lstrip("#")
    return np.array([int(h[i : i + 2], 16) for i in (0, 2, 4)], dtype=np.float64)


def value_noise(w: int, h: int, cell: int, rng: np.random.Generator) -> np.ndarray:
    """Ruido suave en [0, 1] (interpolación bilineal de una rejilla aleatoria)."""
    gw, gh = w // cell + 2, h // cell + 2
    grid = rng.random((gh, gw))
    ys, xs = np.mgrid[0:h, 0:w] / cell
    x0, y0 = xs.astype(int), ys.astype(int)
    fx, fy = xs - x0, ys - y0
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a = grid[y0, x0] * (1 - fx) + grid[y0, x0 + 1] * fx
    b = grid[y0 + 1, x0] * (1 - fx) + grid[y0 + 1, x0 + 1] * fx
    return a * (1 - fy) + b * fy


# ----------------------------------------------------------------------------- bloque


def material(w: int, h: int, dark: str, light: str, seed: int, cell: int = 3, grain: float = 0.25) -> np.ndarray:
    rng = np.random.default_rng(seed)
    n = 0.6 * value_noise(w, h, cell, rng) + 0.4 * rng.random((h, w)) * grain / 0.25
    n = np.clip(n, 0, 1)[..., None]
    rgb = hex_rgb(dark) * (1 - n) + hex_rgb(light) * n
    return np.dstack([rgb, np.full((h, w), 255.0)])


def copper(w: int, h: int, seed: int) -> np.ndarray:
    img = material(w, h, "#7a3b22", "#e48a52", seed, cell=2)
    rng = np.random.default_rng(seed + 1)
    # brillo en la fila superior y sombra en la inferior para dar volumen
    img[0, :, :3] = np.minimum(255, img[0, :, :3] * 1.25)
    # manchas de óxido verde azulado
    mask = rng.random((h, w)) < 0.06
    img[mask, :3] = hex_rgb("#4fae97")
    return img


def block_base_texture() -> Image.Image:
    """Atlas 64x64 del Núcleo de Tormenta (regiones mapeadas cara por cara en la geometría)."""
    tex = np.zeros((64, 64, 4))
    # base_top 14x14 en (0,0) y base_side 14x2 en (0,14)
    basalt = material(16, 16, "#15131b", "#38333f", 11, cell=3)
    top = basalt[:14, :14].copy()
    # borde de cobre
    cu = copper(14, 14, 12)
    border = np.zeros((14, 14), bool)
    border[0, :] = border[-1, :] = border[:, 0] = border[:, -1] = True
    top[border] = cu[border]
    # circuito brillante: anillo y cuatro trazos hacia el centro
    glow = hex_rgb("#62e6ff")
    yy, xx = np.mgrid[0:14, 0:14]
    r = np.hypot(xx - 6.5, yy - 6.5)
    ring = (r > 4.2) & (r < 5.2)
    spokes = ((xx == 6) | (xx == 7)) & ((yy < 3) | (yy > 10)) | ((yy == 6) | (yy == 7)) & ((xx < 3) | (xx > 10))
    for m, k in ((ring, 1.0), (spokes & ~border, 0.85)):
        top[m, :3] = glow * k
    top[5:9, 5:9, :3] = hex_rgb("#2a2f3a")  # donde va la columna
    tex[0:14, 0:14] = top
    side = material(14, 2, "#1b1822", "#3a3542", 13, cell=1)
    side[0, :, :3] = copper(14, 1, 14)[0, :, :3]
    tex[14:16, 0:14] = side
    # pedestal: top 10x10 en (16,0), lado 10x2 en (16,10)
    ped = material(10, 10, "#24212c", "#4a4553", 21, cell=2)
    ped[[0, -1], :, :3] = hex_rgb("#5a5563")
    ped[:, [0, -1], :3] = hex_rgb("#5a5563")
    ped[4:6, :, :3] = np.maximum(ped[4:6, :, :3], hex_rgb("#3fb7d9") * 0.8)
    ped[:, 4:6, :3] = np.maximum(ped[:, 4:6, :3], hex_rgb("#3fb7d9") * 0.8)
    tex[0:10, 16:26] = ped
    ped_side = material(10, 2, "#2a2632", "#4e4858", 22, cell=1)
    ped_side[1, ::3, :3] = hex_rgb("#62e6ff")
    tex[10:12, 16:26] = ped_side
    # columna central: lados 3x7 en (28,0), tapa 3x3 en (28,8)
    rod = material(3, 7, "#3a404b", "#7a8494", 31, cell=1)
    rod[:, 0, :3] *= 0.7
    rod[:, 2, :3] = np.minimum(255, rod[:, 2, :3] * 1.2)
    tex[0:7, 28:31] = rod
    tex[8:11, 28:31] = material(3, 3, "#4a515c", "#8a94a4", 32, cell=1)
    # cobre genérico 16x8 en (32,0)
    tex[0:8, 32:48] = copper(16, 8, 41)
    # pilares de acero oscuro 8x8 en (48,0) con bandas de cobre
    pyl = material(8, 8, "#2c3038", "#59606c", 51, cell=1)
    pyl[2, :, :3] = copper(8, 1, 52)[0, :, :3]
    pyl[5, :, :3] = copper(8, 1, 53)[0, :, :3]
    tex[0:8, 48:56] = pyl
    # puntas brillantes 4x4 en (56,0)
    tip = np.zeros((4, 4, 4))
    tip[...] = [180, 245, 255, 255]
    tip[1:3, 1:3, :3] = 255
    tex[0:4, 56:60] = tip
    return rgba(tex)


def crystal_flipbook(frames: int = 8) -> Image.Image:
    """Cristal eléctrico animado: tira vertical de cuadros de 16x16."""
    out = np.zeros((16 * frames, 16, 4))
    rng = random.Random(77)
    yy, xx = np.mgrid[0:16, 0:16]
    for f in range(frames):
        phase = f / frames * 2 * math.pi
        pulse = 0.75 + 0.25 * math.sin(phase)
        # facetas: degradado diagonal + núcleo brillante
        facet = 0.55 + 0.25 * ((xx + yy) % 8 < 4) + 0.2 * ((xx - yy) % 6 < 2)
        d = np.hypot(xx - 7.5, yy - 7.5) / 10.6
        core = np.clip(1 - d, 0, 1) ** 1.6 * pulse
        base = hex_rgb("#1b6fd1")[None, None] * facet[..., None]
        light = hex_rgb("#bff6ff")[None, None]
        rgb = base * (1 - core[..., None]) + light * core[..., None]
        # Opaco: todas las partes de un bloque deben usar el mismo render_method y el modelo es "opaque".
        frame = np.dstack([rgb, np.full_like(core, 255.0)])
        # chispas que recorren el cristal
        for _ in range(4):
            x, y = rng.randrange(16), rng.randrange(16)
            for _ in range(rng.randrange(2, 5)):
                if 0 <= x < 16 and 0 <= y < 16:
                    frame[y, x] = [255, 255, 255, 255]
                x += rng.choice((-1, 0, 1))
                y += rng.choice((-1, 1))
        # aristas
        frame[[0, -1], :, :3] = np.minimum(255, frame[[0, -1], :, :3] * 1.3)
        frame[:, [0, -1], :3] = np.minimum(255, frame[:, [0, -1], :3] * 1.3)
        out[f * 16 : (f + 1) * 16] = frame
    return rgba(out)


# ----------------------------------------------------------------------------- partículas


def radial(size: int, power: float = 2.0) -> np.ndarray:
    yy, xx = np.mgrid[0:size, 0:size]
    c = (size - 1) / 2
    d = np.hypot(xx - c, yy - c) / c
    return np.clip(1 - d, 0, 1) ** power


def white_alpha(alpha: np.ndarray) -> Image.Image:
    h, w = alpha.shape
    return rgba(np.dstack([np.full((h, w, 3), 255.0), alpha * 255]))


def particle_textures() -> dict[str, Image.Image]:
    tex: dict[str, Image.Image] = {}
    tex["glow"] = white_alpha(radial(32, 1.8))
    # segmento de rayo: a lo largo de X (lookat_direction alinea X con la dirección)
    yy = np.linspace(-1, 1, 8)[:, None]
    core = np.exp(-(yy**2) / 0.08) * np.ones((1, 32))
    tex["bolt"] = white_alpha(core)
    # chispa: cabeza brillante a la derecha, cola que se desvanece
    xs = np.linspace(0, 1, 16)[None, :]
    ys = np.linspace(-1, 1, 4)[:, None]
    tex["spark"] = white_alpha((xs**1.5) * np.exp(-(ys**2) / 0.3))
    # gota de lluvia alargada a lo largo de X
    xs = np.linspace(-1, 1, 32)[None, :]
    ys = np.linspace(-1, 1, 4)[:, None]
    tex["rain"] = white_alpha(np.clip(1 - np.abs(xs) ** 4, 0, 1) * np.exp(-(ys**2) / 0.35) * 0.9)
    # anillo de onda expansiva
    yy, xx = np.mgrid[0:64, 0:64]
    d = np.hypot(xx - 31.5, yy - 31.5) / 31.5
    tex["ring"] = white_alpha(np.exp(-((d - 0.78) ** 2) / 0.006) * (d < 1))
    # humo: 8 cuadros de 32x32 que se abren y desvanecen
    smoke = np.zeros((256, 32))
    rng = np.random.default_rng(5)
    for f in range(8):
        n = value_noise(32, 32, 6, rng)
        r = radial(32, 1.0) * (1.0 - f / 9)
        smoke[f * 32 : (f + 1) * 32] = np.clip(r * (0.55 + 0.6 * n), 0, 1)
    tex["smoke"] = white_alpha(smoke)
    # arcos eléctricos: 4 cuadros de 32x32 con líneas quebradas
    arcs = Image.new("RGBA", (32, 128), (0, 0, 0, 0))
    draw = ImageDraw.Draw(arcs)
    rnd = random.Random(9)
    for f in range(4):
        oy = f * 32
        for _ in range(2):
            x, y = 2, oy + 16 + rnd.randint(-4, 4)
            pts = [(x, y)]
            while x < 30:
                x += rnd.randint(3, 6)
                y = max(oy + 3, min(oy + 28, y + rnd.randint(-6, 6)))
                pts.append((min(x, 30), y))
            draw.line(pts, fill=(255, 255, 255, 255), width=1)
    blur = arcs.filter(ImageFilter.GaussianBlur(1.2))
    tex["arc"] = Image.alpha_composite(blur, arcs)
    # restos: hojas, hoja oscura, tierra y polvo (4 de 8x8)
    deb = np.zeros((8, 32, 4))
    colors = ["#4f8a2f", "#2f5a1f", "#6b4a2b", "#9a948a"]
    rng = np.random.default_rng(8)
    for i, c in enumerate(colors):
        m = radial(8, 0.6) > 0.15
        noise = rng.random((8, 8)) * 0.3 + 0.85
        piece = np.zeros((8, 8, 4))
        piece[..., :3] = hex_rgb(c) * noise[..., None]
        piece[..., 3] = np.where(m & (rng.random((8, 8)) > 0.15), 255, 0)
        deb[:, i * 8 : (i + 1) * 8] = piece
    tex["debris"] = rgba(deb)
    tex["arcoiris"] = rainbow()
    tex["rayo_sol"] = sun_ray()
    return tex


def rainbow() -> Image.Image:
    """Arcoíris (256x128): el centro del arco queda abajo a la mitad. Rojo afuera, violeta adentro, un
    segundo arco tenue con los colores al revés y el cielo un poco más claro adentro del arco."""
    w, h = 256, 128
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float64)
    d = np.hypot(xx - (w - 1) / 2, (h - 1) - yy) / (h - 1)  # 0 en el centro, 1 a la altura de la imagen
    spectrum = np.array(
        [[255, 40, 30], [255, 140, 10], [255, 228, 40], [70, 220, 70], [40, 130, 255], [80, 60, 210], [150, 60, 220]],
        dtype=np.float64,
    )

    def bow(radius: float, width: float, reverse: bool) -> tuple[np.ndarray, np.ndarray]:
        u = (radius - d) / width  # 0 = borde de afuera, 1 = borde de adentro
        k = (1 - u if reverse else u) * (len(spectrum) - 1)
        i0 = np.clip(np.floor(k).astype(int), 0, len(spectrum) - 1)
        i1 = np.clip(i0 + 1, 0, len(spectrum) - 1)
        f = np.clip(k - np.floor(k), 0, 1)[..., None]
        color = spectrum[i0] * (1 - f) + spectrum[i1] * f
        alpha = np.clip(np.sin(np.pi * np.clip(u, 0, 1)), 0, 1) ** 0.7 * ((u > 0) & (u < 1))
        return color, alpha

    c1, a1 = bow(0.74, 0.085, False)
    c2, a2 = bow(0.93, 0.11, True)
    a2 *= 0.32
    inside = np.clip((0.66 - d) / 0.66, 0, 1) ** 0.5 * 0.07 * (d < 0.66)
    alpha = np.clip(a1 + a2 + inside, 0, 1)
    color = (c1 * a1[..., None] + c2 * a2[..., None] + 255 * inside[..., None]) / np.maximum(alpha, 1e-6)[..., None]
    # Los extremos se desvanecen al llegar al horizonte.
    alpha *= np.clip(((h - 1) - yy) / (0.22 * h), 0, 1) ** 1.5
    return rgba(np.dstack([color, alpha * 255]))


def sun_ray() -> Image.Image:
    """Haz de sol (32x256): angosto y brillante arriba, se abre y se desvanece hacia abajo, bordes suaves."""
    xs = np.linspace(-1, 1, 32)[None, :]
    v = np.linspace(0, 1, 256)[:, None]
    across = np.exp(-(xs**2) / (0.05 + 0.3 * v))
    down = np.clip(v / 0.06, 0, 1) * (1 - v) ** 0.9
    return white_alpha(across * down)


# ----------------------------------------------------------------------------- iconos


def bolt_points(start, end, gens, disp, rnd):
    pts = [start, end]
    for _ in range(gens):
        nxt = [pts[0]]
        for a, b in zip(pts, pts[1:]):
            mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            dx, dy = b[0] - a[0], b[1] - a[1]
            ln = math.hypot(dx, dy) or 1
            off = rnd.uniform(-1, 1) * disp * ln
            nxt += [(mx - dy / ln * off, my + dx / ln * off), b]
        pts = nxt
    return pts


def draw_glow_bolt(img: Image.Image, pts, color, width: int, glow: float) -> Image.Image:
    out = img
    for spread, w_mul, passes in ((glow * 2.5, 6, 1), (glow, 4, 2)):
        layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(layer).line(pts, fill=color + (255,), width=width * w_mul, joint="curve")
        halo = layer.filter(ImageFilter.GaussianBlur(spread))
        for _ in range(passes):
            out = Image.alpha_composite(out, halo)
    core = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(core).line(pts, fill=(235, 248, 255, 255), width=width, joint="curve")
    return Image.alpha_composite(out, core)


def icon_bolt(color, double=False) -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    shape = [(18, 2), (8, 17), (15, 17), (11, 30), (24, 12), (16, 12), (21, 2)]
    offsets = [(-4, 0), (4, 0)] if double else [(0, 0)]
    for ox, oy in offsets:
        layer = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
        ImageDraw.Draw(layer).polygon([(x + ox, y + oy) for x, y in shape], fill=color + (255,))
        img = Image.alpha_composite(img, layer.filter(ImageFilter.GaussianBlur(1.5)))
        img = Image.alpha_composite(img, layer)
        inner = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
        ImageDraw.Draw(inner).line([(17 + ox, 5), (11 + ox, 15)], fill=(255, 255, 255, 220), width=2)
        img = Image.alpha_composite(img, inner)
    return img


def icon_stop() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.regular_polygon((16, 16, 14), 8, rotation=22.5, fill=(200, 40, 40, 255), outline=(255, 255, 255, 255))
    d.line([(10, 10), (22, 22)], fill=(255, 255, 255, 255), width=3)
    d.line([(22, 10), (10, 22)], fill=(255, 255, 255, 255), width=3)
    return img


def icon_forward() -> Image.Image:
    """Dos flechas (adelantar fase), en el azul de los rayos."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    layer = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for ox in (3, 15):
        d.polygon([(ox, 6), (ox + 13, 16), (ox, 26)], fill=(98, 200, 255, 255))
    img = Image.alpha_composite(img, layer.filter(ImageFilter.GaussianBlur(1.5)))
    img = Image.alpha_composite(img, layer)
    ImageDraw.Draw(img).line([(5, 10), (10, 14)], fill=(235, 248, 255, 230), width=2)
    return img


def icon_gear() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for i in range(8):
        a = i * math.pi / 4
        cx, cy = 16 + 11 * math.cos(a), 16 + 11 * math.sin(a)
        d.ellipse((cx - 3.5, cy - 3.5, cx + 3.5, cy + 3.5), fill=(170, 176, 186, 255))
    d.ellipse((5, 5, 27, 27), fill=(170, 176, 186, 255))
    d.ellipse((11, 11, 21, 21), fill=(60, 64, 72, 255))
    d.ellipse((13, 13, 19, 19), fill=(98, 230, 255, 255))
    return img


def pack_icon(variant: str) -> Image.Image:
    size = 256
    rnd = random.Random(2026 if variant == "bp" else 1982)
    yy = np.linspace(0, 1, size)[:, None] * np.ones((1, size))
    sky = hex_rgb("#0b0f1e")[None, None] * (1 - yy[..., None]) + hex_rgb("#2a3147")[None, None] * yy[..., None]
    rng = np.random.default_rng(3 if variant == "bp" else 4)
    clouds = value_noise(size, size, 48, rng) * 0.6 + value_noise(size, size, 16, rng) * 0.4
    clouds = np.asarray(Image.fromarray((clouds * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6)), dtype=np.float64) / 255
    cloud_mask = np.clip((clouds - 0.35) * 2.2, 0, 1) * np.clip(1.4 - yy * 1.6, 0, 1)
    sky = sky * (1 - cloud_mask[..., None]) + hex_rgb("#3b4157")[None, None] * cloud_mask[..., None]
    img = rgba(np.dstack([sky, np.full((size, size), 255.0)]))
    # suelo
    d = ImageDraw.Draw(img)
    ground = [(0, 220)]
    x = 0
    while x < size:
        x += rnd.randint(12, 30)
        ground.append((min(x, size), 212 + rnd.randint(-8, 8)))
    ground += [(size, size), (0, size)]
    d.polygon(ground, fill=(18, 22, 20, 255))
    pts = bolt_points((128 + rnd.randint(-20, 20), -4), (120 + rnd.randint(-15, 15), 214), 6, 0.18, rnd)
    img = draw_glow_bolt(img, pts, (120, 200, 255), 3, 9)
    for _ in range(3):
        i = rnd.randrange(8, len(pts) - 20)
        tip = (pts[i][0] + rnd.uniform(-70, 70), pts[i][1] + rnd.uniform(25, 70))
        img = draw_glow_bolt(img, bolt_points(pts[i], tip, 4, 0.25, rnd), (110, 180, 255), 1, 5)
    # destello en el impacto
    flash = Image.new("RGBA", img.size, (0, 0, 0, 0))
    fx, fy = pts[-1]
    ImageDraw.Draw(flash).ellipse((fx - 30, fy - 14, fx + 30, fy + 14), fill=(190, 235, 255, 200))
    img = Image.alpha_composite(img, flash.filter(ImageFilter.GaussianBlur(10)))
    # marco
    ImageDraw.Draw(img).rectangle((0, 0, size - 1, size - 1), outline=(98, 230, 255, 255), width=4)
    return img


def main() -> None:
    save(block_base_texture(), RP / "textures/blocks/desastres/nucleo_base.png")
    save(crystal_flipbook(), RP / "textures/blocks/desastres/nucleo_cristal.png")
    for name, img in particle_textures().items():
        save(img, RP / f"textures/particle/desastres/{name}.png")
    icons = {
        "debil": icon_bolt((90, 220, 90)),
        "fuerte": icon_bolt((255, 160, 40)),
        "extrema": icon_bolt((240, 60, 60), double=True),
        "detener": icon_stop(),
        "ajustes": icon_gear(),
        "adelantar": icon_forward(),
    }
    for name, img in icons.items():
        save(img, RP / f"textures/ui/desastres/{name}.png")
    save(pack_icon("rp"), RP / "pack_icon.png")
    save(pack_icon("bp"), BP / "pack_icon.png")
    for path, img in {**tex_supercelda.all_textures(), **tex_apagon.all_textures()}.items():
        save(img, RP / f"{path}.png")
    print("texturas generadas")


if __name__ == "__main__":
    main()
