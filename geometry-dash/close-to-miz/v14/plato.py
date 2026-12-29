"""El plato de la cinematica: un solo escenario en metros (la recta de salida, de noche) que se filma desde varias camaras.
Cada cosa se dibuja a su distancia real z. Al mover la camara (x, altura) el plano z se corre f * d / z, lo pintado en el suelo se estira en vertical y los muros giran hacia el
punto de fuga: es la perspectiva exacta con unos cuantos triggers, y el mismo decorado sirve para muchas tomas sin repetir ni un objeto.
El origen (0, 0) de los dibujos es el punto de fuga; el suelo de la distancia z esta en y = -f * H / z."""
from cine import *
import calle as ca, calle_vida as cv, calle_suelo as cs, calle_lejos as cl
from calle import Tinta, sc, FAR, FAC, FRI, NEO, NEB, rot_, mov_, esc_, alf_, ver_, texto, ancho, muro
from noche import tq
import numpy as np
class Vida:
    """lo que se mueve solo (viento, neones, gente, agua): bucles que corren solo mientras se ve el decorado. Tiene lo mismo que la calle, asi sirven sus arboles, faroles y letreros."""
    def __init__(s, sh, runs, lz=None):
        L = sh.L; s.sh, s.L, s.T, s.runs, s.lz = sh, L, sh.T, runs, lz or Noche(L); s.v1, s.v2, s.v3 = (L.channel(red(1)) for _ in range(3)); s.rizos, s.fl, s.vent = ([L.group() for _ in range(n)] for n in (3, 3, 5)); s.gente = [L.group() for _ in range(2)]; s.bal, s.copas, s.rnd = L.group(), [], random.Random(12); s.run, s.ms = L.group(), []
    def ve(s, v): return veladura(s.sh, v)
    def luz(s, k, x, y, rx, ry, c, v=.42, **q): return k.glow(x, y, rx, ry, c, ch=s.ve(v), **q)
    def punto(s, k, x, y, *gr): c = s.L.group(); o = k.la.put(GLOWS, x, y, .05, .05, (0, 0, 0), gr=k.gr + [g for g in gr if g] + [c]); o['135'] = '1'; return c
    def comp(s, nom, n=1, ch=None):
        """grupos (o canales) con nombre: los usan todos los decorados que comparten esta vida, asi un solo bucle mueve las cosas de los dos."""
        q = s.__dict__.setdefault('_comp', {})
        if nom not in q: q[nom] = [s.L.group() if ch is None else s.L.channel(red(ch)) for _ in range(n)]
        return q[nom]
    def una(s, nom):
        """True solo la primera vez que se pide ese nombre."""
        q = s.__dict__.setdefault('_una', set()); r = nom not in q; q.add(nom); return r
    def bucle(s, per, acts, t0=None, t1=None):
        """acts: [(retardo, id, {claves})]. Cada vuelta termina donde empezo. Todos los bucles del decorado se encienden y se apagan juntos (ver arranca)."""
        hace = lambda m: [s.sh.spawned(m, i, dly=round(d, 3), **kv) for d, i, kv in acts]
        if t0 is not None: return s.sh.loop(t0 + .01, t1, hace, per)
        m = s.L.group(); hace(m); o = s.sh.spawned(m, 1268, k51=m, k63=per); o['57'] += f'.{s.run}'; s.sh.loops.append(m); s.ms.append(m); return m
    def arranca(s):
        """un solo grupo apaga la vuelta de todos los bucles (cada uno acaba la que lleva, asi nada se queda a medio camino) y una sola macro los vuelve a encender en cada ventana."""
        ini = s.L.group(); [s.sh.spawned(ini, 1268, k51=m) for m in s.ms]
        for i, (a, b) in enumerate(s.runs): (s.T.toggle(a - .10, s.run, True) if i else None); s.sh.fire(a + .01, ini); s.T.toggle(b - .02, s.run, False)
class Capa(Lay):
    """capa que recuerda de que pieza es cada objeto; el orden de pintado se decide al final (de lejos a cerca, sin mezclar piezas)."""
    def sub(s, **k):
        q = Capa.__new__(Capa); q.__dict__.update(s.__dict__)
        for a, v in k.items(): (q.__setattr__('gr', s.gr + (v if isinstance(v, list) else [v])) if a == 'add' else setattr(q, a, v))
        return q
    def put(s, *a, **k):
        o = Lay.put(s, *a, **k)
        if o is not None:
            if not s.pl.dentro: s.pl.forma += 1
            s.pl.obs.append((o, s.pid)); s.pl.de[id(o)] = s.pl.forma
        return o
REDONDAS = {'1888', '1886', '1887', '3621'}                                      # brillos y discos: su distancia es la de su centro
def esquinas(o):
    """las cuatro esquinas de una pieza (o de la caja de un triangulo)."""
    a, b, x, y = f(o, 128, 1) * 15, f(o, 129, 1) * 15, f(o, 2), f(o, 3); rx, ry = (math.radians(v) for v in ((f(o, 131), f(o, 132)) if '131' in o else (f(o, 6), f(o, 6)))); return [(x + a * u * math.cos(ry) + b * v * math.sin(rx), y - a * u * math.sin(ry) + b * v * math.cos(rx)) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
def deforma(o, x0, y0, G, dx, dy):
    """pone la pieza o como se ve tras la deformacion G alrededor de (x0, y0), y la corre (dx, dy)."""
    a, b = f(o, 128, 1), f(o, 129, 1); rx, ry = (math.radians(v) for v in ((f(o, 131), f(o, 132)) if '131' in o else (f(o, 6), f(o, 6)))); B = G @ np.array([[a * math.cos(ry), b * math.sin(rx)], [-a * math.sin(ry), b * math.cos(rx)]]); x, y = G @ (f(o, 2) - x0, f(o, 3) - y0); o['2'], o['3'] = num(x0 + x + dx), num(y0 + y + dy)
    o['128'], o['129'] = (f'{max(.0101, math.hypot(*B[:, i])):.4f}' for i in (0, 1)); ry, rx = math.degrees(math.atan2(-B[1, 0], B[0, 0])) % 360, math.degrees(math.atan2(B[0, 1], B[1, 1])) % 360; [o.pop(k, None) for k in ('6', '131', '132')]
    if abs((rx - ry + 180) % 360 - 180) < .02: (o.__setitem__('6', num(round(rx, 2))) if round(rx, 2) % 360 else None)
    else: o['131'], o['132'] = num(round(rx, 2)), num(round(ry, 2))
class Plato:
    ZS = (1.3, 1.55, 1.85, 2.2, 2.6, 3.1, 3.7, 4.4, 5.2, 6.2, 7.4, 8.8, 10.5, 12.5, 14.9, 17.7, 21, 25, 30, 36, 48, 70, 110, 300)
    def __init__(s, sh, t0, vp=(0, -77), zl=-5, f=330, H=1.5, seed=7, runs=(), vida=None, lugar=None):
        """lugar: donde queda para siempre el punto de fuga (escenario quieto: la que salta es la camara). Sin lugar, el escenario va pegado a la camara."""
        L = sh.L; s.sh, s.L, s.T, s.f, s.H, s.zl, s.lugar, s.usa = sh, L, sh.T, f, H, zl, lugar, {}; s.g = None if lugar else L.group(); _, cx, cy, _, _ = L.cam(t0 - antes(t0)); s.pos = list(lugar) if lugar else [cx + vp[0], cy + vp[1]]; s.base = Capa(L, tuple(s.pos), [s.g] if s.g else [], zl=zl, ch=L.channel(red(1))); s.base.pl, s.base.pid = s, 0
        s.obs, s.piezas, s.D, s.S, s.W, s.R, s.sub_, s.mov = [], [], {}, {}, {}, {}, {}, {}; s.turno = {}; s.v = vida or Vida(sh, list(runs)); s.lz, s.rnd, s.fin, s.fo, s.off, s.n, s.puros, s.fuera, s.K = s.v.lz, random.Random(seed), None, None, None, 0, set(), set(), []; s.sue, s.sueg, s.hs, s.gro, s.extra, s.de, s.forma, s.dentro, s.planeadas = L.group(), L.group(), H, H, [], {}, 0, 0, {}; s.cam = [L.group(), 0.0, H, 0.0, []]; s.base.sub(gr=[s.cam[0]]).put(GLOWS, 0, 0, .05, .05, (0, 0, 0))['135'] = '1'; q = s.tinta(); s.vp = s.v.punto(q, 0, 0); s.k = q
    # ---- donde cae cada cosa
    def P(s, x, y, z): return s.f * x / z, s.f * (y - s.H) / z
    def u(s, z): return s.f / z
    def prof(s, z, exacto=False, de=None):
        """grupo del plano a z metros. de: la parte a la que pertenece; cada parte tiene sus propios planos, asi los de una parte escondida no se mueven."""
        z = z if exacto else min(s.ZS, key=lambda q: abs(math.log(q / z)))
        if de and de != 'recta': z *= 1 + 1e-7 * (1 + list(s.sub_).index(de))
        if z not in s.D: s.D[z] = [s.L.group(), 0.0, 0.0]
        return s.D[z][0]
    def tinta(s, z=None, banda=2, gr=(), exacto=False, orden=None):
        """pintor de una pieza nueva a z metros (None: el cielo). banda: 0 cielo y ciudad, 1 suelo, 2 lo de afuera de la pista, 3 muros, 4 lo que esta en la pista, 5 lo que pasa por delante."""
        pid = len(s.piezas); s.piezas.append((banda, -(orden or z or 1e9), pid)); la = s.base.sub(pid=pid); q = Tinta(la, 0); de = [n for n, v in s.sub_.items() if v[0] in list(gr) + s.extra]; de.sort(key='recta'.__eq__); q.gr = ([] if z is None else [s.prof(z, exacto, de[0] if de else None)]) + list(gr) + s.extra; [s.usa.setdefault(v[0], set()).add(de[0] if de else None) for D in (s.D, s.S, s.R, s.W) for v in D.values() if v[0] in q.gr]; return q
    def piso(s, z, orden=None, gr=()):
        """pintor de algo pintado en el suelo a z metros."""
        s.planeadas[len(s.piezas)] = z; return s.tinta(None, 1, [s.sue] + list(gr), orden=orden or 1000 + z)
    def pared(s, X, orden=None, gr=(), banda=3):
        """pintor de lo que esta en el plano x = X (un muro que corre hacia el fondo)."""
        X = min(s.W, key=lambda q: abs(q - X), default=X) if any(abs(q - X) < .3 for q in s.W) else X                                     # la malla va pegada a su muro
        if X not in s.W: s.W[X] = [s.L.group(), 0.0, s.H, np.eye(2)]
        return s.tinta(None, banda, [s.W[X][0]] + list(gr), orden=orden or 10)
    def raya(s, X, orden=6000, gr=()):
        """pintor de una raya del suelo que corre hacia el fondo en x = X."""
        if X not in s.R: s.R[X] = [s.L.group(), 0.0, s.H]
        return s.tinta(None, 1, [s.R[X][0]] + list(gr), orden=orden)
    def parte(s, n):
        """grupo con nombre que se puede esconder en algunas tomas."""
        if n not in s.sub_: s.sub_[n] = [s.L.group(), True]
        return s.sub_[n][0]
    def movil(s, n):
        """grupo con nombre que se puede correr entre toma y toma (la luna)."""
        if n not in s.mov: s.mov[n] = [s.L.group(), 0.0, 0.0]
        return s.mov[n][0]
    def versiones_(s):
        """desde donde se miran los muros. Lo chico de un muro no se estira (costaria en cada paso): se dibuja como se ve desde la camara de su toma. Las tomas con camaras parecidas comparten dibujo.
        Devuelve [(x, altura, parte)]; con mas de un dibujo, cada uno es una parte que solo sale en sus tomas."""
        T_ = sorted(((min(q[1] for q in K) + max(q[1] for q in K)) / 2, i) for i, (_, _, K, _, _) in enumerate(s.K)) if s.lugar else []; R = []
        for x, i in T_:
            if R and x - R[-1][0] <= .8: R[-1][1].append(i)
            else: R.append((x, [i]))
        V = []
        for n, (_, I) in enumerate(R):
            c = [[q[j] for i in I for q in s.K[i][2]] for j in (1, 2)]; nom = f'muro{n}' if len(R) > 1 else None; V.append((*((min(v) + max(v)) / 2 for v in c), nom))
            if nom:
                s.parte(nom)
                for i in I: a, b, K, con, cor = s.K[i]; s.K[i] = (a, b, K, tuple(con) + (nom,), cor)
        return V or [(0, s.H, None)]
    def reparte_(s):
        """estirar o girar una pieza cuesta 240 veces por segundo; correrla, una vez por cuadro. Lo chico de los muros y del suelo se va entero con el plano de su distancia, y solo se estira
        de verdad lo que corre hacia el fondo (unas pocas piezas largas). Las piezas de una misma figura van siempre juntas."""
        x0, y0 = s.pos; W, F, F_ = {str(q[0]): X for X, q in s.W.items()}, {}, {}; sue = str(s.sue); s.largas = 0; VS = s.versiones_()
        for o, p in s.obs:
            g = o.get('57', '').split('.'); m = next((a for a in g if a in W), None)
            if m or sue in g: F.setdefault((s.de[id(o)], p, m), []).append((o, g))
        for (_, p, m), v in F.items():
            sola = len(v) == 1 and v[0][0]['1'] in REDONDAS; E = [(f(v[0][0], 2), f(v[0][0], 3))] if sola else [c for o, _ in v for c in esquinas(o)]
            if m:
                u = [(c[0] - x0) / W[m] for c in E]
                if min(u) <= 0 or max(u) / min(u) > 1.36: s.largas += len(v); continue
                zp = s.f / (max(u) * min(u)) ** .5; copias = [v] + [[(dict(o), g) for o, g in v] for _ in VS[1:]]
                for w, (xb, hb, nom) in zip(copias, VS):
                    nuevo = s.prof(zp, de=nom); z = min(s.ZS, key=lambda q: abs(math.log(q / zp))); G = np.array([[(W[m] - xb) / W[m], 0], [-(hb - s.H) / W[m], 1]]); s.usa.setdefault(nuevo, set()).add(nom)
                    for o, g in w:
                        if w is not v: s.obs.append((o, p)); s.L.new.append(o)
                        if abs(xb) > .1 or abs(hb - s.H) > .1: deforma(o, x0, y0, G, xb * s.f / z, (hb - s.H) * s.f / z)
                        g = [str(nuevo) if a == m else a for a in g] + ([str(s.sub_[nom][0])] if nom else []); assert len(g) <= 10; o['57'] = '.'.join(g)
                continue
            else:
                y = [y0 - c[1] for c in E]; z = s.planeadas.get(p)
                if z is None and (max(y) - min(y) > 120 or min(y) < 3): z = 0
                if z == 0: nuevo = s.sueg; s.largas += len(v)
                else:
                    z = min(s.ZS, key=lambda q: abs(math.log(q / (z or s.f * s.H / ((max(y) + min(y)) / 2)))))
                    if z not in s.S: s.S[z] = [s.L.group(), 0.0, s.H]
                    nuevo = s.S[z][0]
                viejo = None if z else sue
            for o, g in v:
                g = [str(nuevo) if a == viejo else a for a in g] + ([] if viejo else [str(nuevo)]); assert len(g) <= 10; o['57'] = '.'.join(g); de = [n for n, q in s.sub_.items() if str(q[0]) in g]; s.usa.setdefault(nuevo, set()).add(de[0] if de else None)
        s.largas += sum(any(str(q[0]) in o.get('57', '').split('.') for q in s.R.values()) for o, _ in s.obs)
    def junta_(s, G, i=0):
        """trigger 3662 (enlace de vista): las piezas de cada grupo entran y salen de la vista todas juntas."""
        x0, y0 = s.pos; [s.L.new.append({'1': '3662', '2': num(x0 + 40 * (i + j)), '3': num(y0 + 440), '51': str(g), '36': '1', '20': '4'}) for j, g in enumerate(G)]
    def enlaza(s, pasos=8):
        """junta en un grupo de 'enlace de vista' (trigger 3662) las piezas del decorado que van asomando a media toma cuando la camara se abre o se corre. Cada pieza que asoma obliga al juego a
        reacomodar las que van detras de ella en su capa, cuadro tras cuadro; enlazadas, entran todas juntas con el corte de camara, que de todos modos ya mete miles."""
        x0, y0 = s.pos; f_, Z, W, Q = s.f, {}, {str(q[0]): X for X, q in s.W.items()}, []; [Z.setdefault(str(q[0]), z) for D in (s.D, s.S) for z, q in D.items()]; pt = {str(q[0]): k for k, q in s.sub_.items() if k != 'recta'}; g = s.L.group()
        for o, p in s.obs:
            G = [a for a in o.get('57', '').split('.') if a]
            if o.get('135') == '1' or any(a in pt and not pt[a].startswith('muro') for a in G): continue
            mu = next((pt[a] for a in G if a in pt), None); x, y = f(o, 2) - x0, f(o, 3) - y0; X = next((W[a] for a in G if a in W), None); z = next((Z[a] for a in G if a in Z), None); z = z or (f_ * X / x if X and x * X > 0 else 1e9 if y > -4 or not any(a in (str(s.sueg), str(s.sue)) for a in G) else f_ * s.H / -y); E = esquinas(o); rx, ry = (max(c[i] for c in E) - min(c[i] for c in E) for i in (0, 1)); rx, ry = rx / 2 + 3, ry / 2 + 3
            for t0, t1, K, con, _ in s.K:
                if mu and mu not in con: continue
                v = [abs(x - q[1] * f_ / z + q[4]) < 356 / q[3] + rx and abs(y - (q[2] - s.H) * f_ / z + q[5]) < 160 / q[3] + ry for a, b in zip(K, K[1:]) for i in range(pasos + 1) for q in [[u + (w - u) * i / pasos for u, w in zip(a[:6], b[:6])]]]
                if any(v) and not v[0]:
                    if len(G) < 10: Q.append((o, G))
                    break
        n = len(Q) if len(Q) > 100 else 0
        if n: [o.__setitem__('57', '.'.join(G + [str(g)])) for o, G in Q]; s.L.new.append({'1': '3662', '2': num(x0), '3': num(y0 + 400), '51': str(g), '36': '1', '20': '4'})
        for i, k in enumerate(('frente', 'tras', 'linea')): k in s.sub_ and s.L.new.append({'1': '3662', '2': num(x0 + 40 * (i + 1)), '3': num(y0 + 400), '51': str(s.sub_[k][0]), '36': '1', '20': '4'})      # lo que sale en una sola toma ya tiene su grupo
        s.enlazadas = n
    def cierra(s, arranca=True):
        """reparte el orden de pintado: piezas de lejos a cerca, cada una con sus niveles seguidos."""
        s.reparte_(); s.enlaza() if s.lugar else s.L.new.append({'1': '3662', '2': num(s.pos[0]), '3': num(s.pos[1] + 500), '51': str(s.g), '36': '1', '20': '4'}); Z = {}
        for o, p in s.obs: Z.setdefault(p, set()).add(int(o['25']))
        r = 0; M_ = {}; s.v.arranca() if arranca else None
        cabe, donde = {}, {}                                                       # los dibujos de una pelicula nunca se ven a la vez: comparten los mismos niveles
        for p, q in s.turno.items(): cabe[q] = max(cabe.get(q, 0), len(Z.get(p, ())))
        for b, z, p in sorted(s.piezas):
            if p not in Z: continue
            q = s.turno.get(p); r0 = donde.get(q, r) if q else r; M_[p] = {v: r0 + i for i, v in enumerate(sorted(Z[p]))}
            if not q: r += len(Z[p])
            elif q not in donde: donde[q] = r; r += cabe[q]
        for o, p in s.obs:
            if '43' in o and p not in s.puros:                                  # las piezas de la calle eran gris azulado: aqui la noche tira a violeta
                h, sa, v, *_ = o['43'].split('a'); h = float(h) % 360
                if 175 < h < 258 and float(sa) < .66: o['43'] = f"{int(round((h + 44 * min(1, (258 - h) / 40)) if h > 214 else h + 44)) - 360 * (((h + 44) if h <= 214 else h + 44 * min(1, (258 - h) / 40)) > 180)}a{num(round(float(sa) * .74, 2))}a{v}a0a0"
        # el cielo, la ciudad y el suelo, lo lejano, lo de alrededor y lo que esta en la pista van cada cual en su capa: cada pieza que asoma obliga al juego a recorrer las que van detras de ella en su capa
        capa = {p: 0 if not s.lugar or r < 600 or z < -8500 and b == 0 else 1 if b < 2 else 2 if b == 2 and z < -17 else 3 if b < 4 or z < -13 and b == 4 else 4 for b, z, p in s.piezas}; ini = {}
        for p, M in M_.items(): c = capa[p]; ini[c] = min(ini.get(c, 1 << 30), min(M.values()))
        for o, p in s.obs: c = capa[p]; q = M_[p][int(o['25'])] - ini[c]; assert q < 2400 or not s.lugar; o['24'] = str(s.zl + 2 * c + 2 * (q // 2400)); o['25'] = str(q % 2400 - 990)
        s.niveles = r; s.n = sum(o.get('135') != '1' for o, _ in s.obs); return s
    # ---- la camara
    def filma(s, t0, t1, K, zoom=True, sin=(), corre={}):
        """una toma. K: [(t, x, altura, zoom, vx, vy[, suavizado, fuerza])]: lugar de la camara en metros y donde queda el punto de fuga en la pantalla. sin: partes escondidas; corre: {pieza: (dx, dy)}."""
        L, T, sh, f_ = s.L, s.T, s.sh, s.f; K = [tuple(q) + ((0, 2) if len(q) == 6 else (2,) if len(q) == 7 else ()) for q in K]; a = K[0]
        if s.lugar and zoom: return s.quieta_(t0, t1, K, sin, corre)
        te = t0 - antes(t0); _, cx, cy, _, _ = L.cam(te); pega = s.fin is not None and abs(t0 - s.fin[0]) < .03; tp = t0 - .02 if pega else max(.06, t0 - .24)
        if pega: L.new.remove(s.off); s.fo['10'] = num(f(s.fo, 10) + t1 - t0); ox, oy = s.fin[1]; m = (a[4] - ox, a[5] - oy)
        else:
            m = (cx + a[4] - s.pos[0], cy + a[5] - s.pos[1]); s.fo = sh.sigue(te, s.g, 1, 1, t1 - t0 + .06, 3); T.toggle(t0 - .02, s.g, True)
            if s.fin is None: T.toggle(.05, s.g, False)
        if abs(m[0]) + abs(m[1]) > .05: T.move(tp, s.g, *m, 0)
        s.off = T.toggle(t1 - .02, s.g, False); ce = 'recta' not in sin; len(K) > 1 and s.sigue(t0, t1); s.a_(tp, a[1], a[2], 0, 0, 2, ce, not pega)
        for n, q in s.mov.items():
            x, y = corre.get(n, (0, 0))
            if abs(x - q[1]) + abs(y - q[2]) > .05: T.move(tp, q[0], x - q[1], y - q[2], 0); q[1:] = [x, y]
        for n, q in s.sub_.items():
            on = n not in sin
            if on != q[1]: T.toggle(tp, q[0], on); q[1] = on
        if zoom: T.zoom(t0 - .02, a[3], 0)
        for p, b in zip(K, K[1:]):
            t, d, e, r = p[0] + .02, b[0] - p[0] - .04, b[6], b[7]
            if abs(b[4] - p[4]) + abs(b[5] - p[5]) > .05: T.move(t, s.g, b[4] - p[4], b[5] - p[5], d, e, r)
            s.a_(t, b[1], b[2], d, e, r, ce)
            if zoom and abs(p[3] - b[3]) > .001: T.zoom(t, b[3], d, e, r)
            if zoom: sh.zooms.append((p[0], b[0], p[3], b[3], e, r))
        if zoom and len(K) == 1: sh.zooms.append((t0, t0 + .1, a[3], a[3], 0, 2))
        b = K[-1]; _, cx, cy, _, _ = L.cam(t1 + .06 - antes(t0)); s.fin = (t1, (b[4], b[5])); s.pos = [cx + b[4], cy + b[5]]; return s
    def quieta_(s, t0, t1, K, sin, corre):
        """filma con el escenario en su lugar: la camara salta, y si la toma se mueve de lado se mueve ella (con lo que lleva pegado a la pantalla), no el escenario.
        En el juego un movimiento instantaneo se ve dos pasos (1/120 s) despues de su trigger, y el salto de camara, el zoom y las partes en el mismo paso: lo primero se manda dos pasos antes y todo cae junto."""
        T, sh, F, a, tc = s.T, s.sh, s.sh.quieta(t0, t1), K[0], t0 - .02; pega = s.fin is not None and abs(t0 - s.fin) < .03; tp = tc - 2 / 240 if pega else max(.06, t0 - .24); ce = 'recta' not in sin; s.fuera = set(sin); s.a_(tp, a[1], a[2], 0, 0, 2, ce, not pega, (min(q[2] for q in K) * max(q[2] for q in K)) ** .5)
        for n, q in s.mov.items():
            x, y = corre.get(n, (0, 0))
            if abs(x - q[1]) + abs(y - q[2]) > .05: T.move(tp, q[0], x - q[1], y - q[2], 0); q[1:] = [x, y]
        for n, q in s.sub_.items():
            on = n not in sin
            if on != q[1]: T.toggle(tc if pega else tp, q[0], on); q[1] = on
        T.zoom(tc, a[3], 0)
        for p, b in zip(K, K[1:]):
            t, d, e, r = p[0] + .02, b[0] - p[0] - .04, b[6], b[7]
            if abs(b[4] - p[4]) + abs(b[5] - p[5]) > .05: T.move(t, F.m, p[4] - b[4], p[5] - b[5], d, e, r)
            s.a_(t, b[1], b[2], d, e, r, ce)
            if abs(p[3] - b[3]) > .001: T.zoom(t, b[3], d, e, r)
            sh.zooms.append((p[0], b[0], p[3], b[3], e, r))
        if len(K) == 1: sh.zooms.append((t0, t0 + .1, a[3], a[3], 0, 2))
        s.fin = t1; return s
    def planos_(s, t, x, h, Q):
        """cada plano se corre lo que le toca por su distancia: un movimiento por plano y por tramo, y solo si se nota y se ve."""
        for D in (s.D, s.S):
            for z, q in D.items():
                if s.usa.get(q[0], {None}) <= s.fuera: continue
                X = -x * s.f / z; Y = -(h - s.H) * s.f / z if D is s.D else h; dx, dy = X - q[1], Y - q[2] if D is s.D else (q[2] - h) * s.f / z
                if max(abs(dx), abs(dy)) < (.25 if Q[0] == 0 else .6): continue
                s.T.move(t, q[0], dx, dy, *Q); q[1:] = [X, Y]
    def sigue(s, t0, t1):
        """cada plano sigue a la camara: el cercano mucho, el lejano casi nada. Un solo trigger por plano para todas las tomas seguidas."""
        c = s.cam
        if c[4] and t0 - c[3] < 10:
            for o, a in c[4]: o['10'] = num(t1 - a + .06)
        else: a = max(.05, t0 - .30); c[4] = [(s.T.at(1347, a, k51=q[0], k71=c[0], k10=t1 - a + .06, k72=f'{1.3 / z:.5f}', k73=f'{1.3 / z:.5f}'), a) for D in (s.D, s.S) for z, q in sorted(D.items())]
        c[3] = t1
    def ajusta(s, X, M, x, h, n):
        """la estirada y el giro que mejor llevan un muro (deformado por M) a su perspectiva desde (x, h). Devuelve (kx, ky, giro, M nueva, error)."""
        G = np.array([[(X - x) / X, 0], [-(h - s.H) / X, 1]]); P = np.array([[s.f * X / z, s.f * (y - s.H) / z] for z in ((2.4, 3.5, 5, 8, 14, 26) if abs(X) < 8 else (7.3, 9, 12, 16)) for y in (0, 1.1, 2.3)]).T; B = G @ P; w = np.where(np.abs(B[0]) < 420, 1, .02)
        def anda(v):
            A = M
            for i in range(n): u0, u1 = i / n, (i + 1) / n; a = -v[2] / n; R = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]); A = R @ np.diag([(1 + (v[0] - 1) * u1) / (1 + (v[0] - 1) * u0), (1 + (v[1] - 1) * u1) / (1 + (v[1] - 1) * u0)]) @ A
            return A
        v = np.array([G[0, 0] / M[0, 0], 1.0, 0.0]); e = lambda v: ((anda(v) @ P - B) * w).ravel()
        for _ in range(8): r = e(v); J = np.array([(e(v + d) - r) / 1e-4 for d in np.eye(3) * 1e-4]).T; v = v - np.linalg.lstsq(J, r, rcond=None)[0]
        v = [round(float(v[0]), 3), round(float(v[1]), 3), round(math.degrees(v[2]), 3)]; A = anda((v[0], v[1], math.radians(v[2]))); return v[0], v[1], v[2], A, float(np.abs((A @ P - B) * w).max()), float(np.abs((M @ P - B) * w).max())
    def muro_(s, t, X, q, x, h, d, e, r, oculto):
        """un muro en perspectiva: de lado se estira hacia el punto de fuga y, si la camara sube o baja, se inclina. Mientras esta escondido se pone exacto (giro, estirada y giro)."""
        if abs(x - q[1]) + abs(h - q[2]) < .004: return
        T = s.T; kx, ky, g, A, err, antes_ = s.ajusta(X, q[3], x, h, 1 if d == 0 else 24)
        if antes_ < .35: return
        if d == 0 and oculto and err > .8:
            G = np.array([[(X - x) / X, 0], [-(h - s.H) / X, 1]]); U, S_, V = np.linalg.svd(G @ np.linalg.inv(q[3]))
            if np.linalg.det(U) < 0: U = U @ np.diag([1, -1]); V = np.diag([1, -1]) @ V
            b, a = (-math.degrees(math.atan2(m[1, 0], m[0, 0])) for m in (V, U)); T.rot(t, q[0], s.vp, b, 0); T.scale(t + .05, q[0], s.vp, float(S_[0]), float(S_[1]), 0); T.rot(t + .10, q[0], s.vp, a, 0); q[1:] = [x, h, G]; return
        if abs(kx - 1) + abs(ky - 1) > .0015: T.scale(t, q[0], s.vp, kx, ky, d, e, r)
        if abs(g) > .02: T.rot(t, q[0], s.vp, g, d, e, r)
        q[1:] = [x, h, A]
    def a_(s, t, x, h, d, e, r, cerca=True, oculto=False, medio=None):
        """lleva la camara a (x, h) metros en d segundos. cerca: False si en la toma solo se ve lo lejano."""
        T, f_ = s.T, s.f; Q = (d, e, r)
        KC = s.f / 1.3; c = s.cam; du, dv = -(x - c[1]) * KC, -(h - c[2]) * KC
        if d == 0 and cerca and s.S and abs((medio or h) / s.gro - 1) > .02:      # al cortar, lo pintado en el suelo toma el grosor que le toca en la toma
            k = (medio or h) / s.gro; T.scale(t, s.sue, s.vp, 1, round(k, 3), 0); k = round(k, 3); s.gro *= k
            for q in s.S.values(): q[2] *= k
        if s.lugar: s.planos_(t, x, h, Q)
        elif abs(du) + abs(dv) > .3: T.move(t, c[0], du, dv, *Q); c[1:3] = [x, h]
        if not cerca: return
        if s.S and abs(h - s.hs) > .004: k = round(h / s.hs, 3); T.scale(t, s.sueg, s.vp, 1, k, *Q); s.hs *= k
        for X, q in s.R.items():
            kx, ky = round((X - x) / (X - q[1]), 3), round(h / q[2], 3)
            if abs(kx - 1) + abs(ky - 1) > .003: T.scale(t, q[0], s.vp, kx, ky, *Q); q[1] = X - kx * (X - q[1]); q[2] *= ky
        for X, q in s.W.items(): s.muro_(t, X, q, x, h, d, e, r, oculto)
    # ---- luz en lo mojado
    def espejo(s, x, z, y, w, c, v=.42, n=5, gr=(), y0=0):
        """una luz a (x, y, z) reflejada en el asfalto mojado: mancha larga y rayitas que tiemblan. w: ancho en metros."""
        k = s.tinta(z, 1, gr, orden=z); X, a = s.P(x, y0, z); e = s.u(z); b = max(-s.f * (y + s.H) / z, -175); h = a - b; W = max(2.2, w * e); s.v.luz(k, X, a - h * .46, W, h * .60, c, v * .72); s.v.luz(k, X, a - h * .40, W * .42, h * .46, mix(c, (1, 1, 1), .25), v * .60); k.z += 1; rnd = s.rnd
        for i in range(n): u = (i + rnd.random() * .8) / n; k.sub(gr=s.v.rizos[i % 3]).disc(X + rnd.uniform(-.25, .25) * W, a - h * (.04 + .92 * u), W * rnd.uniform(.40, .85) * (1 - .3 * u), mix(c, (1, 1, 1), .30), ry=max(.32, rnd.uniform(.018, .030) * e * (.6 + u)), ch=s.v.ve(v * (1.05 - .55 * u)), step=0)
        return k
