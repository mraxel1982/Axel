"""esc13.py: 2:01-2:17. En cada golpe del bajo cambia el arte de todo: el mismo camino vestido de 9 maneras (las imagenes de la persona) mas un boceto. PUMS: cuando entra cada una."""
from esc12 import *
from calle import texto, LET
PUMS = [('boceto', 256, 257), ('ruina', 257, 259), ('lego', 259, 261), ('cristal', 261, 263), ('tunel', 263, 264), ('japon', 264, 268), ('vapor', 268, 272), ('cielo', 272, 276), ('ny', 276, 280), ('comic', 280, 284), ('tunel', 284, 285), ('lego', 285, 286), ('japon', 286, 287), ('vapor', 287, 288)]
G0 = 579.
class Curso:
    """el recorrido: plataformas (x0, x1, alto), pinchos (x, alto, cuantos), orbes, resorte y puertas de la nave. Todo en tiempos de la cancion."""
    def __init__(s, L):
        X = lambda b, d=0.: L.x(Bt(b) + d); s.L, s.X = L, X; P = []; s.orbes = []; s.pads = []; s.pinchos = []; s.hoyos = []; h = [G0]
        s.P = P; ini = X(255) - 500; SUB, BAJ, ANT = .13, .20, .09
        def corre(b1, b0=None): pass
        def salto(b, dy): nonlocal ini; fin = X(b, SUB if dy > 0 else BAJ); P.append((ini, fin, h[0])); ini = (llega(L, b, dy) - (X(b, ANT) - X(b)) if dy > 0 else X(b, .30 if dy == -30 else .36)); h[0] += dy
        def pin(b, n=3): s.pinchos.append((X(b, .216), h[0], n))
        def dob(b, b2, dy): nonlocal ini; (ox, oh), xl = doble(L, b, b2, dy); s.orbes.append((ox, h[0] + 15 + oh)); P.append((ini, X(b, SUB), h[0])); s.hoyos.append((X(b, SUB), xl - (X(b2, ANT) - X(b2)), min(h[0], h[0] + dy) - 44)); ini = xl - (X(b2, ANT) - X(b2)); h[0] += dy
        salto(257, 30); pin(258, 2); salto(259, 30); pin(260, 2); salto(261, -30); pin(262, 2); salto(263, -30); pin(264, 2); dob(265, 266, 30); pin(267); salto(268, 30); dob(269, 270, -30); pin(271)
        P.append((ini, X(272, .12), h[0])); s.nave = [(273, 700, 43), (274, 634, 43), (275, 706, 43)]; ini = X(275.62); pin(277.5, 0) if 0 else None
        salto(277, 30); pin(278); dob(279, 280, -30); pin(281); s.pads.append((X(282), h[0])); s.pinchos.append((X(282, .20), h[0], 3)); dob(283, 284, 0); salto(285, 30); pin(286); salto(287, -60); P.append((ini, X(288) + 60, h[0])); s.h = h[0]
def pums(sh, cam, M):
    """lo que choca (una sola vez, comun a todos los estilos), la camara y los destellos de cada cambio."""
    L, T = sh.L, sh.T; Q = M.curso = Curso(L); X = Q.X; lu = Lugar(sh, cam, 'pums', Bt(256), Bt(288)); C = lu.cy; J = Juego(lu, M); xa = X(255.96); J.salto_y(xa, G0 + 15, 14); J.modo(xa + 5, 'cubo', y=C, alto=14)
    for a, b, y in Q.P: J.solido(a, b, y - 34, y); J.mortal(a - 3, a + 8, y - 80, y - 14)
    ab = sorted((a, b) for a, b, _ in Q.P)
    for (a, b), (c, d) in zip(ab, ab[1:]): c - b > 6 and not (X(272) - 40 < b < X(275)) and J.mortal(b, c, 492, 530)
    for x, y, n in Q.pinchos: w = ANCHO(L, x) * n / 2; [J.mortal(x - w * f, x + w * f, y + u, y + v) for f, u, v in ((.80, 2, 12), (.62, 12, 22))]
    for x0, x1, y in Q.hoyos: J.mortal(x0 + 10, x1 - 10, y, y + 20)
    for x, y in Q.orbes: J.orbe(x, y)
    for x, y in Q.pads: J.pad(x, y, '140')
    J.modo(X(272), 'nave', y=C); J.modo(X(276), 'cubo', y=C); J.solido(X(272) + 20, X(275.9), 516, 540); J.solido(X(272) + 20, X(275.9), 808, 830)
    for b, c, h in Q.nave: x = X(b); [J.mortal(x - 30, x + 30, *q) for q in ((520, c - h), (c + h, 830))]
    z = [257, 259, 261, 263] + list(range(264, 288))
    for b in z: f = .965 if b in [p[1] for p in PUMS] else .940; cam.z(Bt(b) - .02, f, .04); cam.z(Bt(b) + .03, .92, .34, 2, 2)
    for n, a, b in PUMS: sh.velo(Bt(a), .0, .15 if b - a > 1 else .11, (1, .98, .94), .50 if n != 'comic' else .35)
    for b in (264, 268, 272, 276, 280, 284): T.shake(Bt(b), 3, .22)
    return lu, J
ANCHO = lambda L, x: 17. if x < L.x(Bt(264)) else 23.
def tapiz(J, n, x0, x1, top, z, a, b, e=1., sup=0., poco=.4, fondo=None):
    """repite un modulo hasta llenar de x0 a x1 (se enciman un poco). top: donde va su orilla de arriba."""
    M = piezas(n)[2]; w, h = M['w'] / M['px'] * e, M['h'] / M['px'] * e; W = x1 - x0; m = max(1, math.ceil(W / w - .06)); k = J.p.tinta(z - 5)
    if fondo and top - h > 500 - 12: u, v = max(x0, a - 60), min(x1, b + 60); [k.la.rect((u + v) / 2 if v - u < 420 else u + 205 + i * 400, (top - h + 6 + 486) / 2, min(v - u, 402), top - h + 6 - 486, fondo, zo=z - 5, gr=k.gr) for i in range(max(1, math.ceil((v - u) / 400)))] if v > u else None
    for i in range(m):
        x = x0 + w / 2 + (i * (W - w) / (m - 1) if m > 1 else (W - w) / 2)
        if a - w / 2 < x < b + w / 2: J.p.imagen(n, x, top - h / 2 + sup, z=z + i % 2 * 26, ancho=0, poco=poco, e=e)
def pie(J, n, x, y, z, e=1., al=1, poco=.3, **k): M = piezas(n)[2]; h = M['h'] / M['px'] * e; return J.p.imagen(n, x, y + al * (h / 2 - 1.5), z=z, ancho=0, poco=poco, e=e, **k)       # al=1: parado en y; al=-1: colgado de y
def orbe_v(lu, J, x, y, c, z=-120):
    k = J.p.tinta(z); g, h = lu.L.group(), lu.L.group(); ce = lu.punto(k, x, y, g); halo(lu, k, x, y, 40, 40, c, .42); k.la.disc(x, y, 14.6, mez(c, (1, 1, 1), .55), zo=z + 1, gr=k.gr); k.la.disc(x, y, 12.8, sc1(c, .22), zo=z + 2, gr=k.gr); k.la.disc(x, y, 9.6, c, zo=z + 3, gr=k.gr); k.la.glow(x - 2, y + 2, 9, 9, (1, 1, 1), ch=lu.ve(.76), zo=z + 4, gr=k.gr); q = k.sub(gr=[g])
    for i in range(6): a = math.radians(i * 60); q.la.rect(x + 19 * math.cos(a), y + 19 * math.sin(a), 4.5, 2.2, mez(c, (1, 1, 1), .5), rot=-i * 60 + 90, zo=z + 1, gr=q.gr)
    lu.T.rot(lu.t0 + .02, g, ce, 90 * (lu.t1 - lu.t0), round(lu.t1 - lu.t0, 2), 0, 0)
def resorte_v(lu, J, x, y, c, z=-120): k = J.p.tinta(z); halo(lu, k, x, y + 12, 30, 34, c, .42); k.la.disc(x, y + 2.5, 15, sc1(c, .45), ry=4, zo=z, gr=k.gr); k.la.disc(x, y + 4, 12, mez(c, (1, 1, 1), .35), ry=3, zo=z + 1, gr=k.gr); [k.la.tri((x + s_ * 10, y + 5), (x + s_ * 6, y + 5), (x + s_ * 13, y + 30), c, ch=lu.ve(.42), zo=z - 1, gr=k.gr) for s_ in (-1, 1)]
def llegada(lu, g, dx, dy, d=.20): lu.T.move(.07, g, dx, dy, 0); lu.T.move(lu.t0 + .02, g, -dx, -dy, d, 2, 2.2)
def pulso(lu, k, b0, b1, P, v=.42):
    """luces que pegan con cada golpe. P: [(x, y, rx, ry, color)]"""
    g = lu.L.group(); q = k.sub(gr=[g]); [q.la.glow(x, y, a, b, c, ch=lu.ve(v), zo=k.z, gr=q.gr) for x, y, a, b, c in P]
    for b in range(math.ceil(b0), math.ceil(b1)): lu.T.alpha(Bt(b) + .01, g, 1, .02); lu.T.alpha(Bt(b) + .05, g, .25, .36)
    return g
def lluvia(lu, n, c, dx, dy, zl=5, z=10, w=.75, v=.42): 
    pl = Plano(lu, 0, zl, z, ky=1.); G = [lu.L.group() for _ in range(3)]; r = lu.rnd
    for i in range(n): q = pl.tinta(z, gr=[G[i % 3]]); x, y = r.uniform(-430, 460), r.uniform(-180, 190); q.la.line(x, y, x - dx * .3, y - dy * .3, w, c, ch=lu.ve(v), zo=z, gr=q.gr, hd=i % 2 == 0)
    ciclo(lu, .47619, [((i * .15873 + d) % .47619, *a) for i, g in enumerate(G) for d, *a in ((0, 1007, alf_(g, 1, .04)), (0, 901, mov_(g, dx, dy, .18, 0)), (.14, 1007, alf_(g, 0, .05)), (.22, 901, mov_(g, -dx, -dy, 0, 0)))])
def cae(lu, pl, n, C_, z, vx, vy, s=(2, 4), sem=3):
    """petalos, plumas o chispas que caen meciendose: dos grupos que se turnan."""
    r = random.Random(sem); D = lu.t1 - lu.t0
    for j in range(3):
        g = lu.L.group(); q = pl.tinta(z, gr=[g]); f = 1 + j * .35
        for i in range(n // 3): x, y, R, a = r.uniform(-420, 520), r.uniform(-170, 330), r.uniform(*s), r.uniform(0, 6.3); u, v = R * math.cos(a), R * math.sin(a); c = r.choice(C_); q.la.tri((x - u, y - v), (x + u, y + v), (x - v * .7, y + u * .7), c, zo=z, gr=q.gr); q.la.tri((x - u, y - v), (x + u, y + v), (x + v * .45, y - u * .45), sc1(c, .72), zo=z, gr=q.gr, hd=i % 2)
        lu.T.move(lu.t0 + .02, g, vx * D * f, vy * D * f, round(D, 2)); mece(lu, g, 0, 5, .95238, fase=j * .3)
def engrane(lu, k, x, y, R, n, c, vel, hueco=None, z=0):
    """rueda dentada de verdad, girando. vel: grados por segundo."""
    g = lu.L.group(); q = k.sub(gr=[g]); ce = lu.punto(q, x, y); o = sc1(c, .45); D = 2 * math.pi / n
    for i in range(n): a = i * D; u, v = math.cos(a), math.sin(a); w = R * D * .27; P = lambda d, e: (x + u * d - v * e, y + v * d + u * e); q.la.quad(P(R * .92, -w * 1.15), P(R * .92, w * 1.15), P(R * 1.13, w * .72), P(R * 1.13, -w * .72), c if i % 2 else sc1(c, .9), zo=z, gr=q.gr)
    q.la.disc(x, y, R, o, zo=z + 1, gr=q.gr); q.la.disc(x, y, R * .96, c, zo=z + 2, gr=q.gr); q.la.disc(x, y, R * .74, hueco or sc1(c, .28), zo=z + 3, gr=q.gr)
    for i in range(5): a = i * 72; q.la.rect(x + R * .38 * math.cos(math.radians(a)), y + R * .38 * math.sin(math.radians(a)), R * .82, R * .13, sc1(c, .92), rot=-a, zo=z + 4, gr=q.gr)
    q.la.disc(x, y, R * .24, c, zo=z + 5, gr=q.gr); q.la.disc(x, y, R * .11, sc1(c, .3), zo=z + 6, gr=q.gr); d = lu.t1 - lu.t0; lu.T.rot(lu.t0 + .02, g, ce, round(vel * d), round(d, 2), 0, 0)
FO = dict(ruina=(.022, .035, .036), lego=(.050, .060, .075), cristal=(.020, .022, .030), japon=(.050, .050, .070), vapor=(.060, .046, .036), cielo=(.10, .10, .19), ny=(.10, .035, .12), comic=(.13, .08, .20))
def estilo(n_, b0, b1, i_):
    def f(sh, cam, M):
        L, T = sh.L, sh.T; Q = M.curso; X = Q.X; t0, t1 = Bt(b0), Bt(b1); lu = Lugar(sh, cam, f'{n_}{i_}', t0, t1, seed=i_ + 3); J = Juego(lu, M); r = lu.rnd; C = lu.cy; a, b = L.x(t0) - 320, L.x(t1) + 480; V = [(max(x0, a - 260), x1, y) for x0, x1, y in Q.P if x1 > a and x0 < b]; corto = b1 - b0 <= 1
        en = lambda x, m=60: a - m < x < b + m; lu.en = en; pin = [q for q in Q.pinchos if en(q[0])]; hoy = [q for q in Q.hoyos if q[1] > a and q[0] < b]
        if n_ != 'boceto':
            p = Plano(lu, .05, -5, -999, ky=1.); Mf = piezas(f't_{n_}_fondo')[2]; w, h = Mf['w'] / Mf['px'], Mf['h'] / Mf['px']; e = max(792 + .05 * (L.x(t1) - L.x(t0)), 1) / w; e = max(e, 366 / h); p.imagen(f't_{n_}_fondo', 0, (366 - h * e) / 2 * AJ.get(n_, 0), z=-999, ancho=0, poco=.3, e=e); lu.pf = p
        PIEL[n_](lu, J, Q, V, pin, hoy, a, b, r, C, corto); c = FO.get(n_, (.045, .040, .075)); k = J.p.tinta(-240)
        for x0, x1, y in hoy if n_ != 'boceto' else ():                         # el fondo de cada foso: los pinchos salen de un piso, no del aire
            m = max(1, math.ceil((x1 - x0) / 400)); w = (x1 - x0) / m
            for i in range(m): u = x0 + (i + .5) * w; k.la.rect(u, (y - 5 + 484) / 2, w + .4, y - 5 - 484, c, zo=-240, gr=k.gr); k.la.rect(u, y - 7, w + .4, 5, mez(c, (1, 1, 1), .16), zo=-239, gr=k.gr); k.la.rect(u, y - 5, w + .4, 1.5, mez(c, (1, 1, 1), .48), zo=-238, gr=k.gr)
        col = ORB.get(n_, (1, .85, .25))
        for x, y in Q.orbes: en(x) and orbe_v(lu, J, x, y, col)
        for x, y in Q.pads: en(x) and resorte_v(lu, J, x, y, (1, .40, .85))
        return lu, J
    return f
AJ = dict(ruina=.95, lego=.95, cristal=.6, tunel=0, japon=.9, vapor=.9, cielo=.9, ny=.6, comic=0)
LET['W'] = [(0, 4), (0, 0), (1.2, 2.2), (2.4, 0), (2.4, 4)] if 'W' not in LET else LET['W']
ORB = dict(ruina=(.35, 1., .75), japon=(1., .40, .85), vapor=(.25, .90, 1.), tunel=(1., .85, .30), lego=(1., .35, .85), comic=(1., .85, .15), ny=(1., .85, .20), cristal=(.4, .85, 1.))
def filas(L, pin):
    for x, y, n in pin:
        w = ANCHO(L, x)
        for i in range(n): yield x + (i - (n - 1) / 2) * w, y, i, w
def bajos(J, hoy, fn):
    for x0, x1, y in hoy:
        n = max(2, int((x1 - x0) / 26)); [fn(x0 + (i + .5) * (x1 - x0) / n, y, i) for i in range(n)]
def cuelga(J, x, y, gr, d=16, c=(.16, .15, .15)):
    """cadenas que suben hasta salir de la pantalla: nada cuelga del aire."""
    k = J.p.tinta(-625, gr=list(gr))
    for sg in (-1, 1): k.la.rect(x + sg * d, (y + 900) / 2, 2.6, 900 - y, c, zo=-625, gr=k.gr); k.la.rect(x + sg * d - .7, (y + 900) / 2, .8, 900 - y, mez(c, (1, 1, 1), .35), zo=-624, gr=k.gr)
def techos(lu, J, n, a, b, paso, y, z, cu=(), e=1., mt=0):
    """estructura que cuelga arriba, fuera del alcance."""
    g = lu.L.group(); x = a + 60 + mt; i = 0
    while x < b: M = piezas(n)[2]; h = M['h'] / M['px'] * e; yy = y + 16 * (i % 2); J.p.imagen(n, x, yy + h / 2, z=z, ancho=0, poco=.4, e=e, gr=[g]); [pie(J, c, x + d, yy + 1, z + 40, al=-1, e=1.1, gr=[g]) for c, d in cu]; x += paso; i += 1
    llegada(lu, g, 0, 90); return g
def ventanas(J, V, a, b, C_, ma, r, bo=1.):
    """ventanas de los edificios que cargan las azoteas: unas prendidas y otras no."""
    k = J.p.tinta(-440)
    for x0, x1, y in V:
        for x in np.arange(max(x0, a) + 24, min(x1, b) - 12, 38):
            for j in range(2):
                yy = y - 88 - j * 32
                if yy > 494: c = r.choice(C_) if r.random() < .5 else sc1(ma, 1.5); k.la.rect(x, yy, 15 + bo, 20 + bo, ma, zo=-440, gr=k.gr, hd=j); k.la.rect(x, yy, 11.5, 16.5, c, zo=-439, gr=k.gr); k.la.rect(x, yy, 1.4, 16.5, ma, zo=-438, gr=k.gr, hd=True)
# ---------------------------------------------------------------- los vestidos
def p_ruina(lu, J, Q, V, pin, hoy, a, b, r, C, corto):
    for i, (x0, x1, y) in enumerate(V): tapiz(J, 't_ruina_plat' if i % 2 else 't_ruina_plat2', x0, x1, y, -520 + i % 2 * 60, a, b, e=1.15, sup=3, fondo=FO['ruina'])
    for x, y, i, w in filas(lu.L, pin): pie(J, 't_ruina_pico', x, y, -200 + i, e=w / 25)
    bajos(J, hoy, lambda x, y, i: pie(J, 't_ruina_pico2', x, y - 8, -200)); techos(lu, J, 't_ruina_techo', a, b, 330, 782, -640); k = J.p.tinta(-90); g = lu.L.group()
    for i in range(3): x = a + 250 + i * 330; h = lu.L.group(); J.p.imagen('t_ruina_flota', x, 772 + i % 2 * 14, z=-600, ancho=0, poco=.3, gr=[h]); cuelga(J, x, 772 + i % 2 * 14, [h]); mece(lu, h, 0, 6, 1.90476, fase=i * .5)
    pl = Plano(lu, .4, 5, 5, ky=1.); G = [lu.L.group() for _ in range(3)]
    for i in range(18): q = pl.tinta(5, gr=[G[i % 3]]); x, y = r.uniform(-420, 420), r.uniform(-90, 150); q.la.glow(x, y, 6, 6, (.75, 1., .45), ch=lu.ve(.58), zo=5, gr=q.gr); q.la.disc(x, y, .9, (1, 1, .8), zo=6, gr=q.gr)
    for i, g in enumerate(G): mece(lu, g, 9, 13 * (-1) ** i, 1.90476, fase=i * .6); ciclo(lu, .95238, [(i * .3, 1007, alf_(g, .2, .3)), (i * .3 + .4, 1007, alf_(g, 1, .3))])
    pulso(lu, lu.pf.tinta(-900), PUM(lu)[0], PUM(lu)[1], [(170, 100, 190, 170, (.55, .75, .85))], .30); niebla(lu, (.42, .58, .60))
def niebla(lu, c, y=-150, v=.30):
    p = Plano(lu, .3, 5, 2, ky=1.); g = lu.L.group(); q = p.tinta(2, gr=[g]); r = lu.rnd; [q.la.glow(x + r.uniform(-30, 30), y + r.uniform(-16, 14), 120, 34, c, ch=lu.ve(v), zo=2, gr=q.gr, hd=i % 2) for i, x in enumerate(np.arange(-430, 470, 90))]; lu.T.move(lu.t0 + .02, g, 40, 0, round(lu.t1 - lu.t0, 2))
def PUM(lu): return ((lu.t0 - .013) / BEAT, (lu.t1 - .013) / BEAT)
def ladrillo(k, x, y, w, h, c, z, tetones=2):
    """pieza de armar: frente, canto de arriba con luz y sus tetones."""
    k.la.rect(x, y, w, h, sc1(c, .5), zo=z, gr=k.gr); k.la.rect(x - .4, y + .4, w - 1.4, h - 1.4, c, zo=z + 1, gr=k.gr); k.la.rect(x, y + h / 2 - 1, w - 2, 1.4, mez(c, (1, 1, 1), .45), zo=z + 2, gr=k.gr); [(k.la.rect(x + (i - (tetones - 1) / 2) * w / tetones, y + h / 2 + 2, w / tetones * .56, 4, sc1(c, .82), zo=z, gr=k.gr), k.la.rect(x + (i - (tetones - 1) / 2) * w / tetones, y + h / 2 + 3.5, w / tetones * .56, 1.2, mez(c, (1, 1, 1), .5), zo=z + 1, gr=k.gr)) for i in range(tetones)]
def p_lego(lu, J, Q, V, pin, hoy, a, b, r, C, corto):
    for i, (x0, x1, y) in enumerate(V): tapiz(J, ('t_lego_plat', 't_lego_plat2')[i % 2], x0, x1, y, -520 + i % 2 * 60, a, b, e=1.15, sup=3, fondo=FO['lego'])
    K = ('t_lego_pico', 't_lego_pico2'); k = J.p.tinta(-210)
    for x, y, i, w in filas(lu.L, pin): pie(J, K[i % 2], x, y, -200 + i, e=w / 17); halo(lu, k, x, y + 10, 22, 24, ((1, .3, .9), (.3, .95, 1))[i % 2], .42)
    bajos(J, hoy, lambda x, y, i: pie(J, 't_lego_pico3', x, y - 6, -200, e=1.2)); techos(lu, J, 't_lego_techo', a, b, 350, 776, -640)
    g = lu.L.group()
    for i in range(1 if corto else 3): x = a + 210 + i * 340; J.p.imagen('t_lego_flota', x, 768 + i % 2 * 12, z=-600, ancho=0, poco=.3, gr=[g]); cuelga(J, x, 768 + i % 2 * 12, [g])
    llegada(lu, g, 0, 70)
    for i in range(0 if corto else 8): g, gg = lu.L.group(), lu.L.group(); x, y = a + 150 + i * 95, 756 + i % 3 * 22; q = J.p.tinta(-620, gr=[g, gg]); ladrillo(q, x, y, 24, 13, ((.86, .16, .14), (.95, .74, .12), (.16, .52, .26), (.16, .36, .78))[i % 4], -620); ce = lu.punto(q, x, y); lu.T.move(.07, g, r.uniform(-60, 60), 130, 0); lu.T.rot(lu.t0 + .02, gg, ce, 360, .3 + i * .03); lu.T.move(lu.t0 + .02, g, -r.uniform(-30, 30), -130, .3 + i * .03, 2, 2)
    pulso(lu, lu.pf.tinta(-900), *PUM(lu), [(-180, 90, 130, 130, (1, .86, .45))], .42); niebla(lu, (.35, .42, .55))
def p_cristal(lu, J, Q, V, pin, hoy, a, b, r, C, corto):
    for i, (x0, x1, y) in enumerate(V): tapiz(J, 't_cristal_plat', x0, x1, y, -520 + i % 2 * 60, a, b, sup=3, fondo=FO['cristal'])
    k = J.p.tinta(-210)
    for x, y, i, w in filas(lu.L, pin): pie(J, ('t_cristal_pico', 't_cristal_pico2', 't_cristal_pico3')[i % 3], x, y, -200 + i, e=w / 25); halo(lu, k, x, y + 12, 26, 30, ((.3, .9, 1), (.85, .3, 1))[i % 2], .42)
    techos(lu, J, 't_cristal_techo', a, b, 300, 770, -640, cu=(('t_cristal_cuelga', -8), ('t_cristal_cuelga2', 16))); lluvia(lu, 48, (.62, .66, .95), -10, -56); pulso(lu, lu.pf.tinta(-900), *PUM(lu), [(0, 90, 260, 130, (.55, .50, .95))], .42)
    for i, x in enumerate(np.arange(a + 90, b, 230)):                                            # barras de neon en el muro de atras
        c = ((.30, .92, 1), (.90, .32, 1))[i % 2]; q = J.p.tinta(-700, zl=1); q.la.rect(x, 700, 26, 420, (.035, .036, .050), zo=-702, gr=q.gr); q.la.rect(x - 11, 700, 3, 420, (.09, .09, .12), zo=-701, gr=q.gr); q.la.rect(x, 706, 4, 150, mez(c, (1, 1, 1), .55), zo=-699, gr=q.gr); q.la.glow(x, 706, 30, 110, c, ch=lu.ve(.42), zo=-698, gr=q.gr); q.la.glow(x, 588, 46, 12, c, ch=lu.ve(.42), zo=-400, gr=q.gr)
    niebla(lu, (.45, .45, .68))
def caja_neon(lu, k, x0, x1, y0, y1, c, z, paso=38, r=None):
    """cubo negro de mosaico con las juntas de neon y su cara de arriba en perspectiva."""
    w, d = x1 - x0, 13; k.la.rect((x0 + x1) / 2, (y0 + y1) / 2, w, y1 - y0, (.030, .028, .050), zo=z, gr=k.gr); k.la.quad((x0, y1 - 1), (x1, y1 - 1), (x1 - 9, y1 + d - 2), (x0 + 9, y1 + d - 2), (.085, .075, .135), zo=z - 1, gr=k.gr) if 0 else None; n = max(1, round(w / paso)); L_ = lambda a, b, c_, d_, e=1.2: (k.la.line(a, b, c_, d_, e * 3.4, c, ch=lu.ve(.30), zo=z + 2, gr=k.gr, hd=True), k.la.line(a, b, c_, d_, e, mez(c, (1, 1, 1), .35), zo=z + 3, gr=k.gr))
    for i in range(n): xa, xb = x0 + w * i / n, x0 + w * (i + 1) / n; k.la.tri((xa, y1), (xb, y1), (xb, y1 - 60), (.060, .054, .095), zo=z + 1, gr=k.gr, hd=True); i and L_(xa, y1 if i % 3 else y1 - 38, xa, y0, 1.)
    [L_(x0, y, x1, y, 1.) for y in np.arange(y1 - 38, y0, -38)]; L_(x0, y1 - .8, x1, y1 - .8, 2.); L_(x0 + .8, y0, x0 + .8, y1, 1.8); L_(x1 - .8, y0, x1 - .8, y1, 1.8)
def p_tunel(lu, J, Q, V, pin, hoy, a, b, r, C, corto):
    N = ((.35, .85, 1), (.85, .40, 1)); k = J.p.tinta(-520); [caja_neon(lu, k, max(x0, a - 30), min(x1, b + 30), 490, y, N[i % 2], -520 + i % 2 * 8) for i, (x0, x1, y) in enumerate(V)]; q = J.p.tinta(-210)
    for x, y, i, w in filas(lu.L, pin): pie(J, ('t_tunel_pico', 't_tunel_pico2')[i % 2], x, y, -200 + i, e=w / 16); halo(lu, q, x, y + 12, 26, 28, N[i % 2], .42)
    bajos(J, hoy, lambda x, y, i: pie(J, ('t_tunel_pico', 't_tunel_pico2')[i % 2], x, y - 6, -200, e=1.2))
    g = lu.L.group(); k = J.p.tinta(-640, gr=[g]); [(caja_neon(lu, k, x, x + 128, 776 + i % 2 * 16, 870, N[i % 2], -640), pie(J, 't_tunel_cuelga2', x + 64, 777 + i % 2 * 16, -600, al=-1, gr=[g]), pie(J, 't_tunel_cuelga', x + 34, 777 + i % 2 * 16, -600, al=-1, gr=[g])) for i, x in enumerate(np.arange(a + 60, b, 300))]; llegada(lu, g, 0, 90)
    p = Plano(lu, 0, -5, -940, ky=1.); FX, FY = 62, 12                                           # aros cuadrados que vienen desde la luz del fondo
    for i in range(4):
        g = lu.L.group(); q = p.tinta(-940 + i, gr=[g]); ce = lu.punto(q, FX, FY); c = N[i % 2]; R = 30; A = [(FX + R * 1.5 * math.cos(math.radians(22.5 + j * 45)), FY + R * math.sin(math.radians(22.5 + j * 45))) for j in range(8)]; [q.la.line(*u, *v, 1.3, c, ch=lu.ve(.58), zo=-940, gr=q.gr) for u, v in zip(A, A[1:] + A[:1])]; lu.T.scale(.07, g, ce, .3 + i * .5, .3 + i * .5, 0); lu.T.scale(lu.t0 + .02, g, ce, 9, 9, .46, 3, 2.); lu.T.rot(lu.t0 + .02, g, ce, 40 * (-1) ** i, .46)
    pulso(lu, lu.pf.tinta(-930), *PUM(lu), [(FX, FY, 200, 170, (.35, .80, 1)), (FX, FY, 70, 60, (1, 1, 1))], .42)
def p_japon(lu, J, Q, V, pin, hoy, a, b, r, C, corto):
    pm = Plano(lu, .62, -3, -700); w = (lu.L.x(lu.t1) - lu.L.x(lu.t0)) * .62 / 2 + 400
    for i, x in enumerate(np.arange(-w + 90, w, 430 if not corto else 620)):                    # cerezos enteros: tronco torcido y dos copas que se mecen distinto
        q = pm.tinta(-705); yb = -190; H = 150 + i % 2 * 26; T_ = [(x + 9 * math.sin(u * 3.2 + i), yb + H * u, 13 - 7.5 * u) for u in (0, .2, .4, .6, .8, 1.)]; o, cl = (.115, .070, .085), (.24, .145, .165)
        for (x0, y0, w0), (x1, y1, w1) in zip(T_, T_[1:]): q.la.quad((x0 - w0, y0), (x0 + w0, y0), (x1 + w1, y1), (x1 - w1, y1), o, zo=-705, gr=q.gr); q.la.quad((x0 - w0 * .8, y0), (x0 - w0 * .1, y0), (x1 - w1 * .1, y1), (x1 - w1 * .8, y1), cl, zo=-704, gr=q.gr)
        xt, yt = T_[-1][:2]; [q.la.line(T_[j][0], T_[j][1], xt + d, yt + h, e_, o, zo=-706, gr=q.gr) for j, d, h, e_ in ((3, -64, 26, 6), (4, 60, 34, 5), (4, -20, 62, 5))]
        for sg in (-1, 1): g = lu.L.group(); pm.imagen('t_japon_flor', xt + sg * 78, yt + 34 + sg * 5, z=-700 + sg, ancho=0, poco=.4, e=1.42, espejo=sg < 0, gr=[g]); mece(lu, g, 3.4 * sg, 1.6, 1.90476, fase=i * .4 + (sg > 0) * .5)
    for i, (x0, x1, y) in enumerate(V): tapiz(J, 't_japon_plat', x0, x1, y, -520 + i % 2 * 60, a, b, e=1.35, sup=4, fondo=FO['japon'])
    k = J.p.tinta(-210)
    for x, y, i, w in filas(lu.L, pin): (pie(J, 't_japon_cristal', x, y, -200 + i, e=w / 24), halo(lu, k, x, y + 10, 26, 24, (1, .4, .85), .42)) if i % 2 == 0 else pie(J, 't_japon_pico', x, y, -190 + i, e=w / 14)
    bajos(J, hoy, lambda x, y, i: pie(J, 't_japon_pico', x, y - 6, -200, e=1.5)); techos(lu, J, 't_japon_techo', a, b, 480, 778, -640); g = lu.L.group(); llegada(lu, g, 0, 70)
    for i, x in enumerate(np.arange(a + 290, b, 480)): J.p.imagen('t_japon_techado', x, 784, z=-600, ancho=0, poco=.3, gr=[g]); cuelga(J, x, 784, [g], 34)
    for i, x in enumerate(np.arange(a + 180, b, 240)):                                          # faroles que se mecen, colgados de un hilo
        h = lu.L.group(); q = J.p.tinta(-590, gr=[h]); y = 772 + i % 2 * 12; q.la.rect(x, (y + 870) / 2, 1.2, 870 - y, (.10, .07, .08), zo=-592, gr=q.gr); pie(J, 't_japon_linterna', x, y, -580, al=-1, gr=[h]); halo(lu, q, x, y - 18, 34, 38, (1, .72, .34), .42); ce = lu.punto(q, x, 890); lu.T.rot(lu.t0 + .02, h, ce, 3 * (-1) ** i, .47, 1); ciclo(lu, 1.90476, [(.5, 1346, rot_(h, ce, -6 * (-1) ** i, .95, 1)), (1.45, 1346, rot_(h, ce, 6 * (-1) ** i, .95, 1))]) if not corto else None
    [pie(J, 't_japon_farol', x1 - 34, y, -300, e=.8) for x0, x1, y in V if x1 - x0 > 200 and not any(abs(x1 - 34 - q[0]) < 60 for q in pin) and lu.en(x1)]
    cae(lu, Plano(lu, .3, 5, 5, ky=1.), 42, ((1, .66, .80), (1, .80, .88), (.92, .48, .68)), 5, -90, -70); niebla(lu, (.52, .44, .62)); pulso(lu, lu.pf.tinta(-900), *PUM(lu), [(-236, 92, 120, 110, (.85, .78, 1))], .42)
def p_vapor(lu, J, Q, V, pin, hoy, a, b, r, C, corto):
    co, la_ = (.42, .27, .12), (.55, .38, .17); pm = Plano(lu, .55, -3, -720); w = (lu.L.x(lu.t1) - lu.L.x(lu.t0)) * .55 / 2 + 400; k = pm.tinta(-720)
    for i, x in enumerate(np.arange(-w + 40, w, 250)): engrane(lu, k, x, (-96, 124, -70)[i % 3], (74, 50, 60)[i % 3], (18, 13, 15)[i % 3], sc1(co, .62), (60, -90, 75)[i % 3] * (-1) ** i, (.055, .036, .028), -720 + i * 8)
    for i, (x0, x1, y) in enumerate(V): tapiz(J, ('t_vapor_plat', 't_vapor_plat')[i % 2], x0, x1, y, -520 + i % 2 * 60, a, b, e=1.3, sup=2.5, fondo=FO['vapor'])
    for x, y, i, w in filas(lu.L, pin): pie(J, ('t_vapor_pico', 't_vapor_pico2', 't_vapor_pico3')[i % 3], x, y, -200 + i, e=w / 21)
    bajos(J, hoy, lambda x, y, i: pie(J, 't_vapor_pico', x, y - 6, -200)); g = lu.L.group(); k = J.p.tinta(-640)
    for i, x in enumerate(np.arange(a + 100, b, 300)): y = 788 + i % 2 * 10; [k.la.rect(x + d, 834, 2.4, 92, (.10, .085, .07), zo=-645, gr=k.gr + [g]) for d in (-24, 24)]; J.p.imagen('t_vapor_flota', x, y, z=-630, ancho=0, poco=.3, gr=[g]); engrane(lu, J.p.tinta(-640), x + 2, y - 8, 15, 11, la_, 160 * (-1) ** i, None, -640)
    llegada(lu, g, 0, 80)
    for i, x in enumerate(np.arange(a + 250, b, 300)): h = lu.L.group(); q = J.p.tinta(-600, gr=[h]); q.la.rect(x, 830, 1.6, 90, (.12, .09, .07), zo=-601, gr=q.gr); pie(J, 't_vapor_lampara', x, 788, -590, al=-1, gr=[h]); halo(lu, q, x, 770, 42, 44, (1, .66, .26), .42); ce = lu.punto(q, x, 880); not corto and ciclo(lu, .95238, [(0, 1346, rot_(h, ce, 7, .47619, 1)), (.47619, 1346, rot_(h, ce, -7, .47619, 1))])
    for i, (x0, x1, y) in enumerate(V):
        if x1 - x0 > 150 and lu.en(x0 + 44): vapor(lu, J.p.tinta(-560), x0 + 44, y + 4, 90, 9, i, (.70, .62, .54), .30, .95238, 3, -26)
    [pie(J, 't_vapor_foco', x0 + 22, y, -300) for x0, x1, y in V if lu.en(x0 + 22) and x1 - x0 > 150]; cae(lu, Plano(lu, .3, 5, 5, ky=1.), 24, ((1, .72, .24), (1, .50, .14)), 5, -60, 60, (.8, 1.6)); pulso(lu, lu.pf.tinta(-900), *PUM(lu), [(95, 60, 170, 160, (1, .84, .50))], .42); niebla(lu, (.42, .32, .24))
def p_cielo(lu, J, Q, V, pin, hoy, a, b, r, C, corto):
    for i, (x0, x1, y) in enumerate(V): tapiz(J, 't_cielo_plat', x0, x1, y, -520 + i % 2 * 60, a, b, sup=2.5, fondo=FO['cielo'])
    for x, y, i, w in filas(lu.L, pin): pie(J, ('t_cielo_pico', 't_cielo_pico2')[i % 2], x, y, -200 + i, e=w / 23)
    for b_, c, h in Q.nave:                                                                     # columna abajo y ruina colgada arriba, con cristales en las puntas
        x = Q.X(b_); y = c - h; J.p.imagen('t_cielo_columna', x, y - 82, z=-560, ancho=0, poco=.4, e=1.35); Mp = piezas('t_cielo_flota')[2]; H = Mp['h'] / Mp['px']; J.p.imagen('t_cielo_flota', x, y - 15 - H / 2 * .74, z=-500, ancho=0, poco=.4, e=.74); pie(J, 't_cielo_pico2', x, y - 19, -400, e=.95); Mt = piezas('t_cielo_techo')[2]; H = Mt['h'] / Mt['px'] * .80; J.p.imagen('t_cielo_techo', x, c + h + 24 + H / 2, z=-540, ancho=0, poco=.4, e=.80); cuelga(J, x, c + h + 24 + H / 2, (), 22, (.46, .44, .62)); [pie(J, n, x + d, c + h + 25, -420, al=-1, e=.98) for n, d in (('t_cielo_cuelga', -10), ('t_cielo_cuelga2', 14))]; q = J.p.tinta(-410); halo(lu, q, x, y - 6, 34, 30, (.80, .62, 1), .30); halo(lu, q, x, c + h + 10, 34, 30, (.80, .62, 1), .30)
    p = Plano(lu, .22, -3, -760, ky=1.); k = p.tinta(-760); [k.la.glow(x + r.uniform(-30, 30), -146 + r.uniform(-14, 22), r.uniform(60, 110), r.uniform(26, 44), r.choice(((.62, .56, .86), (.78, .70, .94), (.48, .44, .76))), ch=lu.ve(.58), zo=-760, gr=k.gr, hd=i % 2) for i, x in enumerate(np.arange(-480, 560, 42))]
    p = Plano(lu, .8, 5, 5); k = p.tinta(5); w = 760; [k.la.glow(x + r.uniform(-20, 20), -168 + r.uniform(-10, 10), r.uniform(50, 90), r.uniform(20, 34), r.choice(((.86, .80, 1), (.70, .64, .92))), ch=lu.ve(.58), zo=5, gr=k.gr, hd=i % 2) for i, x in enumerate(np.arange(-w, w, 46))]
    q0 = lu.pf.tinta(-920)
    for i in range(5): t = lu.t0 + .05 + i * .38; g = lu.L.group(); q = q0.sub(gr=[g]); x, y = r.uniform(-150, 380), r.uniform(70, 170); q.la.tri((x, y), (x + 62, y + 32), (x + 60, y + 35), (.86, .86, 1), ch=lu.ve(.76), zo=-920, gr=q.gr); q.la.glow(x, y, 7, 7, (1, 1, 1), ch=lu.ve(.76), zo=-919, gr=q.gr); lu.T.alpha(.06, g, 0, 0); lu.T.alpha(t, g, 1, .05); lu.T.move(t, g, -190, -98, .5); lu.T.alpha(t + .3, g, 0, .18)
    G = [lu.L.group() for _ in range(3)]
    for i in range(33): q = q0.sub(gr=[G[i % 3]]); x, y = r.uniform(-420, 420), r.uniform(0, 178); q.la.glow(x, y, 5, 1., (1, 1, 1), ch=lu.ve(.76), zo=-918, gr=q.gr); q.la.glow(x, y, 1., 5, (1, 1, 1), ch=lu.ve(.76), zo=-918, gr=q.gr)
    for i, g in enumerate(G): ciclo(lu, .95238, [(i * .3, 1007, alf_(g, .15, .22)), (i * .3 + .3, 1007, alf_(g, 1, .22))])
    cae(lu, Plano(lu, .3, 5, 6, ky=1.), 15, ((1, .97, 1), (.86, .82, 1)), 6, -60, -40, (4, 7)); pulso(lu, q0, *PUM(lu), [(60, 60, 230, 110, (.80, .40, 1))], .30)
def p_ny(lu, J, Q, V, pin, hoy, a, b, r, C, corto):
    for i, (x0, x1, y) in enumerate(V): tapiz(J, ('t_ny_plat', 't_ny_plat2')[i % 2], x0, x1, y, -520 + i % 2 * 60, a, b, e=1.3, sup=7, fondo=FO['ny']); ventanas(J, V, a, b, ((1, .74, .34), (.95, .45, .60), (.35, .75, .85)), (.17, .055, .17), r)
    k = J.p.tinta(-200); P = ((1, .42, .85), (.40, .92, 1))
    for x, y, i, w in filas(lu.L, pin): halo(lu, k, x, y + 12, 24, 28, P[i % 2], .42); k.la.tri((x - w * .54, y - 1), (x + w * .54, y - 1), (x, y + 32), (1, 1, 1), zo=-199, gr=k.gr); k.la.tri((x - w * .38, y + 2), (x + w * .38, y + 2), (x, y + 26), (.10, .04, .13), zo=-198, gr=k.gr); k.la.tri((x - w * .20, y + 4), (x + w * .20, y + 4), (x, y + 17), P[i % 2], zo=-197, gr=k.gr)
    bajos(J, hoy, lambda x, y, i: (k.la.tri((x - 13, y - 10), (x + 13, y - 10), (x, y + 20), (1, 1, 1), zo=-199, gr=k.gr), k.la.tri((x - 9, y - 7), (x + 9, y - 7), (x, y + 14), (.10, .04, .13), zo=-198, gr=k.gr))); techos(lu, J, 't_ny_techo', a, b, 420, 780, -640, e=1.15)
    [pie(J, 't_ny_tinaco', x0 + (x1 - x0) * .62, y + 1, -540, e=1.35) for x0, x1, y in V if x1 - x0 > 260 and not any(abs(x0 + (x1 - x0) * .62 - q[0]) < 50 for q in pin) and lu.en(x0 + (x1 - x0) * .62)]
    aves(lu, lu.pf, [(-300 + i * 15, 96 + abs(i - 3) * 6, .62) for i in range(7)], -900, 150, 22, (.10, .05, .13)); q = lu.pf.tinta(-905); G = [lu.L.group() for _ in range(3)]
    for i in range(30): u = q.sub(gr=[G[i % 3]]); u.la.rect(r.uniform(-250, 380), r.uniform(-60, 40), 2.4, 3.2, (1, .86, .45), zo=-905, gr=u.gr)
    for i, g in enumerate(G): ciclo(lu, .47619 * (2 + i), [(i * .2, 1007, alf_(g, .1, .05)), (.47619 + i * .2, 1007, alf_(g, 1, .05))])
    pulso(lu, lu.pf.tinta(-930), *PUM(lu), [(-150, 10, 260, 90, (1, .52, .20))], .42)
def estrella(k, x, y, R, r_, n, c, z, sem=1): 
    q = random.Random(sem); P = [(x + (R * q.uniform(.84, 1.12) if i % 2 == 0 else r_) * 1.45 * math.cos(math.pi * i / n), y + (R * q.uniform(.84, 1.12) if i % 2 == 0 else r_) * math.sin(math.pi * i / n)) for i in range(2 * n)]; [k.la.tri((x, y), P[i], P[(i + 1) % (2 * n)], c, zo=z, gr=k.gr) for i in range(2 * n)]
def p_comic(lu, J, Q, V, pin, hoy, a, b, r, C, corto):
    N_ = (.045, .025, .07); CR = (.97, .94, .86)
    for i, (x0, x1, y) in enumerate(V): tapiz(J, ('t_comic_plat', 't_comic_plat2')[i % 2], x0, x1, y, -520 + i % 2 * 60, a, b, e=1.3, sup=8, fondo=FO['comic']); ventanas(J, V, a, b, ((1, .84, .42), (1, .60, .40)), (.045, .025, .07), r, 1.6)
    k = J.p.tinta(-200)
    for x, y, i, w in filas(lu.L, pin): k.la.tri((x - w * .58, y - 2), (x + w * .58, y - 2), (x, y + 34), N_, zo=-200, gr=k.gr); k.la.tri((x - w * .44, y), (x + w * .44, y), (x, y + 28), (1, 1, 1), zo=-199, gr=k.gr); k.la.tri((x + w * .02, y), (x + w * .44, y), (x, y + 28), (.16, .10, .22), zo=-198, gr=k.gr)
    bajos(J, hoy, lambda x, y, i: (k.la.tri((x - 14, y - 10), (x + 14, y - 10), (x, y + 20), N_, zo=-200, gr=k.gr), k.la.tri((x - 10, y - 8), (x + 10, y - 8), (x, y + 14), (1, 1, 1), zo=-199, gr=k.gr))); techos(lu, J, 't_comic_techo', a, b, 360, 778, -640, e=1.1)
    [pie(J, 't_comic_tinaco', x0 + (x1 - x0) * .5, y + 1, -540, e=1.3) for x0, x1, y in V if x1 - x0 > 260 and not any(abs(x0 + (x1 - x0) * .5 - q[0]) < 50 for q in pin) and lu.en(x0 + (x1 - x0) * .5)]
    p = Plano(lu, 0, 5, 30, ky=1.); k = p.tinta(30)                                             # las vinetas: marcos color papel con filo de tinta que se corren con cada golpe
    for i, (x0, y0, x1, y1) in enumerate(((-400, 118, 400, 160), (-400, -158, 400, -118), (-150, 140, -190, 190), (120, 156, 150, 200), (60, -140, 30, -190))): g = lu.L.group(); q = k.sub(gr=[g]); [q.la.line(x0, y0, x1, y1, w, c, zo=z, gr=q.gr) for w, c, z in ((13, N_, 30), (8.5, CR, 31))]; llegada(lu, g, (300, -300, 0, 0, 0)[i], (0, 0, 80, 80, -80)[i], .22)
    q = lu.pf.tinta(-930)
    for i in range(6):                                                                          # tramas de puntos que laten
        for j in range(5): R = 3.4 - j * .5; q.la.disc(-395 + i * 11 + j % 2 * 5, 165 - j * 10, R, (.98, .42, .38), zo=-930, gr=q.gr, hd=j > 2)
    for i, (b_, x, y, c) in enumerate(((280, 150, 86, (1, .86, .12)), (281, -20, 108, (.35, .90, 1)), (282, 210, 104, (1, .42, .72)), (283, 60, 92, (.55, 1, .35)))):       # PUM! con cada bombo
        g, ge = lu.L.group(), lu.L.group(); q = Plano(lu, 0, 5, -400 + i * 10, ky=1.).tinta(-400 + i * 10, gr=[g, ge]); ce = lu.punto(q, x, y, g); estrella(q, x, y, 37, 23, 9, N_, -400 + i * 10, i); estrella(q, x, y, 33, 20, 9, c, -399 + i * 10, i); q.la.disc(x, y, 29, (1, 1, .94), ry=14, zo=-398 + i * 10, gr=q.gr); q.z = -396 + i * 10; W_ = ('POW', 'BOOM', 'BAM', 'ZAZ')[i]; texto(q, W_, x, y, 15, 3.6, (.80, .06, .14)); t = Bt(b_); lu.T.alpha(.06, g, 0, 0); lu.T.alpha(t + .01, g, 1, 0); lu.T.scale(.08, ge, ce, .4, .4, 0); lu.T.scale(t + .01, ge, ce, 2.8, 2.8, .09, 2, 2); lu.T.scale(t + .11, ge, ce, .9, .9, .12, 1); lu.T.alpha(t + .36, g, 0, .08)
    pulso(lu, lu.pf.tinta(-931), *PUM(lu), [(60, 10, 260, 90, (1, .80, .30))], .42)
def p_boceto(lu, J, Q, V, pin, hoy, a, b, r, C, corto):
    """el mundo apenas en lapiz, sobre papel: se traza de golpe mientras canta "close to me"."""
    pa, li = (.90, .86, .77), (.17, .15, .16); p = Plano(lu, 0, -5, -999, ky=1.); k = p.tinta(-999); k.la.rect(0, 0, 900, 460, pa, zo=-999, gr=k.gr); [k.la.rect(0, y, 900, .7 if j % 4 else 1.4, (.74, .70, .62), zo=-998, gr=k.gr) for j, y in enumerate(range(-200, 210, 25))]; q = Plano(lu, 1., -5, -997).tinta(-997); w = (lu.L.x(lu.t1) - lu.L.x(lu.t0)) / 2 + 420; [q.la.rect(x, 0, .7 if j % 4 else 1.4, 460, (.74, .70, .62), zo=-997, gr=q.gr) for j, x in enumerate(np.arange(-w, w, 25))]
    G = [lu.L.group() for _ in range(4)]; ln = lambda x0, y0, x1, y1, w=1.5, g=0: [k.la.line(x0 + d, y0 + d * .6, x1 - d, y1 - d * .4, w_, li, ch=None, zo=-300, gr=k.gr + [G[g]]) for d, w_ in ((0, w), (1.6, w * .5))]; k = J.p.tinta(-300)
    for i, (x0, x1, y) in enumerate(V):
        x0, x1 = max(x0, a - 20), min(x1, b + 20); ln(x0 - 6, y, x1 + 6, y, 2.4, 0); ln(x0, y + 5, x0, 480, 2, 1); ln(x1, y + 5, x1, 480, 2, 1); k.la.rect((x0 + x1) / 2, (y + 486) / 2, x1 - x0, y - 486, (.84, .79, .69), zo=-320, gr=k.gr) if x1 - x0 < 420 else [k.la.rect(x0 + (x1 - x0) * (j + .5) / 3, (y + 486) / 2, (x1 - x0) / 3 + .4, y - 486, (.84, .79, .69), zo=-320, gr=k.gr) for j in range(3)]
        [ln(x, y - 3, x - 34, y - 37, .9, 2) for x in np.arange(x0 + 40, x1, 15)]
    for x, y, i, w in filas(lu.L, pin): k.la.tri((x - w / 2, y), (x + w / 2, y), (x, y + 30), li, zo=-300, gr=k.gr); k.la.tri((x - w * .36, y + 2), (x + w * .36, y + 2), (x, y + 24), pa, zo=-299, gr=k.gr)
    q = Plano(lu, .35, -3, -700, ky=1.).tinta(-700); l2 = lambda P, w_, g: [q.la.line(*u, *v, w_, (.42, .38, .36), zo=-700, gr=q.gr + [G[g]]) for u, v in zip(P, P[1:])]        # lo que viene, a lapiz: monte, bosque, luna y arcos
    l2([(-430, -30), (-330, 40), (-286, 14), (-200, 78), (-130, 20), (-60, 52), (30, -10), (120, 44), (214, -6), (300, 58), (430, -20)], 1.3, 1); l2([(-86 + 42 * math.cos(j * math.pi / 9), 104 + 42 * math.sin(j * math.pi / 9)) for j in range(19)], 1.4, 2); [l2([(-86 + u - 13, 104 + v - 13), (-86 + u + 13, 104 + v + 13)], .7, 2) for u, v in ((8, -8), (14, -14), (20, -20), (2, -2))]
    for i, x in enumerate((-392, -352, -262, -238, 168, 196, 262, 338, 372)): h = 62 + i % 3 * 16; [l2([(x - 19 + j * 4, -60 + j * h * .28), (x, -60 + j * h * .28 + h * .42), (x + 19 - j * 4, -60 + j * h * .28), (x - 19 + j * 4, -60 + j * h * .28)], 1.1, i % 2) for j in range(3)]; l2([(x, -60), (x, -84)], 2, 1)
    for x in (-170, 60): l2([(x - 34, -84), (x - 34, 6), (x + 34, 6), (x + 34, -84)], 1.7, 2); l2([(x + 20 * math.cos(j * math.pi / 8), -40 + 26 * math.sin(j * math.pi / 8)) for j in range(9)], 1.4, 3); l2([(x - 20, -40), (x - 20, -84)], 1.4, 3); l2([(x + 20, -40), (x + 20, -84)], 1.4, 3)
    q = Plano(lu, 0, -1, -400, ky=1.).tinta(-400); l3 = lambda P, w_, g, c=li: [q.la.line(*u, *v, w_, c, zo=-400, gr=q.gr + [G[g]]) for u, v in zip(P, P[1:])]; cx_, cy_, h_ = 212, 78, 46; A_ = [(cx_ - h_, cy_ - h_), (cx_ + h_, cy_ - h_), (cx_ + h_, cy_ + h_), (cx_ - h_, cy_ + h_), (cx_ - h_, cy_ - h_)]; B_ = [(u + 26, v + 20) for u, v in A_]        # el cubo, con sus medidas
    l3(A_, 2.6, 0); l3(B_[1:4], 2., 1); [l3([A_[j], B_[j]], 2., 1) for j in (1, 2, 3)]; [l3([(cx_ + u - 9, cy_ + v - 11), (cx_ + u + 9, cy_ + v - 11), (cx_ + u + 9, cy_ + v + 11), (cx_ + u - 9, cy_ + v + 11), (cx_ + u - 9, cy_ + v - 11)], 1.8, 2) for u, v in ((-20, 14), (20, 14))]; l3([(cx_ - 28, cy_ - 24), (cx_ + 28, cy_ - 24), (cx_ + 28, cy_ - 14), (cx_ - 28, cy_ - 14), (cx_ - 28, cy_ - 24)], 1.8, 2)
    az = (.20, .36, .62); l3([(cx_ - h_, cy_ - h_ - 14), (cx_ + h_, cy_ - h_ - 14)], 1., 3, az); [l3([(cx_ + u, cy_ - h_ - 20), (cx_ + u, cy_ - h_ - 8)], 1., 3, az) for u in (-h_, h_)]; l3([(cx_ - h_ - 14, cy_ - h_), (cx_ - h_ - 14, cy_ + h_)], 1., 3, az); [l3([(cx_ - h_ - 20, cy_ + u), (cx_ - h_ - 8, cy_ + u)], 1., 3, az) for u in (-h_, h_)]; l3([(cx_ - 78, cy_ - 78), (cx_ + 78, cy_ + 78)], .6, 3, az); l3([(cx_ - 78, cy_ + 78), (cx_ + 78, cy_ - 78)], .6, 3, az)
    for i in range(0): x, y = a + 200 + i * 150, 740 + i % 2 * 26; R = 26; A = [(x + R * math.cos(j * math.pi / 4), y + R * math.sin(j * math.pi / 4)) for j in range(9)]; [ln(*u, *v, 1.4, 3) for u, v in zip(A, A[1:])]; ln(x - 40, y, x + 40, y, .8, 3); ln(x, y - 40, x, y + 40, .8, 3)
    for i, g in enumerate(G): lu.T.alpha(.06, g, 0, 0); lu.T.alpha(lu.t0 + .03 + i * .09, g, 1, .07)
PIEL = dict(ruina=p_ruina, lego=p_lego, cristal=p_cristal, tunel=p_tunel, japon=p_japon, vapor=p_vapor, cielo=p_cielo, ny=p_ny, comic=p_comic, boceto=p_boceto)
ESTILOS = [(f'pum{i}', estilo(n, a, b, i)) for i, (n, a, b) in enumerate(PUMS)]
