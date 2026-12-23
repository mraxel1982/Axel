"""S8/S9 · 106.65-122 s · el golpe grande: corazon de cristal con luz propia; despues un escaner de luz recorre la helice."""
from parts import *
from cam import cam
ART, P0, CG = 4244, 4245, 4252; CX, CY = 54.9, -3.8; ROSE = (1, .16, .50)
def build(L, T):
    rnd = random.Random(88); t0, tm, t1 = 224 * BEAT, 240 * BEAT, 256 * BEAT; base = (38245.9, 673.8); V3 = 468.0
    red = lambda v: (v, 0, 0)
    ch = {k: L.channel(red(v), True, 1, 's8_' + k) for k, v in (('halo', .50), ('ray', .42), ('fray', .30), ('love', .42), ('s0', .7), ('s1', .7), ('g0', .30), ('g1', .30), ('ring', .85), ('warp', .8), ('dust', .55), ('cell', .42), ('core', .45), ('scan', .8))}
    dn = [L.channel(red(.22), True, 1, f's9_d{i}') for i in range(8)]
    VG = L.channel((0, 0, 0), False, 1, 's8_vig')
    G8, G9 = L.group('s8only'), L.group('s9only'); PD = plane(L, T, t0, t1, .35, 's8dust'); PC = plane(L, T, tm - .4, t1, .93, 's9cell')
    T.raw(1007, L.x(t0) - 30, k51=G9, k35=0, k10=0); T.alpha(tm - .02, G9, 1, .25); T.alpha(tm, G8, 0, .22); T.scale(tm + .02, 4253, CG, .42, .42, 0)
    B = Lay(L, base, [ART, P0]); X = lambda x: CX + x; Y = lambda y: CY + y
    # --- halo profundo y estrellas
    h = B.sub(zl=-5, zo=-95, ch=ch['halo'], add=G8)
    for r, c, k in ((440, BLUE, .62), (230, AZURE, .50)): h.glow(X(0), Y(0), r, r * .86, dim(c, k))
    stars(B.sub(zl=-5, zo=-90), rnd, 80, 780, 440, [ch['s0'], ch['s1']], big=.10)
    # --- rayos de luz: abanico trasero que gira y velos delante de los petalos
    g1, g2 = L.group('s8ray'), L.group('s8ray2'); ra = B.sub(zl=-5, zo=-70, ch=ch['ray'], add=g1); rb = B.sub(zl=-3, zo=-60, ch=ch['fray'], add=g2)
    for i in range(18): cone(ra, X(0), Y(0), i * 20 + rnd.uniform(-7, 7), rnd.uniform(330, 470), rnd.uniform(9, 24), 3.2, (AZURE, BLUE, ICE, BLUE)[i % 4], k=1.15, n=3 if i % 2 else 1)
    for i in range(7): cone(rb, X(0), Y(0), i * 51 + rnd.uniform(-12, 12), rnd.uniform(260, 400), rnd.uniform(14, 30), 4, (AZURE, BLUE)[i % 2], k=.80, n=1)
    for a, d in ((t0, tm - t0), (tm, t1 - tm)): T.rot(a, g1, CG, 95, d, 0); T.rot(a, g2, CG, -60, d, 0)
    # --- luz rosa del corazon sobre los petalos
    lv = B.sub(zl=-3, zo=-50, ch=ch['love'], add=G8)
    for r, k in ((150, .42), (78, .55)): lv.glow(X(0), Y(0), r, r, dim(ROSE, k))
    lv.glow(X(0), Y(2), 330, 6, dim((1, .55, .78), .75)); lv.glow(X(0), Y(2), 200, 15, dim(ROSE, .40))
    # --- destellos en las puntas de los petalos
    for i in range(26):
        a = rnd.uniform(0, 6.28); r = rnd.uniform(70, 215); q = B.sub(zl=-3, zo=-40, ch=ch['g%d' % (i % 2)]); s = rnd.uniform(.7, 1.5); x, y = X(math.cos(a) * r), Y(math.sin(a) * r)
        q.glow(x, y, 17 * s, 1.1, ICE); q.glow(x, y, 1.1, 17 * s, ICE); q.glow(x, y, 7 * s, 7 * s, dim(AZURE, .9))
    # --- ondas de energia: un aro por golpe
    rg = [L.group(f's8r{i}') for i in range(3)]
    for g in rg:
        q = B.sub(zl=-3, zo=-45, ch=ch['ring'], add=g); ring(q, X(0), Y(0), 52, dim(mix(AZURE, ICE, .25), .95)); ring(q, X(0), Y(0), 47, dim(BLUE, .55)); T.raw(1007, L.x(t0) - 30, k51=g, k35=0, k10=0)
    ws = [L.group(f's8w{i}') for i in range(3)]
    for g in ws:
        q = B.sub(zl=-3, zo=-42, ch=ch['warp'], add=g); T.raw(1007, L.x(t0) - 30, k51=g, k35=0, k10=0)
        for i in range(24):
            a = i * 15 + rnd.uniform(-7, 7); r = rnd.uniform(24, 62); l = rnd.uniform(4, 9); q.glow(X(math.cos(math.radians(a)) * r), Y(math.sin(math.radians(a)) * r), l, rnd.uniform(.35, .7), rnd.choice([ICE, AZURE, CYAN, ICE]), rot=-a, hd=i % 3 == 0)
    P3 = 3 * BEAT
    for b in range(224, 256):
        t = b * BEAT; g = rg[b % 3]; w = ws[b % 3]
        if t + P3 <= t1 + .01 and (b < 240 or b % 2 == 0):
            T.alpha(t, g, .85 if b < 240 else .55, 0); T.scale(t, g, CG, 6.5, 6.5, P3 * .97, 15); T.alpha(t + .12, g, 0, P3 * .60); T.scale(t + P3 * .98, g, CG, 6.5, 6.5, 0, div=True)
        if t + P3 <= t1 + .01:
            T.alpha(t, w, .95, .35); T.scale(t, w, CG, 7.5, 7.5, P3 * .97, 14); T.alpha(t + P3 * .74, w, 0, P3 * .2); T.scale(t + P3 * .98, w, CG, 7.5, 7.5, 0, div=True)
    # --- polvo cerca de la camara
    x = -340; D = (t1 - t0) * V3 * .65; pd = Lay(L, base, [ART, PD], zl=1, zo=-60, ch=ch['dust'])
    while x < 340 + D:
        r = rnd.choice([1.3, 1.8, 2.6, 5, 8]); y = rnd.uniform(-150, 150); c0 = rnd.choice([ICE, AZURE, CYAN, BLUE]); pd.disc(x, y, r, dim(c0, .34 if r > 4 else .8), hd=r < 2); pd.glow(x, y, r * 2.6, r * 2.6, dim(c0, .36)); x += rnd.uniform(26, 60)
    # --- S9: nucleo, celulas de luz desenfocadas, helice encendida y escaner
    c9 = B.sub(zl=-5, zo=-60, ch=ch['core'], add=G9); c9.glow(X(0), Y(0), 380, 300, dim(BLUE, .85)); c9.glow(X(0), Y(0), 150, 120, dim(AZURE, .75)); c9.glow(X(0), Y(0), 60, 60, dim(CYAN, .8))
    c9f = B.sub(zl=-3, zo=-58, ch=ch['core'], add=G9); c9f.glow(X(0), Y(0), 110, 96, dim(mix(AZURE, BLUE, .4), .62))
    b9 = (41838.6 - (tm - (tm - .4)) * V3 * .93, 670.0); cl = Lay(L, b9, [ART, PC, G9], zl=-3, zo=-55, ch=ch['cell'])
    for i in range(20):
        x = -300 + i * 46 + rnd.uniform(-20, 20); y = rnd.uniform(-130, 130); r = rnd.choice([9, 14, 20, 30, 42]); bokeh(cl, x, y, r, rnd.choice([AZURE, BLUE, CYAN, VIO]), v=.42 if r > 25 else .55, halo=2.0)
    dna = [o for o in L.objs if o['1'] == '3621' and 4633 in groups(o) and o.get('128')]
    b1 = Lay(L, (0, 0), [ART, 4633, 4634], zl=-3, zo=-30); b2 = Lay(L, (0, 0), [ART, 4633, 4634], zl=1, zo=-55); big = {}
    for o in dna:
        s = f(o, 128); xx, yy = f(o, 2), f(o, 3); k = (round(xx / 6), round(yy / 6))
        if k not in big or big[k][2] < s: big[k] = (xx, yy, s, int(f(o, 25)))
    pts = sorted(big.values()); used = []
    for xx, yy, s, z in pts:
        if any(abs(xx - a) < 5 and abs(yy - b) < 5 for a, b in used[-8:]): continue
        used.append((xx, yy)); c = dn[int((xx - 41838.6 + 1640) / 164) % 8]; k = s / .56; front = z >= 21; col = CYAN if front else BLUE
        b1.glow(xx, yy, 34 * k, 34 * k, dim(col, .85), ch=c); b1.glow(xx, yy, 15 * k, 15 * k, dim(ICE, .9), ch=c)
        if front: b2.glow(xx, yy, 9 * k, 9 * k, dim(ICE, .85), ch=c); b2.glow(xx, yy, 30 * k, 1.4, dim(ICE, .8), ch=c, hd=True)
    SC = L.group('s9scan'); sc = B.sub(zl=-3, zo=-35, ch=ch['scan'], add=[G9, SC])
    sc.glow(-400, 0, 95, 330, dim(BLUE, .42)); sc.glow(-400, 0, 30, 330, dim(AZURE, .62)); sc.glow(-400, 0, 4.5, 340, dim(ICE, .95))
    v = V3 * .62
    for k in range(4):
        tb = tm + k * 4 * BEAT; d = 4 * BEAT; T.move(tb, SC, 800, 0, d * .985, 0); T.move(tb + d * .99, SC, -800, 0, 0)
        for i in range(-3, 40):
            tt = tb + (164 * i + 82 + 400 - v * k * d) / (800 / d + v)
            if tb - .05 < tt < tb + d - .03: T.pulse(max(tb, tt - .07), dn[(i + 10) % 8], (1, .05, .05), .06, .05, .55)
    vignette(B.sub(zl=5, zo=90, ch=VG), 820, 470, th=140, bh=140, side=140)
    # --- petalos que respiran: apagados entre golpes, encendidos en cada uno
    H8 = {224: 0, 228: 0, 232: -9, 236: 12, 240: 0, 244: 10, 248: -9, 252: 0}
    for b in range(224, 256):
        t = b * BEAT; s9 = b >= 240; hh = H8[b - b % 4]; clap = b % 2; lo, hi = (.34, .78) if s9 else (.42, 1.0)
        if b % 4 == 0:
            for c in (169, 170): T.color(t, c, hsv2rgb(hh, 1, lo), .12 if b == 240 else .05)
        for c in (169, 170): T.pulse(t, c, hsv2rgb(hh, .80 if clap else .96, hi), 0, .04, .40)
        T.pulse(t, ch['halo'], (.95, .03, .03) if not s9 else (.6, 0, 0), 0, .04, .42); T.pulse(t, ch['ray'], (.82, .02, .02), 0, .05, .42); T.pulse(t, ch['fray'], (.62, 0, 0), 0, .05, .42)
        T.pulse(t, ch['love'], (.92, .04, .04), 0, .05, .38); T.pulse(t, ch['g%d' % (b % 2)], (1, .02, .02), 0, .03, .32); T.pulse(t + BEAT / 2, ch['g%d' % ((b + 1) % 2)], (.8, 0, 0), 0, .02, .20)
        T.pulse(t, ch['s%d' % (b % 2)], (1, .5, .5), 0, .03, .30); T.pulse(t + BEAT / 2, ch['dust'], (.95, .15, .15), 0, .02, .25)
        if s9: T.pulse(t, ch['core'], (.95, .04, .04), 0, .04, .42); T.pulse(t, ch['cell'], (.80, .04, .04) if clap else (.60, 0, 0), 0, .04, .42)
def patch(L):
    out = []
    for o in L.objs:
        g = set(groups(o)); c = int(f(o, 21, 1004))
        if ART in g and c == 182: continue
        if o['1'] == '899' and int(f(o, 23)) in (169, 170): continue
        if o['1'] == '1006' and o.get('52') != '1' and int(f(o, 51)) == 170: continue
        out.append(o)
    L.objs = out
    for c in (169, 170): L.chan[c]['1'] = str(int(.42 * 255))
    for o in L.objs:
        if o['1'] == '2903' and o.get('208') != '1' and o.get('209') in ('664', '665'):
            a, b = ((.001, .002, .008), (.007, .024, .120)); a, b = (a, b) if o['209'] == '664' else (b, a)
            o['43'] = hsv_from_red(a); o['44'] = hsv_from_red(b)
