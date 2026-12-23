"""S6 · 76.2-91.4 s · el planeta pequeno de noche: aurora, estrellas, luna, ventanas encendidas."""
from parts import *
from cam import cam
ART = 3329; P0 = 3330; PX, PY, PR = -86.5, -506.2, 392
def build(L, T):
    rnd = random.Random(66); t0, t1 = 160 * BEAT, 192 * BEAT; base = (29674.3, 898.2)
    red = lambda v: (v, 0, 0)
    ch = {k: L.channel(red(v), True, 1, 's6_' + k) for k, v in (('atm', .55), ('s0', .7), ('s1', .7), ('s2', .7), ('au0', .5), ('au1', .5), ('bal', .55), ('neb', .5), ('cld', .55))}
    N = L.channel(red(1), False, 1, 's6_n'); VG = L.channel((0, 0, 0), False, 1, 's6_vig')
    PS = plane(L, T, t0, t1, .992, 's6star'); PA = plane(L, T, t0, t1, .985, 's6aur'); PC = plane(L, T, t0, t1, .955, 's6cld'); PF = plane(L, T, t0, t1, .42, 's6fg')
    B = Lay(L, base, [ART])
    # --- via lactea y estrellas
    nb = B.sub(add=PS, zl=-5, zo=-90, ch=ch['neb'])
    for i in range(13):
        u = i / 12; x, y = -520 + 1080 * u, 250 - 330 * u + 60 * math.sin(u * 7); nb.glow(x, y, rnd.uniform(110, 170), rnd.uniform(46, 80), dim(rnd.choice([VIO, BLUE, BLUE, DEEP]), .52), rot=17)
        nb.glow(x + rnd.uniform(-20, 20), y + rnd.uniform(-10, 10), 70, 20, dim(AZURE, .34), rot=17)
    stars(B.sub(add=PS, zl=-5, zo=-85), rnd, 190, 1360, 800, [ch['s0'], ch['s1'], ch['s2']], dy=60)
    # --- atmosfera del planeta: halo que late
    at = B.sub(add=[3334, 3331], zl=-5, zo=-40, ch=ch['atm']); n = 52
    for i in range(n):
        a = 360 / n * i; r = math.radians(a); w = 2 * math.pi * PR / n * 1.5
        v = rnd.uniform(.60, 1.25)                                                          # rayos suaves, cada uno con su fuerza
        for q, h, m, c, k in ((8, 62, 1.05, AZURE, .85), (26, 150, 1.10, BLUE, .66)): at.glow(PX + math.sin(r) * (PR + q), PY + math.cos(r) * (PR + q), w * m, h * (.55 + .45 * v), dim(c, k * v), rot=a)
    at.glow(PX, PY + PR, 420, 90, dim(BLUE, .8)); at.glow(PX + 60, PY + PR + 4, 230, 30, dim(AZURE, .75))
    # --- aurora: tres cortinas que ondulan
    ga = [L.group(f's6a{i}') for i in range(4)]; G1, G2 = L.group('s6au1'), L.group('s6au2')
    aurora(B.sub(add=[PA, G1], zl=-5, zo=-70), rnd, -420, 430, lambda u: 40 + 46 * u, 105, (CYAN, BLUE), ch['au0'], ga, k=.95, ph=.4)
    aurora(B.sub(add=[PA, G2], zl=-5, zo=-72), rnd, -460, 360, lambda u: 96 - 40 * u, 120, (AZURE, VIO), ch['au1'], ga[::-1], k=.85, ph=2.1, wl=270)
    for g, b in ((G1, 164), (G2, 172)): T.raw(1007, L.x(t0) - 20, k51=g, k35=0, k10=0); T.alpha(b * BEAT, g, .62, 1.2); T.alpha(176 * BEAT, g, 1, .9)
    for i, g in enumerate(ga):
        for h in range(16):
            t = t0 + (h + i * .25) * 2 * BEAT
            if t < t1 - 2 * BEAT: T.move(t, g, 7 if h % 2 else -7, 11 if h % 2 else -11, 2 * BEAT * .98, 13)
    # --- nubes nocturnas con el borde encendido
    x = -420; q = 0
    while x < 420 + 4700 * .045 + 80:
        y = (30, 84, 128, 58)[q % 4] + rnd.uniform(-12, 12); cloud(B.sub(add=PC, zl=-5, zo=-14, ch=N), B.sub(add=PC, zl=-3, zo=-60, ch=ch['cld']), rnd, x, y, rnd.uniform(80, 150), rnd.uniform(10, 17), body=(.010, .032, .115), lit=(AZURE, CYAN)[q % 2], k=1.5, ly=-1 if q % 3 else 1); x += rnd.uniform(120, 190); q += 1
    # --- globos encendidos por dentro
    bl = B.sub(add=[P0, 3717], zl=5, zo=-10, ch=ch['bal']); bl.glow(138.5, 56, 34, 40, dim(AZURE, .95)); bl.glow(138.5, 40, 20, 24, dim(ICE, .8)); bg = B.sub(add=[P0, 3717], zl=1, zo=-60, ch=ch['bal']); bg.glow(138.5, 58, 92, 92, dim(BLUE, .85))
    # --- nubes oscuras de primer plano, muy desenfocadas
    x = -200; q = 0
    while x < 4700 * .58 + 200:
        y = (-178, 182)[q % 2]; d = B.sub(add=PF, zl=5, zo=70, ch=N); w = rnd.uniform(150, 260); d.glow(x, y, w, 44, (.002, .006, .022)); d.glow(x + 60, y, w * .7, 36, (.002, .006, .022)); x += rnd.uniform(240, 380); q += 1
    GV = L.group('s6vig'); T.alpha(189.4 * BEAT, GV, 0, .45); T.alpha(189.4 * BEAT, PF, 0, .3); v = B.sub(add=[P0, GV], zl=5, zo=90, ch=VG); vignette(v, 734, 404, th=60, bh=0, side=90)
    # --- pulsos
    for b in range(160, 192):
        t = b * BEAT; hot = b >= 176
        T.pulse(t, ch['atm'], (1, .10, .10) if b % 2 else (.8, 0, 0), 0, .03, .42); T.pulse(t, ch['bal'], (.95, .05, .05), 0, .04, .38); T.pulse(t, ch['s%d' % (b % 3)], (1, .5, .5), 0, .03, .30); T.pulse(t + BEAT / 2, ch['s%d' % ((b + 1) % 3)], (1, .5, .5), 0, .02, .20)
        T.pulse(t, ch['au%d' % (b % 2)], (.95, .02, .02) if hot else (.72, 0, 0), .02, .05, .55); T.pulse(t, ch['cld'], (.75, 0, 0), 0, .03, .4)
    # --- cielo: hora azul -> noche cerrada
    for t, k in ((80.0, .72), (82.86, .50), (85.7, .40)):
        for c, rgb in ((130, (.004, .012, .06)), (131, (.012, .050, .25)), (132, (.030, .125, .56))): T.color(t, c, dim(rgb, k), 2.4)
def patch(L):
    out = []
    for o in L.objs:
        g = set(groups(o)); c = int(f(o, 21, 1004))
        if ART in g:
            if c == 126 and 3349 in g and o['1'] == '693': continue        # rayitos del sol: ahora es la luna
            if c == 137 and o.get('24') == '-5': continue                  # nubes de dibujos
            if c == 142 or c == 136: continue
        if o['1'] == '899' and int(f(o, 23)) in (130, 131, 132, 136): continue
        if o['1'] == '899' and int(f(o, 23)) == 141: o['35'] = num(f(o, 35) * .42); o['7'], o['8'], o['9'] = '1', '4', '20'
        if o['1'] == '899' and int(f(o, 23)) == 127: o['7'], o['8'], o['9'] = '196', '230', '255'
        if o['1'] == '1006' and o.get('52') != '1' and int(f(o, 51)) == 127: o['7'], o['8'], o['9'] = '255', '96', '168'
        out.append(o)
    L.objs = out
    for c, rgb in ((130, (.004, .012, .06)), (131, (.012, .050, .25)), (132, (.030, .125, .56)), (127, (.62, .84, 1)), (128, (.10, .22, .55))):
        for k, v in zip('123', rgb): L.chan[c][k] = str(int(round(v * 255)))
    L.chan[129]['7'] = '0.62'
