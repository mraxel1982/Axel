"""urbe17.py: ciudad de noche dibujada pieza por pieza (caras, pretiles, tinacos, antenas y cada ventana con su luz) y agua con los reflejos rotos en rayas acostadas."""
from vida17 import *
mz = lambda a, b, k: tuple(u + (v - u) * k for u, v in zip(a, b))
CAL = [(1, .80, .46), (1, .86, .60), (1, .72, .36), (.96, .92, .82), (.80, .88, 1), (1, .64, .30)]
def edificios(lu, pl, X0, X1, y0, alto, col, z, rnd, Ve=None, w=(16, 38), aire=(.12, .10, .09), bruma=.2, lit=.34, maxv=22, luna=236, sueltas=.5, base=True, celda=(3.5, 4.0), luces=None, hueco=0.):
    """una fila de edificios de X0 a X1 con los pies en y0. alto(x) -> (min, max). Devuelve [(x, techo)]. luces: lista donde se apunta cada ventana (para el reflejo)."""
    k = pl.tinta(z); R = k.la.rect; x = X0; T_ = []; luces = [] if luces is None else luces
    while x < X1:
        W = rnd.uniform(*w); a, b = alto(x + W / 2); H = rnd.uniform(a, b); cx = x + W / 2; c = mz(rnd.choice(col), aire, bruma); s = rnd.uniform(.85, 1.15); c = tuple(v * s for v in c); osc = tuple(v * .52 for v in c); cla = tuple(min(1, v * 1.5 + .012) for v in c); sd = -1 if cx > 0 else 1; sw = min(7.5, 1.6 + abs(cx) * .016) * min(1, H / 30); zz = z + rnd.randrange(3) * 5
        lc = osc if (luna - cx) * sd < 0 else mz(c, cla, .5); R(cx, y0 + H / 2, W, H, c, zo=zz, gr=k.gr); R(cx + sd * (W + sw) / 2, y0 + (H - 1) / 2, sw + .3, H - 1, lc, zo=zz, gr=k.gr)
        if base: k.la.put(LIN, cx + sd * sw / 2, y0 + H * .28, (W + sw) / 30, H * .56 / 30, mz(aire, (.62, .40, .20), .35), ch=lu.ve(.42), zo=zz + 1, gr=k.gr, hd=True)
        R(cx, y0 + H - .4, W + .8, 1.0, cla, zo=zz + 3, gr=k.gr); top = y0 + H; e = rnd.random()
        if e < .34 and H > 40: h2 = H * rnd.uniform(.10, .20); w2 = W * rnd.uniform(.5, .74); R(cx, top + h2 / 2, w2, h2, c, zo=zz, gr=k.gr); R(cx + sd * (w2 / 2 + sw * .35), top + h2 / 2, sw * .7, h2, lc, zo=zz, gr=k.gr); R(cx, top + h2, w2 + .6, .9, cla, zo=zz + 1, gr=k.gr); top += h2
        elif e < .62: R(cx - W * .2, top + 1.6, W * .30, 3.2, osc, zo=zz, gr=k.gr); R(cx + W * .22, top + 1.1, W * .2, 2.2, mz(osc, c, .5), zo=zz, gr=k.gr, hd=True)
        elif e < .74: q = cx + W * rnd.uniform(-.25, .25); R(q, top + 4.6, 4.6, 4.2, osc, zo=zz, gr=k.gr); k.la.tri((q - 2.7, top + 6.7), (q, top + 8.6), (q + 2.7, top + 6.7), osc, zo=zz, gr=k.gr); R(q, top + 1.3, 3.4, 2.6, tuple(v * .7 for v in osc), zo=zz, gr=k.gr)
        if H > 52 and rnd.random() < .55: m = rnd.uniform(8, 19); R(cx, top + m / 2, .7, m, osc, zo=zz, gr=k.gr); T_.append((cx, top + m, 1))
        else: T_.append((cx, top, 0))
        cw, ch = celda; nc, nf = max(2, int((W - 2.4) / cw)), max(2, int((H - 4) / ch)); px_ = (W - 2.4) / nc; py = (H - 4) / nf; est = rnd.random(); p = lit * rnd.uniform(.35, 1.35); V = []; b0 = rnd.choice(CAL)
        for i in range(1, nc, 2 if nc > 5 else 1): R(x + 1.2 + i * px_, y0 + H / 2, .55, H - 3, osc, zo=zz + 2, gr=k.gr, hd=True)
        if est < .30:                                                          # oficinas: pisos corridos
            for j in range(nf):
                if rnd.random() < p * 1.1: a_ = rnd.randrange(nc); l = min(nc - a_, rnd.randrange(2, nc + 1)); V.append((x + 1.2 + (a_ + l / 2) * px_, y0 + 2.6 + (j + .5) * py, l * px_ - 1.0, py * .46))
        else:                                                                  # viviendas: ventana por ventana
            for j in range(nf):
                for i in range(nc):
                    if rnd.random() < p * .62: V.append((x + 1.2 + (i + .5) * px_, y0 + 2.6 + (j + .5) * py, min(2.4, px_ * .56), py * .50))
        rnd.shuffle(V)
        for v in V[:maxv]:
            f = rnd.uniform(.50, 1.0); q = rnd.choice(CAL) if rnd.random() < .35 else b0; q = tuple(min(1, u * f) for u in mz(q, aire, bruma * .55)); G = None
            if Ve and rnd.random() < .24: G = [Ve.g[rnd.randrange(len(Ve.g))]]
            R(*v, q, zo=zz + 4, gr=k.gr + (G or []), hd=rnd.random() < .42); luces.append((v[0], v[1] - y0, q, v[2] * f))
        x += W + (rnd.uniform(0, hueco) if hueco else -rnd.uniform(0, 2.5))
    return T_
def orilla(lu, pl, X0, X1, y0, z, rnd, luces):
    """la orilla de enfrente: muelle bajo, arboles redondos y faroles."""
    k = pl.tinta(z); R = k.la.rect
    for a in np.arange(X0, X1, 260): R(a + 130, y0 + .6, 260.5, 3.4, (.050, .043, .040), zo=z + 12, gr=k.gr); R(a + 130, y0 + 2.4, 260.5, .7, (.13, .105, .082), zo=z + 13, gr=k.gr)
    x = X0
    while x < X1:
        x += rnd.uniform(9, 24); r = rnd.uniform(2.6, 4.6); c = rnd.choice([(.030, .040, .024), (.040, .046, .026), (.026, .032, .024)]); k.la.disc(x, y0 + 1.6 + r, r * 1.15, c, ry=r, zo=z + 11, gr=k.gr); k.la.disc(x + r * .7, y0 + 1.2 + r * .8, r * .8, tuple(v * .75 for v in c), zo=z + 11, gr=k.gr, hd=True); k.la.disc(x - r * .3, y0 + 2.4 + r * 1.2, r * .55, tuple(v * 1.7 for v in c), zo=z + 12, gr=k.gr, hd=True)
    x = X0 + 10
    while x < X1: R(x, y0 + 4.4, .6, 5, (.03, .028, .026), zo=z + 14, gr=k.gr); k.la.disc(x, y0 + 7.3, .95, (1, .84, .52), zo=z + 15, gr=k.gr); halo(lu, k.sub(z=z + 14), x, y0 + 7, 7, 7, (.9, .60, .26), .4, hd=True); luces.append((x, 7, (1, .74, .38), 5)); luces.append((x, 7, (1, .74, .38), 5)); x += rnd.uniform(24, 34)
def agua(lu, pl, luces, y0, y1, z, rnd, nq=300, nm=220, ancho=1200, fondo=(.050, .049, .058), orilla_=(.220, .165, .125), grupos=5, columnas=(), per=1.90476, cielo=(.100, .088, .090)):
    """agua de y0 (horizonte) a y1. Cada luz de enfrente deja su columna de rayas acostadas, mas anchas y separadas mientras mas cerca; unas quietas y otras que se corren y parpadean."""
    k = pl.tinta(z); R = k.la.rect; h = y0 - y1; n = int(ancho / 300) + 1
    for i in range(n): x = -ancho / 2 + (i + .5) * ancho / n; R(x, (y0 + y1) / 2, ancho / n + .5, h, fondo, zo=z, gr=k.gr); k.la.put(LIN, x, y0 - 21, (ancho / n) / 30, 42 / 30, orilla_, rot=180, ch=lu.ve(.58), zo=z + 1, gr=k.gr); k.la.put(LIN, x, y0 - h * .4, (ancho / n) / 30, h * .8 / 30, cielo, rot=180, ch=lu.ve(.42), zo=z + 1, gr=k.gr)
    y_ = lambda p: y0 - 1 - (h - 2) * p; r = rnd
    for i in range(int(nq * .32)): p = r.random() ** .8; w = r.uniform(14, 34) * (.5 + 1.8 * p); c = fondo if i % 2 else mz(fondo, cielo, .9); c = tuple(v * (.45 if i % 2 else 1.1) for v in c); k.la.disc(r.uniform(-.5, .5) * ancho, y_(p), w, c, ry=.35 + 1.5 * p, zo=z + 2, gr=k.gr, hd=i % 2 == 0)
    def raya(i, q, zo, a0, a1, f, mv):
        lx, lh, c, w = r.choice(luces); p = min(1, r.random() ** 1.25 * 1.02); w = (r.uniform(a0, a1) + w * .5) * (.55 + 1.5 * p); v = f * (1 - .62 * p) * r.uniform(.6, 1.1); q.la.disc(lx + r.gauss(0, 1) * (1.2 + 10 * p), y_(p), w / 2, tuple(min(1, u * v) for u in c), ry=(.28 + 1.0 * p) * r.uniform(.8, 1.3), zo=zo, gr=q.gr, hd=i % 5 > 2)
    for i in range(int(nq * .68)): raya(i, k, z + 3 + i % 2, 6, 20, .46, False)
    for cx, w, c in columnas:
        for i in range(30): p = (i + r.random()) / 30; k.la.disc(cx + r.uniform(-.2, .2) * w * (1 + p), y_(p), w * r.uniform(.40, .62) * (1 + .3 * p), tuple(v * r.uniform(.7, 1.15) for v in c), ry=.9 + 1.7 * p, zo=z + 5, gr=k.gr, hd=i % 3 == 1)
    g = [lu.L.group() for _ in range(grupos)]
    for i in range(nm): raya(i, k.sub(gr=[g[i % grupos]]), z + 6 + i % 2, 3, 12, 1.0, True)
    for i, a in enumerate(g): f = i * per / grupos; ciclo(lu, per, [(f, 1007, alf_(a, .10, per * .3)), ((f + per * .5) % per, 1007, alf_(a, 1, per * .3)), (f, 901, mov_(a, 6, 0, per / 2, 1)), ((f + per / 2) % per, 901, mov_(a, -6, 0, per / 2, 1))])
    return g
