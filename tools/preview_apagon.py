#!/usr/bin/env python3
"""Vista previa de la criatura del Apagón, dibujada de frente (así la ve siempre quien la mira).

Uso: python3 tools/preview_apagon.py salida.png

Usa la geometría y las texturas reales del paquete: cada plano con su UV north, en el orden de los render
controllers (cuerpo y cara del susto con mezcla alfa; contorno, ojos y brillo de la cara sumados) y con el
cuadro del atlas que toca. Sin animaciones (pose de reposo). La hoja trae los 4 cuadros de la normal, la
enojada (1.3 veces más grande) y la cara del susto de las dos. El cielo va más claro que en el juego para
que se vea la silueta.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
RP = ROOT / "packs" / "RP"
TEX = RP / "textures" / "entity" / "desastres"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FRAME_STEP = 128  # px del atlas entre un cuadro y el siguiente (FRAME_W de tools/tex_apagon.py)
# (hueso, textura, suma?, se mueve con el cuadro?) en el orden de los render controllers.
NORMAL_LAYERS = (("cuerpo", "cuerpo", False, True), ("halo", "brillo", True, True), ("ojos", "brillo", True, False))
SCARE_LAYERS = (("cara", "cuerpo", False, False), ("cara_brillo", "brillo", True, False))


def load_texture(name: str) -> np.ndarray:
    return np.asarray(Image.open(TEX / f"{name}.png").convert("RGBA")).astype(float)


def sky(w: int, h: int, ground: int | None) -> np.ndarray:
    t = np.linspace(0, 1, h)[:, None, None]
    top, low = np.array([16, 19, 30.0]), np.array([44, 50, 66.0])
    img = np.repeat(top + (low - top) * t**1.4, w, axis=1)
    if ground is not None:
        img[ground:] = np.array([14, 17, 14.0])
        img[ground : ground + 3] = np.array([24, 30, 22.0])
    return img


def draw(canvas: np.ndarray, bones: dict, layers, textures: dict, kind: str, frame: int, scale: float, foot: tuple[float, float]) -> None:
    """Pinta los planos de `layers` con `scale` px por unidad; `foot` es dónde quedan los pies (x, y de pantalla)."""
    fx, fy = foot
    for bone, tex_name, additive, animated in layers:
        tex = textures["cuerpo" if tex_name == "cuerpo" else f"brillo_{kind}"]
        for cube in bones[bone].get("cubes", []):
            (x0, y0, _), (w, h, _) = cube["origin"], cube["size"]
            (u, v), (uw, vh) = cube["uv"]["north"]["uv"], cube["uv"]["north"]["uv_size"]
            if animated:
                u += FRAME_STEP * frame
            # Visto de frente desde el norte, +X queda a la izquierda.
            left = int(round(fx - (x0 + w) * scale))
            top = int(round(fy - (y0 + h) * scale))
            size = (int(round(w * scale)), int(round(h * scale)))
            crop = Image.fromarray(tex[v : v + vh, u : u + uw].astype(np.uint8), "RGBA").resize(size, Image.NEAREST)
            px = np.asarray(crop).astype(float)
            region = canvas[top : top + size[1], left : left + size[0]]
            a = px[..., 3:4] / 255
            if additive:
                region[:] = np.clip(region + px[..., :3] * a, 0, 255)
            else:
                region[:] = region * (1 - a) + px[..., :3] * a


def panel(title: str, w: int, h: int, paint, ground: bool = True) -> Image.Image:
    base = h - 50 if ground else None
    canvas = sky(w, h, base)
    if not ground:
        canvas *= 0.55
    paint(canvas, base)
    img = Image.fromarray(np.clip(canvas, 0, 255).astype(np.uint8), "RGB")
    ImageDraw.Draw(img).text((14, 10), title, font=ImageFont.truetype(FONT, 22), fill=(235, 235, 240))
    return img


def main() -> None:
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "apagon.png")
    geo = json.loads((RP / "models" / "entity" / "apagon.geo.json").read_text())["minecraft:geometry"][0]
    bones = {b["name"]: b for b in geo["bones"]}
    textures = {n: load_texture(f"apagon_{n}") for n in ("cuerpo", "brillo_normal", "brillo_enojado")}
    k = 4.0  # px por unidad de modelo (16 unidades = 1 bloque)
    panels: list[Image.Image] = []
    for f in range(4):
        panels.append(panel(f"Normal · cuadro {f + 1}", 260, 520,
                            lambda c, g, f=f: draw(c, bones, NORMAL_LAYERS, textures, "normal", f, k, (130, g))))
    bottom = [
        panel("Enojada (×1.3)", 340, 640, lambda c, g: draw(c, bones, NORMAL_LAYERS, textures, "enojado", 0, k * 1.3, (170, g))),
    ]
    for kind, label in (("normal", "Susto · normal"), ("enojado", "Susto · enojada")):
        # La cara del susto, grande: su centro (63 unidades) al centro del panel.
        bottom.append(panel(label, 350, 640, lambda c, g, kind=kind: draw(c, bones, SCARE_LAYERS, textures, kind, 0, 10.0, (175, 320 + 63 * 10.0)), ground=False))
    width = max(sum(p.width for p in panels), sum(p.width for p in bottom)) + 10 * 5
    sheet = Image.new("RGB", (width, 520 + 640 + 30), (8, 8, 12))
    x = 10
    for p in panels:
        sheet.paste(p, (x, 10))
        x += p.width + 10
    x = 10
    for p in bottom:
        sheet.paste(p, (x, 540))
        x += p.width + 10
    sheet.save(out)
    print(f"vista previa: {out} ({sheet.width}×{sheet.height})")


if __name__ == "__main__":
    main()
