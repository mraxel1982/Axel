"""casas.py: casas chaparras de vecindad y sus cosas (tinacos, macetas, nopales, toldos, antenas, ropa). 1 m = 30 u en el plano de juego."""
from util import *
PIN = dict(terracota=(.46, .17, .085), mostaza=(.58, .36, .10), turquesa=(.13, .33, .33), rosa=(.52, .22, .20), crema=(.60, .51, .38), verde=(.22, .31, .15), azulejo=(.20, .27, .36), ocre=(.42, .24, .09), blanco=(.62, .59, .53))
def pinturas(S, k=.32):
    for n, c in PIN.items(): S.mat('p_' + n, c, .85, tex='concreto', esc=.45, bump=.25, k=k)
    S.mat('tabique', (.36, .15, .085), .8, tex='ladrillo', esc=1., bump=.6, k=.35, k2=(.30, .27, .23)); S.mat('losa_', (.40, .37, .33), .8, tex='concreto', esc=.8, bump=.3); S.mat('zoc', (.16, .13, .115), .8, tex='concreto', esc=.7, bump=.2); S.mat('marco', (.56, .52, .45), .6); S.mat('hierro', (.028, .028, .030), .45, .7); S.mat('puertam', (.22, .10, .045), .6, tex='madera', esc=1.2, bump=.25); S.mat('puertav', (.05, .16, .12), .5, .2, tex='metal', esc=1.); S.mat('vidrio_', (.035, .045, .055), .08, .2); S.mat('teja', (.44, .165, .07), .7, tex='ruido', esc=1.4, k=.5); S.mat('hoja', (.055, .105, .028), .55); S.mat('hoja2', (.10, .15, .035), .55); S.mat('bugam', (.62, .035, .17), .5); S.mat('bugam2', (.75, .10, .26), .5); S.mat('barro', (.42, .16, .07), .75, tex='ruido', esc=3., k=.3); S.mat('tinaco', (.022, .022, .024), .42); S.mat('nopal', (.10, .19, .065), .6, tex='ruido', esc=4., k=.4); S.mat('espina', (.60, .47, .26), .5); S.mat('oxido', (.30, .115, .045), .7, .5, tex='metal', esc=3., k=.8); S.mat('cemento', (.30, .285, .26), .85, tex='concreto', esc=.9, bump=.3); S.emi('foquito', (1, .60, .26), 6.); S.emi('v_calida', (1, .55, .22), 1.7)
def ventana(S, x, y, z, w=1.2, h=1.2, luz=0, rejas=1, r=None):
    """hueco con marco, vidrio, cortina y rejas de herreria."""
    S.caja('marco', x - w / 2 - .09, x + w / 2 + .09, y - .07, y + .02, z - .09, z); S.caja('marco', x - w / 2 - .09, x + w / 2 + .09, y - .05, y + .02, z + h, z + h + .09); [S.caja('marco', a - .045, a + .045, y - .05, y + .02, z, z + h) for a in (x - w / 2 - .045, x + w / 2 + .045)]
    S.caja('v_calida' if luz else 'vidrio_', x - w / 2, x + w / 2, y - .012, y + .02, z, z + h); [S.caja('marco', a - .022, a + .022, y - .035, y, z, z + h) for a in (x,)]; S.caja('marco', x - w / 2, x + w / 2, y - .035, y, z + h * .66 - .02, z + h * .66 + .02)
    if luz: [S.caja('p_' + ('rosa' if luz == 1 else 'mostaza'), x + sg * w * .36 - w * .11, x + sg * w * .36 + w * .11, y - .02, y - .008, z, z + h) for sg in (-1, 1)]
    if rejas:
        n = max(4, int(w / .19))
        for i in range(n + 1): a = x - w / 2 + i * w / n; S.viga('hierro', (a, y - .16, z - .05), (a, y - .16, z + h + .03), .014, 5)
        for q in (0, .5, 1): S.viga('hierro', (x - w / 2 - .05, y - .16, z + h * q), (x + w / 2 + .05, y - .16, z + h * q), .018, 5)
        [aro(S, 'hierro', (x - w / 2 + (i + .5) * w / n, y - .165, z + h * .75), w / n * .42, .010, 9, 4) for i in range(n)]
def puerta(S, x, y, z, w=1., h=2.2, m='puertam'):
    S.caja('losa_', x - w / 2 - .25, x + w / 2 + .25, y - .45, y + .1, z, z + .12); S.caja('marco', x - w / 2 - .12, x + w / 2 + .12, y - .06, y + .02, z + .12, z + h + .14); S.caja('hierro', x - w / 2 - .01, x + w / 2 + .01, y - .068, y, z + .12, z + h + .01); S.caja(m, x - w / 2, x + w / 2, y - .075, y, z + .12, z + h)
    for i in range(2):
        for j in range(3): a = x - w / 2 + .09 + i * (w / 2 - .03); b = z + .28 + j * (h - .35) / 3; S.caja(m, a, a + w / 2 - .15, y - .11, y - .06, b, b + (h - .35) / 3 - .13)
    S.bola('oxido', (x + w * .38, y - .13, z + h * .5), .035, 8, 6)
def toldo(S, x, y, z, w=2.2, a='p_blanco', b='p_terracota', f=.9):
    n = int(w / .24)
    for i in range(n): u, v = x - w / 2 + i * w / n, x - w / 2 + (i + 1) * w / n; m = a if i % 2 else b; S.malla(m, [(u, y, z), (v, y, z), (v, y - f, z - .42), (u, y - f, z - .42), (v, y - f - .02, z - .60), ((u + v) / 2, y - f - .02, z - .66), (u, y - f - .02, z - .60)], [(0, 1, 2, 3), (3, 2, 4, 5, 6)])
def tinaco(S, x, y, z, k=1.):
    [S.caja('tabique', x + sg * .5 * k - .12, x + sg * .5 * k + .12, y - .3, y + .5, z, z + .45 * k) for sg in (-1, 1)]; S.caja('losa_', x - .8 * k, x + .8 * k, y - .5, y + .7, z + .45 * k, z + .55 * k); a = z + .55 * k; torno(S, 'tinaco', x, y + .1, [(.60 * k, a), (.62 * k, a + .05), (.62 * k, a + .25 * k), (.655 * k, a + .28 * k), (.655 * k, a + .34 * k), (.62 * k, a + .37 * k), (.62 * k, a + .66 * k), (.655 * k, a + .69 * k), (.655 * k, a + .75 * k), (.62 * k, a + .78 * k), (.60 * k, a + 1.0 * k), (.40 * k, a + 1.22 * k), (.20 * k, a + 1.27 * k), (.20 * k, a + 1.36 * k), (.02, a + 1.38 * k)], 28); S.viga('oxido', (x + .66 * k, y, a + .1), (x + .66 * k, y, z), .025, 6)
def matab(S, x, y, z, R=.42, flor=None, n=160, t=.08):
    """maceta de barro con planta."""
    torno(S, 'barro', x, y, [(R * .48, z), (R * .72, z + R * .95), (R * .82, z + R * .95), (R * .82, z + R * 1.15), (R * .70, z + R * 1.15)], 18); follaje(S, 'hoja', (x, y, z + R * 1.8), R * 1.05, n, t, 1, .9, ['hoja2'] + ([flor] if flor else []))
def bugambilia(S, x, y, z, w, h, n=900):
    r = S.rnd
    for i in range(int(6 * w)): a = x + r.uniform(-.5, .5) * w; b = z + h * (1 - r.random() ** 1.7 * (.4 + .6 * abs(a - x) / w)); follaje(S, 'bugam', (a, y - .12, b), r.uniform(.28, .5), int(n / (6 * w)), .085, .5, .9, ['bugam2', 'hoja', 'hoja2'])
def antena(S, x, y, z, h=1.6):
    S.viga('hierro', (x, y, z), (x, y, z + h), .022, 5); S.viga('hierro', (x - .75, y, z + h - .1), (x + .75, y, z + h - .02), .014, 4); [S.viga('hierro', (x + q, y, z + h - .1 + q * .05 - .30 + abs(q) * .1), (x + q, y, z + h - .1 + q * .05 + .30 - abs(q) * .1), .010, 4) for q in (-.7, -.45, -.2, .05, .3, .55)]
def nopalera(S, x, n=3, z=0., p=.5, alto=1.1):
    """nopales espinosos en su jardinera: pican."""
    r = S.rnd; w = n * p; cajab(S, 'barro', x - w / 2, x + w / 2, -.22, .3, z, z + .24, .03)
    def penca(c, a, k, nv):
        u = Vector((math.sin(a), 0, math.cos(a))); v = Vector((math.cos(a), 0, -math.sin(a))); o = Vector(c) + u * k; q = 16; V = []
        for sg in (-1, 1):
            for i in range(q): t = 2 * math.pi * i / q; V.append(tuple(o + u * math.cos(t) * k + v * math.sin(t) * k * .62 + Vector((0, sg * .05, 0))))
        V += [tuple(o + Vector((0, sg * .10, 0))) for sg in (-1, 1)]; S.malla('nopal', V, [(i, (i + 1) % q, 2 * q) for i in range(q)] + [(q + (i + 1) % q, q + i, 2 * q + 1) for i in range(q)] + [(i, q + i, q + (i + 1) % q, (i + 1) % q) for i in range(q)])
        for i in range(7): t = r.uniform(0, 6.3); d = r.uniform(.15, .85); b = o + u * math.cos(t) * k * d + v * math.sin(t) * k * .62 * d + Vector((0, -.09, 0)); [S.viga('espina', b, b + Vector((r.uniform(-.09, .09), -.06, r.uniform(.02, .09))), .006, 4, .002) for _ in range(2)]
        for i in range(9): t = -1.3 + 2.6 * i / 8; b = o + u * math.cos(t) * k + v * math.sin(t) * k * .62; S.viga('espina', b, b + (u * math.cos(t) + v * math.sin(t)) * .10, .010, 4, .002)
        if nv: [penca(o + u * k * .9 * math.cos(e) + v * k * .55 * math.sin(e), a + e * .8, k * r.uniform(.66, .8), nv - 1) for e in ((-.65, .6) if r.random() < .7 else (.1,))]
    for i in range(n): penca((x - w / 2 + (i + .5) * p, 0, z + .20), r.uniform(-.12, .12), alto * r.uniform(.21, .25), 1)
def vidrios(S, x, n=3, z=0., p=.62, h=.8):
    """filo de barda con vidrios rotos de botella."""
    r = S.rnd; [S.mat(a, c, .05, 0., trans=.55, e=c, ef=.12) for a, c in (('vv', (.10, .42, .16)), ('vc', (.55, .25, .05)), ('vt', (.55, .70, .70)))]; w = n * p; cajab(S, 'cemento', x - w / 2, x + w / 2, -.2, .25, z, z + .14, .03)
    for i in range(n * 4): a = x - w / 2 + (i + .5) * w / (n * 4); hh = h * r.uniform(.55, 1.) * (1 if i % 2 else .7); d = r.uniform(-.09, .09); b = r.uniform(.07, .12); y = r.uniform(-.1, .1); S.prisma(r.choice(('vv', 'vc', 'vt')), [(a - b, z + .1), (a + b, z + .1), (a + b * .8, z + hh * r.uniform(.3, .6)), (a + d, z + hh), (a - b * .7, z + hh * r.uniform(.35, .7))], y - .02, y + .02)
def casa(S, x0, x1, y, z, h, m, sem=0, pisos=1, techo='pretil', cosas=True, prof=4.):
    """casa chaparra: cuerpo, zoclo, pretil, puerta, ventanas, tabique descarapelado."""
    r = random.Random(sem); w = x1 - x0; S.caja(m, x0, x1, y, y + prof, z, z + h); S.caja('zoc', x0 - .01, x1 + .01, y - .03, y, z, z + .55); S.caja('losa_', x0 - .10, x1 + .10, y - .12, y + prof, z + h - .02, z + h + .12)
    if techo == 'pretil': S.caja(m, x0, x1, y - .02, y + .16, z + h + .12, z + h + .55); S.caja('losa_', x0 - .05, x1 + .05, y - .07, y + .21, z + h + .55, z + h + .63)
    if techo == 'teja':
        for i in range(int(w / .26) + 1): a = x0 - .2 + i * .27; S.viga('teja', (a, y - .75, z + h - .10), (a, y + .5, z + h + .52), .125, 8)
        S.caja('puertam', x0 - .15, x1 + .15, y - .72, y - .62, z + h - .26, z + h - .16)
    for _ in range(r.randrange(1, 3)):                                          # tabique a la vista donde se cayo el aplanado
        a, b = r.uniform(x0 + .5, x1 - .7), r.uniform(z + .8, z + h - .6); P = [(a + r.uniform(.35, .75) * math.cos(t) * 1.2, b + r.uniform(.25, .55) * math.sin(t)) for t in [2 * math.pi * i / 11 for i in range(11)]]; S.prisma('tabique', P, y - .012, y + .05)
    hp = h / pisos
    for p_ in range(pisos):
        zz = z + p_ * hp; n = max(1, int(w / 2.3)); pu = r.randrange(n) if p_ == 0 else -1
        for i in range(n):
            a = x0 + (i + .5) * w / n
            if i == pu: puerta(S, a, y, zz, 1., 2.15, r.choice(('puertam', 'puertav'))); S.viga('hierro', (a + .8, y, zz + 2.35), (a + .8, y - .25, zz + 2.4), .02, 5); S.bola('foquito', (a + .8, y - .28, zz + 2.32), .07, 8, 6); S.punto((a + .8, y - .5, zz + 2.2), (1, .62, .30), 26, .06)
            else:
                lz = r.choice((0, 0, 1, 2)); ventana(S, a, y, zz + 1.0, min(1.35, w / n * .55), 1.15, lz, 1)
                if r.random() < .5 and cosas: toldo(S, a, y - .05, zz + 2.62, min(1.9, w / n * .8), 'p_blanco', r.choice(('p_terracota', 'p_verde', 'p_mostaza')), .7)
                if p_ and cosas: S.caja('losa_', a - .9, a + .9, y - .55, y, zz + .72, zz + .84); [matab(S, a - .55 + q * .5, y - .3, zz + .84, .2, r.choice((None, 'bugam', 'bugam2')), 60, .05) for q in range(3)]; [S.viga('hierro', (a - .9 + q * .15, y - .55, zz + .84), (a - .9 + q * .15, y - .55, zz + 1.35), .011, 4) for q in range(13)]; S.viga('hierro', (a - .9, y - .55, zz + 1.35), (a + .9, y - .55, zz + 1.35), .02, 5)
