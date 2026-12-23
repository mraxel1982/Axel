"""Lectura de la version 8 y conversion entre posicion X y segundos."""
import sys, os
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, 'lib'))
import gmd
FILES = dict(v8=RAIZ + '/entrada/Close_to_Miz_version_8.gmd')
def lev(name):
    raw, kv, lvl = gmd.load(FILES[name])
    head, objs = gmd.parse_objs(lvl)
    h = head.split(',')
    hd = {h[i]: h[i + 1] for i in range(0, len(h) - 1, 2)}
    return hd, objs
def f(o, k, d=0.0):
    try: return float(o.get(str(k), d))
    except ValueError: return d
def groups(o):
    return [int(g) for g in o.get('57', '').split('.') if g]
SPD = {200: 251.16008, 201: 311.58, 202: 387.42014, 203: 468.0, 1334: 576.0002}
class TimeMap:
    def __init__(s, objs, start=0):
        pts = sorted((f(o, 2), SPD[int(o['1'])]) for o in objs if int(o['1']) in SPD)
        v0 = {0: 311.58, 1: 251.16008, 2: 387.42014, 3: 468.0, 4: 576.0002}[start]
        s.seg = [(0.0, 0.0, v0)]
        for x, v in pts:
            x0, t0, vv = s.seg[-1]
            s.seg.append((x, t0 + (x - x0) / vv, v))
    def t(s, x):
        last = s.seg[0]
        for g in s.seg:
            if g[0] <= x: last = g
            else: break
        return last[1] + (x - last[0]) / last[2]
    def x(s, t):
        last = s.seg[0]
        for g in s.seg:
            if g[1] <= t: last = g
            else: break
        return last[0] + (t - last[1]) * last[2]
