"""Texturas del Apagón (las llaman gen_textures.py y gen_entities.py). Procedurales y deterministas.

La criatura usa una sola geometría con un mapa de 128×128 que comparten sus cuatro texturas; cada render
controller pinta solo sus huesos, así que cada textura solo tiene algo en su parte:

    x 0-64,  y 0-128  humo del cuerpo (se repite en vertical: sube con uv_anim)   → apagon_cuerpo
                      y, en las de brillo, el contorno que brilla tenue             → apagon_brillo_*
    x 64-128, y 0-64   la cara                                                     → apagon_cara
    x 64-128, y 64-96  los ojos (sin pupila, rasgados)                             → apagon_brillo_*
    x 64-128, y 96-128 la sonrisa dentada (solo en el susto)                       → apagon_brillo_*
"""
from __future__ import annotations

import numpy as np
from PIL import Image

from tex_supercelda import lattice, rgba, smoothstep

SIZE = 128
HALF = 64
# Dónde van los ojos y la boca en el mapa (los usa gen_entities.py para los UV).
FACE_UV = (64, 0, 64, 64)
EYES_UV = (64, 64, 64, 32)
MOUTH_UV = (64, 96, 64, 32)
BODY_UV_W = 64

# Color de cada versión: núcleo de los ojos, su resplandor y el contorno tenue.
GLOWS = {
    "normal": {"core": (255, 255, 255), "glow": (140, 200, 255), "rim": (70, 95, 130)},
    "enojado": {"core": (255, 130, 100), "glow": (255, 35, 18), "rim": (150, 22, 12)},
}


def blank() -> np.ndarray:
    return np.zeros((SIZE, SIZE, 4))


def gauss_blur(a: np.ndarray, sigma: float) -> np.ndarray:
    """Desenfoque gaussiano separable (para resplandores)."""
    r = int(3 * sigma) + 1
    k = np.exp(-(np.arange(-r, r + 1) ** 2) / (2 * sigma * sigma))
    k /= k.sum()
    out = np.apply_along_axis(lambda m: np.convolve(m, k, mode="same"), 0, a)
    return np.apply_along_axis(lambda m: np.convolve(m, k, mode="same"), 1, out)


def smoke_column(seed: int) -> np.ndarray:
    """Humo que se repite en vertical, con orillas deshilachadas (64×128, de 0 a 1)."""
    rng = np.random.default_rng(seed)
    w, h = HALF, SIZE
    n = 0.45 * lattice(w, h, 16, 32, rng, wrap_y=True) + 0.35 * lattice(w, h, 8, 16, rng, wrap_y=True) + 0.2 * lattice(w, h, 4, 8, rng, wrap_y=True)
    ragged = lattice(1, h, 1, 16, rng, wrap_y=True)[:, 0][:, None]
    ragged2 = lattice(1, h, 1, 16, rng, wrap_y=True)[:, 0][:, None]
    x = np.arange(w)[None, :].astype(float)
    core = smoothstep(0, 10 + 16 * ragged, x) * smoothstep(w, w - 10 - 16 * ragged2, x)
    return np.clip(core * (0.55 + 1.1 * (n - 0.3)) * 1.25, 0, 1), n


def body() -> Image.Image:
    img = blank()
    alpha, n = smoke_column(1401)
    shade = 10 + 14 * n
    img[:, :HALF, 0] = shade
    img[:, :HALF, 1] = shade
    img[:, :HALF, 2] = shade * 1.25
    img[:, :HALF, 3] = np.clip(alpha, 0, 0.97) * 255
    return rgba(img)


def ellipse(w: int, h: int, cx: float, cy: float, rx: float, ry: float) -> np.ndarray:
    ys, xs = np.mgrid[0:h, 0:w]
    return np.hypot((xs - cx) / rx, (ys - cy) / ry)


def face() -> Image.Image:
    """Cara: un óvalo negro con grietas apenas más claras y cuencas más negras (los ojos brillan encima)."""
    img = blank()
    rng = np.random.default_rng(1411)
    w = h = 64
    oval = ellipse(w, h, 32, 31, 25, 31)
    alpha = smoothstep(1.0, 0.72, oval) * 0.96
    veins = lattice(w, h, 6, 6, rng)
    cracks = smoothstep(0.035, 0.0, np.abs(veins - 0.5)) * 0.8
    shade = 7 + 16 * cracks
    sockets = np.minimum(ellipse(w, h, 16, 21, 12, 7), ellipse(w, h, 48, 21, 12, 7))
    mouth = ellipse(w, h, 32, 48, 22, 9)
    dark = np.maximum(smoothstep(1.0, 0.6, sockets), smoothstep(1.0, 0.6, mouth) * 0.8)
    shade = shade * (1 - 0.8 * dark)
    x0, y0 = FACE_UV[0], FACE_UV[1]
    img[y0 : y0 + h, x0 : x0 + w, 0] = shade
    img[y0 : y0 + h, x0 : x0 + w, 1] = shade
    img[y0 : y0 + h, x0 : x0 + w, 2] = shade * 1.2
    img[y0 : y0 + h, x0 : x0 + w, 3] = alpha * 255
    return rgba(img)


def almond(w: int, h: int, cx: float, cy: float, half_len: float, half_h: float, tilt_deg: float) -> np.ndarray:
    """Ojo rasgado sin pupila: 1 adentro, 0 afuera, con orilla suave (en píxeles)."""
    ys, xs = np.mgrid[0:h, 0:w].astype(float)
    a = np.radians(tilt_deg)
    u = (xs - cx) * np.cos(a) + (ys - cy) * np.sin(a)
    v = -(xs - cx) * np.sin(a) + (ys - cy) * np.cos(a)
    shape = np.clip(1 - (u / half_len) ** 2, 0, 1) ** 0.8 * half_h
    # Más curvo arriba que abajo: mirada torva.
    v = np.where(v < 0, v * 1.25, v * 0.9)
    # Fuera de las puntas no hay ojo (sin esto queda una línea fina a lo largo del eje).
    return np.where(np.abs(u) < half_len, np.clip((shape - np.abs(v)) / 1.2 + 0.5, 0, 1), 0.0)


def eye_pair(w: int, h: int, centers: tuple[tuple[float, float], tuple[float, float]], half_len: float, half_h: float, tilt: float) -> np.ndarray:
    """Los dos ojos; los ángulos van hacia adentro y abajo (el de la izquierda gira al revés)."""
    (lx, ly), (rx, ry) = centers
    return np.maximum(almond(w, h, lx, ly, half_len, half_h, tilt), almond(w, h, rx, ry, half_len, half_h, -tilt))


def glow_layer(shape: np.ndarray, core: tuple, glow: tuple, sigma: float, halo: float) -> np.ndarray:
    """RGBA aditivo: núcleo casi blanco y resplandor de color alrededor."""
    soft = gauss_blur(shape, sigma)
    soft /= soft.max() or 1
    k_core = shape
    k_glow = np.clip(soft * halo, 0, 1)
    rgb = np.zeros(shape.shape + (3,))
    for i in range(3):
        rgb[..., i] = core[i] * k_core + glow[i] * k_glow * (1 - k_core)
    alpha = np.clip(np.maximum(k_core, k_glow), 0, 1)
    return np.dstack([rgb, alpha * 255])


def grin(w: int, h: int) -> np.ndarray:
    """Sonrisa dentada: la abertura brilla y los dientes (triángulos) la cortan."""
    ys, xs = np.mgrid[0:h, 0:w].astype(float)
    u = (xs - w / 2) / (w / 2 - 4)
    inside = np.abs(u) < 1
    center = 18 - 9 * u**2
    half = 8.0 * np.clip(1 - u**2, 0, 1) ** 0.7
    opening = inside & (np.abs(ys - center) < half)
    teeth = np.zeros_like(opening)
    count = 9
    for k in range(count):
        uk = -1 + (k + 0.5) * 2 / count
        width = 1.0 / count
        frac = np.clip(1 - np.abs(u - uk) / width, 0, 1)
        top = center - half
        teeth |= opening & (ys < top + frac * half * 1.25)
        uk2 = uk + width
        frac2 = np.clip(1 - np.abs(u - uk2) / width, 0, 1)
        bottom = center + half
        teeth |= opening & (ys > bottom - frac2 * half * 1.1)
    return (opening & ~teeth).astype(float)


def glow(kind: str) -> Image.Image:
    c = GLOWS[kind]
    img = blank()
    # Contorno tenue: brilla en las orillas de los planos del cuerpo (un poco más anchos), como silueta.
    rng = np.random.default_rng(1421)
    n = 0.6 * lattice(HALF, SIZE, 8, 32, rng, wrap_y=True) + 0.4 * lattice(HALF, SIZE, 4, 16, rng, wrap_y=True)
    x = np.arange(HALF)[None, :].astype(float)
    # La orilla ondula con la altura (se repite cada 128 px para que no haya corte).
    y = np.arange(SIZE)[:, None].astype(float)
    wave = 3 * np.sin(2 * np.pi * y / SIZE * 2) + 2 * np.sin(2 * np.pi * y / SIZE * 5 + 1.3)
    rim = np.exp(-(((x - 8 - wave) / 4.5) ** 2)) + np.exp(-(((x - (HALF - 9) + wave) / 4.5) ** 2))
    k = np.clip(rim * np.clip((n - 0.25) * 2.2, 0, 1) * 0.6 + 0.04 * n, 0, 1)
    for i in range(3):
        img[:, :HALF, i] = c["rim"][i] * k
    img[:, :HALF, 3] = k * 255
    # Ojos.
    ex, ey, ew, eh = EYES_UV
    shape = eye_pair(ew, eh, ((16, 16), (48, 16)), 11.5, 4.6, 14)
    img[ey : ey + eh, ex : ex + ew] = glow_layer(shape, c["core"], c["glow"], 2.2, 1.6)
    # Sonrisa.
    mx, my, mw, mh = MOUTH_UV
    img[my : my + mh, mx : mx + mw] = glow_layer(grin(mw, mh), c["core"], c["glow"], 1.8, 1.4)
    return rgba(img)


# ----------------------------------------------------------------------------- partículas


def particle_eyes() -> Image.Image:
    """Par de ojos blancos (el script les da color), 128×64, con resplandor."""
    w, h = 128, 64
    shape = eye_pair(w, h, ((32, 32), (96, 32)), 22, 8.5, 14)
    layer = glow_layer(shape, (255, 255, 255), (255, 255, 255), 5.0, 1.3)
    layer[..., 3] = np.clip(layer[..., 3], 0, 255)
    return rgba(layer)


def particle_eye() -> Image.Image:
    """Brillo de un ojo, 32×32: punto con destello en cruz."""
    s = 32
    ys, xs = np.mgrid[0:s, 0:s].astype(float)
    c = (s - 1) / 2
    d = np.hypot(xs - c, ys - c) / (s / 2)
    radial = np.clip(1 - d, 0, 1) ** 2.2
    cross = np.exp(-(((ys - c) / 1.2) ** 2)) * np.clip(1 - np.abs(xs - c) / c, 0, 1) ** 1.5
    cross += np.exp(-(((xs - c) / 1.2) ** 2)) * np.clip(1 - np.abs(ys - c) / c, 0, 1) ** 1.5 * 0.6
    a = np.clip(radial + cross * 0.7, 0, 1)
    return rgba(np.dstack([np.full((s, s, 3), 255.0), a * 255]))


def all_textures() -> dict[str, Image.Image]:
    """Ruta (sin extensión, relativa al RP) → imagen."""
    return {
        "textures/entity/desastres/apagon_cuerpo": body(),
        "textures/entity/desastres/apagon_cara": face(),
        "textures/entity/desastres/apagon_brillo_normal": glow("normal"),
        "textures/entity/desastres/apagon_brillo_enojado": glow("enojado"),
        "textures/particle/desastres/apagon_ojos": particle_eyes(),
        "textures/particle/desastres/apagon_ojo": particle_eye(),
    }
