"""Escenas 2-5: avenida, concierto, discoteca y tunel."""
from shot import *
def flyby(sh, t0, t1, make, c, fires, life, k=14, n=4, ease=2, rate=3.2, v=.9):
    """cosas que nacen en el punto de fuga y nos adelantan: n copias que se turnan, cada una crece alrededor de c y vuelve a su sitio. Un disparo por golpe."""
    L, T = sh.L, sh.T; ch = L.channel(red(v), blend=True); la, g = sh.layer(t0, t1, zl=-3, ch=ch, zo=32); cen = L.group(); o = la.put(GLOWS, c[0], c[1], .05, .05, (0, 0, 0), gr=cen); o['135'] = '1'; M_ = []
    for i in range(n):
        q = L.group(); make(la, q, c, i); m = L.group(); M_.append(m); T.toggle(max(.05, t0 - .3 - .02 * i), q, False); sh.spawned(m, 1049, k51=q, k56=1); sh.spawned(m, 2067, k51=q, k71=cen, k150=k, k151=k, k10=life, k30=ease, k85=rate); e = round(life + .02, 3); sh.spawned(m, 1049, dly=e, k51=q, k56=0); sh.spawned(m, 2067, dly=round(e + .02, 3), k51=q, k71=cen, k150=k, k151=k, k153=1, k154=1, k10=0)
    for i, t in enumerate(fires):
        if t + life < t1: sh.fire(t, M_[i % n])
    return ch
def s2(sh):
    L, T = sh.L, sh.T; L.strip([794, 795], keep=lambda o: 815 in groups(o)); tm = 48 * BEAT; rnd = random.Random(22)
    a = Shot(sh, 'av_a', 32 * BEAT, tm, u=1.06, on=.5); b = Shot(sh, 'av_b', tm, 64 * BEAT, u=1.06, on=.5); sh.whip(a, b, tm, 1)
    for s, bars in ((a, range(8, 12)), (b, range(12, 16))):
        s.level(s.t0, .85, 0, 'cars'); s.level(s.t0, .42, 0, 'neon'); s.lv['base'] = .84; s.chords(bars)
        k1, k2 = s.macro(s.hit('lampA', 1.35, .04, .40), s.hit('base', 1.32, .03, .34), stage(47, 1.22), stage(61, 1.22)), s.macro(s.hit('lampB', 1.35, .04, .40), s.hit('base', 1.24, .03, .34), stage(47, 1.16), stage(61, 1.16)); cl = s.macro(s.hit('neon', 1.55, .05, .42)); ha = s.macro(s.hit('cars', 1.55, .02, .16)); st = s.macro(s.hit('neon', 1.15, .02, .20))
        for r in bars:
            for i, q in enumerate(kick(r)): s.fire(tq(r, q), k1 if i % 2 == 0 else k2)
        s.pattern(bars, clap, cl); s.pattern(bars, hat, ha); s.pattern(bars, stab, st)
    # golpe de entrada: todo encendido, la camara avanza por la avenida
    a.fire(a.t0 + .01, a.macro(*[a.hit(n, 1.7, .10, .7) for n in ('lampA', 'lampB', 'neon', 'cars')])); a.dolly(a.t0 + .02, tm - a.t0, .04, .15, 0, -28); b.fire(tm + .02, b.macro(*[b.hit(n, 1.5, .06, .5) for n in ('lampA', 'lampB', 'neon', 'cars')])); b.drift(tm + .3, 64 * BEAT - tm - .3, -14, 5)
    # plano 2: vamos dentro de otro coche: gotas brillantes en el cristal que tiemblan con los platillos
    cd = L.channel(red(.8), blend=True); li, g = sh.layer(tm, 64 * BEAT, zl=-3, ch=cd, zo=22)
    for i in range(54):
        x, y = rnd.uniform(-380, 380), rnd.uniform(-205, 205); r = rnd.choice([1.8, 2.2, 2.6, 3.4, 4.6]); li.glow(x, y - r * .45, r * 1.25, r * .75, dim(ICE, .62)); li.glow(x + r * .1, y + r * .1, r * 1.3, r * 1.4, dim(AZURE, .30))
        if r > 3: li.glow(x - r * .3, y + r * .55, r * .36, r * .36, dim(ICE, .75))
    b.pattern(range(12, 16), hat, sh.macro([('pulse', cd, 1.5, .02, .22)]))
    # farolas y sus reflejos: nos adelantan por los dos lados, un par por golpe
    def lamps(la, q, c, i):
        for sg in (-1, 1):
            la.glow(c[0] + sg * 17, c[1] + 11, 3.6, 1.7, (.72, .88, 1), gr=q); la.glow(c[0] + sg * 17, c[1] + 11, 7.5, 4.6, (.12, .36, 1), gr=q); la.glow(c[0] + sg * 14, c[1] - 9, 1.0, 7.5, (.16, .40, 1), gr=q)
    flyby(sh, a.t0, tm - .1, lamps, (0, -28), [tq(r, q) - .02 for r in range(8, 12) for q in kick(r)], 1.30, k=22, n=4, rate=2.4)
    # lluvia fina delante
    ch = L.channel(red(.8), blend=True)
    for s0, s1 in ((32 * BEAT, 64 * BEAT),):
        la, g = sh.layer(s0, s1, zl=-3, ch=ch, zo=28); g2 = L.group(); rainfall(la.sub(add=[g2]), rnd, 44, 860, 900, None, slant=.14, ln=(16, 34), k=.34); per = .62
        sh.loop(s0 + .02, s1, lambda q: (sh.spawned(q, 901, k51=g2, k28=-58, k29=-415, k10=per), sh.spawned(q, 901, dly=per + .01, k51=g2, k28=58, k29=415, k10=0)), per + .02)
    return a, b
def s3(sh):
    L, T = sh.L, sh.T; crowd = set(range(1806, 1814)); boss = set(range(1326, 1400)); L.strip([1306, 1307, 1323], keep=lambda o: crowd.intersection(groups(o)) or boss.intersection(groups(o))); tm = 80 * BEAT; t1 = 96 * BEAT
    a = Shot(sh, 'con_a', 64 * BEAT, tm, u=1.06, on=.35, sep=('ceg',)); b = Shot(sh, 'con_b', tm, t1, u=1.06, on=.35, sep=('ceg',)); sh.whip(a, b, tm, -1)
    for s, bars in ((a, range(16, 20)), (b, range(20, 24))):
        two = s is a; s.lv['base'] = .84; s.level(s.t0, 0, 0, 'ceg'); s.show('ceg', (s.t0, s.t0 + 1.0), (tq(bars[-1], 12) - .02, s.t1 - .03)); s.chords(bars); led = ('led1', 'led2', 'led3') if two else ('led1',); s.level(s.t0, .55, 0, *led)
        k1 = s.macro(s.hit('base', 1.30, .03, .34), s.hit('barA', 1.35, .05, .44), s.hit('suelo', 1.5, .03, .36), s.hit(led[0], 1.55, .04, .34), stage(82, 1.25)); k2 = s.macro(s.hit('base', 1.22, .03, .32), s.hit('barB', 1.35, .05, .44), s.hit('suelo', 1.2, .03, .32), s.hit(led[0], 1.35, .04, .34), stage(82, 1.18)); cl = s.macro(s.hit(led[-1] if not two else 'led2', 1.8, .05, .36)); ha = s.macro(s.hit(led[-1], 1.5, .02, .14))
        for r in bars:
            for i, q in enumerate(kick(r)): s.fire(tq(r, q), k1 if i % 2 == 0 else k2)
        s.pattern(bars, clap, cl); s.pattern(bars, hat, ha)
        bl = s.macro(s.hit('ceg', 1.25, .05, .85)); s.fire(s.t0 + .01, bl); s.fire(tq(bars[-1], 12), s.macro(s.hit('ceg', .8, .03, .35)))
    a.drift(a.t0 + .05, tm - a.t0, 14, -4); b.drift(tm + .3, t1 - tm - .3, 16, 0)
    # cabezas moviles: los focos del techo barren la sala, un barrido por medio compas, y se abren en las palmas
    for s, bars, P in ((a, range(16, 20), ((-199, 92, -14), (-150, 92, 10), (-104, 92, -8), (104, 92, 9), (150, 92, -11), (199, 92, 15))), (b, range(20, 24), ((-222, 142, -12), (-105, 107, 9), (-13, 75, -10), (56, 55, 12)))):
        ch = L.channel(red(.42), blend=True); la, g = sh.layer(s.t0, s.t1, zl=-3, ch=ch, zo=20); mv = [L.group(), L.group()]
        for i, (x, y, an) in enumerate(P):
            q = L.group(); c = L.group(); o = la.put(SOLID, x, y, .05, .05, (0, 0, 0), gr=c); o['135'] = '1'; d = math.radians(-90 + an); [la.glow(x + math.cos(d) * l_, y + math.sin(d) * l_, a_, b_, c_, rot=-(-90 + an), gr=q) for l_, a_, b_, c_ in ((92, 120, 17, (.12, .36, .95)), (66, 86, 6.5, (.34, .60, 1)))]; la.glow(x, y, 11, 11, (.7, .86, 1), gr=q); w = 30 * (1 if i % 2 else -1)
            for j in (0, 1): sh.spawned(mv[j], 1346, k51=q, k71=c, k68=w if j == 0 else -w, k10=round(BAR / 2 - .03, 3), k30=13, k85=2)
        n = 0
        for r in bars:
            for q_ in (0, 8): sh.fire(max(s.t0 + .03, tq(r, q_)), mv[n % 2]); n += 1
        s.pattern(bars, clap, sh.macro([('pulse', ch, 1.25, .04, .40)]))
    return a, b
def s4(sh):
    L, T = sh.L, sh.T; L.strip([1835, 1836], keep=lambda o: 2248 in groups(o)); tm = 112 * BEAT; t1 = 128 * BEAT
    a = Shot(sh, 'club_a', 96 * BEAT, tm, u=1.05, on=.35); b = Shot(sh, 'club_b', tm, t1, u=1.05, on=.35); sh.whip(a, b, tm, 1)
    a.level(a.t0, .55, 0, 'haz', 'bola'); b.level(tm, .55, 0, 'haz', 'bolaA', 'bolaB'); A, B = range(24, 28), range(28, 32); a.lv['base'] = b.lv['base'] = .86; a.chords(A); b.chords(B)
    # pista: cada golpe enciende un tercio distinto de las baldosas; palmas en las paredes; platillos en los espejos
    ks = [a.macro(a.hit('base', 1.28, .03, .34), a.hit(f'piso{i}', 1.6, .05, .46), a.hit('muroA' if i % 2 else 'muroB', .95, .03, .3)) for i in range(3)]; n = 0
    for r in A:
        for q in kick(r): a.fire(tq(r, q), ks[n % 3]); n += 1
    a.pattern(A, clap, a.macro(a.hit('muroA', 1.5, .05, .42), a.hit('muroB', 1.5, .05, .42), a.hit('haz', 1.3, .05, .5))); a.pattern(A, hat, a.macro(a.hit('bola', 1.9, .02, .20))); a.pattern(A, stab, a.macro(a.hit('piso1', .9, .02, .18)))
    k1, k2 = b.macro(b.hit('base', 1.28, .03, .34), b.hit('bolaA', 1.7, .04, .42), b.hit('muroA', 1.4, .04, .4)), b.macro(b.hit('base', 1.22, .03, .34), b.hit('bolaB', 1.7, .04, .42), b.hit('muroB', 1.4, .04, .4))
    for r in B:
        for i, q in enumerate(kick(r)): b.fire(tq(r, q), k1 if i % 2 == 0 else k2)
    b.pattern(B, clap, b.macro(b.hit('haz', 1.45, .05, .5))); b.pattern(B, hat, b.macro(b.hit('bolaA', 1.35, .02, .14))); a.drift(a.t0 + .05, tm - a.t0, -12, 0); b.drift(tm + .3, t1 - tm - .3, 12, 6)
    # reflejos de la bola: motas de luz que recorren la sala en dos capas
    rnd = random.Random(4); c1, c2 = L.channel(red(.7), blend=True), L.channel(red(.7), blend=True); la, g = sh.layer(a.t0, t1, zl=-3, ch=c1, zo=30); g1, g2 = L.group(), L.group()
    for i in range(70):
        q = i % 2; x, y = rnd.uniform(-700, 700), rnd.uniform(-190, 200); r = rnd.uniform(3.5, 7.5); la.glow(x, y, r * 1.5, r * .9, dim(mix(AZURE, ICE, rnd.random()), rnd.uniform(.25, .6)), rot=rnd.uniform(-14, 14), ch=(c1, c2)[q], gr=(g1, g2)[q])
    T.move(a.t0, g1, 330, 0, t1 - a.t0); T.move(a.t0, g2, -330, 0, t1 - a.t0); m1, m2 = sh.macro([('pulse', c1, 1.6, .02, .22)]), sh.macro([('pulse', c2, 1.6, .02, .22)])
    for r in range(24, 32):
        for i, q in enumerate(hat(r)): sh.fire(tq(r, q), m1 if i % 2 == 0 else m2)
    return a, b
def s5(sh):
    L, T = sh.L, sh.T; L.strip([2408, 2409], keep=lambda o: 3305 in groups(o)); tm = 144 * BEAT; t1 = 160 * BEAT
    a = Shot(sh, 'tun_a', 128 * BEAT, tm, u=1.24, on=.22, dy=8); b = Shot(sh, 'tun_b', tm, t1, u=1.24, on=.22, dy=0); sh.whip(a, b, tm, -1)
    for s, bars, c in ((a, range(32, 36), (0, 20)), (b, range(36, 40), (-45, -12))):
        s.level(s.t0, .45, 0, 'techo'); s.level(s.t0, .85, 0, 'coche'); s.lv['base'] = .80; s.chords(bars)
        # velocidad: los arcos se encienden del fondo hacia nosotros, uno por semicorchea; con cada golpe pasa una ola
        run = s.L.group()
        for i, n in enumerate(('arco3', 'arco2', 'arco1', 'arco0')):
            r = red(1.15 + .18 * i); sh.spawned(run, 1006, dly=round(i * BEAT / 4, 3), k51=s.c[n], k45=0, k46=.03, k47=.26 + .05 * i, k7=int(r[0] * 255), k8=0, k9=0)
        sh.spawned(run, 1006, k51=s.cb, k45=0, k46=.03, k47=.32, k7=int(red(1.26)[0] * 255), k8=0, k9=0); cl = s.macro(s.hit('techo', 1.7, .04, .34)); ha = s.macro(s.hit('coche', 1.6, .02, .15))
        for r in bars:
            if r < 39: s.pattern([r], kick, run); s.pattern([r], clap, cl); s.pattern([r], hat, ha)
        s.fire(s.t0 + .01, s.macro(*[s.hit(n, 1.7, .08, .6) for n in ('arco0', 'arco1', 'arco2', 'arco3', 'techo')])); s.dolly(s.t0 + .02, s.t1 - s.t0, .10, .10, *c)
    # compas 39: se apaga el tunel tramo a tramo y solo quedan las luces rosas de Miz
    for i, n in enumerate(('arco0', 'arco1', 'arco2', 'arco3')): b.level(tq(39, 2 + i * 2), 0, .18, n)
    b.level(tq(39, 7), .06, .25, 'techo'); b.level(tq(39, 8), .35, .5, 'base'); b.level(tq(39, 8), 1.5, .8, 'coche')
    # arcos de luz: nacen al fondo con cada bombo y pasan por encima de nosotros dos tiempos despues
    for s, bars, c in ((a, range(32, 36), (0, 24)), (b, range(36, 39), (-45, -12))):
        def arch(la, q, c_, i):                                    # neon de verdad: halo ancho, nucleo fino y puntas que se disuelven en el suelo mojado
            R = 21; h, n_ = ((.13, .42, 1), (.66, .86, 1)) if i % 4 else ((1, .13, .46), (1, .66, .84)); st = 11
            for a_ in range(-32, 213, st):
                w = min(1, (a_ + 41) / 34, (221 - a_) / 34); x, y = c_[0] + R * math.cos(math.radians(a_)), c_[1] + R * math.sin(math.radians(a_)); L_ = R * math.radians(st); t_ = 90 - a_
                la.put(GLOW, x, y, L_ * 1.25 / 30, 2.1 / 30, dim(h, .62 * w), rot=t_, gr=q); la.put(GLOW, x, y, L_ * 1.15 / 30, .74 / 30, dim(n_, .95 * w), rot=t_, gr=q)
            for sx in (-1, 1): la.put(GLOW, c_[0] + sx * R * .80, c_[1] - R * .98, 1.1 / 30, R * .34 / 30, dim(h, .42), gr=q)      # reflejo en el suelo
        flyby(sh, s.t0, s.t1, arch, c, [tq(r, q) + .01 for r in bars for q in kick(r)], round(2 * BEAT - .02, 3), k=17, n=4, rate=2.8, v=1.75)
    # estelas que pasan junto a la camara
    rnd = random.Random(5); ch = L.channel(red(.75), blend=True); la, g = sh.layer(a.t0, tq(39, 6), zl=-3, ch=ch, zo=30); G = [L.group() for _ in range(3)]; c = L.group(); la.put(GLOWS, 0, 10, .05, .05, (0, 0, 0), gr=c)
    for i in range(48):
        an = rnd.uniform(0, 360); ca, sa = math.cos(math.radians(an)), math.sin(math.radians(an)); r = rnd.uniform(70, 120); ln = r * .30; la.glow(ca * r, 10 + sa * r * .62, ln, 1.1, dim(mix(AZURE, ICE, rnd.random()), rnd.uniform(.35, .8)), rot=-math.degrees(math.atan2(sa * .62, ca)), gr=G[i % 3])
    per = 1.2
    for i, q in enumerate(G):
        def acts(z, q=q): sh.spawned(z, 2067, k51=q, k71=c, k150=7, k151=7, k10=per, k30=2, k85=2.2); sh.spawned(z, 2067, dly=per + .02, k51=q, k71=c, k150=7, k151=7, k153=1, k154=1, k10=0)
        sh.loop(a.t0 + .03 + i * per / 3, tq(39, 6), acts, per + .05)
    return a, b
