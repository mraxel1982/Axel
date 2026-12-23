"""Recuerdos · 125.75-137.2 s · cada compas vuelve una escena, ya con los fondos nuevos: avenida, concierto, club, Saturno y tunel."""
from parts import *
from s5 import wave
from cam import cam
V3 = 468.0
def avenue(L, T):
    rnd = random.Random(121); ART, P0 = 5122, 5123; base = (46556.0, 644.8); t0, t1 = 264 * BEAT, 268 * BEAT; D = V3 * 4 * BEAT; c = {k: L.names['s2_' + k] for k in ('sky', 'w0', 'w1', 'w2', 'w3', 'kick', 'clap', 'hat', 'car', 'n', 'vig', 'kick_n', 'clap_n')}
    W4 = [c['w0'], c['w1'], c['w2'], c['w3']]; P1, P2, P3 = plane(L, T, t0, t1, .97, 'r1a', 1), plane(L, T, t0, t1, .93, 'r1b', 1), plane(L, T, t0, t1, .86, 'r1c', 1); B = Lay(L, base, [ART]); WC = [ICE, ICE, AZURE, CYAN, BLUE, AZURE]; gy = -58
    sky = B.sub(add=P0, zl=-5, zo=-60, ch=c['sky']); sky.glow(0, -20, 470, 150, dim(BLUE, .66)); sky.glow(94, 40, 210, 170, dim(AZURE, .50)); sky.glow(-220, -30, 250, 100, dim(VIO, .38))
    p1 = B.sub(add=P1, zl=-5, zo=-40, ch=c['n']); w1 = B.sub(add=P1, zl=-3, zo=-60); x = -350
    while x < 350 + D * .03:
        w = rnd.uniform(28, 56); h = rnd.choice([50, 70, 95, 120, 140]); soft_box(p1, x, gy - 4, gy + h, w, (.014, .040, .135), e=3.5, zo=-40 + h % 5); windows(w1, rnd, x, gy + 8, gy + h - 4, w, W4, 6.8, 7.6, 2.2, WC, p=.36, hd=.4); x += w * rnd.uniform(.75, 1.0)
    p2 = B.sub(add=P2, zl=-3, zo=10, ch=c['n']); w2 = B.sub(add=P2, zl=-1, zo=-20); x = -360
    while x < 360 + D * .07:
        w = rnd.uniform(46, 90); h = rnd.choice([44, 62, 80, 98]); soft_box(p2, x, gy - 20, gy + h, w, (.006, .016, .058), e=4.5, zo=10 + h % 5); windows(w2, rnd, x, gy + 18, gy + h - 6, w, W4, 10.5, 11, 3.0, WC, p=.34, shape='disc', hd=.3)
        if rnd.random() < .6: sign(w2, rnd, x, gy + h * .55, 7, rnd.uniform(26, 40), rnd.choice([PINK, CYAN, AZURE]), c['clap'])
        x += w * rnd.uniform(1.0, 1.6)
    road = B.sub(add=P0, zl=-3, zo=40, ch=c['n']); road.rect(0, gy - 70, 760, 140, (.003, .008, .028)); road.lin(0, gy + 6, 760, 14, (.003, .008, .028))
    p3 = B.sub(add=P3, zl=-1, zo=0); wet = B.sub(add=P3, zl=-3, zo=45); x = -380
    while x < 380 + D * .14:
        q = rnd.choice([ICE, ICE, AZURE, CYAN, PINK]); k = c['kick'] if rnd.random() < .6 else c['clap']; r = rnd.uniform(8, 13); bokeh(p3, x, gy + 40 + rnd.uniform(-6, 10), r, q, v=.7, halo=3.2, ch=k); reflect(wet, rnd, x, gy - 2, r * .62, dim(mix(AZURE, ICE, .35) if q == ICE else q, .9), .75, 78, n=3, ch=c['kick_n'] if k == c['kick'] else c['clap_n']); x += rnd.uniform(50, 84)
    for i in range(54):
        x = rnd.uniform(-380, 380 + D * .14); r = rnd.uniform(2.4, 6.2); q = rnd.choice([ICE, AZURE, BLUE, CYAN, PINK]); k = rnd.choice(W4 + [c['hat']]); p3.disc(x, rnd.gauss(gy + 13, 6), r, dim(q, rnd.uniform(.4, .9)), ch=k)
        if i % 2: wet.glow(x, gy - rnd.uniform(18, 40), r * .9, rnd.uniform(17, 34), dim(mix(AZURE, ICE, .35) if q == ICE else q, .54), ch=c['kick_n'] if i % 4 == 1 else c['clap_n'], hd=True)
    vignette(B.sub(add=P0, zl=5, zo=90, ch=c['vig']), 720, 420, th=95, bh=88, side=90)
    for b in range(264, 268):
        t = b * BEAT; T.pulse(t, c['kick'], (1, .30, .30), 0, .03, .34); T.pulse(t, c['kick_n'], (1, .30, .30), 0, .03, .34); T.pulse(t, c['sky'], (1, .05, .05), 0, .03, .42); T.pulse(t + BEAT / 2, c['hat'], (1, .2, .2), 0, .02, .2)
        if b % 2: T.pulse(t, c['clap'], (1, .15, .15), 0, .04, .42); T.pulse(t, c['clap_n'], (1, .15, .15), 0, .04, .42)
        for q in range(4): T.pulse(t + q * BEAT / 4, W4[(b + q) % 4], (1, .1, .1), 0, .02, .26)
def concert(L, T):
    rnd = random.Random(122); ART, P0 = 5195, 5196; base = (47461.5, 559.3); t0, t1 = 268 * BEAT, 272 * BEAT; c = {k: L.names['s3_' + k] for k in ('sky', 'b0', 'b1', 'ph', 'ph2', 'las', 'jet', 'n', 'vig')}; RX, RY = 89, 30; NR = 9
    led = {(p, q): L.names[f's3_led{p}{q}'] for p in range(3) for q in range(NR)}; B = Lay(L, base, [ART]); ROWC = [BLUE, BLUE, AZURE, AZURE, AZURE, CYAN, CYAN, ICE, VIO]
    sky = B.sub(add=P0, zl=-5, zo=-60, ch=c['sky']); sky.glow(RX, RY, 330, 200, dim(BLUE, .85)); sky.glow(RX, RY, 190, 130, dim(AZURE, .70)); sky.glow(-240, -40, 240, 150, dim(DEEP, .9)); sky.glow(0, -96, 420, 60, dim(BLUE, .75))
    wall = B.sub(add=P0, zl=-5, zo=-30); x = -352; col = 0
    while x < 360:
        p = (0, 1, 2, 1)[col % 4]
        for q in range(NR):
            y = -62 + q * 21
            if abs(x - RX) < 104 and abs(y - RY) < 58: continue
            wall.disc(x, y, 6.6, ROWC[q], ch=led[(p, q)])
        x += 20.4; col += 1
    for x, p in ((-318, 0), (-200, 1), (-90, 2), (250, 1), (330, 0)):
        for q in (1, 4, 7): wall.glow(x, -62 + q * 21, 80, 52, dim(ROWC[q], .42), ch=led[(p, q)])
    back = B.sub(add=P0, zl=-5, zo=-12); front = B.sub(add=P0, zl=-1, zo=-30)
    for i in range(9):
        g, ce = L.group(f'r2h{i}'), L.group(f'r2hc{i}'); x, y = -300 + 75 * i, 178; k = c['b%d' % (i % 2)]; a = -90 + (20 if i % 2 else -20); la = front if i % 3 == 0 else back
        cone(la, x, y, a, 330, 17, 4.4, [AZURE, BLUE, ICE, BLUE][i % 4], k=1.1 if i % 3 else .8, ch=k, gr=g); back.glow(x, y, 30, 24, dim(ICE, .9), ch=k); front.glow(x, y, 8, 8, dim(ICE, .9), ch=k)
        ux, uy = math.cos(math.radians(a)), math.sin(math.radians(a)); hd = la.sub(zo=la.zo + 1, ch=c['n']); hd.rect(x - ux * 7.5, y - uy * 7.5, 15, 15.5, (.010, .022, .062), rot=-a, gr=g); hd.disc(x, y, 3.7, (.66, .78, 1), ry=9.6, rot=-a, gr=g)      # cabeza movil: gira con su haz
        back.put(SOLID, x, y, .1, .1, (0, 0, 0), ch=k, gr=ce); s = 1 if i % 2 else -1
        for h, d in enumerate((-38, 44, -40, 34)): T.rot(t0 + h * BEAT, g, ce, -d * s * -1, BEAT * .95, 15)
    tr = B.sub(add=P0, zl=-5, zo=-20, ch=c['n']); TC = (.014, .030, .082)                       # viga de luces
    for y in (193, 209): tr.rect(0, y, 760, 2.6, TC)
    for i in range(19): tr.line(-342 + 38 * i, 193, -342 + 38 * (i + .5), 209, 1.7, TC); tr.line(-342 + 38 * (i + .5), 209, -342 + 38 * (i + 1), 193, 1.7, TC)
    for n, (x, a0) in enumerate(((-300, 24), (330, 156))):
        g = L.group(f'r2l{n}'); la = B.sub(add=[P0, g], zl=-5, zo=-8, ch=c['las'])
        for i in range(7): laser(la, x, -96, a0 + (i - 3) * 8.5, 520, [CYAN, AZURE, ICE][i % 3], k=.62, w=1.5)
        T.raw(1007, L.x(t0) - 30, k51=g, k35=0, k10=0)
        for b in range(268, 272):
            if b % 2 == n: T.alpha(b * BEAT, g, 1, 0); T.alpha(b * BEAT + .03, g, .08, .40)
    for n, x in enumerate((-250, -150, 280)):
        g = L.group(f'r2j{n}'); la = B.sub(add=[P0, g], zl=-1, zo=-25, ch=c['jet'])
        for i in range(7): u = i / 6; la.glow(x + rnd.uniform(-8, 8) * u, -118 + u * 175, 13 + 24 * u, 34 + 12 * u, dim(ICE, .60 - .34 * u))
        T.raw(1007, L.x(t0) - 30, k51=g, k35=0, k10=0); T.raw(901, L.x(t0) - 28, k51=g, k28=0, k29=-150, k10=0)
        for b in (268, 270): t = b * BEAT; T.alpha(t, g, 1, 0); T.move(t, g, 0, 150, .2, 3, 2.5); T.alpha(t + .2, g, 0, .6); T.move(t + .85, g, 0, -150, 0)
    x = -350; q = B.sub(add=5248, zl=1, zo=-45)
    while x < 350 + V3 * 4 * BEAT * .45: k = rnd.choice(['ph', 'ph2']); r = rnd.uniform(2.4, 6); cc = rnd.choice([ICE, AZURE, CYAN, PINK]); y = -96 + rnd.uniform(-16, 24); q.disc(x, y, r, dim(cc, .7), ch=c[k]); q.glow(x, y, r * 3, r * 3, dim(cc, .42), ch=c[k]); x += rnd.uniform(34, 76)
    vignette(B.sub(add=P0, zl=5, zo=90, ch=c['vig']), 740, 430, th=95, bh=90, side=96)
    for b in range(268, 272):
        t = b * BEAT; T.pulse(t, c['sky'], (1, .05, .05), 0, .03, .42); T.pulse(t, c['b%d' % (b % 2)], (.95, .05, .05), 0, .04, .40); T.pulse(t + BEAT / 2, c['b%d' % ((b + 1) % 2)], (.7, 0, 0), 0, .02, .20); T.pulse(t, c['ph'], (1, .4, .4), 0, .02, .30); T.pulse(t + BEAT / 2, c['ph2'], (1, .4, .4), 0, .02, .30)
        for p in range(3):
            for q in range(rnd.choice([9, 8, 7] if p != 1 + b % 2 else [5, 6])): T.pulse(t, led[(p, q)], (1, .06, .06) if q < 8 else (1, .2, .2), 0, .02 + .012 * (NR - q), .07 + .04 * (NR - q))
def club(L, T):
    rnd = random.Random(123); ART, P0 = 5254, 5255; base = (48350.7, 509.9); t0, t1 = 272 * BEAT, 276 * BEAT; BX, BY, HZ = 89, 44, 6; c = {k: L.names['s4_' + k] for k in ('sky', 'ball', 'ray', 'fog', 'bok', 'n', 'vig')}
    ar = [L.names[f's4_ar{i}'] for i in range(4)]; co = [L.names[f's4_co{i}'] for i in range(4)]; B = Lay(L, base, [ART]); PC, PP = plane(L, T, t0, t1, .70, 'r3c', 1), plane(L, T, t0, t1, .90, 'r3p', 1)
    sky = B.sub(add=P0, zl=-5, zo=-60, ch=c['sky']); sky.glow(BX, HZ + 40, 330, 150, dim(BLUE, .72)); sky.glow(BX, HZ, 430, 34, dim(AZURE, .85)); sky.glow(BX, HZ + 10, 230, 90, dim(AZURE, .45)); sky.glow(-240, HZ + 20, 220, 120, dim(DEEP, .9))
    for i, R in enumerate((120, 160, 206, 260)):
        cc = (AZURE, BLUE, AZURE, VIO)[i]; la = B.sub(add=P0, zl=-5, zo=-40 - i, ch=ar[i]); ring(la, BX, HZ, R, cc, parts=(0, 1)); ring(la, BX, HZ, R * .965, dim(mix(cc, (1, 1, 1), .5), .55), parts=(0, 1)); ring(la, BX, HZ - 1, R, dim(cc, .34), ry=R * .62, parts=(2, 3))
        for s in (-1, 1): la.glow(BX + s * R, HZ - 6, 9, 60, dim(cc, .55))
    g, ce = L.group('r3ray'), L.group('r3rayc'); ra = B.sub(add=P0, zl=-5, zo=-20, ch=c['ray']); ra.put(SOLID, BX, BY, .1, .1, (0, 0, 0), gr=ce)
    for i in range(12): cone(ra, BX, BY, i * 30 + (7 if i % 2 else -5), 380 if i % 2 else 300, 15 if i % 2 else 9, 3.4, (AZURE, ICE, BLUE, CYAN)[i % 4], k=1.15, n=3 if i % 2 else 1, gr=g)
    T.rot(t0, g, ce, 90, t1 - t0, 0); gl = B.sub(add=P0, zl=-5, zo=-15, ch=c['ball']); gl.glow(BX, BY, 150, 150, dim(BLUE, .85)); gl.glow(BX, BY, 96, 96, dim(AZURE, .85)); gl.glow(BX, BY, 330, 7, dim(ICE, .65)); rf = B.sub(add=P0, zl=-3, zo=-20, ch=c['ball']); rf.glow(BX, -80, 40, 92, dim(AZURE, .6)); rf.glow(BX, -72, 15, 86, dim(ICE, .5))
    x = -420; i = 0
    while x < 420 + V3 * 4 * BEAT * .30:
        k = co[i % 4]; cc = (AZURE, CYAN, BLUE, ICE)[i % 4]; q = B.sub(add=PC, zl=-5, zo=-12, ch=k); q.glow(x, 150, 34, 190, dim(cc, .95)); q.glow(x, 158, 13, 176, dim(mix(cc, (1, 1, 1), .5), .85)); q2 = B.sub(add=PC, zl=-3, zo=-15, ch=k); q2.glow(x, -34, 58, 13, cc); q2.glow(x, -34, 30, 7, dim(ICE, .9)); q2.glow(x, -74, 22, 46, dim(cc, .55)); x += 104; i += 1
    pg = [L.group(f'r3p{i}') for i in range(3)]; x = -350
    while x < 350 + V3 * 4 * BEAT * .10: i = rnd.randrange(3); person(B.sub(add=[PP, pg[i]], zl=-5, zo=0 + i, ch=c['n']), rnd, x, HZ - 14, rnd.uniform(17, 24), (.004, .010, .040)); x += rnd.uniform(8, 15)
    for b in range(272, 276):
        for i in range(3): t = (b + i * .08) * BEAT; k = 1 if (b + i) % 2 else .6; T.move(t, pg[i], 0, 3.4 * k, .14, 3, 2); T.move(t + .15, pg[i], 0, -3.4 * k, .16, 2, 2)
    vignette(B.sub(add=P0, zl=5, zo=90, ch=c['vig']), 730, 420, th=85, bh=85, side=90)
    for b in range(272, 276):
        t = b * BEAT; T.pulse(t, c['sky'], (.95, .05, .05), 0, .03, .42); T.pulse(t, c['ball'], (1, .1, .1), 0, .03, .4); T.pulse(t, c['ray'], (.8, .03, .03), 0, .03, .4)
        for i in range(4): T.pulse(t + i * .055, ar[i], (1, .12, .12), 0, .03, .36)
        for q in range(2): T.pulse(t + q * BEAT / 2, co[(b * 2 + q) % 4], (1, .06, .06), 0, .05, .3)
def saturn(L, T):
    rnd = random.Random(124); ART, P0, SAT = 5341, 5342, 5349; base = (49239.9, 527.2); t0, t1 = 276 * BEAT, 280 * BEAT; LX, LY = 51, 35; c = {k: L.names['s7_' + k] for k in ('sun', 'ray', 'neb', 's0', 's1', 'fog', 'dust', 'glint', 'vig')}; B = Lay(L, base, [ART])
    nb = B.sub(add=P0, zl=-5, zo=-90, ch=c['neb'])
    for i in range(16): u = rnd.random(); nb.glow(-360 + 720 * u, 100 * math.sin(u * 5 + 1) + rnd.uniform(-60, 60), rnd.uniform(80, 170), rnd.uniform(40, 90), dim(rnd.choice([VIO, BLUE, BLUE, AZURE, DEEP]), rnd.uniform(.3, .55)), rot=rnd.uniform(-40, 40))
    stars(B.sub(add=P0, zl=-5, zo=-85), rnd, 60, 720, 400, [c['s0'], c['s1']], big=.12); su = B.sub(add=SAT, zl=-5, zo=-45, ch=c['sun'])
    for r, q, k in ((250, BLUE, .8), (150, AZURE, .85), (74, CYAN, .8), (30, ICE, 1)): su.glow(LX, LY, r, r, dim(q, k))
    su.glow(LX, LY, 380, 5.5, dim(ICE, .95)); su.glow(LX, LY, 250, 16, dim(AZURE, .6)); g, ce, g2 = L.group('r4ray'), L.group('r4rayc'), L.group('r4ray2'); ra = B.sub(add=SAT, zl=-5, zo=-48, ch=c['ray']); rf = B.sub(add=SAT, zl=-3, zo=-60, ch=c['ray']); ra.put(SOLID, LX, LY, .1, .1, (0, 0, 0), gr=ce)
    for i in range(13): cone(ra, LX, LY, i * 360 / 13 + rnd.uniform(-9, 9), rnd.uniform(300, 460), rnd.uniform(8, 20), 3.4, (AZURE, ICE, BLUE)[i % 3], k=1.25, n=3 if i % 2 else 1, gr=g)
    for a in (120, 150, 200, 232, 300): cone(rf, LX, LY, a, 430, 22, 3.6, AZURE, k=.6, gr=g2)
    T.rot(t0, g, ce, 34, t1 - t0, 0); T.rot(t0, g2, ce, -20, t1 - t0, 13); gl = B.sub(add=SAT, zl=-3, zo=-35, ch=c['glint']); gl.glow(LX + 24, LY - 4, 46, 30, dim(mix(BLUE, AZURE, .7), .66), rot=-38)
    for y in (-118, 128):
        for q in range(6): B.sub(add=P0, zl=-3, zo=-30, ch=c['fog']).glow(-300 + q * 122, y, 116, 36, dim((BLUE, AZURE, BLUE)[q % 3], .62))
    vignette(B.sub(add=P0, zl=5, zo=90, ch=c['vig']), 760, 440, th=90, bh=90, side=95)
    for b in range(276, 280):
        t = b * BEAT; T.pulse(t, c['sun'], (.95, .03, .03), 0, .05, .4); T.pulse(t, c['ray'], (.62, 0, 0), 0, .05, .4); T.pulse(t, c['neb'], (.8, 0, 0), 0, .05, .4); T.pulse(t, c['s%d' % (b % 2)], (1, .5, .5), 0, .03, .3); T.pulse(t, c['fog'], (.75, 0, 0), 0, .05, .4); T.pulse(t, c['glint'], (1, .1, .1), 0, .04, .4)
def tunnel(L, T):
    rnd = random.Random(125); ART, P0 = 5362, 5363; CX, CY = 50188.04, 573.31; t0, t1 = 280 * BEAT, 288 * BEAT; c = {k: L.names['s5_' + k] for k in ('core', 'ray', 'dust', 'vig')}; B = Lay(L, (CX, CY), [ART]); tb = L.tun
    co = B.sub(add=P0, zl=-3, zo=-40, ch=c['core']); co.glow(0, 0, 210, 210, dim(BLUE, .75)); co.glow(0, 0, 110, 110, dim(AZURE, .55)); co.glow(0, 0, 360, 6, dim(ICE, .9)); co.glow(0, 0, 40, 40, dim(ICE, .6)); g, ce = L.group('r5ray'), L.group('r5rayc'); ra = B.sub(add=P0, zl=-3, zo=-30, ch=c['ray']); ra.put(SOLID, 0, 0, .1, .1, (0, 0, 0), gr=ce)
    for i in range(14): cone(ra, 0, 0, i * 360 / 14 + rnd.uniform(-6, 6), rnd.uniform(300, 430), rnd.uniform(9, 20), 3.6, (AZURE, BLUE, ICE, BLUE, CYAN)[i % 5], k=1.0, n=3 if i % 2 else 1, gr=g)
    T.rot(t0, g, ce, -260, t1 - t0, 0)
    for n in range(3):
        gd = L.group(f'r5d{n}'); q = B.sub(add=[P0, gd], zl=-1, zo=-40, ch=c['dust']); per = 2 * BEAT; t = t0 + n * BEAT * 2 / 3; T.raw(1007, L.x(t0) - 20, k51=gd, k35=0, k10=0)
        for i in range(14): a = rnd.uniform(0, 6.28); d = rnd.uniform(70, 210); r = 1.4 + d * .017; q.disc(math.cos(a) * d, math.sin(a) * d, r, dim(rnd.choice([ICE, AZURE, CYAN]), .55)); q.glow(math.cos(a) * d, math.sin(a) * d, r * 2.6, r * 2.6, dim(AZURE, .5))
        while t < t1 - per * .9: T.scale(t, gd, ce, 2.6, 2.6, per * .97, 2, 1.8); T.alpha(t, gd, 1, .2); T.alpha(t + per * .7, gd, 0, per * .25); T.scale(t + per * .985, gd, ce, 2.6, 2.6, 0, div=True); t += per
    vignette(Lay(L, (50129.1, 569.5), [ART]).sub(add=P0, zl=5, zo=90, ch=c['vig']), 860, 500, th=110, bh=110, side=120)
    for b, rgb in ((280, (.50, 0, .05)), (284, (.50, .05, 0))):
        for k in tb: T.color(b * BEAT - .02, k, rgb, .05)
    for b in range(280, 288):
        t = b * BEAT; T.pulse(t, c['core'], (1, .15, .15), 0, .03, .4); T.pulse(t, c['ray'], (.74, 0, 0) if b % 2 else (.6, 0, 0), 0, .03, .38)
        for r in range(2):
            wave(T, tb, t + r * BEAT / 2, (1, .10, .10) if (b % 2 or r) else (1, .04, .04), True, r)
def build(L, T):
    for fn in (avenue, concert, club, saturn, tunnel): fn(L, T)
def patch(L):
    out = []; CX, CY = 50188.04, 573.31; NB = 9; VIG = {203, 253}; red = lambda o: rgb2hsv(apply_hsv((1, 0, 0), o['43']))
    for o in L.objs:
        g = set(groups(o)); c = int(f(o, 21, 1004)); i = o['1']
        if 5122 in g:
            if c in (202, 203, 200) : continue
            if c in (193, 201) and o['24'] == '-5': o['24'] = '-3'; o['25'] = str(int(f(o, 25)) - 40)
        if 5195 in g and c in (207, 209): continue
        if 5254 in g and (c in (226, 227) or g & set(range(5270, 5278))): continue
        if 5341 in g and c in (237, 243, 236): continue
        if 5362 in g:
            if c in (253, 252): continue
            if c in (244, 245, 246) and o['24'] == '-5':
                d = max(8, math.hypot(f(o, 2) - CX, f(o, 3) - CY)); k = int(max(0, min(NB - 1, math.log(d / 16) / math.log(1.55)))); h, s, v = red(o); hot = v > .55
                o['43'] = hsv_from_red(hsv2rgb(h + (214 - h) * .6 if hot else h, max(.60, min(1, s * 1.25)) if hot else s, v * (.95 if hot else .85))); o['21'] = str(L.tun[k])
        t = int(f(o, 51))
        if i == '1006' and o.get('52') != '1' and t in (202, 207, 244, 245, 246): continue
        if i == '1006' and o.get('52') != '1' and t in (221, 222, 223, 224): o['7'], o['8'], o['9'] = '255', '96', '96'
        if i == '899' and int(f(o, 23)) in (244, 245, 246, 202, 207): continue
        out.append(o)
    L.objs = out
    for c in (221, 222, 223, 224): L.chan[c]['1'] = '62'
    SKY = {'740': ((.001, .003, .012), (.012, .045, .19)), '741': ((.012, .045, .19), (.01, .05, .22)), '748': ((.001, .002, .008), (.006, .022, .10)), '749': ((.006, .022, .10), (.012, .05, .24)),
           '758': ((.001, .003, .012), (.008, .030, .14)), '759': ((.004, .014, .062), (0, .002, .008)), '772': ((.001, .003, .012), (.008, .026, .125)), '773': ((.008, .026, .125), (.002, .006, .028))}
    for o in L.objs:
        if o['1'] == '2903' and o.get('208') != '1' and o.get('209') in SKY:
            a, b = SKY[o['209']]; o['43'] = hsv_from_red(a); o['44'] = hsv_from_red(b)
