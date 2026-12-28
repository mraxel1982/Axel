"""El suelo mojado: banqueta, calle de atras, calle de adelante, orilla con sus rayas de neon, charcos, el agua del muelle y todos los reflejos."""
from calle import *
from calle_casas import Fuga, suelo_linea, QG, ZC, A0, A1, B0, B1, C0, C1
from calle_lejos import LX
def suelo(s):
    rnd = random.Random(4); W = 430; k = s.ink(INF, -421, 421, 1, z=-990, ky=.2); bx = lambda a, b, c, **q: k.box(-W, a, W, b, c, **q)
    bx(-43, -26, (.050, .053, .063)); k.lin((-W, -28.6), (W, -28.6), (-W, -43), (.088, .084, .092), ch=s.ve(.58)); k = s.ink(INF, -421, 421, 1, z=-980, ky=.47); bx(-28.6, QG + .4, (.060, .056, .064)); bx(-27, QG + .4, (.098, .092, .098)); bx(-27, -25.7, (.150, .142, .150)); k.z += 1      # banqueta, filo y calle de atras
    k = s.ink(INF, -421, 421, 3, z=-990, ky=0); bx(-47, -41.4, (.080, .076, .084)); bx(-42.2, -41.4, (.190, .180, .192)); bx(-81, -46, (.036, .038, .046)); k.lin((-W, -46), (W, -46), (-W, -70), (.078, .082, .096), ch=s.ve(.58)); bx(-47.6, -46.8, (.40, .40, .44), ch=s.ve(.58)); bx(-79.6, -78.7, (.42, .42, .46), ch=s.ve(.58))
    k.box(-W, -84.5, W, -81, (.120, .116, .128)); k.box(-W, -97, W, -84.5, (.046, .043, .050)); k.box(-W, -84.9, W, -84.1, (.200, .192, .208)); k.box(-W, -185, W, -97, (.034, .034, .041)); k.lin((-W, -97), (W, -97), (-W, -128), (.012, .012, .016), ch=s.ve(.76)); s.luz(k, LX, -122, 120, 22, (.34, .39, .47), .30)
    # la luna en el asfalto: mancha larga y rizos que tiemblan
    s.luz(k, LX, -62, 62, 26, (.40, .46, .56), .42); s.luz(k, LX, -60, 26, 24, (.70, .77, .88), .42); G = s.rizos
    for i in range(26): y = -49 - rnd.random() * 28; w = rnd.uniform(5, 26) * (1.2 - abs(y + 62) / 30); k.sub(gr=G[i % 3]).disc(LX + rnd.gauss(0, 15), y, w / 2, (.80, .86, .95), ry=rnd.uniform(.35, .75), ch=s.ve(rnd.choice((.20, .30, .42))), step=0)
    for i in range(12): y = -104 - rnd.random() * 34; k.sub(gr=G[i % 3]).disc(LX + rnd.gauss(0, 34), y, rnd.uniform(6, 22), (.62, .68, .78), ry=rnd.uniform(.4, 1), ch=s.ve(rnd.choice((.12, .20))), step=0)
def marcas(s):
    """lo que esta pintado o tirado en el suelo y pasa con la camara: rayas, coladeras, grietas, charcos, neon de la orilla. Tres trozos que se turnan."""
    from calle_frente import noria; rnd = random.Random(14)
    def calle_(k, p0, i):                                                    # rayas de la calle (Z .76)
        q = -H0 / .76
        for i in range(5): a = p0 + 20 + i * 86; k.quad((a, q - .9), (a + 36, q - .9), (a + 37.5, q + .7), (a + 2, q + .7), (.40, .40, .43), ch=s.ve(.58)); k.quad((a + 2, q - .1), (a + 36, q - .1), (a + 37, q + .5), (a + 2.4, q + .5), (.60, .60, .64), ch=s.ve(.42))
        for i in range(5): a, y = p0 + rnd.uniform(0, 410), rnd.uniform(-76, -49); w = rnd.uniform(14, 46); k.disc(a, y, w, (.092, .102, .124), ry=w * .055, ch=s.ve(.58)); k.disc(a + w * .1, y + .3, w * .8, (.150, .166, .200), ry=w * .034, ch=s.ve(.42))            # charcos
        for i in range(5): a, y = p0 + rnd.uniform(0, 400), rnd.uniform(-77, -48); k.path([(a, y), (a + rnd.uniform(6, 14), y + rnd.uniform(-1.4, 1.4)), (a + rnd.uniform(18, 30), y + rnd.uniform(-1.4, 1.4))], .35, (.018, .018, .024))
        a, y = p0 + 210, -70; k.disc(a, y, 11, (.060, .060, .068), ry=1.9); k.disc(a, y + .1, 9.4, (.030, .030, .036), ry=1.4); [k.box(a - 7 + 3.2 * j, y - .5, a - 5.6 + 3.2 * j, y + .5, (.070, .070, .080), step=0) for j in range(5)]
    def orilla(k, p0, i):                                                    # orilla de adelante (Z .54): juntas de la piedra y rayas rojas
        for i in range(6): a = p0 + i * 72; k.box(a, -97, a + .9, -81, (.020, .019, .024), step=0); k.box(a + .9, -84.5, a + 1.5, -81.2, (.190, .184, .200), step=0); k.box(a + 36, -97, a + 36.6, -84.8, (.026, .025, .030), step=0)
        for a in (p0 + 60, p0 + 300): k.box(a, -92.8, a + 40, -90, NEO, ch=s.lz.r); k.box(a + 1, -91.9, a + 39, -90.9, (1, .58, .62), ch=s.lz.r); s.luz(k, a + 20, -91.4, 34, 11, NEO, .42); s.luz(k, a + 20, -103, 30, 9, NEO, .20)
        for i in range(4): a, y = p0 + rnd.uniform(0, 400), rnd.uniform(-150, -102); w = rnd.uniform(30, 80); k.disc(a, y, w, (.074, .082, .100), ry=w * .07, ch=s.ve(.42)); k.disc(a, y + .4, w * .7, (.120, .134, .162), ry=w * .04, ch=s.ve(.30))
        for i in range(3): a = p0 + 70 + i * 144; k.quad((a, -160), (a + 1.2, -160), (a + 9, -97), (a + 8, -97), (.018, .018, .023))
    noria(s, .76, 430, 3, 3, -960, calle_, ky=0); noria(s, .54, 432, 3, 3, -940, orilla, ky=0)
    k = s.ink(1.62, A1 * ZC / 1.62 - 8, B0 * ZC / 1.62 + 8, 1, z=-950); a, b = A1 * ZC / 1.62 + 14, B0 * ZC / 1.62 - 14; n = 13; [k.box(a + (b - a) * i / n, -26.2, a + (b - a) * (i + .52) / n, -22.6, (.44, .43, .45), step=0) for i in range(n)]; k.box(a - 14, -27, b + 14, -22.1, (.046, .049, .058), zo=-960)       # paso de cebra de la avenida
    for x, w in ((-300, 90), (60, 60), (430, 70), (640, 100), (800, 80), (1080, 120), (1420, 110)): k = s.ink(1.3, x - w, x + w, 1, z=-945); y = -H0 / 1.3; k.disc(x, y, w, (.105, .112, .132), ry=2.3, ch=s.ve(.58)); k.disc(x + 6, y + .3, w * .8, (.170, .182, .214), ry=1.4, ch=s.ve(.42))
def espejo(s, k, x, y0, w, h, c, v=.42, n=6, rnd=random.Random(2), ch=None):
    """una luz reflejada en lo mojado: mancha vertical suave y rayitas horizontales que tiemblan."""
    s.luz(k, x, y0 - h * .5, w * 1.5, h * .72, c, v * .8); k.z += 1
    for i in range(n): u = (i + rnd.random() * .7) / n; k.sub(gr=s.rizos[i % 3]).disc(x + rnd.uniform(-.22, .22) * w, y0 - h * u, w * rnd.uniform(.30, .62) * (1 - .35 * u), mix(c, (1, 1, 1), .22), ry=rnd.uniform(.35, .62), ch=s.ve(v * (1.1 - .5 * u)), step=0)
def reflejos(s):
    """reflejo de negocios y letreros en la calle de atras (mismo plano que las casas) y en la de adelante."""
    A = [(-111, 40, NEO), (-31, 40, NEO), (66, 26, (.16, .52, 1)), (-96, 26, FAC), (-20, 26, FAC), (72, 24, FAC), (410, 36, (1, .34, .16)), (506, 40, (.20, .74, .95)), (416, 28, FAC), (510, 32, FAC), (344, 8, (1, .18, .44)), (21, 8, NEO), (890, 12, FAR)]
    for i in range(0, len(A)):
        x, w, c = A[i]; k = s.ink(ZC, x - w * 2, x + w * 2, 1, z=-940); espejo(s, k, x, -28, w, 13, c, .42, 4)
        k = s.ink(ZC, x - w * 2, x + w * 2, 3, z=-930); espejo(s, k, x, -48, w * .8, 26, c, .30, 5)
def muelle(s):
    """el agua, la calle de la orilla que se va al fondo, el barandal y las casas del muelle vistas de lado."""
    L, T, rnd = s.L, s.T, random.Random(26); X, S_ = C1 * ZC, C1 * ZC + 200; a, b = s.cuando(ZC, MED, C1), TF; k = s.ink(ZC, C1, 1720, -3, z=-560, a=a, b=b); ps = S_ / ZC; k.box(C1, QG - .4, 1720, 1.2, (.062, .078, .102)); k.lin((C1, 1.2), (1720, 1.2), (C1, QG), (.200, .232, .285), ch=s.ve(.76))
    w = s.ink(INF, -421, 421, -3, z=-540, gr=[s.agua]); T.toggle(.05, s.agua, False); T.toggle(a, s.agua, True); G = s.rizos; s.luz(w, LX, -11, 46, 15, (.62, .70, .82), .42)
    for i in range(32): y = -1.5 - 19 * rnd.random() ** 1.2; u = -y / 20; x = LX + rnd.gauss(0, 10 + 26 * u) if i < 20 else rnd.uniform(-300, 420); w.sub(gr=G[i % 3]).disc(x, y, rnd.uniform(3, 9) * (.4 + u), (.74, .82, .93) if i < 20 else (.36, .42, .51), ry=.25 + .5 * u, ch=s.ve(.42 if i < 20 else .30), step=0)
    q = s.ink(4.5, 402, 990, -3, z=-530); [q.sub(gr=G[i % 3]).disc(406 + i * 14.6 + rnd.uniform(-2, 2), -10 - rnd.random() * 7, rnd.uniform(1.6, 4), (1, .74, .40), ry=.4, ch=s.ve(.42), step=0) for i in range(38)]; [q.box(x - 21, -13, x + 21, -8, (.050, .048, .056)) for x in (536, 826)]
    k = s.ink(ZC, C1 - 2, ps + 2, -1, z=-899, a=a, b=b); k.box(C1 - 2, QG - .2, ps, 0, (.074, .070, .076)); suelo_linea(s, S_, a, b, (.074, .070, .076), (.070, .086, .112), z=-898)          # calle de la orilla
    f = Fuga(s, X, 1, ZC, 9, a, b, z=-890); R, V, M = (1, .20, .24), (.20, .70, .95), (.72, .34, .95)
    for za, zb, h, c, t in reversed(((1.9, 2.5, 388, (.078, .054, .050), None), (2.5, 3.1, 250, (.090, .064, .056), (R, s.v1)), (3.1, 3.8, 232, (.080, .062, .060), (M, s.v3)), (3.8, 4.7, 262, (.084, .068, .064), (V, s.v3)), (4.7, 6.2, 240, (.078, .070, .072), (R, s.v1)), (6.2, 9, 260, (.088, .088, .100), None))): f.casa(za, zb, h, rnd, c, tienda=t)
    for Z in (7.5, 5.4, 4.0, 3.0): x = (S_ - 40) / Z; k = s.ink(Z, x - 26, x + 26, -1, z=-700 + int(-10 * Z), a=a, b=b); lampara(s, k, x, -H0 / Z, 1 / Z, -1, chica=True)
    # barandal del muelle, bancas y bolardos
    for p0 in range(int(ps) + 1, 1700, 160):
        k = s.ink(1.82, p0 * ZC / 1.82, (p0 + 160) * ZC / 1.82, 1, z=-935, a=a, b=b); x0, y0, e = p0 * ZC / 1.82, -H0 / 1.82, 1 / 1.82; O, H = (.045, .044, .052), (.170, .168, .184); w_ = 160 * ZC / 1.82; k.box(x0, y0 + 14.5, x0 + w_, y0 + 16, H); [k.box(x0, y0 + d, x0 + w_, y0 + d + .7, O, step=0) for d in (3, 8.6)]; k.z += 1; [k.box(x0 + w_ * i / 10 - .4, y0 + 2, x0 + w_ * i / 10 + .4, y0 + 15, O, step=0) for i in range(10) if i % 5]; [k.box(x0 + w_ * i / 2 - 1, y0, x0 + w_ * i / 2 + 1, y0 + 17, sc(H, .8), step=0) for i in range(2)]
        if p0 % 320 < 160: x = x0 + 60; k.z += 1; [k.box(x - 17, y0 + d, x + 17, y0 + d + 1.5, (.150, .092, .060), step=0) for d in (4.4, 8.4, 11)]; [k.box(x + u, y0 - 1.5, x + u + 1.4, y0 + 12, O, step=0) for u in (-14, 12)]
def lampara(s, k, x, y, e, lado=1, chica=False, h=164, luz=1.0):
    """farol de la calle con su cono, su halo y su charco de luz. e = escala (1 / Z)."""
    O, H = (.058, .054, .060), (.220, .160, .115); H_ = h * e; u = lambda v: v * e; w = max(.5, u(2.6)); X = x + lado * u(34); Y = y + H_
    k.quad((x - w * 1.25, y), (x + w * 1.25, y), (x + w * .7, Y - u(16)), (x - w * .7, Y - u(16)), O)
    if not chica: k.box(x - w * 2.2, y, x + w * 2.2, y + u(9), O); k.box(x - w * 1.7, y + u(9), x + w * 1.7, y + u(22), sc(O, 1.3)); k.quad((x + lado * w * .35, y + u(10)), (x + lado * w * 1.1, y + u(10)), (x + lado * w * .65, Y - u(16)), (x + lado * w * .2, Y - u(16)), H)
    P = [(x, Y - u(17))] + [(x + lado * u(16) * (1 - math.cos(a)), Y - u(17) + u(16) * math.sin(a)) for a in ((.52, 1.05, 1.5708) if not chica else (.8, 1.5708))] + [(X - lado * u(9), Y - u(.4))]; k.path(P, w * 1.3, O)
    if not chica: k.z += 1; [k.line(a[0] - lado * w * .3, a[1] + w * .42, b[0] - lado * w * .3, b[1] + w * .42, w * .34, H, step=0) for a, b in zip(P[1:], P[2:])]
    k.poly([(X - u(13), Y - u(1)), (X + u(13), Y - u(1)), (X + u(9.5), Y + u(4.5)), (X - u(8), Y + u(4.5))], sc(O, 1.4)); k.box(X - u(11), Y - u(3.4), X + u(11), Y - u(.8), (1, .90, .70), ch=s.lz.c)
    s.luz(k, X, Y - u(4), u(50), u(42), FAR, .42 * luz); s.luz(k, X, Y - u(3), u(20), u(13), (1, .86, .60), .58)
    if not chica: d = H_ * .93; s.luz(k, X, Y - d * .40, u(34), d * .66, FAR, .20); s.luz(k, X, Y - d * .62, u(50), d * .52, FAR, .12); s.luz(k, X, y + u(1), u(66), u(9), FAR, .42); s.luz(k, X, y + u(.5), u(36), u(4.6), FAC, .30)
