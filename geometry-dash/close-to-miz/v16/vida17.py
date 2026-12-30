"""vida17.py: lo que se mueve por su cuenta en los lugares nuevos: destellos del agua, fuego, halos, aves, vapor, gotas, polvo, hojas, luces que cruzan."""
from juego17 import *
Bt = lambda b: .013 + b * BEAT
def G_(k, *g): return k.sub(gr=[x for x in g if x])
def halo(lu, k, x, y, rx, ry, c, v=.4, gr=None, hd=False):
    """luz suave que se suma."""
    return k.la.glow(x, y, rx, ry, c, ch=lu.ve(v), zo=k.z, gr=k.gr + ([gr] if gr else []), hd=hd)
def ciclo(lu, per, acts, t0=None, t1=None):
    """acts: [(retardo, id, {claves})]; se repite cada per segundos entre t0 y t1. Los de igual periodo se juntan (cierra_ciclos)."""
    t0 = lu.t0 + .02 if t0 is None else t0; t1 = lu.t1 if t1 is None else t1; lu.__dict__.setdefault('_cic', {}).setdefault((round(per, 3), round(t0, 3), round(t1, 3)), []).extend(acts)
def cierra_ciclos(lu):
    for (per, a, b), A in lu.__dict__.get('_cic', {}).items(): lu.sh.loop(a, b, lambda m: [lu.sh.spawned(m, i, dly=round(round(d * 60) / 60, 3), **kv) for d, i, kv in A], per)
    lu._cic = {}
def mece(lu, g, dx, dy, per, t0=None, t1=None, fase=0.):
    """va y viene sin parar."""
    ciclo(lu, per, [(fase, 901, mov_(g, dx, dy, per / 2, 1)), ((fase + per / 2) % per, 901, mov_(g, -dx, -dy, per / 2, 1))], t0, t1)
def destellos(lu, pl, img, px, x0, y0, n, z, seed=3, umbral=.10, grupos=4, tam=(5, 17), h=(.5, 1.3), brillo=1.5, per=1.90476, prof=1.):
    """rayitas de luz sobre el agua, con el color del reflejo; cada grupo se corre y se apaga a su tiempo. img: reflejo (alto x ancho x 3), su esquina de arriba a la izquierda en (x0, y0) de la imagen."""
    r = random.Random(seed); H, W = img.shape[:2]; g = [lu.L.group() for _ in range(grupos)]; k = pl.tinta(z); V = img.max(2); m = 0; tries = 0; V = V / max(1e-3, np.percentile(V, 99.5))
    while m < n and tries < n * 60:
        tries += 1; i, j = r.randrange(2, H - 2), r.randrange(2, W - 2); p = i / H
        if V[i, j] < umbral + .5 * r.random(): continue
        c = img[i, j] / max(img[i, j].max(), 1e-3) * min(1, .30 + .75 * V[i, j]) * brillo; w = r.uniform(*tam) * (.45 + 1.1 * p * prof); hh = r.uniform(*h) * (.6 + 1.2 * p * prof); q = k.sub(gr=[g[m % grupos]]); q.la.disc(x0 + j / px, y0 - i / px, w / 2, tuple(np.clip(c, 0, 1)), ry=hh / 2, zo=z + m % 3, gr=q.gr, hd=m % 5 > 2); m += 1
    for i, a in enumerate(g):
        f = i * per / grupos; ciclo(lu, per, [(f, 1007, alf_(a, .12, per * .28)), ((f + per * .5) % per, 1007, alf_(a, 1, per * .28)), (f, 901, mov_(a, 5, 0, per / 2, 1)), ((f + per / 2) % per, 901, mov_(a, -5, 0, per / 2, 1))])
    return g
def llama(lu, k, x, y, h, w, n=3, seed=1, c=((1, .30, .03), (1, .62, .10), (1, .93, .55))):
    """fuego: lenguas que crecen y se encogen desde la base."""
    r = random.Random(seed)
    for i in range(n):
        a = x + (i - (n - 1) / 2) * w / n; g, cen = lu.L.group(), lu.L.group(); o = k.la.put(GLOWS, a, y, .05, .05, (0, 0, 0), gr=k.gr + [g, cen]); o['135'] = '1'; hh = h * r.uniform(.75, 1.05) * (1 if i == n // 2 else .78); ww = w / n * 1.25
        for j, (u, v) in enumerate(((1, 1), (.62, .70), (.32, .42))): q = k.sub(gr=[g], z=k.z + 1 + j); A = a + r.uniform(-.18, .18) * ww; q.la.disc(a, y + ww * u * .42, ww * u * .55, c[j], ry=ww * u * .55, zo=k.z + 1 + j, gr=q.gr); q.la.tri((a - ww * u * .54, y + ww * u * .48), (A, y + hh * v), (a + ww * u * .54, y + ww * u * .48), c[j], zo=k.z + 1 + j, gr=q.gr)
        d = (.20, .2667, .1667)[i % 3]; e = r.uniform(1.18, 1.32); ciclo(lu, d * 2, [(0, 2067, esc_(g, cen, .94, e, d, 1)), (d, 2067, esc_(g, cen, .94, e, d, 1, True))])
    halo(lu, k, x, y + h * .5, w * 2.6, h * 1.9, (.95, .42, .12), .25)
def aves(lu, pl, pos, z, dx, dy, c=(.05, .045, .05), t0=None, t1=None, s=1., per=.4762):
    """aves que baten las alas (dos plumas por ala) y cruzan despacio."""
    t0 = lu.t0 + .05 if t0 is None else t0; t1 = lu.t1 if t1 is None else t1; gv = lu.L.group(); k = pl.tinta(z)
    for i, (x, y, e) in enumerate(pos):
        e *= s; ga, gb, cen = lu.L.group(), lu.L.group(), lu.L.group(); q = k.sub(gr=[gv]); q.la.disc(x, y, 3.2 * e, c, ry=.95 * e, zo=z + 2, gr=q.gr); q.la.tri((x - 3 * e, y), (x - 5.4 * e, y + 1.2 * e), (x - 5.2 * e, y - .8 * e), c, zo=z + 2, gr=q.gr); q.la.disc(x + 3. * e, y + .5 * e, 1.05 * e, c, zo=z + 2, gr=q.gr); o = q.la.put(GLOWS, x, y, .05, .05, (0, 0, 0), gr=q.gr + [cen]); o['135'] = '1'
        for g, sg in ((ga, 1), (gb, .82)): w = k.sub(gr=[gv, g]); zz = z + (3 if g == ga else 1); w.la.tri((x + 1.6 * e, y), (x - 1 * e, y + 5.6 * e * sg), (x - 1.8 * e, y), c, zo=zz, gr=w.gr); w.la.tri((x + .2 * e, y + 3.6 * e * sg), (x - 3.6 * e, y + 10 * e * sg), (x - 1.4 * e, y + 3.0 * e * sg), c, zo=zz, gr=w.gr)
        f = (i * .37 % 1) * per * .5
        for g in (ga, gb): ciclo(lu, per, [(f, 2067, esc_(g, cen, 1, -.72, per / 2, 1)), (f + per / 2, 2067, esc_(g, cen, 1, 1 / -.72, per / 2, 1))], t0, t1)
    lu.T.move(t0, gv, dx, dy, round(t1 - t0, 2)); return gv
def pasa(lu, k, g, t0, t1, dx, dy=0.): lu.T.move(t0, g, dx, dy, round(t1 - t0, 2))
def gotas(lu, pl, X, y0, y1, z, c=(.55, .62, .60), per=.95238, w=.8):
    """gotas que caen del techo y salpican."""
    k = pl.tinta(z); g = lu.L.group(); h = lu.L.group()
    for x in X: q = k.sub(gr=[g]); q.la.disc(x, y0, w, c, ry=w * 2.4, zo=z, gr=q.gr); s = k.sub(gr=[h]); s.la.disc(x, y1 + .6, w * 5, c, ry=w * .8, zo=z, gr=s.gr, hd=True)
    d = .42; ciclo(lu, per, [(0, 901, mov_(g, 0, y1 - y0, d, 2)), (d, 1007, alf_(g, 0, 0)), (d + .05, 901, mov_(g, 0, y0 - y1, 0, 0)), (d + .10, 1007, alf_(g, 1, .1)), (d, 1007, alf_(h, .9, 0)), (d + .03, 1007, alf_(h, 0, .3))]); lu.T.alpha(lu.t0 + .02, h, 0, 0)
def vapor(lu, k, x, y, h, R, seed=1, c=(.42, .42, .40), op=.12, per=1.90476, n=3, dx=12, ab=.8):
    """nube de vapor continua: bolas suaves que suben creciendo y se deshacen."""
    r = random.Random(seed)
    for i in range(n):
        g, cen = lu.L.group(), lu.L.group(); o = k.la.put(GLOWS, x, y, .05, .05, (0, 0, 0), gr=k.gr + [g, cen]); o['135'] = '1'; q = k.sub(gr=[g])
        for j in range(3): q.la.glow(x + r.uniform(-.5, .5) * R, y + r.uniform(-.3, .3) * R, R * r.uniform(.7, 1.1), R * r.uniform(.55, .9) * ab, c, ch=lu.ve(op), zo=k.z + i, gr=q.gr, hd=j == 2, rot=r.uniform(-30, 30))
        f = i * per / n; d = per * .96; ciclo(lu, per, [(f, 901, mov_(g, dx, h, d, 3)), (f, 2067, esc_(g, cen, 2.2, 2.2, d, 3)), (f, 1007, alf_(g, 1, .15)), ((f + d * .45) % per, 1007, alf_(g, 0, d * .5)), ((f + d) % per, 2067, esc_(g, cen, 2.2, 2.2, 0, 0, True)), ((f + d) % per, 901, mov_(g, -dx, -h, 0, 0))])
class Velo:
    """una sola placa pegada a la camara que oscurece (o aclara) la pantalla para pasar de un lugar a otro."""
    def __init__(s, sh, cam, t1=156.6): s.lu = lu = Lugar(sh, cam, 'velo', 0., t1); p = Plano(lu, 0, 11, 90, ky=1.); s.p = p; s.g = {}; s.T = sh.T
    def __call__(s, t, a=.10, b=.16, c=(0, 0, 0), op=1., q=0.):
        """empieza a taparse a segundos antes de t, espera q y se destapa en b."""
        if c not in s.g: g = s.lu.L.group(); s.g[c] = g; k = s.p.tinta(90, gr=[g]); k.la.rect(0, 0, 2100, 900, c, zo=90, gr=k.gr); s.T.alpha(.04, g, 0, 0)
        s.T.alpha(t - a, s.g[c], op, a); s.T.alpha(t + q + .01, s.g[c], 0, b)
# ---- cielos y nubes con piezas exactas (degradados y copos): mas limpios y mucho mas ligeros que una imagen
def mez(a, b, k): return tuple(u * (1 - k) + v * k for u, v in zip(a, b))
def cielo(k, tonos, W=2300, z=-999):
    """degradado liso. tonos: [(y, color)] de abajo hacia arriba. Solo para planos q = 0 (piezas muy anchas con el centro siempre en pantalla)."""
    for i, ((y0, c0), (y1, c1)) in enumerate(zip(tonos, tonos[1:])): k.la.rect(0, (y0 + y1) / 2 + 1, W, y1 - y0 + 2, c1, zo=z, gr=k.gr); k.la.lin(0, (y0 + y1) / 2, W, y1 - y0 + .4, c0, zo=z + 1, gr=k.gr)
def sol(lu, k, x, y, R, c, z=-990, f=1.):
    """sol o luna con resplandor en capas."""
    for a, v in ((11, .20), (6, .30), (3.2, .42), (1.9, .42)): k.la.glow(x, y, R * a * f, R * a * .8 * f, mez(c, (1, 1, 1), .10 if a > 4 else .35), ch=lu.ve(v), zo=z, gr=k.gr)
    k.la.disc(x, y, R, mez(c, (1, 1, 1), .75), zo=z + 2, gr=k.gr); k.la.glow(x, y, R * 1.35, R * 1.35, (1, 1, .96), ch=lu.ve(.58), zo=z + 3, gr=k.gr)
def cirros(lu, k, x0, x1, y0, y1, n, cl, cs, z=-985, seed=1, L_=150, op=.42):
    """nubes delgadas de altura: hilos largos, claros arriba y con sombra abajo."""
    r = random.Random(seed)
    for i in range(n):
        x, y = x0 + (x1 - x0) * (i + r.random()) / n, r.uniform(y0, y1); a = r.uniform(-5, 7); l = L_ * r.uniform(.6, 1.5); h = l * r.uniform(.07, .13); k.la.glow(x, y - h * .5, l, h * 1.3, cs, rot=a, ch=lu.ve(op), zo=z, gr=k.gr)
        for j in range(4): k.la.glow(x + r.uniform(-.8, .8) * l, y + r.uniform(-.7, 1.) * h, l * r.uniform(.3, .75), h * r.uniform(.35, .8), mez(cs, cl, r.uniform(.6, 1.)), rot=a + r.uniform(-4, 4), ch=lu.ve(op + .16), zo=z + 1, gr=k.gr, hd=j > 1)
def cumulos(lu, k, x0, x1, y, R, cl, cm, cs, z, filas=2, paso=.95, seed=1, fondo=0., hd=.35):
    """banco de nubes esponjosas: sombra, cuerpo y luz de arriba a la izquierda. fondo: hasta donde se rellena por abajo."""
    r = random.Random(seed)
    for j in range(filas):
        yj = y - j * R * .72; x = x0; zj = z + j * 7; f = .07 * j; a_, b_, c_ = (mez(q, cs, f) for q in (cs, cm, cl))
        while x < x1:
            q = R * r.uniform(.55, 1.2); yy = yj + r.uniform(-.22, .22) * R; x += q * paso
            k.la.disc(x, yy, q, b_, ry=q * .84, zo=zj + (int(x) % 2), gr=k.gr); k.la.glow(x + q * .18, yy - q * .46, q * 1.05, q * .62, a_, ch=lu.ve(.58), zo=zj + 2, gr=k.gr); k.la.glow(x - q * .20, yy + q * .34, q * .92, q * .62, c_, ch=lu.ve(.76), zo=zj + 3, gr=k.gr); k.la.glow(x - q * .28, yy + q * .50, q * .58, q * .36, mez(c_, (1, 1, 1), .5), ch=lu.ve(.58), zo=zj + 4, gr=k.gr, hd=r.random() < hd)
        if fondo or j < filas - 1:
            y1 = yj - R * .25; y0 = y1 - (R * .9 if j < filas - 1 else fondo); w = 380; m = int(math.ceil((x1 - x0 + R) / w)); [k.la.rect(x0 + (i + .5) * w, (y0 + y1) / 2, w + 4, y1 - y0, b_, zo=zj + 1, gr=k.gr) for i in range(m)]
def sc1(c, k): return tuple(min(1., v * k) for v in c)
def humo(lu, k, x, y, n=4, R=20, dx=-240, dy=40, c=(.10, .09, .09), op=.58, per=.95238, seed=1, t0=None, t1=None, crece=2.6):
    """columna de humo que sale para atras creciendo. Los copos que empiezan a medio camino se dibujan ya en su lugar de llegada: su primer trigger los regresa al principio."""
    r = random.Random(seed); d = per * .94
    for i in range(n):
        f = i * per / n; lejos = f + d >= per; X, Y, e = (x + dx, y + dy, crece) if lejos else (x, y, 1.); g, cen = lu.L.group(), lu.L.group(); o = k.la.put(GLOWS, X, Y, .05, .05, (0, 0, 0), gr=k.gr + [g, cen]); o['135'] = '1'; q = k.sub(gr=[g])
        for j in range(4): a, b = r.uniform(-.6, .6) * R * e, r.uniform(-.4, .4) * R * e; q.la.glow(X + a, Y + b, R * e * r.uniform(.9, 1.4), R * e * r.uniform(.7, 1.1), sc1(c, r.uniform(.7, 1.4)), ch=lu.ve(op), zo=k.z + i, gr=q.gr, hd=j > 1)
        ciclo(lu, per, [(f, 901, mov_(g, dx, dy, d, 0)), (f, 2067, esc_(g, cen, crece, crece, d, 0)), (f, 1007, alf_(g, 1, .06)), ((f + d * .5) % per, 1007, alf_(g, 0, d * .45)), ((f + d) % per, 2067, esc_(g, cen, crece, crece, 0, 0, True)), ((f + d) % per, 901, mov_(g, -dx, -dy, 0, 0))], t0, t1)
def flama(lu, k, x, y, L_, w, n=3, seed=1, t0=None, t1=None, ang=180):
    """fuego que sopla para un lado (ang: hacia donde): lenguas translucidas con el centro casi blanco."""
    r = random.Random(seed); u = (math.cos(math.radians(ang)), math.sin(math.radians(ang))); v = (-u[1], u[0]); P = lambda a, b: (x + u[0] * a + v[0] * b, y + u[1] * a + v[1] * b); halo(lu, k, *P(L_ * .35, 0), L_ * 1.1, w * 1.9, (1, .40, .10), .42)
    for i in range(n):
        b0 = (i - (n - 1) / 2) * w / n * .8; g, cen = lu.L.group(), lu.L.group(); o = k.la.put(GLOWS, *P(0, b0), .05, .05, (0, 0, 0), gr=k.gr + [g, cen]); o['135'] = '1'; l = L_ * r.uniform(.75, 1.05) * (1 if i == n // 2 else .78); ww = w / n * 1.7; q = k.sub(gr=[g])
        for j, (a, c, vv) in enumerate(((1, (1, .26, .02), .58), (.80, (1, .46, .05), .76), (.56, (1, .72, .20), .76))): q.la.tri(P(-ww * a * .1, b0 - ww * a * .5), P(l * a, b0 + r.uniform(-.25, .25) * ww), P(-ww * a * .1, b0 + ww * a * .5), c, ch=lu.ve(vv), zo=k.z + 1 + j, gr=q.gr)
        q.la.glow(*P(l * .22, b0), l * .46, ww * .55, (1, .80, .36), rot=-ang, ch=lu.ve(.76), zo=k.z + 5, gr=q.gr); q.la.glow(*P(l * .10, b0), l * .24, ww * .34, (1, .97, .82), rot=-ang, ch=lu.ve(.76), zo=k.z + 6, gr=q.gr)
        d = (.20, .2667, .1667)[i % 3]; e = r.uniform(1.2, 1.4); sx, sy = (e, .92) if abs(u[0]) > .7 else (.92, e); ciclo(lu, d * 2, [(0, 2067, esc_(g, cen, sx, sy, d, 1)), (d, 2067, esc_(g, cen, sx, sy, d, 1, True))], t0, t1)
