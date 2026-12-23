"""S5 · 60.95-76.2 s · tunel: negro profundo, cada golpe manda un anillo de luz desde el fondo hacia la camara."""
from parts import *
from cam import cam
ART = 2408; P0 = 2409
def center(L):
    o = next(o for o in L.objs if 2411 in groups(o)); return f(o, 2), f(o, 3)
def wave(T, tb, t, rgb, fast, off):
    """todo el tunel pega junto en el golpe y la onda se ve al apagarse (del fondo hacia la camara); el contratiempo solo recorre el fondo."""
    for d, c in enumerate(tb):
        if off and d > 4: break
        T.pulse(t + d * .006, c, rgb, 0, .02 + .010 * d, (.12 if fast else .20) + .013 * d)
def build(L, T):
    rnd = random.Random(55); t0, t1 = 128 * BEAT, 160 * BEAT; CX, CY = center(L); tb = L.tun
    red = lambda v: (v, 0, 0)
    ch = {k: L.channel(red(v), True, 1, 's5_' + k) for k, v in (('core', .55), ('ray', .36), ('dust', .6))}
    VG = L.channel((0, 0, 0), False, 1, 's5_vig')
    B = Lay(L, (CX, CY), [ART])
    co = B.sub(add=P0, zl=-3, zo=-40, ch=ch['core']); co.glow(0, 0, 210, 210, dim(BLUE, .75)); co.glow(0, 0, 110, 110, dim(AZURE, .55)); co.glow(0, 0, 360, 6, dim(ICE, .9)); co.glow(0, 0, 40, 40, dim(ICE, .6))
    g = L.group('s5ray'); c = L.group('s5rayc'); ra = B.sub(add=P0, zl=-3, zo=-30, ch=ch['ray']); ra.put(SOLID, 0, 0, .1, .1, (0, 0, 0), gr=c)
    for i in range(14):
        a = i * 360 / 14 + rnd.uniform(-6, 6); cone(ra, 0, 0, a, rnd.uniform(300, 430), rnd.uniform(9, 20), 3.6, (AZURE, BLUE, ICE, BLUE, CYAN)[i % 5], k=1.0, n=3 if i % 2 else 1, gr=g)
    T.rot(t0, g, c, -220, 68.6 - t0, 0); T.rot(68.62, g, c, 200, 72.4 - 68.62, 0); T.rot(72.43, g, c, -200, t1 - 72.43, 14)
    # --- polvo de luz desenfocado que pasa rozando la camara
    for n in range(3):
        g = L.group(f's5d{n}'); q = B.sub(add=[P0, g], zl=-1, zo=-40, ch=ch['dust'])
        for i in range(16):
            a = rnd.uniform(0, 2 * math.pi); d = rnd.uniform(70, 210); r = 1.4 + d * .017
            q.disc(math.cos(a) * d, math.sin(a) * d, r, dim(rnd.choice([ICE, AZURE, CYAN]), .55)); q.glow(math.cos(a) * d, math.sin(a) * d, r * 2.6, r * 2.6, dim(AZURE, .5))
        cg = L.names['s5rayc']; per = 3 * BEAT; t = t0 + n * BEAT
        T.raw(1007, L.x(t0) - 20, k51=g, k35=0, k10=0)
        while t < t1 - per:
            T.scale(t, g, cg, 2.6, 2.6, per * .97, 2, 1.8); T.alpha(t, g, 1, .25); T.alpha(t + per * .70, g, 0, per * .25); T.scale(t + per * .985, g, cg, 2.6, 2.6, 0, div=True); t += per
    vignette(Lay(L, (22542.2, 180.0), [ART]).sub(add=P0, zl=5, zo=90, ch=VG), 760, 430, th=88, bh=88, side=90)
    # --- colores por frase: azul fuerte / azul-violeta / celeste / azul fuerte
    for t, rgb in ((64.76, (.50, .0, .05)), (68.57, (.50, .06, .0)), (72.38, (.46, 0, 0))):
        for c in tb: T.color(t, c, rgb, .12)
    # --- anillos de luz: un golpe = una onda que nace en el fondo
    for b in range(128, 160):
        t = b * BEAT; fast = 68.5 < t < 72.3 or t > 74.2; reps = 2 if fast else 1
        for r in range(reps):
            tt = t + r * BEAT / 2
            wave(T, tb, tt, (1, .10, .10) if (b % 2 or r) else (1, .04, .04), fast, r)
        T.pulse(t, ch['core'], (1, .15, .15), 0, .03, .40); T.pulse(t, ch['ray'], (.74, 0, 0) if b % 2 else (.6, 0, 0), 0, .03, .38)
    return ch
def patch(L):
    ox = next(o for o in L.objs if 2411 in groups(o)); CX, CY = f(ox, 2), f(ox, 3); NB = 9
    L.tun = [L.channel((.46, 0, 0), False, 1, f's5_t{i}') for i in range(NB)]
    out = []
    for o in L.objs:
        g = set(groups(o)); c = int(f(o, 21, 1004))
        if ART in g and c == 118: continue
        if ART in g and 105 <= c <= 110:
            d = max(8, math.hypot(f(o, 2) - CX, f(o, 3) - CY)); k = int(max(0, min(NB - 1, math.log(d / 16) / math.log(1.55))))
            h, s, v = rgb2hsv(apply_hsv((1, 0, 0), o['43'])); hot = v > .55
            o['43'] = hsv_from_red(hsv2rgb(h + (214 - h) * .6 if hot else h, max(.60, min(1, s * 1.25)) if hot else s, v * (.95 if hot else .85))); o['21'] = str(L.tun[k])
        if o['1'] == '1006' and o.get('52') != '1' and 105 <= int(f(o, 51)) <= 110: continue
        if o['1'] == '899' and 105 <= int(f(o, 23)) <= 110: continue
        out.append(o)
    L.objs = out
