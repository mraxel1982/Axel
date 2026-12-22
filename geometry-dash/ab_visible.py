"""Revisa que en el JUEGO se vea todo lo que se dibujó en ABISMO.

Uso: python3 ab_visible.py [ABISMO.gmd]

1. Piezas demasiado grandes. El juego guarda cada objeto en una columna de 100 unidades según su
   centro y solo dibuja las columnas cercanas a la pantalla: si el centro queda a más de 100 de la
   orilla, la pieza entera desaparece aunque la mitad siga a la vista.
2. Brillo automático. A las líneas y bloques el juego les agrega un brillo propio si no llevan la
   opción "No Glow" (96): eran los picos de luz del título.
3. Desvanecido de la orilla. Sin "Don't Fade" (64) y "Don't Enter" (67) las piezas del borde se hacen
   transparentes y se mueven por su cuenta.
"""
from __future__ import annotations

import collections
import math
import pathlib
import sys

from check_gmd import decode_gmd

SIZE = {"1": (30, 30), "211": (30, 30), "693": (30, 30), "694": (60, 30), "1764": (8, 8), "1202": (30, 3), "468": (30, 1.5), "1753": (30, 1),
        "1754": (30, .5), "1835": (30, 30), "1837": (30, 30), "1836": (15, 15), "1838": (15, 15), "1888": (59, 59), "1886": (40, 40),
        "1887": (20, 20), "1011": (30, 30)}
GLOWS = {"1888", "1886", "1887"}
HALF, HALF_GLOW = 102.0, 165.0      # media pieza que puede sobresalir; los brillos se desvanecen en el borde


def check(path):
    objs = decode_gmd(pathlib.Path(path).read_text(encoding="utf-8"))["objects"]
    locked = {o["51"] for o in objs if o.get("1") == "901" and o.get("58") == "1" and "143" not in o}
    big, glowing, fading = [], collections.Counter(), collections.Counter()
    for o in objs:
        if o.get("36") == "1" or o.get("134") != "1":
            continue
        if o.get("96") != "1":
            glowing[o["1"]] += 1
        if o.get("64") != "1" or o.get("67") != "1":
            fading[o["1"]] += 1
        if o["1"] not in SIZE:
            continue
        w, h = SIZE[o["1"]]
        w, h, a = w * float(o.get("128", 1)), h * float(o.get("129", 1)), math.radians(float(o.get("6", 0)))
        hw = (abs(w * math.cos(a)) + abs(h * math.sin(a))) / 2
        hh = (abs(w * math.sin(a)) + abs(h * math.cos(a))) / 2
        lim = HALF_GLOW if o["1"] in GLOWS else HALF
        if max(hw, hh) <= lim:
            continue
        follows = locked & set(o.get("57", "").split("."))
        big.append(("fija" if follows else "suelta", hw, hh, o))
    return big, glowing, fading


def main(path=None):
    path = path or sys.argv[1] if path or len(sys.argv) > 1 else str(pathlib.Path(__file__).with_name("ABISMO.gmd"))
    big, glowing, fading = check(path)
    loose = [b for b in big if b[0] == "suelta"]
    print(f"piezas que el juego puede dejar de dibujar: {len(loose)}")
    for _, hw, hh, o in sorted(loose, key=lambda b: -max(b[1], b[2]))[:12]:
        print(f"   id {o['1']} en x={o['2']} y={o['3']} mide {2 * hw:.0f} x {2 * hh:.0f}, color {o.get('21')}")
    fixed = [b for b in big if b[0] == "fija"]
    print(f"piezas grandes que viajan con la cámara (se ven mientras su centro esté en pantalla): {len(fixed)}")
    print(f"con brillo automático: {sum(glowing.values())} {dict(glowing.most_common(4))}")
    print(f"con desvanecido de orilla: {sum(fading.values())}")
    bad = bool(loose or glowing or fading)
    print("RESULTADO:", "MAL" if bad else "bien")
    return bad


if __name__ == "__main__":
    sys.exit(main())
