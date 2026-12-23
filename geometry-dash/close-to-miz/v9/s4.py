"""S4 · 45.75-60.95 s · club de espejos: arcos de luz, haces de la bola, columnas que caminan al ritmo, suelo negro brillante."""
from parts import *
from cam import cam
ART = 1835; P0 = 1836; BX, BY = 105.1, 70.0; HZ = 6
def build(L, T):
    rnd = random.Random(44); t0, t1 = 96 * BEAT, 128 * BEAT; px, cx, cy, z, r = cam(45.75)
    red = lambda v: (v, 0, 0)
    ch = {k: L.channel(red(v), True, 1, 's4_' + k) for k, v in (('sky', .50), ('ball', .55), ('ray', .42), ('fog', .5), ('bok', .5))}
    ar = [L.channel(red(.20), True, 1, f's4_ar{i}') for i in range(4)]; co = [L.channel(red(.10), True, 1, f's4_co{i}') for i in range(4)]
    N = L.channel(red(1), False, 1, 's4_n'); VG = L.channel((0, 0, 0), False, 1, 's4_vig')
    PC = plane(L, T, t0, t1, .74, 's4col', 1); PP = plane(L, T, t0, t1, .90, 's4ppl', 1); PB = plane(L, T, t0, t1, .30, 's4bok', 1)
    B = Lay(L, (cx, cy), [ART])
    sky = B.sub(add=P0, zl=-5, zo=-60, ch=ch['sky'])
    sky.glow(BX, HZ + 40, 330, 150, dim(BLUE, .72)); sky.glow(BX, HZ, 430, 34, dim(AZURE, .85)); sky.glow(BX, HZ + 10, 230, 90, dim(AZURE, .45)); sky.glow(-240, HZ + 20, 220, 120, dim(DEEP, .9))
    # --- arcos de luz y su reflejo en el suelo
    for i, R in enumerate((132, 172, 218, 272)):
        c = (AZURE, BLUE, AZURE, VIO)[i]; la = B.sub(add=P0, zl=-5, zo=-40 - i, ch=ar[i])
        ring(la, BX, HZ, R, dim(c, 1.0), parts=(0, 1)); ring(la, BX, HZ, R * .965, dim(mix(c, (1, 1, 1), .5), .55), parts=(0, 1))
        ring(la, BX, HZ - 1, R, dim(c, .34), ry=R * .62, parts=(2, 3))
        for s in (-1, 1): la.glow(BX + s * R, HZ - 6, 9, 60, dim(c, .55)); la.glow(BX + s * R * .97, HZ + 20, 26, 60, dim(c, .28))
    # --- haces suaves que salen de la bola y giran
    g = L.group('s4rays'); c = L.group('s4rayc'); ra = B.sub(add=P0, zl=-5, zo=-20, ch=ch['ray']); ra.put(SOLID, BX, BY, .1, .1, (0, 0, 0), gr=c)
    for i in range(12):
        a = i * 30 + (7 if i % 2 else -5); col = (AZURE, ICE, BLUE, CYAN)[i % 4]; cone(ra, BX, BY, a, 380 if i % 2 else 300, 15 if i % 2 else 9, 3.4, col, k=1.15, n=3 if i % 2 else 1, gr=g)
    T.rot(t0, g, c, 300, t1 - t0, 0); T.at(1007, t0 - .4, k51=g, k35=1, k10=0)
    gl = B.sub(add=P0, zl=-5, zo=-15, ch=ch['ball']); gl.glow(BX, BY, 150, 150, dim(BLUE, .85)); gl.glow(BX, BY, 96, 96, dim(AZURE, .85)); gl.glow(BX, BY, 330, 7, dim(ICE, .65))
    rf = B.sub(add=P0, zl=-3, zo=-20, ch=ch['ball']); rf.glow(BX, -78, 40, 92, dim(AZURE, .60)); rf.glow(BX, -70, 15, 86, dim(ICE, .50))
    for i in range(6): rf.glow(BX + rnd.uniform(-6, 6), -18 - i * 23, 26 + i * 9, 1.5 + i * .35, dim(ICE, .55 - i * .05))
    # --- columnas de luz que caminan con el ritmo + charco en el suelo
    x = -420; i = 0
    while x < 420 + 5890 * .26:
        k = co[i % 4]; c = (AZURE, CYAN, BLUE, ICE)[i % 4]; q = B.sub(add=PC, zl=-5, zo=-12, ch=k)
        q.glow(x, 150, 34, 190, dim(c, .95)); q.glow(x, 158, 13, 176, dim(mix(c, (1, 1, 1), .5), .85)); q.glow(x, 178, 52, 26, dim(mix(AZURE, ICE, .25), .95))
        q2 = B.sub(add=PC, zl=-3, zo=-15, ch=k); q2.glow(x, -34, 58, 13, dim(c, 1)); q2.glow(x, -34, 30, 7, dim(ICE, .9)); q2.glow(x, -74, 22, 46, dim(c, .55))
        x += 104; i += 1
    # --- publico a contraluz junto al horizonte
    pg = [L.group(f's4p{i}') for i in range(3)]
    x = -350
    while x < 350 + 5890 * .10:
        i = rnd.randrange(3); h = rnd.uniform(17, 24)
        if abs(x - BX) > 46 or True: person(B.sub(add=[PP, pg[i]], zl=-5, zo=6 + i, ch=N), rnd, x, -10, h, (.004, .010, .040))
        x += rnd.uniform(8, 15)
    for b in range(96, 128):
        for i in range(3):
            t = (b + i * .08) * BEAT; k = 1 if (b + i) % 2 else .6; T.move(t, pg[i], 0, 3.4 * k, .14, 3, 2); T.move(t + .15, pg[i], 0, -3.4 * k, .16, 2, 2)
    # --- cabina del DJ bajo la bola
    dj = B.sub(add=PP, zl=-5, zo=10, ch=N); fg = B.sub(add=P0, zl=-3, zo=-25, ch=ch['fog'])
    for q in range(6): fg.glow(-300 + q * 125, HZ - 8 + rnd.uniform(-4, 6), 110, 24, dim(rnd.choice([AZURE, BLUE]), .60))
    # --- luces desenfocadas cerca de la camara
    x = -300
    while x < 300 + 5890 * .70:
        r = rnd.uniform(16, 34); y = rnd.choice([rnd.uniform(80, 160), rnd.uniform(-160, -90)]); q = B.sub(add=PB, zl=-1, zo=-40, ch=ch['bok']); cc = rnd.choice([AZURE, BLUE, AZURE, VIO, BLUE])
        q.disc(x, y, r, dim(cc, .20)); q.glow(x, y, r * 1.5, r * 1.5, dim(cc, .26)); x += rnd.uniform(150, 260)
    vignette(B.sub(add=P0, zl=5, zo=90, ch=VG), 700, 400, th=70, bh=70, side=84)
    # --- pulsos
    for b in range(96, 128):
        t = b * BEAT; hot = b >= 112
        T.pulse(t, ch['sky'], (.95, .05, .05) if b % 2 else (.78, 0, 0), 0, .03, .42); T.pulse(t, ch['ball'], (1, .10, .10), 0, .03, .40); T.pulse(t, ch['ray'], (.80, .03, .03) if b % 2 else (.62, 0, 0), 0, .03, .40)
        for i in range(4): T.pulse(t + i * .055, ar[i], (1, .12, .12) if b % 2 or hot else (.8, 0, 0), 0, .03, .36)
        for q in range(2 if hot else 1): T.pulse(t + q * BEAT / 2, co[(b * (2 if hot else 1) + q) % 4], (1, .06, .06), 0, .05, .44 if not hot else .30)
    return ch
def patch(L):
    out = []
    drop = set(range(1852, 1861)) | {1880}
    for o in L.objs:
        g = set(groups(o)); i = o['1']
        if ART in g:
            c = int(f(o, 21, 1004))
            if g & drop: continue                                     # techo de lunares y lineas de rayas
            if c == 94 or (c == 97) or (c == 92 and o['1'] == '1888'): continue   # haces duros, vineta y brillo viejos
        out.append(o)
    L.objs = out
    for c in (87, 88, 89, 90): L.chan[c]['1'] = '62'                  # la pista en reposo queda casi negra
    for o in L.objs:
        if o['1'] == '1006' and o.get('52') != '1' and int(f(o, 51)) in (87, 88, 89, 90): o['7'], o['8'], o['9'] = '255', '96', '96'
        if o['1'] == '899' and int(f(o, 23)) in (87, 88, 89, 90):
            for k in '789': o[k] = str(int(f(o, k) * .24))
        if o['1'] == '2903' and o.get('208') != '1' and o.get('209') in ('246', '247'):
            a, b = (((.001, .003, .012), (.008, .030, .14)) if o['209'] == '246' else ((.004, .014, .062), (.0, .002, .008)))
            o['43'] = hsv_from_red(a); o['44'] = hsv_from_red(b)
