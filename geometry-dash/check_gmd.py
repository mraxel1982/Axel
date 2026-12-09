"""Revisa un .gmd: que se pueda decodificar igual que el de referencia y que los datos estén sanos.

Uso:  python3 check_gmd.py NEON_OVERDRIVE.gmd [referencia.gmd]
"""
from __future__ import annotations

import collections
import re
import sys

from gdlevel import decode_gmd

NUMERIC_OK_EXCEPT = {"31", "49", "57", "145", "442"}   # texto, HSV, grupos, partículas
TARGET_KEYS = {"901": ["51"], "1346": ["51", "71"], "1007": ["51"], "1268": ["51"], "1049": ["51"],
               "1347": ["51", "71"], "1616": ["51"]}


# tamaño base (ancho, alto) en unidades de las piezas "sólidas" más usadas; los brillos radiales
# cuentan al 30% porque se desvanecen hacia el borde
SOLID_SIZE = {"211": (30, 30), "1011": (30, 30), "503": (30, 20), "917": (7.5, 7.5),
              "916": (15, 15), "693": (30, 30), "694": (60, 30)}
GLOW_SIZE = {"1888": (59, 59), "1886": (40, 40), "1887": (20, 20)}
SCREEN_AREA = 711 * 320


def channel_brightness(head, objs):
    """canal -> brillo máximo que llega a tener (luma 0-255 x opacidad), según la cabecera y los
    triggers de color."""
    best = {}
    for entry in head.split(",")[1].split("|"):
        p = entry.split("_")
        kv = dict(zip(p[0::2], p[1::2]))
        if "6" not in kv:
            continue
        luma = 0.3 * float(kv.get("1", 255)) + 0.59 * float(kv.get("2", 255)) + 0.11 * float(kv.get("3", 255))
        best[kv["6"]] = luma * float(kv.get("7", 1))
    for o in objs:
        if o.get("1") == "899":
            luma = 0.3 * float(o.get("7", 255)) + 0.59 * float(o.get("8", 255)) + 0.11 * float(o.get("9", 255))
            ch = o.get("23", "1")
            best[ch] = max(best.get(ch, 0), luma * float(o.get("35", 1)))
    return best


def big_bright(head, objs, limit=0.08, min_bright=100):
    """Busca figuras grandes y brillantes (lo que en la v1 tapaba media pantalla)."""
    bright = channel_brightness(head, objs)
    found = []
    for o in objs:
        oid = o.get("1")
        if oid in SOLID_SIZE:
            w, h = SOLID_SIZE[oid]
            weight = 1.0
        elif oid in GLOW_SIZE:
            w, h = GLOW_SIZE[oid]
            weight = 0.3
        else:
            continue
        s = float(o.get("32", 1))
        # lo que cabe en una pantalla (711 x 320): una tira larga y delgada no tapa la pantalla
        ww = min(w * s * float(o.get("128", 1)), 711)
        hh = min(h * s * float(o.get("129", 1)), 320)
        area = ww * hh * weight
        ch = o.get("22", o.get("21", "1004"))
        b = bright.get(ch, 255)
        if (area / SCREEN_AREA > limit and b > min_bright) or area / SCREEN_AREA > 0.3:
            found.append((area / SCREEN_AREA, b, oid, ch, o.get("2"), o.get("3")))
    return sorted(found, reverse=True)


def check(path, ref_path=None):
    text = open(path, encoding="utf-8").read()
    errors, warns = [], []
    if not text.startswith('<?xml version="1.0"?><plist version="1.0" gjver="2.0"><dict>'):
        errors.append("encabezado XML distinto al del juego")
    d = decode_gmd(text)
    keys = d["keys"]
    for k in ("k4", "k2", "k3", "k16", "k21", "k50", "kCEK", "k8"):
        if k not in keys:
            errors.append(f"falta la llave {k} en el plist")
    if not re.fullmatch(r"[A-Za-z0-9_\-=]+", keys["k4"]):
        errors.append("k4 tiene caracteres fuera de base64 URL-safe")
    if ref_path:
        ref = decode_gmd(open(ref_path, encoding="utf-8").read())
        if [k for k in ref["keys"]] != [k for k in keys]:
            warns.append(f"orden de llaves distinto a la referencia: {list(ref['keys'])} vs {list(keys)}")
        if ref["keys"]["k4"][:10] != keys["k4"][:10]:
            warns.append(f"inicio de k4 distinto: ref {ref['keys']['k4'][:14]} vs {keys['k4'][:14]}")
    head = d["header"]
    if not head.startswith("kS38,"):
        errors.append("la cabecera no empieza con kS38")
    for entry in head.split(",")[1].split("|"):
        if entry and "_15_1_18_0_8_1" not in entry:
            errors.append(f"canal con formato distinto al del juego: {entry}")
    channels = set(re.findall(r"(?:^|_)6_(\d+)", head.split(",")[1]))
    objs = d["objects"]
    groups_defined = collections.Counter()
    ids = collections.Counter()
    max_x, min_x = -1e9, 1e9
    used_channels = set()
    for i, o in enumerate(objs):
        for k, v in o.items():
            if not k.isdigit():
                errors.append(f"objeto {i}: llave no numérica {k!r}")
            if k not in NUMERIC_OK_EXCEPT:
                try:
                    float(v)
                except ValueError:
                    errors.append(f"objeto {i}: valor no numérico {k}={v!r}")
            if v in ("nan", "inf", "-inf", ""):
                errors.append(f"objeto {i}: valor raro {k}={v!r}")
        ids[o["1"]] += 1
        if "155" in o or "156" in o:
            errors.append(f"objeto {i} (id {o['1']}) trae la llave 155/156 (color index): rompe los colores")
        x = float(o["2"])
        max_x, min_x = max(max_x, x), min(min_x, x)
        for g in o.get("57", "").split("."):
            if g:
                groups_defined[int(g)] += 1
        for ck in ("21", "22", "23"):
            if ck in o:
                used_channels.add(o[ck])
    if min_x < 0:
        errors.append(f"hay objetos con x negativa (min {min_x})")
    # referencias de triggers
    for i, o in enumerate(objs):
        oid = o["1"]
        for k in TARGET_KEYS.get(oid, []):
            g = int(float(o.get(k, "0")))
            if g and g not in groups_defined:
                errors.append(f"trigger {oid} (#{i}) apunta al grupo {g} que no existe")
        if oid == "1006" and o.get("52") == "1":
            g = int(o["51"])
            if g not in groups_defined:
                errors.append(f"pulso a grupo {g} que no existe")
        if o.get("62") == "1" and o.get("87") != "1":
            warns.append(f"trigger #{i} activado por spawn sin multi-trigger")
        if o.get("36") == "1" and o.get("62") != "1" and float(o["2"]) > max_x:
            pass
    missing = {c for c in used_channels if c not in channels and int(c) < 1000}
    if missing:
        errors.append(f"canales usados sin definir en la cabecera: {sorted(missing)}")
    # extremo del nivel sin contar triggers del banco
    gameplay_end = max(float(o["2"]) for o in objs if o.get("36") != "1")
    trig_end = max((float(o["2"]) for o in objs if o.get("36") == "1"), default=0)
    print(f"archivo: {path}")
    print(f"  nombre: {keys.get('k2')}  canción oficial: {keys.get('k8')}  objetos: {len(objs)}")
    print(f"  canales en cabecera: {len(channels)}  grupos usados: {len(groups_defined)}")
    print(f"  x máximo (objetos): {gameplay_end:.0f}   x máximo (triggers): {trig_end:.0f}")
    print(f"  tiempo aprox. a 1x: {gameplay_end / 311.58:.1f} s")
    print("  más comunes:", ", ".join(f"{k}x{v}" for k, v in ids.most_common(12)))
    for w in warns[:10]:
        print("  AVISO:", w)
    for e in errors[:30]:
        print("  ERROR:", e)
    bb = big_bright(head, objs)
    print(f"  figuras grandes y brillantes (>8% de pantalla): {len(bb)}")
    for frac, b, oid, ch, x, y in bb[:8]:
        print(f"    id {oid} canal {ch} en ({x},{y}): {frac * 100:.0f}% de pantalla, brillo {b:.0f}")
    if bb:
        errors.append(f"{len(bb)} figuras grandes y brillantes")
    # Las líneas 467/468/1202 son sólidas en el juego: como deco deben llevar Passable (134),
    # si no, el jugador se estrella contra ellas.
    # Muchas piezas "deco" (cuadros 211/917, puntos...) también son sólidas: toda la deco
    # debe llevar Passable. Solo el gameplay puede quedar sin ella.
    gameplay_ids = {"1", "8", "10", "11", "12", "13", "35", "36", "47", "67", "84", "111", "140",
                    "141", "660", "1022", "1330", "1331", "1332", "1333", "1594", "1704", "1751"}
    deco_solid = [o for o in objs if o.get("36") != "1" and o.get("1") not in gameplay_ids
                  and o.get("134") != "1"]
    n_play = sum(1 for o in objs if o.get("1") in ("1", "8") and o.get("134") != "1")
    print(f"  deco sin Passable: {len(deco_solid)}   bloques/picos que chocan: {n_play}")
    for o in deco_solid[:5]:
        print(f"    id {o['1']} en ({o.get('2')},{o.get('3')})")
    if deco_solid:
        errors.append(f"{len(deco_solid)} objetos de deco que pueden chocar")
    print("  resultado:", "OK" if not errors else f"{len(errors)} errores")
    return not errors


if __name__ == "__main__":
    ok = check(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
    sys.exit(0 if ok else 1)
