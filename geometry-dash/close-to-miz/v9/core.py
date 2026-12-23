"""Nucleo del generador v9: carga la v8, tiempo musical, ayudas de color y creacion de objetos."""
import sys, os, json, base64, gzip, math, colorsys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'lib'))
import gmd
from v8 import FILES, SPD, TimeMap
BEAT = 60 / 126
# residuo (s) de la rejilla musical en cada tramo de velocidad, medido en los triggers de la v8
RES = [.0132, .0384, .0430, .0092, -.0159, .0703, .0333, .0803, .0933, .0420]

def f(o, k, d=0.0):
    try: return float(o.get(str(k), d))
    except ValueError: return d
def groups(o): return [int(g) for g in o.get('57', '').split('.') if g]
def num(v):
    if isinstance(v, str): return v
    if isinstance(v, bool): return '1' if v else '0'
    if isinstance(v, int): return str(v)
    s = f"{v:.3f}".rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s

# ---------- color
def hsv2rgb(h, s, v):
    r, g, b = colorsys.hsv_to_rgb((h % 360) / 360, min(1, max(0, s)), min(1, max(0, v)))
    return (r, g, b)
def rgb2hsv(c):
    h, s, v = colorsys.rgb_to_hsv(*[min(1, max(0, x)) for x in c])
    return h * 360, s, v
def parse_hsv(s):
    p = s.split('a')
    return float(p[0]), float(p[1]), float(p[2]), p[3] == '1', p[4] == '1'
def apply_hsv(c, hs):
    if not hs: return c
    dh, s, v, sa, va = parse_hsv(hs)
    h, S, V = rgb2hsv(c)
    return hsv2rgb(h + dh, S + s if sa else S * s, V + v if va else V * v)
def hsv_from_red(c):
    """HSV relativo a (255,0,0) que da el color c (0..1)."""
    h, s, v = rgb2hsv(c)
    h = (h + 180) % 360 - 180
    return f"{num(round(h, 1))}a{num(round(s, 3))}a{num(round(v, 3))}a0a0"
def luma(c): return .299 * c[0] + .587 * c[1] + .114 * c[2]
def mix(a, b, k): return tuple(x + (y - x) * k for x, y in zip(a, b))

class Level:
    def __init__(s):
        s.raw, s.kv, lvl = gmd.load(FILES['v8'])
        head, s.objs = gmd.parse_objs(lvl)
        h = head.split(','); s.hd = [(h[i], h[i + 1]) for i in range(0, len(h) - 1, 2)]
        s.tail = head
        s.hdr = dict(s.hd)
        s.chan = {}
        s.chorder = []
        for c in s.hdr['kS38'].split('|'):
            if c:
                q = c.split('_'); d = dict(zip(q[::2], q[1::2])); s.chan[int(d['6'])] = d; s.chorder.append(int(d['6']))
        s.tm = TimeMap(s.objs, 0)
        s.new = []
        s._ch = 276; s._gr = 6173; s.names = {}
    # ---------- tiempo
    def x(s, t):
        """x del jugador en el tiempo musical t (s), con la rejilla real de la v8 (t = n*BEAT cae en el golpe)."""
        seg = s.tm.seg
        for i in range(len(seg) - 1, -1, -1):
            x0, t0, v = seg[i]
            xx = x0 + (t + RES[i] - t0) * v
            if xx >= x0 - 1e-6 or i == 0: return xx
        return 0
    def t(s, x):
        seg = s.tm.seg
        for i in range(len(seg) - 1, -1, -1):
            x0, t0, v = seg[i]
            if x >= x0 or i == 0: return t0 + (x - x0) / v - RES[i]
    def xb(s, beat): return s.x(beat * BEAT)
    # ---------- ids
    def channel(s, rgb=(1, 0, 0), blend=False, op=1.0, name=None):
        c = s._ch; s._ch += 1
        assert c < 1000
        r, g, b = [int(round(max(0, min(1, v)) * 255)) for v in rgb]
        d = {'1': str(r), '2': str(g), '3': str(b), '11': '255', '12': '255', '13': '255', '4': '-1', '6': str(c)}
        if blend: d['5'] = '1'
        d.update({'7': num(op), '15': '1', '18': '0', '8': '1'})
        s.chan[c] = d; s.chorder.append(c)
        if name: s.names[name] = c
        return c
    def group(s, name=None):
        g = s._gr; s._gr += 1
        assert g < 10000
        if name: s.names[name] = g
        return g
    # ---------- salida
    def header(s):
        ks = '|'.join('_'.join(f"{k}_{v}" for k, v in s.chan[c].items()) for c in s.chorder) + '|'
        out = []
        for k, v in s.hd: out += [k, ks if k == 'kS38' else s.hdr[k]]
        return ','.join(out)
    def text(s):
        objs = s.objs + s.new
        return s.header() + ';' + ';'.join(','.join(f"{k},{v}" for k, v in o.items()) for o in objs) + ';'
    def save_txt(s, path): open(path, 'w').write(s.text())
