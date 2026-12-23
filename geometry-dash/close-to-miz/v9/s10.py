"""S10 · 122-125.7 s · teatro de papel de noche: capas recortadas con una lampara detras y bordes encendidos."""
from parts import *
from cam import cam
ART, P0 = 5001, 5002; CX, CY = 55, 5
LAY = {5011: (.010, .026, .090), 5012: (.016, .044, .155), 5013: (.024, .074, .27), 5014: (.036, .130, .47), 5015: (.060, .235, .78), 5016: (.20, .52, 1)}
def build(L, T):
    rnd = random.Random(101); t0, t1 = 256 * BEAT, 264 * BEAT; base = (45387.6, 668.7)
    red = lambda v: (v, 0, 0)
    ch = {k: L.channel(red(v), True, 1, 's10_' + k) for k, v in (('sky', .5), ('lamp', .5), ('ray', .30), ('rim', .55), ('rim2', .50), ('lan', .6), ('dust', .6))}
    VG = L.channel((0, 0, 0), False, 1, 's10_vig'); PD = plane(L, T, t0, t1, .45, 's10dust')
    B = Lay(L, base, [ART])
    sk = B.sub(add=P0, zl=-5, zo=-90, ch=ch['sky']); sk.glow(CX, CY, 330, 200, dim(BLUE, .85)); sk.glow(CX, CY, 210, 150, dim(AZURE, .55)); sk.glow(-60, -120, 420, 60, dim(BLUE, .8)); sk.glow(-60, 150, 420, 50, dim(BLUE, .6))
    stars(B.sub(add=P0, zl=-5, zo=-85), rnd, 50, 640, 340, [ch['dust']], big=.10, k=.8)
    # --- lampara: luz que sale por el hueco y rayos
    lp = B.sub(add=P0, zl=-3, zo=-60, ch=ch['lamp']); lp.glow(CX, CY, 150, 130, dim(AZURE, .46)); lp.glow(CX, CY, 330, 5, dim(ICE, .7)); lp.glow(CX, CY + 2, 52, 52, dim(PINK, .62))
    g, c = L.group('s10ray'), L.group('s10rayc'); ra = B.sub(add=[P0], zl=-3, zo=-62, ch=ch['ray']); ra.put(SOLID, CX, CY, .1, .1, (0, 0, 0), gr=c)
    for i in range(12): cone(ra, CX, CY, i * 30 + rnd.uniform(-8, 8), rnd.uniform(240, 360), rnd.uniform(9, 22), 3.6, (AZURE, BLUE, CYAN)[i % 3], k=.85, n=3 if i % 2 else 1, gr=g)
    T.rot(t0, g, c, 60, t1 - t0, 0)
    # --- bordes encendidos del papel
    O = [o for o in L.objs if ART in groups(o) and int(f(o, 21, 0)) == 185 and o.get('24') == '-5']
    rad = {'3637': 25, '3621': 15, '1764': 4}
    def parts_of(gid):
        D, R = [], []
        for o in O:
            if gid not in groups(o): continue
            x, y, s = f(o, 2) - base[0], f(o, 3) - base[1], f(o, 128, f(o, 32, 1))
            if o['1'] in rad: D.append((x, y, rad[o['1']] * s))
            elif o['1'] == '211' and s > 1: R.append((x, y, 30 * s, 30 * f(o, 129, s)))
        return D, R
    n = 0
    for gid, kk in ((5011, .75), (5012, .85), (5013, .95), (5014, 1), (5015, 1), (5016, .9)):
        D, R = parts_of(gid); n += outline(B.sub(add=[P0, 5010, gid], zl=-3, zo=-50, ch=ch['rim']), D, R, mix(AZURE, ICE, .35), k=kk, w=1.15, step=8)
    for gid, kk in ((5018, .95), (5019, .75)):
        D, R = parts_of(gid); n += outline(B.sub(add=gid, zl=-3, zo=-48, ch=ch['rim2']), D, R, AZURE if gid == 5018 else BLUE, light=(CX + 120, CY), k=kk, w=1.3, step=8, amb=.30)
    D, R = [], []
    for o in L.objs:
        if int(f(o, 21, 0)) != 185 or o.get('24') != '-1' or not (4999 in groups(o) or 5000 in groups(o)): continue
        x, y, s = f(o, 2) - base[0], f(o, 3) - base[1], f(o, 128, f(o, 32, 1))
        if o['1'] == '3637': D.append((x, y, 25 * s))
        elif o['1'] == '211' and s > 1: R.append((x, y, 30 * s, 30 * f(o, 129, s)))
    n += outline(B.sub(zl=1, zo=-55, ch=ch['rim2']), D, R, AZURE, light=None, k=.85, w=1.5, step=9)
    # --- corazones colgantes como farolillos
    for o in [o for o in O if o['1'] == '3623' and 5020 in groups(o)]:
        q = B.sub(add=groups(o)[:], zl=-3, zo=-45, ch=ch['lan']); q.gr = groups(o); x, y = f(o, 2) - base[0], f(o, 3) - base[1]
        q.glow(x, y, 30, 30, dim(AZURE, .75)); q.glow(x, y, 9, 9, dim(ICE, .9)); q.glow(x, y, 46, 1.6, dim(ICE, .6))
    # --- polvo de luz delante
    x = -300; pd = B.sub(add=PD, zl=1, zo=-60, ch=ch['dust'])
    while x < 300 + 1187 * .55:
        r = rnd.choice([1.4, 2, 3, 6]); y = rnd.uniform(-140, 140); cc = rnd.choice([ICE, AZURE, CYAN]); pd.disc(x, y, r, dim(cc, .4 if r > 4 else .8)); pd.glow(x, y, r * 2.6, r * 2.6, dim(cc, .4)); x += rnd.uniform(18, 44)
    vignette(B.sub(add=P0, zl=5, zo=90, ch=VG), 720, 410, th=95, bh=95, side=100)
    for b in range(256, 264):
        t = b * BEAT; o = b % 2
        T.pulse(t, ch['lamp'], (.98, .06, .06), 0, .04, .40); T.pulse(t, ch['ray'], (.62, 0, 0) if o else (.50, 0, 0), 0, .04, .42); T.pulse(t, ch['rim'], (1, .10, .10), 0, .03, .38); T.pulse(t + .06, ch['rim2'], (.95, .04, .04), 0, .03, .40)
        T.pulse(t, ch['sky'], (.85, .02, .02), 0, .04, .42); T.pulse(t + (BEAT / 2 if o else 0), ch['lan'], (1, .1, .1), 0, .03, .36); T.pulse(t + BEAT / 2, ch['dust'], (1, .2, .2), 0, .02, .24)
    return n
def patch(L):
    out = []
    for o in L.objs:
        g = set(groups(o)); c = int(f(o, 21, 1004)); z = o.get('24')
        if c == 185 and z == '-1' and (4999 in g or 5000 in g): o['43'] = hsv_from_red((.010, .026, .090)); o['41'] = '1'
        if c == 185 and z == '1' and (4999 in g or 5000 in g):
            h, s, v = rgb2hsv(apply_hsv((1, 0, 0), o.get('43'))); o['43'] = hsv_from_red(hsv2rgb(h, s * .94, min(1, v * 1.2 + .08)))
        if ART in g and 5017 in g: o['24'] = '-1'; o['25'] = str(int(f(o, 25)) - 60)
        if ART in g and c in (185, 187) and z in ('-5', '-3', '-1'):
            col = None
            for k, v in LAY.items():
                if k in g: col = v
            if 5017 in g:
                h, s, v = rgb2hsv(apply_hsv((1, 0, 0), o.get('43'))); col = hsv2rgb(334, .80 - .35 * v, .55 + .45 * v)
            elif 5018 in g: col = (.014, .036, .125)
            elif 5019 in g: col = (.006, .016, .058)
            elif 5020 in g and o['1'] == '211': col = (.10, .22, .50)
            elif 5020 in g: h, s, v = rgb2hsv(apply_hsv((1, 0, 0), o.get('43'))); col = hsv2rgb(212, .78, .55 + .45 * v)
            if col: o['41'] = '1'; o['43'] = hsv_from_red(col)
        out.append(o)
    L.objs = out
    for o in L.objs:
        if o['1'] == '2903' and o.get('208') != '1' and o.get('209') in ('738', '739'):
            a, b = ((.0, .002, .010), (.010, .034, .150)); a, b = (a, b) if o['209'] == '738' else (b, a)
            o['43'] = hsv_from_red(a); o['44'] = hsv_from_red(b)
