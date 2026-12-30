"""Escena 4 (45.7-60.9 s): la disco. Se quedan la bola, los arcos y la pista de la v9; nuevos: pareja que baila bajo la bola, pinchadiscos, gente que baila
en la pista (dos distancias) y, en la segunda mitad, un coche con suspension que salta al ritmo."""
from ciudad import *
D0, D1, D2 = tq(24), tq(28), tq(32)
RAMP['cian'] = ((0, (.002, .006, .016)), (.18, (.004, .030, .070)), (.42, (.010, .16, .30)), (.62, (.05, .50, .72)), (.80, (.34, .86, 1)), (1, (.88, 1, 1)))
def mesa(sh, k, x, y, t0, t1, lz):
    """mesa del pinchadiscos con altavoces que bombean, platos y luces."""
    L, T = sh.L, sh.T; cuadros(sh, k, [f'dj{i}' for i in range(4)], t0, t1, BEAT / 2, x, y + 10, 1.28, seq=(0, 1, 0, 1, 0, 1, 0, 1, 2, 3, 2, 3, 2, 3, 0, 1), ch=dict(objeto=lz.lp), gain=.92)
    k.poly([(x - 72, y + 12), (x + 72, y + 12), (x + 80, y + 4), (x - 80, y + 4)], (.05, .13, .50)); k.rect(x, y + 3, 162, 3, sc(CYC, .95), ch=lz.lp)
    for s in (-1, 1): k.disc(x + s * 46, y + 11, 21, (.10, .20, .52), ry=5.2); k.disc(x + s * 46, y + 12, 19, (.006, .012, .045), ry=4.6); k.disc(x + s * 46, y + 12, 7, PKC if s < 0 else AZC, ry=1.8, ch=lz.tl); k.line(x + s * 64, y + 18, x + s * 54, y + 13, 1.6, ICEC)
    for i in range(6): k.rect(x - 15 + i * 6, y + 9, 3.2, 2.4, (PKC, CYC, ICEC)[i % 3], ch=lz.w[i % 3])
    k.poly([(x - 80, y + 2), (x + 80, y + 2), (x + 72, y - 46), (x - 72, y - 46)], (.012, .032, .140)); k.poly([(x - 34, y - 1), (x + 34, y - 1), (x + 31, y - 43), (x - 31, y - 43)], (.004, .010, .050)); w0, w1 = L.group(), L.group()
    for s in (-1, 1):
        X = x + s * 55; k.rect(X, y - 22, 37, 41, (.020, .055, .23)); k.disc(X, y - 22, 17.5, sc(AZC, .8), ch=lz.sg); k.disc(X, y - 22, 16, (.004, .010, .045)); cz = k.z
        for g, r in ((w0, 11.0), (w1, 13.0)): q = k.sub(gr=g, z=cz); q.disc(X, y - 22, r, (.05, .15, .62)); q.disc(X, y - 22, r * .80, (.010, .026, .110)); q.disc(X, y - 22, r * .36, ICEC if g == w1 else AZC); k.z = max(k.z, q.z)
    T.toggle(max(.05, t0 - .3), w1, False); hg, hc = L.group(), L.group(); o = k.la.put(GLOWS, x, y - 21, .05, .05, (0, 0, 0), gr=hc); o['135'] = '1'
    for r, c in ((1.42, (1, .62, .78)), (1.18, PKC)): k.z += 1; k._c(k.la.put(3623, x, y - 21, r, r, None, **k._kw(dict(gr=hg, zo=k.z, ch=lz.tl))), c)
    m = L.group(); sh.spawned(m, 1049, k51=w1, k56=1); sh.spawned(m, 1049, k51=w0, k56=0); sh.spawned(m, 1049, dly=.13, k51=w0, k56=1); sh.spawned(m, 1049, dly=.13, k51=w1, k56=0); sh.spawned(m, 2067, k51=hg, k71=hc, k150=1.18, k151=1.18, k10=.05, k30=3, k85=2); sh.spawned(m, 2067, dly=.06, k51=hg, k71=hc, k150=1.18, k151=1.18, k153=1, k154=1, k10=.28, k30=1, k85=2); return m
def podio(sh, k, x, y, r, t0, t1, lz):
    """tarima redonda con luces que corren por el borde."""
    k.disc(x, y - 7, r * 1.02, (.004, .010, .050), ry=r * .26); k.rect(x, y - 3.5, r * 2.04, 7, (.004, .010, .050)); k.disc(x, y, r * 1.02, sc(CYC, .95), ry=r * .26, ch=lz.lp); k.disc(x, y, r * .97, (.020, .055, .26), ry=r * .235); k.disc(x, y, r * .62, (.05, .16, .70), ry=r * .15, ch=lz.sg); k.disc(x, y, r * .57, (.024, .066, .31), ry=r * .135)
    for i in range(11): a = math.radians(200 + 14 * i); k.rect(x + r * 1.0 * math.cos(a), y - 7 + r * .27 * math.sin(a) + 2.6, r * .17 * abs(math.sin(a)) + 1.6, 2.6, PKC if i % 3 == 1 else ICEC, ch=lz.w[i % 3])
def s4(sh):
    L, T = sh.L, sh.T; rnd = random.Random(44); lz = Luces(L); c0 = L.channel(red(1)); L.strip([6286, 6287, 6288]); print('saltitos de la bola', brinca(L, 1864, -4))
    # al fondo: silueta de gente saltando, con la velocidad de la primera fila de la pista
    la, g = plano(sh, D0, D2, .93, ch=c0); k = Ink(la, 10); W = 720 + .07 * 387.42 * (D2 - D0); G = [L.group() for _ in range(3)]; publico(k, [-370 + 27 * i + rnd.uniform(-5, 5) for i in range(int(W / 27))], 3, .50, rnd, G, (.002, .005, .024), names=7, lejos=True, pies=True); rebota(sh, G, D0, D2, 3.2)
    # en la pista: bailarines que pasan (dos cuadros por golpe)
    la, g = plano(sh, D0, D2, .80, ch=c0); k = Ink(la, 80); W = 760 + .20 * 387.42 * (D2 - D0); A, B = [L.group() for _ in range(2)], [L.group() for _ in range(2)]; x = -340; i = 0; ks = [('bot', dict(ropa='azul', gorra='rosa')), ('cad', dict(ropa='pelo', pantalon='tela')), ('pas', dict(ropa='cian')), ('cad', dict(ropa='rosa', pantalon='tela')), ('pas', dict(ropa='tela', pantalon='azul')), ('bot', dict(ropa='pelo', gorra='azul'))]
    while x < -380 + W:
        n, col = ks[i % len(ks)]; s = rnd.uniform(.60, .68); fl = rnd.random() < .5; yf = -46 - 30 * (s - .6) * 5; pr = (A, B)[i % 2]; k.disc(x, yf + 1, 26 * s, (.002, .005, .020), ry=5 * s); z = k.z
        for f, g_ in zip((0, 2) if n != 'cad' else (0, 2), pr): q = k.sub(gr=g_, z=z); q.dib(f'{n}l{f}', x, yf + 50 * s, s, col=col, flipx=fl, gain=.85); k.z = max(k.z, q.z)
        x += rnd.uniform(118, 158); i += 1
    for pr, off in ((A, 0), (B, .5)):
        T.toggle(.06, pr[1], False)
        def acts(m, pr=pr, off=off): [(sh.spawned(m, 1049, dly=round((off + j) * BEAT, 3), k51=pr[1 - j], k56=1), sh.spawned(m, 1049, dly=round((off + j) * BEAT, 3), k51=pr[j], k56=0)) for j in (0, 1)]
        sh.loop(D0 + .03, D2 - .1, acts, 2 * BEAT)
    # la pareja bajo la bola
    la, g = plano(sh, D0, D2, 1, ch=c0); k = Ink(la, 800); podio(sh, k, 108, -104, 74, D0, D2, lz); cuadros(sh, k, [f'par{i}' for i in range(4)], D0, D2, BEAT, 108, -104 + 50 * 1.08, 1.08, ch={}, col=dict(a_ropa='rosa', a_pantalon='rosa', a_piel='piel', a_pelo='pelo', a_zapato='gris', a_silueta=(.004, .006, .020), a_labios=(.86, .16, .32), a_ojos=(.02, .015, .06)), gain=.95)
    sh.rec['pareja'] = (g, sh.pasos[-1])
    # el pinchadiscos (primera mitad)
    la, g = plano(sh, D0, D1, 1, ch=c0); k = Ink(la, 1500); m = mesa(sh, k, -196, -8, D0, D1, lz)
    for b in range(24, 28): [sh.fire(tq(b, s), m) for s in kick(b)]
    # el coche que salta (segunda mitad)
    la, g = plano(sh, D1, D2, 1, ch=c0); k = Ink(la, 1500); X, Y, s = -190, -74, 1.12; U_ = 38 * s; cg, body, piv, pf = (L.group() for _ in range(4)); k.disc(X, Y + 1, 100 * s, (.001, .003, .014), ry=9 * s, gr=cg); q = k.sub(gr=[cg, body]); q.dib('r_lado', X, Y + .62 * U_, s, col=dict(chapa='azul'), ch=dict(piloto=lz.tl, faro=lz.hl, drl=lz.hl)); q.rect(X, Y + .17 * U_, 100 * s, 2.2, PKC, ch=lz.sg); k.z = q.z
    for g_, xx in ((piv, X - 1.30 * U_), (pf, X + 1.34 * U_)): o = k.la.put(GLOWS, xx, Y + .345 * U_, .05, .05, (0, 0, 0), gr=[cg, g_]); o['135'] = '1'
    for z in (-1.30, 1.34): rueda(sh, k.sub(gr=cg), X + z * U_, Y + .345 * U_, .345 * U_, D1, D1 + 1.1, vel=520); k.z += 30
    T.move(.08, cg, -260, 0, 0); T.move(D1 + .01, cg, 260, 0, 1.05, 3, 2.4); fr, tr, bo = (L.group() for _ in range(3))
    for gm, pv, a in ((fr, piv, -9), (tr, pf, 8)): sh.spawned(gm, 1346, k51=body, k71=pv, k68=a, k10=.13, k30=3, k85=2); sh.spawned(gm, 1346, dly=.14, k51=body, k71=pv, k68=-a, k10=.24, k30=2, k85=2)
    sh.spawned(bo, 901, k51=body, k28=0, k29=11, k10=.12, k30=3, k85=2); sh.spawned(bo, 901, dly=.13, k51=body, k28=0, k29=-11, k10=.20, k30=2, k85=2)
    for b in range(28, 32):
        for i in range(4):
            if b == 28 and i < 3: continue
            sh.fire(tq(b, i * 4), (fr, tr, fr, bo)[(i + b) % 4])
    # ritmo
    K = sh.macro([('pulse', lz.w[0], 1.8, .04, .34), ('pulse', lz.lp, 1.5, .03, .28)]); cp = sh.macro([('pulse', lz.tl, 1.6, .05, .30), ('pulse', lz.sg, 1.7, .04, .30)]); ht = sh.macro([('pulse', lz.w[1], 1.7, .02, .16), ('pulse', lz.w[2], 1.6, .02, .16)])
    for b in range(24, 32): [sh.fire(tq(b, s), K) for s in kick(b)]; [sh.fire(tq(b, s), cp) for s in clap(b)]; [sh.fire(tq(b, s), ht) for s in hat(b)]
