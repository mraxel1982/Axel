"""Cambio de paleta v8 -> v9: negro + azul fuerte, un acento rosa (Miz y los corazones)."""
from core import *
# rampa de luminosidad: negro -> marino -> azul fuerte -> celeste -> hielo
STOPS = [(0, (0, 0, 0)), (.06, (3, 6, 18)), (.14, (6, 14, 46)), (.24, (8, 28, 98)), (.36, (12, 50, 178)), (.50, (22, 86, 250)),
         (.64, (52, 138, 255)), (.78, (116, 188, 255)), (.90, (190, 226, 255)), (1.0, (242, 249, 255))]
def ramp(L):
    L = min(1, max(0, L))
    for (a, ca), (b, cb) in zip(STOPS, STOPS[1:]):
        if L <= b:
            k = (L - a) / (b - a); return tuple((x + (y - x) * k) / 255 for x, y in zip(ca, cb))
    return tuple(x / 255 for x in STOPS[-1][1])
def level(c):
    """claridad percibida 0..1 del color original (mezcla de brillo y luminancia)."""
    return .55 * max(c) + .45 * (.35 * c[0] + .5 * c[1] + .15 * c[2])
# por escena: matiz dominante original, contraste (gamma), ganancia, amplitud de matiz
SC = {
    's1': dict(ref=215, gam=1.10, gain=1.00, amp=20, off=0),
    's2': dict(ref=300, gam=1.30, gain=.92, amp=15, off=-2),
    's3': dict(ref=0, gam=1.30, gain=.96, amp=22, off=0),
    's4': dict(ref=300, gam=1.30, gain=.92, amp=15, off=-2),
    's5': dict(ref=250, gam=1.25, gain=.95, amp=30, off=0),
    's6': dict(ref=150, gam=1.85, gain=.70, amp=12, off=-3),
    's7': dict(ref=275, gam=1.25, gain=.95, amp=26, off=0),
    's7b': dict(ref=275, gam=1.25, gain=.95, amp=8, off=4),
    's8': dict(ref=330, gam=1.30, gain=.95, amp=26, off=0),
    's9': dict(ref=340, gam=2.6, gain=.60, amp=18, off=0),
    's11': dict(ref=330, gam=1.45, gain=.85, amp=24, off=0),
}
def scene_of(c):
    if c < 28: return None
    for hi, s in ((46, 's1'), (65, 's2'), (83, 's3'), (104, 's4'), (122, 's5'), (149, 's6'), (168, 's7'), (184, 's8'), (192, 's9'), (203, 's2'), (217, 's3'), (232, 's4'), (243, 's7b'), (253, 's5'), (256, 's2'), (275, 's11')):
        if c <= hi: return s
    return None
# canales que se quedan como estan (Miz y su brillo, corazon de cristal -> rosa)
KEEP = {62, 63, 102, 103, 121, 122, 143, 144, 163, 164, 190, 191, 255, 256, 274, 275}
PINK = {172, 179}
MIZ_G = {683}           # Miz en la escena 1 comparte canal con otros objetos: se reconoce por grupo
def pinkify(c):
    h, s, v = rgb2hsv(c); return hsv2rgb(332 + 10 * math.sin(math.radians(h - 350)), min(1, s * 1.05), v)
# ganancia extra por canal (planos de fondo mas oscuros que lo jugable)
GAIN = {169: .70, 170: .72, 177: .55, 124: .52, 147: .50, 123: .78, 134: 1.55, 138: .70, 125: .85, 126: 1.4, 133: 1.6, 135: 1.4, 137: .5, 67: .80, 69: 2.0, 51: .62, 52: .6, 53: .8, 59: .6, 61: .62}
def remap(c, sc, ch=None):
    if sc is None: return c
    p = SC[sc]; h, s, v = rgb2hsv(c); L = level(c)
    L2 = p['gain'] * GAIN.get(ch, 1) * L ** p['gam']
    r = ramp(L2); H, S, V = rgb2hsv(r)
    d = p['amp'] * math.sin(math.radians(h - p['ref'])) * min(1, s * 1.6) + p['off']
    H = min(252, max(200, H + d))        # nada verdoso: de azul hielo a violeta
    S *= .55 + .45 * min(1, s * 1.8)      # lo gris queda gris azulado
    return hsv2rgb(H, S, V)
def tint_shift(rgb, k=.13, lim=24):
    """color de trigger relativo a rojo -> giro de matiz pequeno dentro de la familia azul (v y s se conservan)."""
    h, s, v = rgb2hsv(rgb); h = (h + 180) % 360 - 180
    return hsv2rgb(max(-lim, min(lim, -h * k)), s, v)

def recolor(L):
    ch = L.chan; dyn = {}
    trig = [o for o in L.objs if o['1'] == '899']
    RAMP = {32, 33, 34, 40, 261, 262, 263, 267, 268, 129, 136, 137}
    base = {c: tuple(int(d.get(k, 255)) / 255 for k in '123') for c, d in ch.items()}
    # canales sin color base rojo: se cambia el propio canal
    for c, b in base.items():
        sc = scene_of(c)
        if c >= 1000 or sc is None or c in KEEP or c in PINK: continue
        if b != (1, 0, 0):
            n = remap(b, sc)
            for k, v in zip('123', n): ch[c][k] = str(int(round(v * 255)))
    def newhsv(c, hs):
        b = base.get(c, (1, 1, 1)); sc = scene_of(c)
        if b != (1, 0, 0): return hs
        col = apply_hsv(b, hs)
        if c in KEEP: return hsv_from_red(pinkify(col)) if rgb2hsv(col)[1] > .25 else hs
        if c in PINK: return hsv_from_red(pinkify(col))
        if sc is None: return hs
        return hsv_from_red(remap(col, sc, c))
    n = 0
    for o in L.objs:
        i = o['1']
        if i in ('899', '1006'): continue
        if i == '2903':
            for ck, hk, fl in (('21', '43', '41'), ('22', '44', '42')):
                c = int(f(o, ck))
                if c in base and base[c] == (1, 0, 0): o[hk] = newhsv(c, o.get(hk) if o.get(fl) == '1' else None) or '0a1a1a0a0'; o[fl] = '1'
            continue
        c = int(f(o, 21, 1004))
        if c in base and c < 1000 and base[c] == (1, 0, 0) and scene_of(c):
            hs = newhsv(c, o.get('43') if o.get('41') == '1' else None)
            if MIZ_G & set(groups(o)):
                q = apply_hsv((1, 0, 0), o.get('43')); hs = hsv_from_red(pinkify(q) if rgb2hsv(q)[1] > .2 else q)
            if hs: o['41'] = '1'; o['43'] = hs; n += 1
    # triggers de color
    for o in trig:
        c = int(f(o, 23)); col = tuple(f(o, k) / 255 for k in '789')
        if c == 22: continue
        if c == 21:                       # destellos: antes blancos, ahora azul electrico y mas cortos
            for k, v in zip('789', (52, 120, 255)): o[k] = str(v)
            continue
        if c in RAMP: continue
        if base.get(c) == (1, 0, 0): new = tint_shift(col)
        else: new = remap(col, scene_of(c))
        for k, v in zip('789', new): o[k] = str(int(round(v * 255)))
    # pulsos
    G = {}
    for o in L.objs:
        for g in groups(o): G.setdefault(g, []).append(o)
    for o in L.objs:
        if o['1'] != '1006' or o.get('48') == '1': continue
        col = tuple(f(o, k) / 255 for k in '789'); t = int(f(o, 51))
        if o.get('52') == '1':
            cs = [int(f(q, 21, 1004)) for q in G.get(t, []) if f(q, 21, 1004) < 1000]
            sc = scene_of(max(set(cs), key=cs.count)) if cs else None
            if sc: 
                h, s, v = rgb2hsv(remap(col, 's1')); new = hsv2rgb(h, max(.60, s * .8), max(v, .98))
            else: new = col
        else:
            h, s, v = rgb2hsv(col); new = hsv2rgb(0, max(.30, s * .8), v)
        for k, v in zip('789', new): o[k] = str(int(round(v * 255)))
    return n
