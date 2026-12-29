"""Detalle fino de los coches y de la luz: parrillas, difusor, fuego con volumen y columnas de luz en el piso mojado."""
from plato import *
from noche import malla_
from recta import ROV
import json, random
__all__ = ['det_', 'frente3', 'cola3', 'cola_r', 'gomas', 'franja_', 'columna', 'petalo', 'nitro3']
_D = {}
def det_(nom, o=(0, 0)):
    """donde cae cada detalle del coche en un dibujo: contornos sacados del modelo 3D con la misma camara (geo14/detalles.py)."""
    if not _D: _D.update({k: {a: ([tuple(p) for p in P] if isinstance(P, list) and a[:2] != 'l_' else [(c, [tuple(p) for p in Q]) for c, Q in P] if isinstance(P, list) else P) for a, P in d.items()} for k, d in json.load(open(HERE + '/malla/detalles.json')).items()})
    D = _D.get(nom, {})
    if o[0] or o[1]: m = lambda P: [(x + o[0], y + o[1]) for x, y in P]; D = {a: ([(c, m(Q)) for c, Q in P] if a[:2] == 'l_' else m(P) if isinstance(P, list) else P) for a, P in D.items()}
    return D
def lamas3(q, D, k, cl, v=1.0):
    """toma de aire: el fondo y sus lamas, cada una con su cara y el filo que agarra la luz."""
    if k not in D: return
    q.z += 1; q.poly(D[k], sc((.018, .014, .021), v), step=0); q.z += 1; n = max(1, len(D['l_' + k]) // 2 - 1)
    for c, P in D['l_' + k]: q.poly(P, sc(cl, ((.50 + .60 * (c // 2) / n), (1.5 + 1.3 * (c // 2) / n))[c % 2] * v), step=0)
    q.z += 1
def frente3(s, q, nom, lz, v=1.0, fase=None, gotas=8, o=(0, 0)):
    """detalle del frente en un dibujo del coche: rejilla central y tomas con lamas, escudo, labio con su linea roja, agua que brilla sobre el cofre y el farol de la calle que corre por el parabrisas (fase: 0 abajo, 1 arriba)."""
    D = det_(nom, o)
    if 'parr' not in D: return
    e = D['m']; lamas3(q, D, 'parr', (.150, .130, .166), v); [lamas3(q, D, k, (.140, .120, .154), v) for k in ('toma0', 'toma1')]; P = D['parr']; xs, ys = [p[0] for p in P], [p[1] for p in P]; w = max(xs) - min(xs); cx, cy, r = min(xs) + w * .5, max(ys) - .10 * e, .058 * e; f = min(1, w / (1.25 * e)); O = lambda a, b: (cx + a * r * f, cy + b * r)
    q.z += 1; q.poly([O(-1, .9), O(1, .9), O(.85, -.4), O(0, -1.15), O(-.85, -.4)], sc((.36, .32, .38), v)); q.poly([O(-.8, .74), O(.8, .74), O(.68, -.32), O(0, -.92), O(-.68, -.32)], sc((.38, .040, .066), v)); q.poly([O(-.48, .42), O(0, .04), O(.48, .42), O(.3, -.30), O(-.3, -.30)], sc((.92, .86, .88), v)) if e > 60 else None
    if 'labio' in D: L_ = D['labio']; q.z += 1; [q.line(*a, *b, .042 * e, (.030, .025, .034), step=0) for a, b in zip(L_, L_[1:])]; q.z += 1; [q.line(a[0], a[1] + .012 * e, b[0], b[1] + .012 * e, .013 * e, ROV, ch=lz.r, step=0) for a, b in zip(L_, L_[1:])]
    if fase is not None and 'vidrio' in D:
        P = D['vidrio']; y0, y1, x0, x1 = min(p[1] for p in P), max(p[1] for p in P), min(p[0] for p in P), max(p[0] for p in P); h, w = y1 - y0, x1 - x0; q.z += 1
        for x_, a_, c_ in ((.30, 0, (1, .74, .46)), (.70, .5, (.92, .86, .92))): u = (fase + a_) % 1; R = franja_(P, y0 + h * (1.2 * u - .16), y0 + h * (1.2 * u + .06 + .08 * u), x0 + w * (x_ - .14), x0 + w * (x_ + .14)); (q.poly(R, c_, ch=s.ve(.30), step=0) if R else None)
    if 'cofre' in D and gotas:
        C_ = np.array(D['cofre']); rr = random.Random(5); q.z += 1
        for i in range(gotas): u = np.array([rr.random() for _ in C_]); x, y = (C_ * (u / u.sum())[:, None]).sum(0); r = rr.uniform(.006, .012) * e; q.disc(x, y, r * 1.5, (1, .95, .98), ry=r * .6, ch=s.ve(rr.choice((.42, .58, .76))), step=0)
def cola3(s, q, nom, lz, li=None, placa=True, o=(0, 0)):
    """detalle de la cola en un dibujo del coche: nucleo encendido de los pilotos, placa, difusor con aletas, bocas de escape de metal y la luz de lluvia que parpadea (grupo li). Devuelve los escapes."""
    D = det_(nom, o)
    if 'esc' not in D: return []
    e = D['m']; q.z += 1; [q.poly(P, (1, .60, .62), ch=lz.r, step=0) for k, P in D.items() if k[:3] == 'pin']
    if placa and 'placa' in D and e > 70:
        P = D['placa']; (x0, y0), (x1, y1) = P[0], P[1]; h = P[2][1] - P[1][1]; cx, cy = sum(p[0] for p in P) / 4, sum(p[1] for p in P) / 4; an = math.degrees(math.atan2(y1 - y0, x1 - x0)); n = 6; w = (x1 - x0) / (n + 1.6); q.z += 1; q.poly(P, (.66, .60, .64)); cr = math.tan(math.radians(an))
        for i in range(n): x = cx + (i - (n - 1) / 2) * w; y = cy + (x - cx) * cr; q.quad((x - w * .30, y - h * .27), (x + w * .30, y - h * .27), (x + w * .30, y + h * .27), (x - w * .30, y + h * .27), (.13, .045, .060), step=0); (q.box(x - w * .10, y - h * (.02, .16, .10)[i % 3], x + w * .10, y + h * (.14, .02, .17)[i % 3], (.66, .60, .64), step=0, zo=q.z + 1) if i % 4 != 3 else None)
        q.z += 1
    A = D['dif']; q.z += 1; q.poly(A, (.034, .028, .038)); q.line(*A[0], *A[1], .013 * e, (.235, .204, .258)); q.line(*A[3], *A[2], .011 * e, (.160, .138, .176), step=0); q.z += 1
    for i in range(7):
        if f'ale{i}' in D: (a, b), (c, d) = D[f'ale{i}']; w = .011 * e; q.quad((a - w, b), (a + w, b), (c + w, d), (c - w, d), (.130, .112, .144), step=0); q.quad((a + w, b), (a + w * 1.6, b), (c + w * 1.6, d), (c + w, d), (.42, .10, .14), ch=lz.r, step=0)
    for x, y in D['esc']: r = .078 * e; q.disc(x, y, r * 1.12, (.40, .36, .42)); q.disc(x - r * .08, y + r * .10, r, (.62, .56, .64)); q.disc(x, y, r * .82, (.014, .011, .016)); q.disc(x + r * .10, y - r * .18, r * .52, (.15, .060, .045))
    if li is not None: x = sum(p[0] for p in A) / 4; y = sum(p[1] for p in A) / 4; w, h = .040 * e, .036 * e; q.z += 1; b = q.sub(gr=q.gr + [li]); b.z = q.z; b.quad((x - w, y - h), (x + w, y - h), (x + w, y + h), (x - w, y + h), (1, .30, .34)); s.luz(b, x, y, .24 * e, .18 * e, ROV, .58); q.z = b.z + 1
    return D['esc']
def gomas(s, q, x, z, V, lz, fuerza=1.0):
    """las dos llantas de atras vistas en el espejo del piso, debajo de la defensa: hule oscuro con dibujo, el filo rojo que les dejan los pilotos y la sombra donde tocan. V(x, y, z) proyecta metros a pantalla."""
    q.z += 1; zr = z - 1.62; h = lambda c: tuple(v * fuerza for v in c)
    for d in (-1, 1):
        a, b = sorted((x + d * .60, x + d * .92)); (x0, y0), (x1, y1) = V(a, 0, zr), V(b, -.66, zr); w = x1 - x0; g = y0 - y1; q.poly([(x0, y0 + .8), (x1, y0 + .8), (x1, y1 + g * .22), (x1 - w * .12, y1), (x0 + w * .12, y1), (x0, y1 + g * .22)], h((.030, .026, .034)))
        [q.quad((x0 + w * u, y0), (x0 + w * (u + .045), y0), (x0 + w * (u + .045), y1 + g * .03), (x0 + w * u, y1 + g * .03), (.010, .008, .012), step=0) for u in (.25, .48, .71)]; u = x0 if d > 0 else x1; q.quad((u - w * .022, y0 - g * .10), (u + w * .022, y0 - g * .07), (u + w * .022, y1 + g * .44), (u - w * .022, y1 + g * .50), (.62, .10, .15), ch=s.ve(.30), step=0)
    q.z += 1
def cola_r(s, q, nom, b, o=(0, 0), fuerza=1.0):
    """la misma cola vista de cabeza en el piso mojado: difusor, aletas y bocas de escape apagados, y la placa. b: altura del doblez (donde la defensa toca su reflejo)."""
    D = det_(nom, o)
    if 'esc' not in D: return
    e = D['m']; f = lambda p: (p[0], 2 * b - p[1]); h = lambda c: tuple(v * fuerza for v in c); A = [f(p) for p in D['dif']]; q.z += 1; q.poly(A[::-1], h((.021, .018, .025))); q.line(*A[0], *A[1], .015 * e, h((.150, .130, .166)), step=0); q.line(*A[3], *A[2], .012 * e, h((.100, .086, .112)), step=0); q.z += 1
    for i in range(7):
        if f'ale{i}' in D: (a, y0), (c, y1) = map(f, D[f'ale{i}']); w = .013 * e; q.quad((a - w, y0), (a + w, y0), (c + w, y1), (c - w, y1), h((.092, .076, .100)), step=0)
    for x, y in map(f, D['esc']): r = .080 * e; q.disc(x, y, r, h((.34, .31, .36)), ry=r * 1.05); q.disc(x, y, r * .72, (.010, .008, .012), ry=r * .76)
    q.z += 1
def franja_(P, y0, y1, x0=-1e9, x1=1e9):
    """trozo del poligono P entre dos alturas y dos anchos."""
    for eje, lim, s in ((1, y0, 1), (1, y1, -1), (0, x0, 1), (0, x1, -1)):
        R = []
        for a, b in zip(P, P[1:] + P[:1]):
            da, db = s * (a[eje] - lim), s * (b[eje] - lim)
            if da >= 0: R.append(a)
            if da * db < 0: u = da / (da - db); R.append((a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u))
        P = R
        if len(P) < 3: return []
    return P
def columna(s, q, u, y, w, h, c, rnd, n=9):
    """un faro o un piloto visto en el piso mojado: una estela vertical de luz con el centro casi blanco; el asfalto rugoso la rompe en astillas desiguales, mas anchas y mas separadas cerca de la camara."""
    s.luz(q, u, y - h * .48, w * 1.7, h * .66, c, .30); s.luz(q, u, y - h * .42, w * .72, h * .60, mix(c, (1, 1, 1), .25), .42); s.luz(q, u, y - h * .30, w * .34, h * .46, mix(c, (1, 1, 1), .7), .58); q.z += 1
    for i in range(n): v = ((i + rnd.uniform(0, 1)) / n) ** 1.25; r = w * rnd.choice((.16, .28, .45, .80)) * (.6 + .7 * v); q.sub(gr=q.gr + [s.rizos[i % 3]]).disc(u + rnd.uniform(-.55, .55) * w * (.3 + v), y - h * (.02 + .96 * v), r, mix(c, (1, 1, 1), rnd.uniform(.1, .6)), ry=max(.26, r * rnd.uniform(.05, .11)), ch=s.ve((.42, .30, .20)[int(v * 2.99)]), step=0)
    q.z += 1
def petalo(q, x, y, a, l, w, c, ch, **kw):
    """lengua de fuego suave: una mancha alargada que sale de (x, y) hacia el angulo a."""
    q.glow(x + math.cos(a) * l * .62, y + math.sin(a) * l * .62, l, w, c, rot=-math.degrees(a), ch=ch, **kw)
def nitro3(s, k, pts, r, F, vp, suelo, azul=True, ligero=False, columnas=True):
    """nitro visto desde atras: el fuego viene de frente a la camara. Nucleo blanco, corona azul con picos que se abren hacia afuera del punto de fuga y la luz que deja en el piso; dos dibujos que se turnan."""
    A, B, C = ((.20, .42, 1), (.46, .76, 1), (.95, .98, 1)) if azul else ((1, .30, .07), (1, .62, .20), (1, .95, .80)); n1, n2 = (5, 5) if ligero else (9, 8); z0 = z1 = k.z; rnd = random.Random(31)
    for j, g in enumerate(F):
        q = k.sub(gr=k.gr + [g]); q.z = z0 + 1; f = (1, .84)[j]
        for x, y in pts:
            a0 = math.atan2(y - vp[1], x - vp[0]); s.luz(q, x, y, r * 5.0 * f, r * 4.2 * f, A, .42, step=0); s.luz(q, x + r * .4 * math.cos(a0), y + r * .4 * math.sin(a0), r * 2.4, r * 2.4, B, .42, step=0); q.z += 1
            for i in range(n1): a = a0 + 2 * math.pi * (i + rnd.uniform(-.3, .3)) / n1; petalo(q, x, y, a, r * 2.3 * f * (.55 + .60 * max(0, math.cos(a - a0))) * rnd.uniform(.85, 1.15), r * .60, A, s.ve(.58), step=0)
            q.z += 1; petalo(q, x, y, a0, r * 2.6 * f, r * .80, B, s.ve(.58), step=0); q.z += 1
            for i in range(n2): a = a0 + 2 * math.pi * (i + rnd.uniform(-.35, .35)) / n2; w_ = rnd.uniform(.10, .18); l = r * 2.1 * f * (.50 + .70 * max(0, math.cos(a - a0))) * rnd.uniform(.8, 1.15); q.tri((x + r * .55 * math.cos(a - w_), y + r * .55 * math.sin(a - w_)), (x + l * math.cos(a), y + l * math.sin(a)), (x + r * .55 * math.cos(a + w_), y + r * .55 * math.sin(a + w_)), B, ch=s.ve(.76), step=0)
            q.z += 1; q.glow(x, y, r * 1.7 * f, r * 1.6 * f, A, ch=s.ve(.76), step=0); q.z += 1; q.glow(x, y, r * 1.15, r * 1.1, B, ch=s.ve(.76), step=0); q.z += 1; q.disc(x, y, r * .44, C, ch=s.v1, step=0); q.disc(x + r * .62 * math.cos(a0), y + r * .62 * math.sin(a0), r * .22 * f, C, ch=s.ve(.76), step=0); q.z += 1; q.quad((x - r * 5.2 * f, y), (x, y + r * .10), (x + r * 5.2 * f, y), (x, y - r * .10), B, ch=s.ve(.42), step=0)
        x = sum(p[0] for p in pts) / len(pts); s.luz(q, x, suelo - r * 1.6, r * 6.5, r * 2.2, A, .42); ([columna(s, q, p[0], suelo - r * .4, r * 1.3, r * 5.0, B, rnd, n=5) for p in pts] if columnas else None); z1 = max(z1, q.z)
    k.z = z1
