"""Paredes que se alejan de la calle: son perspectiva exacta. Al avanzar la camara su ancho crece o se encoge en linea recta, asi que basta un trigger de escala por pared.
Tambien la firma con aerosol de los muros."""
from calle import *
ZC, QG = 1.9, -H0 / 1.9                                                        # plano de las fachadas y su suelo
A0, A1, B0, B1, C0, C1 = -150, 110, 350, 560, 650, 950                       # casa A, avenida, casa B, callejon, casa C, muelle
class Fuga:
    """pared (X fijo) que va de Z0 a Z1. lado -1: se ve antes de que la camara llegue a X (se encoge); 1: se ve despues (crece). Alturas h en unidades del plano Z = 1."""
    def __init__(s, c, X, lado, Z0, Z1, a, b, zl=-1, z=-890, gr=()):
        s.c, s.X, s.lado, s.Z0, s.Z1, s.e, s.pf = c, X, lado, Z0, Z1, 1 / Z0 - 1 / Z1, X / Z0; tx = T0 + X / VX; a, b = (max(a, T0 - .04), min(b, tx)) if lado < 0 else (max(a, tx), min(b, TF)); s.t = (a, b); D = lambda t: max(0, VX * (t - T0)); s.W = abs(X - D(a if lado < 0 else b)) * s.e
        g = c.L.group(); s.k = c.ink(Z0, s.pf - 1, s.pf + 1, zl, z=z, gr=[g] + list(gr), va=False); s.g = g; s.ok = b > a + .02
        # el trozo se queda quieto con su borde delantero, que entra o sale de la pantalla en otro momento que el fondo de la pared
        r = 1 - 1 / Z0; ta, tb = (a, b) if s.ok else (T0, T0 + .1); c.pega(ta, s.k.g, r, tb - ta + .03); _, cx, cy, _, _ = c.L.cam(ta); s.k.la.bx, s.k.la.by = cx - (cx - c.cx0) / Z0, cy - (cy - c.cy0) / Z0 + YH - c.cy0
        s.ce = c.punto(s.k, s.pf, 0)
        if lado < 0: c.T.scale(a, g, s.ce, .01, 1, b - a); c.T.toggle(b, g, False)
        else: c.T.toggle(.05, g, False); c.T.scale(a - .3, g, s.ce, .01, 1, 0); c.T.toggle(a + .01, g, True); o = c.T.scale(a, g, s.ce, .01, 1, b - a); o['153'] = '1'
    def x(s, Z): return s.pf + s.lado * s.W * (1 / s.Z0 - 1 / Z) / s.e
def suelo_linea(c, X, a, b, izq, der, Z0=ZC, Z1=1e5, z=-895, zl=-1):
    """raya del suelo que va al punto de fuga (X fijo): a un lado un color y al otro otro. izq, der: colores del suelo a cada lado."""
    for lado, col in ((-1, der), (1, izq)):
        f = Fuga(c, X, lado, Z0, Z1, a, b, zl, z)
        if f.ok: x = f.x(Z1); f.k._tri((x, 0), (f.pf, 0), (f.pf, -H0 / Z0), col, f.k._kw({}))
def grafiti(s, k, x, y, w, n):
    """firma con aerosol: letras gordas con sombra, contorno y chorreados."""
    P, Q, R = ((.92, .14, .30), (.96, .62, .20), (.92, .92, .94)) if n == 0 else ((.18, .60, .74), (.88, .90, .94), (.90, .16, .34)); e = w / 58; t = 'MIZ' if n == 0 else 'CTM'; k.disc(x, y, w * .56, sc(P, .30), ry=13 * e, ch=s.ve(.30)); texto(k, t, x + 1.4, y - 1.2, 17 * e, 6.6 * e, (.02, .016, .022), sp=1.5); texto(k, t, x, y, 17 * e, 5.4 * e, sc(Q, .62), sp=1.5); texto(k, t, x, y + .5, 17 * e, 3.4 * e, sc(P, .72), sp=1.5); k.z += 1
    for i in range(5): a = x - w * .4 + i * w * .2; k.box(a, y - 9 * e - 3 - (i * 7 % 5), a + .8, y - 6 * e, sc(P, .60), step=0)
    k.line(x - w * .5, y - 12 * e, x + w * .5, y - 10.6 * e, 1.0, sc(R, .60)); [k.disc(x + a * e, y + b * e, 1.1 * e, sc(R, .70), step=0) for a, b in ((-26, 11), (27, 12), (24, -7))]
Calle.grafiti = grafiti
