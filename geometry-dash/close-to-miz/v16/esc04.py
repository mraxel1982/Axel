"""esc04.py: el aeropuerto (30.5-38.1 s). Sala de espera con ventanal: bancas de metal, maletas, banda de equipaje, y el escaner de metales que cambia de rojo a verde cuando pasa el cubo."""
from gente17 import *
from esc03 import mz_
def aeropuerto(sh, cam, M):
    L, T = sh.L, sh.T; X = lambda b: L.x(Bt(b)); t0, t1 = Bt(64) - .02, Bt(80) - .02; Y0 = 270; sh.velo(t0, .16, .30, (.96, .95, .92), 1.); cam.z(Bt(65), 1.0, .8, 1, 2); cam.y(t0 - .02, Y0 + 130, 0)
    lu = Lugar(sh, cam, 'aeropuerto', t0, t1); J = Juego(lu, M); r = lu.rnd
    # ---- afuera
    s0 = Plano(lu, 0, -5, -990); s0.imagen('a_cielo', poco=.3, ancho=0); k = s0.tinta(-964)
    for x, y, rx, ry, dx in ((-190, 116, 90, 12, 40), (120, 134, 110, 13, 30), (300, 84, 80, 9, 50)): g = L.group(); q = k.sub(gr=[g]); [q.la.glow(x + a * rx, y + b * ry, rx * c, ry * d, (1, .97, .92), ch=lu.ve(.42), zo=-963, gr=q.gr, hd=j == 2) for j, (a, b, c, d) in enumerate(((0, 0, 1, 1), (.6, .7, .7, .8), (-.7, -.5, .6, .7)))]; T.move(t0 + .03, g, dx, 0, round(t1 - t0, 2))
    p = Plano(lu, .33, -5, -900); w = (L.x(t1) - L.x(t0)) * .33 / 2 + 370; tf = lambda c, q: ((.70, .70, .69) if q[2] < 322 else (.60, .44, .17)) if max(c) < .12 and 180 < q[2] < 300 and (q[0] == 1 or q[3] < 40) else c
    for x in (-460, 440):
        p.imagen('a_fondo', x, 6, ancho=220, poco=.45, tono=tf); k = p.tinta(-640)
        for a, b, c, d in ((4, 76, 272, 330), (166, 212, 254, 296), (248, 344, 268, 296), (364, 436, 252, 296), (474, 566, 259, 296), (588, 656, 276, 296), (742, 804, 268, 330), (862, 934, 255, 330), (974, 1052, 263, 296), (1084, 1186, 276, 296), (1212, 1342, 260, 296), (1354, 1434, 270, 296), (1556, 1616, 279, 330)):
            [k.la.rect(x + ((a + b) / 2 - 810) / 1.8, 6 - (c + 9 + j * 15 - 297) / 1.8, (b - a) * .86 / 1.8, 3., (.50, .58, .66), zo=-640, gr=k.gr, hd=j == 2) for j in range(3) if c + 9 + j * 15 < d - 6]
    # un avion chiquito que despega al fondo y un carrito de equipaje
    k = Plano(lu, .10, -5, -950).tinta(-950); g = L.group(); q = k.sub(gr=[g]); x, y = -300, 20; q.la.disc(x, y, 15, (.93, .93, .92), ry=2.1, zo=-949, gr=q.gr); q.la.disc(x, y - .9, 14, (.62, .64, .68), ry=1.0, zo=-948, gr=q.gr); q.la.tri((x - 14, y + .5), (x - 9, y + 1), (x - 14.5, y + 7), (.72, .16, .12), zo=-948, gr=q.gr); q.la.tri((x + 3, y - 1), (x - 4, y - 1), (x - 9, y - 4), (.55, .57, .60), zo=-947, gr=q.gr); T.move(t0 + .2, g, 520, 92, round(t1 - t0 - .3, 2), 3, 2)
    k = Plano(lu, .36, -5, -820).tinta(-820); g = L.group(); q = k.sub(gr=[g]); x, y = -330, -30
    for i in range(4): c = ((.88, .56, .06), (.52, .54, .56), (.52, .54, .56), (.52, .54, .56))[i]; a = x - i * 27; q.la.rect(a, y + 6, 22, 9 if i else 12, c, zo=-818, gr=q.gr); q.la.rect(a, y + (13 if i else 15), 23, 1.6, sc_(c, .6), zo=-817, gr=q.gr); [q.la.disc(a + u, y + .5, 2.6, (.07, .07, .07), zo=-816, gr=q.gr) for u in (-7, 7)]; q.la.rect(a + 4, y + 7, 7, 5, ((.20, .30, .38), (.50, .16, .12), (.20, .30, .44), (.56, .44, .20))[i], zo=-816, gr=q.gr, hd=True)
    T.move(t0 + .1, g, 620, 0, round(t1 - t0 - .2, 2))
    # ---- la sala: ventanal, columnas, pantallas (se repite cada tres columnas)
    p = Plano(lu, .77, -3, -700, ky=.4); P_ = 36 * 30 * 30 / 39.; w = (L.x(t1) - L.x(t0)) * p.q / 2 + 380; m = int(w / P_ + .5); k = p.tinta(-690); gs = [L.group() for _ in range(4)]; al = lambda px: 165 - px / 1.9
    for i in range(-m, m + 1): p.imagen('a_techo', i * P_, al(99.5), z=-640, ancho=210, poco=.45); p.imagen('a_zocalo', i * P_, al(552.5), z=-640, ancho=210, poco=.45)
    k.la.rect(0, 167, 2 * w + 40, 60, (.20, .13, .09), zo=-645, gr=k.gr) if w < 200 else [k.la.rect(-w + 210 + j * 420, 167, 420.5, 60, (.20, .13, .09), zo=-645, gr=k.gr) for j in range(int(2 * w / 420) + 1)]
    LU_, SO = (.80, .80, .78), (.42, .43, .43); W3 = P_ / 3
    for i in range(-3 * m - 1, 3 * m + 2):
        x = i * W3
        if p.visto(x - W3 / 2 - 60, x + W3 / 2 + 60)[0] is None: continue
        p.imagen('a_col', x, al(312), z=-660, ancho=0, poco=.5); k.la.rect(x - 7.6, al(312), 1.8, 178, (.80, .76, .70), zo=-630, gr=k.gr, hd=True); k.la.rect(x + 7.4, al(312), 2.6, 178, (.26, .25, .24), zo=-630, gr=k.gr, hd=True)
        for j in (1, 2, 3): a = x + j * W3 / 4; k.la.rect(a, al(312), 4.2, 178, SO, zo=-689, gr=k.gr); k.la.rect(a - .7, al(312), 2.0, 178, LU_, zo=-688, gr=k.gr)
        for px in (250, 363): k.la.rect(x + W3 / 2, al(px), W3 + .5, 3.6, SO, zo=-691, gr=k.gr); k.la.rect(x + W3 / 2, al(px) + .6, W3 + .5, 1.7, LU_, zo=-687, gr=k.gr)
        for a in (-29, 27): k.la.rect(x + a, 79, .9, 30, (.52, .52, .52), zo=-629, gr=k.gr)
        k.la.rect(x - 1, 52, 80, 26, (.05, .055, .065), zo=-628, gr=k.gr); k.la.rect(x - 1, 52, 76, 22, (.05, .13, .24), zo=-627, gr=k.gr); k.la.put(LIN, x - 1, 52, 76 / 30, 22 / 30, (.16, .34, .54), zo=-626, gr=k.gr, ch=lu.ve(.42), hd=True)
        for j in range(4): c = ((1, .72, .22), (.86, .90, .94), (.86, .90, .94), (.30, .94, .46))[(j + i) % 4]; y = 59.6 - j * 4.9; q = [gs[(i + j) % 4]]; k.la.rect(x - 24 + 0, y, 24 + (i * 7 + j * 5) % 11, 1.9, c, zo=-625, gr=k.gr + q); k.la.rect(x + 9, y, 9, 1.9, (.86, .90, .94), zo=-625, gr=k.gr, hd=True); k.la.rect(x + 27, y, 12, 1.9, c, zo=-625, gr=k.gr)
        [k.la.put(LIN, x + a * W3, -20, 30 / 30, 250 / 30, (1, .95, .82), rx=0, ry=0, rot=24, ch=lu.ve(.18), zo=-600, gr=k.gr, hd=True) for a in (.32, .62)]
    for i, g in enumerate(gs): f = i * .238; ciclo(lu, 3.80952, [(f * 4, 1007, alf_(g, .12, .05)), (f * 4 + .24, 1007, alf_(g, 1, .05))])
    # ---- gente que va y viene
    pg = Plano(lu, .86, -1, -600); k = pg.tinta(-600); w = (L.x(t1) - L.x(t0)) * pg.q / 2; n = 9
    for i in range(n):
        x = -w - 120 + (i + .5) * (2 * w + 300) / n; d = 1 if i % 3 else -1; g = L.group(); vel = 46 if d > 0 else -46; ta, tb = pg.visto(x - 60, x + 60)
        if ta is None: continue
        dur = tb - ta; k.z = -600 + i * 24; Persona(lu, k, x - vel * dur / 2, -104, 54 + i % 3 * 3, 'camina', seed=i, dir=d, t0=max(t0 + .02, ta - .1), t1=min(t1, tb + .1), fase=i * .13, maleta=((.60, .10, .08), None, (.12, .22, .34), (.70, .48, .10))[i % 4], gr=[g]); T.move(max(t0 + .02, ta), g, vel * dur, 0, round(dur, 2))
    # ---- piso
    x = X(64) - 420; i = 0
    while x < X(80) + 420: J.cosa('a_piso', x + 180, Y0, -400 + i % 2, poco=.5); x += 360; i += 1
    J.solido(X(64) - 420, X(80) + 420, Y0 - 60, Y0); P = lambda b, w=83: X(b) + w; k = J.p.tinta(-392)
    def mal(x, w=11, h=27, y=Y0): J.cosa('a_maleta', x, y, -240); J.mortal(x - w, x + w, y + 3, y + h)
    def moj(x, y=Y0): J.cosa('a_mojado', x, y, -238); J.mortal(x - 6, x + 6, y + 3, y + 26)
    def banca(x, n): w = n * 11.25; J.cosa('a_sillas%d' % n, x, Y0, -300); J.solido(x - w, x + w, Y0 + 18, Y0 + 30)
    def sombra(x, w): k.la.glow(x, Y0 - 2, w, 5, (.20, .19, .18), ch=lu.ve(.42), zo=-393, gr=k.gr); k.la.put(LIN, x, Y0 - 12, 20 / 30, w * 1.7 / 30, (.42, .42, .42), rot=90, ch=lu.ve(.18), zo=-393, gr=k.gr, hd=True)
    mal(P(65)); a = llega(L, 66, 30) - 26; banca(a + 67.5, 6); b = a + 135; assert X(67) < b - 4, (X(67), b)
    moj(b + 40); c = llega(L, 67) - 40; banca(c + 45, 4) ; J.mortal(b + 20, b + 60, Y0 + 3, Y0 + 14)
    J.cosa('a_carrito', P(68, 128), Y0, -242); J.mortal(P(68, 128) - 26, P(68, 128) + 30, Y0 + 3, Y0 + 20)
    # banda de equipaje: maletas que viajan; doble salto con orbe
    (ox, oh), z = doble(L, 69.5, 70, 30); J.cosa('a_pila', X(69.5) + 98, Y0, -241); J.mortal(X(69.5) + 98 - 30, X(69.5) + 98 + 30, Y0 + 3, Y0 + 30); J.orbe(ox, Y0 + 15 + oh); w3 = 480; [J.cosa('a_banda', z - 40 + 80 + i * 160, Y0, -290 + i) for i in range(3)]; J.solido(z - 40, z - 40 + w3, Y0 + 14, Y0 + 30); fin = z - 40 + w3
    mal(X(72) + 83, y=Y0 + 30); xp = X(73) + 4; J.pad(xp, Y0 + 30); k2 = J.p.tinta(-236); k2.la.rect(xp, Y0 + 31.6, 34, 3.6, (.86, .56, .06), zo=-236, gr=k2.gr); [k2.la.put(TRI, xp + u, Y0 + 31.6, 5 / 30, 3.4 / 30, (.08, .07, .06), zo=-235, gr=k2.gr) for u in (-11, 0, 11)]; halo(lu, k2, xp, Y0 + 38, 34, 16, (1, .74, .24), .42)
    lu.fin = fin; print('banda hasta', round(fin - X(74)), 'salto', round(xp - fin))
    # escaner
    xs = X(75.5) + 60; J.cosa('a_arco', xs, Y0, -310); q = J.p.tinta(-300); gr_, gv = L.group(), L.group(); T.alpha(t0 + .02, gv, 0, 0); tt = Bt(75.5) + .12; T.alpha(tt, gr_, 0, .06); T.alpha(tt, gv, 1, .06)
    for g, c in ((gr_, (1, .14, .08)), (gv, (.14, 1, .34))):
        kk = q.sub(gr=[g]); [kk.la.rect(xs + sg * 40.5, Y0 + 14 + j * 8.6, 7, 6, c, zo=-298, gr=kk.gr) for sg in (-1, 1) for j in range(10)]; [halo(lu, kk, xs + sg * 40.5, Y0 + 54, 26, 62, c, .42) for sg in (-1, 1)]; halo(lu, kk, xs, Y0 + 60, 70, 74, c, .18); kk.la.rect(xs, Y0 + 114.5, 54, 11, sc_(c, .35), zo=-299, gr=kk.gr); kk.la.put(LIN, xs, Y0 - 12, 26 / 30, 100 / 30, c, rot=90, ch=lu.ve(.30), zo=-298, gr=kk.gr)
        if c[0] > .5: [kk.la.rect(xs, Y0 + 114.5, 8.4, 2.4, c, rot=a, zo=-297, gr=kk.gr) for a in (45, -45)]
        else: kk.la.line(xs - 5, Y0 + 114.5, xs - 1.4, Y0 + 111, 2.4, c, zo=-297, gr=kk.gr); kk.la.line(xs - 1.4, Y0 + 111, xs + 5.6, Y0 + 118, 2.4, c, zo=-297, gr=kk.gr)
    hz = L.group(); kk = q.sub(gr=[hz]); kk.la.rect(xs, Y0 + 100, 60, 1.6, (.60, 1, .74), zo=-296, gr=kk.gr); halo(lu, kk, xs, Y0 + 100, 40, 12, (.40, 1, .60), .42); T.alpha(t0 + .02, hz, 0, 0); T.alpha(tt - .14, hz, 1, .05); T.move(tt - .14, hz, 0, -92, .34, 1); T.alpha(tt + .22, hz, 0, .10)
    # ultimos saltos hasta la puerta de abordar
    moj(P(77)); a = llega(L, 78, 30) - 26; banca(a + 45, 4); b = llega(L, 78.95); J.cosa('a_pila', X(79) + 100, Y0, -241) if 0 else moj(X(79) + 84)
    for x in (X(64) - 60, X(71) - 260, X(74) + 330, X(76) + 210): J.cosa('a_poste', x, Y0 + 7, -388); J.cosa('a_poste', x + 60, Y0 + 7, -388); q = J.p.tinta(-387); q.la.rect(x + 30, Y0 + 32, 58, 3.4, (.60, .08, .07), zo=-387, gr=q.gr)
    return lu, J
