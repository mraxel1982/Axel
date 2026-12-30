"""e17.py: motor de la version 17. Cada lugar del nivel es una escena 3D (b3/, hecha en Blender) rendida por capas de profundidad; cada capa se convierte en piezas del juego (ajusta17.py)
y aqui se pone en el nivel: sigue a la camara segun su distancia (un solo Move pegado al jugador). Lo que se mueve por su cuenta se dibuja con Tinta y se anima con triggers."""
import sys, os, math, random, json
AQ = os.path.dirname(os.path.abspath(__file__)); V15 = os.environ.get('V15', os.path.dirname(os.path.abspath(__file__)) + '/..'); sys.path[:0] = [AQ, V15 + '/v15', V15 + '/v11']
from calle import *
from placa import enc3, cajas, OBJ
import numpy as np
import prim; prim.hsv_from_red = enc3                                                # el canal rojo esta a la mitad: enc3 lo compensa y el color sale tal cual
MEDIO = 356.                                                                   # medio ancho de pantalla con zoom 1 en un celular 20:9
class Nivel(Level):
    """el nivel 15.2 recortado a la calle y la cinematica (base/corta.py). Los numeros de grupo y canal nuevos son los que ese recorte no usa."""
    def __init__(s, corte):
        super().__init__(corte); J = json.load(open(corte[:-4] + '.json')); ug, uc = set(J['grupos']), set(J['canales']); s._lg = iter([g for g in range(60, 10000) if g not in ug]); s._lc = iter([c for c in range(30, 1000) if c not in uc]); s.ng = s.nc = 0; s.autor = None; s.res = [RES[i] for i in range(len(s.seg))]; s.portales = []
    def ritmos(s, cambios):
        """mete velocidades nuevas entre dos portales de la base: [(t, velocidad)] en orden. El ultimo tiene que dejar todo como estaba (misma distancia total)."""
        from core import SPD
        W = {200: 35, 201: 33, 202: 51, 203: 65, 1334: 69}; base = next(o for o in s.objs if o['1'] == '202'); fin = s.x(cambios[-1][0] + 20)
        for t, v in cambios:
            i = max(j for j, q in enumerate(s.seg) if q[1] - s.res[j] <= t + 1e-6); x0, t0, v0 = s.seg[i]; x = x0 + (t + s.res[i] - t0) * v0; idp = min(W, key=lambda q: abs(SPD[q] - v)); s.seg.insert(i + 1, (x, t + s.res[i], SPD[idp])); s.res.insert(i + 1, s.res[i]); o = dict(base); o.update({'1': str(idp), '2': num(round(x + 15 + W[idp] / 2, 2)), '3': '400', '135': '1'}); o.pop('57', None); s.new.append(o); s.portales.append((x, v))
        i = next(j for j, q in enumerate(s.seg) if q[0] > s.seg[0][0] and j > 1 and q[0] == 22494.93); x0, t0, v0 = s.seg[i - 1]; print('ritmos: el siguiente portal cae a %.2f ms de donde iba' % (1000 * ((t0 + (s.seg[i][0] - x0) / v0) - s.res[i - 1] - (s.seg[i][1] - s.res[i - 1])))); return s
    def x(s, t):
        for i in range(len(s.seg) - 1, -1, -1):
            x0, t0, v = s.seg[i]; xx = x0 + (t + s.res[i] - t0) * v
            if xx >= x0 - 1e-6 or i == 0: return xx
    def t(s, x):
        for i in range(len(s.seg) - 1, -1, -1):
            x0, t0, v = s.seg[i]
            if x >= x0 or i == 0: return t0 + (x - x0) / v - s.res[i]
    def group(s, name=None): s.ng += 1; return next(s._lg)
    def channel(s, rgb=(1, 0, 0), blend=False, op=1.0, name=None): s._ch = next(s._lc); s.nc += 1; return Level.channel(s, rgb, blend, op, name)
class Camara:
    """la camara va con el jugador (grupo 21) y aqui se le dice su altura y su zoom en valores absolutos. Los planos de cada lugar suben con ella lo que les toca."""
    def __init__(s, L, T, y0, z0): s.L, s.T, s.H, s.Z = L, T, [(0., y0, 0., 0, 2)], [(0., z0, 0.)]; T.zoom(.03, z0, 0)
    def y(s, t, y, dur=0, e=0, r=2): s.H.append((t, y, dur, e, r))
    def z(s, t, z, dur=0, e=0, r=2): s.Z.append((t, z, dur)); s.T.zoom(t, z, dur, e, r)
    def de_base(s, ys=(), zs=()):
        """lo que la calle y la cinematica ya mueven por su cuenta: solo se apunta, sin triggers."""
        s.H += [(t, y, 0, 'base', 0) for t, y in ys]; s.Z += list(zs)
    def zoom(s, t):
        """el zoom mas abierto que hay en t (para saber que se ve)."""
        v = s.Z[0][1]
        for a, z, d in s.Z:
            if t >= a + d: v = z
            elif t > a: v = min(v, z)
        return v
    def fin(s, planos):
        s.H.sort(); y = s.H[0][1]
        for t, h, dur, e, r in s.H[1:]:
            d = h - y; y = h
            if abs(d) < .01 or e == 'base': continue
            s.T.move(t, 21, 0, d, dur, e, r)
            for p in planos:
                if p.ta + .001 < t < p.tb and abs(p.ky) > 1e-3: s.T.move(t, p.g, 0, d * p.ky, dur, e, r)
_P = {}
def absoluto(lu, zl, z):
    """plano que no se mueve (q = 1) en coordenadas del nivel."""
    p = Plano(lu, 1., zl, z); p.x0 = p.y0 = p.cm = 0.; p.la = Lay(lu.L, (0, 0), p.gr, zl=zl, ch=lu.ch); return p
def piezas(n):
    if n not in _P: z = np.load(AQ + f'/pz/{n}.npz'); _P[n] = z['P'].astype(np.float64), z['N'].astype(int), json.loads(str(z['M']))
    return _P[n]
class Lugar:
    """un sitio del nivel entre t0 y t1. cy: altura del centro de la camara."""
    def __init__(s, sh, cam, nom, t0, t1, seed=7):
        L, T = sh.L, sh.T; s.sh, s.L, s.T, s.cam, s.nom, s.t0, s.t1, s.rnd = sh, L, T, cam, nom, t0, t1, random.Random(seed); s.dx = 75.7; s.m = L.group(); s.planos = []; s.ch = L.channel(red(1)); s.cy = next(h for a, h, *_ in reversed(sorted(cam.H)) if a <= t0 + .02); s.vent = None; s.cuenta = []; s.n0 = len(L.new)
        if t0 > .05: T.toggle(.05, s.m, False); T.toggle(t0, s.m, True)
        T.toggle(t1, s.m, False)
    def cx(s, t): return s.L.x(t) + s.dx
    def ve(s, v): return veladura(s.sh, v)
    def suma(s, v):
        """canal de luz que se suma (halos y reflejos), con opacidad v."""
        M_ = s.sh.__dict__.setdefault('_sum', {}); o = min((.12, .25, .4, .6, .8, 1.), key=lambda q: abs(q - v))
        if o not in M_: M_[o] = s.L.channel(red(1), True, o)
        return M_[o]
    def punto(s, k, x, y, *gr): c = s.L.group(); o = k.la.put(GLOWS, x, y, .05, .05, (0, 0, 0), gr=k.gr + [g for g in gr if g] + [c]); o['135'] = '1'; return c
RECICLA = True; RECICLADAS = []
class Plano:
    """capa a distancia fija. q = D/d: cuanto se mueve respecto al suelo del jugador (0 = en el infinito, 1 = donde el jugador). La imagen esta centrada en la camara a mitad del lugar (o en tm)."""
    def __init__(s, lu, q, zl, z=0, ta=None, tb=None, tm=None, ky=None, dy=0., gr=()):
        L, T = lu.L, lu.T; s.reuso = {}; s.lu, s.zl, s.z, s.k = lu, zl, z, round(1 - q, 2); s.q = q = round(1 - s.k, 2); s.fijo = q == 1.; s.ta, s.tb = max(lu.t0, ta if ta is not None else -9), min(lu.t1, tb if tb is not None else 1e9); s.tm = tm if tm is not None else (lu.t0 + lu.t1) / 2; s.ky = s.k if ky is None else ky; s.gr = [lu.m]; s.g = None
        if abs(s.k) > 1e-6 or abs(s.ky) > 1e-6: s.g = L.group(); s.gr.append(s.g)
        if abs(s.k) > 1e-6: T.lleva(s.ta - .012, s.g, s.k, round(s.tb - s.ta + .05, 3))
        s.gr += list(gr); a, m = lu.cx(s.ta - .012), lu.cx(s.tm); s.x0 = a - (a - m) * q; s.cm = m; h = [v for v in sorted(lu.cam.H) if v[0] <= s.ta + .001][-1][1]; s.y0 = h + dy - (0 if ky is None else 0); s.la = Lay(L, (s.x0, s.y0), s.gr, zl=zl, ch=lu.ch); lu.planos.append(s)
    def pant(s, x, t): """x de la imagen -> x en pantalla en t."""; return x - (s.lu.cx(t) - s.cm) * s.q
    def visto(s, a, b, mg=14):
        """entre que tiempos se ve el tramo a..b de la imagen."""
        T_ = np.arange(s.ta, s.tb + .02, .02); C = np.array([s.lu.cx(t) for t in T_]); Z = np.array([MEDIO / s.lu.cam.zoom(t) for t in T_]) + mg; u, v = a - (C - s.cm) * s.q, b - (C - s.cm) * s.q; w = np.flatnonzero((v > -Z) & (u < Z)); return (None, None) if not len(w) else (T_[w[0]], T_[w[-1]])
    def trozo(s, a, b, forma=False):
        """grupo que solo esta prendido mientras el tramo se ve. 0: siempre se ve; None: nunca."""
        if s.fijo: return 0                                                       # lo que no se mueve ya lo esconde el juego cuando sale de pantalla
        A, B = s.visto(a, b)
        if A is None: return None
        g = 0; p = BEAT / 2; T = s.lu.T; ini = A > s.ta + .4; fin = B < s.tb - .4
        if ini or fin:
            g = s.lu.L.group()
            if ini: T.toggle(.05, g, False); T.toggle(max(s.ta + .02, math.floor((A - .05) / p) * p), g, True)
            if fin: T.toggle(math.ceil((B + .05) / p) * p, g, False)
        return g
    def recicla(s, llave, a, b, x, y, mg=.16):
        """si un pedazo identico ya salio de pantalla, no se copia: ese mismo salta a su lugar nuevo mientras nadie lo ve."""
        A, B = s.visto(a, b); T = s.lu.T; p = BEAT / 2; fin = B is not None and B < s.tb - .4
        if A is None: return False
        for r in s.reuso.get(llave, ()):
            if r['B'] is None: continue
            t0, t1 = r['B'] + mg, A - mg
            if not s.fijo:
                if not r['gt']: continue
                t0, t1 = max(t0, math.ceil((r['B'] + .05) / p) * p + .02), min(t1, math.floor((A - .05) / p) * p - .02)
            if t1 <= t0: continue
            if not r['g']:
                r['g'] = s.lu.L.group()
                for o in r['o']:
                    q = o.get('57', ''); q = q.split('.') if q else []; assert len(q) < 10; o['57'] = '.'.join(q + [str(r['g'])])
            T.move((t0 + t1) / 2, r['g'], round(x - r['x'], 3), round(y - r['y'], 3), 0)
            if r['gt']:
                T.toggle(max(s.ta + .02, math.floor((A - .05) / p) * p), r['gt'], True)
                if fin: T.toggle(math.ceil((B + .05) / p) * p, r['gt'], False)
            r.update(B=B, x=x, y=y); RECICLADAS.append((llave[0], len(r['o']))); return True
        return False
    def tinta(s, z=None, gr=None, tramo=None, zl=None):
        g = s.trozo(*tramo) if tramo else 0; la = s.la if zl is None else s.la.sub(zl=zl); k = Tinta(la, s.z if z is None else z); k.gr = ([g] if g else []) + list(gr or []); k.vive = g is not None; return k
    def imagen(s, n, x=0., y=0., z=None, ancho=230, poco=.40, gr=None, vivo=None, tono=None, ch=None, e=1., espejo=False, sel=None, hdt=False, zl=None, sale=None):
        """las piezas de la capa n, con el centro de la imagen en (x, y). ancho: de que tamano son los trozos que se prenden y se apagan (0: entera). poco: parte que se quita con Poco detalle. vivo(c, p) -> grupo o canal."""
        P, N, M = piezas(n); E = M['px'] / e; W, H = M['w'], M['h']; lu = s.lu; sg = -1 if espejo else 1; X = lambda q: x + sg * (q - W / 2) / E; Y = lambda v: y - (v - H / 2) / E; z0 = s.z if z is None else z; la = s.la if zl is None else s.la.sub(zl=zl)
        a, b, c_ = cajas(P); a, b = (X(a), X(b)) if sg > 0 else (X(b), X(a)); c_ = X(c_); ok = np.ones(len(P), bool) if sel is None else sel(P); o_ = np.argsort(P[:, 12]); hd = np.zeros(len(P), bool); hd[o_[:int(len(o_) * poco)]] = True; hd |= hdt; n_ = 0; lo, hi = a[ok].min(), b[ok].max(); A0, B0 = s.visto(lo, hi)
        if A0 is None and not s.fijo: print('   ', n, 'no se ve'); return 0
        TO = [tono(tuple(p[7:10]), p) if tono and ok[j] else tuple(p[7:10]) for j, p in enumerate(P)]; llave = None if vivo or A0 is None or not RECICLA else (n, z0, e, sg, round(poco, 2), bool(hdt) if isinstance(hdt, bool) else hdt.tobytes(), zl or s.zl, tuple(gr or ()), str(ch), ok.tobytes(), hash(tuple(TO)) if tono else 0)
        m = 1 if not ancho or (hi - lo) < ancho * 1.5 else int(math.ceil((hi - lo) / ancho))
        for i in range(m):
            w = ok & (c_ >= lo + (hi - lo) * i / m - (1 if i == 0 else 0)) & (c_ < lo + (hi - lo) * (i + 1) / m + (1 if i == m - 1 else 0))
            if not w.any(): continue
            if llave is not None and s.recicla(llave + (m, i), a[w].min(), b[w].max(), x, y): n_ += 0; continue
            g = s.trozo(a[w].min(), b[w].max()); nue = []
            if g is None: continue
            G = ([g] if g else []) + list(gr or [])
            for j in np.flatnonzero(w):
                p = P[j]; t = int(p[0]); c = TO[j]; al = p[10]; kw = dict(zo=int(z0 + N[j]), gr=list(G))
                if ch is not None: kw['ch'] = ch
                if vivo:
                    v = vivo(c, p, X, Y)
                    if v: (kw['gr'].extend(v[1]) if v[0] == 'g' else kw.__setitem__('ch', v[1]))
                if hd[j]: kw['hd'] = True
                if t == 1:
                    Q = [(X(p[k]), Y(p[k + 1])) for k in (1, 3, 5)]; L_ = [math.dist(Q[(k + 1) % 3], Q[(k + 2) % 3]) for k in range(3)]; q = max(range(3), key=lambda k: L_[k]); A, B, D = Q[(q + 2) % 3], Q[q], Q[(q + 1) % 3]; ax, ay, bx, by = B[0] - A[0], B[1] - A[1], D[0] - B[0], D[1] - B[1]
                    if abs(ax * by - ay * bx) < .02: continue
                    o = la.aff(TRI, (A[0] + D[0]) / 2, (A[1] + D[1]) / 2, ax, ay, bx, by, None, **kw)
                else: i_, r = OBJ[t]; o = la.put(i_, X(p[1]), Y(p[2]), max(.011, p[3] / E / r), max(.011, p[4] / E / r), None, rot=round(sg * math.degrees(p[5]), 1), **kw)
                if o is None: continue
                o['41'] = '1'; o['43'] = enc3(c); n_ += 1; nue.append(o)
            if llave is not None and nue: s.reuso.setdefault(llave + (m, i), []).append(dict(o=nue, g=0, gt=g, B=s.visto(a[w].min(), b[w].max())[1], x=x, y=y))
        lu.cuenta.append((n, n_, m, zl or s.zl, z0, z0 + int(N.max()))); return n_
class Vent:
    """ventanas y luces que se prenden y se apagan solas."""
    def __init__(s, lu, n=5, seed=3, cada=1.9):
        L, T = lu.L, lu.T; s.g = [L.group() for _ in range(n)]; r = random.Random(seed); s.r = r; t = lu.t0 + .4; est = [True] * n
        while t < lu.t1 - .3: i = r.randrange(n); est[i] = not est[i]; T.alpha(t, s.g[i], 1 if est[i] else .12, .12); t += cada * r.uniform(.5, 1.2)
    def __call__(s, parte=.3, vmin=.45):
        def fn(c, p, X, Y):
            h, q, v = colorsys.rgb_to_hsv(*[max(0, min(1, float(u))) for u in c]); return ('g', [s.g[s.r.randrange(len(s.g))]]) if v > vmin and p[0] != 3 and p[3] * p[4] < 90 and s.r.random() < parte else None
        return fn
def cierra(sh, cam, lugares):
    """al final: la altura de la camara en todos los planos y la cuenta de cada lugar."""
    cam.fin([p for l in lugares for p in l.planos])
