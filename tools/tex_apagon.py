"""Texturas del Apagón (las llaman gen_textures.py y gen_entities.py). Procedurales y deterministas.

La criatura es un dibujo plano (2D) que siempre mira a la cámara. Sus tres texturas comparten un atlas de
512×512 y cada render controller pinta solo sus huesos:

    (128·k, 0)  128×256  cuadro k (de 4) del cuerpo: el humo de las orillas "hierve" de un cuadro a otro
    (0, 256)    128×128  la cara del susto
    (128, 256)  64×24    la franja de los ojos del cuerpo (va en su propio plano para poder parpadear)

- `apagon_cuerpo` (mezcla alfa): el cuerpo negro de cada cuadro y la cabeza negra del susto.
- `apagon_brillo_normal` / `apagon_brillo_enojado` (aditivas): el contorno tenue de cada cuadro (y la sonrisa
  de la enojada), los ojos y la sonrisa del susto, y la franja de los ojos.

El cuadro del cuerpo mide 3.2 × 6.4 bloques (40 px por bloque) con los pies de la entidad abajo al centro.
Se dibuja al doble de resolución con campos de distancia (cabeza, cuello, hombros, torso, brazos y garras) y
luego se promedia (antialias).
"""
from __future__ import annotations

from functools import lru_cache

import numpy as np
from PIL import Image

from tex_supercelda import lattice, rgba, smoothstep

ATLAS = 512
PX_PER_BLOCK = 40
FRAMES = 4
FRAME_W, FRAME_H = 128, 256
FACE_UV = (0, 256, 128, 128)
FACE_BLOCKS = 2.0
EYES_UV = (128, 256, 64, 24)
# Los ojos del cuerpo: a esta distancia (px) del centro, en la franja y en el cuadro.
EYE_SPACING_PX = 12
EYES_HEIGHT_BLOCKS = 70 / 16

SS = 2  # supermuestreo

# Cara del susto (en medios anchos del cuadro de la cara, y hacia arriba): dónde va la cabeza y sus ojos.
FACE_HEAD_V = 0.47  # el centro de la cabeza, en fracción del alto (desde arriba)
FACE_EYE_DX, FACE_EYE_DY = 0.38, 0.18
_face_half = FACE_UV[2] / 2
FACE_EYES_PX = (
    (_face_half - FACE_EYE_DX * _face_half, FACE_UV[3] * FACE_HEAD_V - FACE_EYE_DY * _face_half),
    (_face_half + FACE_EYE_DX * _face_half, FACE_UV[3] * FACE_HEAD_V - FACE_EYE_DY * _face_half),
)

# Color de cada versión: núcleo de los ojos, su resplandor y el contorno tenue.
GLOWS = {
    "normal": {"core": (255, 255, 255), "glow": (150, 205, 255), "rim": (60, 85, 125)},
    "enojado": {"core": (255, 150, 120), "glow": (255, 40, 20), "rim": (140, 20, 10)},
}


# ----------------------------------------------------------------------------- ayudantes


def gauss_blur(a: np.ndarray, sigma: float) -> np.ndarray:
    """Desenfoque gaussiano separable (para resplandores)."""
    r = int(3 * sigma) + 1
    k = np.exp(-(np.arange(-r, r + 1) ** 2) / (2 * sigma * sigma))
    k /= k.sum()
    out = np.apply_along_axis(lambda m: np.convolve(m, k, mode="same"), 0, a)
    return np.apply_along_axis(lambda m: np.convolve(m, k, mode="same"), 1, out)


def down(a: np.ndarray) -> np.ndarray:
    """Promedia bloques SS×SS (de la rejilla supermuestreada a la final)."""
    h, w = a.shape[:2]
    return a.reshape(h // SS, SS, w // SS, SS, *a.shape[2:]).mean(axis=(1, 3))


def fbm(w: int, h: int, seed: int, cell: int) -> np.ndarray:
    """Ruido de valor en tres escalas, en [0, 1]."""
    rng = np.random.default_rng(seed)
    return (0.5 * lattice(w, h, cell, cell, rng) + 0.3 * lattice(w, h, cell // 2, cell // 2, rng)
            + 0.2 * lattice(w, h, max(2, cell // 4), max(2, cell // 4), rng))


def boil(w: int, h: int, seed: int, frame: int, cell: int) -> np.ndarray:
    """Ruido que hierve: 60 % fijo y 40 % del cuadro, con la misma variación que un ruido solo."""
    mix = 0.6 * (fbm(w, h, seed, cell) - 0.5) + 0.4 * (fbm(w, h, seed + 10 + frame, cell) - 0.5)
    return 0.5 + mix / np.hypot(0.6, 0.4)


def segment(X, Y, ax, ay, bx, by):
    """Distancia a un segmento y en qué parte de él (0-1) queda lo más cercano."""
    dx, dy = bx - ax, by - ay
    t = np.clip(((X - ax) * dx + (Y - ay) * dy) / (dx * dx + dy * dy), 0, 1)
    return np.hypot(X - (ax + t * dx), Y - (ay + t * dy)), t


def limb(X, Y, pts, radii):
    """Campo de distancia de una línea quebrada que cambia de grueso (negativo adentro)."""
    d = np.full(X.shape, 1e9)
    for (a, b, ra, rb) in zip(pts[:-1], pts[1:], radii[:-1], radii[1:]):
        dist, t = segment(X, Y, a[0], a[1], b[0], b[1])
        d = np.minimum(d, dist - (ra + (rb - ra) * t))
    return d


def smin(a, b, k):
    """Unión suave de dos campos de distancia."""
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


def egg(X, Y, cx, cy, rx, ry, chin):
    """Óvalo que se angosta hacia abajo (la barbilla)."""
    v = (Y - cy) / ry
    rxv = rx * (1 - chin * np.clip(-v, 0, 1))
    return (np.hypot((X - cx) / rxv, (Y - cy) / ry) - 1) * min(rx, ry)


def mirror(pts):
    return [(-x, y) for x, y in pts]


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


def grin(w: int, h: int, cx: float, cy: float, half_w: float, half_h: float, teeth: int, lift: float,
         depth: tuple[float, float] = (1.3, 1.15)) -> np.ndarray:
    """Sonrisa dentada: abertura curva (las puntas suben) cortada por dientes en triángulo."""
    ys, xs = np.mgrid[0:h, 0:w].astype(float)
    u = (xs - cx) / half_w
    inside = np.abs(u) < 1
    center = cy - lift * u**2
    half = half_h * np.clip(1 - u**2, 0, 1) ** 0.6
    opening = inside & (np.abs(ys - center) < half)
    cut = np.zeros_like(opening)
    width = 1.0 / teeth
    for k in range(teeth):
        uk = -1 + (k + 0.5) * 2 / teeth
        frac = np.clip(1 - np.abs(u - uk) / width, 0, 1)
        cut |= opening & (ys < center - half + frac * half * depth[0])
        frac2 = np.clip(1 - np.abs(u - (uk + width)) / width, 0, 1)
        cut |= opening & (ys > center + half - frac2 * half * depth[1])
    return (opening & ~cut).astype(float)


def shine(shape: np.ndarray, color: dict, sigma: float, gain: float, strength: float = 1.0) -> tuple[np.ndarray, np.ndarray]:
    """Brillo aditivo de una forma: núcleo del color `core` y resplandor `glow` alrededor (RGB, alfa 0-1)."""
    soft = gauss_blur(shape, sigma)
    soft /= soft.max() or 1
    k_glow = np.clip(soft * gain, 0, 1) * strength
    k_core = shape * strength
    rgb = np.dstack([color["core"][i] * k_core + color["glow"][i] * k_glow * (1 - k_core) for i in range(3)])
    return rgb, np.maximum(k_core, k_glow)


def glow_layer(shape: np.ndarray, core: tuple, glow: tuple, sigma: float, halo: float) -> np.ndarray:
    """RGBA aditivo: núcleo casi blanco y resplandor de color alrededor (para las partículas de ojos)."""
    rgb, alpha = shine(shape, {"core": core, "glow": glow}, sigma, halo)
    return np.dstack([rgb, alpha * 255])


# ----------------------------------------------------------------------------- el cuerpo


@lru_cache(maxsize=None)
def body_mask(frame: int) -> tuple[np.ndarray, np.ndarray]:
    """Silueta (0-1) del cuadro `frame` en la rejilla supermuestreada, y la altura en bloques de cada fila."""
    W, H = FRAME_W * SS, FRAME_H * SS
    ys, xs = np.mgrid[0:H, 0:W].astype(float)
    X = (xs + 0.5) / (PX_PER_BLOCK * SS) - FRAME_W / PX_PER_BLOCK / 2
    Y = FRAME_H / PX_PER_BLOCK - (ys + 0.5) / (PX_PER_BLOCK * SS)

    head = egg(X, Y, 0, 4.47, 0.58, 0.68, 0.28)
    neck = limb(X, Y, [(0, 3.8), (0, 4.1)], [0.24, 0.22])
    shoulders = limb(X, Y, [(-0.98, 3.58), (0, 3.76), (0.98, 3.58)], [0.2, 0.27, 0.2])
    torso = limb(X, Y, [(0, 3.7), (0.02, 3.0), (0.0, 2.2), (-0.08, 1.4), (0.06, 0.75), (0.16, 0.2)],
                 [0.7, 0.6, 0.42, 0.28, 0.13, 0.02])
    arm = [(-0.98, 3.56), (-1.22, 2.7), (-1.18, 1.82), (-1.14, 1.64)]
    arm_r = [0.17, 0.11, 0.085, 0.11]
    arms = np.minimum(limb(X, Y, arm, arm_r), limb(X, Y, mirror(arm), arm_r))
    claws = np.full(X.shape, 1e9)
    for tip in ([(-1.31, 1.3), (-1.37, 0.98)], [(-1.21, 1.24), (-1.21, 0.86)],
                [(-1.07, 1.26), (-1.01, 0.9)], [(-0.98, 1.38), (-0.9, 1.12)]):
        finger = [(-1.14, 1.64), *tip]
        r = [0.05, 0.03, 0.004]
        claws = np.minimum(claws, np.minimum(limb(X, Y, finger, r), limb(X, Y, mirror(finger), r)))
    sdf = smin(torso, shoulders, 0.18)
    sdf = smin(sdf, neck, 0.1)
    sdf = smin(sdf, head, 0.1)
    sdf = smin(sdf, arms, 0.1)
    sdf = np.minimum(sdf, claws)

    # La orilla tiembla poquito en la cabeza, más en el cuerpo y mucho en la cola (que se deshace en humo).
    n = boil(W, H, 900, frame, 32)
    n2 = boil(W, H, 950, frame, 16)
    amp = np.where(Y > 3.95, 0.035, 0.09) + 0.12 * np.clip(1.3 - Y, 0, 1.3)
    mask = smoothstep(0.02, -0.02, sdf + (n - 0.5) * amp * 2)
    mask *= smoothstep(0.12, 1.1, Y) * (0.75 + 0.25 * n2)

    # Hilos de humo que se le desprenden de los hombros; ondulan y dan la vuelta en los 4 cuadros.
    rng = np.random.default_rng(970)
    ts = np.linspace(0, 1, 28)
    for x0, y0, length, sway, r0 in ((-0.92, 3.82, 0.9, 0.25, 0.07), (0.95, 3.78, 1.0, 0.28, 0.07),
                                     (-0.55, 3.7, 0.7, 0.2, 0.05), (0.6, 3.72, 0.6, 0.2, 0.05)):
        phase = rng.random() + frame / FRAMES
        freq = 0.8 + 0.6 * rng.random()
        px = x0 + sway * np.sin(2 * np.pi * (freq * ts + phase)) * ts
        py = y0 + length * ts
        for i in range(len(ts) - 1):
            dist, t = segment(X, Y, px[i], py[i], px[i + 1], py[i + 1])
            tt = ts[i] + t * (ts[1] - ts[0])
            r = r0 * (1 - tt) ** 0.8 + 0.006
            mask = np.maximum(mask, smoothstep(0.015, -0.015, dist - r) * (1 - tt) ** 1.6 * 0.75)
    return mask, Y


def body(frame: int) -> np.ndarray:
    """Cuadro del cuerpo (mezcla alfa): casi negro, con humo apenas más claro adentro. 128×256 RGBA."""
    mask, _ = body_mask(frame)
    swirl = fbm(mask.shape[1], mask.shape[0], 990, 24)
    shade = 7 + 17 * swirl**1.5 + 26 * np.clip(mask - gauss_blur(mask, 3.0 * SS), 0, 1)
    return down(np.dstack([shade, shade, shade * 1.25, np.clip(mask, 0, 0.97) * 255]))


def body_glow(kind: str, frame: int) -> np.ndarray:
    """Brillo aditivo del cuadro: el contorno tenue y, en la enojada, una sonrisa apenas encendida."""
    c = GLOWS[kind]
    mask, Y = body_mask(frame)
    H, W = mask.shape
    rim = np.clip(mask - gauss_blur(mask, 2.0 * SS), 0, 1) * 2.2 * smoothstep(1.0, 2.4, Y)
    rim = np.clip(rim * (0.35 + 0.65 * fbm(W, H, 1010, 24)), 0, 1)
    rgb = np.dstack([c["rim"][i] * rim for i in range(3)])
    alpha = rim
    if kind == "enojado":
        eyes_y = (FRAME_H / PX_PER_BLOCK - EYES_HEIGHT_BLOCKS) * PX_PER_BLOCK * SS
        mouth = grin(W, H, W / 2, eyes_y + 15 * SS, 15 * SS, 4.5 * SS, 9, 6 * SS)
        m_rgb, m_alpha = shine(mouth, c, 1.6 * SS, 1.6, 0.55)
        rgb = np.maximum(rgb, m_rgb)
        alpha = np.maximum(alpha, m_alpha)
    return down(np.dstack([rgb, alpha * 255]))


def eyes_glow(kind: str) -> np.ndarray:
    """La franja de los ojos (64×24): rasgados y sin pupila; la enojada los tiene más inclinados y grandes."""
    c = GLOWS[kind]
    w, h = EYES_UV[2] * SS, EYES_UV[3] * SS
    tilt, half_len, half_h = (9, 8.5, 3.2) if kind == "normal" else (21, 9.5, 3.4)
    cx, cy = w / 2, h / 2
    shape = eye_pair(w, h, ((cx - EYE_SPACING_PX * SS, cy), (cx + EYE_SPACING_PX * SS, cy)), half_len * SS, half_h * SS, tilt)
    rgb, alpha = shine(shape, c, 2.4 * SS, 1.6)
    return down(np.dstack([rgb, alpha * 255]))


# ----------------------------------------------------------------------------- la cara del susto


def face_grid() -> tuple[np.ndarray, np.ndarray, int]:
    S = FACE_UV[2] * SS
    ys, xs = np.mgrid[0:S, 0:S].astype(float)
    return (xs - S / 2) / (S / 2), (S * FACE_HEAD_V - ys) / (S / 2), S


def face() -> np.ndarray:
    """La cabeza negra del susto (128×128, mezcla alfa): alargada, deshilachada, con grietas y cuencas."""
    X, Y, S = face_grid()
    head = egg(X, Y, 0, 0.02, 0.74, 0.97, 0.42)
    mask = smoothstep(0.02, -0.02, head + (fbm(S, S, 1201, 24) - 0.5) * 0.16)
    veins = lattice(S, S, 14 * SS, 14 * SS, np.random.default_rng(1203))
    cracks = smoothstep(0.03, 0.0, np.abs(veins - 0.5)) * 0.7
    sockets = np.minimum(np.hypot((X + FACE_EYE_DX) / 0.36, (Y - FACE_EYE_DY) / 0.2),
                         np.hypot((X - FACE_EYE_DX) / 0.36, (Y - FACE_EYE_DY) / 0.2))
    shade = (8 + 20 * cracks) * (1 - 0.75 * smoothstep(1.0, 0.5, sockets))
    return down(np.dstack([shade, shade, shade * 1.25, np.clip(mask, 0, 0.98) * 255]))


def face_glow(kind: str) -> np.ndarray:
    """Ojos enormes y sonrisa de dientes que brillan (128×128, aditivo), del color de la versión."""
    c = GLOWS[kind]
    _, _, S = face_grid()
    half = S / 2
    eye_y = S * FACE_HEAD_V - FACE_EYE_DY * half
    tilt = 17 if kind == "normal" else 24
    eyes = eye_pair(S, S, ((half - FACE_EYE_DX * half, eye_y), (half + FACE_EYE_DX * half, eye_y)), 0.27 * half, 0.085 * half, tilt)
    mouth = grin(S, S, half, S * FACE_HEAD_V + 0.42 * half, 0.64 * half, 0.2 * half, 11, 0.17 * half, (0.85, 0.75))
    e_rgb, e_alpha = shine(eyes, c, 4.0 * SS, 1.7)
    m_rgb, m_alpha = shine(mouth, c, 3.0 * SS, 1.7)
    return down(np.dstack([np.maximum(e_rgb, m_rgb), np.maximum(e_alpha, m_alpha) * 255]))


# ----------------------------------------------------------------------------- atlas


def paste(atlas: np.ndarray, img: np.ndarray, u: int, v: int) -> None:
    atlas[v : v + img.shape[0], u : u + img.shape[1]] = img


def atlas_body() -> Image.Image:
    a = np.zeros((ATLAS, ATLAS, 4))
    for k in range(FRAMES):
        paste(a, body(k), FRAME_W * k, 0)
    paste(a, face(), FACE_UV[0], FACE_UV[1])
    return rgba(a)


def atlas_glow(kind: str) -> Image.Image:
    a = np.zeros((ATLAS, ATLAS, 4))
    for k in range(FRAMES):
        paste(a, body_glow(kind, k), FRAME_W * k, 0)
    paste(a, face_glow(kind), FACE_UV[0], FACE_UV[1])
    paste(a, eyes_glow(kind), EYES_UV[0], EYES_UV[1])
    return rgba(a)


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
        "textures/entity/desastres/apagon_cuerpo": atlas_body(),
        "textures/entity/desastres/apagon_brillo_normal": atlas_glow("normal"),
        "textures/entity/desastres/apagon_brillo_enojado": atlas_glow("enojado"),
        "textures/particle/desastres/apagon_ojos": particle_eyes(),
        "textures/particle/desastres/apagon_ojo": particle_eye(),
    }
