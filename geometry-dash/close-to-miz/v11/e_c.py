"""Escenas 1, recuerdos y 11: la bahia que se enciende, la memoria que rebobina y el final."""
from shot import *
def water(sh, t0, t1, n, seed, mx=165, top=-14, bot=-200, k=.55, W=440, path=.55):
    """brillos del agua en tres canales: linea corta y fina cerca del horizonte, larga y gruesa cerca de nosotros."""
    L = sh.L; rnd = random.Random(seed); chs = [L.channel(red(0), blend=True) for _ in range(3)]; la, g = sh.layer(t0, t1, zl=-3, ch=chs[0], zo=10)
    for i in range(n):
        q = rnd.random() ** 1.5; y = top + (bot - top) * q; w = 6 + 34 * q; x = mx + rnd.gauss(0, 14 + 30 * q) if rnd.random() < path else rnd.uniform(-W, W); la.glow(x, y, w * rnd.uniform(.6, 1.3), .8 + 1.5 * q, dim(mix(AZURE, ICE, rnd.random()), rnd.uniform(.4, 1) * k), ch=chs[i % 3])
    return chs, la
def ripples(sh, t0, t1, n, seed, top, bot, W=330, spots=()):
    """olas: franjas oscuras y finas que cortan los reflejos y se mecen en dos grupos contrarios (un vaiven cada dos compases)."""
    L = sh.L; rnd = random.Random(seed); ch = L.channel((0, 0, 0)); la, g = sh.layer(t0, t1, zl=-1, ch=ch, zo=2); q = [L.group(), L.group()]
    for i in range(n):
        d = ((i + rnd.random()) / n) ** 1.25; y = top + (bot - top) * d; w = 14 + 62 * d; x = rnd.choice(spots)[0] + rnd.gauss(0, 13 + 26 * d) if spots and rnd.random() < .62 else rnd.uniform(-W, W); la.glow(x, y, w * rnd.uniform(.7, 1.3), 1.5 + 3.6 * d, None, gr=q[i % 2])
    def acts(m):
        for j, a in enumerate(q):
            v = 7 if j else -7; sh.spawned(m, 901, k51=a, k28=v, k29=0, k10=BAR, k30=13, k85=2); sh.spawned(m, 901, dly=round(BAR, 3), k51=a, k28=-v, k29=0, k10=BAR, k30=13, k85=2)
    sh.loop(t0 + .02, t1 - .1, acts, round(2 * BAR, 3)); return g
def miz_waits(L):
    """el cubo de Miz espera encima de su farol y en el apagon viene hacia nosotros (y fuera las rayas sueltas de lluvia)."""
    dup = [o for o in L.objs if o['1'] == '1520' and abs(L.t(f(o, 2)) - 15.24) < .02]; w = min(dup, key=lambda o: f(o, 75)); L.objs = [o for o in L.objs if o is not w]      # dos temblores a la vez: basta uno
    L.objs = [o for o in L.objs if 686 not in groups(o) and int(f(o, 51)) != 686]
    for o in L.objs:
        if 683 in groups(o) and o['1'] not in TRIG: o['2'], o['3'] = num(f(o, 2) + 52), num(f(o, 3) - 30)
        elif o['1'] == '901' and o.get('51') == '684' and o.get('28') == '-215': o['28'], o['29'] = '-267', '25'
def s1(sh):
    L, T = sh.L, sh.T; t0, t1 = 0, 32 * BEAT; L.strip([25, 26], keep=lambda o: 683 in groups(o)); s = Shot(sh, 'bahia', .06, t1, u=1.02, on=0, lz=-1, lzs=dict(luna=-3)); L.chan[s.cb]['1'] = '0'; s.lv['base'] = 0; f = s.macro
    # crescendo: la musica crece y la bahia se va encendiendo, cada compas una zona nueva
    s.level(.10, 1, 1.7, 'base'); s.level(.12, .95, 3.0, 'luna'); on = lambda b, q, *n: (s.level(tq(b, q), .62, .35, *n), s.fire(tq(b, q) + .02, f(*[s.hit(x, 1.55, .06, .6) for x in n])))
    on(1, 0, 'orilla'); on(2, 0, 'cityA'); on(3, 0, 'cityB'); on(4, 0, 'cityC'); on(4, 8, 'faro'); on(5, 0, 'deck', 'pte0'); on(5, 8, 'pte1'); on(6, 0, 'pte2'); on(6, 8, 'pte3')
    # las notas pulsadas (tresillo 3-3-2) hacen titilar las ventanas y el agua, cada vez mas fuerte
    ch, la = water(sh, .06, t1, 110, 11); T.color(1.0, ch[0], red(.35), 2, blend=True); T.color(1.0, ch[1], red(.35), 2, blend=True); T.color(1.0, ch[2], red(.35), 2, blend=True); ord_ = ('cityA', 'cityB', 'cityC'); W = [[f(*([s.hit(n, v, .02, .24)] if n else []), ('pulse', ch[i], v * .8, .02, .3)) for i, n in enumerate(ord_)] for v in (.9, 1.2, 1.5)]; i = 0
    wat = [sh.macro([('pulse', c, .8, .02, .3)]) for c in ch]
    for b in range(0, 7):
        for q in (0, 3, 6, 8, 11, 14):
            if b >= 2 and (b, q) != (2, 0): s.fire(tq(b, q), W[0 if b < 4 else 1 if b < 6 else 2][i % (1 if b == 2 else 2 if b == 3 else 3)])
            elif b < 2 and (b, q) != (0, 0): s.fire(tq(b, q), wat[i % 3])
            i += 1
    # la luz rosa de Miz llama desde la otra orilla, una vez por compas
    s.level(1.2, .45, 1.2, 'miz'); call = f(s.hit('miz', 1.8, .10, .95)); [s.fire(tq(b) + .01, call) for b in range(1, 7)]
    # compas 7: apagon. El bajo desaparece y la ciudad tambien; solo la luna y la luz rosa, que late cada vez mas rapido
    al = ['orilla', 'cityA', 'cityB', 'cityC', 'faro', 'deck', 'pte0', 'pte1', 'pte2', 'pte3']; fl = f(*[s.hit(n, .8, .02, .05) for n in ('cityA', 'cityC', 'pte1')])
    for i, n in enumerate(al): s.level(tq(7) + i * .035, 0, .05, n)
    for q in (4, 5.5): s.fire(tq(7, q), fl)
    s.level(tq(7), .4, .5, 'luna'); s.level(tq(7), .55, .5, 'base'); p = f(s.hit('miz', 2.0, .02, .16))
    for q in (0, 4, 8, 10, 12, 13, 14, 15): s.fire(tq(7, q) + .02, p)
    s.drift(.1, t1, -12, 0); comet(sh, tq(3, 14), -40, 175, 230, -62, .8); ripples(sh, .06, t1, 64, 21, -18, -168, spots=((156, 0), (197, 0)))
    miz_waits(L)
    return s
from e_b import comet, twinkle
def rec(sh):
    L, T = sh.L, sh.T; L.strip([5122, 5123, 5195, 5196, 5248, 5254, 5255, 5341, 5342, 5349, 5362, 5363]); S_ = []
    for i, (n, b0, b1, u) in enumerate((('r_av', 66, 67, 1.08), ('r_con', 67, 68, 1.08), ('r_club', 68, 69, 1.08), ('r_sat', 69, 70, 1.10), ('r_tun', 70, 72, 1.28))):
        s = Shot(sh, n, tq(b0), tq(b1), u=u, on=.35); S_.append(s); s.level(s.t0, .86, 0, 'base'); B = range(b0, b1); k = s.macro(s.hit('todo', 1.5, .05, .36), s.hit('base', 1.30, .03, .32)); h = s.macro(s.hit('todo', .85, .02, .16)); s.fire(s.t0 + .01, s.macro(s.hit('todo', 1.8, .06, .4)))
        for b in B: [s.fire(tq(b, q), k) for q in kick(b) if (b, q) != (b0, 0)]; [s.fire(tq(b, q), h) for q in hat(b)]
        if i: sh.whip(S_[i - 1], s, tq(b0), 1 if i % 2 else -1)
    S_[-1].dolly(tq(70) + .05, tq(72) - tq(70), .02, .16, -45, -12)
    # memoria: marco de cine, simbolo de rebobinar y una barra que retrocede
    ch = L.channel(red(.85), blend=True); la, g = sh.layer(tq(66), tq(70), zl=7, ch=ch, zo=60); dk = la.sub(ch=S_[0].cb)
    for s in (-1, 1): dk.rect(0, s * 206, 1100, 120, (0, 0, 0)); la.lin(0, s * 145, 1100, 1.6, dim(AZURE, .35))
    ic = L.group()
    for x in (-262, -249): la.tri((x + 11, 132), (x + 11, 118), (x, 125), dim(ICE, .8), gr=ic); la.tri((x, 125), (x + 11, 118), (x + 11, 118.1), dim(ICE, .8), gr=ic)
    la.rect(0, -133, 190, 1.4, dim(AZURE, .5)); mk = L.group(); la.rect(95, -133, 3, 9, dim(PINK, .95), gr=mk); T.move(tq(66), mk, -190, 0, tq(70) - tq(66)); bl = sh.macro([('pulse', ch, 1.6, .06, .30)]); [sh.fire(tq(b, q), bl) for b in range(66, 70) for q in (0, 8)]
    return S_
def s11(sh):
    L, T = sh.L, sh.T; t0, t1 = tq(72), 152.5; let = set(range(5857, 5978)) | {6382}; L.strip([5486, 5487], keep=lambda o: let.intersection(groups(o))); s = Shot(sh, 'bahiaF', t0, t1, u=1.22, dy=-18, on=.5, lz=-1, lzs=dict(luna=-3)); ripples(sh, t0, t1, 76, 22, -46, -200, 420, ((165, 0), (-50, 0), (-128, 0))); C, P_ = ('cityA', 'cityB', 'cityC'), ('pte0', 'pte1', 'pte2', 'pte3'); s.level(t0, .95, 0, 'luna', 'miz', 'tu'); s.level(t0, .6, 0, 'orilla'); s.chords(range(72, 79), .8)
    s.fire(t0 + .01, s.macro(*[s.hit(n, 1.6, .15, 1.0) for n in C + P_ + ('orilla', 'miz', 'tu')])); ch, la = water(sh, t0, t1, 130, 12, 170, -34, -240, .5, 520, .5); [T.color(t0 + .02, c, red(.35), 0, blend=True) for c in ch]
    # el tresillo de la melodia corre por las perlas del puente y las ventanas contestan
    m = [s.macro(s.hit(P_[i % 4], 1.7, .03, .42), s.hit(C[i % 3], 1.25, .02, .34), ('pulse', ch[i % 3], .95, .02, .34)) for i in range(12)]; i = 0
    for b in range(72, 79):
        for q in pluck(b):
            if (b, q) != (72, 0): s.fire(tq(b, q), m[i % 12])
            i += 1
    # las dos luces, juntas en la misma orilla: laten a la vez
    two = s.macro(s.hit('miz', 1.7, .08, .8), s.hit('tu', 1.7, .08, .8)); [s.fire(tq(b, q) + .015, two) for b in range(72, 79) for q in (0, 8) if (b, q) != (72, 0)]
    # despedida: la ciudad se duerme por barrios y solo quedan ellas dos
    for b, q, n in ((76, 0, 'cityA'), (76, 8, 'pte0'), (77, 0, 'cityC'), (77, 8, 'pte3'), (78, 0, 'cityB'), (78, 0, 'pte1'), (78, 8, 'pte2'), (78, 8, 'orilla')): s.level(tq(b, q), .08, 1.4, n)
    s.level(tq(78, 8), .55, 1.6, 'luna'); s.level(tq(78, 8), .6, 1.6, 'base'); s.drift(t0 + .1, 13.5, 12, 0); return s
def curtain(sh, t0, t1, moves, zl=11):
    """dos bandas negras de cine pegadas a la camara. moves: (t, alto visible tapado en unidades, dur, easing, fuerza). El ancho sobra para cualquier zoom."""
    L, T = sh.L, sh.T; ch = L.channel((0, 0, 0)); up, dn = L.group(), L.group(); la, g = sh.layer(t0, t1, zl=zl, ch=ch, zo=90); H = 420
    la.rect(0, 160 + H / 2, 1500, H, None, gr=up); la.rect(0, -160 - H / 2, 1500, H, None, gr=dn); cur = 0
    for t, h, d, e, r in moves:
        if abs(h - cur) > .3: T.move(t, up, 0, cur - h, d, e, r); T.move(t, dn, 0, h - cur, d, e, r); cur = h
    return g
def cine(sh):
    """apertura: la vista empieza estrecha y se abre de golpe con la primera explosion; en el silencio antes de la segunda se cierra como un ojo."""
    curtain(sh, .06, tq(8) + .6, [(.05, 26, 0, 0, 2), (tq(4), 22, 3.0, 13, 2), (tq(7), 40, .9, 3, 2.4), (tq(7, 12), 54, .40, 2, 2), (tq(8) - .03, -140, .42, 12, 2)])
    curtain(sh, tq(54, 8), tq(56) + .6, [(tq(54, 8) + .02, 20, 1.0, 13, 2), (tq(55), 42, 1.0, 3, 2.4), (tq(55, 12), 58, .40, 2, 2), (tq(56) - .03, -160, .42, 12, 2)])
