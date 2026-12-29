"""Piezas del fondo que comparten la calle y la cinematica: torres con ventanas, la baliza roja de las azoteas y los vagones del tren elevado."""
from calle import *
# ---------------------------------------------------------------- torres
def torre(s, k, x0, x1, top, rnd, lado, tono=1.0, luz=.55, neon=None, antena=0, piso=8.7, hueco=5.0, caj=True):
    """torre de oficinas: frente y costado, pisos, parteluces y ventanas encendidas por tramos (una tira de luz detras de los parteluces hace varias ventanas). lado: 1 costado a la derecha, -1 a la izquierda."""
    w = x1 - x0; W = w * .27; a, b = (x0, x1 - W) if lado > 0 else (x0 + W, x1); e, f_ = (b, x1) if lado > 0 else (x0, a); F, C_ = sc((.074, .092, .120), tono), sc((.040, .050, .067), tono); y0 = -14
    k.box(a, y0, b, top, F); k.poly([(e, y0), (f_, y0), (f_, top - w * .035), (e, top)] if lado > 0 else [(e, y0), (f_, y0), (f_, top), (e, top - w * .035)], C_); k.lin((a, y0), (b, y0), (a, top * .55), sc((.128, .152, .190), tono), ch=s.ve(.76)); k.lin((e, y0), (f_, y0), (e, top * .55), sc((.092, .112, .142), tono), ch=s.ve(.76))
    n = int((top - 5) / piso); k.z += 1; li, pa = sc((.128, .156, .198), tono), sc((.100, .123, .158), tono); vi = sc((.047, .060, .081), tono); Y = [top - 3 - i * piso - piso * .60 for i in range(n)]
    for y in Y: (k.box(a + .4, y - hueco / 2, b - .4, y + hueco / 2, vi, step=0) if y > 22 else None)                      # abajo se los come la bruma
    k.quad((a, top * .52), (b, top * .78), (b, top * .94), (a, top * .68), sc((.150, .182, .230), tono), ch=s.ve(.20)); k.z += 1; m = max(3, int((b - a) / 4.6)); me = max(2, int(W / 5)); cel = (b - a) / m; P_ = ((.94, .75, .46), (.88, .69, .41), (.74, .59, .38), (.99, .88, .66), (.66, .72, .74))
    for y in Y:
        if y < 16: continue
        r = rnd.random(); T_ = [(rnd.randrange(2), m - 1 - rnd.randrange(2))] if r < luz * .18 else [(j, rnd.choice((1, 1, 2, 2, 3))) for j in rnd.sample(range(m), min(m, 1 + (rnd.random() < .55)))] if r < luz else [(rnd.randrange(m), 1)] if r < luz + .16 else []
        for j, u in T_: u = min(u, m - j); k.box(a + cel * j + .3, y - hueco / 2, a + cel * (j + u) - .3, y + hueco / 2, sc(rnd.choice(P_), rnd.uniform(.50, .95) * tono), step=0, ch=s.lz.c, **({'gr': s.vent[rnd.randrange(5)]} if rnd.random() < .26 else {}))
        if rnd.random() < luz * .34: j = rnd.randrange(me); k.box(e + W * j / me + .45, y - hueco / 2 - .3, e + W * (j + 1) / me - .45, y + hueco / 2 - .3, sc((.70, .55, .34), rnd.uniform(.5, .9) * tono), step=0, ch=s.lz.c)
    k.z += 1; [k.box(a + cel * j - .42, y0, a + cel * j + .42, top, pa, step=0) for j in range(1, m)]; [k.box(e + W * j / me - .3, y0, e + W * j / me + .3, top - w * .03, sc(pa, .70), step=0) for j in range(1, me)]
    k.z += 1; k.box(a, top - .5, b, top + .5, sc((.185, .220, .275), tono))
    if caj: u = rnd.uniform(.18, .34); k.box(a + (b - a) * u, top, a + (b - a) * (u + .44), top + 5, sc(C_, .9)); k.box(a + (b - a) * u, top + 4.4, a + (b - a) * (u + .44), top + 5.1, li)
    if neon: k.box(a, top - 5.4, b, top - 2.6, neon, ch=s.v1); s.luz(k, (a + b) / 2, top - 4, w * .8, 13, neon, .42)
    if antena: X = a + (b - a) * .5; k.box(X - .7, top, X + .7, top + antena, (.080, .094, .120)); [k.line(X - 1.8, top + 5 + j * antena / 5, X + 1.8, top + 8 + j * antena / 5, .4, (.10, .12, .15), step=0) for j in range(3)]; baliza(s, k, X, top + antena)
def baliza(s, k, x, y, r=1.25):
    """foco rojo de azotea: late despacio."""
    k.disc(x, y, r, (1, .16, .20), ch=s.v2); s.luz(k, x, y, r * 8, r * 8, (1, .10, .16), .42, gr=s.bal)

# ---------------------------------------------------------------- el tren elevado
def vagon(s, k, x, y, cabeza=0):
    """un vagon de metro: 54 x 17 unidades."""
    A, B, O = (.205, .222, .250), (.120, .132, .154), (.030, .034, .042); u, v = x - 26, x + 26; k.box(u, y + 3, v, y + 17, A); k.poly([(u + 1.5, y + 17), (v - 1.5, y + 17), (v - 4, y + 19.4), (u + 4, y + 19.4)], B); k.box(u, y + 16.4, v, y + 17, (.42, .46, .52)); k.box(u, y + 3, v, y + 5.4, B); k.box(u, y + 6.6, v, y + 7.4, (.62, .10, .15), ch=s.lz.r); k.box(u + 2, y + 1.2, v - 2, y + 3.2, O)
    for a in (-17, -9.5, 9.5, 17): k.disc(x + a, y + 1.6, 1.9, (.10, .11, .13), step=0)
    k.box(u + 1.6, y + 8.6, v - 1.6, y + 14.8, O); k.z += 1; W = (1, .87, .60)
    for i in range(7):
        a = u + 3.2 + i * 6.75; puerta_ = i in (1, 5); k.box(a, y + (4.6 if puerta_ else 9.2), a + 5.2, y + 14.2, sc(W, .92 if puerta_ else 1), step=0, ch=s.lz.c)
        if puerta_: k.box(a + 2.4, y + 4.6, a + 2.8, y + 14.2, O, step=0, zo=k.z + 1)
        elif random.Random(int(x * 7) + i).random() < .62: k.disc(a + 2.4, y + 11.6, 1.15, (.12, .09, .08), step=0, zo=k.z + 1); k.box(a + .9, y + 9.2, a + 3.9, y + 10.6, (.12, .09, .08), step=0, zo=k.z + 1)       # pasajeros
    k.z += 2
    if cabeza: X = x + cabeza * 26.2; k.box(X - .8, y + 4, X + .8, y + 16, (.30, .33, .38)); k.disc(X, y + 6, 1.3, (1, .97, .86), ch=s.lz.b); s.luz(k, X + cabeza * 5, y + 6, 24, 9, (1, .92, .72), .58)

