"""S7 · 91.4-106.6 s · calma: caverna de cristal en el espacio, sol azul detras de Saturno, rayos de luz y niebla."""
from parts import *
from cam import cam
ART = 3920; P0 = 3921; SAT = 3937; LX, LY = 67.7, 34.1
def build(L, T):
    rnd = random.Random(77); t0, t1 = 192 * BEAT, 224 * BEAT; base = (34415.7, 736.0); D = 3400
    red = lambda v: (v, 0, 0)
    ch = {k: L.channel(red(v), True, 1, 's7_' + k) for k, v in (('sun', .62), ('ray', .34), ('neb', .50), ('s0', .7), ('s1', .7), ('fog', .48), ('dust', .55), ('glint', .5))}
    VG = L.channel((0, 0, 0), False, 1, 's7_vig')
    PN = plane(L, T, t0, t1, .985, 's7neb'); PD = plane(L, T, t0, t1, .35, 's7dust')
    B = Lay(L, base, [ART])
    # --- nebulosa profunda
    nb = B.sub(add=PN, zl=-5, zo=-90, ch=ch['neb'])
    for i in range(22):
        u = rnd.random(); x = -360 + 760 * u; y = 120 * math.sin(u * 5 + 1) * .8 + rnd.uniform(-60, 60); c = rnd.choice([VIO, BLUE, BLUE, AZURE, DEEP]); nb.glow(x, y, rnd.uniform(70, 170), rnd.uniform(40, 90), dim(c, rnd.uniform(.30, .55)), rot=rnd.uniform(-40, 40))
    for i in range(9): nb.glow(rnd.uniform(-330, 60), rnd.uniform(-60, 120), rnd.uniform(24, 50), rnd.uniform(14, 26), dim(rnd.choice([AZURE, CYAN]), .42), rot=rnd.uniform(-50, 50))
    stars(B.sub(add=PN, zl=-5, zo=-85), rnd, 90, 780, 380, [ch['s0'], ch['s1']], big=.10)
    # --- sol azul a contraluz tras el planeta
    su = B.sub(add=SAT, zl=-5, zo=-45, ch=ch['sun'])
    for r, c, k in ((250, BLUE, .80), (150, AZURE, .85), (74, CYAN, .80), (30, ICE, 1)): su.glow(LX, LY, r, r, dim(c, k))
    su.glow(LX, LY, 380, 5.5, dim(ICE, .95)); su.glow(LX, LY, 250, 16, dim(AZURE, .60))
    g = L.group('s7ray'); c = L.group('s7rayc'); g2 = L.group('s7ray2')
    ra = B.sub(add=SAT, zl=-5, zo=-48, ch=ch['ray']); rf = B.sub(add=SAT, zl=-3, zo=-40, ch=ch['ray']); ra.put(SOLID, LX, LY, .1, .1, (0, 0, 0), gr=c)
    for i in range(13): cone(ra, LX, LY, i * 360 / 13 + rnd.uniform(-9, 9), rnd.uniform(300, 460), rnd.uniform(8, 20), 3.4, (AZURE, ICE, BLUE)[i % 3], k=1.25, n=3 if i % 2 else 1, gr=g)
    for a in (128, 158, 196, 224, 252, 318): cone(rf, LX, LY, a, 430, 22, 3.6, AZURE, k=.62, gr=g2)
    T.rot(t0, g, c, 70, t1 - t0, 0); T.rot(t0, g2, c, -26, (t1 - t0) / 2, 13); T.rot((t0 + t1) / 2, g2, c, 26, (t1 - t0) / 2, 13)
    # --- borde iluminado del planeta y destello en el anillo
    gl = B.sub(add=SAT, zl=-3, zo=-35, ch=ch['glint']); gl.glow(LX + 14, LY - 8, 44, 30, dim(mix(BLUE, AZURE, .7), .66), rot=-38)
    # --- niebla azul entre las rocas
    for y, s in ((-112, 1), (128, -1)):
        fg = B.sub(add=P0, zl=-3, zo=-30, ch=ch['fog'])
        for q in range(6): fg.glow(-300 + q * 122, y + rnd.uniform(-8, 8), 116, 36, dim((BLUE, AZURE, BLUE)[q % 3], .62))
    # --- polvo luminoso cerca de la camara
    x = -320
    while x < 330 + D * .65:
        q = B.sub(add=PD, zl=1, zo=-60, ch=ch['dust']); r = rnd.choice([1.4, 2, 2.8, 5, 8]); y = rnd.uniform(-120, 130); c0 = rnd.choice([ICE, AZURE, CYAN, BLUE])
        q.disc(x, y, r, dim(c0, .42 if r > 4 else .8)); q.glow(x, y, r * 2.6, r * 2.6, dim(c0, .40)); x += rnd.uniform(18, 46)
    T.move(t0, PD, 0, 26, t1 - t0, 0)
    vignette(B.sub(add=P0, zl=5, zo=90, ch=VG), 760, 440, th=78, bh=78, side=88)
    # --- pulsos suaves: respira con la cancion
    for b in range(192, 224):
        t = b * BEAT; k = .92 if b % 2 == 0 else .74
        T.pulse(t, ch['sun'], (k, .02, .02), .02, .05, .42); T.pulse(t, ch['s%d' % (b % 2)], (1, .5, .5), .02, .03, .36)
        if b % 2 == 0: T.pulse(t, ch['ray'], (.58, 0, 0), .08, .06, .80); T.pulse(t, ch['neb'], (.80, 0, 0), .06, .06, .82); T.pulse(t, ch['fog'], (.72, 0, 0), .06, .06, .8)
        else: T.pulse(t, ch['glint'], (1, .1, .1), .02, .04, .5); T.pulse(t, ch['dust'], (.85, .1, .1), .02, .04, .5)
def patch(L):
    out = []
    for o in L.objs:
        g = set(groups(o)); c = int(f(o, 21, 1004))
        if ART in g and (c == 165 or (c == 162 and o['1'] == '1888')): continue
        out.append(o)
    L.objs = out
    for o in L.objs:
        if o['1'] == '2903' and o.get('208') != '1' and o.get('209') in ('662', '663'):
            a, b = (((.001, .003, .012), (.008, .026, .125)) if o['209'] == '662' else ((.008, .026, .125), (.002, .006, .028)))
            o['43'] = hsv_from_red(a); o['44'] = hsv_from_red(b)
