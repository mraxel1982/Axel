"""Escena 8 (106.7-114.3 s): luz verde. Los dos coches corren a tope hacia el corazon de cristal: arcos de corazon que pasan con el golpe."""
from ciudad import *
B0, B1 = tq(56), tq(60)
VERDE = (.06, .95, .62)
def esconde(sh, sel, t0, t1):
    """oculta entre t0 y t1 dibujos de la v9 que siguen haciendo falta despues (sel: funcion que los elige)."""
    g = sh.L.group(); n = 0
    for o in sh.L.objs:
        if o['1'] not in TRIG and sel(o) and len(groups(o)) < 9: o['57'] = '.'.join(map(str, groups(o) + [g])); n += 1
    sh.T.toggle(max(.06, t0 - .02), g, False); sh.T.toggle(t1, g, True); return n
def latido_barato(sh, big, still, t0):
    """los latidos del corazon solo escalan el dibujo que se ve, no los doce del giro (escalar es lo que mas FPS cuesta)."""
    n = 0; L = sh.L; out = []
    for o in L.objs:
        if o['1'] == '2067' and int(f(o, 51)) == big:
            if o.get('62') != '1' and abs(L.t(f(o, 2)) - t0) < .2: continue          # la entrada creciendo: ahora sale como un amanecer
            o['51'] = str(still); n += 1
        out.append(o)
    L.objs = out; sh.T.move(t0 - .02, big, 0, -78, 0); sh.T.move(t0 + .12, big, 0, 78, .95, 3, 2.4); return n
def s8(sh):
    L, T = sh.L, sh.T; t0, t1 = B0, B1; rnd = random.Random(88); lz = Luces(L); per = BEAT / 2
    keep = {4262, 4279, 4280, 4281}
    L.objs = [o for o in L.objs if not (o['1'] not in TRIG and 4245 in groups(o) and o.get('24') == '5' and f(o, 25) >= 90)]                      # bordes negros
    n = esconde(sh, lambda o: 4245 in groups(o) and not keep.intersection(groups(o)) and o.get('135') != '1', t0, t1); print('escena 8: ocultos', n, 'latidos', latido_barato(sh, 4262, 4274, t0)); sin_cielo(L, (664, 665), t1 - .02)
    flor = {4253, 4254, 4255, 4256, 4257, 4258, 4259, 4260, 6314}; x0, x1 = L.x(t0) - 2, L.x(t1) - 12                                           # lo escondido ni gira ni crece mientras no se ve
    solo = {}
    for o in L.objs:
        if o.get('62') == '1' and o['1'] in TRIG: solo.setdefault(groups(o)[0], []).append(o)
    mudo = {g for g, v in solo.items() if all(o['1'] == '2067' and int(f(o, 51)) in flor for o in v)}
    def fuera(o):
        if o.get('62') == '1' or not x0 < f(o, 2) < x1 + 40: return False
        g = int(f(o, 51))
        if f(o, 2) >= x1: return o['1'] == '2067' and g in (4279, 4280, 4281)                    # se apagan justo despues
        return (o['1'] in ('1346', '2067') and g in flor) or (o['1'] == '1268' and g in mudo) or (o['1'] == '2067' and g in (4279, 4280, 4281) and (f(o, 10) > 3 or f(o, 2) > x1))
    n0 = len(L.objs); L.objs = [o for o in L.objs if not fuera(o)]; print('triggers sin efecto visible fuera', n0 - len(L.objs))
    X0 = 52; V = Via(sh, t0, t1, per, vp=(X0, -6), S=6, near=.16, cuts=(2.4, .8)); base = V.la.sub(ch=L.channel(red(1))); P = V.P; v = V.vp
    # cielo: solo un degradado azul fuerte detras del cristal
    k = Ink(base, -990); k.rect(0, 0, 900, 460, (.003, .006, .026)); k.lin((-450, -6), (450, -6), (-450, 150), (.020, .070, .42)); [k.disc(rnd.uniform(-400, 400), rnd.uniform(20, 190), rnd.choice([.5, .7, 1.0]), sc(ICEC, rnd.uniform(.4, 1))) for _ in range(30)]
    # calzada: tapa la mitad de abajo de la flor de cristal
    k.z = 20; zb = .05; k.rect(0, -6 - 120, 900, 240, (.004, .009, .040)); k.lim = (560, 280)
    for s in (-1, 1): c = AZC if s < 0 else PKC; k.z += 1; k.tri(P(s * 9.6, 0, zb), v, P(s * 30, 0, zb), (.008, .022, .100), soft=1); k.z += 1; k.tri(P(s * 9.0, 0, zb), v, P(s * 9.7, 0, zb), sc(c, .95), soft=1, ch=lz.lp); k.z += 1; k.tri(P(s * 10.6, 0, zb), v, P(s * 10.9, 0, zb), sc(c, .40), soft=1, ch=lz.lp)
    for a, c in ((9, (.007, .017, .070)), (3.4, (.011, .030, .125)), (1.3, (.018, .055, .22))): k.z += 1; k.tri(P(-a, 0, zb), v, P(a, 0, zb), c, soft=1)
    N = V.span()[-1]
    for n in V.span():
        g = V.group(n); m = k.sub(gr=g); z = 60 + (N - n) * 22; m.z = z; near = n in (2, 3, 4)
        m.z = 48; rayas(m, V, (-4.4, 0, 4.4), L_=.30, w=.15)
        if n % 2 == 0: [m.quad(P(x0, 0, 1), P(x0 + 1.1, 0, 1), P(x0 + 1.1 + dx, 0, 1.12), P(x0 + dx, 0, 1.12), sc(PKC if n % 4 == 0 else CYC, .85), ch=lz.sg, zo=50) for x0, dx in ((-1.1, 1.1), (1.1 - 1.1, -1.1 + 0))] if n % 4 else [m.quad(P(-9, 0, 1), P(9, 0, 1), P(9, 0, 1.035), P(-9, 0, 1.035), sc(PKC, .9), ch=lz.sg, zo=50)]
        m.z = z
        for s in (-1, 1):
            if near:                                   # la salida: publico y vallas que quedan atras
                m.quad(P(s * 10, 0, 1), P(s * 10, 1.0, 1), P(s * 10, 1.0, 1.9), P(s * 10, 0, 1.9), (.012, .030, .115)); m.quad(P(s * 10, .8, 1), P(s * 10, 1.0, 1), P(s * 10, 1.0, 1.9), P(s * 10, .8, 1.9), AZC if s < 0 else PKC, ch=lz.lp)
                for i in range(2): x = s * (11.4 + 2.4 * i); q = P(x, 0); e = V.n(1) / 50; m.dib(f'pub{rnd.randrange(7)}', q[0], q[1] + 51 * e, e, only=('silueta', 'objeto'), flipx=rnd.random() < .5, col=dict(silueta=(.040, .100, .36)))
            else:
                far = rnd.uniform(12.5, 15.5); c = rnd.choice([AZC, (.24, .22, 1), CYC, AZC]) if n % 4 else PKC
                for j in range(2): esquirla(m, V, s * (far + j * rnd.uniform(2.6, 3.6)), rnd.uniform(2.6, 3.8), rnd.uniform(6, 9) + 5.5 * j * rnd.random() + (4 if n % 4 == 0 else 0), s * rnd.uniform(.10, .42), c, ch=lz.w[(n + j) % 3])
            for i in range(2): x, y = s * rnd.uniform(11, 26), rnd.uniform(4, 17); m.tri(P(x, y, 1), P(x, y, 1.6), P(x + .2, y, 1), sc(rnd.choice([ICEC, AZC, CYC]), .85), ch=lz.rf)
        if n == 2:                                                # portico de salida con las tres luces verdes
            u = V.n(1); a, b = P(0, 7.0)[1], P(0, 8.2)[1]; [m.rect(P(s * 10.4, 0)[0], (P(0, 0)[1] + b) / 2, u * .6, b - P(0, 0)[1], STEEL) for s in (-1, 1)]; m.rect(0, a, u * 21, u * .2, sc(STEEL, 1.6)); m.rect(0, b, u * 21, u * .2, sc(STEEL, 1.6)); [m.line(P(-10.4 + i * 1.3, 0)[0], a if i % 2 else b, P(-9.1 + i * 1.3, 0)[0], b if i % 2 else a, u * .12, sc(STEEL, 1.2), step=0) for i in range(16)]; m.glow(0, a - u * .8, u * 7, u * 4, sc(VERDE, .5)); lamparas(m, 0, a - u * .8, u * .8, VERDE)
        elif n >= 6 and n % 4 == 0:                               # arco de corazon: pasa cada dos golpes
            C = [V.P(a, b) for a, b in corazon(22, 1.28, 0, 9.5)]; m.z = z + 14
            for w, c in ((1.05, PKC), (.30, (1, .74, .84))): m.path(C, V.n(w), c, closed=True, ch=lz.tl)
        elif n >= 6 and n % 4 == 2:                               # marco fino azul: pasa en el golpe contrario
            C = [V.P(a, b) for a, b in ((-15, 0), (-15, 10), (-9, 16), (9, 16), (15, 10), (15, 0))]; m.z = z + 14; m.path(C, V.n(.62), AZC, ch=lz.sg); m.path(C, V.n(.20), ICEC, ch=lz.sg)
    # el corazon y los coches por delante
    la = base.sub(zl=-3); gc = []; E = .60; ox, oy = X0 - 14, -4 - 20 * E
    for nm, skin, sg in (('r_rosa', 'rosa', 1), ('r_azul', 'azul', -1)):
        g = L.group(); gc.append(g); c = Ink(la.sub(bx=la.bx + ox, by=la.by + oy), 120 if sg > 0 else 1500).sub(gr=g); x0 = sg * 165 * E; c.disc(x0, -80 * E, 114 * E, (.001, .002, .008), ry=11 * E); c.lin((x0 - 86 * E, -74 * E), (x0 + 86 * E, -74 * E), (x0 - 70 * E, -158 * E), (.46, .03, .15), ch=lz.tl)
        c.dib(nm, 0, 0, E, col=dict(chapa=skin), ch=dict(piloto=lz.tl), gain=1.25, vmin=.1); fuegos(sh, c, [(sg * 240 * E, -72 * E), (sg * 168 * E, -72 * E)], t0, t1, 4.2)
        # las luces del camino le recorren el techo
        sw = L.group(); w_ = L.group(); p = c.sub(gr=w_); p.poly([(x0 - 58 * E, -8 * E), (x0 - 22 * E, -8 * E), (x0 - 6 * E, 2 * E), (x0 - 34 * E, 2 * E)], (.62, .80, 1)); T.alpha(t0 - .1, w_, 0); sh.spawned(sw, 1007, k51=w_, k35=.8, k10=0); sh.spawned(sw, 901, k51=w_, k28=54 * E, k29=0, k10=.16); sh.spawned(sw, 1007, dly=.10, k51=w_, k35=0, k10=.07); sh.spawned(sw, 901, dly=.18, k51=w_, k28=-54 * E, k29=0, k10=0); [sh.fire(t0 + .02 + i * BEAT, sw) for i in range(15)]
    # salida: arrancan de golpe desde abajo; luego se adelantan por turnos y al final se meten en el corazon
    A, B = gc[1], gc[0]
    for g, d in ((A, 0), (B, .06)): T.move(t0 - .02, g, 0, -84, 0); T.move(t0 + .02 + d, g, 0, 84, .55, 3, 2.4)
    for t, g, dx, dy, d in ((t0 + .9, A, 10, 6, 1.7), (t0 + .9, B, 14, -4, 1.7), (t0 + 2.75, A, -20, -10, 1.8), (t0 + 2.75, B, -10, 9, 1.8), (t0 + 4.7, A, 10, 4, 1.3), (t0 + 4.7, B, -4, -5, 1.3)): T.move(t, g, dx, dy, d, 1, 2)
    for i in range(1, 15): t = t0 + i * BEAT; g = gc[i % 2]; T.move(t, g, 0, 1.8, .06, 3, 2); T.move(t + .07, g, 0, -1.8, .18, 1, 2)
    te = tq(59, 9)                                             # se alejan: una copia sencilla de cada coche es la que encoge
    for g, sg, nm, skin, z in ((A, -1, 'r_azul', 'azul', 120), (B, 1, 'r_rosa', 'rosa', 1500)):
        fx, fy = (0, 0) if sg < 0 else (0, 0); g2, c = L.group(), L.group(); q = Ink(la.sub(bx=la.bx + ox, by=la.by + oy), z).sub(gr=g2); q.dib(nm, fx, fy, E, col=dict(chapa=skin), ch=dict(piloto=lz.tl), gain=1.25, vmin=.1, amin=9); x, y = sg * 165 * E, -40 * E; o = la.put(GLOWS, ox + x, oy + y, .05, .05, (0, 0, 0), gr=[g2, c]); o['135'] = '1'; [q.disc(sg * a * E, -72 * E, 4.5, CYC) for a in (240, 168)]; [q.disc(sg * a * E, -72 * E, 2.4, ICEC) for a in (240, 168)]
        T.toggle(max(.05, t0 - .3), g2, False); T.toggle(te, g, False); T.toggle(te, g2, True); T.scale(te + .01, g2, c, .14, .14, t1 - te - .03, 2, 1.7); T.move(te + .01, g2, 14 - x * .93, 26, t1 - te - .03, 2, 1.5)
    # ritmo
    K = [sh.macro([('pulse', lz.lp, 1.7, .03, .26), ('pulse', lz.w[i], 1.7, .03, .30), stage(173, 1.2), stage(174, 1.2)]) for i in (0, 2)]; cp = sh.macro([('pulse', lz.tl, 1.8, .05, .30), ('pulse', lz.sg, 1.7, .04, .30)]); ht = sh.macro([('pulse', lz.w[1], 1.6, .02, .16), ('pulse', lz.rf, 1.6, .02, .16)])
    for b in range(56, 60):
        [sh.fire(tq(b, s), K[i % 2]) for i, s in enumerate(kick(b))]; [sh.fire(tq(b, s), cp) for s in clap(b)]; [sh.fire(tq(b, s), ht) for s in hat(b)]
    print('avance', V.ntr)
def s9(sh):
    """ADN: una hebra azul y otra rosa (los dos coches convertidos en estelas de luz que se trenzan)."""
    L = sh.L; O = [o for o in L.objs if o['1'] not in TRIG and 4634 in groups(o)]; hue = lambda o: float(o['43'].split('a')[0]) if '43' in o else 0
    A = {}
    for o in O:                                                 # nodos: el tono de la v9 dice de que hebra es cada uno
        if o['1'] == '3621' and o.get('21') == '178' and -124 < hue(o) < -100: A.setdefault(round(f(o, 2) / 10), []).append((f(o, 2), f(o, 3)))
    near = lambda o: any(math.dist((f(o, 2), f(o, 3)), p) < 5 for q in (-1, 0, 1) for p in A.get(round(f(o, 2) / 10) + q, ())); n = 0
    for o in O:
        h = hue(o)
        if '43' not in o: continue
        own = o.get('21') == '178' and -124 < h < -100
        if own or near(o): q = o['43'].split('a'); q[0] = str(int(round(h + (92 if own else 126)))); q[2] = num(round(min(1, float(q[2]) * 1.12), 3)); o['43'] = 'a'.join(q); n += 1
    print('hebra rosa', n)
def s89(sh): s8(sh); s9(sh)
