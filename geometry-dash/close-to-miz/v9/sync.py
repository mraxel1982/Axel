"""Sincronia extra: cada bombo empuja la camara y enciende bordes, plataformas, orbes y pinchos; redobles antes de cada golpe.
Todo va en grupos que se reactivan (spawn), asi un solo disparador por golpe mueve todo y el nivel pesa menos."""
from parts import *
from cam import C
class Macro:
    """grupo de disparadores reutilizable; fire(t) lo lanza en el tiempo t."""
    def __init__(s, L, T, x, name=None): s.L, s.T, s.x, s.n, s.g = L, T, x, 0, L.group(name)
    def add(s, i, **k):
        s.n += 1; o = s.T.raw(i, s.x + 3 * s.n, **k); o['57'], o['62'], o['87'] = str(s.g), '1', '1'; return o
    def pulse(s, tgt, rgb, fi=0, ho=.03, fo=.3, grp=False):
        r, g, b = [int(round(max(0, min(1, v)) * 255)) for v in rgb]; q = dict(k51=tgt, k45=fi, k46=ho, k47=fo, k7=r, k8=g, k9=b)
        if grp: q['k52'] = 1
        return s.add(1006, **q)
    def zoom(s, z, dur, ease): return s.add(1913, k371=z, k10=dur, k30=ease, k85=2)
    def scale(s, g, c, k, dur, ease, div=False):
        q = dict(k51=g, k71=c, k150=k, k151=k, k10=dur, k30=ease, k85=2)
        if div: q.update(k153=1, k154=1)
        return s.add(2067, **q)
    def alpha(s, g, a, dur=0): return s.add(1007, k51=g, k35=a, k10=dur)
    def after(s, d):
        m = Macro(s.L, s.T, s.x + 40); s.add(1268, k51=m.g, k63=d); return m
    def fire(s, t): return s.T.at(1268, t, k51=s.g)
def zm(t): return C[min(len(C) - 1, max(0, int(round(t * 60))))][4]
def base_zoom(b):
    """zoom fijo de la v8 alrededor del golpe b (None si la camara ya se esta moviendo)."""
    v = [zm(b * BEAT + d) for d in (-.1, -.05, 0, .05, .1, .2, .3, .4, .45)]
    return round(v[2], 2) if max(v) - min(v) < .004 else None
SKY = (.42, .70, 1)
class Edge:
    """luces de los bordes de la pantalla (pegadas a la camara, encima de la vineta). Un par por zoom: asi quedan siempre justo en el borde y nunca flotando dentro."""
    def __init__(s, L): s.L, s.d, s.use, s.g = L, {}, {}, {}
    def key(s, b): z = zm(b * BEAT + .05); return 100 if z >= .965 else int(round(z * 20)) * 5
    def pair(s, k):
        if k not in s.d:
            z = k / 100; s.g[k] = s.L.group(f'edg{k}'); s.use[k] = []; s.d[k] = [s.L.channel((0, 0, 0), True, 1, n + ('' if k == 100 else str(k))) for n in ('edL', 'edR')]
            for sg, c in zip((-1, 1), s.d[k]):
                for rx, ry in ((165, 330), (70, 250)):
                    s.L.new.append({'1': '1888', '2': num(77 + sg * 338 / z), '3': '60', '128': num(rx / z / 30), '129': num(ry / z / 30), '21': str(c), '24': '7', '25': '10', '57': f'22.{s.g[k]}', '64': '1', '67': '1', '96': '1', '121': '1', '116': '1', '20': '2'})
        return s.d[k]
    def mark(s, k, b, d=.7): s.pair(k); s.use[k].append((b * BEAT, d))
    def at(s, b, d=.7): k = s.key(b); s.mark(k, b, d); return s.pair(k)
    def finish(s, T):
        """cada par solo existe mientras parpadea: apagado no gasta pantalla."""
        for k, v in s.use.items():
            T.raw(1049, 6 + k / 50, k51=s.g[k], k56=0); v.sort(); runs = []
            for t, d in v:
                if runs and t - runs[-1][1] < 2.5: runs[-1][1] = max(runs[-1][1], t + d)
                else: runs.append([t, t + d])
            for a, b in runs: T.toggle(max(.05, a - .06), s.g[k], True); T.toggle(b, s.g[k], False)
W1, W2, W3 = (1, .16, .16), (1, .26, .26), (1, .36, .36)
#        golpes      empuje bombo/palmada  borde  color palmada   canales de juego (color)
SECT = {
 's1': (16, 30, .011, .007, .30, AZURE, [(28, W1), (33, W1), (34, W1)]),
 's2': (32, 62, .017, .011, .55, SKY, []),
 's3': (64, 94, .017, .011, .80, SKY, [(68, W2), (66, W2)]),
 's4': (96, 126, 0, 0, .75, VIO, []),
 's5': (128, 155, .015, .010, .85, SKY, [(112, W2)]),
 's6': (160, 189, .008, 0, .26, AZURE, [(120, W1), (123, W2)]),
 's7': (192, 221, 0, 0, .24, AZURE, [(159, W1)]),
 's8': (224, 239, .020, .013, .90, (.55, .20, .95), []),
 's9': (240, 253, .015, .010, .75, VIO, [(174, W2)]),
 's10': (257, 262, .012, .008, .40, AZURE, []),
 'r1': (264, 268, .015, .010, .60, SKY, []), 'r2': (268, 272, .015, .010, .75, SKY, [(204, W1), (206, W1)]), 'r3': (272, 276, .015, .010, .75, VIO, [(231, W2)]),
 'r4': (276, 280, .015, .010, .60, AZURE, [(241, W2)]), 'r5': (280, 286, .015, .010, .85, SKY, [(247, W2)]),
 's11': (294, 317, .009, .006, .34, AZURE, [(257, W1)])}
def spike_light(L):
    """aviso de peligro: cada pincho lleva halo, filo derecho y punta encendida, pegados a su dibujo."""
    pe, pn = L.names['pel'], L.names['pel_n']; n = 0
    S = [o for o in L.objs if o['1'] == '8' and abs(f(o, 128, f(o, 32, 1))) < 1.5]; T3 = [o for o in L.objs if o['1'] == '693' and o.get('24') == '3']
    for s in S:
        x, y, up = f(s, 2), f(s, 3), -1 if round(f(s, 6)) % 360 == 180 else 1
        v = sorted([o for o in T3 if int(f(o, 21)) in (47, 173, 193) and o.get('25') in ('2', '3') and abs(f(o, 2) - x) < 17 and abs(f(o, 3) - y) < 3 and max(f(o, 128), f(o, 129)) > .8], key=lambda o: f(o, 2))
        if len(v) != 2: continue
        n += 1; a, b = v; ap = f(a, 2) + min(f(a, 128), f(a, 129)) * 15; rb = f(b, 2) + min(f(b, 128), f(b, 129)) * 15; h = max(f(a, 128), f(a, 129)) * 15; yc = f(a, 3)
        la = Lay(L, (0, 0), groups(a), zl=3, zo=0, ch=pe); la.glow(x, yc - up * 2, 31, 31, dim(ICE, .62)); la.glow(ap, yc + up * h, 11, 11, dim(ICE, .95))
        Lay(L, (0, 0), groups(a), zl=3, zo=5, ch=pn).line(ap, yc + up * h, rb, yc - up * h, 1.1, (.70, .88, 1))
    K = {}
    for o in T3:
        if int(f(o, 21)) == 123 and o.get('25') == '5': K.setdefault(o['57'], []).append(o)
    for g, v in K.items():
        if len(v) != 2: continue
        n += 1; x, y = sum(f(o, 2) for o in v) / 2, sum(f(o, 3) for o in v) / 2; la = Lay(L, (0, 0), [int(q) for q in g.split('.')], zl=3, zo=0, ch=pe); la.glow(x, y, 30, 30, dim(ICE, .70)); la.glow(x, y, 12, 12, dim(ICE, .9))
    assert n == 45, n
def build(L, T):
    L.channel((.55, 0, 0), True, 1, 'pel'); L.channel((1, 0, 0), False, 1, 'pel_n'); pe = L.names['pel']; spike_light(L)
    # --- luces de los bordes de la pantalla (pegadas a la camara, encima de la vineta)
    E = L.edge = Edge(L); E.pair(100)
    # --- centro del vinilo de la avenida
    vc = L.group('s2vinc'); L.new.append({'1': '211', '2': '4945.508', '3': '373.299', '128': '.1', '129': '.1', '24': '-5', '57': f'{vc}.795.794', '135': '1', '64': '1', '67': '1', '96': '1', '121': '1', '116': '1', '20': '2'})
    M = {}
    for name, (a, z, zk, zc, ed, cc, chans) in SECT.items():
        x0 = L.xb(a) + 20
        for b in range(a, z):
            if name == 's7' and (b - a) % 2: continue            # tramo tranquilo: respira cada dos tiempos
            odd = (b - a) % 2; amp = zc if odd else zk; bz = base_zoom(b) if amp else None; ek = E.key(b); key = (name, odd, bz, ek)
            if key not in M:
                m = M[key] = Macro(L, T, x0 + 60 * len([k for k in M if k[0] == name]))
                k = ed * (.62 if odd else 1); col = dim(cc if odd else AZURE, k)
                for c in E.pair(ek): m.pulse(c, col, 0, .03, .30)
                m.pulse(23, W3, 0, .03, .26)
                if name in ('s2', 's6', 's8', 'r1'): m.pulse(pe, W3, 0, .04, .34)
                for c, rgb in chans: m.pulse(L.names[c] if isinstance(c, str) else c, rgb, 0, .03, .75 if name == 's7' else .28)
                if name == 's2' and not odd: m.scale(795, vc, 1.045, .04, 3); m.after(.05).scale(795, vc, 1.045, .30, 15, div=True)
                if bz: m.zoom(num(round(bz * (1 + amp), 4)), .05, 3); m.after(.06).zoom(num(bz), .32, 15)
            M[key].fire(b * BEAT); E.mark(ek, b)
            if ed >= .7 and b + .5 < z: T.pulse((b + .5) * BEAT, E.at(b + .5)[(b + odd) % 2], dim(BLUE, ed * .62), 0, .02, .18)
    # --- redoble de luces en los dos ultimos tiempos antes de cada explosion
    seq = [(0, .30), (.5, .36), (.75, .42), (1, .5), (1.25, .58), (1.5, .68), (1.75, .84)]; RR = {}
    for b in (32, 64, 96, 128, 160, 192, 224, 240, 256, 264, 288):
        ks = tuple(E.key(b - 2 + d) for d, _ in seq)
        if ks not in RR:
            R = RR[ks] = Macro(L, T, L.xb(28) + 70 * len(RR))
            for i, (d, k) in enumerate(seq):
                m = R if d == 0 else R.after(d * BEAT); ED = E.pair(ks[i]); m.pulse(ED[i % 2], dim(mix(AZURE, ICE, k * .5), k), 0, .02, .16)
                if d >= 1: m.pulse(ED[1 - i % 2], dim(AZURE, k * .6), 0, .02, .12)
        RR[ks].fire((b - 2) * BEAT + .01)
        for kk, (d, _) in zip(ks, seq): E.mark(kk, b - 2 + d)
    # --- toque corto de aberracion en palmadas elegidas (solo en detalle alto)
    X = Macro(L, T, L.xb(66)); X.add(2910, k180=1.4, k188=1, k189=.7, k190=1, k103=1, k10=.02); X.after(.04).add(2910, k180=0, k188=1, k189=0, k190=1, k103=1, k10=.28)
    for b in (67, 71, 75, 83, 87, 91, 135, 139, 143, 147, 151, 226, 230, 234, 238, 243, 247, 251, 266, 270, 274, 278): X.fire(b * BEAT)
def patch(L): pass
