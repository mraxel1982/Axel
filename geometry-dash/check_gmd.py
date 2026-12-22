"""Revisa un .gmd: que se pueda decodificar igual que el de referencia y que los datos estén sanos.

Uso:  python3 check_gmd.py NEON_OVERDRIVE.gmd [referencia.gmd]
"""
from __future__ import annotations

import collections
import colorsys
import re
import sys

from gdlevel import decode_gmd

NUMERIC_OK_EXCEPT = {"31", "43", "44", "49", "57", "145", "442"}   # texto, HSV, grupos, partículas
TARGET_KEYS = {"901": ["51"], "1346": ["51", "71"], "1007": ["51"], "1268": ["51"], "1049": ["51"],
               "1347": ["51", "71"], "1616": ["51"], "2067": ["51", "71"]}   # 2067 = escala (2.2)


# tamaño base (ancho, alto) en unidades de las piezas "sólidas" más usadas; los brillos radiales
# cuentan al 30% porque se desvanecen hacia el borde
SOLID_SIZE = {"211": (30, 30), "1011": (30, 30), "503": (30, 20), "917": (7.5, 7.5),
              "916": (15, 15), "693": (30, 30), "694": (60, 30)}
GLOW_SIZE = {"1888": (59, 59), "1886": (40, 40), "1887": (20, 20)}
SCREEN_AREA = 711 * 320


def _luma(rgb):
    return 0.3 * rgb[0] + 0.59 * rgb[1] + 0.11 * rgb[2]


def apply_hsv(rgb, hsv_text):
    """Ajuste HSV del juego ("tono a sat a valor a sumaSat a sumaValor") sobre un color."""
    if not hsv_text:
        return rgb
    h, s_, v, s_add, v_add = hsv_text.split("a")
    hh, ss, vv = colorsys.rgb_to_hsv(*(c / 255 for c in rgb))
    hh = (hh + float(h) / 360) % 1
    ss = ss + float(s_) if s_add == "1" else ss * float(s_)
    vv = vv + float(v) if v_add == "1" else vv * float(v)
    r, g, b = colorsys.hsv_to_rgb(hh, min(max(ss, 0), 1), min(max(vv, 0), 1))
    return (r * 255, g * 255, b * 255)


def channel_info(head):
    """canal -> dict con rgb, opacidad, blending, copia (canal fuente) y HSV de la copia."""
    info = {}
    for entry in head.split(",")[1].split("|"):
        p = entry.split("_")
        kv = dict(zip(p[0::2], p[1::2]))
        if "6" not in kv:
            continue
        info[kv["6"]] = {"rgb": (float(kv.get("1", 255)), float(kv.get("2", 255)), float(kv.get("3", 255))),
                         "op": float(kv.get("7", 1)), "copy": kv.get("9"), "hsv": kv.get("10")}
    return info


def channel_brightness(head, objs):
    """canal -> brillo máximo que llega a tener (luma 0-255 x opacidad), según la cabecera y los
    triggers de color. Los canales que copian otro se calculan con todos los colores que llega a
    tener su fuente (con el ajuste HSV de la copia)."""
    info = channel_info(head)
    colors = collections.defaultdict(list)   # canal -> colores que llega a tener
    for ch, c in info.items():
        if not c["copy"]:
            colors[ch].append(c["rgb"])
    for o in objs:
        if o.get("1") == "899":
            colors[o.get("23", "1")].append((float(o.get("7", 255)), float(o.get("8", 255)),
                                             float(o.get("9", 255))))

    def possible(ch, depth=0):
        c = info.get(ch)
        if c and c["copy"] and depth < 8:
            return [apply_hsv(rgb, c["hsv"]) for rgb in possible(c["copy"], depth + 1)]
        return colors.get(ch) or [(255, 255, 255)]

    best = {}
    for ch in set(info) | set(colors):
        op = info[ch]["op"] if ch in info else 1.0
        best[ch] = max(_luma(rgb) for rgb in possible(ch)) * op
    return best


# Canales de las cortinas del remaster (apagón negro 55 y destello blanco 56): son grandes a
# propósito, empiezan invisibles (alpha 0) y esperan estacionadas fuera de la pantalla; solo se
# acercan y se encienden un momento en las transiciones.
CURTAIN_CHANNELS = {"55", "56"}


def big_bright(head, objs, limit=0.08, min_bright=100, skip_channels=CURTAIN_CHANNELS):
    """Busca figuras grandes y brillantes (lo que en la v1 tapaba media pantalla)."""
    bright = channel_brightness(head, objs)
    found = []
    for o in objs:
        oid = o.get("1")
        if o.get("21") in skip_channels:
            continue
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
    for k in ("k4", "k2", "k3", "k16", "k21", "k50", "kCEK", "k45" if "k45" in keys else "k8"):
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
    # formato que escribe el juego (comparado con niveles reales de 2.2); un canal que copia a
    # otro lleva _9_fuente y, si tiene ajuste, _10_HSV antes del final
    chan_re = re.compile(r"1_\d+_2_\d+_3_\d+_11_255_12_255_13_255_4_-1_6_\d+(_5_1)?_7_[\d.]+_15_1"
                         r"(_9_\d+(_10_-?[\d.]+a[\d.]+a[\d.]+a[01]a[01])?)?_18_0_8_1")
    for entry in head.split(",")[1].split("|"):
        if entry and not chan_re.fullmatch(entry):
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
    print(f"  nombre: {keys.get('k2')}  canción: {'Newgrounds ' + keys['k45'] if 'k45' in keys else 'oficial ' + str(keys.get('k8'))}  objetos: {len(objs)}")
    print(f"  canales en cabecera: {len(channels)}  grupos usados: {len(groups_defined)}")
    print(f"  x máximo (objetos): {gameplay_end:.0f}   x máximo (triggers): {trig_end:.0f}")
    print(f"  tiempo aprox. a 1x: {gameplay_end / 311.58:.1f} s")
    print("  más comunes:", ", ".join(f"{k}x{v}" for k, v in ids.most_common(12)))
    for w in warns[:10]:
        print("  AVISO:", w)
    for e in errors[:30]:
        print("  ERROR:", e)
    # Un fondo grande detrás del jugador es normal si no es de brillo aditivo; lo que no puede pasar es que
    # algo grande quede DELANTE. Las cortinas (destello, oscuridad) deben empezar invisibles (alpha 0).
    additive = {m for m in re.findall(r"_5_1_6_(\d+)|_6_(\d+)_5_1", head.split(",")[1]) for m in m if m}
    hidden = {o["51"] for o in objs if o.get("1") == "1007" and float(o.get("35", 1)) == 0
              and float(o.get("10", 0)) == 0 and float(o["2"]) < 60}

    bright = channel_brightness(head, objs)

    def behind(o):                                           # el brillo aditivo de fondo se vale si es tenue (< 60 de 255)
        return int(o.get("24", 0)) in (-5, -3, -1, 1, 3) and (o.get("21", "") not in additive or bright.get(o["21"], 255) < 60)
    front = [o for o in objs if not behind(o) and not hidden.intersection(o.get("57", "").split("."))]
    bb = big_bright(head, front)
    back = len(big_bright(head, objs)) - len(bb)
    print(f"  figuras grandes y brillantes (>8% de pantalla): {len(bb)} delante o de brillo aditivo; {back} de fondo u ocultas")
    for frac, b, oid, ch, x, y in bb[:8]:
        print(f"    id {oid} canal {ch} en ({x},{y}): {frac * 100:.0f}% de pantalla, brillo {b:.0f}")
    if bb:
        errors.append(f"{len(bb)} figuras grandes y brillantes")
    # Las líneas 467/468/1202 son sólidas en el juego: como deco deben llevar Passable (134),
    # si no, el jugador se estrella contra ellas.
    # Muchas piezas "deco" (cuadros 211/917, puntos...) también son sólidas: toda la deco
    # debe llevar Passable. Solo el gameplay puede quedar sin ella.
    gameplay_ids = {"1", "8", "39", "99", "101", "200", "201", "202", "203", "1334", "1329", "10", "11", "12", "13", "35", "36", "47", "67", "84", "111", "140",
                    "141", "660", "745", "1022", "1330", "1331", "1332", "1333", "1594", "1704", "1751",
                    "1933"}   # 745 robot, 1331 araña, 1933 swing
    deco_solid = [o for o in objs if o.get("36") != "1" and o.get("1") not in gameplay_ids
                  and o.get("134") != "1"]
    n_play = sum(1 for o in objs if o.get("1") in ("1", "8", "39") and o.get("134") != "1")
    print(f"  deco sin Passable: {len(deco_solid)}   bloques/picos que chocan: {n_play}")
    for o in deco_solid[:5]:
        print(f"    id {o['1']} en ({o.get('2')},{o.get('3')})")
    if deco_solid:
        errors.append(f"{len(deco_solid)} objetos de deco que pueden chocar")
    # En el juego, una pieza estirada (escala X distinta de Y) o volteada que gira con un trigger
    # pierde su ángulo (en la v2 los aros de los portales salían como rayitas horizontales).
    rotated = {o["51"] for o in objs if o.get("1") == "1346" and o.get("51")}
    bad_rot = []
    for o in objs:
        if o.get("36") == "1" or not rotated.intersection(o.get("57", "").split(".")):
            continue
        if o.get("128", "1") != o.get("129", "1") or o.get("4") == "1" or o.get("5") == "1":
            bad_rot.append(o)
    print(f"  piezas estiradas o volteadas en grupos que giran: {len(bad_rot)}")
    for o in bad_rot[:5]:
        print(f"    id {o['1']} en ({o.get('2')},{o.get('3')}) escala {o.get('128')}x{o.get('129')}")
    if bad_rot:
        errors.append(f"{len(bad_rot)} piezas estiradas que giran (el juego les quita el ángulo)")
    # Un objeto en dos grupos que cambian de opacidad da un resultado incierto
    faded = {o["51"] for o in objs if o.get("1") == "1007" and o.get("51")}
    two_alpha = [o for o in objs if o.get("36") != "1"
                 and len(faded.intersection(o.get("57", "").split("."))) > 1]
    if two_alpha:
        warns.append(f"{len(two_alpha)} objetos en dos grupos con alpha")
        print(f"  AVISO: {len(two_alpha)} objetos en dos grupos con alpha")
    print("  resultado:", "OK" if not errors else f"{len(errors)} errores")
    return not errors


if __name__ == "__main__":
    ok = check(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
    sys.exit(0 if ok else 1)
