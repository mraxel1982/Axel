"""Mas sincronia: la camara da un paso corto con cada bombo y cada palma, y el fondo entero respira con el ritmo (sin destellos)."""
from shot import *
def headroom(sh, chs, k=HR):
    """deja margen de brillo: el canal baja a k y cada pieza sube su propio brillo en la misma medida. En reposo se ve igual, pero ahora los
    golpes de luz de la v9 (que no se veian porque el canal ya estaba al maximo) funcionan de verdad."""
    L, C = sh.L, set(chs); n = 0
    for c in C:
        for q in '123': L.chan[c][q] = str(int(round(int(L.chan[c][q]) * k)))
    for o in L.objs + L.new:
        if o['1'] in TRIG:
            if o['1'] == '899' and int(f(o, 23)) in C:
                for q in '789': o[q] = str(int(round(f(o, q) * k)))
            elif o['1'] == '1006' and '_m' not in o and o.get('52') != '1' and o.get('48') != '1' and int(f(o, 51)) in C:
                for q in '789': o[q] = str(int(round(f(o, q) * .92)))
            continue
        for a, b, h in (('21', '41', '43'), ('22', '42', '44')):
            if a in o and int(f(o, a)) in C:
                p = o[h].split('a') if o.get(b) == '1' and h in o else ['0', '1', '1', '0', '0']; p[2] = num(round(min(2, float(p[2]) / k), 2)); o[b] = '1'; o[h] = 'a'.join(p); n += 1
    return n
def camera(sh, k=1.75):
    """los empujones de camara de la v9 (1.7 %) apenas se notaban: ahora casi el doble, siempre volviendo al mismo zoom."""
    L = sh.L; Z = [o for o in L.objs if o['1'] == '1913' and o.get('62') == '1']; by = {}
    for o in Z: by.setdefault(o['57'], []).append(o)
    call = {}
    for o in L.objs:
        if o['1'] == '1268' and o.get('62') == '1': call.setdefault(o['57'], []).append(o['51'])
    n = 0
    for g, v in by.items():
        up = [o for o in v if f(o, 10) <= .06]
        back = [q for s in call.get(g, []) for q in by.get(s, []) if f(q, 10) > .1]
        if len(up) != 1 or not back: continue
        z = f(back[0], 371, 1); a = f(up[0], 371, 1) - z
        if 0 < a < .035: up[0]['371'] = num(round(z + a * k, 3)); n += 1
    return n
