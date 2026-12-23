"""S1 · 0-15.25 s · bahia de noche: la ciudad se enciende al ritmo al otro lado del agua."""
from parts import *
from cam import cam
SH = {63, 64, 65, 66, 67}
def moon(L, T):
    """eclipse: el filo de la sombra de la v8 era un poligono con rayas; ahora la luz crece en elipses lisas y cada mancha de la luna se enciende cuando la luz la alcanza."""
    cx, cy, R, rot = 171.0, -32.0, 70.8, 228.69; a = math.radians(rot); ux, uy = -math.cos(a), math.sin(a); K = [math.sin(math.radians(15 * k)) for k in range(1, 7)]; TK = [10.119 + .11905 * k for k in range(1, 7)]
    M = [o for o in L.objs if o.get('24') == '-5' and 35 in groups(o)]; disc = next(o for o in M if o['1'] == '3637' and o['25'] == '-27'); half = [o for o in M if o['1'] == '1837']; assert len(half) == 2
    gd = L.group('s1medio'); gl = [L.group(f's1luz{k}') for k in range(6)]; gm = [L.group(f's1mancha{k}') for k in range(6)]; tail = '35.26.25'
    for o in half: q = dict(o); q['25'], q['57'] = '-26', f'{gd}.{tail}'; L.new.append(q)
    for k in range(6): q = dict(disc); q['128'], q['129'], q['6'], q['25'], q['57'] = num(2.8 * K[k]), '2.8', num(rot), '-25', f'{gl[k]}.{tail}'; L.new.append(q)
    n = 0
    for o in M:
        if o.get('21') not in ('44', '39') or not -24 <= int(o['25']) <= -20: continue
        dx, dy = f(o, 2) - cx, f(o, 3) - cy; u, w = dx * ux + dy * uy, dx * uy - dy * ux; r = max(f(o, 128, 1), f(o, 129, 1)) * {'3637': 25.3, '3621': 15, '1764': 7.5, '693': 15}[o['1']]
        far = (u + r) / math.sqrt(max(60, R * R - w * w))
        if far <= .03: continue
        k = next((i for i, v in enumerate(K) if v >= min(far, 1) - 1e-6), 5); o['57'] = f"{gm[k]}.{o['57']}"; n += 1
    T.raw(1007, 3, k51=gd, k35=1, k10=0)
    for k in range(6):
        T.raw(1007, 3, k51=gl[k], k35=0, k10=0); T.raw(1007, 3, k51=gm[k], k35=0, k10=0)
        T.alpha(TK[k], gl[k], 1, .11); T.alpha(TK[k] + .05, gm[k], 1, .14)
    T.alpha(TK[5] + .06, gd, 0, .10)
    for g in [gd] + gl: T.toggle(11.05, g, False)
    T.alpha(13.35, 55, .92, .95)                              # al apagarse la escena la luna se va en azul, no en gris
def build(L, T):
    moon(L, T); rnd = random.Random(11); t0, t1 = 0.0, 32 * BEAT; base = (75, 60); HY = 11; DR = 4740
    red = lambda v: (v, 0, 0)
    ch = {k: L.channel(red(v), True, 1, 's1_' + k) for k, v in (('w0', .55), ('w1', .55), ('w2', .55), ('w3', .55), ('kick', .58), ('clap', .55), ('haze', .50), ('moon', .62), ('beam', .40), ('drop', .75), ('cld', .6))}
    N = L.channel(red(1), False, 1, 's1_n'); VG = L.channel((0, 0, 0), False, 1, 's1_vig'); DK = L.channel(red(1), False, .5, 's1_dk')
    P0 = 26   # la capa fija a camara de la v8
    PC = L.group('s1city'); T.raw(1347, 4, k51=PC, k71=21, k10=15.3, k72=.985, k73=.985)
    PK = L.group('s1cloud'); T.raw(1347, 4, k51=PK, k71=21, k10=15.3, k72=.965, k73=.985)
    B = Lay(L, base, [25]); W4 = [ch['w%d' % i] for i in range(4)]
    X0, X1 = -345, 345 + DR * .015 + 20; ND = 8; dist = [L.group(f's1d{i}') for i in range(ND)]
    def dg(x): return dist[min(ND - 1, max(0, int((x - X0) / (X1 - X0) * ND)))]
    WC = [ICE, ICE, AZURE, CYAN, BLUE, AZURE]
    # --- ciudad al otro lado
    city = B.sub(add=PC, zl=-5, zo=-1, ch=N); win = B.sub(add=PC, zl=-3, zo=0); ref = B.sub(add=PC, zl=-1, zo=-30)
    x = X0; pv = None
    while x < X1:
        w = rnd.uniform(9, 24); hump = math.exp(-((x - 10) / 170) ** 2); h = rnd.uniform(5, 14) + hump * rnd.uniform(6, 40)
        soft_box(city, x, HY - 3, HY + h, w, (.008, .022, .085), e=1.8, zo=-1); pv = fill_gap(city, pv, x, w, h, HY - 3, (.008, .022, .085), zo=-1)
        windows(win, rnd, x, HY + 3, HY + h - 1, w, W4, 3.7, 4.1, 1.25, WC, p=.50, hd=.45, gr=dg(x))
        if h > 34: win.disc(x, HY + h + 4, 1.0, dim(PINK, .95), ch=ch['kick'], gr=dg(x))
        x += w * rnd.uniform(.7, 1.05)
    x = X0
    while x < X1:
        c = rnd.choice([ICE, ICE, AZURE, CYAN, AZURE, BLUE, PINK]); k = rnd.choice([ch['kick'], ch['kick'], ch['clap']] + W4); r = rnd.uniform(1.7, 3.3); g = dg(x)
        win.disc(x, HY + rnd.uniform(1.5, 5), r, dim(c, .8), ch=k, gr=g); win.glow(x, HY + 3, r * 3.4, r * 3.0, dim(c, .55), ch=k, gr=g)
        l = rnd.uniform(26, 66); ref.glow(x, HY - l * .5, r * 1.1, l * .58, dim(c, .60), ch=k, gr=g)
        for q in range(3): ref.glow(x + rnd.uniform(-1.5, 1.5), HY - l * (.12 + .28 * q) - rnd.uniform(0, 5), r * rnd.uniform(1.6, 2.8) * (1 + q * .35), .9 + q * .25, dim(mix(c, (1, 1, 1), .25), .62 - q * .12), ch=k, gr=g, hd=q == 2)
        x += rnd.uniform(7, 15)
    # --- calima sobre el horizonte y su reflejo
    hz = B.sub(add=P0, zl=-3, zo=-8, ch=ch['haze']); hz.glow(0, HY, 400, 64, dim(BLUE, .85)); hz.glow(40, HY, 230, 40, dim(AZURE, .62)); hz.glow(0, HY, 330, 120, dim(DEEP, .75))
    hr = B.sub(add=P0, zl=-1, zo=-40, ch=ch['haze']); hr.glow(20, HY - 1, 300, 30, dim(BLUE, .42)); hr.glow(30, HY - 1, 380, 5, dim(AZURE, .55))
    # --- nubes suaves
    cd = B.sub(add=PK, zl=-5, zo=-12, ch=N); cl = B.sub(add=PK, zl=-3, zo=-12, ch=ch['cld'])
    for q in range(8):
        x = -330 + q * 108 + rnd.uniform(-26, 26); y = 96 + (q % 3) * 27 + rnd.uniform(-10, 10)
        cloud(cd, cl, rnd, x, y, rnd.uniform(90, 160), rnd.uniform(12, 20), body=(.006, .014, .045), lit=AZURE, k=.75, ly=-1)
    # --- luna: halos que viajan con ella
    mo = Lay(L, (166, -43), [35, 26, 25], zl=-5, zo=-20, ch=ch['moon']); mo.glow(0, 0, 210, 210, dim(BLUE, .85)); mo.glow(0, 0, 128, 128, dim(AZURE, .80)); mo.glow(0, 0, 360, 7, dim(AZURE, .5))
    # --- reflectores de la ciudad (desde el primer golpe fuerte)
    GB = L.group('s1beams'); T.raw(1007, 3, k51=GB, k35=0, k10=0); T.alpha(16 * BEAT, GB, 1, .05)
    for n, (x, c, a0, a1) in enumerate(((-190, AZURE, 66, 104), (-60, BLUE, 116, 78), (262, AZURE, 122, 88))):
        g = L.group(f's1b{n}'); ctr = L.group(f's1bc{n}'); q = B.sub(add=[P0, GB], zl=-5, zo=-16, ch=ch['beam']); search(q, x, HY, g, c, 300, 46, a0, ch['beam'], 1.0, src=False)
        q.put(SOLID, x, HY, .1, .1, (0, 0, 0), gr=ctr)
        for h in range(4): T.rot((16 + h * 4) * BEAT, g, ctr, (a0 - a1) if h % 2 == 0 else (a1 - a0), 4 * BEAT * .98, 13)
    # --- gotas en la lente tras la gran salpicadura
    GD = L.group('s1drops'); T.raw(1007, 3, k51=GD, k35=0, k10=0); T.alpha(16.3 * BEAT, GD, 1, .06); T.alpha(20 * BEAT, GD, 0, 3.2)
    dk = B.sub(add=[P0, GD], zl=5, zo=20, ch=DK); dl = B.sub(add=[P0, GD], zl=7, zo=0, ch=ch['drop']); droplets(dk, dl, rnd, 60, 590, 330, ch['drop'], k=1.1)
    for q in range(6): trickle(dk, dl, rnd, -260 + q * 104 + rnd.uniform(-22, 22), 170, rnd.uniform(-70, 70), ch['drop'], .9)
    T.move(16.3 * BEAT, GD, 0, -26, 6, 3, 2)
    # --- vineta
    vignette(B.sub(add=P0, zl=5, zo=90, ch=VG), 690, 400, th=84, bh=70, side=80)
    # --- la ciudad se enciende por barrios, uno por golpe
    order = [3, 4, 2, 5, 1, 6, 0, 7]
    for i, d in enumerate(order):
        T.raw(1007, 3, k51=dist[d], k35=0, k10=0); T.alpha((1 + i * 1.0) * 2 * BEAT, dist[d], 1, .10)
    # --- pulsos
    for b in range(32):
        t = b * BEAT; hot = b >= 16
        if b >= 2:
            T.pulse(t, ch['kick'], (1, .25, .25) if hot else (.85, .05, .05), 0, .03, .36); T.pulse(t, ch['haze'], (.95, 0, 0) if hot else (.66, 0, 0), 0, .03, .42)
            for q in range(4 if hot else 2): T.pulse(t + q * BEAT / (4 if hot else 2), ch['w%d' % ((b + q) % 4)], (1, .08, .08) if hot else (.85, 0, 0), 0, .02, .28)
        if hot:
            T.pulse(t, ch['moon'], (.9, 0, 0), 0, .03, .4); T.pulse(t, ch['beam'], (.62, 0, 0), 0, .04, .4)
            if b % 2: T.pulse(t, ch['clap'], (1, .15, .15), 0, .04, .42)
    return ch
def patch(L):
    out = []; Z = {'-26': '-24', '-25': '-23', '-23': '-22', '-22': '-21', '-21': '-20'}
    for o in L.objs:
        g = groups(o)
        if 25 in g and int(f(o, 21, 1004)) == 40: continue      # nubes de dibujos
        if SH & set(g) and 35 in g or (o['1'] == '1007' and int(f(o, 51)) in SH): continue
        if 35 in g and o.get('24') == '-5' and o.get('21') in ('44', '39') and o.get('25') in Z: o['25'] = Z[o['25']]
        if 55 in g and o['1'] == '3637': o['43'], o['21'] = hsv_from_red((.20, .52, 1)), '44'
        if o['1'] == '1007' and o.get('51') == '55': o['10'] = '0.7'
        if o['1'] == '1007' and o.get('51') == '62': o['10'] = '0'
        out.append(o)
    L.objs = out
