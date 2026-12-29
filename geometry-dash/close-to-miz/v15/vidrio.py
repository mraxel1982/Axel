"""El cubo rompe la pantalla (106.14-107.4 s): el cubo golpea el vidrio dos veces en el silencio, la grieta corre y caen astillas; con el golpe de la cancion los pedazos salen volando,
queda el hoyo y el cubo atraviesa la pantalla, se parte en dos y cae en los dos caminos de la escena siguiente."""
from cine import *
Z8 = .74                                        # acercamiento con el que arranca la escena siguiente
def mid(a, b): return (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
def hsvj(v, s=1.0, h=0): return f"{h}a{num(round(s, 2))}a{num(round(v, 2))}a0a0"
def cubo3d(k, gr, segundo=False, luz_=1.0):
    """cubo de caras facetadas con los colores del jugador (canales 1005 y 1006), centro en (0,0) del grupo y lado 30. segundo: los colores cambiados, como el segundo jugador."""
    la = k.la; a, b = (la.L.copia(c) for c in ((1006, 1005) if segundo else (1005, 1006))); q = k.sub(gr=gr); rnd = random.Random(5)
    def T_(A, B, C, ch, v):                      # triangulo con el color del jugador, mas claro o mas oscuro
        n = len(la.L.new); q._tri(A, B, C, None, dict(ch=ch), (1, 1, 1))
        for o in la.L.new[n:]: o['41'] = '1'; o['43'] = hsvj(v * luz_)
    R = lambda x0, y0, x1, y1, n: [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n) for i in range(n)]
    q.z += 1; q.box(-16.6, -16.6, 16.6, 16.6, (.004, .004, .006)); q.z += 1
    for s_, v0 in ((0, 1.16), (1, .92), (2, .66), (3, .84)):            # bisel: arriba claro, abajo oscuro
        r = lambda x, y: ((x, y), (y, -x), (-x, -y), (-y, x))[s_]; O = [(-15, 15), (-5, 15), (5, 15), (15, 15)]; I_ = [(-11, 11), (-4, 11), (4, 11), (11, 11)]
        for i in range(3): u = v0 * rnd.uniform(.9, 1.1); T_(r(*I_[i]), r(*O[i]), r(*O[i + 1]), a, u); T_(r(*O[i + 1]), r(*I_[i + 1]), r(*I_[i]), a, u * rnd.uniform(.88, 1.12))
    q.z += 1; P = R(-11, 11, 11, 11, 3) + R(11, 11, 11, -11, 3) + R(11, -11, -11, -11, 3) + R(-11, -11, -11, 11, 3); K = (1.6, 1.2)
    for A, B in zip(P, P[1:] + P[:1]): mx, my = (A[0] + B[0]) / 2, (A[1] + B[1]) / 2; T_(A, K, B, a, max(.42, min(1.12, .74 + .018 * my - .012 * mx)) * rnd.uniform(.93, 1.07))
    q.z += 1
    for x0, y0, x1, y1 in ((-7.6, .2, -2.0, 6.4), (2.0, .2, 7.6, 6.4), (-7.6, -7.2, 7.6, -3.2)):      # ojos y boca
        q.box(x0 - 1.1, y0 - 1.1, x1 + 1.1, y1 + 1.1, (.004, .004, .006)); q.z += 1; T_((x0, y0), (x0, y1), (x1, y1), b, 1.0); T_((x1, y1), (x1, y0), (x0, y0), b, .78); q.z += 1
    k.z = q.z
def grietas(rnd, n=17, rmax=620):
    """vidrio roto alrededor del golpe: [(poligono, distancia, [filos])]. Rayos desiguales y, en cada sector, arcos a su propia distancia: nada de telarana."""
    a = 0; A0 = []
    while len(A0) < n: A0.append(a); a += rnd.choice((.55, .8, 1.0, 1.25, 1.6)) * rnd.uniform(.85, 1.15)
    A0 = [2 * math.pi * q / a + .4 for q in A0]; K = [[(r, a_ + rnd.uniform(-.055, .055)) for r in (0, 34, 78, 140, 230, 360, rmax)] for a_ in A0]
    def ray(i, r):                                          # punto del rayo quebrado i a la distancia r
        k = K[i % n]; w = 2 * math.pi if i >= n else 0
        for (r0, a0), (r1, a1) in zip(k, k[1:]):
            if r <= r1: u = (r - r0) / (r1 - r0); b = (k[1][1] if r0 == 0 else a0) * (1 - u) + a1 * u + w; return r * math.cos(b), r * math.sin(b)
        return rmax * math.cos(k[-1][1] + w), rmax * math.sin(k[-1][1] + w)
    S = []
    for i in range(n):
        r0 = 0; r1 = rnd.uniform(9, 26)
        while r0 < rmax:
            tl = rnd.uniform(.80, 1.24); p0, p1 = (0, 0) if r0 == 0 else P1, ray(i, min(rmax, r1)); q0, q1 = (0, 0) if r0 == 0 else Q1, ray(i + 1, min(rmax, r1 * tl)); P1, Q1 = p1, q1; P = [p0, p1, q1] if r0 == 0 else [p0, p1, q1, q0]; m = (r0 + r1) / 2
            if len(P) == 4 and rnd.random() < .34 and m < 330:             # algunos pedazos se parten en diagonal
                S.append(([p0, p1, q1], m, [(p0, p1), (p1, q1), (p0, q1)])); S.append(([p0, q1, q0], m, []))
            else: S.append((P, m, [(p0, p1), (p1, q1)]))
            r0 = r1; r1 = r1 * rnd.uniform(1.45, 2.15) + 6
    return S
def t_vidrio(sh):
    L, T = sh.L, sh.T; t0, tb = sh.rec.get('derrape', tq(55, 11.5)), tq(56); t1 = tb + 1.05; rnd = random.Random(21); c1, c2, c3 = tq(55, 12), tq(55, 14), tq(55, 15)
    viejo = lambda o: o['1'] in ('2905', '2910', '1913', '2015') and o.get('62') != '1' and L.x(tb - .02) < f(o, 2) < L.x(tb + .10); n0 = len(L.objs); L.objs = [o for o in L.objs if not viejo(o)]; print('entrada vieja del golpe fuera', n0 - len(L.objs))      # el lente y el golpe de camara azules: ahora entra rompiendo el vidrio
    la, g = sh.layer(t0 - .06, t1, zl=11); la.ch = L.channel(red(1)); k = Ink(la, 0); X, Y = -75.7, 6.0; T.zoom(t0 + .02, Z8, 0); sh.zooms.append((t0 + .02, tb, Z8, Z8, 0, 2))
    neg = L.group(); k.sub(gr=neg).box(-820, -420, 820, 420, (0, 0, 0)); k.z += 2; T.toggle(max(.05, t0 - .3), neg, False); T.toggle(t0 - .020, neg, True); T.toggle(tb, neg, False)      # el negro entra cuando la cola del coche ya tapo la pantalla
    AN = [(L.group(), d_, t_) for d_, t_ in ((44, c1), (74, c1 + .034), (128, c1 + .119), (230, c2), (350, c2 + .030), (9999, c2 + .058))]      # la grieta corre hacia afuera, anillo por anillo: primer golpe, sigue sola un poco, segundo golpe
    for q, _d, t_ in AN: T.toggle(max(.05, t0 - .3), q, False); T.toggle(t_, q, True)
    luz = L.channel(red(.55)); dest = L.channel(red(1)); n = ng = 0; P_ = []; AL = 216
    for P, d0, E in grietas(rnd):
        mv = lambda p: (X + p[0], Y + p[1]); P = [mv(p) for p in P]; E = [(mv(a), mv(b)) for a, b in E]; cx, cy = sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P)
        if min(p[0] for p in P) > 490 or max(p[0] for p in P) < -490 or min(p[1] for p in P) > AL or max(p[1] for p in P) < -AL: continue
        P_.append((P, d0, E, cx, cy))
    cuerpo = L.channel(red(1), op=.80); NS = 9; SEC = {}
    def sector(dentro, a):
        """los pedazos vuelan por sectores: un solo empujon, un solo crecimiento (hacia la camara) y un solo apagado para cada gajo; lo unico propio de cada pedazo es su giro."""
        i = int((a + rnd.uniform(-.30, .30)) / (2 * math.pi) * NS) % NS; key = (dentro, i)
        if key not in SEC:
            gi, ci = L.group(), L.group(); o = la.put(GLOWS, X, Y, .05, .05, (0, 0, 0), gr=[gi, ci]); o['135'] = '1'; an = 2 * math.pi * (i + .5) / NS; ux, uy = math.cos(an), math.sin(an)
            if dentro: ts, du, D, F, e = tb + rnd.uniform(0, .012), rnd.uniform(.42, .56), rnd.uniform(270, 380), rnd.uniform(2.3, 3.6), (3, 1.7); T.move(ts, gi, ux * D * 1.2, uy * D * .85 - 24, du, *e); T.scale(ts, gi, ci, F, F, du, 0)
            else: ts, du, D, F, e = tq(56, 2) - .03 + rnd.uniform(0, .07), rnd.uniform(.36, .46), rnd.uniform(210, 300), rnd.uniform(1.6, 2.2), (2, 1.7); T.move(ts, gi, ux * D, uy * D * .8 - 60, du, *e); T.scale(ts, gi, ci, F, F, du, *e)
            T.alpha(ts + du * .62, gi, 0, du * .36); T.toggle(ts + du, gi, False); SEC[key] = (gi, ts, du); em = rnd.uniform(5, 9); (T.move(c3, gi, ux * em, uy * em, tb - c3, 2, 2) if dentro else None)      # antes de romperse, el vidrio cede: cada gajo se abre un poco
        return SEC[key]
    for P, d0, E, cx, cy in sorted(P_, key=lambda q: -q[1]):
        d = math.hypot(cx - X, cy - Y) or 1; ux, uy = (cx - X) / d, (cy - Y) / d; gi, ts, du = sector(d0 < 128, math.atan2(cy - Y, cx - X) % (2 * math.pi)); ar = abs(sum(P[i - 1][0] * P[i][1] - P[i][0] * P[i - 1][1] for i in range(len(P)))) / 2; gira = ar > (400 if d0 < 128 else 4200); gs = L.group() if gira else gi; q = k.sub(gr=[gi, gs] if gira else [gi]); et = next(q for q, d_, t_ in AN if d0 < d_); tono = rnd.choice(((.030, .026, .036), (.050, .044, .058), (.085, .074, .095), (.026, .022, .032), (.14, .12, .15), (.10, .018, .030))); q2 = q.sub(gr=et); q2.z = 10 + int(60 * (1 - min(1, d / 500)))
        T3 = [tuple(P)] if len(P) == 3 else [(P[0], P[1], P[2]), (P[2], P[3], P[0])] if rnd.random() < .5 else [(P[1], P[2], P[3]), (P[3], P[0], P[1])]
        for t in T3: q2._tri(*t, sc(tono, rnd.uniform(.45, 1.6)), dict(ch=cuerpo), (1, 1, 1)); n += 1
        if len(P) == 4 and rnd.random() < .6: a_, b_ = sorted((rnd.uniform(.08, .5), rnd.uniform(.5, .92))); m, m2, w, w2 = lerp(P[0], P[1], a_), lerp(P[0], P[1], b_), lerp(P[3], P[2], a_ + .06), lerp(P[3], P[2], b_ - .04); q2.quad(m, m2, w2, w, sc((.80, .74, .84), rnd.uniform(.6, 1.0)), ch=veladura(sh, rnd.choice((.12, .20)))); n += 1      # brillo del vidrio
        for a, b in E:
            u = min(1, math.dist(mid(a, b), (X, Y)) / 420); w = max(.7, (2.0 - 1.4 * u) * rnd.uniform(.6, 1.3)); q2.line(*a, *b, w, sc((.96, .90, .92), (1 - .55 * u) * rnd.uniform(.55, 1.1)), step=0, ch=luz); n += 1
        if gira: ng += 1; c = L.group(); o = la.put(GLOWS, cx, cy, .05, .05, (0, 0, 0), gr=[gi, gs, c]); o['135'] = '1'; T.rot(ts, gs, c, rnd.choice((-1, 1)) * (rnd.uniform(90, 260) if d0 < 128 else rnd.uniform(30, 90)), du, *((0, 2) if d0 < 128 else (2, 1.5)))
    # el cubo golpea el vidrio desde el otro lado: dos veces, y a la tercera lo rompe
    gz, cz = L.group(), L.group(); o = la.put(GLOWS, 0, 0, .05, .05, (0, 0, 0), gr=[gz, cz]); o['135'] = '1'; k.z = 74; i0 = len(L.new); k.sub(gr=gz).glow(0, 0, 44, 44, (1, 1, 1), ch=L.copia(1005)); [w.update({'41': '1', '43': hsvj(.62)}) for w in L.new[i0:] if '43' in w or w['1'] not in TRIG]; k.z += 1; cubo3d(k, [gz], luz_=.80)      # su propio color, apagado: esta del otro lado
    ta = max(.06, t0 - .25); T.toggle(max(.05, t0 - .3), gz, False); T.move(ta, gz, X, Y, 0); T.scale(ta, gz, cz, 1.75, 1.75, 0); T.toggle(c1, gz, True); T.alpha(ta, gz, .62); aq = .11
    for th, tn, gr_, ch_ in ((c1, c2, -16, .60), (c2, tb, 20, .56)):
        T.scale(th, gz, cz, ch_, ch_, tn - th - aq - .01, 3, 2.2); T.rot(th, gz, cz, gr_, tn - th - aq - .01, 3, 2); T.alpha(th, gz, .30, tn - th - aq - .01)
        T.scale(tn - aq, gz, cz, 1 / ch_, 1 / ch_, aq, 2, 2.4); T.rot(tn - aq, gz, cz, -gr_, aq, 2, 2); T.alpha(tn - aq, gz, .64, aq)
    T.toggle(tb, gz, False)
    # astillas: cada golpe suelta unas cuantas, que saltan y caen por su peso
    k.z = 79
    for th, m_, v0 in ((c1, 3, 150), (c2, 5, 260), (c3, 3, 190)):
        for j in range(m_):
            i0 = len(L.new); gs, cs = L.group(), L.group(); a_ = 2 * math.pi * (j + rnd.uniform(.1, .9)) / m_; r_ = rnd.uniform(10, 26) if th < c2 else rnd.uniform(24, 90); x_, y_ = X + r_ * math.cos(a_), Y + r_ * .8 * math.sin(a_); q = k.sub(gr=gs); o = la.put(GLOWS, x_, y_, .05, .05, (0, 0, 0), gr=[gs, cs]); o['135'] = '1'
            for i in range(5): b = rnd.uniform(0, 6.28); d_ = rnd.uniform(4, 19); u, v = x_ + d_ * math.cos(b), y_ + d_ * math.sin(b); e = rnd.uniform(1.8, 5.2); w = rnd.uniform(0, 6.28); q._tri(*[(u + e * s_ * math.cos(w + z_), v + e * s_ * math.sin(w + z_)) for z_, s_ in ((0, 1.5), (2.2, .9), (4.0, .8))], sc((.92, .88, .95), rnd.uniform(.45, 1.0)), {}, (0, 0, 0))
            vx, vy, du = math.cos(a_) * v0 * rnd.uniform(.6, 1.2), math.sin(a_) * v0 * .7 + v0 * .35, .72; aparta(T, L, i0, gs, th); T.move(th, gs, vx * du, vy * du, du); T.move(th, gs, 0, -1250 * du * du / 2, du, 2, 2); T.rot(th, gs, cs, rnd.choice((-1, 1)) * rnd.uniform(200, 520), du)
    k.z = 90
    # luz que se cuela por las grietas y destello del golpe
    re = L.group(); q = k.sub(gr=re); q.glow(X, Y, 150, 120, (1, .90, .92), ch=veladura(sh, .20)); q.glow(X, Y, 60, 50, (1, .95, .95), ch=veladura(sh, .42)); T.alpha(max(.05, t0 - .3), re, 0); T.alpha(c1, re, .35, .05); T.alpha(c1 + .07, re, .10, .14); T.alpha(c2, re, .75, .05); T.alpha(c2 + .07, re, .25, .12); T.alpha(c3, re, 1, tb - c3); T.alpha(tb + .02, re, 0, .22)
    [(T.color(u, luz, red(1.7)), T.color(u + .02, luz, red(.55), .2 if u == c1 else c3 - c2 - .03)) for u in (c1, c2)]; T.color(c3, luz, red(1.5), tb - c3 - .01); T.shake(c1, 2.2, .10); T.shake(c2, 3.6, .14); T.shake(c3, 1.0, tb - c3)
    # el cubo atraviesa la pantalla; en el segundo golpe se parte en dos y cada mitad cae en su camino
    t2, t4 = tq(56, 2), tq(56, 4); yb, ya = 560 - 672.5, 780 - 672.5
    for seg, (gx, y1) in enumerate(((L.group(), yb), (L.group(), ya))):
        c = L.group(); o = la.put(GLOWS, 0, 0, .05, .05, (0, 0, 0), gr=[gx, c]); o['135'] = '1'; k.z = 400 - 100 * seg; cubo3d(k, [gx], bool(seg)); S0 = 1.2; T.toggle(max(.05, t0 - .3), gx, False); T.move(max(.06, t0 - .25), gx, X, Y, 0); T.toggle(tb if not seg else t2 - .02, gx, True); sg = -1 if seg else 1
        T.scale(tb, gx, c, 7.4, 7.4, .13, 3, 2.4); T.rot(tb, gx, c, 90 + 8, .13, 3, 2); T.move(tb, gx, 46, 16, .13, 3, 2.4); T.scale(tb + .13, gx, c, 1.10, 1.10, t2 - tb - .14); T.rot(tb + .13, gx, c, 10, t2 - tb - .14)
        F = 7.4 * 1.10; T.scale(t2, gx, c, F, F, t4 - t2, 1, 2, div=True); T.rot(t2, gx, c, 180 - 18 if not seg else -(180 + 108), t4 - t2, 1, 2); T.move(t2, gx, -46, 0, t4 - t2, 1, 2); T.move(t2, gx, 0, y1 - Y - 16, t4 - t2, 2, 1.8); T.toggle(t4, gx, False)
    T.at(2899, t4 - .02, k162=-1, k163=-1, k165=-1, k199=-1); T.at(2899, t2 - .06, k163=1, k199=1)
    # polvo de vidrio al caer
    for y1, sg in ((yb, 1), (ya, -1)):
        g2 = L.group(); q = k.sub(gr=g2, z=520); c = L.group(); o = la.put(GLOWS, X, y1 - 15 * sg, .05, .05, (0, 0, 0), gr=[g2, c]); o['135'] = '1'
        for i in range(9): a = math.pi * (i + .5) / 9; r = rnd.uniform(24, 46); x, y = X + r * math.cos(a), y1 - 15 * sg + sg * r * .55 * math.sin(a); e = rnd.uniform(1.6, 3.4); q._tri((x - e, y), (x, y + e * 1.4), (x + e, y - e * .3), (.92, .88, .95), {}, (0, 0, 0))
        T.toggle(max(.05, t0 - .3), g2, False); T.scale(max(.06, t0 - .25), g2, c, .3, .3, 0); T.toggle(t4, g2, True); T.scale(t4, g2, c, .3, .3, .26, 3, 2.4, div=True); T.toggle(t4 + .26, g2, False)
    T.shake(t4, 1.4, .12); print('t_vidrio pedazos', len(P_), 'piezas', n, 'giran', ng, 'sectores', len(SEC)); return type('R', (), dict(n=n, k=k))
