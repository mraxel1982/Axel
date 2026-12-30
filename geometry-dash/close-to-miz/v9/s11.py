"""S11 · 137.2-153 s · vuelta a la bahia: toda la ciudad encendida, luna gigante detras de MiZ, letras de neon y un corazon que late en negro."""
from parts import *
from cam import cam
ART, P0 = 5486, 5487; XF = 52231.85; HY = -23; MX = 186
def build(L, T):
    rnd = random.Random(111); t0, t1 = 288 * BEAT, 322 * BEAT; base = (52307.5, 566.0); D = 4740
    red = lambda v: (v, 0, 0); c = {k: L.names['s1_' + k] for k in ('w0', 'w1', 'w2', 'w3', 'kick', 'clap', 'haze', 'moon', 'beam', 'cld', 'n', 'vig')}
    ch = {k: L.channel(red(v), True, 1, 's11_' + k) for k, v in (('neon', .50), ('miz', .42), ('path', .55), ('lan', .55), ('ray', .34), ('s0', .7), ('s1', .7))}
    def pl(fx, name): g = L.group(name); T.raw(1347, XF, k51=g, k71=21, k10=16.8, k72=fx, k73=1); return g
    PC, PK, PK2, PL, PF = pl(.93, 's11city'), pl(.985, 's11cl'), pl(.965, 's11cl2'), pl(.86, 's11lan'), pl(.45, 's11fg'); B = Lay(L, base, [ART]); W4 = [c['w%d' % i] for i in range(4)]; WC = [ICE, ICE, AZURE, CYAN, BLUE, AZURE]
    # --- estrellas, luna que sale por detras de la ciudad y sus rayos
    stars(B.sub(add=P0, zl=-5, zo=-95), rnd, 95, 680, 210, [ch['s0'], ch['s1']], dy=95, big=.12)
    GM, GR, GC = L.group('s11moon'), L.group('s11ray'), L.group('s11rayc'); my = -112
    mh = B.sub(add=[P0, GM], zl=-5, zo=-60, ch=c['moon']); mh.glow(MX, my, 260, 260, dim(BLUE, .85)); mh.glow(MX, my, 150, 150, dim(AZURE, .85)); mh.glow(MX, my, 420, 7, dim(AZURE, .6))
    ra = B.sub(add=[P0, GM], zl=-5, zo=-62, ch=ch['ray']); ra.put(SOLID, MX, my, .1, .1, (0, 0, 0), gr=GC)
    for i in range(14): cone(ra, MX, my, i * 360 / 14 + rnd.uniform(-7, 7), rnd.uniform(280, 430), rnd.uniform(12, 26), 3.4, (AZURE, BLUE, ICE)[i % 3], k=1.0, n=3 if i % 2 else 1, gr=GR)
    T.raw(1346, XF + 2, k51=GR, k71=GC, k68=80, k10=16.5)
    mo = B.sub(add=[P0, GM], zl=-5, zo=-50, ch=c['n']); mo.disc(MX, my, 70, (.42, .66, 1)); mo.disc(MX - 1.5, my + 1.5, 67, (.66, .84, 1)); mo.disc(MX - 4, my + 4, 61, (.80, .92, 1))
    for x, y, r in ((-26, 22, 13), (14, 30, 8), (26, -4, 16), (-10, -18, 18), (-38, -10, 9), (6, 6, 6), (36, 26, 6), (18, -34, 9), (-18, 44, 6), (-46, 16, 5)): mo.disc(MX + x, my + y, r, (.60, .80, 1), zo=-49); mo.disc(MX + x + r * .12, my + y - r * .12, r * .82, (.68, .86, 1), zo=-48)
    T.raw(901, XF + 3, k51=GM, k28=0, k29=150, k10=9.4, k30=15, k85=2)
    # --- nubes suaves iluminadas por la luna
    for g, n, y0, k in ((PK, 6, 96, .8), (PK2, 5, 128, .95)):
        cd = B.sub(add=g, zl=-5, zo=-30, ch=c['n']); cl = B.sub(add=g, zl=-3, zo=-90, ch=c['cld'])
        for q in range(n): cloud(cd, cl, rnd, -310 + q * 132 + rnd.uniform(-30, 30), y0 + rnd.uniform(-16, 20), rnd.uniform(90, 170), rnd.uniform(9, 16), body=(.005, .013, .042), lit=AZURE, k=k, ly=-1)
    # --- ciudad completa encendida + reflejos largos en el agua
    city = B.sub(add=PC, zl=-5, zo=-1, ch=c['n']); win = B.sub(add=PC, zl=-3, zo=-88); ref = B.sub(add=PC, zl=-1, zo=-30); X0, X1 = -345, 345 + D * .07; x = X0; pv = None
    while x < X1:
        w = rnd.uniform(10, 25); hump = max(math.exp(-((x + 150) / 90) ** 2), .8 * math.exp(-((x - 250) / 110) ** 2)); h = rnd.uniform(6, 15) + hump * rnd.uniform(8, 38)
        soft_box(city, x, HY - 3, HY + h, w, (.007, .019, .074), e=1.8, zo=-1); pv = fill_gap(city, pv, x, w, h, HY - 3, (.007, .019, .074), zo=-1); windows(win, rnd, x, HY + 3, HY + h - 1, w, W4, 3.8, 4.2, 1.3, WC, p=.56, hd=.45)
        if h > 32: win.disc(x, HY + h + 4, 1.1, dim(PINK, .95), ch=c['kick'])
        x += w * rnd.uniform(.72, 1.05)
    x = X0
    while x < X1:
        q = rnd.choice([ICE, ICE, AZURE, CYAN, AZURE, BLUE, PINK]); k = rnd.choice([c['kick'], c['kick'], c['clap']] + W4); r = rnd.uniform(1.8, 3.6); win.disc(x, HY + rnd.uniform(1.5, 5), r, dim(q, .85), ch=k); win.glow(x, HY + 3, r * 3.6, r * 3.2, dim(q, .55), ch=k); l = rnd.uniform(30, 82)
        ref.glow(x, HY - l * .5, r * 1.15, l * .58, dim(q, .62), ch=k)
        for i in range(3): ref.glow(x + rnd.uniform(-1.5, 1.5), HY - l * (.12 + .28 * i) - rnd.uniform(0, 5), r * rnd.uniform(1.6, 2.8) * (1 + i * .35), .9 + i * .25, dim(mix(q, (1, 1, 1), .25), .62 - i * .12), ch=k, hd=i == 2)
        x += rnd.uniform(8, 16)
    hz = B.sub(add=P0, zl=-3, zo=-92, ch=c['haze']); hz.glow(0, HY, 400, 60, dim(BLUE, .85)); hz.glow(MX, HY, 230, 46, dim(AZURE, .70)); hz.glow(0, HY, 330, 120, dim(DEEP, .75)); hr = B.sub(add=P0, zl=-1, zo=-40, ch=c['haze']); hr.glow(MX, HY - 1, 260, 40, dim(BLUE, .5)); hr.glow(30, HY - 1, 380, 5, dim(AZURE, .55))
    # --- camino de luna: trazos que se mecen y brillan por turnos
    ps = [L.group(f's11p{i}') for i in range(3)]; pc = [L.channel(red(.30), True, 1, f's11_p{i}') for i in range(3)]; pa = B.sub(add=P0, zl=-1, zo=-25); y = HY - 3; i = 0
    pa.glow(MX, HY - 60, 34, 80, dim(AZURE, .55), ch=ch['path']); pa.glow(MX, HY - 40, 14, 60, dim(ICE, .5), ch=ch['path'])
    while y > -170:
        d = HY - y; w = 9 + d * .26
        for q in range(2 + int(d / 60)): pa.glow(MX + rnd.gauss(0, 5 + d * .20), y + rnd.uniform(-1.2, 1.2), w * rnd.uniform(.55, 1.25), .7 + d * .010, dim(rnd.choice([ICE, ICE, AZURE, CYAN]), rnd.uniform(.6, 1)), ch=pc[i % 3], gr=ps[(i + q) % 3])
        y -= 2.6 + d * .040; i += 1
    for i, g in enumerate(ps):
        for h in range(17):
            t = t0 + (h * 2 + i * .6) * BEAT
            if t < t1 - 2 * BEAT: T.move(t, g, (7 if (h + i) % 2 else -7) * (.5 if h == 0 else 1), 0, 2 * BEAT * .98, 13)
    # --- neon de las letras
    for g, (x, w) in {5857: (-249, 45), 5869: (-203, 40), 5881: (-156, 44), 5893: (-105, 36), 5905: (-61, 37), 5917: (3, 34), 5929: (55, 42)}.items():
        q = B.sub(add=[P0, g], zl=-3, zo=-70, ch=ch['neon']); q.glow(x + 23, 63, w * 1.25, 52, dim(BLUE, .95)); q.glow(x + 23, 63, w * .85, 38, dim(AZURE, .85)); q.glow(x + 23, 63, w * 1.7, 5, dim(CYAN, .5))
    for g, (x, w) in {5941: (127, 50), 5953: (168, 18), 5965: (202, 42)}.items():
        q = B.sub(add=[P0, g], zl=-3, zo=-70, ch=ch['miz']); q.glow(x + 23, 63, w * 1.35, 54, dim(PINK, .95)); q.glow(x + 23, 63, w * 2.0, 5, dim((1, .5, .75), .6))
    # --- farolillos de papel: los que suben entre las letras y los que rozan la camara
    lg = [L.group(f's11l{i}') for i in range(4)]
    x = -330; i = 0
    while x < 330 + D * .14:
        s = rnd.uniform(.7, 1.25); y = rnd.uniform(-150, 40); g = lg[i % 4]; col = (ICE, AZURE, CYAN)[i % 3]; q = B.sub(add=[PL, g], zl=-1, zo=-20, ch=ch['lan']); bd = B.sub(add=[PL, g], zl=-1, zo=12, ch=c['n'])
        q.glow(x, y, 34 * s, 34 * s, dim(col, .62)); q.glow(x, y - 1, 15 * s, 15 * s, dim(col, .9)); bd.rect(x, y, 6.4 * s, 8.6 * s, mix(col, (1, 1, 1), .2)); bd.rect(x, y + 4.8 * s, 7.6 * s, 1.3 * s, (.01, .03, .10)); bd.rect(x, y - 4.8 * s, 7.6 * s, 1.3 * s, (.01, .03, .10)); x += rnd.uniform(44, 96); i += 1
    for i, g in enumerate(lg):
        T.raw(901, XF + 4 + i, k51=g, k28=0, k29=120 + 30 * i, k10=16.2)
        for h in range(8): T.move(t0 + (h * 4 + i) * BEAT + .05, g, 9 if (h + i) % 2 else -9, 0, 4 * BEAT * .97, 13)
    x = -120; pf = B.sub(add=PF, zl=5, zo=60, ch=ch['lan'])
    while x < D * .55: y = rnd.choice([rnd.uniform(70, 150), rnd.uniform(-160, -110)]); r = rnd.uniform(14, 26); bokeh(pf.sub(add=lg[int(x) % 4]), x, y, r, rnd.choice([AZURE, BLUE, AZURE, CYAN]), v=.30, halo=2.2); x += rnd.uniform(240, 420)
    vignette(B.sub(add=P0, zl=5, zo=90, ch=c['vig']), 740, 420, th=95, bh=88, side=92)
    # --- final: todo se va a negro y queda el corazon latiendo
    GH, HC = L.group('s11heart'), L.group('s11heartc'); hn = L.channel(red(1), False, 1, 's11_heart'); q = B.sub(add=[P0, GH], zl=11, zo=96, ch=hn); X, Y = 0, 4
    T.raw(1007, XF, k51=GH, k35=0, k10=0); q.put(SOLID, X, Y, .1, .1, (0, 0, 0), gr=HC, zo=91)
    q.glow(X, Y, 170, 170, (.30, .02, .13), zo=92); q.glow(X, Y, 92, 92, (.75, .07, .34), zo=93); q.glow(X, Y, 260, 5, (1, .45, .72), zo=94); q.put(3623, X, Y, 2.1, 2.1, (.55, .03, .24), zo=95); q.put(3623, X, Y + 1.2, 1.9, 1.9, (1, .16, .52), zo=96); q.put(3623, X - 4, Y + 6, .95, .95, (1, .62, .80), zo=97)
    T.at(899, 317.0 * BEAT, k23=22, k7=0, k8=0, k9=0, k35=1, k10=1.6 * BEAT); T.alpha(317.6 * BEAT, GH, 1, .5)
    for b in (318, 319, 320, 321): t = b * BEAT; T.scale(t, GH, HC, 1.22, 1.22, .05, 3); T.scale(t + .055, GH, HC, 1.22, 1.22, .36, 15, div=True)
    # --- pulsos
    for b in range(288, 322):
        t = b * BEAT; o = b % 2; big = b >= 304
        T.pulse(t, c['kick'], (1, .25, .25), 0, .03, .36); T.pulse(t, c['haze'], (.95, 0, 0) if big else (.75, 0, 0), 0, .03, .42); T.pulse(t, c['moon'], (.92, 0, 0), 0, .04, .42); T.pulse(t, ch['ray'], (.62, 0, 0) if o else (.50, 0, 0), 0, .04, .42)
        if o: T.pulse(t, c['clap'], (1, .15, .15), 0, .04, .42)
        for q in range(4 if big else 2): T.pulse(t + q * BEAT / (4 if big else 2), W4[(b + q) % 4], (1, .08, .08), 0, .02, .28)
        T.pulse(t, ch['neon'], (.98, .04, .04), 0, .04, .40); T.pulse(t, ch['miz'], (.80, 0, 0), 0, .05, .42); T.pulse(t, ch['lan'], (.90, .04, .04), 0, .04, .42); T.pulse(t, ch['path'], (.85, .02, .02), 0, .04, .42)
        for q in range(3): T.pulse(t + q * BEAT / 3, pc[(b + q) % 3], (1, .10, .10), .02, .03, .30)
        T.pulse(t, ch['s%d' % o], (1, .5, .5), 0, .03, .30)
def patch(L):
    out = []; LET = {5857, 5869, 5881, 5893, 5905, 5917, 5929}; MIZ = {5941, 5953, 5977, 5965}
    for o in L.objs:
        g = set(groups(o)); c = int(f(o, 21, 1004))
        if ART in g:
            z = o.get('24')
            if c in (265, 266, 267, 269) or (c == 258 and z == '-5'): continue
            col = apply_hsv((1, 0, 0), o['43']) if o.get('43') else None
            if c == 261: o['43'] = hsv_from_red((.004, .011, .042) if 5505 in g else (.009, .025, .092)); o['41'] = '1'
            elif c == 263 and col: h, s, v = rgb2hsv(col); o['43'] = hsv_from_red(hsv2rgb(214, .82, v * .62))
            elif c == 272:
                o['24'] = '-3'; o['25'] = str(int(f(o, 25)) - 100)
                if g & MIZ: h, s, v = rgb2hsv(col); o['43'] = hsv_from_red(hsv2rgb(334, max(.30, s * .92), min(1, v * 1.06)))
            elif c == 257 and col: h, s, v = rgb2hsv(col); o['43'] = hsv_from_red((.62, .84, 1) if v > .45 else (.01, .03, .10))
        out.append(o)
    L.objs = out; K = ((0, .003, .014), (.003, .012, .062), (.007, .036, .175), (.018, .085, .42)); W = ((.012, .052, .25), (.001, .004, .020))
    for o in L.objs:
        if o['1'] == '2903' and o.get('208') != '1' and o.get('209') in ('792', '793', '794', '795'):
            i = int(o['209']) - 792; a, b = W if i == 3 else (K[i], K[i + 1]); o['43'] = hsv_from_red(a); o['44'] = hsv_from_red(b)
    for c in (261, 262): 
        for k, v in zip('123', ('255', '0', '0')): L.chan[c][k] = v
    L.objs = [o for o in L.objs if not (o['1'] == '899' and int(f(o, 23)) in (261, 262))]
