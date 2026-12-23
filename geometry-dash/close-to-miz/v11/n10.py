"""Escena 10 (121.9-125.7 s): el mundo de papel de la v9 con dos coches de origami que corren por encima de las nubes de papel."""
from ciudad import *
A10, B10 = tq(64), tq(66)
R1, R2, R3, R4, R5, R6 = (tq(b) for b in (66, 67, 68, 69, 70, 72))
# coche de origami: puntos (x, y) y caras con su tono, como las grullas de la v9
PU = dict(A=(-60, 5), B=(-61, 19), C=(-48, 24), D=(-35, 23), E=(-13, 36), F=(7, 36), G=(29, 22), H=(53, 16), I=(64, 9), J=(61, 4), S1=(-22, 3), S2=(20, 3), M1=(-33, 14), M2=(-2, 21), M3=(34, 13), W1=(-15, 23), W2=(-9, 33), W3=(4, 33), W4=(22, 22))
CA = [('A', 'B', 'M1', .52), ('B', 'C', 'M1', .74), ('C', 'D', 'M1', .96), ('D', 'M2', 'M1', .70), ('M1', 'M2', 'S1', .50), ('A', 'M1', 'S1', .40), ('S1', 'M2', 'S2', .60), ('M2', 'M3', 'S2', .78), ('D', 'E', 'M2', .82), ('E', 'F', 'M2', .97), ('F', 'G', 'M2', .88), ('M2', 'G', 'M3', .94), ('G', 'H', 'M3', 1.0), ('H', 'I', 'M3', .72), ('I', 'J', 'M3', .55), ('J', 'S2', 'M3', .46)]
def papel(sh, k, x, y, s, c, t0, t1, lz):
    """coche de papel plegado; las ruedas (hexagonos) giran."""
    L = sh.L; g = L.group(); q = k.sub(gr=g); P = lambda n: (x + PU[n][0] * s, y + PU[n][1] * s)
    out = [P(n) for n in 'ABCDEFGHIJ']; m = (x, y + 16 * s); q.poly([(a + (a - m[0]) * .035, b + (b - m[1]) * .13) for a, b in out], sc(mix(c, ICEC, .75), .95), e=0)       # canto blanco del papel
    for a, b, d, v in CA: q.tri(P(a), P(b), P(d), sc(mix(c, ICEC, max(0, v - .55) * 1.1), v))
    q.poly([P('W1'), P('W2'), P('W3'), P('W4')], (.012, .035, .15)); q.tri(P('W1'), P('W2'), P('W3'), (.03, .09, .34)); q.disc(x + 60 * s, y + 9.5 * s, 2.6 * s, ICEC, ch=lz.hl); q.rect(x - 60 * s, y + 15 * s, 2.6 * s, 6 * s, PKC, ch=lz.tl)
    for wx in (-37, 38):
        w, cen = L.group(), L.group(); X, Y = x + wx * s, y + 4 * s; o = q.la.put(GLOWS, X, Y, .05, .05, (0, 0, 0), gr=[g, cen]); o['135'] = '1'; H_ = [(X + 11.5 * s * math.cos(math.pi * i / 3), Y + 11.5 * s * math.sin(math.pi * i / 3)) for i in range(6)]; q.poly([(X + (a - X) * 1.16, Y + (b - Y) * 1.16) for a, b in H_], sc(ICEC, .85), gr=w); z = q.z + 1
        for i in range(6): q.tri((X, Y), H_[i], H_[(i + 1) % 6], sc(STEEL, .5 + .32 * (i % 3)), gr=w, zo=z)
        q.z = z; q.disc(X, Y, 3 * s, ICEC); sh.T.rot(t0, w, cen, 210 * (t1 - t0), t1 - t0)
    k.z = q.z; return g
def s10(sh):
    L, T = sh.L, sh.T; lz = Luces(L); c0 = L.channel(red(1)); rnd = random.Random(10)
    # el latido de la flor entera (675 piezas agrandandose) pasa al corazon y sus dos anillos de dentro
    P = L.group(); n = 0
    for o in L.objs:
        G = groups(o)
        if o['1'] not in TRIG and 5010 in G and (5015 in G or 5016 in G or o.get('24') == '-1'): o['57'] = '.'.join(map(str, G + [P])); n += 1
    m = 0
    for o in L.objs:
        if o['1'] == '2067' and int(f(o, 51)) == 5010: o['51'] = str(P); o['150'] = o['151'] = num(1.09); m += 1
    print('latido de la flor: piezas', n, 'pulsos', m)
    # los dos coches saltan de nube en nube
    for zl, zo, kx, y, s, c, x0, dx, hop, d in ((-3, 47, 1.0, -112, .74, (.16, .42, 1), -300, 520, 10, 0), (-3, 40, 1.0, -94, .62, (1, .22, .52), -455, 520, 9, .5)):
        la, g = plano(sh, A10, B10, kx, zl=zl, ch=c0); k = Ink(la, zo * 10); q = papel(sh, k, x0, y, s, c, A10, B10, lz); T.move(A10 + .05 + .15 * d, q, dx, 0, B10 - A10 - .5, 1, 1.4); per = BEAT; i = 0; t = A10 + d * BEAT
        def acts(m_, q=q, hop=hop): sh.spawned(m_, 901, k51=q, k28=0, k29=hop, k10=round(BEAT * .42, 3), k30=3, k85=2); sh.spawned(m_, 901, dly=round(BEAT * .42 + .01, 3), k51=q, k28=0, k29=-hop, k10=round(BEAT * .40, 3), k30=2, k85=2)
        sh.loop(t + .03, B10 - .45, acts, BEAT)
    hp = sh.macro([('pulse', lz.hl, 1.7, .03, .3), ('pulse', lz.tl, 1.7, .03, .3)]); [sh.fire(tq(b, s), hp) for b in (64, 65) for s in (0, 4, 8, 12)]

def pilon(k, x, y0, y1, w, lz, up):
    """obstaculo del recuerdo de la carrera: columna negra en facetas con bandera a cuadros y filo rojo. up: cuelga del techo."""
    r = random.Random(int(x) + up); d = -1 if up else 1; tip = y0 if up else y1; R1_, W1_, B1_ = (1, .15, .27), (.96, .88, .90), (.030, .025, .034); k.box(x - w / 2 - 1.4, y0, x + w / 2 + 1.4, y1, (.62, .09, .16)); k.box(x - w / 2, y0, x + w / 2, y1, B1_); n = max(2, int((y1 - y0) / 24)); k.z += 1
    for i in range(n):
        a, b = y0 + (y1 - y0) * i / n, y0 + (y1 - y0) * (i + 1) / n; m = x + r.uniform(-5, 5)
        for t in (((x - w / 2, a), (m, a), (x - w / 2, b)), ((m, a), (m, b), (x - w / 2, b)), ((m, a), (x + w / 2, a), (m, b)), ((x + w / 2, a), (x + w / 2, b), (m, b))): k._tri(*t, sc((.075, .062, .082), r.uniform(.55, 1.25)), {}, (1, 1, 1))
    k.z += 1
    for j in range(2):
        for i in range(4): k.rect(x - w / 2 + w * (i + .5) / 4, tip - d * (7.5 + 6.4 * j), w / 4, 6.4, W1_ if (i + j) % 2 else B1_)
    k.rect(x, tip - d * 1.8, w + 3, 3.6, R1_, ch=lz.sg); k.rect(x, tip - d * 18.6, w, 1.6, (.70, .62, .64)); n = max(1, int((y1 - y0 - 24) / 15))
    for i in range(min(4, n)): y = tip - d * (28 + 13 * i); k.path([(x - 6, y - d * 3.4), (x, y + d * 2.6), (x + 6, y - d * 3.4)], 2.6, sc(R1_, .95 - .18 * i), ch=lz.w[i % 3])
def espiral(L, gs, r0):
    """quita de una espiral las laminas diminutas del centro (las tapa el resplandor) que tambien habia que agrandar."""
    ob = {}; n = 0
    for o in L.objs:
        if o['1'] == '2067' and int(f(o, 51)) in gs: ob[int(f(o, 51))] = int(f(o, 71))
    cen = {c: (f(o, 2), f(o, 3)) for c in ob.values() for o in L.objs if o['1'] not in TRIG and c in groups(o)}; keep = []
    for o in L.objs:
        if o['1'] not in TRIG:
            g = next((q for q in groups(o) if q in ob), None)
            if g is not None and ob[g] in cen and math.dist((f(o, 2), f(o, 3)), cen[ob[g]]) < r0 and o['1'] in ('211', '693'): n += 1; continue
        keep.append(o)
    L.objs = keep; return n
def rec(sh):
    """recuerdos (125.7-137.1 s): vuelven la avenida, el concierto, la disco y la salida de la carrera. Son las mismas piezas de antes, traidas otra vez delante de la camara."""
    L, T, R = sh.L, sh.T, sh.rec; lz = Luces(L); c0 = L.channel(red(1))
    # 1: la avenida
    if 'avenida' in R:
        L.strip([5122]); a = R['avenida']; a['V'].otra(R1, R2)
        for i in range(4): t = tq(66, 4 * i); [sh.fire(t + (.12 if j else .36), q) for j, q in enumerate(a['sw'])]; sh.fire(t + .01, a['k'] if i % 2 == 0 else a['k2']); (i % 2 and sh.fire(t + .015, a['cp'])); sh.fire(tq(66, 4 * i + 2), a['ht'])
    # 2: el publico del concierto
    if 'masa' in R: L.strip([5249, 5250, 5251]); g, m = R['masa']; sh.otra(g, R2, R3); sh.otro_bucle(m, R2, R3 - .02)
    # 3: la pareja bajo la bola
    print('saltitos de la bola del recuerdo', brinca(L, 5280, -3))
    if 'pareja' in R: g, (G, p0, m) = R['pareja']; sh.otra(g, R3, R4, dx=70); sh.otros_cuadros(G, R3, p0); sh.otro_bucle(m, R3, R4 - .02)
    # 4: la salida; los cristales pasan a ser columnas del circuito y las luces del semaforo caen otra vez
    if 'salida' in R:
        q = R['salida']; L.strip([5341]); X = (L.x(R4) - 420, L.x(R5) + 620); n = 0; keep = []
        for o in L.objs:
            G = set(groups(o)); cr = G & {5352, 5353, 5356, 5357}; rock = not (G - {5339, 5340}) and G and o['1'] in ('693', '211') and o.get('24') == '-1' and X[0] < f(o, 2) < X[1]
            if o['1'] not in TRIG and (cr or rock): n += 1; continue
            keep.append(o)
        L.objs = keep; print('cristales y rocas quitados', n); C = q['C']; a, b = sh.planos[C.g][:2]; sh.otra(C.g, R4, R5, dx=L.cam(b + .04)[1] - L.cam(b + .02)[1]); t = R4 - .32
        # todo vuelve a su sitio antes de aparecer: la toma se agranda para la camara de juego, los coches regresan a la linea y las luces a rojo
        T.scale(t, C.g, q['cen'], 1.25, 1.25, 0); [(T.scale(t, g, c, 2.3, 2.3, 0), T.move(t, g, 0, 4.4, 0)) for g, c in q['cc']]; [T.move(t, g, -v, 10, 0) for g, v in q['pp']]
        lam, ver, tg = q['lam'], q['ver'], tq(69, 12); [T.toggle(R4 - .1, g, False) for g in ver + lam[1:]]; T.toggle(R4 - .1, lam[0], True); [T.toggle(tq(69, 4 * i), g, True) for i, g in enumerate(lam) if i]; [T.toggle(tg, g, False) for g in lam]; [T.toggle(tg, g, True) for g in ver]
        [T.move(tg - .14, g, v, -10, .30, 3, 2) for g, v in q['pp']]; [T.scale(tg + .02 + .04 * i, g, c, 2.3, 2.3, .44 - .04 * i, 2, 1.8, div=True) for i, (g, c) in enumerate(q['cc'])]; r = [int(v * 255 + .5) for v in red(1.5)]
        sh.loop(R4 + .02, R5 - .02, lambda m: [sh.spawned(m, 1006, dly=round(i * .476 / len(q['S']), 3), k51=c, k45=.02, k46=.05, k47=.26, k7=r[0], k8=r[1], k9=r[2]) for i, c in enumerate(q['S'])], .476); T.shake(tg, 2.0, .30)
        ve = q['ve']; T.alpha(R4 - .08, ve, 0, 0); T.alpha(tg + .10, ve, 1, .26)
        hu = q['hu']; T.toggle(R4 - .1, hu, False); T.alpha(R4 - .08, hu, 0, 0); T.move(R4 - .08, hu, 0, -22, 0); T.toggle(tg, hu, True); T.alpha(tg + .02, hu, 1, .20); T.move(tg + .02, hu, 0, 22, .44, 3, 2)      # el humo ya no tapa los coches: brota al arrancar
        # las luces azules de los lados descansan en este recuerdo y los aros de sus orbes toman el tono de la noche
        for g in (6395, 6405): T.toggle(R4 - .02, g, False); T.toggle(R5, g, True)
        ar = L.channel((.95, .42, .46), blend=True)
        for o in L.objs:
            if o['1'] in ('1835', '1836') and {5354, 5358} & set(groups(o)): o['21'] = str(ar); [o.pop(z, None) for z in ('41', '42', '43', '44')]
        la = Lay(L, (0, 0), [], zl=1, ch=c0); k = Ink(la, 40)
        for g, x, y0, y1, up in ((5353, 49485.3, 388, 516, 0), (5352, 49485.3, 660.1, 722, 1), (5357, 49764.1, 388, 479.2, 0), (5356, 49764.1, 623.2, 722, 1)): pilon(k.sub(gr=g), x, y0, y1, 27, lz, up)
        mk = L.group(); T.toggle(.05, mk, False); T.toggle(R4 - .02, mk, True); T.toggle(R5, mk, False); k = Ink(la.sub(zl=-1, add=[mk]), 20); x0, x1 = L.x(R4) - 420, L.x(R5) + 470; N_, F_, G_ = (.022, .018, .026), (1, .15, .27), (.130, .105, .135)
        for y0, y1, yl, ym in ((720, 800, 721.5, 741), (330, 390, 389, 372)): k.box(x0, y0, x1, y1, N_); k.rect((x0 + x1) / 2, ym, x1 - x0, 2.4, G_); k.rect((x0 + x1) / 2, yl, x1 - x0, 3, F_, ch=lz.lp)
        x = x0; i = 0
        while x < x1: k.line(x, 723, x + 19, 740, 2, G_); k.line(x + 19, 740, x + 38, 723, 2, G_); (i % 3 == 0 and k.rect(x + 19, 727, 13, 3.2, (1, .86, .66), ch=lz.w[i % 2])); x += 38; i += 1
        K = sh.macro([('pulse', lz.sg, 1.7, .04, .3), ('pulse', lz.lp, 1.6, .04, .3), ('pulse', C.lz.r, 1.6, .04, .4), ('pulse', C.lz.c, 1.2, .04, .4)]); [sh.fire(tq(69, s), K) for s in (0, 4, 8, 12)]
    # 5: el tunel, sin las laminas diminutas del centro
    print('laminas del centro del tunel', espiral(L, {5364}, 11))
