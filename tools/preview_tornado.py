#!/usr/bin/env python3
"""Vista previa del tornado (render por software de la geometría con sus texturas).

Uso: python3 tools/preview_tornado.py salida.png [alto|bajo] [tiempo_en_segundos]

Sirve para revisar la forma y los UV sin abrir el juego: aplica el balanceo y el giro de las
animaciones en el instante pedido y dibuja los planos de atrás hacia adelante con transparencia.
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
SIZE = 900


def rot_y(deg: float) -> np.ndarray:
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0, s, 0], [0, 1, 0, 0], [-s, 0, c, 0], [0, 0, 0, 1]])


def rot_x(deg: float) -> np.ndarray:
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return np.array([[1, 0, 0, 0], [0, c, -s, 0], [0, s, c, 0], [0, 0, 0, 1]])


def rot_z(deg: float) -> np.ndarray:
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0, 0], [s, c, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]])


def translate(v) -> np.ndarray:
    m = np.eye(4)
    m[:3, 3] = v
    return m


def about(pivot, rot) -> np.ndarray:
    rx, ry, rz = rot
    r = rot_z(rz) @ rot_y(ry) @ rot_x(rx)
    return translate(pivot) @ r @ translate(-np.array(pivot, float))


def scale_about(pivot, s) -> np.ndarray:
    m = np.diag([s[0], s[1], s[2], 1.0])
    return translate(pivot) @ m @ translate(-np.array(pivot, float))


def pose(bone: str, t: float, seed: float, descend: float | None) -> tuple[tuple, tuple]:
    """Rotación y escala de un hueso según las animaciones (girar, balanceo, nube_giro, bajar)."""
    anim = json.loads((RP / "animations/tornado.animation.json").read_text())["animations"]
    rot = [0.0, 0.0, 0.0]
    scale = (1.0, 1.0, 1.0)
    env = {"q.life_time": t, "v.semilla": seed}

    def ev(expr) -> float:
        if isinstance(expr, (int, float)):
            return float(expr)
        e = expr
        for k, v in env.items():
            e = e.replace(k, f"({v})")
        e = e.replace("math.sin(", "_sin(").replace("math.cos(", "_cos(")
        return float(eval(e, {"_sin": lambda d: math.sin(math.radians(d)), "_cos": lambda d: math.cos(math.radians(d))}))

    for name in (
        "animation.desastres.tornado.girar",
        "animation.desastres.tornado.balanceo",
        "animation.desastres.tornado.nube_giro",
        "animation.desastres.tornado.vortices",
    ):
        b = anim[name]["bones"].get(bone)
        if b and "rotation" in b:
            rot = [rot[i] + ev(b["rotation"][i]) for i in range(3)]
    if descend is not None and bone == "embudo":
        frames = anim["animation.desastres.tornado.bajar"]["bones"]["embudo"]["scale"]
        keys = sorted((float(k), v) for k, v in frames.items())
        for (k0, v0), (k1, v1) in zip(keys, keys[1:]):
            if k0 <= descend <= k1:
                f = (descend - k0) / (k1 - k0)
                scale = tuple(v0[i] + (v1[i] - v0[i]) * f for i in range(3))
    return tuple(rot), scale


def world_mats(geo: dict, t: float, seed: float, descend: float | None) -> dict[str, np.ndarray]:
    mats: dict[str, np.ndarray] = {}
    for b in geo["bones"]:
        rot, sc = pose(b["name"], t, seed, descend)
        local = about(b["pivot"], rot) @ scale_about(b["pivot"], sc)
        parent = mats.get(b.get("parent", ""), np.eye(4))
        mats[b["name"]] = parent @ local
    return mats


def faces(geo: dict, mats: dict[str, np.ndarray]):
    for b in geo["bones"]:
        m = mats[b["name"]]
        for c in b.get("cubes", []):
            o, s = np.array(c["origin"], float), np.array(c["size"], float)
            cm = m @ about(c.get("pivot", [0, 0, 0]), c.get("rotation", [0, 0, 0]))
            if s[2] == 0:
                corners = [o + [0, s[1], 0], o + [s[0], s[1], 0], o + [s[0], 0, 0], o]
                uvf = c["uv"]["north"]
            else:
                corners = [o, o + [s[0], 0, 0], o + [s[0], 0, s[2]], o + [0, 0, s[2]]]
                uvf = c["uv"]["up"]
            pts = [(cm @ np.append(p, 1.0))[:3] / 16 for p in corners]
            yield pts, uvf


def perspective_coeffs(dst, src):
    rows, rhs = [], []
    for (x, y), (u, v) in zip(dst, src):
        rows.append([x, y, 1, 0, 0, 0, -u * x, -u * y])
        rhs.append(u)
        rows.append([0, 0, 0, x, y, 1, -v * x, -v * y])
        rhs.append(v)
    return np.linalg.solve(np.array(rows, float), np.array(rhs, float)).tolist()


def render(detail: str, t: float, descend: float | None) -> Image.Image:
    geos = {g["description"]["identifier"]: g for g in json.loads((RP / "models/entity/tornado.geo.json").read_text())["minecraft:geometry"]}
    funnel = geos["geometry.desastres.tornado_embudo" + ("" if detail == "alto" else "_bajo")]
    cloud = geos["geometry.desastres.tornado_nube"]
    tex = lambda name: Image.open(RP / f"textures/entity/desastres/{name}.png").convert("RGBA")  # noqa: E731
    # (geometría, textura, aditiva): la funda brillante solo con el modelo completo, como en el juego.
    layers = [(funnel, tex("tornado_embudo"), False), (cloud, tex("tornado_nube"), False), (geos["geometry.desastres.tornado_polvo"], tex("tornado_polvo_base"), False)]
    if detail == "alto":
        layers.append((geos["geometry.desastres.tornado_brillo"], tex("tornado_brillo"), True))
    cam = np.array([0.0, 10.0, -62.0])
    target = np.array([0.0, 26.0, 0.0])
    fwd = (target - cam) / np.linalg.norm(target - cam)
    right = np.cross([0, 1, 0], fwd)
    right /= np.linalg.norm(right)
    up = np.cross(fwd, right)
    focal = SIZE * 0.75

    def project(p):
        d = p - cam
        z = d @ fwd
        return (SIZE / 2 + (d @ right) / z * focal, SIZE / 2 - (d @ up) / z * focal, z)

    quads = []
    for geo, image, additive in layers:
        mats = world_mats(geo, t, 123, descend)
        for pts, uvf in faces(geo, mats):
            pr = [project(p) for p in pts]
            if min(p[2] for p in pr) <= 0.5:
                continue
            quads.append((sum(p[2] for p in pr) / 4, pr, uvf, image, additive))
    canvas = Image.new("RGBA", (SIZE, SIZE))
    sky = np.linspace(0, 1, SIZE)[:, None]
    bg = np.zeros((SIZE, SIZE, 4))
    bg[..., 0] = 70 + 40 * sky
    bg[..., 1] = 76 + 40 * sky
    bg[..., 2] = 88 + 30 * sky
    bg[..., 3] = 255
    horizon = int(project(np.array([0.0, 0.0, 400.0]))[1])
    bg[horizon:, :, :3] = [62, 74, 48]
    canvas = Image.fromarray(bg.astype(np.uint8), "RGBA")
    for _, pr, uvf, tex, additive in sorted(quads, key=lambda q: -q[0]):
        u, v = uvf["uv"]
        uw, vh = uvf["uv_size"]
        crop = tex.crop((int(u), int(v), int(u + uw), int(v + vh)))
        xs = [p[0] for p in pr]
        ys = [p[1] for p in pr]
        x0, y0 = int(math.floor(min(xs))), int(math.floor(min(ys)))
        x1, y1 = int(math.ceil(max(xs))), int(math.ceil(max(ys)))
        if x1 - x0 < 1 or y1 - y0 < 1 or x1 < 0 or y1 < 0 or x0 > SIZE or y0 > SIZE or (x1 - x0) * (y1 - y0) > 4e6:
            continue
        dst = [(p[0] - x0, p[1] - y0) for p in pr]
        src = [(0, 0), (uw, 0), (uw, vh), (0, vh)]
        try:
            coeffs = perspective_coeffs(dst, src)
        except np.linalg.LinAlgError:
            continue
        warped = crop.transform((x1 - x0, y1 - y0), Image.PERSPECTIVE, coeffs, Image.NEAREST)
        # Recorta a la silueta del cuadrilátero.
        mask = Image.new("L", warped.size, 0)
        from PIL import ImageDraw

        ImageDraw.Draw(mask).polygon(dst, fill=255)
        a = np.array(warped)
        a[..., 3] = (a[..., 3].astype(np.float32) * (np.array(mask) / 255.0)).astype(np.uint8)
        if additive:
            # Suma la luz (sin luz del mundo, como "ignore_lighting").
            base = np.array(canvas).astype(np.float32)
            add = a[..., :3].astype(np.float32) * (a[..., 3:4].astype(np.float32) / 255.0)
            ys, xs = slice(max(0, y0), min(SIZE, y0 + a.shape[0])), slice(max(0, x0), min(SIZE, x0 + a.shape[1]))
            sub = add[ys.start - y0 : ys.stop - y0, xs.start - x0 : xs.stop - x0]
            base[ys, xs, :3] = np.clip(base[ys, xs, :3] + sub, 0, 255)
            canvas = Image.fromarray(base.astype(np.uint8), "RGBA")
            continue
        a[..., :3] = (a[..., :3] * 0.85).astype(np.uint8)  # luz de tormenta
        layer = Image.new("RGBA", canvas.size)
        layer.paste(Image.fromarray(a, "RGBA"), (x0, y0))
        canvas = Image.alpha_composite(canvas, layer)
    return canvas


def main() -> None:
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "tornado.png")
    detail = sys.argv[2] if len(sys.argv) > 2 else "alto"
    t = float(sys.argv[3]) if len(sys.argv) > 3 else 1.3
    descend = float(sys.argv[4]) if len(sys.argv) > 4 else None
    render(detail, t, descend).save(out)
    print(f"vista previa en {out}")


if __name__ == "__main__":
    main()
