"""Escenas 6-10: aurora, Saturno, corazon, ADN y papel."""
from shot import *
def twinkle(sh, t0, t1, n, W, H, dy, chn, seed, k=1.0, drift=0):
    """estrellas en varios canales que titilan por turnos."""
    L, T = sh.L, sh.T; chs = [L.channel(red(.55), blend=True) for _ in range(chn)]; la, g = sh.layer(t0, t1, zl=-3, ch=chs[0], zo=-60); stars(la, random.Random(seed), n, W, H, chs, dy=dy, k=k, big=.10)
    if drift: T.move(t0, g, drift, 0, t1 - t0)
    return chs, la, g
def comet(sh, t, x, y, dx, dy, dur=.7, k=1.0):
    """estrella fugaz."""
    L, T = sh.L, sh.T; ch = L.channel(red(0), blend=True); la, g = sh.layer(t - .05, t + dur + .5, zl=-3, ch=ch, zo=-50); q = L.group(); a = math.degrees(math.atan2(dy, dx))
    for i in range(7): d = i * 16; la.glow(x - math.cos(math.radians(a)) * d, y - math.sin(math.radians(a)) * d, 13 - i * .8, 2.4 - i * .28, dim(ICE if i < 2 else AZURE, (1 - i / 8) * k), rot=-a, gr=q)
    la.glow(x, y, 5, 5, ICE, gr=q); T.move(t, q, dx, dy, dur, 3, 1.6); T.pulse(t, ch, red(1.6), .05, dur * .3, dur * .8)
def s6(sh):
    L, T = sh.L, sh.T; t0, t1 = 160 * BEAT, 192 * BEAT; R = {int(f(o, 51)) for o in L.objs if o['1'] == '1346' and int(f(o, 71)) == 3335} - {3349, 3350, 3353} | {3717}; L.strip([3329, 3330], keep=lambda o: R.intersection(groups(o)))
    s = Shot(sh, 'aurora', t0, t1, u=1.24, dy=34, on=.45); B = range(40, 48); s.lv['base'] = .86; s.chords(B)
    # medio tiempo: cada bombo suelta una ola de aurora que tarda medio compas en apagarse
    w = [s.macro(s.hit('base', 1.24, .04, .5), s.hit(n, v, .08, .95, 0, .03), stage(147, 1.22, .04, .6), stage(124, 1.25, .04, .6)) for n, v in (('auA', 1.55), ('auB', 1.6), ('auC', 1.6))]; w2 = s.macro(*[s.hit(n, 1.7, .15, 1.1, 0, .06) for n in ('auA', 'auB', 'auC')]); n = 0
    s.fire(t0 + .01, w2)
    for r in B:
        for q in kick(r):
            if (r, q) != (40, 0): s.fire(tq(r, q), w[n % 3])
            n += 1
    ch, la, g = twinkle(sh, t0, t1, 120, 1000, 330, 120, 3, 61, .9); m = [sh.macro([('pulse', c, 1.5, .03, .30)]) for c in ch]; i = 0
    for r in B:
        for q in hat(r): sh.fire(tq(r, q), m[i % 3]); i += 1
    for r, x, y, dx, dy in ((41, -120, 170, 210, -80), (43, 210, 185, -230, -70), (45, -40, 178, 240, -96)): comet(sh, tq(r, 14), x, y, dx, dy)
    s.drift(t0 + .3, 90.24 - t0 - .3, -16, 0); s.grow(90.24, 1.114, 1.78, 13); return s
def cave_left(L, x0=33680):
    """la cueva empezaba justo en el borde de la pantalla y al entrar se veia el corte: se alarga hacia la izquierda con las mismas rocas en espejo."""
    G = lambda o: groups(o); rock = [o for o in L.objs if 3922 in G(o) and o.get('21') == '159' and o['1'] in ('211', '693')]; out = []
    lay = lambda o: 3950 if 3950 in G(o) else 3951 if 3951 in G(o) else 0; base = lambda o: o['1'] == '211' and f(o, 129) > 5
    for l in (3950, 3951, 0):
        for up in (0, 1):
            R = [o for o in rock if lay(o) == l and (f(o, 3) > 750) == bool(up) and not base(o)]; e = min((o for o in R if o['1'] == '211'), key=lambda o: f(o, 2)); xe = f(e, 2) - f(e, 128) * 15 * math.cos(math.radians(f(e, 6))) + 6
            for o in R:
                x = f(o, 2)
                if not xe < x < 2 * xe - x0: continue
                q = dict(o); q['2'] = num(2 * xe - x)
                if '131' in o or o['1'] == '693': rx, ry = (f(o, 131), f(o, 132)) if '131' in o else (f(o, 6), f(o, 6)); q.pop('6', 0); q['131'] = num(round(-rx % 360, 2)); q['132'] = num(round((180 - ry) % 360, 2))
                elif '6' in o: q['6'] = num(round(-f(o, 6) % 360, 2))
                out.append(q)
    for l, up, X in ((3950, 1, (33830.2, 33590.2)), (0, 0, (33885.2, 33645.2)), (0, 1, (34365.2, 34125.2, 33885.2, 33645.2))):
        m = min((o for o in rock if lay(o) == l and base(o) and (f(o, 3) > 750) == bool(up)), key=lambda o: f(o, 2))
        for x in X: out.append(dict(m, **{'2': num(x)}))
    L.new += out; print('cueva alargada', len(out))
def s7(sh):
    L, T = sh.L, sh.T; t0, t1 = 192 * BEAT, 224 * BEAT; L.strip([3920, 3921, 3922, 3937], keep=lambda o: {4187, 3950, 3951}.intersection(groups(o)) or (3922 in groups(o) and o.get('21') == '159' and o.get('24') == '-1') or (o.get('21') == '392' and f(o, 128) > 40)); s = Shot(sh, 'saturno', t0, t1, u=1.16, on=.0); s.grow(t0 - .045, 0, 1.8); s.grow(t0, .7, 1.8, 12, div=True)
    # la franja de roca de delante (capa -1) es el suelo y el techo de verdad: se queda
    cave_left(L)
    # amanece sobre Saturno: el sol sube durante toda la frase; la nebulosa respira con cada acorde
    s.level(t0, .25, 0, 'nebula'); s.level(t0, .5, 0, 'cueva')
    for i, (v, b0, nb) in enumerate(((.35, 48, 2), (.75, 50, 2), (1.25, 52, 3))): s.level(tq(b0) + .03, v, nb * 4 * BEAT - .06, 'sol')
    for b in range(48, 55): v = {'D': .95, 'F#': .55, 'B': 1.25}[chord(b)]; s.level(tq(b) + .03, v, 1.5, 'nebula', hue=HUE[chord(b)])
    cr, c2 = s.macro(s.hit('cueva', 1.6, .06, .9, 0, .05), s.hit('base', 1.16, .05, .8, 0, .04)), s.macro(s.hit('cueva', 1.25, .05, .5, 0, .03)); [s.fire(tq(b, 0), cr) for b in range(48, 55)]
    for b, Q_ in ((48, (10,)), (49, (8,)), (50, (8,)), (51, (11,)), (52, (4, 14)), (53, (9, 14)), (54, (12,))): [s.fire(tq(b, q), c2) for q in Q_]      # notas graves de esta parte, tal como suenan
    ch, la, g = twinkle(sh, t0, tq(55), 130, 980, 520, 0, 3, 71, .8, -26); m = [sh.macro([('pulse', c, 1.5, .05, .55)]) for c in ch]; i = 0
    for b in range(48, 55):
        for q in (0, 6, 11): sh.fire(tq(b, q), m[i % 3]); i += 1
    s.dolly(t0 + .75, tq(55) - t0 - .75, .02, .16, 50, 0, 1, 1.3)
    # compas 55: se apaga todo; en la oscuridad laten dos golpes rosas
    for n, v in (('sol', 0), ('nebula', .04), ('cueva', .08), ('base', .25)): s.level(tq(55), v, .45, n)
    c = L.channel(red(0), blend=True); lz, g = sh.layer(tq(55) - .1, t1, zl=-3, ch=c, zo=20); lz.glow(-6, 20, 120, 110, dim(PINK, .55)); lz.glow(-6, 20, 52, 48, dim(PINK, .7)); lz.glow(-6, 20, 20, 19, dim(mix(PINK, ICE, .5), .8)); lub = sh.macro([('pulse', c, .8, .03, .16)]); dub = sh.macro([('pulse', c, 1.35, .04, .34)])
    for q in (4, 10): sh.fire(tq(55, q), lub); sh.fire(tq(55, q + 1.3), dub)
    return s
def s8(sh):
    L, T = sh.L, sh.T; t0, t1 = 224 * BEAT, 240 * BEAT; L.strip([4244, 4245, 4252, 4253, 4633, 4634]); s = Shot(sh, 'corazon', t0, t1, u=1.10, on=.35); B = range(56, 60); s.grow(t0 - .045, 0, 1.45); s.grow(t0, .65, 1.45, 12, div=True); s.lv['base'] = .86; s.chords(B, .7)
    # el corazon late con el bombo: se hincha y se ilumina; palmas y platillos en los fondos
    c = s.center(-10, 26); near = s.b[-1]; act = lambda g: None; k1 = s.macro(s.hit('latido', 1.45, .05, .36), s.hit('base', 1.36, .03, .32), stage(173, 1.25)); k2 = s.macro(s.hit('latido', 1.20, .04, .34), s.hit('base', 1.28, .03, .30), stage(173, 1.18))
    for g in s.b[1:]:
        for m in (k1, k2): sh.spawned(m, 2067, k51=g, k71=c, k150=1.07, k151=1.07, k10=.05); sh.spawned(m, 2067, dly=.07, k51=g, k71=c, k150=1.07, k151=1.07, k153=1, k154=1, k10=.30, k30=3, k85=2)
    for r in B:
        for i, q in enumerate(kick(r)):
            if (r, q) != (56, 0): s.fire(tq(r, q), k1 if i % 2 == 0 else k2)
    s.fire(t0 + .01, s.macro(s.hit('latido', 2.0, .15, .8), s.hit('azul', 1.8, .1, .7), s.hit('fondoA', 2.0, .1, .8), s.hit('fondoB', 2.0, .1, .8)))
    s.pattern(B, clap, s.macro(s.hit('azul', 1.9, .05, .40), s.hit('fondoA', 1.9, .04, .4))); s.pattern(B, hat, s.macro(s.hit('fondoB', 2.0, .02, .22))); s.pattern(B, stab, s.macro(s.hit('fondoA', 1.2, .02, .18)))
    # brasas que suben desde abajo
    rnd = random.Random(8); ch = L.channel(red(.85), blend=True); la, g = sh.layer(t0, t1, zl=-3, ch=ch, zo=20); q1 = L.group()
    for i in range(70): x, y = rnd.uniform(-430, 430), rnd.uniform(-230, 900); r = rnd.uniform(1.2, 3.4); la.glow(x, y - 420, r * 1.6, r * 1.6, dim(PINK if rnd.random() < .45 else AZURE, rnd.uniform(.4, .9)), gr=q1)
    T.move(t0, q1, -40, 430, t1 - t0); return s
def helix(sh, t0, t1, ang=21, R=66, P=264, per=13, cy=6):
    """ADN nitido que gira de verdad: al deslizar el dibujo por su eje, las dos cadenas se cruzan delante y detras. Cada bombo le da un empujon."""
    L, T = sh.L, sh.T; ch = sh.helix = L.channel((.92, 0, 0)); la, g = sh.layer(t0, t1, zl=-3, ch=ch, zo=0); q = L.group(); li = [L.channel(red(.15), blend=True) for _ in range(4)]; a = math.radians(ang); ux, uy = math.cos(a), math.sin(a); st = P / per; trav = P * 2.0; n0, n1 = -int(600 / st), int((600 + trav) / st) + 1; W = lambda s_, h: (s_ * ux - h * uy, s_ * uy + h * ux + cy)
    CA, CB = (.05, .20, .86), (.12, .46, .98)
    for i in range(n0, n1):
        s_ = i * st - 0; f_ = 2 * math.pi * i / per; y, z = R * math.sin(f_), math.cos(f_); A, B = W(s_, y), W(s_, -y); m = W(s_, 0)
        for (X, Y), zz, c in ((A, z, CA), (B, -z, CB)):
            k = .30 + .52 * (zz + 1) / 2; r = 8.6 + 2.6 * zz; zo = 10 + int(round(9 * zz)); la.disc(X, Y, r, dim(c, k * .42), zo=zo, gr=q); la.disc(X - r * .13, Y + r * .15, r * .80, dim(c, k), zo=zo, gr=q)
            if zz > -.35: la.glow(X - r * .34, Y + r * .38, r * .62, r * .62, dim(mix(c, ICE, .65), min(1, k * 1.25)), zo=zo, gr=q)
        if abs(y) > 13:                                              # peldano: dos mitades, azul y rosa
            e = 1 - 8 / abs(y); a1, b1 = W(s_, y * e), W(s_, -y * e); la.line(*a1, *m, 3.4, dim(CA, .52), zo=10, gr=q); la.line(*m, *b1, 3.4, (.36, .05, .20) if i % 3 == 0 else dim(CB, .42), zo=10, gr=q)
            la.sub(ch=li[i % 4], zl=-3, zo=40).glow(m[0], m[1], abs(y) * 1.02, 13, (.95, .14, .46) if i % 3 == 0 else (.14, .46, 1), rot=ang + 90, gr=q)
    D = t1 - t0; T.move(t0, q, -trav * .45 * ux, -trav * .45 * uy, D)
    B_ = [(r, k) for r in range(60, 64) for k in kick(r)]; stp = trav * .55 / len(B_)
    for r, k in B_: T.move(tq(r, k), q, -stp * ux, -stp * uy, .40, 15, 2)
    run = [sh.macro([('pulse', li[(j + d) % 4], 1.35 - .15 * j, .03, .20) for j in range(1)]) for d in range(4)]; seq = 0
    for r in range(60, 64):
        for k in sorted(set(hat(r) + stab(r) + clap(r))): sh.fire(tq(r, k), run[seq % 4]); seq += 1
    return q
def s9(sh):
    L, T = sh.L, sh.T; t0, t1 = 240 * BEAT, 256 * BEAT; s = Shot(sh, 'adn', t0, t1, u=1.27, on=.16); B = range(60, 64); s.lv['base'] = .42; helix(sh, t0, t1); s.chords(B); s.level(t0, .25, 0, 'azul'); k1, k2 = s.macro(s.hit('nucA', 1.45, .04, .40), s.hit('base', .72, .03, .32), stage(sh.helix, 1.25), stage(173, 1.2)), s.macro(s.hit('nucB', 1.45, .04, .40), s.hit('base', .66, .03, .32), stage(sh.helix, 1.18), stage(173, 1.15))
    for r in B:
        for i, q in enumerate(kick(r)): s.fire(tq(r, q), k1 if i % 2 == 0 else k2)
    s.pattern(B, clap, s.macro(s.hit('fondo', 1.5, .05, .4), s.hit('azul', 1.25, .04, .38))); h1, h2 = s.macro(s.hit('nucB', 1.15, .02, .18)), s.macro(s.hit('nucA', 1.15, .02, .18))
    for r in B:
        for i, q in enumerate(hat(r)): s.fire(tq(r, q), h1 if i % 2 == 0 else h2)
    s.fire(t0 + .01, s.macro(*[s.hit(n, 1.7, .08, .6) for n in ('nucA', 'nucB', 'azul', 'fondo')])); s.dolly(t0 + .05, t1 - t0 - .05, .06, .075, 0, 0); return s
def anchor(sh, la, x, y):
    """punto de apoyo invisible para girar o escalar un grupo."""
    g = sh.L.group(); o = la.put(SOLID, x, y, .05, .05, (0, 0, 0), gr=g); o['135'] = '1'; return g
def s10(sh):
    """teatro de papel: un libro desplegable. Cada platillo del corte levanta una pieza y al final todo se pliega."""
    L, T = sh.L, sh.T; t0, t1 = 256 * BEAT, 264 * BEAT; crane = set(range(5045, 5057)) | {5079}; L.strip([5001, 5002], keep=lambda o: crane.intersection(groups(o))); rnd = random.Random(10); F = sh.macro
    pc = L.channel((1, 0, 0)); la, g = sh.layer(t0, t1, zl=-5, ch=pc, zo=0); CX, CY = 26, 6; la.rect(0, 0, 1000, 520, (.006, .020, .105), zo=-100); la.glow(CX, CY, 430, 330, (.012, .055, .30), zo=-99)
    pop = lambda t, q, c, d=.40: (T.scale(t0 - .03, q, c, .02, .02, 0), T.scale(t, q, c, .02, .02, d, 18, 2, True))
    # rosetas: tres discos de papel festoneados, cada uno con su sombra y su lampara escondida
    lamp = []; R = []
    for i, (r, n, col, t, tw) in enumerate(((186, 17, (.010, .042, .22), tq(64), 26), (140, 13, (.016, .088, .45), tq(64, 2), -34), (95, 10, (.075, .215, .64), tq(64, 4), 40))):
        q = L.group(); c = anchor(sh, la, CX, CY); ch = L.channel(red(.2), blend=True); lamp.append(ch); z = -90 + 12 * i; k = 2 * math.pi / n; rs = r * math.sin(k / 2) * 1.16; la.glow(CX + 3, CY - 7, r * 1.42, r * 1.42, (0, 0, .004), zo=z, gr=q)
        for j in range(n): x, y = CX + r * math.cos(k * j) * .93, CY + r * math.sin(k * j) * .93; la.disc(x, y, rs, col, zo=z + 1, gr=q)
        la.disc(CX, CY, r * .95, col, zo=z + 2, gr=q)
        for j in range(n): x, y = CX + r * math.cos(k * j) * .93, CY + r * math.sin(k * j) * .93; la.disc(x, y, rs * .86, mix(col, (.35, .60, 1), .13), zo=z + 3, gr=q); la.disc(x * 1 + (CX - x) * .06, y + (CY - y) * .06, rs * .84, col, zo=z + 4, gr=q)
        lb = la.sub(ch=ch, zl=-3); [lb.glow(CX + r * .95 * math.cos(k * j), CY + r * .95 * math.sin(k * j), rs * 1.7, rs * 1.7, (.05, .22, .95), zo=i, gr=q) for j in range(n)]
        pop(t, q, c); T.rot(t0 + .02, q, c, tw, t1 - t0); R.append((q, c))
    # corazon doblado por la mitad
    q = L.group(); c = anchor(sh, la, CX, CY); hc = L.channel(red(.9)); hl = la.sub(ch=hc); la.glow(CX + 3, CY - 9, 92, 84, (.01, .02, .08), zo=-50, gr=q); hl.put(3623, CX, CY - 2, 4.3, 4.5, (.62, .035, .17), zo=-49, gr=q); hl.put(3623, CX - 3, CY + 2, 3.55, 3.75, (.86, .07, .27), zo=-48, gr=q); hg = L.channel(red(.25), blend=True); la.sub(ch=hg, zl=-3).glow(CX, CY, 120, 110, (.95, .08, .32), gr=q); pop(tq(64, 6), q, c, .5); R.append((q, c))
    beat = L.group(); sh.spawned(beat, 1006, k51=185, k45=0, k46=.03, k47=.34, k7=int(HR * 1.22 * 255), k8=0, k9=0); sh.spawned(beat, 1006, k51=hg, k45=.03, k46=.06, k47=.45, k7=int(red(1.5)[0] * 255), k8=0, k9=0); sh.spawned(beat, 1006, k51=hc, k45=.02, k46=.05, k47=.35, k7=int(red(1.4)[0] * 255), k8=0, k9=0); sh.spawned(beat, 2067, k51=q, k71=c, k150=1.13, k151=1.13, k10=.06); sh.spawned(beat, 2067, dly=.08, k51=q, k71=c, k150=1.13, k151=1.13, k153=1, k154=1, k10=.30, k30=3, k85=2)
    # ciudad: edificios que se levantan de uno en uno
    wa, wb = L.channel(red(.75)), L.channel(red(.75)); up = 190; B = []; x = -372
    while x < 380:
        w = rnd.uniform(34, 58); h = rnd.uniform(78, 150) * (.72 + .55 * min(1, abs(x - CX) / 300)); B.append((x + w / 2, w, h, L.group())); x += w * rnd.uniform(.92, 1.22)
    when = [(64, 8), (64, 10), (64, 11), (64, 12), (64, 14)]; order = sorted(range(len(B)), key=lambda i: abs(B[i][0] - CX))
    for n_, i in enumerate(order):
        x, w, h, q = B[i]; y0 = -190 - up; back = i % 2; col = (.010, .036, .19) if back else (.004, .013, .070); z = -30 + (0 if back else 8); la.lin(x + w / 2 + 4, y0 + h / 2, h, 9, (0, 0, .01), rot=90, zo=z, gr=q); la.rect(x, y0 + h / 2, w, h, col, zo=z + 1, gr=q); la.rect(x, y0 + h - 1.2, w, 2.4, mix(col, (.3, .55, 1), .30), zo=z + 2, gr=q); nx = 3 if w > 46 else 2
        for a in range(nx):
            for b in range(int((h - 22) // 21)):
                if rnd.random() < .80: la.sub(ch=wa if (a + b) % 2 else wb).rect(x + (a - (nx - 1) / 2) * w / (nx + .35), y0 + h - 17 - b * 21, 7.5, 10, (.78, .10, .34) if rnd.random() < .07 else mix((.05, .20, .80), (.42, .70, 1), rnd.random() * .8), zo=z + 2, gr=q)
        t = tq(*when[min(len(when) - 1, n_ * len(when) // len(order))]) + .02 * (n_ % 3); T.move(t, q, 0, up, .34, 18); T.move(tq(65, 11) + .018 * n_, q, 0, -up, .26, 17)
    # hilos con corazones y estrellas que bajan del techo y se mecen
    for i, (x, l, s_, hrt) in enumerate(((-292, 118, 1.15, 1), (-196, 74, .85, 0), (218, 84, .95, 1), (306, 128, 1.2, 0))):
        q = L.group(); y = 205; la.rect(x, y - l / 2, .9, l, (.10, .22, .55), zo=-20, gr=q)
        if hrt: la.put(3623, x + 2, y - l - 9, s_ * 1.05, s_ * 1.05, (.012, .02, .08), zo=-19, gr=q); hl.put(3623, x, y - l - 7, s_, s_, (.80, .06, .25), zo=-18, gr=q)
        else: [la.put(SOLID, x, y - l - 8, .62 * s_, .62 * s_, (.30, .52, .95), rot=a, zo=-18, gr=q) for a in (0, 45)]
        c = anchor(sh, la, x, y); T.move(t0 - .03, q, 0, 190, 0); T.move(tq(64, 1 + 2 * i), q, 0, -190, .42, 18); T.rot(t0, q, c, -5 if i % 2 else 5, .01); T.rot(tq(64, 4 + 2 * i), q, c, 10 if i % 2 else -10, 1.25, 13); T.rot(tq(65, 0) + .24 * i, q, c, -10 if i % 2 else 10, 1.2, 13)
    # ritmo: la luz sale del centro por anillos; ventanas con los platillos; el corazon, con el bombo
    run = L.group(); [sh.spawned(run, 1006, dly=round(i * BEAT / 4, 3), k51=c_, k45=.02, k46=.05, k47=.42, k7=int(red(1.15 - .1 * i)[0] * 255), k8=0, k9=0) for i, c_ in enumerate(lamp[::-1])]
    for r, q in ((64, 8), (65, 0), (65, 4), (65, 8)): sh.fire(tq(r, q) + .005, run)
    for r, q in ((64, 6), (64, 12), (65, 0), (65, 4), (65, 8)): sh.fire(tq(r, q) + .01, beat)
    w1, w2 = F([('pulse', wa, 1.7, .02, .22)]), F([('pulse', wb, 1.7, .02, .22)]); [sh.fire(tq(r, q), w1 if i % 2 else w2) for i, (r, q) in enumerate([(r, q) for r in (64, 65) for q in hat(r) if (r, q) > (64, 8) and (r, q) < (65, 12)])]
    for i, (q, c) in enumerate(R[::-1]): T.scale(tq(65, 12) + .05 * i, q, c, .02, .02, .24, 17)      # se pliega
    return None
