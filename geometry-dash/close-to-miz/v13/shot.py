"""Un plano de cine: pintura base + luces por canal, capas con profundidad y su coreografia."""
from splats import *
from song import *
import colorsys
from types import SimpleNamespace
FIT = RAIZ + '/v10/fit/'
M = .5                                   # valor del canal a plena luz: deja margen para golpes mas fuertes y afina los tonos oscuros
HR = .72                                 # canal de las plataformas en reposo: el resto es margen para el golpe (ver e_s.headroom)
def stage(ch, g, ho=.03, fo=.32): return ('pulse', ch, g * HR / M, ho, fo)   # golpe de luz g (1 = sin cambio) en plataformas y decorado
def red(v, h=0): return colorsys.hsv_to_rgb((h % 360) / 360, 1, max(0, min(1, v * M)))
def antes(t):
    """cuanto antes de su toma empieza una capa a seguir a la camara. En la entrada de la cinematica la camara cambia de altura de golpe: ahi espera a que haya cambiado."""
    return .016 if abs(t - 91.4286) < .02 else .04
class Show:
    """estado comun: nivel, triggers y bloque ordenado de macros (triggers llamados por spawn)."""
    def __init__(s, L):
        s.L, s.T, s.nm, s.fires = L, Trig(L, y0=1500), 0, 0; s.subs = {}; s.planos, s.loops, s.pasos, s.rec, s.fijas, s.turnos = {}, [], [], {}, [], []
    def spawned(s, g, i, dly=0, **kv):
        """trigger de una macro: solo se activa cuando se le llama."""
        if dly:                                                   # el juego solo retrasa con un trigger Spawn: subgrupo con retardo
            q = s.subs.get((g, dly))
            if q is None: q = s.subs[(g, dly)] = s.L.group(); s.spawned(g, 1268, k51=q, k63=dly)
            g = q
        o = {'1': str(i), '2': '0', '3': '0', '36': '1', '20': '4', '62': '1', '87': '1', '57': str(g)}
        for k, v in kv.items(): o[k.lstrip('k')] = num(v)
        o['_m'] = g; s.L.new.append(o); return o
    def macro(s, acts, name=None):
        """acts: lista de (tipo, ...). Devuelve el grupo que hay que llamar."""
        g = s.L.group(name); s.nm += 1
        for a in acts:
            if a[0] == 'pulse': _, ch, v, ho, fo = a[:5]; h = a[5] if len(a) > 5 else 0; r = red(v, h); s.spawned(g, 1006, k51=ch, k45=a[6] if len(a) > 6 else 0, k46=ho, k47=fo, k7=int(r[0] * 255 + .5), k8=int(r[1] * 255 + .5), k9=int(r[2] * 255 + .5))
            elif a[0] == 'raw': s.spawned(g, a[1], **a[2])
        return g
    def fire(s, t, g, y=None): s.fires += 1; return s.T.at(1268, t, k51=g)
    def loop(s, t0, t1, acts, per):
        """bucle: el grupo ejecuta sus acciones y se vuelve a llamar solo cada 'per' s hasta t1. acts(g) crea los triggers del grupo."""
        g = s.L.group(); acts(g); s.spawned(g, 1268, k51=g, k63=per); s.fire(t0, g); s.T.toggle(t1, g, False); s.loops.append(g); return g
    # ---- camara quieta: el escenario se queda en su lugar y la que salta de toma en toma es la camara. Nada sigue a nada: el juego solo dibuja.
    def fija(s, t0, t1, X, Y):
        """apunta una toma de camara quieta en (X, Y). c: lo que mira la camara; m: grupo de lo que va pegado a la pantalla (moverlo mueve tambien la camara)."""
        L = s.L; F = SimpleNamespace(t0=t0, t1=t1, x=X, y=Y, c=L.group(), m=L.group()); s.fijas.append(F)
        L.new.append({'1': str(GLOWS), '2': num(X), '3': num(Y), '57': f'{F.c}.{F.m}', '128': '.05', '129': '.05', '24': '-5', '25': '-990', '20': '2', '121': '1', '116': '1', '64': '1', '67': '1', '135': '1'})
        s.T.at(1914, t0 - .02, k71=F.c, k10=0, k212=1, k213=1); return F
    def quieta(s, t0, t1):
        """la toma de camara quieta donde cae [t0, t1], o None si ahi la camara va con el jugador."""
        F = max(s.fijas, key=lambda F: min(F.t1, t1) - max(F.t0, t0), default=None); return F if F and min(F.t1, t1) - max(F.t0, t0) > .5 * (t1 - t0) else None
    def corte(s, t):
        """cuando se apaga lo de una toma que acaba en t: si ahi entra otra, justo cuando salta la camara; un paso despues se verian encimadas."""
        return t - .02 if any(abs(F.t0 - t) < .003 for F in s.fijas) else t
    def layer(s, t0, t1, k=1.0, zl=-3, ch=None, zo=0, hd=False):
        """capa suelta pegada a la camara entre t0 y t1 (k: cuanto sigue a la camara)."""
        g = s.L.group(); s.planos[g] = (t0, t1, k, k); F = s.quieta(t0, t1)
        if F: s.turnos.append((g, t0, t1)); s.T.toggle(.05, g, False); s.T.toggle(t0 - .02, g, True); s.T.toggle(s.corte(t1), g, False); return Lay(s.L, (F.x, F.y), [g, F.m], zl=zl, ch=ch, zo=zo, hd=hd), g
        s.sigue(t0 - antes(t0), g, k, k, t1 - t0 + .08)
        if t0 > .1: s.T.toggle(.05, g, False); s.T.toggle(t0 - .02, g, True)
        s.T.toggle(t1, g, False); px, cx, cy, z, r = s.L.cam(t0 - antes(t0)); return Lay(s.L, (cx, cy), [g], zl=zl, ch=ch, zo=zo, hd=hd), g
    def aparca(s, platos=(), menos=40, sube=1900):
        """lo que es de una sola toma espera muy arriba, lejos de la camara, y baja un momento antes de su turno. El juego repasa en cada cuadro todas las piezas de las celdas a la vista,
        aunque esten apagadas: si las de todas las tomas esperan en el mismo sitio, repasa el triple de las que dibuja. Se llama al final, con todo ya dibujado."""
        L, T = s.L, s.T; U = {g: [[a, b]] for g, a, b in s.turnos}
        for P in platos:
            for n, q in P.sub_.items():
                R = []
                for a, b, _, con, _ in P.K:
                    if n not in con and n != 'recta': continue
                    if R and a - R[-1][1] < .6: R[-1][1] = b
                    else: R.append([a, b])
                if R and n != 'recta': U[q[0]] = R
        Q = {g: [] for g in U}
        for o in L.new:
            if o['1'] in TRIG or '57' not in o: continue
            for g in o['57'].split('.'):
                if int(g) in Q: Q[int(g)].append(o)
        dos = {}; n = m = 0
        for i, (g, R) in enumerate(U.items()):
            cerca = [o for o in Q[g] if f(o, 3) < 3000 + 560]     # las tiras de dibujos ya esperan arriba
            if len(cerca) < menos: continue
            h = sube + 430 * (n % 6); n += 1; m += len(cerca)
            if len(cerca) < len(Q[g]) - 300:
                g = L.group()
                for o in cerca: o['57'] += f'.{g}'; assert o['57'].count('.') < 10, o['57']
            for o in cerca: assert id(o) not in dos, ('pieza en dos turnos', o); dos[id(o)] = g; o['3'] = num(f(o, 3) + h)
            for a, b in R: T.move(a - .12, g, 0, -h, 0); (T.move(b + .06, g, 0, h, 0) if b < 106 else None)
        print('aparcados: grupos', n, 'piezas', m); return n
    ligero = False                                                               # True: las capas nuevas van con Move pegado al jugador en vez de Follow
    def sigue(s, t, g, kx, ky, dur, minimo=0):
        """la capa g sigue a la camara del juego durante dur segundos. ligero: un Move pegado al avance del jugador y copias de las subidas y bajadas de la camara (grupo 21) que pasen de minimo."""
        if not s.ligero: return s.T.follow(t, g, kx, ky, dur)
        L = s.L; o = s.T.lleva(t, g, kx, dur)
        for q in [q for q in L.objs + L.new if q['1'] == '901' and q.get('51') == '21' and abs(f(q, 29)) > minimo and t < L.t(f(q, 2)) < t + dur - .02] if ky else []: s.T.raw(901, f(q, 2), k51=g, k28=0, k29=round(f(q, 29) * ky, 3), k10=f(q, 10), **{'k' + k: q[k] for k in ('30', '85') if k in q})
        return o
    def otra(s, g, c, d, dx=0, dy=0):
        """vuelve a mostrar, entre c y d, una capa que ya salio: un solo movimiento la lleva delante de la camara (ni un objeto nuevo)."""
        a, b, kx, ky = s.planos[g]; A, B, C = (s.L.cam(t) for t in (max(.02, a - .04), b + .04, c - .04)); s.T.move(c - .40, g, (C[1] - A[1]) - kx * (B[1] - A[1]) + dx, (C[2] - A[2]) - ky * (B[2] - A[2]) + dy, 0); s.T.follow(c - .04, g, kx, ky, d - c + .08); s.T.toggle(c - .02, g, True); s.T.toggle(d, g, False)
    def otro_bucle(s, m, c, d): s.T.toggle(c - .10, m, True); s.fire(c + .02, m); s.T.toggle(d, m, False)
    def otros_cuadros(s, G, c, primero=0):
        """deja a la vista solo el cuadro con el que empieza el bucle."""
        for i, g in enumerate(G): s.T.toggle(c - .12, g, i == primero)
    def whip(s, a, b, t, d=1, W=620):
        """barrido de camara entre dos planos: el viejo sale disparado, el corte queda dentro del movimiento y el nuevo frena."""
        s.T.move(t - .20, a.g, -W * d * .55, 0, .20, 2, 2.6); s.T.move(t - .10, b.g, W * d * .55, 0, 0); s.T.move(t, b.g, -W * d * .55, 0, .26, 3, 2.6)
class Shot:
    def __init__(s, sh, name, t0, t1, u=1.0, dy=0, dx=0, lights=None, on=0.0, k=1.0, kl=1.0, zl=-5, lz=-3, only=None, base='base', nb=None, follow=True, lzs={}, sep=()):
        L, T = sh.L, sh.T; s.sh, s.L, s.T, s.t0, s.t1, s.u, s.dy, s.dx, s.name = sh, L, T, t0, t1, u, dy, dx, name; px, cx, cy, z, r = L.cam(t0 - .04); s.cx, s.cy = cx, cy; s.g = L.group()
        if follow: T.follow(t0 - .04, s.g, 1, 1, t1 - t0 + .08)
        if t0 > .1: T.toggle(.05, s.g, False); T.toggle(t0 - .02, s.g, True)
        T.toggle(t1, s.g, False)
        sp = [tuple(map(float, l.split())) for l in open(FIT + name + '/' + base + '.txt')]; s.nb = int(max(q[9] for q in sp)) + 1; s.b = [L.group() for _ in range(s.nb)]; s.cb = L.channel(red(1)); s.n = 0
        fine = {l.split()[0]: set(map(int, l.split()[1:])) for l in open(FIT + name + '/fino.lst')}   # lo que sobra en "Low Detail Mode"
        la = Lay(L, (cx, cy), [s.g], zl=zl, ch=s.cb); fb = fine.get(base, set())
        for i, q in enumerate(sp): s._put(la, q, k, zo=-900 + i // 4, hd=i in fb)
        s.c = {}; names = lights if lights is not None else [f[:-4] for f in sorted(os.listdir(FIT + name)) if f.endswith('.txt') and f not in ('base.txt', 'foco.txt')]; s.lg = {}
        for j, n in enumerate(names):
            c = s.c[n] = L.channel(red(on), blend=True); s.sg = getattr(s, 'sg', {}); q0 = [s.sg.setdefault(n, L.group())] if n in sep else []; lb = Lay(L, (cx, cy), [s.g] + q0, zl=lzs.get(n, lz), ch=c, zo=-40 + j)
            for i, q in enumerate(tuple(map(float, l.split())) for l in open(FIT + name + '/' + n + '.txt')):
                if max(q[5:8]) * kl > .02: s._put(lb, q, kl, hd=i in fine.get(n, ()))
        s.lv = {n: on for n in s.c}; s.lv['base'] = 1.0; s.c['base'] = s.cb
    def _put(s, la, q, k, zo=None, hd=False):
        x, y, rx, ry, th, r, g, b = q[:8]
        if len(q) > 8 and q[8] >= 2:                               # disco liso (luna) o tapa oscura (torre que pasa por delante)
            X, Y = (x - 380) * s.u + s.dx, (210 - y) * s.u + s.dy; gr = s.b[int(q[9])]
            if q[8] == 2: la.put(DISC, X, Y, rx * s.u / 15, ry * s.u / 15, tuple(min(1, v / M) for v in (r, g, b)), gr=gr, zo=-60)
            elif ry * s.u > 3.5: s.tower(la.sub(ch=s.cb), X, Y + rx * s.u, rx * s.u * 2, ry * s.u, gr)
            else: la.sub(ch=s.cb).put(SOLID, X, Y, rx * s.u / 15, ry * s.u / 15, tuple(min(1, v / M) for v in (r, g, b)), rot=th, gr=gr, zo=-50)
            return
        X, Y = (x - 380) * s.u + s.dx, (210 - y) * s.u + s.dy; m = max(rx, ry) * s.u; oid, rr = (GLOW, 30) if m > 14 else (GLOWM, 20) if m > 7 else (GLOWS, 10); kw = {} if zo is None else dict(zo=zo); c = tuple(min(2, v * k / M) for v in (r, g, b)); s.n += 1
        o = la.put(oid, X, Y, rx * s.u / rr, ry * s.u / rr, None, rot=math.degrees(th) % 180, gr=s.b[int(q[9])] if len(q) > 9 else None, **kw)
        if o is not None:
            h, sa, v = rgb2hsv(tuple(x / 2 for x in c)); h = (h + 180) % 360 - 180; o['41'] = '1'; o.update({'103': '1'} if hd else {}); o['43'] = f"{int(round(h))}a{num(round(sa, 2))}a{num(round(v * 2, 2))}a0a0"
    def tower(s, la, x, top, h, w, gr):
        """torre del puente completa: dos patas que se abren hacia el agua, travesanos y arriostrado en cruz."""
        K, E = (.002, .004, .014), (.05, .11, .27); H = h * 2.33; yb = top - H; leg = lambda sg, y: x + sg * w * (.62 + .22 * (top - y) / H); lines = lambda x0, y0, x1, y1, t, c, z: la.line(x0, y0, x1, y1, t, c, gr=gr, zo=z)
        for sg in (-1, 1): lines(leg(sg, top), top, leg(sg, yb), yb, w * .56, K, -50); lines(leg(sg, top) + w * .24, top, leg(sg, yb) + w * .24, yb, max(.7, w * .09), E, -49)
        la.rect(x, top - w * .28, w * 2.1, w * .56, K, gr=gr, zo=-48); la.rect(x, top + w * .18, w * .5, w * .5, K, gr=gr, zo=-48); fr = (.0, .24, .47, .72, 1.0)
        for a, b in zip(fr, fr[1:]):
            ya, yc = top - H * a - w * .3, top - H * b; la.rect(x, yc, w * 1.5, w * .34, K, gr=gr, zo=-48)
            for sg in (-1, 1): lines(leg(-sg, ya), ya, leg(sg, yc), yc, w * .15, K, -50)
    # ---- coreografia
    def level(s, t, v, dur=0.0, *names, hue=0):
        """lleva una o varias luces a un nivel (1 = plena luz)."""
        for n in names: s.T.color(t, s.c[n], red(v, hue), dur, blend=n != 'base'); s.lv[n] = v
    def show(s, n, *spans):
        """luz grande y poco usada: solo existe mientras hace falta (apagada no gasta pantalla)."""
        g = s.sg[n]; s.T.toggle(max(.05, s.t0 - .5), g, False)
        for a, b in spans: s.T.toggle(a, g, True); s.T.toggle(b, g, False)
    def hit(s, n, v=1.5, ho=.03, fo=.32, h=0, fi=0): return ('pulse', s.c[n], v, ho, fo, h, fi)
    def macro(s, *acts): return s.sh.macro(list(acts))
    def fire(s, t, g): return s.sh.fire(t, g)
    def drift(s, t, dur, dx=0, dy=0, k=None, ease=1, rate=2):
        """desliza las capas: las cercanas se mueven mas (paralaje)."""
        k = k or [(.25 + .75 * i / max(1, s.nb - 1)) for i in range(s.nb)]
        for g, q in zip(s.b, k):
            if abs(dx * q) + abs(dy * q) > .4: s.T.move(t, g, dx * q, dy * q, dur, ease, rate)
    def grow(s, t, dur, k, ease=0, rate=2, x=0, y=0, div=False):
        """escala todo el plano por k (div=True: lo deshace), para compensar un zoom fuerte de la camara."""
        s.center(x, y)
        for g in s.b: s.T.scale(t, g, s.cen[(x, y)], k, k, dur, ease, rate, div)
    def center(s, x=0, y=0):
        if not hasattr(s, 'cen'): s.cen = {}
        if (x, y) not in s.cen: c = s.cen[(x, y)] = s.L.group(); s.L.new.append({'1': str(GLOWS), '2': num(s.cx + x), '3': num(s.cy + y), '57': f"{s.g}.{c}", '21': str(s.cb), '128': '.05', '129': '.05', '24': '-5', '25': '-990', '20': '2', '121': '1', '116': '1', '64': '1', '67': '1', '135': '1'})
        return s.cen[(x, y)]
    def dolly(s, t, dur, k0=.03, k1=.10, x=0, y=0, ease=0, rate=2):
        """acerca la camara: cada capa crece alrededor del punto de fuga, las cercanas mas (paralaje real)."""
        c = s.center(x, y)
        for i, g in enumerate(s.b): q = 1 + k0 + (k1 - k0) * i / max(1, s.nb - 1); s.T.scale(t, g, c, q, q, dur, ease, rate)
    def pattern(s, bars, fn, g, off=0):
        for b in bars:
            for q in fn(b): s.fire(tq(b, q) + off, g)
    def chords(s, bars, k=1.0, dur=.25):
        last = 0
        for b in bars:
            h = HUE[chord(b)] * k
            if h != last or b == bars[0]: s.T.color(tq(b) if b > bars[0] else s.t0 + .02, s.cb, red(s.lv['base'], h), dur if b > bars[0] else 0)
            last = h
