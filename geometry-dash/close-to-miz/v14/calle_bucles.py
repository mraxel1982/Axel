"""Los bucles que hacen que todo se mueva solo: neones al ritmo, ventanas que se prenden, un avion, un relampago lejano, un remolcador y el dirigible.
Cada bucle es un grupito de triggers que se vuelve a llamar; nada se repite en la linea del nivel."""
from calle import *
from calle_casas import ZC, QG, B1, C0, C1
GOLPES = {44: (4, 8, 11, 14), 45: (0, 2, 4, 8, 11, 14), 46: (0, 4, 6, 8, 11, 14), 47: (0, 4, 6, 8, 13)}      # lo que mas se oye en cada compas (voz y sintetizador)
BOMBO, PLATO = (0, 8), {44: (2, 4, 6, 14), 45: (2, 4, 6, 14), 46: (2, 4, 6, 14), 47: (2, 4, 6)}
def neones(s):
    L, T, sh = s.L, s.T, s.sh; P = lambda ch, v, fo=.30: ('pulse', ch, v, .04, fo); bo = sh.macro([P(s.v1, 1.55, .42), P(s.v2, 1.5, .36), P(s.lz.c, 1.14, .30)]); pl = sh.macro([P(s.v3, 1.42, .16)]); go = sh.macro([P(s.lz.r, 1.6), P(s.lz.b, 1.25)])
    for b in GOLPES:
        for q in BOMBO: (sh.fire(tq(b, q) + .01, bo) if tq(b, q) > T0 + .05 else None)
        for q in PLATO[b]: sh.fire(tq(b, q) + .01, pl)
        for q in GOLPES[b]: sh.fire(tq(b, q) + .01, go)
    falla = L.group(); [sh.spawned(falla, 1006, dly=d, k51=s.v2, k45=0, k46=h, k47=.05, k7=int(red(.28)[0] * 255), k8=0, k9=0) for d, h in ((.01, .04), (.13, .03), (.19, .07))]; [sh.fire(tq(*q), falla) for q in ((44, 11), (45, 5), (46, 10), (47, 3))]        # el tubo viejo que falla
def ventanas(s):
    """la gente prende y apaga la luz de su cuarto; el quinto grupo es una tele encendida."""
    T, G = s.T, s.vent
    for g, on, Q in ((G[0], 1, ((44, 6), (45, 9), (47, 2))), (G[1], 0, ((44, 10), (46, 12))), (G[2], 1, ((45, 4), (46, 2), (47, 6))), (G[3], 0, ((45, 12), (47, 9)))):
        if not on: T.toggle(.05, g, False)
        for q in Q: on = 1 - on; T.toggle(tq(*q), g, bool(on))
    s.bucle(1.12, [(d, 1007, alf_(G[4], a, u)) for d, a, u in ((0, .62, .05), (.17, .95, .04), (.31, .55, .09), (.52, 1, .05), (.78, .70, .06), (.93, .88, .04))])
def lejos(s):
    """un avion con sus luces, un relampago detras de las nubes y un remolcador en la bahia."""
    L, T = s.L, s.T; k = s.movil(tq(44, 2), tq(47, 8), 250, -330, -5, z=-960, ky=1.); y = 193; k.disc(0, y, 3.4, (.145, .168, .205), ry=.62); k.tri((1.6, y + .2), (3.6, y + 2.3), (3.3, y + .1), (.145, .168, .205)); k.quad((-1.1, y), (.7, y), (2.4, y - 1.5), (1.5, y - 1.5), (.190, .215, .258)); k.disc(3.7, y, .5, (1, .30, .26)); g = L.group(); q = k.sub(gr=g); q.disc(-3.0, y + .2, .7, (1, 1, 1)); s.luz(q, -3.0, y + .2, 7, 7, (.86, .92, 1), .58); s.bucle(.95, [(0, 1049, ver_(g, 1)), (.07, 1049, ver_(g, 0)), (.16, 1049, ver_(g, 1)), (.22, 1049, ver_(g, 0))], tq(44, 2), tq(47, 8))
    g = L.group(); k = s.ink(INF, -421, 421, -5, z=-988); q = k.sub(gr=g); s.luz(q, -262, 128, 210, 100, (.62, .70, .86), .42); s.luz(q, -300, 150, 90, 52, (.80, .87, 1), .42); T.alpha(.06, g, 0); m = s.sh.macro([]); [s.sh.spawned(m, 1007, dly=d, **alf_(g, a, u)) for d, a, u in ((0, .8, .03), (.05, .2, .07), (.15, 1, .03), (.20, 0, .45))]; [s.sh.fire(tq(*q), m) for q in ((44, 4), (47, 0), (47, 8))]; T.move(tq(46, 0), g, 545, -8, 0)
    a = s.cuando(ZC, MED, C1) + .2; k = s.movil(a, TF, 330, 40, -3, z=-525); y = -9; O = (.060, .058, .070); k.poly([(-22, y + 2.6), (22, y + 4.4), (19, y - 2), (-19, y - 2)], O); k.box(-20, y + 2.0, 20, y + 2.8, (.42, .10, .13)); k.box(-9, y + 3, 6, y + 10, (.150, .148, .160)); k.box(-7, y + 9.4, 3, y + 14, (.21, .205, .22)); k.z += 1; [k.box(-6 + 3.1 * i, y + 10.4, -4 + 3.1 * i, y + 12.6, (1, .84, .52), step=0, ch=s.lz.c) for i in range(3)]; k.box(-1.4, y + 14, -.6, y + 23, O); k.disc(-1, y + 23.4, .9, (1, .20, .20), ch=s.v2); k.box(8, y + 4, 12, y + 11, (.30, .09, .10)); s.luz(k, 0, y + 11, 24, 12, FAR, .30); [k.sub(gr=s.rizos[i % 3]).disc((-3, 2, 6, -7)[i], y - 4 - 1.6 * i, 5 - i, (1, .80, .50), ry=.45, step=0, ch=s.ve(.42)) for i in range(4)]
def dirigible(s):
    """dirigible que se acerca a la luna con su pantalla de foquitos: el corazon late con el bombo y los focos de los costados parpadean con el compas."""
    L, T = s.L, s.T; ta = tq(46, 3); k = s.movil(ta, TF, 452, 104, -5, z=-866, ky=1.); g = k.gm; Y = 166; C, D, H = (.108, .127, .162), (.070, .083, .108), (.245, .285, .345)
    for sg in (1, -1): k.quad((22, Y + sg * 6.4), (30, Y + sg * 4.2), (38.5, Y + sg * 13.2), (31.5, Y + sg * 13.6), sc(C, .80 if sg > 0 else .62)); k.line(31.5, Y + sg * 13.6, 38.5, Y + sg * 13.2, .5, sc(C, 1.5 if sg > 0 else .9))
    k.box(-10, Y - 14.6, 5, Y - 9, (.052, .061, .080)); k.quad((-12.5, Y - 9.6), (-10, Y - 14.6), (-9.8, Y - 14.6), (-9.8, Y - 9.6), (.052, .061, .080)); k.z += 1; [k.box(-8.8 + 3.3 * i, Y - 12.9, -6.5 + 3.3 * i, Y - 11.1, (1, .84, .54), step=0, ch=s.lz.c) for i in range(4)]
    k.disc(0, Y, 35, H, ry=10.9); k.disc(.5, Y - .55, 34.6, C, ry=10.4); k.disc(.3, Y + 2.2, 31, sc(C, 1.18), ry=6.6); k.disc(.6, Y - 3.6, 30.5, D, ry=6.6); k.disc(.4, Y - .4, 34, sc(C, 1.06), ry=4.4); k.quad((25, Y + .9), (39, Y + 1.7), (39, Y - 1.7), (25, Y - .9), sc(C, 1.25))
    k.box(-20.8, Y - 5.9, 20.8, Y + 5.9, (.150, .172, .210)); k.box(-20, Y - 5.2, 20, Y + 5.2, (.020, .017, .023)); s.luz(k, 0, Y, 34, 14, NEO, .30); texto(k, 'MIZ', -5.6, Y, 6.6, 1.15, (1, .30, .38), ch=s.lz.r); h = L.group(); c = s.punto(k, 12.4, Y, h); k.z += 1; q = k.sub(gr=h); q._c(q.la.put(3623, 12.4, Y, 8.4 / 30, 8.4 / 30, None, **q._kw(dict(ch=s.lz.r))), (1, .22, .32)); k.z += 1
    f_ = L.group(); q = k.sub(gr=f_); q.z = k.z; [(q.disc(x, y, .8, c_, step=0), s.luz(q, x, y, 6.5, 6.5, c_, .58)) for x, y, c_ in ((38.6, Y + 13.4, (1, .24, .24)), (-3, Y - 15.2, (.92, .96, 1)))]; T.alpha(.06, f_, 0)
    s.bucle(BEAT, [(0, 2067, esc_(h, c, 1.24, 1.24, .06, 3)), (.09, 2067, esc_(h, c, 1.24, 1.24, .22, 13, True)), (0, 1007, alf_(f_, 1, .02)), (.09, 1007, alf_(f_, 0, .16))], tq(46, 4), TF)
    t = ta; [T.move(ta + 1.35 * i, g, 0, 3.2 if i % 2 else -3.2, 1.35, 13) for i in range(int((TF - ta) / 1.35))]
