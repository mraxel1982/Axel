"""S2 · 15.25-30.5 s · avenida mojada de noche."""
from parts import *
from cam import cam
ART = 794
def build(L, T):
    rnd = random.Random(20); t0, t1 = 32 * BEAT, 64 * BEAT
    px, cx, cy, z, r = cam(15.25); D = 5906
    red = lambda v: (v, 0, 0)
    ch = {k: L.channel(red(v), True, op, 's2_' + k) for k, v, op in (
        ('sky', .60, 1), ('w0', .62, 1), ('w1', .62, 1), ('w2', .62, 1), ('w3', .62, 1), ('kick', .62, 1), ('clap', .55, 1), ('hat', .55, 1), ('car', .92, 1), ('rain', .8, 1), ('drop', .75, 1), ('beam', .42, 1))}
    kn, cn = L.channel(red(.62), False, 1, 's2_kick_n'), L.channel(red(.55), False, 1, 's2_clap_n')      # reflejos: sin mezcla aditiva para poder ir DETRAS de las bocinas
    N = L.channel(red(1), False, 1, 's2_n'); VG = L.channel((0, 0, 0), False, 1, 's2_vig'); DK = L.channel(red(1), False, .55, 's2_dk')
    def plane(f, name, gr=None):
        g = L.group(name); T.follow(t0, g, f, f, t1 - t0 + .05); return g
    P0, P1, P2, P3, PF = plane(1, 's2p0'), plane(.97, 's2p1'), plane(.935, 's2p2'), plane(.88, 's2p3'), plane(.30, 's2pf')
    B = Lay(L, (cx, cy), [ART]); W4 = [ch['w0'], ch['w1'], ch['w2'], ch['w3']]
    # --- cielo: resplandor de la ciudad en la niebla
    sky = B.sub(add=P0, zl=-5, zo=-60, ch=ch['sky'])
    sky.glow(0, -34, 470, 150, dim(BLUE, .66)); sky.glow(150, -26, 270, 118, dim(AZURE, .46)); sky.glow(-200, -44, 250, 92, dim(VIO, .40))
    sky.glow(118, 66, 200, 165, dim(BLUE, .50))
    # --- P1: rascacielos lejanos
    p1 = B.sub(add=P1, zl=-5, ch=N, zo=-40); w1 = B.sub(add=P1, zl=-3, zo=-20)
    WC = [ICE, ICE, AZURE, CYAN, BLUE, AZURE]
    x = -350
    while x < 350 + D * .03 + 40:
        w = rnd.uniform(26, 56); h = rnd.choice([40, 60, 85, 105, 125]) + rnd.uniform(-10, 14); y0 = -75
        soft_box(p1, x, y0, y0 + h, w, (.014, .040, .135), e=3.5, zo=-40 + int(h) % 5)
        windows(w1, rnd, x, y0 + 8, y0 + h - 4, w, W4, 6.6, 7.4, 2.2, WC, p=.36, hd=.4)
        if h > 112: w1.disc(x, y0 + h + 9, 1.7, dim(PINK, .9), ch=ch['kick'])
        x += w * rnd.uniform(.72, 1.0)
    # niebla luminosa entre planos
    fog1 = B.sub(add=P0, zl=-3, zo=-10, ch=ch['sky'])
    for q in range(5): fog1.glow(-280 + q * 140, -62 + rnd.uniform(-6, 10), 120, 46, dim(rnd.choice([BLUE, AZURE, BLUE]), .50))
    # --- P2: torres medias
    p2 = B.sub(add=P2, zl=-3, ch=N, zo=10); w2 = B.sub(add=P2, zl=-1, zo=-20)
    x = -360
    while x < 360 + D * .065 + 40:
        w = rnd.uniform(46, 92); h = rnd.choice([48, 66, 84, 104]) + rnd.uniform(-8, 8); y0 = -95
        soft_box(p2, x, y0, y0 + h, w, (.006, .016, .058), e=4.5, zo=10 + int(h) % 5)
        windows(w2, rnd, x, y0 + 28, y0 + h - 6, w, W4, 10.5, 11.0, 3.0, WC, p=.34, shape='disc', hd=.3)
        if rnd.random() < .55: sign(w2, rnd, x + rnd.uniform(-.3, .3) * w, y0 + h * .62, 7, rnd.uniform(26, 44), rnd.choice([PINK, CYAN, AZURE, VIO]), ch['clap'])
        x += w * rnd.uniform(.95, 1.6)
    fog2 = B.sub(add=P0, zl=-1, zo=-10, ch=ch['sky'])
    for q in range(4): fog2.glow(-240 + q * 160, -78, 130, 36, dim(rnd.choice([BLUE, AZURE]), .52))
    # --- P3: calle, faroles, trafico y reflejos en el suelo mojado
    p3 = B.sub(add=P3, zl=-1, zo=0); gy = -72
    road = B.sub(add=P0, zl=-3, zo=40, ch=N); road.rect(0, gy - 70, 760, 140, (.003, .008, .028)); road.lin(0, gy + 6, 760, 14, (.003, .008, .028))
    wet = B.sub(add=P3, zl=-3, zo=45)
    x = -380
    while x < 380 + D * .12:
        c = rnd.choice([ICE, ICE, AZURE, CYAN, AZURE, PINK]); k = ch['kick'] if rnd.random() < .62 else ch['clap']
        y = -30 + rnd.uniform(-6, 10); r = rnd.uniform(8, 13)
        bokeh(p3, x, y, r, c, v=.70, halo=3.4, ch=k); reflect(wet, rnd, x, gy - 2, r * .62, dim(mix(AZURE, ICE, .35) if c == ICE else c, .9), .75, 84, n=4, ch=kn if k == ch['kick'] else cn)
        x += rnd.uniform(46, 80)
    for i in range(130):
        x = rnd.uniform(-380, 380 + D * .12); y = rnd.gauss(-58, 7); r = rnd.uniform(2.4, 6.4)
        c = rnd.choice([ICE, AZURE, BLUE, CYAN, BLUE, PINK]); k = rnd.choice(W4 + [ch['hat']])
        p3.disc(x, y, r, dim(c, rnd.uniform(.4, .9)), ch=k, hd=i % 3 == 0)
        if i % 2 == 0: wet.glow(x, gy - rnd.uniform(18, 46), r * .9, rnd.uniform(18, 36), dim(mix(AZURE, ICE, .35) if c == ICE else c, .56), ch=kn if i % 4 else cn, hd=i % 4 == 0)
    # --- coches que cruzan, uno por compas
    cars = []
    for n, (s, y, d, c) in enumerate(((.95, -70, 1, ICE), (.80, -62, -1, ICE), (1.1, -78, 1, CYAN))):
        g = L.group(f's2car{n}'); cars.append((g, d))
        car(B.sub(add=[P0, g], zl=-3, zo=50 + 10 * n, ch=N), B.sub(add=[P0, g], zl=1, zo=-30, ch=ch['car']), -470 * d, y, s, d, ch['car'], col=c)
    for bar in range(8):
        n = bar % 3; g, d = cars[n]; t = (32 + bar * 4) * BEAT
        T.move(t, g, 940 * d, 0, 4 * BEAT * 1.15, 0)
        T.move(t + 4 * BEAT * 1.4, g, -940 * d, 0, 0)
    # --- farolas de primer plano: pasan con destello al empezar cada dos compases
    pd = B.sub(add=PF, zl=1, zo=-45, ch=N); pl = B.sub(add=PF, zl=1, zo=-46, ch=ch['car'])
    for bar in (1, 3, 5, 7):
        X = (32 + bar * 4) * BEAT; adv = (X - t0) * 387.42 * .70
        lamp_post(pd, pl, adv - 40, 118, 330, ch['car'], c=ICE if bar % 4 == 1 else CYAN, w=10, k=.8)
    # --- nubes bajas iluminadas y reflectores
    cd = B.sub(add=P0, zl=-5, zo=-58, ch=N); cl = B.sub(add=P0, zl=-5, zo=-59, ch=ch['sky'])
    for q in range(7): cloud(None, cl, rnd, -300 + q * 100 + rnd.uniform(-20, 20), 92 + rnd.uniform(-34, 52), rnd.uniform(110, 190), rnd.uniform(16, 26), k=.9, ly=-1)
    for n, (x, c, a0, a1) in enumerate(((-215, AZURE, 62, 108), (-70, BLUE, 118, 74), (250, AZURE, 124, 84))):
        g = L.group(f's2b{n}'); ctr = L.group(f's2bc{n}')
        q = B.sub(add=P0, zl=-5, zo=-50, ch=ch['beam']); search(q, x, -60, g, c, 330, 62, a0, ch['beam'], 1.0, src=False)
        q.put(SOLID, x, -60, .1, .1, (0, 0, 0), gr=ctr)
        for h in range(8): T.rot(t0 + h * 4 * BEAT, g, ctr, (a0 - a1) if h % 2 == 0 else (a1 - a0), 4 * BEAT * .98, 13)
    # --- vineta de cine
    vg = B.sub(add=P0, zl=5, zo=90, ch=VG); vignette(vg, 690, 390, th=80, bh=74, side=76)
    # --- cristal con lluvia: entra en el golpe de 22.9 s
    GR = L.group('s2rain'); T.alpha(.1, GR, 0); T.alpha(47.5 * BEAT, GR, 1, .25)
    dk = B.sub(add=[P0, GR], zl=5, zo=20, ch=DK); dl = B.sub(add=[P0, GR], zl=7, zo=0, ch=ch['drop'])
    droplets(dk, dl, rnd, 46, 600, 330, ch['drop'])
    for q in range(5): trickle(dk, dl, rnd, -250 + q * 118 + rnd.uniform(-20, 20), 170, rnd.uniform(-40, 90), ch['drop'], .8)
    fall = []
    for q in range(2):
        g = L.group(f's2fall{q}'); fall.append(g)
        rainfall(B.sub(add=[P0, GR, g], zl=1, zo=-50, ch=ch['rain']).sub(by=cy + 400 * q), rnd, 46, 700, 400, ch['rain'])
    per = BEAT
    for q in range(17):
        t = (47.5 + q) * BEAT
        for g in fall: T.move(t, g, -40, -400, per * .995)
        T.move(t + per * .998, fall[q % 2], 80, 800, 0)
    # --- pulsos: la ciudad entera al ritmo
    for b in range(32):
        t = (32 + b) * BEAT
        T.pulse(t, ch['kick'], (1, .30, .30), 0, .03, .34); T.pulse(t, kn, (1, .30, .30), 0, .03, .34)
        T.pulse(t, ch['sky'], (1, .05, .05) if b % 2 else (.8, 0, 0), 0, .03, .42)
        if b % 2: T.pulse(t, ch['clap'], (1, .15, .15), 0, .04, .42); T.pulse(t, cn, (1, .15, .15), 0, .04, .42)
        T.pulse(t, ch['beam'], (.8, 0, 0) if b % 2 else (.62, 0, 0), 0, .04, .40)
        T.pulse(t + BEAT / 2, ch['hat'], (1, .2, .2), 0, .02, .20)
        for q in range(4): T.pulse(t + q * BEAT / 4, ch['w%d' % ((b + q) % 4)], (1, .10, .10), 0, .02, .26)
    return ch
def patch(L):
    """arte v8 de S2: quitar cielo plano y ciudades de fondo, subir vinilo y torres de capa."""
    out = []
    for o in L.objs:
        g = groups(o)
        if 794 in g:
            c = int(f(o, 21, 1004))
            if c in (54, 55, 60, 64, 65) or (c == 56 and 795 in g) or 804 in g or 805 in g or 806 in g: continue
            if 1158 in g: continue
            if 795 in g and o['24'] == '-5': o['24'] = '-3'; o['25'] = str(int(f(o, 25)) - 40)
            if 815 in g and o['24'] == '-5': o['24'] = '-1'; o['25'] = str(int(f(o, 25)) + 20)
        out.append(o)
    L.objs = out
    for o in L.objs:
        if o['1'] == '2903' and o.get('208') != '1':
            if o.get('209') in ('59', '60'):
                a, b = (((.001, .003, .012), (.012, .045, .19)) if o['209'] == '59' else ((.012, .045, .19), (.01, .05, .22)))
                o['43'] = hsv_from_red(a); o['44'] = hsv_from_red(b)
            elif int(f(o, 21)) == 47 and o.get('202') in ('4', '5'):
                o['25'] = '1' if o['202'] == '4' else '2'; o['202'] = '5'
