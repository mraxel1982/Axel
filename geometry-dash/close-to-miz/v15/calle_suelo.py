"""Un farol con su cono de luz, y el reflejo de una luz en lo mojado."""
from calle import *
from calle_casas import Fuga, suelo_linea, QG, ZC, A0, A1, B0, B1, C0, C1
def espejo(s, k, x, y0, w, h, c, v=.42, n=6, rnd=random.Random(2), ch=None):
    """una luz reflejada en lo mojado: mancha vertical suave y rayitas horizontales que tiemblan."""
    s.luz(k, x, y0 - h * .5, w * 1.5, h * .72, c, v * .8); k.z += 1
    for i in range(n): u = (i + rnd.random() * .7) / n; k.sub(gr=s.rizos[i % 3]).disc(x + rnd.uniform(-.22, .22) * w, y0 - h * u, w * rnd.uniform(.30, .62) * (1 - .35 * u), mix(c, (1, 1, 1), .22), ry=rnd.uniform(.35, .62), ch=s.ve(v * (1.1 - .5 * u)), step=0)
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
