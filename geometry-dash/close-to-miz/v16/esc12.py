"""esc12.py: la caida a la Tierra (112.4-114.3 s, dos tomas) y el campo inundado con las dos flechas (114.3-121.9 s): la de abajo es el reflejo de la de arriba."""
from esc11 import *
import itertools
CAL = [(241, 0), (241.5, 1), (242, 0), (242.5, 1), (243, 0), (243.5, 1), (244, 0), (244.5, 1), (244.75, .5), (245, 1), (245.5, 0), (246, 1), (246.5, 0), (247, 1), (247.25, .5), (247.5, 1), (248, 0), (248.5, 1), (249, 0), (249.5, 1), (250, 0), (250.5, 1), (251, 0), (251.5, 1), (251.75, .5), (252, 1), (252.5, 0), (253, 1), (253.5, 0), (254, 1), (254.25, .5), (254.5, 1), (255, 0), (255.5, 1), (256, 0)]        # que tan separadas del agua van las flechas (1 = 111 unidades). En los .5 cae el bajo
def cubo_en(lu, p, x, y, *g):
    """el cubo grande y facetado, con centro en (x, y) de la capa p. Devuelve su centro."""
    la = Lay(lu.L, (p.x0 + x, p.y0 + y), p.gr + list(g), zl=p.zl, ch=lu.ch); cubo3d(Tinta(la, p.z), []); return lu.punto(p.tinta(p.z), x, y, *g)
def caida1(sh, cam, M):
    """de lejos: la Tierra crece y el cubo se va encendido hacia ella."""
    L, T = sh.L, sh.T; t0, t1 = Bt(236), Bt(238); D_ = round(t1 - t0, 2); lu = Lugar(sh, cam, 'caida1', t0, t1); J = Juego(lu, M); p = Plano(lu, 0, -5, -999, ky=1.); k = p.tinta(-999)
    for x in (-420, 0, 420): k.la.rect(x, 0, 421, 420, (.016, .014, .022), zo=-999, gr=k.gr)
    for x, y, a, b, c, v, w in ((-240, 60, 330, 90, (.20, .10, .10), .42, 24), (60, 130, 300, 70, (.17, .10, .13), .42, 20), (-330, -100, 220, 110, (.06, .12, .13), .42, 0)): k.la.glow(x, y, a, b, c, rot=w, ch=lu.ve(v), zo=-998, gr=k.gr)
    estrellas(lu, p.tinta(-990), 90, 800, 380, seed=9, libre=((96, -40, 200, 190),)); sol_corazon(lu, p, -286, 112, 15, -960)
    g, gn = L.group(), L.group(); EX, EY = 96, -40; q = p.tinta(-900, gr=[g]); cen = lu.punto(q, EX, EY)
    for a, c, v in ((2.35, (.12, .20, .34), .42), (1.86, (.26, .42, .62), .42), (1.62, (.55, .72, .86), .58)): q.la.glow(EX - 3, EY + 4, 134 * a * .62, 134 * a * .62, c, ch=lu.ve(v), zo=-899, gr=q.gr)
    p.imagen('e_tierra', EX, EY, z=-880, ancho=0, poco=.3, gr=[g]); T.scale(t0 + .02, g, cen, 1.55, 1.55, D_, 3, 1.5)
    # el cubo: sale de junto a la camara y se hace chiquito; la cola de fuego apunta a donde venia
    p = Plano(lu, 0, 5, 20, ky=1.); g, ge, gq = L.group(), L.group(), L.group(); x0, y0, x1, y1 = -190, 96, 72, -22; ce = lu.punto(p.tinta(0), x0, y0, g, ge); an = math.degrees(math.atan2(y0 - y1, x0 - x1)); q = p.tinta(0, gr=[g, ge]); flama(lu, q, x0, y0, 78, 34, 4, 5, ang=an); halo(lu, q, x0, y0, 40, 40, (1, .55, .22), .58); cg = cubo_en(lu, p, x0, y0, g, ge, gq)
    T.rot(t0 + .02, gq, cg, 300, D_, 0, 0); T.scale(.07, ge, ce, 3.4, 3.4, 0); T.scale(t0 + .02, ge, ce, .10, .10, D_, 3, 1.6); T.move(t0 + .02, g, x1 - x0, y1 - y0, D_, 3, 1.35); T.shake(t0 + .5, 2, .4)
    for i, (a, b, l) in enumerate(((-120, 150, 60), (-20, 60, 44), (150, 120, 70), (-250, -30, 52), (250, 40, 40))): g = L.group(); q = p.tinta(-10, gr=[g]); q.la.glow(a, b, l, .8, (1, .86, .70), rot=-an, ch=lu.ve(.58), zo=-10, gr=q.gr); T.move(t0 + .02, g, -150, 68, D_, 0, 0)
    # el jugador va escondido, parado en un piso que no se ve, hasta que salen las flechas
    X = lambda b: L.x(Bt(b)); C = lu.cy; xt = X(236) + 8; J.salto_y(xt, C - 30, 14); J.modo(xt + 4, 'cubo', y=C, alto=14); J.solido(xt - 60, X(241) - 20, C - 75, C - 45); M.oculto.append((t0 - .01, Bt(241) - .005)); T.at(2899, t0, k162=1); T.at(2899, Bt(241) - .004, k162=-1); sh.velo(t1, .10, .20, (1, .62, .30), .92); return lu, J
def caida2(sh, cam, M):
    """de arriba: el campo se viene encima, con el cubo envuelto en fuego en medio."""
    L, T = sh.L, sh.T; t0, t1 = Bt(238), Bt(240); D_ = round(t1 - t0 - .02, 2); lu = Lugar(sh, cam, 'caida2', t0, t1); J = Juego(lu, M); xj = -lu.dx; r = lu.rnd; p = Plano(lu, 0, -5, -999, ky=1.); g = L.group(); cen = lu.punto(p.tinta(-999), xj, 0, g); p.imagen('k_mapa', xj + 34, 6, z=-999, ancho=0, poco=.3, gr=[g]); p.imagen('k_mapa2', xj, 4, z=-900, ancho=0, poco=.3, e=.36, gr=[g]); T.scale(t0 + .02, g, cen, 3.7, 3.7, D_, 3, 2.2); T.rot(t0 + .02, g, cen, 16, D_, 3, 1.4)
    q = p.tinta(-800, gr=[g]); gs = L.group(); s = q.sub(gr=[gs]); s.la.glow(xj, 0, 7, 7, (.03, .02, .02), ch=lu.ve(.76), zo=-800, gr=s.gr)                                                                  # su sombra
    for i, (a, b) in enumerate(((0, .52), (.20, .50), (.40, .46), (.10, .60))):                    # nubes que pasan junto a la camara
        gc = L.group(); q = p.tinta(-700 + i * 10, gr=[gc]); ce = lu.punto(q, xj, 0)
        for j in range(5):
            f = math.radians(j * 72 + i * 41); R = 62 + r.uniform(-8, 16); x, y = xj + R * 1.5 * math.cos(f), R * math.sin(f)
            for u, v, w, cc in ((0, 0, 1, (.98, .90, .82)), (.6, .25, .8, (.90, .80, .74)), (-.5, -.3, .8, (.74, .66, .66)), (.1, -.5, .7, (.66, .60, .62))): q.la.glow(x + u * 26, y + v * 20, 30 * w, 20 * w, cc, ch=lu.ve(.58), zo=-700 + i * 10, gr=q.gr, hd=v < 0)
        T.scale(.07, gc, ce, .30, .30, 0); T.alpha(.06, gc, 0, 0); T.alpha(t0 + a, gc, .9, .12); T.scale(t0 + a, gc, ce, 13, 13, b, 3, 2.4); T.alpha(t0 + a + b - .16, gc, 0, .15)
    p = Plano(lu, 0, 5, 20, ky=1.); ge, gq, gr_ = L.group(), L.group(), L.group(); q = p.tinta(0, gr=[ge]); ce = lu.punto(q, xj, 0)
    for i in range(30):                                                                          # plasma que se abre hacia la camara: lenguas suaves, sin picos
        f = math.radians(i * 12 + r.uniform(-5, 5)); l = r.uniform(26, 52) * (1.25 if i % 3 == 0 else 1); u, v = math.cos(f), math.sin(f); s = q.sub(gr=[gr_]); [s.la.glow(xj + u * (13 + l * m * .62), v * (13 + l * m * .62), l * m, w, c, rot=-math.degrees(f), ch=lu.ve(vv), zo=n, gr=s.gr, hd=n == 0 and i % 2) for n, (m, w, c, vv) in enumerate(((1, 7.5, (1, .30, .05), .58), (.66, 5., (1, .62, .20), .58)))]
    for R, c, v in ((64, (1, .36, .08), .42), (40, (1, .62, .24), .58), (27, (1, .90, .66), .76)): q.la.glow(xj, 0, R, R, c, ch=lu.ve(v), zo=3, gr=q.gr)
    cg = cubo_en(lu, p, xj, 0, ge, gq); T.rot(t0 + .02, gq, cg, -200, D_, 0, 0); T.scale(.07, ge, ce, 3.0, 3.0, 0); T.scale(t0 + .02, ge, ce, 1.25 / 3, 1.25 / 3, D_, 2, 1.6); ciclo(lu, .13333, [(0, 2067, esc_(gr_, ce, 1.18, 1.18, .0667, 1)), (.0667, 2067, esc_(gr_, ce, 1.18, 1.18, .0667, 1, True))]); T.shake(t0 + .15, 2, .4); T.shake(t0 + .55, 4, .4)
    return lu, J
def salpica(lu, p, t, x, C, s=1., z=-150):
    """el agua que brinca donde entra o sale una flecha."""
    L, T = lu.L, lu.T; g, ga, gb, gd = (L.group() for _ in range(4)); k = p.tinta(z, gr=[g]); ce = lu.punto(k, x, C, ga); q = k.sub(gr=[ga]); T.alpha(.06, g, 0, 0); T.alpha(t, g, 1, .02); T.alpha(t + .16, g, 0, .34)
    q.la.glow(x, C, 20 * s, 3.2 * s, (1, .92, .80), ch=lu.ve(.76), zo=z, gr=q.gr); q.la.glow(x, C, 34 * s, 5 * s, (1, .80, .58), ch=lu.ve(.42), zo=z, gr=q.gr); T.scale(t, ga, ce, 3.0, 1.3, .45, 2, 2)
    for i in range(12):                                                                          # corona: hilos de agua que nacen en la orilla del circulo y sus gotas
        a = math.radians(38 + 104 * (i + .5) / 12); q = k.sub(gr=[gb if i % 2 else gd]); l = (10 + 6 * (i * 5 % 4)) * s; u, v = math.cos(a), math.sin(a); X, Y = x + (i - 5.5) * 1.7 * s, C
        for sg in (1, -1): c = (1, .95, .88) if sg > 0 else (.86, .74, .60); q.la.tri((X - 1.5 * s, Y), (X + 1.5 * s, Y), (X + l * u, Y + sg * l * v), c, ch=lu.ve(.76), zo=z + 1, gr=q.gr, hd=sg < 0); i % 2 and q.la.disc(X + l * u * 1.25, Y + sg * l * v * 1.2, .8 * s, c, zo=z + 2, gr=q.gr, hd=sg < 0)
    c2, c3 = lu.punto(k, x, C, gb), lu.punto(k, x, C, gd); T.scale(.08, gb, c2, .5, .3, 0); T.scale(.08, gd, c3, .6, .25, 0); T.scale(t, gb, c2, 3.4, 5.6, .30, 2, 2.2); T.scale(t, gd, c3, 2.6, 7.6, .28, 2, 2.2)
def sauce(lu, J, x, y, z, seed=1, n=26, W=46):
    """ramas de sauce que cuelgan hasta y (altura sobre el agua) y se mecen con el aire, con su reflejo."""
    r = random.Random(seed); C = lu.cy; G = [lu.L.group() for _ in range(3)]; K = [J.p.tinta(z, gr=[g]) for g in G]; top = 206
    for i in range(n):
        f = i / (n - 1) * 2 - 1; at = i % 3 == 0; dx = f * W * (1 if not at else .8); tip = y + abs(f) ** 1.4 * 78 + (0 if i == n // 2 else r.uniform(4, 34)) + (14 if at else 0); q = K[i % 3]; b = (.60 if at else 1.) * r.uniform(.85, 1.2); c1 = sc1((.20, .27, .085), b); c2 = sc1((.46, .47, .15), b); zz = z + (0 if at else 4 + i % 3 * 3); X0, X1 = x + dx * 1.05, x + dx; w = r.uniform(3.4, 5.4)
        for sg in (1, -1):
            if sg < 0 and i % 2: continue
            d1, d2 = (c1, c2) if sg > 0 else (sc1(c1, .72), sc1(c2, .55)); Y = lambda v: C + sg * v; q.la.tri((X0 - w, Y(top)), (X0 + w, Y(top)), (X1, Y(tip)), d1, zo=zz, gr=q.gr); q.la.tri((X0 + w * .1, Y(top)), (X0 + w, Y(top)), (X1 + .8, Y(tip + 12)), d2, zo=zz + 1, gr=q.gr, hd=sg < 0)
            for j in range(6 if sg > 0 else 3): v = tip + 3 + j * (15 if sg > 0 else 26) + r.uniform(-3, 3); m = 1 if (i + j) % 2 else -1; X = X1 + (X0 - X1) * (v - tip) / (top - tip); l = r.uniform(7, 11); q.la.tri((X - .9, Y(v + l * .75)), (X + .9, Y(v + l * .75)), (X + m * l * .5, Y(v - l * .3)), d2 if j % 2 else mez(d1, d2, .4), zo=zz + 2, gr=q.gr, hd=j > 2)
    for i, g in enumerate(G): mece(lu, g, (3.4, -2.6, 3.)[i], 0, 1.90476, fase=i * .5 + seed % 2 * .3)
    return [(-9, 9, 0, 34), (-19, 19, 34, 74), (-32, 32, 74, 190 - y)]
def rotor(lu, J, x, y, R, z, ta, tb):
    """aspas del papalote (y las de su reflejo, al reves)."""
    C = lu.cy
    for sg in (1, -1):
        g = lu.L.group(); k = J.p.tinta(z, gr=[g]); Y = C + sg * (y - C); ce = lu.punto(k, x, Y); f = 1 if sg > 0 else .55
        for i in range(9): a = math.radians(i * 40); u, v = math.cos(a), math.sin(a); w = .20; k.la.tri((x + R * .2 * u, Y + R * .2 * v), (x + R * (u - v * w), Y + R * (v + u * w)), (x + R * (u + v * w), Y + R * (v - u * w)), sc1((.84, .78, .68) if i % 3 else (.80, .24, .14), f), zo=z, gr=k.gr)
        k.la.disc(x, Y, R * .2, sc1((.42, .26, .16), f), zo=z + 1, gr=k.gr); lu.T.rot(ta, g, ce, -sg * round(210 * (tb - ta)), round(tb - ta, 2), 0, 0)
def campo(sh, cam, M):
    L, T = sh.L, sh.T; X = lambda b: L.x(Bt(b)); t0, t1 = Bt(240), Bt(256); lu = Lugar(sh, cam, 'campo', t0, t1); C = lu.cy; J = Juego(lu, M); r = lu.rnd
    # ---- cielo, sol y su camino de luz en el agua
    p = Plano(lu, 0, -5, -999, ky=1.); p.imagen('k_cielo', 0, 7.5, z=-999, ancho=0, poco=.25); k = p.tinta(-960); SX, SY = 250, 100; gs = L.group(); q = k.sub(gr=[gs])
    for a, c, v in ((150, (1, .52, .20), .30), (74, (1, .66, .32), .42), (34, (1, .84, .56), .58)): q.la.glow(SX, SY, a, a * .8, c, ch=lu.ve(v), zo=-960, gr=q.gr)
    k.la.disc(SX, SY, 11.5, (1, .95, .80), zo=-959, gr=k.gr); ciclo(lu, BEAT * 2, [(0, 1007, alf_(gs, 1, .08)), (.10, 1007, alf_(gs, .72, .70))])
    G = [L.group() for _ in range(5)]
    for i in range(64): f = r.random() ** .8; y = -16 - 156 * f; w = (3 + 15 * f) * r.uniform(.6, 1.3); q = k.sub(gr=[G[i % 5]]); q.la.glow(SX + r.gauss(0, 7 + 15 * f), y, w, .9 + 2.4 * f, (1, .80, .50), ch=lu.ve(.58), zo=-958, gr=q.gr, hd=i % 3 == 0)
    for i, g in enumerate(G): u = i * .19; ciclo(lu, .95238, [(u, 1007, alf_(g, .15, .22)), ((u + .42) % .95238, 1007, alf_(g, 1, .30))])
    bandada = [(0, 0, .8), (-16, 7, .7), (-17, -8, .72), (-33, 13, .64), (-34, -14, .66)]; aves(lu, p, [(-250 + x, 96 + y, e) for x, y, e in bandada], -950, 250, 26, (.16, .12, .12)); aves(lu, p, [(-250 + x, -90 - y, e) for x, y, e in bandada], -950, 250, -26, (.13, .11, .10))
    p = Plano(lu, .05, -5, -940, ky=1.); p.imagen('k_lejos', 0, 6.7, z=-940, ancho=0, poco=.3)
    p = Plano(lu, .12, -5, -900, ky=1.)
    for x, e in ((-250, 1.), (-30, .8), (170, 1.1), (330, .75)):                                 # generadores de viento, con su reflejo
        for sg in (1, -1):
            g = L.group(); k = p.tinta(-900); H = 92 * e; c = (.93, .82, .70) if sg > 0 else (.44, .38, .32); y = lambda v: 6 + sg * v; k.la.tri((x - 1.9 * e, y(0)), (x + 1.9 * e, y(0)), (x, y(H)), c, zo=-900, gr=k.gr); q = k.sub(gr=[g]); ce = lu.punto(q, x, y(H)); [q.la.tri((x + 1.5 * e * math.cos(a + 1.6), y(H) + 1.5 * e * math.sin(a + 1.6)), (x + 1.5 * e * math.cos(a - 1.6), y(H) + 1.5 * e * math.sin(a - 1.6)), (x + 37 * e * math.cos(a), y(H) + 37 * e * math.sin(a)), c, zo=-899, gr=q.gr) for a in (math.radians(20 + x % 90 + 120 * i) for i in range(3))]; q.la.disc(x, y(H), 2.2 * e, c, zo=-898, gr=q.gr); T.rot(t0 + .02, g, ce, -sg * 560, round(t1 - t0, 2), 0, 0)
    p = Plano(lu, .36, -5, -800, ky=1.); [p.imagen('k_medio', x, 3.75, z=-800, ancho=300, poco=.35, espejo=e) for x, e in ((-430, False), (648, True))]
    # humo de la chimenea de la casa y su gente no: solo el humo
    k = p.tinta(-790); vapor(lu, k, -430 + 604 - 90, 108, 60, 9, 4, (.80, .66, .56), .30, 1.90476, 3, 26)
    # ---- piel del agua: brillos anchos que respiran, sin rayas
    k = Plano(lu, 0, -3, -600, ky=1.).tinta(-600); G = [L.group() for _ in range(4)]
    for i in range(26): f = r.random(); y = -10 - 158 * f; q = k.sub(gr=[G[i % 4]]); q.la.glow(r.uniform(-390, 390), y, 40 + 60 * f, 2 + 6 * f, ((1, .78, .56), (.10, .10, .10))[i % 3 == 0], ch=lu.ve(.12 if i % 3 else .20), zo=-600, gr=q.gr, hd=i % 2)
    for i, g in enumerate(G): mece(lu, g, 26 * (-1) ** i, 0, 1.90476, fase=i * .4)
    [k.la.glow(x, -196, 300, 70, (.05, .045, .04), ch=lu.ve(.58), zo=-590, gr=k.gr) for x in (-260, 0, 260)]
    # ---- el golpe: crater, polvo, tierra que vuela y el cubo que rebota hasta el agua
    x0 = X(240); J.p.imagen('k_orilla', x0 - 150, C, z=-330, ancho=230, poco=.35); k = J.p.tinta(-320); llama(lu, k, x0 - 12, C + 20, 34, 44, 3, 3); llama(lu, k, x0 + 34, C + 14, 20, 20, 2, 8); humo(lu, J.p.tinta(-345), x0, C + 24, 5, 26, -90, 210, (.16, .13, .12), .58, 1.42857, 5, t0 + .02, t0 + 2.4, 2.8)
    for i, (dx, dy, s) in enumerate(((-190, 40, 2.6), (170, 36, 2.6), (-90, 130, 2.9), (80, 140, 2.9), (0, 176, 2.4))):         # polvo que se abre
        g, h = L.group(), L.group(); q = J.p.tinta(-180 + i, gr=[g, h]); ce = lu.punto(q, x0, C + 18); [q.la.glow(x0 + r.uniform(-22, 22), C + 18 + r.uniform(-8, 14), r.uniform(26, 40), r.uniform(20, 30), sc1((.52, .38, .27), r.uniform(.7, 1.25)), ch=lu.ve(.58), zo=-180 + i, gr=q.gr, hd=j > 2) for j in range(5)]; T.scale(t0 + .02, g, ce, s, s, .9, 2, 2.4); T.move(t0 + .02, h, dx, dy, .95, 2, 2.4); T.alpha(t0 + .30, h, 0, .75)
    for i in range(6):                                                                          # terrones con su parabola
        g, ga = L.group(), L.group(); q = J.p.tinta(-170, gr=[g, ga]); a = (-1, 1)[i % 2]; vx, h = a * (50 + 38 * (i // 2)) + 10, 150 - 34 * (i // 2); ce = lu.punto(q, x0, C + 20)
        for j in range(4): x, y, R = x0 + r.uniform(-20, 20), C + 20 + r.uniform(-8, 16), r.uniform(2.5, 6.5); c = sc1((.30, .19, .12), r.uniform(.6, 1.4)); q.la.tri((x - R, y - R * .5), (x + R * .8, y - R * .7), (x + R * .2, y + R), c, zo=-170, gr=q.gr); q.la.tri((x + R * .8, y - R * .7), (x + R * .2, y + R), (x + R * 1.2, y + R * .3), sc1(c, 1.7), zo=-169, gr=q.gr, hd=j > 1)
        T.move(t0 + .02, g, vx, h, .30, 2, 2); T.move(t0 + .33, g, vx, -h - 26, .34, 3, 2); T.rot(t0 + .02, ga, ce, a * 90, .65, 0, 0); T.alpha(t0 + .62, ga, 0, .05)
    p = Plano(lu, 0, 5, 20, ky=1., tb=Bt(241) + .1); g, gq, gx = L.group(), L.group(), L.group(); xj = -lu.dx; cg = cubo_en(lu, p, xj, 22, g, gq, gx); q = p.tinta(0, gr=[g, gx]); halo(lu, q, xj, 22, 44, 44, (1, .56, .24), .58); b = BEAT / 2; T.move(t0 + .02, g, 0, 74, round(b, 3), 2, 2); T.move(t0 + .03 + b, g, 0, -96, round(b - .03, 3), 3, 2); T.rot(t0 + .02, gq, cg, 270, round(BEAT - .02, 2), 0, 0); T.alpha(Bt(241) - .01, gx, 0, 0); T.shake(t0, 7, .55)
    # ---- las dos flechas: salen juntas del agua
    M.dual.append((Bt(241), Bt(256), C)); M.S.extend((X(241), X(256), a, b) for a, b in ((C + 136, C + 190), (C - 190, C - 136))); xs = X(241); J.salto_y(xs, C, 16); J.modo(xs + 2, 'onda', y=C, alto=16); D2 = dict(k128=1, k129=16, k111=1, k511=1, k64=1, k67=1); J.obj(286, xs + 4, C, **D2); J.obj(287, X(255.94), C, **D2)
    PI = itertools.cycle(('k_espanta', 'k_pacas', 'k_tractor', 'k_molino', 'k_girasol', 'k_caseta', 'k_tocon', 'k_espanta', 'k_tractor', 'k_pacas', 'k_caseta', 'k_girasol', 'k_molino', 'k_tocon', 'k_espanta', 'k_pacas')); CU = itertools.cycle(('sauce', 'k_gancho', 'k_canasta', 'k_panal', 'sauce', 'k_columpio', 'k_canasta', 'sauce', 'k_gancho', 'sauce', 'k_columpio', 'k_panal', 'sauce', 'k_canasta', 'sauce', 'k_panal', 'k_columpio', 'k_gancho')); PASO = L.x(Bt(243)) - L.x(Bt(242.5)); vis = {}
    for i in range(1, len(CAL) - 1):
        (_, a), (b, c), (_, d) = CAL[i - 1:i + 2]; x = X(b); h = c * PASO
        if c > a:                                                                              # se abren: hay que librar algo que esta parado en el agua
            n = 'k_tocon' if c < .9 else next(PI); esp = vis.get(n, 0) % 2 == 1; vis[n] = vis.get(n, 0) + 1; H = piezas(n)[2]['hit']; e = min(1., (h - HUE) / max(max(abs(q[0]), abs(q[1])) + q[3] for q in H)); ex = 0
            J.p.imagen(n, x + ex, C, z=-300 + (i % 3) * 25, ancho=0, poco=.35, e=e, espejo=esp)
            for u, v, y0, y1 in H:
                u, v = (-v, -u) if esp else (u, v); a_, b_ = ex + u * e, ex + v * e
                if b_ - a_ > 3: [J.mortal(x + a_, x + b_, *sorted((C + sg * y0 * e, C + sg * y1 * e))) for sg in (1, -1)]
            if n == 'k_molino': rotor(lu, J, x + (0 if not esp else 0), C + 75 * e, 14 * e, -240, Bt(b - 1.6), Bt(b + 1.2))
        else:                                                                                  # se juntan: pasan debajo de algo colgado
            n = next(CU)
            if n == 'sauce':
                y = h + HUE + 9; [J.mortal(x + u, x + v, *sorted((C + sg * (y + y0), C + sg * (y + y1)))) for u, v, y0, y1 in sauce(lu, J, x, y, -310 + (i % 3) * 25, i) for sg in (1, -1)]; c == 0 and salpica(lu, J.p, Bt(b), x, C, .9); continue
            esp = vis.get(n, 0) % 2 == 1; vis[n] = vis.get(n, 0) + 1; g = L.group(); y = h + max(max(abs(q[0]), abs(q[1])) - q[2] for q in piezas(n)[2]['hit']) + HUE; z = -310 + (i % 3) * 25; J.p.imagen(n, x, C + y + 73, z=z, ancho=0, poco=.35, espejo=esp, gr=[g]); J.p.imagen(n + '_r', x, C - y - 73, z=z, ancho=0, poco=.4, espejo=esp, gr=[g]); mece(lu, g, 2.5, 0, 1.90476, fase=(i * .37) % 1.8)
            for u, v, y0, y1 in piezas(n)[2]['hit']: u, v = (-v, -u) if esp else (u, v); y0 + y < 182 and [J.mortal(x + u, x + v, *sorted((C + sg * (y + y0), C + sg * (y + y1)))) for sg in (1, -1)]
            if c == 0: salpica(lu, J.p, Bt(b), x, C, .9)
            if n == 'k_panal': k = J.p.tinta(z + 5); ga = L.group(); q = k.sub(gr=[ga]); [q.la.disc(x + r.uniform(-26, 26), C + y + r.uniform(4, 44), 1.1, (.10, .07, .03) if j % 2 else (.95, .66, .16), zo=z + 5, gr=q.gr) for j in range(9)]; ciclo(lu, .47619, [(0, 901, mov_(ga, 7, 5, .11905, 1)), (.11905, 901, mov_(ga, -9, 3, .11905, 1)), (.2381, 901, mov_(ga, -5, -7, .11905, 1)), (.35714, 901, mov_(ga, 7, -1, .11905, 1))])
    salpica(lu, J.p, Bt(241), xs, C, 1.7); T.shake(Bt(241), 3, .2); sh.velo(t0, .03, .34, (1, .97, .90), 1.); return lu, J
HUE = 38.                                                                                         # hueco (en vertical) entre el camino ideal y lo que mata
