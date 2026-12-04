#!/usr/bin/env python3
"""Vista previa del modelo del Núcleo de Tormenta (render isométrico por software).

Uso: python3 tools/preview_block.py salida.png
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
RP = ROOT / "packs" / "RP"
SCALE = 8  # px de la textura -> px de trabajo

FACE_CORNERS = {
    # (TL, TR, BR, BL) vistos desde fuera de la cara
    "north": lambda a, b: [(b[0], b[1], a[2]), (a[0], b[1], a[2]), (a[0], a[1], a[2]), (b[0], a[1], a[2])],
    "south": lambda a, b: [(a[0], b[1], b[2]), (b[0], b[1], b[2]), (b[0], a[1], b[2]), (a[0], a[1], b[2])],
    "east": lambda a, b: [(b[0], b[1], b[2]), (b[0], b[1], a[2]), (b[0], a[1], a[2]), (b[0], a[1], b[2])],
    "west": lambda a, b: [(a[0], b[1], a[2]), (a[0], b[1], b[2]), (a[0], a[1], b[2]), (a[0], a[1], a[2])],
    "up": lambda a, b: [(a[0], b[1], a[2]), (b[0], b[1], a[2]), (b[0], b[1], b[2]), (a[0], b[1], b[2])],
    "down": lambda a, b: [(a[0], a[1], b[2]), (b[0], a[1], b[2]), (b[0], a[1], a[2]), (a[0], a[1], a[2])],
}
NORMALS = {"north": (0, 0, -1), "south": (0, 0, 1), "east": (1, 0, 0), "west": (-1, 0, 0), "up": (0, 1, 0), "down": (0, -1, 0)}
SHADE = {"up": 1.0, "down": 0.5, "north": 0.8, "south": 0.8, "east": 0.62, "west": 0.62}


def perspective_coeffs(dst, src):
    """Coeficientes de PIL PERSPECTIVE que llevan puntos de salida (dst) a la imagen fuente (src)."""
    rows, rhs = [], []
    for (x, y), (u, v) in zip(dst, src):
        rows.append([x, y, 1, 0, 0, 0, -u * x, -u * y]); rhs.append(u)
        rows.append([0, 0, 0, x, y, 1, -v * x, -v * y]); rhs.append(v)
    return np.linalg.solve(np.array(rows, float), np.array(rhs, float)).tolist()


def render(yaw_deg: float, pitch_deg: float, size: int = 512) -> Image.Image:
    geo = json.loads((RP / "models/blocks/nucleo_tormenta.geo.json").read_text())["minecraft:geometry"][0]
    tw = geo["description"]["texture_width"]
    base = Image.open(RP / "textures/blocks/desastres/nucleo_base.png").convert("RGBA")
    crys = Image.open(RP / "textures/blocks/desastres/nucleo_cristal.png").convert("RGBA").crop((0, 0, 16, 16))
    textures = {None: base, "brillo": base, "cristal": crys.resize((tw, tw), Image.NEAREST)}
    yaw, pitch = math.radians(yaw_deg), math.radians(pitch_deg)
    cy, sy, cp, sp = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch)

    def project(p):
        x, y, z = p[0], p[1] - 8, p[2]
        x1, z1 = x * cy - z * sy, x * sy + z * cy
        y2, z2 = y * cp - z1 * sp, y * sp + z1 * cp
        k = size / 26
        return (size / 2 + x1 * k, size / 2 - y2 * k, z2)

    view = (math.sin(-yaw) * cp * -1, sp, -math.cos(yaw) * cp)  # hacia la cámara (aprox.)
    faces = []
    for bone in geo["bones"]:
        for cube in bone["cubes"]:
            a = cube["origin"]
            b = [a[i] + cube["size"][i] for i in range(3)]
            for face, uv in cube["uv"].items():
                pts = [project(c) for c in FACE_CORNERS[face](a, b)]
                # cara visible si su normal proyectada apunta a la cámara (orden horario en pantalla)
                area = sum(pts[i][0] * pts[(i + 1) % 4][1] - pts[(i + 1) % 4][0] * pts[i][1] for i in range(4))
                if area <= 0:
                    continue
                depth = sum(p[2] for p in pts) / 4
                faces.append((depth, face, uv, pts))
    faces.sort(key=lambda f: f[0])
    canvas = Image.new("RGBA", (size, size), (34, 36, 44, 255))
    for _, face, uv, pts in faces:
        mat = uv.get("material_instance")
        (u, v), (w, h) = uv["uv"], uv["uv_size"]
        src = textures[mat].crop((u, v, u + w, v + h)).resize((max(1, int(w * SCALE)), max(1, int(h * SCALE))), Image.NEAREST)
        if mat not in ("cristal", "brillo"):
            arr = np.asarray(src, dtype=float)
            arr[..., :3] *= SHADE[face]
            src = Image.fromarray(arr.astype(np.uint8), "RGBA")
        sw, sh = src.size
        dst = [(p[0], p[1]) for p in pts]
        coeffs = perspective_coeffs(dst, [(0, 0), (sw, 0), (sw, sh), (0, sh)])
        warped = src.transform((size, size), Image.PERSPECTIVE, coeffs, Image.NEAREST)
        mask = Image.new("L", (size, size), 0)
        from PIL import ImageDraw

        ImageDraw.Draw(mask).polygon(dst, fill=255)
        alpha = Image.fromarray(np.minimum(np.asarray(warped)[..., 3], np.asarray(mask)).astype(np.uint8), "L")
        warped.putalpha(alpha)
        canvas = Image.alpha_composite(canvas, warped)
    return canvas


def main() -> None:
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "preview.png")
    a, b = render(35, 28), render(-125, 18)
    sheet = Image.new("RGBA", (1024, 512))
    sheet.paste(a, (0, 0))
    sheet.paste(b, (512, 0))
    sheet.save(out)
    print(out)


if __name__ == "__main__":
    main()
