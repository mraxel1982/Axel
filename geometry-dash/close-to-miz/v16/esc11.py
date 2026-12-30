"""esc11.py: el espacio (106.7-112.4 s): el cubo sale del vidrio flotando entre asteroides, con el corazon como sol. Y la primera toma de la caida a la Tierra (112.4-113.3 s)."""
from esc10 import *
from vidrio import cubo3d
def corazon(n=36, k=1.):
    P = [(16 * math.sin(a) ** 3, 13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) for a in (2 * math.pi * i / n for i in range(n))]; return [(x * k / 16, (y + 2.4) * k / 16) for x, y in P]
def sol_corazon(lu, p, cx, cy, R, z, late=None):
    """el corazon de cristal como sol: facetas con volumen, nucleo encendido, corona, rayos y arcos de plasma. late: tiempos (s) de cada latido."""
    L, T = lu.L, lu.T; r = random.Random(4); k = p.tinta(z)
    for a, b, c, v in ((7.6, 5.2, (.62, .22, .12), .30), (4.6, 3.6, (.95, .36, .20), .30), (2.9, 2.5, (1, .46, .30), .42), (1.9, 1.75, (1, .62, .46), .42)): k.la.glow(cx, cy, R * a, R * b, c, ch=lu.ve(v), zo=z - 12, gr=k.gr)
    gy, ce = L.group(), lu.punto(k, cx, cy)
    for i in range(9): a = i * 40 + r.uniform(-9, 9); l = R * r.uniform(2.3, 3.6); k.sub(gr=[gy]).la.glow(cx, cy, l, R * .10, (1, .74, .52), rot=a, ch=lu.ve(.30), zo=z - 9, gr=k.gr + [gy], hd=i % 2)
    T.rot(lu.t0 + .02, gy, ce, 26, round(lu.t1 - lu.t0, 2), 0, 0)
    g = L.group(); q = k.sub(gr=[g]); ce2 = lu.punto(q, cx, cy); n = 28; O = corazon(n, R); I = corazon(n, R * .74); J = corazon(n // 2, R * .38); alto = lambda f: math.sqrt(max(0, 1 - f * f)); Lz = np.array([-.42, .62, .66]); Lz = Lz / np.linalg.norm(Lz); fac = [L.group() for _ in range(5)]
    def cara(A, B, C, fa, fb, fc):
        P = [np.array([A[0], A[1], R * .85 * fa]), np.array([B[0], B[1], R * .85 * fb]), np.array([C[0], C[1], R * .85 * fc])]; N = np.cross(P[1] - P[0], P[2] - P[0]); N = N / max(1e-6, np.linalg.norm(N)); N = N if N[2] > 0 else -N; d = max(0, float(N @ Lz)); s = d ** 9; m = (fa + fb + fc) / 3; e = .10 + .58 * d + .42 * m + r.uniform(-.09, .09); c = mez((.30, .008, .035), (.94, .07, .12), min(1, e * 1.15)); c = mez(c, (1, .46, .34), max(0, e - .62) * 1.5); c = mez(c, (1, .93, .84), min(1, s * 1.1)); return tuple(min(1, max(0, v)) for v in c)
    def pon(A, B, C, *f): c = cara(A, B, C, *f); q.la.tri(*[(cx + v[0], cy + v[1]) for v in (A, B, C)], c, zo=z, gr=q.gr); return c
    h1, h2, h3 = 0., .60, .93; q.la.disc(cx, cy, R * .5, (.80, .06, .10), zo=z - 1, gr=q.gr)
    for i in range(n): a, b = i, (i + 1) % n; pon(O[a], O[b], I[a], h1, h1, h2); pon(O[b], I[b], I[a], h1, h2, h2)
    for i in range(n // 2): a, b, c = 2 * i, 2 * i + 1, (2 * i + 2) % n; u, v = J[i], J[(i + 1) % (n // 2)]; pon(I[a], I[b], u, h2, h2, h3); pon(I[b], I[c], v, h2, h2, h3); pon(I[b], u, v, h2, h3, h3); pon(u, v, (0, R * .05), h3, h3, 1.)
    q.la.glow(cx, cy + R * .05, R * .62, R * .55, (1, .80, .62), ch=lu.ve(.58), zo=z + 3, gr=q.gr); q.la.glow(cx, cy + R * .06, R * .30, R * .27, (1, .97, .88), ch=lu.ve(.76), zo=z + 4, gr=q.gr); q.la.glow(cx - R * .46, cy + R * .52, R * .17, R * .09, (1, .96, .92), rot=38, ch=lu.ve(.76), zo=z + 5, gr=q.gr); q.la.glow(cx + R * .50, cy + R * .58, R * .11, R * .06, (1, .92, .88), rot=-30, ch=lu.ve(.58), zo=z + 5, gr=q.gr)
    for i in range(20): j = r.randrange(n); a, b, c = I[j], I[(j + 1) % n], J[(j // 2) % (n // 2)]; f = q.sub(gr=[fac[i % 5]]); f.la.tri(*[(cx + v[0] * .97, cy + v[1] * .97) for v in (a, b, c)], (1, .80, .70), ch=lu.ve(.30), zo=z + 2, gr=f.gr)
    for i, a in enumerate(fac): u = i * 1.90476 / 5; ciclo(lu, 1.90476, [(u, 1007, alf_(a, 1, .10)), ((u + .12) % 1.90476, 1007, alf_(a, .05, .45))])
    for i, (a0, e, l) in enumerate(((58, 1.05, .52), (158, 1.0, .40), (-38, .98, .46), (232, 1.0, .34))):           # arcos de plasma en la orilla
        a = math.radians(a0); bx, by = cx + math.cos(a) * R * .93, cy + math.sin(a) * R * .80; ga = L.group(); f = k.sub(gr=[ga]); w = R * .20; u = (math.cos(a), math.sin(a)); v = (-u[1], u[0]); pt = [(bx + v[0] * w * math.cos(t) + u[0] * R * l * math.sin(t), by + v[1] * w * math.cos(t) + u[1] * R * l * math.sin(t)) for t in (math.pi * j / 7 for j in range(8))]; [f.la.line(*A, *B, R * .11, (1, .40, .16), ch=lu.ve(.30), zo=z - 4, gr=f.gr) for A, B in zip(pt, pt[1:])]; [f.la.line(*A, *B, R * .035, (1, .80, .50), ch=lu.ve(.76), zo=z - 3, gr=f.gr) for A, B in zip(pt, pt[1:])]; c2 = lu.punto(f, bx, by); d = (.95238, 1.90476)[i % 2]; ciclo(lu, d * 2, [(0, 2067, esc_(ga, c2, 1.22, 1.22, d, 1)), (d, 2067, esc_(ga, c2, 1.22, 1.22, d, 1, True))]); ciclo(lu, d, [(0, 1007, alf_(ga, .55, d / 2)), (d / 2, 1007, alf_(ga, 1, d / 2))])
    for t in late or []: T.scale(t, g, ce2, 1.09, 1.09, .06, 3, 2); T.scale(t + .09, g, ce2, 1 / 1.09, 1 / 1.09, .30, 3, 2)
    return g
def estrellas(lu, k, n, W, H, seed=3, grupos=4, libre=()):
    """polvo de estrellas de colores reales que titilan; las grandes llevan destello en cruz."""
    r = random.Random(seed); G = [lu.L.group() for _ in range(grupos)]; m = 0
    while m < n:
        x, y = r.uniform(-W / 2, W / 2), r.uniform(-H / 2, H / 2)
        if any(math.hypot((x - a) / rx, (y - b) / ry) < 1 for a, b, rx, ry in libre): m += .2; continue
        c = r.choice(((1, .97, .92), (1, .90, .76), (.84, .90, 1), (1, .80, .62), (1, 1, 1))); s = r.random() ** 3; q = k.sub(gr=[G[int(m) % grupos]] if r.random() < .6 else []); R = .42 + 1.0 * s; q.la.disc(x, y, R, sc1(c, .55 + .45 * r.random()), zo=k.z, gr=q.gr, hd=int(m) % 3 == 1)
        if s > .62: q.la.glow(x, y, R * 6, R * 6, c, ch=lu.ve(.30), zo=k.z, gr=q.gr); [q.la.glow(x, y, a, b, c, ch=lu.ve(.58), zo=k.z + 1, gr=q.gr) for a, b in ((R * 9, R * .55), (R * .55, R * 9))]
        m += 1
    for i, g in enumerate(G): u = i * 1.42857 / grupos; ciclo(lu, 1.42857, [(u, 1007, alf_(g, .25, .30)), ((u + .5) % 1.42857, 1007, alf_(g, 1, .45))])
def piedra(k, x, y, R, sem, luz=(1., .74, .60), base=(.20, .165, .145), hd=False, zo=None):
    """asteroide chico de facetas: alumbrado desde arriba a la derecha."""
    r = random.Random(sem); n = 9 if R > 9 else 7; zo = k.z if zo is None else zo; P = [(R * r.uniform(.74, 1.1) * math.cos(a), R * r.uniform(.66, 1.0) * math.sin(a)) for a in (2 * math.pi * (i + r.uniform(-.2, .2)) / n for i in range(n))]; C = (R * r.uniform(-.2, .15), R * r.uniform(-.05, .25)); ln = (.72, .69)
    for i in range(n): A, B = P[i], P[(i + 1) % n]; mx, my = (A[0] + B[0]) / 2, (A[1] + B[1]) / 2; d = max(0, (mx * ln[0] + my * ln[1]) / (math.hypot(mx, my) or 1)); c = tuple(b * (.28 + .5 * r.random() * .4) + b * l * 2.6 * d ** 1.2 for b, l in zip(base, luz)); k.la.tri((x + A[0], y + A[1]), (x + B[0], y + B[1]), (x + C[0], y + C[1]), tuple(min(1, v) for v in c), zo=zo, gr=k.gr, hd=hd)
def roca(lu, J, n, x, y, e=1., espejo=False, z=-280, golpe=True, fase=0., poco=.35, mueve=2.5):
    """asteroide que flota (sube y baja apenas) con su golpe."""
    g = lu.L.group(); J.p.imagen(n, x, y, z=z, ancho=0, poco=poco, e=e, espejo=espejo, gr=[g], tono=lambda c, _: sc1(c, 1.18)); mueve and mece(lu, g, 0, mueve, 2.85714, fase=fase % 2.8)
    if golpe: [J.mortal(x + (-b if espejo else a) * e, x + (-a if espejo else b) * e, y + c * e, y + d * e) for a, b, c, d in piezas(n)[2]['hit']]
def meteoro(lu, J, n, tg, x, y, e=.6, ang=205, v=900, z=-240):
    """roca encendida que cruza la pantalla y pasa por (x, y) justo en tg, que es cuando pasa el jugador. El golpe esta quieto en ese punto."""
    L, T = lu.L, lu.T; a = math.radians(ang); u = (math.cos(a), math.sin(a)); ti, tf = tg - .62, tg + .50; g = L.group(); x0, y0 = x - u[0] * v * (tg - ti), y - u[1] * v * (tg - ti); q = J.p.tinta(z, gr=[g]); T.alpha(.06, g, 0, 0); T.alpha(ti, g, 1, .05); T.move(ti, g, u[0] * v * (tf - ti), u[1] * v * (tf - ti), round(tf - ti, 3)); T.alpha(tf - .1, g, 0, .1)
    w = 36 * e; b = (-u[0], -u[1]); P = lambda s, l: (x0 + b[0] * s - b[1] * l, y0 + b[1] * s + b[0] * l); rot = -math.degrees(math.atan2(b[1], b[0]))
    r0 = random.Random(int(x) + 5)
    for i in range(13):                                                         # lenguas de fuego: cada una con su largo, las de en medio mas claras
        l = (i - 6) / 6; m_ = 1 - abs(l); s_ = (70 + 150 * m_ ** .8) * r0.uniform(.72, 1.18); c = (1, .30 + .46 * m_ * r0.uniform(.7, 1.1), .04 + .22 * m_); q.la.tri(P(-w * .1, w * (l * .95 - .17)), P(s_ * e * 1.5, w * (l * .55 + r0.uniform(-.22, .22))), P(-w * .1, w * (l * .95 + .17)), c, ch=lu.ve(.58 if m_ > .5 else .42), zo=z - 7 + (m_ > .5), gr=q.gr)
    for s, l, c, vv in ((190, 1.2, (.85, .18, .03), .30), (135, .9, (1, .40, .06), .42), (80, .62, (1, .70, .26), .58)): q.la.glow(*P(s * e * .62, 0), s * e * .95, w * l * .95, c, rot=rot, ch=lu.ve(vv), zo=z - 6, gr=q.gr)
    rr = random.Random(int(x)); [q.la.glow(*P((60 + 34 * i) * e, rr.uniform(-14, 14) * e), (30 + 5 * i) * e, (20 + 3 * i) * e, (.24, .15, .12), ch=lu.ve(.30), zo=z - 8, gr=q.gr, hd=i % 2) for i in range(9)]
    q.la.glow(*P(w * .4, 0), w * 3.4, w * 2.3, (1, .42, .12), rot=rot, ch=lu.ve(.42), zo=z - 7, gr=q.gr); q.la.glow(*P(-w * .3, 0), w * 1.5, w * 1.5, (1, .80, .46), ch=lu.ve(.58), zo=z - 5, gr=q.gr); J.p.imagen(n, x0, y0, z=z, ancho=0, poco=.4, e=e, gr=[g]); [q.la.disc(*P(r_ * 200 * e, l), 1.6 * e + .6, (1, .74, .34), zo=z - 4, gr=q.gr) for r_, l in ((.5, 20 * e), (.8, -16 * e), (1.1, 9 * e), (1.3, -22 * e))]
def arco(lu, J, x, y0, y1, z=-255, fase=0.):
    """rayo entre dos cosas: dos formas que se turnan, siempre peligroso."""
    k = J.p.tinta(z); m = max(3, int(abs(y1 - y0) / 16)); rr = random.Random(int(x)); J.mortal(x - 6, x + 6, min(y0, y1), max(y0, y1))
    for f in (0, 1):
        P = [(x + (rr.uniform(-8, 8) if 0 < j < m else 0), y0 + (y1 - y0) * j / m) for j in range(m + 1)]; g = lu.L.group(); q = k.sub(gr=[g]); [q.la.line(*a, *b, 9, (.46, .62, 1), ch=lu.ve(.42), zo=z, gr=q.gr) for a, b in zip(P, P[1:])]; [q.la.line(*a, *b, 2.6, (.94, .98, 1), zo=z + 1, gr=q.gr) for a, b in zip(P, P[1:])]; ciclo(lu, .23810, [(0, 1007, alf_(g, 1 - f, 0)), (.11905, 1007, alf_(g, f, 0))])
    [halo(lu, k, x, y, 34, 34, (.52, .68, 1), .42) for y in (y0, y1)]
def espacio(sh, cam, M):
    L, T = sh.L, sh.T; X = lambda b: L.x(Bt(b)); t0, t1 = 106.70, Bt(236); CY = cam.H[-1][1] if cam.H[-1][2] == 0 and False else next(h for a, h, *_ in sorted(cam.H) if a == 106.); cam.z(Bt(226), .92, 0); lu = Lugar(sh, cam, 'espacio', t0, t1); lu.cy = CY; J = Juego(lu, M); r = lu.rnd; latidos = [Bt(b) for b in range(225, 236)]
    p = Plano(lu, 0, -5, -999, ky=1.); p.imagen('e_cielo', 0, 0, ancho=0, poco=.2); k = p.tinta(-980); estrellas(lu, k, 120, 960, 430, libre=((196, 66, 80, 70),)); sol_corazon(lu, p, 196, 66, 47, -940, latidos)
    for t, x, y, dx, dy in ((108.2, -60, 150, -170, -62), (110.9, 90, 140, -190, -50)):                          # estrellas fugaces
        g = L.group(); q = p.tinta(-960, gr=[g]); q.la.glow(x, y, 46, 1.1, (1, .96, .88), rot=-math.degrees(math.atan2(dy, dx)), ch=lu.ve(.76), zo=-960, gr=q.gr); q.la.glow(x - 40, y - 40 * dy / dx, 6, 3, (1, 1, 1), ch=lu.ve(.76), zo=-960, gr=q.gr); T.alpha(.06, g, 0, 0); T.alpha(t, g, 1, .06); T.move(t, g, dx, dy, .5); T.alpha(t + .3, g, 0, .2)
    p = Plano(lu, .02, -5, -900, ky=1.); p.imagen('e_anillo', -196, 34, z=-900, ancho=0, poco=.35, e=.60); p = Plano(lu, .05, -5, -870, ky=1.); p.imagen('e_luna', -318, 128, z=-870, ancho=0, poco=.3, e=.36)
    for q, n, R0, R1, z, c, y0 in ((.10, 26, 2.5, 7, -840, (.15, .115, .105), 0), (.22, 16, 6, 14, -800, (.18, .145, .125), 0), (.45, 13, 11, 25, -700, (.21, .175, .15), 0)):
        p = Plano(lu, q, -5, z, ky=1.); w = (L.x(t1) - L.x(t0)) * q + 860; G = [L.group() for _ in range(2)]; [mece(lu, g, 0, 4 + 4 * q, 3.80952, fase=i * 1.3) for i, g in enumerate(G)]
        for i in range(n): x = -w / 2 + (i + r.random()) * w / n; y = r.choice((1, -1)) * r.uniform(40, 160) if q > .2 else r.gauss(-30, 46) + x * .10; a, b = p.visto(x - 20, x + 20); k = p.tinta(z, gr=[G[i % 2]], tramo=(x - 30, x + 30)); k.vive and (R := r.uniform(R0, R1), p.imagen(f"e_{'med' if q > .4 else 'mini'}{1 + i % 4}", x, y, z=z, ancho=0, poco=1. if i % 3 == 2 else .3, e=R / 38, espejo=r.random() < .4, gr=list(k.gr), tono=lambda c, _, f=(.62, .54, .40)[0 if q < .15 else 1 if q < .3 else 2]: mez(sc1(c, .62), (.17, .095, .075), f)))
    p = Plano(lu, .16, -3, -600, ky=1.); g = L.group(); mece(lu, g, 0, 5, 5.71429); XE, YE, e = 44, -70, .60; p.imagen('e_estacion', XE, YE, z=-600, ancho=0, poco=.4, e=e, gr=[g]); k = p.tinta(-560, gr=[g]); gl, gr2 = L.group(), L.group(); q = k.sub(gr=[gl]); q.la.glow(XE - .25 * 30 * e, YE + 2.74 * 30 * e, 11, 11, (1, .16, .10), ch=lu.ve(.76), zo=-560, gr=q.gr); q = k.sub(gr=[gr2]); [q.la.glow(XE + s * 7.7 * 30 * e, YE + 10, 7, 7, (.3, 1, .5) if s > 0 else (1, .2, .15), ch=lu.ve(.76), zo=-560, gr=q.gr) for s in (-1, 1)]; ciclo(lu, .95238, [(0, 1007, alf_(gl, 1, 0)), (.12, 1007, alf_(gl, 0, .2)), (.47619, 1007, alf_(gr2, 1, 0)), (.60, 1007, alf_(gr2, 0, .2))])
    p = Plano(lu, .60, -3, -500, ky=1., tm=Bt(231.5)); g, ga = L.group(), L.group(); cen = lu.punto(p.tinta(-500), 60, 96, g); p.imagen('e_astro', 60, 96, z=-500, ancho=0, poco=.3, e=.80, gr=[g, ga]); mece(lu, g, 0, 6, 2.85714); T.rot(Bt(230), ga, cen, -24, 2.2, 1, 2); k = p.tinta(-505, gr=[g]); Q = [(60 + 14 + 26 * i, 96 + 10 * math.sin(i * .9) - i * 1.5) for i in range(12)]; [k.la.line(*a, *b, 1.5, (.82, .80, .74), zo=-505, gr=k.gr) for a, b in zip(Q, Q[1:])]
    k = Plano(lu, .8, -1, -400, ky=1.).tinta(-400); w = (L.x(t1) - L.x(t0)) * .8 + 800; [k.la.disc(r.uniform(-w / 2, w / 2), r.uniform(-170, 170), r.uniform(.5, 1.3), (.62, .50, .42), zo=-400, gr=k.gr, hd=i % 2) for i in range(70)]
    # ---- el asteroide enorme de abajo
    F = 530; w = 480 - 2; x = L.x(t0) - 380; i = 0
    while x < L.x(t1) + 520: n = ('e_piso1', 'e_piso2')[i % 2]; J.p.imagen(n, x + 240, F + 38 - 55 - 4, z=-320, ancho=0, poco=.4); x += w; i += 1
    J.solido(L.x(t0) - 300, L.x(t1) + 400, F - 40, F); J.solido(L.x(t0) - 300, L.x(t1) + 400, CY + 176, CY + 216)
    # ---- como entra: escondido, parado en un escalon invisible hasta que se ve
    YS = CY + 10; xt = L.x(106.86); J.salto_y(xt, YS, 30); J.modo(xt + 8, 'nave', y=YS, alto=30); J.solido(xt - 20, L.x(107.16), YS - 30, YS - 15); M.oculto.append((91.4, 107.13))
    # ---- los obstaculos, uno por tiempo
    H_ = 41; al = {n: max(d for *_, d in piezas(n)[2]['hit']) for n in ('e_roca1', 'e_roca2', 'e_roca3', 'e_roca4', 'e_lava1', 'e_lava2', 'e_lava3', 'e_satelite')}; ba = {n: -min(c for _, _, c, _ in piezas(n)[2]['hit']) for n in al}
    def abajo(b, c, n, e=.8, esp=False): roca(lu, J, n, X(b), c - H_ - al[n] * e, e, esp, fase=b); y = c - H_ - 2 * al[n] * e; y > F + 34 and roca(lu, J, ('e_roca2', 'e_roca4')[int(b) % 2], X(b) + 8, y - 26, .62, not esp, z=-300, fase=b + 1)
    def arriba(b, c, n, e=.8, esp=False): roca(lu, J, n, X(b), c + H_ + ba[n] * e, e, esp, fase=b + .7); y = c + H_ + 2 * ba[n] * e; y < CY + 150 and roca(lu, J, ('e_roca3', 'e_roca1')[int(b) % 2], X(b) - 10, y + 26, .62, not esp, z=-300, fase=b)
    CC = {226: 662, 227: 722, 228: 648, 229: 600, 230: 676, 231: 744, 232: 676, 233: 612, 234: 684, 235: 726}; TI = ['e_roca1', 'e_lava1', 'e_roca3', 'e_lava3', 'e_roca4', 'e_lava2', 'e_roca2', 'e_lava1', 'e_roca3', 'e_lava2']
    for i, (b, c) in enumerate(CC.items()):
        n, m = TI[i], TI[(i * 3 + 5) % 10]
        if b in (228, 233): e = .95; y = c + H_ + 30; roca(lu, J, 'e_satelite', X(b), y + 16, e, b == 233, z=-262, fase=b); arco(lu, J, X(b) + 2, y + 34, CY + 178); abajo(b, c, n, .86)
        else: abajo(b, c, n, .82, b % 2 == 1); arriba(b, c, m, .78, b % 3 == 0)
    meteoro(lu, J, 'e_lava3', Bt(229.5), X(229.5), 742, .5, 214, 900); meteoro(lu, J, 'e_lava2', Bt(231.5), X(231.5), 606, .5, 158, 900); meteoro(lu, J, 'e_lava1', Bt(234.5), X(234.5), 612, .5, 160, 900)
    for y, t in ((742, 229.5), (606, 231.5), (612, 234.5)): J.mortal(X(t) - 14, X(t) + 14, y - 14, y + 14)
    # ---- piedras borrosas que pasan pegadas a la camara
    p = Plano(lu, 1.7, 7, 10, ky=1.); w = (L.x(t1) - L.x(t0)) * 1.7
    for i, (f, y, R) in enumerate(((-.36, -168, 46), (-.10, 176, 54), (.16, -176, 60), (.38, 172, 44))): k = p.tinta(10); x = f * w; p.imagen(f'e_med{1 + i % 4}', x, y, z=10, ancho=0, poco=0, e=R / 38, tono=lambda c, _: sc1(c, .22)); k.la.glow(x, y, R * 1.7, R * 1.4, (.02, .016, .02), ch=lu.ve(.42), zo=9, gr=k.gr)
    sh.velo(t1, .06, .16, (1, .84, .72), .85)
    return lu, J
