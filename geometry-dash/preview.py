"""Vista previa aproximada del nivel (no es el render real del juego, solo para revisar el diseño).

Uso:  python3 preview.py            -> preview/frames.png (varias "capturas") y preview/mapa.png
"""
from __future__ import annotations

import base64
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import gameplay as gp
import neon_overdrive as no
import sim
from gameplay import X

OUTDIR = Path(__file__).with_name("preview")
LAYER_ORDER = {-3: 0, -1: 1, 1: 2, 3: 3, 5: 4, 7: 5, 9: 6}


def palette_at(k):
    cur = dict(no.INTRO)
    cur[no.CH_TFILL] = no.tower_fill(no.INTRO[no.BG])
    for kk, ch in sorted(no.PALETTES.items()):
        if kk <= k:
            cur.update(ch)
            if no.BG in ch:
                cur[no.CH_TFILL] = no.tower_fill(ch[no.BG])
    return cur


def player_path():
    g = gp.build()
    world = sim.World(g.items)
    holds = sim.plan_level(g, world, inflate_world=sim.World(g.items, inflate=4), verbose=False)
    path = []
    p = sim.P(x=sim.START_X)
    for f in range(len(holds)):
        p = sim.frame(p, holds[f], world)
        path.append((p.x, p.y, p.mode))
    return path


def render_frame(objs, scene_group, k, path, W=570, H=320, scale=2):
    px = X(k)
    # posición del jugador en ese momento
    py, mode = 15, "cube"
    for x, y, m in path:
        if x >= px:
            py, mode = y, m
            break
    zoom = 1.0
    left = px - 190
    bottom = -20 if mode in ("ship", "ufo", "wave") else -75
    pal = palette_at(k)
    img = np.zeros((H * scale, W * scale, 3), dtype=np.float32)
    img[:] = np.array(pal[no.BG], dtype=np.float32)

    def to_screen(x, y):
        return ((x - left) * scale, (H - (y - bottom)) * scale)

    def draw_poly(points, rgb, opacity, blend, outline=None, width=1):
        layer = Image.new("RGBA", (W * scale, H * scale), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        if outline is None:
            d.polygon(points, fill=tuple(int(c) for c in rgb) + (255,))
        else:
            d.polygon(points, fill=(0, 0, 0, 255), outline=tuple(int(c) for c in outline) + (255,), width=width)
        a = np.asarray(layer, dtype=np.float32)
        mask = a[:, :, 3:4] / 255.0
        nonlocal img
        if blend:
            img = img + a[:, :, :3] * mask * opacity
        else:
            img = img * (1 - mask * opacity) + a[:, :, :3] * mask * opacity

    lock_dx = px - 15 - no.SCENE_OFF
    items = []
    for o in objs:
        if o.get(36) == 1:
            continue
        x, y = o[2], o[3]
        groups = o.get(57, [])
        if scene_group in groups:
            x += lock_dx
        if not (left - 300 < x < left + W + 300):
            continue
        layer = o.get(24, 5 if o[1] in (1, 8) else 1)
        items.append((LAYER_ORDER.get(layer, 2), o.get(25, 0), x, y, o))
    items.sort(key=lambda t: (t[0], t[1]))
    for _, _, x, y, o in items:
        oid = o[1]
        ch = o.get(21, 0)
        rgb = pal.get(ch, (255, 255, 255))
        op, blend = no.STYLE.get(ch, (1, False))
        if oid in (211, 85, 86, 87, 1525, 1526, 1527, 1528):
            sx, sy = o.get(128, 1), o.get(129, 1)
            if oid != 211:
                sx = sy = sx * (2.2 if oid in (85, 86, 87) else 1.3)
            w, h = 30 * sx, 30 * sy
            rot = math.radians(o.get(6, 0) + (45 if oid in (1525, 1526, 1527, 1528) else 0))
            pts = []
            for dx, dy in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)):
                rx = dx * math.cos(rot) + dy * math.sin(rot)
                ry = -dx * math.sin(rot) + dy * math.cos(rot)
                pts.append(to_screen(x + rx, y + ry))
            if op > 0:
                draw_poly(pts, rgb, op, blend)
        elif oid == 1:
            pts = [to_screen(x - 15, y - 15), to_screen(x + 15, y - 15), to_screen(x + 15, y + 15), to_screen(x - 15, y + 15)]
            draw_poly(pts, (0, 0, 0), 1, False, outline=rgb, width=2)
        elif oid == 8:
            s = -1 if o.get(5) else 1
            pts = [to_screen(x - 15, y - 15 * s), to_screen(x + 15, y - 15 * s), to_screen(x, y + 15 * s)]
            draw_poly(pts, (0, 0, 0), 1, False, outline=rgb, width=2)
        elif oid in (35, 67):
            col = (255, 230, 0) if oid == 35 else (0, 200, 255)
            draw_poly([to_screen(x - 13, y - 2), to_screen(x + 13, y - 2), to_screen(x + 10, y + 4), to_screen(x - 10, y + 4)], col, 1, False)
        elif oid in (36, 84):
            col = (255, 230, 0) if oid == 36 else (0, 200, 255)
            pts = [to_screen(x + 16 * math.cos(a), y + 16 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 16)]
            draw_poly(pts, col, 1, False)
        elif oid in (10, 11, 12, 13, 47, 111, 660):
            col = {12: (0, 255, 80), 13: (255, 80, 255), 47: (255, 60, 60), 111: (255, 160, 0),
                   660: (0, 160, 255), 10: (0, 150, 255), 11: (255, 230, 0)}[oid]
            hh = 40 if oid in (10, 11) else 43
            pts = [to_screen(x + 10 * math.cos(a), y + hh * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 20)]
            draw_poly(pts, (0, 0, 0), 1, False, outline=col, width=3)
        elif oid == 914:
            msg = base64.b64decode(o[31]).decode()
            layer = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
            d = ImageDraw.Draw(layer)
            size = int(22 * o.get(128, 1) * scale)
            try:
                font = ImageFont.truetype("DejaVuSans-Bold.ttf", size)
            except OSError:
                font = ImageFont.load_default()
            sx_, sy_ = to_screen(x, y)
            alpha_title = 1.0 if ch != no.CH_TITLE else 1.0
            d.text((sx_, sy_), msg, fill=tuple(int(c) for c in rgb), font=font, anchor="mm")
            img = np.asarray(layer, dtype=np.float32)
    # suelo
    gy0 = int(to_screen(0, 0)[1])
    img[gy0:, :, :] = np.array(pal[no.GROUND], dtype=np.float32)
    img[gy0:gy0 + 2 * scale, :, :] = np.array(pal[no.LINE], dtype=np.float32)
    # jugador
    sx_, sy_ = to_screen(px, py)
    pim = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(pim)
    r = 15 * scale
    d.rectangle([sx_ - r, sy_ - r, sx_ + r, sy_ + r], fill=(255, 255, 255), outline=(0, 0, 0), width=2)
    d.text((8, 8), f"beat {k}  ({mode})", fill=(255, 255, 255))
    return pim


def main():
    OUTDIR.mkdir(exist_ok=True)
    g, _ = no.build()
    objs = no.L.objects
    scene = no.G["scene"]
    path = player_path()
    beats = [3, 40, 69, 86, 103, 118, 136, 150, 166, 177, 189, 214, 235]
    frames = [render_frame(objs, scene, k, path, scale=1) for k in beats]
    cols = 3
    rows = math.ceil(len(frames) / cols)
    w, h = frames[0].size
    sheet = Image.new("RGB", (w * cols + 10 * (cols - 1), h * rows + 10 * (rows - 1)), (20, 20, 20))
    for i, fr in enumerate(frames):
        sheet.paste(fr, ((i % cols) * (w + 10), (i // cols) * (h + 10)))
    sheet.save(OUTDIR / "frames.png")
    print("guardado", OUTDIR / "frames.png")


if __name__ == "__main__":
    main()
