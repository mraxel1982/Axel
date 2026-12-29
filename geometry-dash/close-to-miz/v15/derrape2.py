"""El derrape de 180 grados en el escenario nitido: el coche, sus 41 dibujos y su recorrido son los mismos de siempre; lo nuevo es todo lo que pasa a su alrededor.
Humo que se tine con los pilotos, agua que sale de las llantas, conos que vuelan cuando la cola los pega, estelas de luz, los faros barriendo el muro y el publico, banderas, hojas y el helicoptero."""
from carrera2 import *
import types
def cono_(k, x, y, e):
    """cono de pista: base, cuerpo con su lado en sombra y dos franjas que reflejan. (x, y): el centro de la base; e: unidades por metro."""
    m = lambda a, b: (x + a * e, y + b * e); k.poly([m(-.24, 0), m(.24, 0), m(.21, .06), m(-.21, .06)], (.16, .050, .030)); k.quad(m(-.165, .06), m(.165, .06), m(.030, .72), m(-.030, .72), (.86, .27, .09)); k.quad(m(-.165, .06), m(-.030, .06), m(-.008, .72), m(-.030, .72), (.48, .13, .055))
    for a, b in ((.22, .34), (.44, .54)): w = lambda h: .165 - .135 * (h - .06) / .66; k.quad(m(-w(a), a), m(w(a), a), m(w(b), b), m(-w(b), b), (.88, .84, .84)); k.quad(m(-w(a), a), m(-w(a) * .18, a), m(-w(b) * .18, b), m(-w(b), b), (.50, .46, .50), step=0, zo=k.z + 1)
    k.z += 1
def banderillero(P, X, z, g, lado, c, rnd):
    """ayudante de pista junto al muro que agita una bandera con todo el brazo."""
    s, L = P.v, P.L; k = P.tinta(z, 4, [g], orden=z + .2); e = P.u(z); x, y = P.P(X, 0, z); m = lambda a, b: (x + a * e, y + b * e); R = (.62, .20, .06); huella(P, k, x - .3 * e, x + .3 * e, y, 3)
    [k.quad(m(a - .08, .02), m(a + .08, .02), m(b + .09, .90), m(b - .09, .90), (.040, .034, .050)) for a, b in ((-.17, -.09), (.17, .09))]; k.poly([m(-.21, .84), m(.21, .84), m(.26, 1.38), m(.10, 1.50), m(-.10, 1.50), m(-.26, 1.38)], R); k.quad(m(-.21, .84), m(-.04, .84), m(-.05, 1.48), m(-.26, 1.38), sc(R, .55)); k.quad(m(-.24, 1.08), m(.24, 1.08), m(.245, 1.15), m(-.245, 1.15), (.90, .86, .70)); k.disc(*m(0, 1.66), .115 * e, (.34, .21, .16), ry=.135 * e); k.disc(*m(0, 1.72), .125 * e, (.70, .64, .62), ry=.095 * e); k.line(*m(-lado * .22, 1.36), *m(-lado * .30, .92), .095 * e, sc(R, .7)); b = L.group(); cen = s.punto(k, *m(lado * .22, 1.36), b); q = k.sub(gr=k.gr + [b]); q.z = k.z + 1
    q.line(*m(lado * .22, 1.36), *m(lado * .44, 1.84), .10 * e, sc(R, .9)); q.disc(*m(lado * .45, 1.88), .06 * e, (.34, .21, .16)); u = lambda a, h: m(lado * (.45 + .22 * h + a), 1.88 + h); q.line(*u(0, -.12), *u(0, 1.15), .035 * e, (.62, .58, .62)); w = .20
    for i in range(4): o = q.sub(gr=q.gr + [s.comp('flc', 3)[i % 3]]); o.z = q.z + 1; o.quad(u(w * i, 1.12 - .02 * i), u(w * (i + 1) + .01, 1.10 - .02 * i), u(w * (i + 1) + .01, .56 - .02 * i), u(w * i, .54 - .02 * i), sc(c, (1, .74, .92, .66)[i]), step=0)
    k.z = q.z + 2; return b, cen
def t_derrape(sh):
    """compas 55, la musica se calla: el coche negro viene de frente, derrapa 180 grados (40 cuadros por segundo, con cada cuadro en movimiento) y tapa la pantalla."""
    P = plato1(sh); n0 = len(sh.L.new); L, T, s = sh.L, sh.T, P.v; J = json.load(open(HERE + '/malla/derrape.json')); f, h, TA, TD, FPS, n = J['f'], J['h'], J['TA'], J['TD'], J['FPS'], J['n']; t0 = tq(55); ts = t0 + TA; tn = ts + TD; t1 = tn + .10; vp = X0, Y0 = 55, -77; rnd = random.Random(7); k, g_ = capa1(sh, t0, t1); k.z = -900; S = lambda x, y, z: (X0 + f * x / z, Y0 + f * (y - h) / z); R = lambda p, a, lx, lz: (p[0] + lx * math.cos(a) + lz * math.sin(a), p[1] - lx * math.sin(a) + lz * math.cos(a)); A = [tuple(v) for v in J['pos']]; pos = lambda t: A[max(0, min(n - 1, int((t - ts) * FPS)))]; ini = max(.05, t0 - .3); gv = P.parte('deriva')
    # ---- marcas de las llantas en el asfalto, que aparecen al paso del coche
    for b in range(9):
        i0 = len(L.new); g = L.group(); q = k.sub(gr=g); q.z = k.z + 1; tb = ts + .06 + b * .082; a, c = pos(tb - .082), pos(tb)
        for lx in (-.8, .8):
            for lz, w in ((-1.30, .13), (1.34, .10)):
                p, q_ = R(a, a[2], lx, lz), R(c, c[2], lx, lz)
                if min(p[1], q_[1]) > .9: u, v = S(p[0], 0, p[1]), S(q_[0], 0, q_[1]); wa, wb = f * w / p[1], f * w / q_[1]; q.quad((u[0] - wa, u[1]), (u[0] + wa, u[1]), (v[0] + wb, v[1]), (v[0] - wb, v[1]), (.012, .010, .014), ch=s.ve(.58), step=0)
        aparta(T, L, i0, g, tb); k.z = q.z
    # ---- conos: los de la orilla se quedan; a cuatro los pega el coche y salen volando
    for x, z in ((-4.7, 8.6), (4.8, 8.2), (-4.4, 6.0), (4.6, 5.6), (-4.9, 12.5), (4.9, 12)): e = f / z; a, b = S(x, 0, z); s.luz(k, a, b, .5 * e, .10 * e, (.005, .004, .007), .76); cono_(k, a, b, e); k.z += 1
    CV = ((1.85, 7.9, 15.5, 150, 70, 2.1, 640), (2.74, 5.9, 21, 210, 96, 2.4, -820)); CD = ((2.75, 4.25, 25.5, 260, 120, 3.0, 760), (-1.76, 5.72, 12, -190, 78, 2.6, -700))      # (x, z, cuadro en que lo pega, a donde vuela, cuanto crece, giro)
    def avienta(k, x, z, i, dx, dy, F, gi):
        e = f / z; a, b = S(x, 0, z); g = L.group(); s.luz(k, a, b, .5 * e, .10 * e, (.005, .004, .007), .76); q = k.sub(gr=g); q.z = k.z + 1; cono_(q, a, b, e); c = s.punto(q, a, b + .30 * e, g); k.z = q.z; t = ts + i / FPS; u = min(.52, tn - .03 - t); v = u / .52
        T.move(t, g, dx * v, 0, u, 0); T.move(t, g, 0, dy, u * .45, 3, 2); T.move(t + u * .45 + .005, g, 0, -dy * 1.1, u * .55 - .01, 2, 2); T.rot(t, g, c, gi * v, u, 0); T.scale(t, g, c, F, F, u, 1, 1.4); r = min(.34, tn - .03 - t - u)
        if r > .12: T.move(t + u + .005, g, dx * .5 * r / .52, 0, r, 0); T.move(t + u + .005, g, 0, dy * .20, r * .5, 3, 2); T.move(t + u + .01 + r * .5, g, 0, -dy * .20, r * .5 - .01, 2, 2); T.rot(t + u + .005, g, c, gi * .42 * r / .52, r, 0)      # pega en el piso y rebota
    [avienta(k, *v) for v in CV]
    # ---- humo: brota de las llantas traseras y se queda atras; cuando la cola mira a la camara, los pilotos lo tinen de rojo
    zs = k.z + 2; tt = ts + .05; j = 0
    while tt < tn - .10:
        p = pos(tt); x, z = R(p, p[2], (-.8, .8)[j % 2], -1.35); z = max(1.5, z); u = f / z; r1 = u * rnd.uniform(1.0, 1.5) * (.75 + .5 * min(1, (tt - ts) / .4)); b_ = pos(tt + .05); vx, vz = b_[0] - p[0], b_[1] - p[1]; m_ = math.hypot(vx, vz) or 1; x -= vx / m_ * .9; z -= vz / m_ * .9; u = f / z; X, Y = S(x, .0, z); g = L.group(); q = k.sub(gr=g); q.z = zs + 4 * j; i0 = len(L.new); cen = s.punto(q, X, Y + r1 * .12, g); oc = L.new[-1]; v = rnd.uniform(.80, 1.15); w = max(0, min(1, (tt - ts - .50) / .30)); C_ = mix((.44, .39, .45), (.62, .27, .31), .42 * w); humo_(sh, q, X, Y + r1 * .62, r1 * 1.16, rnd, sc(C_, v)); nace(sh, i0, oc, g, cen, tt, rnd.uniform(-.5, .5) * u + (12 if x > 0 else -12), .30 * u, .80, 3.0, .6, tn, rnd.uniform(-50, 50) if j % 2 else 0); tt += .052; j += 1
    k.z = zs + 4 * j + 4
    # ---- agua que avientan las llantas: tres dibujos que se turnan y siguen al coche
    ga = L.group(); I_ = (0, 7, 14, 20, 26, 32, 37); a0 = A[0]; u, v = S(a0[0], 0, a0[1]); e = f / a0[1]; rocio(s, k, [(u - .95 * e, v, 1.15 * e, -1), (u + .95 * e, v, 1.25 * e, 1)], ts, tn, rnd, gr=ga, per=.12, c=(.52, .46, .56), sq=.8, gota=.8); T.toggle(ini, ga, False); T.toggle(ts + .02, ga, True); T.toggle(tn - .06, ga, False); sx = lambda i: (1 + .75 * abs(math.sin(A[i][2]))) / A[i][1]; sy = lambda i: 1 / A[i][1]
    for i, i2 in zip(I_, I_[1:]): p, q_ = A[i], A[i2]; a, b = S(p[0], 0, p[1]), S(q_[0], 0, q_[1]); t = ts + i / FPS + .002; golpes(T, s, k, ga, a, b, (sx(i2) / sx(i), sy(i2) / sy(i)), t, (i2 - i) / FPS, True)
    zc = k.z + 4; pi_, fa, dr = L.channel(red(1)), L.channel(red(1)), L.channel(red(1)); cl = {1: pi_, 4: fa, 5: dr}
    def luces(q, p):
        """resplandor de faros y pilotos segun a donde mira el coche; reflejo en el piso."""
        x, z, a = p; fx, fz = math.sin(a), math.cos(a)
        for lz, sg, col, lx, ly in ((2.12, 1, BLA, .70, .64), (-2.22, -1, ROJ, .72, .77)):
            for s_ in (-1, 1):
                wx, wz = R(p, a, s_ * lx, lz)
                if wz < .7: continue
                d = math.hypot(wx, wz); co = sg * -(fx * wx + fz * wz) / d; w = max(0, co)
                if w < .22: continue
                X, Y = S(wx, ly, wz); r = (16 + 120 / wz) * w ** (1.5 if sg > 0 else .7) * (1 if sg > 0 else .72)
                if sg < 0: s.luz(q, X, Y, r * 1.15, r * .85, col, .58 if w > .8 else .42 if w > .5 else .30)
                else:                                                                                            # faro: nucleo chico y fuerte, halo flojo y el destello horizontal de un lente de cine
                    s.luz(q, X, Y, r * 1.25, r * .92, col, .30 if w > .5 else .20); s.luz(q, X, Y, r * .52, r * .40, col, .76 if w > .5 else .42)
                    if w > .5: s.luz(q, X, Y, r * 2.6, r * 1.6, col, .12); q.z += 1; m = r * 2.3; q.quad((X - m, Y), (X, Y + .35 + 2.2 / wz), (X + m, Y), (X, Y - .35 - 2.2 / wz), (.98, .96, 1), ch=s.ve(.42))
                gx, gy = S(wx, 0, wz); s.luz(q, gx, gy - 40 / wz * 3, 5 + 26 / wz, 14 + 150 / wz, col, .42 if w > .6 else .20)
    def estelas(q, i):
        """el rastro que dejan los pilotos y los faros: cinco tramos que se apagan."""
        for lz, sg, col, lx, ly in ((2.12, 1, (.90, .86, .98), .70, .64), (-2.22, -1, (1, .13, .22), .72, .77)):
            for s_ in (-1, 1):
                Q = []
                for j in range(max(0, i - 5), i + 1):
                    p = A[j]; wx, wz = R(p, p[2], s_ * lx, lz); d = math.hypot(wx, wz); co = sg * -(math.sin(p[2]) * wx + math.cos(p[2]) * wz) / d; Q.append((*S(wx, ly, max(.7, wz)), f * .055 / max(.7, wz)) if wz > .8 and co > .10 else None)
                for j, (a, b) in enumerate(zip(Q[::-1][1:], Q[::-1])):
                    if a and b and math.dist(a[:2], b[:2]) > 1.2 and abs(b[0]) < 420: ux, uy = b[0] - a[0], b[1] - a[1]; m = math.hypot(ux, uy); nx, ny = -uy / m, ux / m; q.quad((a[0] + nx * a[2], a[1] + ny * a[2]), (b[0] + nx * b[2], b[1] + ny * b[2]), (b[0] - nx * b[2], b[1] - ny * b[2]), (a[0] - nx * a[2], a[1] - ny * a[2]), col, ch=s.ve((.42, .30, .20, .12, .07)[j]), step=0)
        q.z += 1
    def sombra(q, p): x, z, a = p; P_ = [S(*(lambda w: (w[0], .0, max(.8, w[1])))(R(p, a, lx, lz))) for lx, lz in ((-1.05, -2.3), (1.05, -2.3), (1.05, 2.3), (-1.05, 2.3))]; q.z += 1; q.poly(P_, (.008, .006, .010), ch=s.ve(.76))
    # ---- llegada: un solo dibujo que crece de verdad hasta el tamano exacto del primer cuadro
    p0 = A[0]; i0 = len(L.new); g = L.group(); X, Y = S(p0[0], 0, p0[1]); q = k.sub(gr=g); q.z = zc; cen = s.punto(q, X, Y, g); sombra(q, p0); estampa(q, 'derrape', 'lejos', X0, Y0, clases=cl, orden=True, amin=.12); luces(q, p0); TI = [[o for o in L.new[i0:] if o['1'] not in TRIG]]; zA = 34.0; F = zA / p0[1]; xa, ya = S(-1.9, 0, zA); xa += f * 1.3 / zA; T.scale(max(.06, t0 - .3), g, cen, F, F, 0, div=True); T.move(max(.06, t0 - .3), g, xa - X, ya - Y, 0); F_, r_ = fit(zA, p0[1]); golpes(T, s, q, g, (xa, ya), (X, Y), F, t0 + .02, TA - .03, True, lambda u: u ** r_)
    LC = types.SimpleNamespace(r=pi_); li = L.group(); turnos(s, [li, L.group()], .19, t0, tn)
    # los 41 dibujos van en una tira: esperan arriba, a distintas alturas (el juego cuenta los objetos de cada cuadro de 100x100 al cargar y, con mas de 4000 en uno, te saca del nivel), y cada uno baja cuando le toca
    nf = 0
    for i, p in enumerate(A):
        g = L.group(); i0 = len(L.new); t = ts + i / FPS; q = k.sub(gr=g); q.z = zc; nf += estampa(q, 'reflejo', f'D{i:02d}', X0, Y0, clases=cl, amin=.4); sombra(q, p); estelas(q, i); nf += estampa(q, 'derrape', f'f{i:02d}', X0, Y0, clases=cl, orden=True, amin=.12); q.z += 1; d_ = 1 - .6 * max(0, min(1, (i - 30) / 9)); frente3(s, q, f'derrape/f{i:02d}', LC, gotas=0, o=vp); cola3(s, q, f'derrape/f{i:02d}', LC, li, o=vp); luces(q, p)
        if i + 1 < n: b = A[i + 1]; golpes(T, s, q, g, S(p[0], 0, p[1]), S(b[0], 0, b[1]), p[1] / b[1], t, 1 / FPS)
        TI.append([o for o in L.new[i0:] if o['1'] not in TRIG])
    cinta(T, L, TI, [t0] + [ts + i / FPS for i in range(n)])
    # ---- los faros barren el muro izquierdo y al publico mientras la trompa da la vuelta
    W = -6.9; K_ = []
    for i in range(14, 38, 3):
        x, z, a = A[i]; dx, dz = math.sin(a), math.cos(a)
        if dx < -.2: m = (W - x) / dx; zz = z + dz * m; (K_.append((i, *S(W, 1.5, zz), f / zz)) if 2.4 < zz < 30 else None)
    if K_:
        i0, u, v, e0 = K_[0]; g = L.group(); q = P.tinta(None, 5, [gv, g], orden=3); q.z = 1; w_ = lambda r: (u - X0, v - Y0); a, b = w_(0); [s.luz(q, a, b + dy * e0, rx * e0, ry * e0, (.96, .93, 1), o) for dy, rx, ry, o in ((0, 1.5, 1.1, .42), (.3, 3.2, 2.4, .30), (1.2, 4.6, 3.6, .12))]; c = s.punto(q, a, b, g); T.toggle(ini, g, False); T.toggle(ts + i0 / FPS, g, True); T.toggle(ts + K_[-1][0] / FPS, g, False)
        for (i1, x1, y1, e1), (i2, x2, y2, e2) in zip(K_, K_[1:]): t = ts + i1 / FPS + .002; d = (i2 - i1) / FPS - .004; F = e2 / e1; T.move(t, g, x2 - x1, y2 - y1, d, 0); T.scale(t, g, c, max(F, 1 / F), max(F, 1 / F), d, 0, 2, div=F < 1)
    # ---- ayudantes con bandera, helicoptero que alumbra el derrape, hojas que levanta el aire
    B_ = [banderillero(P, x, z, gv, l, c, rnd) for x, z, l, c in ((-5.9, 13.5, 1, (.90, .74, .10)), (5.8, 14.5, -1, (.86, .09, .16)))]; [s.bucle(.52, [(0, 1346, rot_(b, cen, sg * 46, .25)), (.26, 1346, rot_(b, cen, -sg * 46, .25))], t0, tn) for (b, cen), sg in zip(B_, (1, -1))]
    if hasattr(P, 'heli'): g, dx, dy = P.heli; T.move(t0 - .10, g, -dx * .10, -dy * .10 - 14, 0); T.move(t0, g, -dx * .55, 10, t1 - t0)
    for g, dx, v in P.trafico: T.move(t0 - .10, g, dx, 0, 0); T.move(t0, g, v * (t1 - t0), 0, t1 - t0)                    # el tren y los coches del fondo pasan otra vez
    zh = zc + 480; k.z = zh; de = L.group(); T.alpha(tn - .20, de, 0, .13); [avienta(k.sub(gr=[de], z=k.z + 30 * i), *v) for i, v in enumerate(CD)]; k.z += 90      # lo que vuela por delante tambien se apaga con la luz
    # ---- las dos llantas que miran a la camara barren el agua: cada una lleva la suya
    for lz, i0, i1, m_ in ((1.34, 5, 35, .80), (-1.30, 8, 28, 1.0)):
        g = L.group(); I_ = sorted({i0, *range(i0, i1, 6), i1}); W_ = [R(A[i], A[i][2], -.92, lz) for i in I_]; w0 = W_[0]; u, v = S(w0[0], 0, w0[1]); e = f / w0[1]; k.z += 1; rocio(s, k, [(u - .30 * e, v, .62 * m_ * e, -1), (u + .30 * e, v, .74 * m_ * e, 1)], ts + i0 / FPS, tn, rnd, gr=g, per=.10, c=(.62, .57, .67), sq=.62, gota=.8); T.toggle(ini, g, False); T.toggle(ts + i0 / FPS, g, True); T.toggle(ts + i1 / FPS, g, False)
        for i, i2, p, q_ in zip(I_, I_[1:], W_, W_[1:]): a, b = S(p[0], 0, p[1]), S(q_[0], 0, q_[1]); t = ts + i / FPS + .002; golpes(T, s, k, g, a, b, p[1] / q_[1], t, (i2 - i) / FPS, True)
    # al patinar de lado cada llanta empuja una pared de agua hacia donde va el coche; el piso del coche raspa y suelta chispas; las ultimas gotas pegan en la camara
    ra = random.Random(23); k.z += 2
    for j in range(10):
        ta = ts + .05 + .085 * j; p = pos(ta); lx, lz = ((-.92, 1.34), (.92, -1.30), (.92, 1.34), (-.92, -1.30))[j % 4]; x, z = R(p, p[2], lx, lz); z = max(1.7, z); e = f / z; u, v = S(x, 0, z); lado = 1 if u > X0 + f * p[0] / p[1] else -1; chorro(T, L, s, k, ta, u, v, 90 - lado * ra.uniform(18, 58), ra.uniform(2.6, 3.8), e, ra, n=16, d=.34, abre=.36)
    for ta, d in ((.16, .22), (.50, .26)): p = pos(ts + ta); x, z = R(p, p[2], .55, 2.1); e = f / max(1.6, z); raspa(T, L, s, k, *S(x, .02, max(1.6, z)), e, ts + ta, d, ra, n=4, v=(6, 12))
    lente(sh, s, k, ts + .42, tn, random.Random(29), n=8, zona=((-330, 330), (-120, 122)))
    zh = k.z + 2; q0 = k.sub(gr=[]); q0.z = zh
    for i in range(12): g = L.group(); x, y = rnd.uniform(-300, 300), rnd.uniform(-130, -50); q = q0.sub(gr=[g, de]); q.z = zh; cv.hoja(q, x, y, rnd.uniform(3.5, 7), rnd.uniform(0, 180), rnd.choice(((.50, .33, .12), (.42, .27, .09), (.70, .10, .16), (.80, .74, .74))), w=.5); T.move(ts + .30, g, (80 + rnd.uniform(0, 170)) * (1 if x > 0 else -1), rnd.uniform(50, 190), tn - ts - .32, 2, 1.5); T.rot(ts + .30, g, None, rnd.uniform(300, 760) * rnd.choice((-1, 1)), tn - ts - .32, 2, 1.4)
    # ---- la mole del coche tapa la luz y todo se va a negro
    som = L.group(); q = k.sub(gr=som); q.z = zc - 2; q.box(-420, -200, 420, 200, (.012, .009, .014)); T.alpha(ini, som, 0); T.alpha(tn - .24, som, 1, .18); T.color(tn - .055, pi_, red(.0), .05); T.shake(ts + .05, 1.6, .5); T.shake(ts + .55, 3.4, tn - ts - .50); rt = sh.macro([('pulse', P.lz.r, 1.8, .04, .34), ('pulse', P.lz.c, 1.2, .04, .34)]); sh.fire(t0 + .01, rt); neg = L.group(); q = k.sub(gr=neg); q.z = zh + 6; q.box(-420, -200, 420, 200, (0, 0, 0)); T.alpha(ini, neg, 0); T.alpha(tn - .030, neg, 1, .03); sh.rec['derrape'] = tn + .02; print('derrape: piezas de los dibujos', nf, 'niveles', reparte(sh, n0))
def prueba8(sh): t_derrape(sh); rodaje(sh)
