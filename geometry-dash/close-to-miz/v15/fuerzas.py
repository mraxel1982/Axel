"""fuerzas.py: la fisica que comparten las tomas. Todo se calcula en metros y segundos y se pasa a la pantalla con la camara de cada toma.
resorte y rebote: suspension con amortiguador; bala: tiro parabolico exacto; salpica: un golpe de gotas o de chispas que cae, y si se le pide rebota;
Flujo: agua (o lumbre) que no deja de brotar, un sistema de particulas en 3D que se repite cada pocos cuadros; lente: gotas que se quedan en el vidrio de la camara y resbalan."""
from plato import *
from noche import aparta
__all__ = ['HZ', 'AGUA', 'LUMBRE', 'turnos', 'resorte', 'bala', 'rebote', 'rebote60', 'sacude', 'salpica', 'chorro', 'Flujo', 'lente', 'cabecea', 'onda', 'raspa']
HZ = 60                                                                       # golpes por segundo de lo calculado: un Scale o un Rotate instantaneo toca las piezas una vez; uno que dura, en los 240 pasos de fisica del segundo
AGUA = ((.88, .83, .94), (.74, .68, .80), (.96, .93, 1.), (.80, .74, .86), (1, .68, .73))
LUMBRE = ((1, .80, .46), (1, .62, .24), (1, .94, .74), (1, .46, .16))
def turnos(s, G, per, t0, t1):
    """los dibujos G se turnan. Se apagan con Alpha y no con Toggle: un Toggle saca y mete piezas a media lista de dibujo y el juego tiene que recorrer todas las que siguen."""
    d = per / len(G); s.bucle(per, [(d * i, 1007, alf_(G[j], v, 0)) for i in range(len(G)) for j, v in ((i, 1), (i - 1, 0))], t0, t1); [s.T.alpha(.06, g, 0) for g in G[1:]]
def resorte(t0, t1, fuerza, w=2 * math.pi * 1.75, z=.26, hz=960, th=None):
    """suspension: th'' = w^2 (fuerza(t) - th) - 2 z w th'. Devuelve los angulos en cada golpe (HZ por segundo)."""
    th = fuerza(t0) if th is None else th; v = 0.; R = [th]; m = hz // HZ; dt = 1 / hz
    for i in range(int((t1 - t0) * HZ)):
        for j in range(m): t = t0 + (i * m + j) * dt; v += (w * w * (fuerza(t) - th) - 2 * z * w * v) * dt; th += v * dt
        R.append(th)
    return R
def bala(T, t, g, vx, vy, gr, d):
    """tiro parabolico exacto con dos movimientos: uno parejo con la velocidad de salida y otro que cae (cuadrado del tiempo)."""
    T.move(t, g, vx * d, vy * d, d); T.move(t, g, 0, -.5 * gr * d * d, d, 2, 2)
def rebote(T, t, g, A, per=.42, z=.24, n=4, eje=(0, 1), cen=None, hasta=1e9):
    """lo que hace una suspension despues de un jalon: se va hasta A en un cuarto de vuelta y regresa oscilando, cada media vuelta mas chico. Con cen gira (A en grados); sin cen se mueve A unidades hacia eje."""
    q = math.exp(-z * math.pi / math.sqrt(1 - z * z)); X = [A * (-q) ** i for i in range(n)] + [0.]; p, a = 0., t
    for i, x in enumerate(X):
        d = per * (.25 if i in (0, n) else .5); e = (3, 2) if i == 0 else (13, 1)
        if a + d > hasta: break
        T.rot(a, g, cen, round(x - p, 3), d, *e) if cen else T.move(a, g, (x - p) * eje[0], (x - p) * eje[1], d, *e); p = x; a += d
    return a
def rebote60(T, t, g, A, per=.42, z=.24, n=4, eje=(0, 1), hasta=1e9):
    """el mismo resorte de rebote a golpes de 1/60 s: para dibujos grandes que ademas giran o crecen (a esos el juego les mueve cada pieza en los 240 pasos de cada segundo si el Move dura)."""
    w = 2 * math.pi / per; b = z * w; d = n / 2 * per; pico = math.exp(-b * per / 4); p = 0.; m = int(d * 60)
    for i in range(1, m + 1):
        u = i / 60; x = 0. if i == m else A * math.exp(-b * u) * math.sin(w * u) / pico
        if t + u > hasta: break
        T.move(t + u, g, round((x - p) * eje[0], 3), round((x - p) * eje[1], 3), 0); p = x
    return t + d
def sacude(T, t, f, d):
    """golpe de camara que se va calmando."""
    [T.shake(t + d * a, round(f * b, 2), d * c) for a, b, c in ((0, 1, .28), (.28, .55, .30), (.58, .25, .42))]
def salpica(T, L, k, ve, t, x, y, a0, a1, v0, v1, n, l, gr, rnd, tono=AGUA, op=.58, w=(.6, 1.2), h=0., rebota=0., gordas=.2, abre=.22, dmax=.7, junto=.085):
    """un golpe de gotas o de chispas: rayitas alargadas hacia donde salen (como se ven con el obturador abierto), todas en el mismo tiro parabolico; cada una gira para seguir su curva.
    a0, a1: grados; v0, v1: velocidad; h: cuanto cae por debajo de donde nacio; rebota: con que parte de su velocidad vuelve a subir."""
    a, v = math.radians(rnd.uniform(a0, a1)), rnd.uniform(v0, v1); vx, vy = v * math.cos(a), v * math.sin(a); g = L.group(); i0 = len(L.new); q = k.sub(gr=k.gr + [g]); d = (vy + math.sqrt(max(0, vy * vy + 2 * gr * h))) / gr; corta = d > dmax; d = max(.06, min(d, dmax))
    for j in range(n):
        b = a + rnd.gauss(0, abre); r = rnd.uniform(.45, 1.15); m = v * junto * rnd.random() ** .8; X, Y = x + m * math.cos(b) + rnd.gauss(0, l * .15), y + m * math.sin(b) + rnd.gauss(0, l * .10); c = rnd.choice(tono); u = rnd.uniform(*w)
        if rnd.random() < gordas: q.disc(X, Y, u * .85, c, step=0, ch=ve(op))
        else: ux, uy = math.cos(b), math.sin(b); q.tri((X - uy * u * .6, Y + ux * u * .6), (X - ux * l * r * 1.5, Y - uy * l * r * 1.5), (X + uy * u * .6, Y - ux * u * .6), c, step=0, ch=ve(op if m < v * junto * .7 else op * .75), hd=j % 3 == 2)      # gruesa adelante, delgada atras
    aparta(T, L, i0, g, t); bala(T, t, g, vx, vy, gr, d); da = math.degrees(math.atan2(vy, vx) - math.atan2(vy - gr * d, vx)); da = (da + 180) % 360 - 180
    if abs(da) > 40 and d > .16: c = L.group(); o = q.la.put(GLOWS, x, y + 900, .05, .05, (0, 0, 0), gr=q.gr + [c]); o['135'] = '1'; T.rot(t, g, c, round(da, 1), d, 13, 1)      # el Rotate necesita un centro: va con las gotas
    if rebota and not corta:
        v2 = rebota * abs(vy - gr * d); d2 = 2 * v2 / gr; bala(T, t + d + .005, g, vx * .6, v2, gr, d2); T.alpha(t + d + d2 * .35, g, 0, d2 * .6); T.toggle(t + d + d2, g, False)
    else: T.alpha(t + d * .55, g, 0, d * .45); T.toggle(t + d, g, False)
    return g
def chorro(T, L, s, k, t, x, y, ang, v, e, rnd, n=16, d=.40, abre=.34, c=(.74, .68, .78), G=1.0, op=1.0, f=.17, gota=1.0):
    """agua que arranca una llanta. Todas las gotas salen del mismo punto y al mismo tiempo, asi que cada una va a su velocidad por t: el dibujo entero crece parejo mientras cae medio g por t al cuadrado (fisica exacta con un Scale y un Move).
    ang: grados; v: metros por segundo; e: unidades por metro."""
    g, cen = L.group(), L.group(); i0 = len(L.new); q = k.sub(gr=k.gr + [g]); a0 = math.radians(ang); m = v * e * d * f; o = q.la.put(GLOWS, x, y, .05, .05, (0, 0, 0), gr=q.gr + [cen]); o['135'] = '1'; q.z = k.z + 1; V = lambda u: s.ve(u * op)
    for u, r, w, o_ in ((.26, .36, .15, .30), (.52, .44, .21, .30), (.80, .42, .26, .20)): q.glow(x + math.cos(a0) * m * u, y + math.sin(a0) * m * u, m * r, m * w, sc(c, .92), rot=-ang, ch=V(o_), step=0)
    q.z += 1
    for i in range(6): a = a0 + rnd.gauss(0, abre * .8); r0, r1, w = m * rnd.uniform(.04, .22), m * rnd.uniform(.45, .95), m * rnd.uniform(.007, .013); u, h = math.cos(a), math.sin(a); q.tri((x + u * r0, y + h * r0), (x + u * r1 - h * w, y + h * r1 + u * w), (x + u * r1 + h * w, y + h * r1 - u * w), sc(c, rnd.uniform(.85, 1.2)), ch=V(rnd.choice((.30, .42))), step=0, hd=i > 3)
    q.z += 1
    for i in range(n): a = a0 + rnd.gauss(0, abre); r = m * (.20 + .86 * rnd.random() ** .75); w = gota * m * rnd.uniform(.008, .026) * (1.25 - .5 * r / m); q.disc(x + math.cos(a) * r, y + math.sin(a) * r, w, mix(c, (1, 1, 1), rnd.uniform(0, .75)), ry=w * rnd.uniform(.9, 1.5), ch=V(rnd.choice((.42, .58, .76))), step=0, hd=i % 3 == 2)
    k.z += 4; aparta(T, L, i0, g, t); T.scale(t, g, cen, round(1 / f, 3), round(1 / f, 3), d, 0); T.move(t, g, 0, round(-.5 * 9.81 * G * e * d * d, 2), d, 2, 2); T.alpha(t + d * .40, g, 0, d * .58); T.toggle(t + d, g, False); return g
def cabecea(T, g, cen, A, t0, paso=.03):
    """pone en un grupo los angulos de resorte(): giros instantaneos, y solo cuando se juntan 'paso' grados."""
    ac = A[0]; abs(ac) > .001 and T.rot(t0 - .06, g, cen, round(ac, 3), 0)
    for i, x in enumerate(A[1:], 1):
        d = round(x - ac, 3)
        if abs(d) >= paso: T.rot(t0 + i / HZ, g, cen, d, 0); ac += d
def onda(T, L, k, ve, x, y, t, r0, r1, d, c, gr=(), chata=1.0, op=.58):
    """onda de choque: un aro delgado que se abre de golpe y se deshace."""
    g, cen = L.group(), L.group(); q = k.sub(gr=k.gr + list(gr) + [g]); o = q.la.put(3636, x, y, r0 / 25, r0 / 25 * chata, c, ch=ve(op), zo=q.z + 1, gr=q.gr); p = q.la.put(GLOWS, x, y, .05, .05, (0, 0, 0), gr=q.gr + [cen]); p['135'] = '1'
    T.toggle(.06, g, False); T.toggle(t, g, True); T.scale(t, g, cen, r1 / r0, r1 / r0, d, 3, 2.4); T.alpha(t + d * .3, g, 0, d * .7); T.toggle(t + d + .02, g, False); k.z += 2; return o
def raspa(T, L, s, k, x, y, e, t, d, rnd, gr=(), n=6, a=(163, 177), v=(9, 17), G=1.3, luz=1.0, lado=1):
    """el piso del coche raspa el asfalto: chispas largas que salen hacia atras, caen, rebotan y se apagan, y la lumbre que dejan en el piso mojado. e: unidades por metro; a: grados; v: metros por segundo."""
    f = L.group(); q = k.sub(gr=k.gr + list(gr) + [f]); s.luz(q, x - lado * .25 * e, y, .95 * e, .30 * e, (1, .50, .18), .58); s.luz(q, x, y + .02 * e, .30 * e, .12 * e, (1, .84, .56), .76); T.toggle(.06, f, False); T.toggle(t, f, True); T.alpha(t + d * .6, f, 0, d * .5); T.toggle(t + d * 1.15, f, False); k.z += 1
    for i in range(n): a0, a1 = (a if lado > 0 else (180 - a[1], 180 - a[0])); salpica(T, L, k.sub(gr=k.gr + list(gr)), s.ve, t + d * i / n, x + rnd.uniform(-.10, .10) * e, y + .02 * e, a0, a1, v[0] * e, v[1] * e, 11, .30 * e, 9.81 * e * G, rnd, tono=LUMBRE, op=.76, w=(.014 * e, .034 * e), h=.02 * e, rebota=.60, gordas=.04, abre=.085, dmax=.6, junto=.060)
    k.z += 1
class Flujo:
    """agua que no deja de brotar. Cada gota sigue su tiro parabolico en metros (x, y arriba, z hacia el fondo) y se pinta como la raya que deja mientras el obturador esta abierto. Son M dibujos seguidos que se repiten:
    lo que se va por un lado vuelve a nacer por el otro y la corriente nunca se corta."""
    def __init__(s, sh, v, t0, t1, M=8, paso=1 / 40): s.sh, s.v, s.M, s.paso, s.per = sh, v, M, paso, M * paso; s.G = [sh.L.group() for _ in range(M)]; turnos(v, s.G, round(s.per, 4), t0, t1)
    def brota(s, k, pr, nace_, rnd, n=8, vida=2, g=9.81, obt=.020, w=(.012, .030), tono=AGUA, op=(.76, .58, .42, .30), rebota=0., gr=None, tope=9., dura=None):
        """pr(x, y, z) -> (X, Y, escala) o None; nace_(rnd) -> (x, y, z, vx, vy, vz); dura: segundos que se alcanza a ver cada gota."""
        per = s.per; z1 = k.z; m0 = 0
        for j in range(n):
            x, y, z, vx, vy, vz = nace_(rnd); fase = (j + rnd.random()) / n * per; c = rnd.choice(tono); w_ = rnd.uniform(*w); tc = (vy + math.sqrt(max(0, vy * vy + 2 * g * y))) / g; vb = rebota * abs(vy - g * tc); tf = tc + 2 * vb / g if rebota else tc; tv = min(vida * per, tf, dura * rnd.uniform(.7, 1.15) if dura else 9)
            pos = lambda a: (x + vx * a, (y + vy * a - .5 * g * a * a) if a <= tc else max(0, vb * (a - tc) - .5 * g * (a - tc) ** 2), z + vz * a)
            for m in range(s.M):
                for q_ in range(vida):
                    a = (m * s.paso + fase) % per + q_ * per
                    if a > tv: continue
                    A, B = pr(*pos(max(0, a - obt))), pr(*pos(a))
                    if not A or not B or max(abs(B[0]), abs(B[1]) * 2) > 420: continue
                    e = B[2]; u = min(tope, max(.34, w_ * e)); o = op[min(len(op) - 1, int(a / tv * len(op)))]; q = k.sub(gr=k.gr + [s.G[m]] + (gr or []), hd=j % 3 == 2); q.z = k.z + 1; d = math.dist(A[:2], B[:2]); m0 += 1
                    if d < 1.7 * u: q.disc(B[0], B[1], u * .72, c, step=0, ch=s.v.ve(o))
                    else: nx, ny = -(B[1] - A[1]) / d * u / 2, (B[0] - A[0]) / d * u / 2; f_ = 1 + min(1.2, 1.5 * u / d); q.tri((B[0] + nx, B[1] + ny), (B[0] + (A[0] - B[0]) * f_, B[1] + (A[1] - B[1]) * f_), (B[0] - nx, B[1] - ny), c, step=0, ch=s.v.ve(o))
        k.z = z1 + 2; return m0
    def bruma(s, k, pr, nace_, rnd, n=2, vida=2, g=1.2, r0=.14, r1=.85, c=(.50, .44, .54), op=(.30, .20, .12), gr=None, chata=.72):
        """el agua pulverizada que envuelve las gotas: manchas suaves que se abren y se deshacen por el mismo camino."""
        per = s.per
        for j in range(n):
            x, y, z, vx, vy, vz = nace_(rnd); fase = (j + rnd.random()) / n * per; tv = vida * per; c_ = mix(c, (.80, .74, .84), rnd.uniform(0, .25))
            for m in range(s.M):
                for q_ in range(vida):
                    a = (m * s.paso + fase) % per + q_ * per; u = a / tv; B = pr(x + vx * a, y + vy * a - .5 * g * a * a + r1 * .2 * u, z + vz * a)
                    if not B or abs(B[0]) > 460: continue
                    r = min(150, (r0 + (r1 - r0) * u ** .7) * B[2]); s.v.luz(k.sub(gr=k.gr + [s.G[m]] + (gr or [])), B[0], B[1], r, r * chata, c_, op[min(len(op) - 1, int(u * len(op)))], step=0)
        k.z += 1
def lente(sh, s, k, t0, t1, rnd, n=9, zona=((-330, 330), (-120, 120)), r=(2.2, 6.0), g=()):
    """gotas que se quedan en el vidrio de la camara: cada una es una lupa al reves (oscura arriba, clara abajo) con su brillito; unas se quedan pegadas y otras se juntan, pesan y resbalan a tirones."""
    L, T = sh.L, sh.T
    for i in range(n):
        x, y = rnd.uniform(*zona[0]), rnd.uniform(*zona[1]); u = rnd.uniform(*r); h = L.group(); q = k.sub(gr=k.gr + list(g) + [h]); q.z = k.z + 1; q.disc(x, y, u, (.070, .058, .080), ry=u * 1.14, ch=s.ve(.42)); q.disc(x + u * .06, y - u * .36, u * .72, (.66, .60, .70), ry=u * .62, ch=s.ve(.30)); q.disc(x + u * .10, y - u * .58, u * .46, (.92, .86, .92), ry=u * .26, ch=s.ve(.42), step=0); q.disc(x - u * .34, y + u * .52, u * .17, (1, 1, 1), ch=s.ve(.76)); t = t0 + rnd.uniform(0, .10); T.toggle(.06, h, False); T.toggle(t, h, True)
        if u > (r[0] + r[1]) / 2 and i % 2 == 0:                                     # la que pesa resbala: arranca despacio, se atora y sigue
            d = (t1 - t) * .46; T.move(t + .06, h, rnd.uniform(-2, 2), -u * rnd.uniform(2.2, 3.6), d, 2, 2); T.move(t + .10 + d, h, rnd.uniform(-3, 3), -u * rnd.uniform(4, 8), max(.1, t1 - t - d - .10), 2, 1.6)
    k.z += 8
