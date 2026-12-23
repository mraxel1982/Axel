"""Escena 5 (60.95-76.2 s). Primera mitad: tunel de carretera visto desde delante de los dos coches, con los arcos de luz alejandose al ritmo.
Segunda mitad: la espiral de hexagonos de la v9 (el tunel se vuelve hiperespacio)."""
from ciudad import *
from n8 import esconde
E0, E1, E2 = tq(32), tq(36), tq(40)
PERF = [(-6.6, 0), (-6.6, 3.0), (-4.2, 6.0), (4.2, 6.0), (6.6, 3.0), (6.6, 0)]      # seccion del tunel (m)
def s5a(sh):
    L, T = sh.L, sh.T; t0, t1 = E0, E1; rnd = random.Random(55); lz = Luces(L); per = BEAT / 2; VP = (6, 30)
    V = ViaR(sh, t0, t1, per, off=.42, vp=VP, f=400, h=1.15, D=10, S=6, near=.16, cuts=(.5, 1.5, 3.5)); base = V.la.sub(ch=L.channel(red(1)), zl=-5); P = V.P; v = VP; k = Ink(base, -990); k.lim = (440, 220)
    # paredes, techo y calzada: caras planas que van al punto de fuga
    zb = .05; Q = [P(x, y, zb) for x, y in PERF]; k.rect(0, 0, 1000, 640, (.003, .006, .022)); C = [(.010, .026, .110), (.007, .018, .078), (.004, .010, .044), (.007, .018, .078), (.010, .026, .110)]
    for (a, b), c in zip(zip(Q, Q[1:]), C): k.z += 1; k.tri(a, v, b, c, soft=1)
    k.z += 1; k.tri(Q[0], v, Q[-1], (.006, .013, .050), soft=1)
    for a, c in ((3.6, (.009, .022, .085)), (1.2, (.014, .040, .155))): k.z += 1; k.tri(P(-a, 0, zb), v, P(a, 0, zb), c, soft=1)
    for s in (-1, 1):
        c = AZC if s < 0 else PKC
        for y0, y1, q, ch in ((.95, 1.12, .95, lz.lp), (2.55, 2.66, .55, lz.sg)): k.z += 1; k.tri(P(s * 6.6, y0, zb), v, P(s * 6.6, y1, zb), sc(c, q), soft=1, ch=ch)                       # tiras de luz continuas en la pared
        k.z += 1; k.tri(P(s * 6.6, 0, zb), v, P(s * 6.6, .95, zb), sc(c, .10), soft=1); k.z += 1; k.tri(P(s * 5.2, 0, zb), v, P(s * 5.34, 0, zb), sc(ICEC, .55), soft=1)
        k.z += 1; k.tri(P(s * 6.0, 0, zb), v, P(s * 5.5, 0, zb), sc(c, .22), soft=1, ch=lz.lp)
    # fondo del tunel: arcos quietos y la boca por donde entraron
    for z in (11, 8.6, 7.0, 6.0): k.path([P(a, b, z) for a, b in PERF], V.n(.42, z), sc(AZC, .16 + 1.2 / z), closed=False, ch=lz.sg)
    k.poly([P(a, b, 15) for a, b in PERF], (.05, .16, .62)); k.poly([P(a * .7, b * .62, 15) for a, b in PERF], (.40, .62, 1))
    R = list(V.span()); a0 = R[0]
    for j in R:
        g = V.group(j); m = k.sub(gr=g); z = 60 + (j - a0) * 30; beat = (j % 2) == 0; pink = j % 8 == 0
        m.z = z; c = PKC if pink else AZC if beat else BLC
        # arco: hormigon oscuro y tubo de luz
        A = [P(x, y) for x, y in PERF]; w = V.n(1)
        if beat:
            m.path([P(x * 1.0, y) for x, y in PERF], w * .95, (.012, .030, .118)); m.path([P(x * .955, y * .965) for x, y in PERF], w * .30, c, ch=lz.tl if pink else lz.w[0]); m.path([P(x * .955, y * .965) for x, y in PERF], w * .10, mix(c, ICEC, .75), ch=lz.tl if pink else lz.w[0])
        else: m.path([P(x, y) for x, y in PERF], w * .42, (.016, .042, .165)); [m.disc(*P(s * 4.05, 5.85), w * .22, ICEC, ch=lz.w[1]) for s in (-1, 1)]
        for s in (-1, 1):
            x = s * 2.1; m.quad(P(x - .5, 6.0, .96), P(x + .5, 6.0, .96), P(x + .5, 6.0, 1.28), P(x - .5, 6.0, 1.28), ICEC if beat else sc(ICEC, .55), ch=lz.rf)                          # lamparas de techo y su reflejo
            m.quad(P(x - .34, 0, 1.0), P(x + .34, 0, 1.0), P(x + .34, 0, 1.22), P(x - .34, 0, 1.22), sc(AZC, .34 if beat else .20), ch=lz.rf)
            y0 = rnd.choice([1.35, 1.35, 3.0]); q0, q1 = 1.06, 1.06 + rnd.choice([.30, .46]); X = s * 6.6
            if y0 < 2: m.quad(P(X, 1.35, q0), P(X, 2.35, q0), P(X, 2.35, q1), P(X, 1.35, q1), sc(rnd.choice([BLC, AZC, CYC]), rnd.uniform(.35, .8)), ch=lz.w[(j + (s > 0)) % 3])                        # paneles que corren por la pared
            if (j + (s > 0)) % 4 == 1:
                for i in range(3): e = 1.0 + .16 * i; m.poly([P(X, 1.35, e), P(X, 1.85, e + .10), P(X, 2.35, e), P(X, 2.35, e + .06), P(X, 1.85, e + .16), P(X, 1.35, e + .06)], PKC if s > 0 else CYC, ch=lz.sg)
        m.z = 50; rayas(m, V, (-1.75, 1.75), L_=.36, w=.09)
    # los coches, de frente
    q = Ink(base, 1400); G = []
    for nm, skin, x0, y0, w, dx in (('f_rosa', 'rosa', 124, -64, 72, 0), ('f_azul', 'azul', -132, -92, 98, 0)):
        g = L.group(); G.append(g); c = q.sub(gr=g); c.la = q.la.sub(bx=q.la.bx + VP[0], by=q.la.by + VP[1]); c.disc(x0, y0 + 3, w * 1.10, (.001, .002, .008), ry=w * .15)
        c.lin((x0 - w * .95, y0 + 3), (x0 + w * .95, y0 + 3), (x0 - w * 1.3, y0 - w * .8), (.16, .34, .80) if skin == 'azul' else (.42, .16, .34), ch=lz.hl); c.dib(nm, col=dict(chapa=skin), ch=dict(faro=lz.hl, drl=lz.hl), gain=1.15, vmin=.1)
        F = ((-212, -46), (-119, -48)) if nm == 'f_azul' else ((79, -25), (173, -25))
        for fx, fy in F: c.glow(fx, fy, w * .42, w * .30, (.20, .42, 1), ch=lz.hl); c.glow(fx, fy, w * .72, w * .035, (.55, .75, 1), ch=lz.hl); c.disc(fx, fy, w * .045, (1, 1, 1), ch=lz.hl)
        # las lamparas del techo le suben por el parabrisas
        k_ = w / 98; W = L.group(); p = c.sub(gr=W); bx = x0 + (-6 if nm == 'f_azul' else 4) * k_; p.poly([(bx - 40 * k_, y0 + 60 * k_), (bx + 40 * k_, y0 + 60 * k_), (bx + 34 * k_, y0 + 68 * k_), (bx - 34 * k_, y0 + 68 * k_)], (.40, .60, 1)); T.alpha(t0 - .06, W, 0); sw = L.group()
        sh.spawned(sw, 1007, k51=W, k35=.85, k10=0); sh.spawned(sw, 901, k51=W, k28=5 * k_, k29=27 * k_, k10=.17, k30=2, k85=1.6); sh.spawned(sw, 1007, dly=.10, k51=W, k35=0, k10=.07); sh.spawned(sw, 901, dly=.19, k51=W, k28=-5 * k_, k29=-27 * k_, k10=0)
        [sh.fire(t0 + .04 + i * per + (.06 if nm == 'f_rosa' else 0), sw) for i in range(int((t1 - t0) / per) - 2)]; q.z = c.z
    B, A = G; T.move(t0 - .02, A, -170, -60, 0); T.move(t0 + .03, A, 170, 60, .7, 3, 2.4); T.move(t0 - .02, B, 210, -40, 0); T.move(t0 + .12, B, -210, 40, .8, 3, 2.4)
    for t, g, dx, dy, d in ((t0 + 1.0, A, 26, 4, 1.8), (t0 + 1.0, B, -12, -6, 1.8), (t0 + 2.9, A, -34, 6, 1.8), (t0 + 2.9, B, 26, 8, 1.8), (t0 + 4.8, A, 18, -8, 1.8), (t0 + 4.8, B, -20, 2, 1.8)): T.move(t, g, dx, dy, d, 1, 2)
    for i in range(1, 14): t = t0 + i * BEAT; g = G[i % 2]; T.move(t, g, 0, 1.8, .06, 3, 2); T.move(t + .07, g, 0, -1.8, .18, 1, 2)
    # final: pisan a fondo y pasan por los lados de la camara
    te = tq(35, 12)
    for g, x, y, dx in ((A, -132, -40, -250), (B, 124, -34, 260)): c = L.group(); o = base.put(GLOWS, VP[0] + x, VP[1] + y, .05, .05, (0, 0, 0), gr=[g, c]); o['135'] = '1'; T.scale(te, g, c, 2.6, 2.6, t1 - te, 2, 2.4); T.move(te, g, dx, -40, t1 - te, 2, 2.4)
    # ritmo
    K = sh.macro([('pulse', lz.w[0], 1.8, .03, .30), ('pulse', lz.lp, 1.5, .03, .26), ('pulse', lz.rf, 1.4, .02, .18), stage(82, 1.2)]); cp = sh.macro([('pulse', lz.tl, 1.9, .05, .30), ('pulse', lz.sg, 1.7, .04, .30), ('pulse', lz.hl, 1.4, .03, .24)]); ht = sh.macro([('pulse', lz.w[1], 1.7, .02, .16), ('pulse', lz.w[2], 1.7, .02, .16), ('pulse', lz.rf, 1.3, .02, .14)])
    for b in range(32, 36):
        [sh.fire(tq(b, s), K) for s in kick(b)]; [sh.fire(tq(b, s), cp) for s in clap(b)]; [sh.fire(tq(b, s), ht) for s in hat(b)]
    n = esconde(sh, lambda o: 2409 in groups(o) and 3305 not in groups(o) and o.get('24') in ('-5', '-3', '-1') and o.get('135') != '1', t0, t1 - .02); print('tunel: ocultos', n, 'llamadas quitadas', calla(L, (6582, 6602), t0 - .1, t1 + .1), 'avance', V.ntr)
def s5(sh): s5a(sh)
def s5b(sh):
    """segunda mitad: la espiral de la v9, sin las laminas diminutas del centro que nadie ve y que tambien habia que agrandar."""
    from n10 import espiral
    print('laminas del centro de la espiral', espiral(sh.L, {2410, 2412}, 11))
