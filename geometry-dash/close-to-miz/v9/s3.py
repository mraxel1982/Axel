"""S3 · 30.5-45.75 s · concierto del robot: muro LED, humo, haces volumetricos, laseres, moviles del publico."""
from parts import *
from cam import cam
ART = 1306
def build(L, T):
    rnd = random.Random(33); t0, t1 = 64 * BEAT, 96 * BEAT; px, cx, cy, z, r = cam(30.5); RX, RY = 115.9, 10
    red = lambda v: (v, 0, 0)
    ch = {k: L.channel(red(v), True, 1, 's3_' + k) for k, v in (('sky', .50), ('b0', .34), ('b1', .34), ('ph', .62), ('ph2', .62), ('las', .8), ('jet', .8), ('core', .55), ('glit', .8))}
    N = L.channel(red(1), False, 1, 's3_n'); VG = L.channel((0, 0, 0), False, 1, 's3_vig')
    P0 = 1307; TR = 1323
    PW = plane(L, T, t0, t1, .985, 's3wall')
    B = Lay(L, (cx, cy), [ART])
    # --- resplandor del escenario
    sky = B.sub(add=P0, zl=-5, zo=-60, ch=ch['sky'])
    sky.glow(RX, 0, 330, 190, dim(BLUE, .85)); sky.glow(RX, 0, 190, 130, dim(AZURE, .70)); sky.glow(-240, -40, 240, 140, dim(DEEP, .9)); sky.glow(0, -96, 420, 60, dim(BLUE, .75))
    # --- muro LED con ecualizador (3 patrones de columna x 9 filas)
    NR = 9; led = {(p, q): L.channel(red(.13), True, 1, f's3_led{p}{q}') for p in range(3) for q in range(NR)}
    wall = B.sub(add=PW, zl=-5, zo=-30); sp = 17.0; x = -360; col = 0
    ROWC = [BLUE, BLUE, AZURE, AZURE, AZURE, CYAN, CYAN, ICE, VIO]
    while x < 450:
        p = (0, 1, 2, 1)[col % 4]
        for q in range(NR):
            y = -62 + q * 17.2
            if abs(x - RX - 6) < 108 and abs(y - RY) < 62: continue
            wall.disc(x, y, 5.6, ROWC[q], ch=led[(p, q)])
        x += sp; col += 1
    for x, p in ((-318, 0), (-232, 1), (-146, 2), (-60, 0), (268, 1), (340, 2), (420, 0)):     # halo del muro
        for q in (1, 4, 7): wall.glow(x, -62 + q * 17.2, 74, 46, dim(ROWC[q], .42), ch=led[(p, q)])
    # --- humo entre muro y robot
    smoke(B.sub(add=P0, zl=-5, zo=-20, ch=ch['sky']), rnd, -360, 380, -84, 34, AZURE, 8, k=.62)
    # --- cabezas moviles: un haz que se abre en cada foco de la viga
    lamps = [(-402.1 + 74 * i, 90) for i in range(24)]
    back = B.sub(add=TR, zl=-5, zo=-12); front = B.sub(add=TR, zl=-1, zo=-30)
    ang = {}
    for i, (x, y) in enumerate(lamps):
        g = L.group(f's3h{i}'); c = L.group(f's3hc{i}'); k = ch['b%d' % (i % 2)]; colr = [AZURE, BLUE, ICE, BLUE][i % 4]
        a = -90 + (16 if i % 2 else -16); ang[i] = a
        la = (front if i % 3 == 0 else back); cone(la, x, y, a, 300, 17, 4.2, colr, k=1.15 if i % 3 else .8, ch=k, gr=g)
        back.glow(x, y, 26, 20, dim(ICE, .9), ch=k); front.glow(x, y, 7, 7, dim(ICE, 1), ch=k)
        back.put(SOLID, x, y, .1, .1, (0, 0, 0), ch=k, gr=c)
        for h in range(16):
            t = t0 + h * 2 * BEAT; sx = x - (t - t0) * 387.42 * .16
            if not -430 < sx < 400: continue
            tgt = -90 + [18, -30, 34, -12, -34, 26, 8, -22][(h + i * 3) % 8] * (1 if i % 2 else -1)
            T.rot(t, g, c, -(tgt - ang[i]), 2 * BEAT * .96, 15); ang[i] = tgt
    # --- abanicos de laser (segunda mitad)
    for n, (x, a0) in enumerate(((-300, 24), (330, 156))):
        g = L.group(f's3las{n}'); c = L.group(f's3lasc{n}'); la = B.sub(add=P0, zl=-5, zo=-8, ch=ch['las'])
        for i in range(7): laser(la, x, -92, a0 + (i - 3) * 8.5, 520, [CYAN, AZURE, ICE][i % 3], k=.62, w=1.5, gr=g)
        la.put(SOLID, x, -92, .1, .1, (0, 0, 0), gr=c); T.raw(1007, L.x(t0) - 30, k51=g, k35=0, k10=0)
        for b in range(80, 96):
            if b % 2 == n: T.alpha(b * BEAT, g, 1, 0); T.alpha(b * BEAT + .03, g, .10, .40)
        T.rot(80 * BEAT, g, c, -26 if n == 0 else 26, 4 * BEAT, 13); T.rot(84 * BEAT, g, c, 40 if n == 0 else -40, 4 * BEAT, 13); T.rot(88 * BEAT, g, c, -40 if n == 0 else 40, 4 * BEAT, 13); T.rot(92 * BEAT, g, c, 26 if n == 0 else -26, 4 * BEAT, 13)
    # --- chorros de humo en los golpes grandes
    for n, x in enumerate((-250, -120, 262, 330)):
        g = L.group(f's3jet{n}'); la = B.sub(add=[P0, g], zl=-1, zo=-25, ch=ch['jet'])
        for i in range(7):
            u = i / 6; la.glow(x + rnd.uniform(-4, 4) * u * 3, -112 + u * 175, 13 + 24 * u, 34 + 12 * u, dim(ICE, .62 - .34 * u))
        T.raw(1007, L.x(t0) - 30, k51=g, k35=0, k10=0); T.raw(901, L.x(t0) - 28, k51=g, k28=0, k29=-150, k10=0)
        for b in (64, 72, 80, 88, 94):
            t = b * BEAT + (.0 if n in (0, 3) else .0)
            T.alpha(t, g, 1, 0); T.move(t, g, 0, 150, .22, 3, 2.5); T.alpha(t + .22, g, 0, 1.0); T.move(t + 1.3, g, 0, -150, 0)
    # --- moviles encendidos entre el publico (se mueven con la gente)
    far = B.sub(zl=-1, zo=-20); near = B.sub(zl=1, zo=-40)
    x = -350
    while x < 350 + 5906 * .40:
        c = rnd.choice([ICE, ICE, AZURE, CYAN]); g = rnd.choice([1807, 1808, 1809]); y = -92 + rnd.uniform(-12, 14); k = ch['ph'] if rnd.random() < .5 else ch['ph2']
        far.sub(add=[1806, g]).disc(x, y, 2.1, dim(c, .95), ch=k); far.sub(add=[1806, g]).glow(x, y, 11, 11, dim(c, .55), ch=k)
        x += rnd.uniform(26, 62)
    x = -350
    while x < 350 + 5906 * .62:
        c = rnd.choice([ICE, AZURE, CYAN, PINK]); g = rnd.choice([1811, 1812, 1813]); y = -118 + rnd.uniform(-14, 16); r = rnd.uniform(4.5, 8); k = ch['ph'] if rnd.random() < .5 else ch['ph2']
        near.sub(add=[1810, g]).disc(x, y, r, dim(c, .55), ch=k); near.sub(add=[1810, g]).glow(x, y, r * 2.6, r * 2.6, dim(c, .38), ch=k)
        x += rnd.uniform(60, 130)
    # --- purpurina que cae desde el segundo golpe
    G = L.group('s3glit'); T.raw(1007, L.x(t0) - 30, k51=G, k35=0, k10=0); T.alpha(80 * BEAT, G, 1, .2); fall = []
    for q in range(2):
        g = L.group(f's3g{q}'); fall.append(g); la = B.sub(add=[P0, G, g], zl=1, zo=-50, ch=ch['glit'], by=cy + 400 * q)
        for i in range(34):
            x, y = rnd.uniform(-340, 340), rnd.uniform(-200, 200); s = rnd.uniform(1.2, 3.2)
            la.rect(x, y, s * 1.8, s, dim(rnd.choice([ICE, AZURE, CYAN, BLUE]), rnd.uniform(.4, 1)), rot=rnd.uniform(0, 180), hd=i % 2 == 0)
    loopfall(T, fall, 80 * BEAT, 95.5 * BEAT, 4 * BEAT, -60, -400, (120, 800))
    vignette(B.sub(add=P0, zl=5, zo=90, ch=VG), 720, 410, th=78, bh=84, side=86)
    # --- pulsos
    for b in range(64, 96):
        t = b * BEAT; hot = b >= 80
        T.pulse(t, ch['sky'], (1, .05, .05) if b % 2 else (.85, 0, 0), 0, .03, .42); T.pulse(t, ch['b%d' % (b % 2)], (.95, .05, .05), 0, .04, .40); T.pulse(t + BEAT / 2, ch['b%d' % ((b + 1) % 2)], (.62, 0, 0), 0, .02, .20)
        T.pulse(t, ch['ph'], (1, .4, .4), 0, .02, .30); T.pulse(t + BEAT / 2, ch['ph2'], (1, .4, .4), 0, .02, .30)
        for p in range(3):
            on = (p == 0) or (p == 1 and b % 2) or (p == 2 and b % 2 == 0)
            top = rnd.choice([NR, NR - 1, NR - 2] if on else [4, 5, 6]); tt = t if p < 2 else t + (0 if b % 4 else BEAT / 2)
            for q in range(top): T.pulse(tt, led[(p, q)], (1, .06, .06) if q < NR - 1 else (1, .2, .2), 0, .02 + .012 * (NR - q), .07 + .040 * (NR - q))
    return ch
def patch(L):
    out = []
    for o in L.objs:
        g = groups(o)
        if ART in g:
            c = int(f(o, 21, 1004)); zl = o.get('24')
            if c == 69 and 1314 in g: continue            # rayos planos girando
            if c in (71, 80, 78): continue                # haces duros, barras sueltas, vineta vieja
        out.append(o)
    L.objs = out
    for o in L.objs:
        if o['1'] == '2903' and o.get('208') != '1' and o.get('209') in ('118', '119'):
            a, b = (((.001, .002, .008), (.006, .022, .10)) if o['209'] == '118' else ((.006, .022, .10), (.012, .05, .24)))
            o['43'] = hsv_from_red(a); o['44'] = hsv_from_red(b)
