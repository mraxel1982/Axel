"""esc07.py: el bosque (53.3-61 s). El cubo cae entre las ramas a un bosque de arboles gigantes: rocas con musgo y troncos caidos para saltar, hongos que botan, zarzas y trampas."""
from esc05 import *
def hojas(lu, pl, z, n, seed=1, cs=((.55, .62, .16), (.72, .52, .14), (.36, .50, .12)), per=5.71428):
    """hojas que caen meciendose, por grupos."""
    r = random.Random(seed); T = lu.T
    for i in range(n):
        g, gr = lu.L.group(), lu.L.group(); x, y = r.uniform(-300, 380), 190; k = pl.tinta(z, gr=[g]); cen = lu.punto(k, x, y, gr); q = k.sub(gr=[gr]); w = r.uniform(3.4, 6); c = r.choice(cs); q.la.tri((x - w, y), (x, y + w * .55), (x + w, y), c, zo=z, gr=q.gr); q.la.tri((x - w, y), (x, y - w * .5), (x + w, y), sc1(c, .72), zo=z, gr=q.gr)
        f = i * per / n; d = per / 4; dx = r.uniform(-60, -20); A = [((f + j * d) % per, 901, mov_(g, dx + (46 if j % 2 else -46), -100, d, 1)) for j in range(3)] + [((f + 3 * d) % per, 901, mov_(g, -3 * dx + 46, 300, 0, 0))]; ciclo(lu, per, A); ciclo(lu, 1.90476, [(0, 1346, rot_(gr, cen, 70, .95, 1)), (.95238, 1346, rot_(gr, cen, -70, .95, 1))])
def luciernagas(lu, pl, z, pos, c=(.92, 1, .42)):
    for i, (x, y) in enumerate(pos): g = lu.L.group(); k = pl.tinta(z, gr=[g]); k.la.disc(x, y, 1.5, (1, 1, .80), zo=z + 1, gr=k.gr); halo(lu, k, x, y, 13, 13, c, .58); mece(lu, g, 16 if i % 2 else -14, 12, 2.85714, fase=i * .7 % 2.6); p = (1.42857, 1.90476)[i % 2]; ciclo(lu, p, [(i * .23 % p, 1007, alf_(g, .10, .4)), ((i * .23 + p * .5) % p, 1007, alf_(g, 1, .3))])
def rayos(lu, pl, z, xs, c=(1, .96, .70), y=60, L_=520):
    """luz que entra entre los arboles."""
    for i, (x, w, a) in enumerate(xs): g = lu.L.group(); k = pl.tinta(z, gr=[g]); [k.la.put(LIN, x + o, y, w * u / 30, L_ / 30, c, rot=180 + a, ch=lu.ve(v), zo=z, gr=k.gr) for o, u, v in ((0, 1, .18), (w * .1, .5, .12))]; p = 3.80952; ciclo(lu, p, [(i * .8 % p, 1007, alf_(g, .45, 1.6)), ((i * .8 + 1.9) % p, 1007, alf_(g, 1, 1.6))])
def bosque(sh, cam, M):
    L, T = sh.L, sh.T; X = lambda b: L.x(Bt(b)); t0, t1 = Bt(112) + .02, Bt(128) + .04; Y0 = 270; CY = Y0 + 130; CA = 60; cam.y(t0 - .01, CY + CA, 0); cam.y(t0 + .06, CY, .46, 2, 2); cam.z(t0 - .01, .92, 0)
    lu = Lugar(sh, cam, 'bosque', t0, t1); lu.cy = CY; Pl = lambda q, zl, z, **k: Plano(lu, q, zl, z, dy=-CA * q, **k); J = Juego(lu, M); r = lu.rnd; P = lambda b, w=101: X(b) + w; YR = 0
    # luz y neblina
    p = Plano(lu, 0, -5, -999, ky=1.); k = p.tinta(-999); cielo(k, [(-330, (.42, .47, .27)), (-60, (.72, .77, .52)), (60, (.88, .90, .68)), (260, (.72, .80, .58)), (460, (.42, .54, .34))]); sol(lu, k, 190, 150, 30, (1, .95, .70), z=-990, f=1.2)
    W = lambda q: (L.x(t1) - L.x(t0)) * q + 800
    def tira(n, q, paso, y, z, zl=-5, ancho=300, poco=.4, e=1., esp=False):
        p = Pl(q, zl, z); m = int(math.ceil(W(q) / paso)); [p.imagen(n, (i - (m - 1) / 2) * paso, y, z=z + (i % 2) * 40, ancho=ancho, poco=poco, espejo=esp and i % 2 == 1, e=e) for i in range(m)]; return p
    tira('f_lejos', .30, 985, 5, -960, esp=True); p = Pl(.34, -5, -880); k = p.tinta(-880); [k.la.glow(x, r.uniform(-60, 20), 200, 46, (.90, .93, .72), ch=lu.ve(.30), zo=-880, gr=k.gr, hd=i % 2 == 1) for i, x in enumerate(np.arange(-W(.34) / 2, W(.34) / 2, 130))]
    tira('f_medio', .56, 760, 5, -860); rayos(lu, Pl(.12, -5, -770), -770, [(-250, 60, 30), (-90, 95, 26), (60, 50, 23), (190, 80, 19), (330, 56, 15)])
    p = Pl(.66, -5, -760); k = p.tinta(-760); [k.la.glow(x, r.uniform(-120, -80), 170, 30, (.80, .86, .60), ch=lu.ve(.20), zo=-760, gr=k.gr, hd=i % 2 == 1) for i, x in enumerate(np.arange(-W(.66) / 2, W(.66) / 2, 150))]
    p = Pl(.5, -5, -755); aves(lu, p, [(x, 60 + 30 * math.sin(x), 1.3) for x in (-420, -330, 80, 520, 610)], -755, -.05, 8, (.12, .13, .08)); tira('f_cerca', .86, 752, -60, -700, zl=-3)
    luciernagas(lu, Pl(.72, -3, -520), -520, [(r.uniform(-W(.72) / 2, W(.72) / 2), r.uniform(-100, 30)) for _ in range(12)])
    # el suelo
    x = X(112) - 420; i = 0
    while x < X(128) + 420: J.p.imagen('f_suelo', x + 180, Y0 - 51, z=-420 + (i % 2) * 24, ancho=0, poco=.4); x += 356; i += 1
    k = J.p.tinta(-430); [k.la.rect(a, Y0 - 160, 404, 110, (.20, .13, .085), zo=-430, gr=k.gr) for a in np.arange(X(112) - 300, X(128) + 500, 400)]; J.solido(X(112) - 400, X(128) + 500, Y0 - 60, Y0)
    # lo que se juega
    def zarza(x, y=Y0, ch=False): J.mortal(x - (15 if ch else 22), x + (15 if ch else 22), y, y + 23); g = L.group(); J.cosa('f_zarza2' if ch else 'f_zarza', x, y, -230, gr=[g]); mece(lu, g, 2, 0, 1.90476, fase=x % 1.8)
    def trampa(x, y=Y0): J.mortal(x - 13, x + 13, y, y + 15); J.cosa('f_trampa', x + 3, y, -228)
    def piedra(x0, x1, h):
        n, w = ('f_piedra1', 80) if h == 30 else ('f_piedra2', 96); J.solido(x0, x1, Y0, Y0 + h); m = max(1, round((x1 - x0) / w)); l = (x1 - x0) / m; H = piezas(n)[2]; H = H['h'] / H['px']; [J.pinta(n, x0 + (j + .5) * l, Y0 + h + 12 - H / 2, -260 + j * 3, espejo=j % 2 == 1) for j in range(m)]
    def tronco(x0, x1, h, patas=()):
        n = max(1, round((x1 - x0) / 182)); l = (x1 - x0) / n; J.solido(x0, x1, Y0 + h - 26, Y0 + h)
        for j in range(n): J.pinta('f_tronco', x0 + (j + .5) * l, Y0 + h - 12, -250 + j * 4, e=l / 182)
        for a in patas: hh = h - 24; n = 'f_piedra1' if hh < 40 else 'f_piedra2'; e = 1. if hh > 40 else .5; H = piezas(n)[2]; J.pinta(n, a, Y0 + hh + (12 - H['h'] / H['px'] / 2) * e, -270, e=e)
    zarza(P(114)); piedra(X(116) - 84, X(116) + 8, 30); piedra(X(117) - 98, X(117) + 8, 60); o, c = doble(L, 117, 117.5, -30); J.orbe(o[0], Y0 + 60 + 15 + o[1]); [zarza(a) for a in (X(117) + 60, X(117) + 120, X(117) + 180)]
    tronco(c - 40, X(120) + 8, 30, (c + 20, X(120) - 60)); trampa(P(119), Y0 + 30); o, c = doble(L, 120, 120.5, 0, '141'); J.orbe(o[0], Y0 + 30 + 15 + o[1], '141'); [zarza(a) for a in np.arange(X(120) + 60, c - 60, 58)]; piedra(c - 44, X(122) + 8, 30); zarza(X(122) + 60, ch=True); zarza(X(122) + 110, ch=True)
    xp = X(124); g = L.group(); J.cosa('f_hongo2', xp + 12, Y0, -226, gr=[g]); J.pad(xp, Y0 + 8); c = llega(L, 124, 90, 864.); tronco(c - 36, X(126) + 8, 90, (c + 20, X(126) - 30)); [zarza(a) for a in np.arange(X(124) + 90, X(126) + 60, 56)]
    piedra(X(127) - 70, X(127) + 8, 60); zarza(X(126) + 98, ch=True); zarza(X(127) + 58, ch=True); [J.cosa('f_hongo', x, Y0, -340) for x in (X(113) + 30, X(118) + 120, X(123) + 90)]; [J.cosa('f_helecho', x, Y0, -222) for x in (X(112) + 150, X(114) - 40, X(115) + 90, X(121) + 140, X(123) + 40, X(127) + 150)]
    # al frente: ramas, hojas que caen, el paracaidas que se queda atorado
    p = Pl(1.34, 7, 30); w = W(1.34)
    for i, x in enumerate(np.arange(-w / 2 + 200, w / 2, 860)): g = L.group(); p.imagen('f_rama', x, 142, ancho=0, poco=.4, gr=[g], e=1.25, espejo=i % 2 == 1); mece(lu, g, 0, 4, 2.85714, fase=i * .6 % 2.6)
    hojas(lu, Plano(lu, .2, 5, 20), 20, 7); g = L.group(); J.p.imagen('g_para', X(112) + 74, Y0 + 250, z=-200, ancho=0, poco=.3, gr=[g]); T.move(t0 + .05, g, -40, -46, 1.1, 2, 2); sh.velo(t0, .02, .30, (.30, .38, .16), 1.) if 0 else None
    return lu, J
