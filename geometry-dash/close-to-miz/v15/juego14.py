"""juego14.py: lo que se juega en la calle, dibujado como en las fotos del usuario: muros de ladrillo con losa y neon metido, costados que se ven segun donde va la camara,
luz del neon calculada ladrillo por ladrillo, pinchos con grosor y el reflejo de cada cosa en el asfalto mojado. Los golpes de verdad (ruta.py) no cambian."""
from calle_juego import *
LAD, MOR, CAP = (.150, .137, .158), (.034, .031, .038), (.341, .278, .294)      # ladrillo, junta y losa
ROJ, FIR = (.40, .150, .175), (.93, .85, .84)                                  # losa que recibe luz roja; filo blanco
HZ, HONDO = 846.5, .055                                                        # altura del horizonte y grosor de los muros (parte de la distancia)
mas = lambda a, b, k=1.: tuple(min(1, x + y * k) for x, y in zip(a, b))
class Atras:
    """copia de atras: queda a profundidad f y se corre un poco con la camara; asi los muros y los pinchos ensenan su costado."""
    def __init__(s, C, f, z):
        g = C.L.group(); C.T.lleva(T0 - .004, g, f, TF - T0 + .03); s.k = Tinta(Lay(C.L, (0, 0), [C.m, g], zl=3, ch=C.ch), z); s.k.Z, s.k.g, s.k.t = 2, g, (T0, TF); s.X, s.Y = (lambda x: x + f * (C.cx0 - x)), (lambda y: y + f * (HZ - y))
    def box(s, a, b, c, d, col, gr=None, **q): return (s.k.sub(gr=gr) if gr else s.k).box(s.X(a), s.Y(b), s.X(c), s.Y(d), col, step=0, **q)
    def tri(s, A, B, C, col, gr=None, **q): return (s.k.sub(gr=gr) if gr else s.k).tri(*[(s.X(x), s.Y(y)) for x, y in (A, B, C)], col, step=0, **q)
def agua(s, z=-460, gr=None): k = Tinta(Lay(s.L, (0, 0), [s.m], zl=1, ch=s.ch), z); k.gr = list(gr or []); k.Z, k.g, k.t = 1, s.m, (T0, TF); return k
def completo(s): g = s.L.group(); s.capas.append((g, 'fija')); return [g]          # lo que se dibuje con este grupo entra completo a la pantalla (enlace de vista)
def columna(s, k, x, y, w, sube, baja, c, rnd, ch=None, v=.58, n=5, halo=.30):
    """una luz vista en el asfalto mojado: mas fuerte a la altura que le toca (y), estirada hacia abajo, de orillas suaves, con hebras verticales que tiemblan por turnos."""
    H = sube + baja; b = mix(c, (1, 1, 1), .42); o = lambda v: ch or s.ve(v)
    s.luz(k, x, y + (sube - baja) * .5, w * 2.1, H * .66, c, halo); k.z += 1; k.glow(x, y + (sube - baja) * .32, w * .86, H * .54, c, ch=s.ve(v), step=0); k.z += 1; k.glow(x, y, w * .36, H * .36, b, ch=o(v), step=0)
    for i in range(n): u = (i + rnd.random()) / n * 2 - 1; q = k.sub(gr=k.gr + [s.rizos[i % 3]], hd=True if i % 3 == 2 else None); q.z = k.z; q.glow(x + w * u, y + (sube - baja) * .4 + H * rnd.uniform(-.2, .1), rnd.uniform(.9, 1.9), H * rnd.uniform(.20, .40) * (1 - .4 * abs(u)), mix(c, (1, 1, 1), .14), ch=s.ve(.42), step=0)
def barra_(s, k, x, y, l, c, rnd, ch):
    """un tubo de neon acostado visto en el asfalto: el agua lo corre hacia abajo, asi que no queda la raya sino una mancha alta y blanda, con hebras verticales de distinto largo que tiemblan por turnos."""
    s.luz(k, x, y - 6, l * 1.2 + 8, 22, c, .30); k.z += 1; n = max(2, int(round(l / 5))); d = 2 * l / n; m = max(4, int(round(l / 1.9)))
    for i in range(n):
        u = -1 + (2 * i + 1) / n; q = k.sub(gr=k.gr + [s.rizos[i % 3]]); q.z = k.z; h = 12.5 * (1.05 - .3 * u * u)
        q.glow(x + l * u, y - h * .55, d * 1.25, h, c, ch=s.ve(.42), step=0); q.z += 1; q.glow(x + l * u, y - h * .28, d * 1.1, h * .62, c, ch=s.ve(.42), step=0)
    for i in range(m):
        u = -1 + 2 * (i + rnd.uniform(.15, .85)) / m; b = 1 - .5 * u * u; h = rnd.uniform(5.5, 13) * b; q = k.sub(gr=k.gr + [s.rizos[(i * 2 + 1) % 3]], hd=True if i % 4 == 3 else None); q.z = k.z + 2
        q.glow(x + l * u, y - h * .62 + rnd.uniform(-1, 1.6), rnd.uniform(1.1, 2.5), h, mix(c, (1, 1, 1), rnd.uniform(.08, .30)), ch=ch if i % 3 == 1 else s.ve(.58 if i % 3 else .42), step=0)
    k.z += 2
def ladrillo(s, k, u, v, y0, y1, c, rnd):
    """un ladrillo: cuerpo, canto de arriba con luz, sombra abajo y a veces una grieta o una esquina rota."""
    z = k.z; k.box(u, y0, v, y1, c, step=0); k.z = z + 1; k.box(u + .3, y1 - .8, v - .3, y1, mas(sc(c, 1.5), (.016, .016, .020)), step=0); k.box(u, y0, v, y0 + (y1 - y0) * .26, sc(c, .74), step=0) if rnd.random() < .55 else None; k.z = z + 2; r = rnd.random()
    if r < .13 and v - u > 9: x = rnd.uniform(u + 3, v - 3); m = (y0 + y1) / 2; k.path([(x, y1 - .3), (x + rnd.uniform(-2, 2), m + 1), (x + rnd.uniform(-3, 3), m - 2), (x + rnd.uniform(-4, 4), y0 + .4)], .42, sc(MOR, .6))
    elif r < .24: e = rnd.choice((-1, 1)); x = v if e > 0 else u; k.tri((x, y1), (x - e * rnd.uniform(2.4, 4.5), y1), (x, y1 - rnd.uniform(2, 4)), MOR, step=0)
    elif r < .36: x = rnd.uniform(u, v - 5); k.box(x, y0 + 1.5, x + rnd.uniform(3, 6), y0 + rnd.uniform(3.5, 6), sc(c, 1.22), step=0)
    k.z = z
def muro(s, A, x0, x1, R, yt, rnd, rojo=.4, izq=True, tipo='', neon=None, falta=0):
    """muro bajo: costados, ladrillos, losa con filo de neon y tiras rojas metidas. Devuelve los sitios de sus luces para reflejarlas."""
    L = s.L; g = L.group(); s.capas.append((g, 2.)); k = Mesa(s, 3, -296, [g]).k; w, H = x1 - x0, yt - R; yb = yt - 5.6; n = max(2, round((yb - R) / 11.8)); h = (yb - R) / n; xm = x0 + w * (rojo if izq else 1 - rojo); S = [(x0 - 1.2, xm, izq), (xm, x1 + 1.2, not izq)]
    if neon is None:
        m = max(1, int(w / 120)); neon = [(x0 + w * (i + rnd.uniform(.30, .70)) / m, yb - h * .52, rnd.uniform(8, 13)) for i in range(m)]; neon = [q for q in neon if tipo != 'signo' or abs(q[0] - (x0 + x1) / 2) > 62]
    luz_ = lambda x, y: sum(1.25 * math.exp(-math.hypot(max(0, abs(x - a) - l), (y - b) * 1.25) / 9.5) for a, b, l in neon)
    for j, a in enumerate(A):                                                  # costados: del fondo hacia aca
        t = .50 + .17 * j
        for u, v, r in ((x0, (x0 + x1) / 2, izq), ((x0 + x1) / 2, x1, not izq)): a.box(u, R, v, yb, sc((.30, .115, .140) if r else (.215, .190, .212), t), [g])
        for i in range(1, n): a.box(x0, R + i * h - .4, x1, R + i * h + .4, sc(MOR, .9), [g])
        for u, v, r in S: a.box(u, yb, v, yt, sc((.84, .25, .31) if r else (.60, .53, .54), t + .06), [g], **(dict(ch=s.lz.r) if r else {}))
    s.luz(k, (x0 + x1) / 2, R - 1, w * .56, 7, (.004, .004, .007), .58); k.box(x0, R, x1, yb, MOR); k.z += 1; H_ = []
    if falta: xh = x0 + w * .60; H_ = [(xh, xh + 25, n - 2), (xh + 12, xh + 38, n - 3)]
    for i in range(n):
        y0, a = R + i * h, x0 - rnd.uniform(1, 12)
        while a < x1 - 2:
            l = rnd.uniform(16.5, 25); u, v = max(a, x0) + .45, min(a + l, x1) - .45; a += l
            if v - u < 2.6 or any(p < (u + v) / 2 < q and i == f_ for p, q, f_ in H_): continue
            t = rnd.choice((.70, .80, .88, .95, 1., 1.08, 1.22)) * (.86 if i == n - 1 else 1.) * (.90 if i == 0 else 1.); ladrillo(s, k, u, v, y0 + .5, y0 + h - .4, mas(sc(LAD, t), (.36, .020, .055), luz_((u + v) / 2, y0 + h / 2)), rnd)
    k.z += 3
    for p, q, f_ in H_: y0 = R + f_ * h; k.lin((p, y0 + h), (q, y0 + h), (p, y0 + 2), (.004, .004, .006), ch=s.ve(.76)); k.box(p + 1, y0 + .4, q - 1, y0 + 1.5, sc(LAD, .9), step=0)
    k.lin((x0, R), (x1, R), (x0, R + min(13, H * .4)), (.010, .010, .014), ch=s.ve(.58)); k.box(x0, yb - 1.7, x1, yb + .1, (.010, .009, .012), ch=s.ve(.76)); k.lin((x0, yb), (x1, yb), (x0, yb - 8), (.008, .007, .010), ch=s.ve(.58))
    # losa
    for u, v, r in S: k.box(u, yb, v, yt - 1.2, ROJ if r else CAP, step=0); k.sub().box(u, yb, v, yb + 1.4, sc(ROJ if r else CAP, .50), step=1)
    k.z += 2; a = x0 + rnd.uniform(20, 44)
    while a < x1 - 14: k.box(a, yb, a + .7, yt - 1.6, sc(CAP, .30), step=0); (k.box(a + rnd.uniform(4, 14), yb + 2, a + rnd.uniform(16, 24), yb + 2.6, sc(CAP, .72), step=0) if rnd.random() < .6 else None); a += rnd.uniform(34, 56)
    k.z += 1; s.luz(k, xm, yb + 2.2, 13, 4.5, (.80, .26, .30), .42)
    for u, v, r in S:
        c, ch = (NEO, s.lz.r) if r else (FIR, s.lz.b); k.box(u, yt - 1.75, v, yt + .15, c, ch=ch, step=0)
        if r: k.sub().box(u + .4, yt - 1.15, v - .4, yt - .45, (1, .62, .67), ch=ch, step=1); s.luz(k, (u + v) / 2, yt - 1, (v - u) * .56, 10, NEO, .42); s.luz(k, (u + v) / 2, yt + 2, (v - u) * .62, 19, NEO, .20)
        else: s.luz(k, (u + v) / 2, yt, (v - u) * .55, 6, (.80, .76, .80), .20)
    k.z += 2
    for x, y, l in neon: k.box(x - l - .8, y - 1.9, x + l + .8, y + 1.9, (.030, .010, .016)); k.box(x - l, y - 1.25, x + l, y + 1.25, NEO, ch=s.lz.r); k.box(x - l + .5, y - .30, x + l - .5, y + .50, (1, .60, .66), ch=s.lz.r); s.luz(k, x, y, l * 1.45, 8.5, NEO, .42); s.luz(k, x, y, l * 2.3, 17, NEO, .20)
    k.z += 1; return dict(k=k, g=g, S=S, neon=neon, yb=yb, x0=x0, x1=x1, yt=yt)
def signo(s, M, X, R, y1, W=47):
    """letrero de focos con cuatro flechas que corren; las apagadas se alcanzan a ver."""
    k = M['k']; y0 = R + 1.2; k.box(X - W - 2.6, R - .2, X + W + 2.6, y1 + 2.2, (.105, .098, .112)); k.box(X - W - 2.6, y1 + 1.3, X + W + 2.6, y1 + 2.3, (.42, .385, .40)); k.box(X + W + .6, R, X + W + 2.6, y1 + 1.3, (.215, .200, .220), step=0); k.box(X - W, y0, X + W, y1, (.028, .012, .018)); k.z += 1; [k.box(X - W, y0 + (y1 - y0) * i / 7, X + W, y0 + (y1 - y0) * i / 7 + .35, (.090, .026, .042), ch=s.ve(.58), step=0) for i in range(1, 7)]
    s.luz(k, X, (y0 + y1) / 2, W * 1.1, 17, NEO, .30); k.z += 1; h = (y1 - y0) * .72; Y = (y0 + y1) / 2; e = h * .62; V = []
    for i in range(4):
        x = X - W + 17 + 19.6 * i; V.append(x)
        for d in (-1, 1): P = [(x - h * .50, Y + d * h / 2), (x - h * .50 + e, Y + d * h / 2), (x + e, Y - d * .15), (x, Y - d * .15)]; k.quad(*P, (.185, .040, .068), step=0); q = k.sub(); q.z += 1; q.quad(*P, NEO, ch=s.flechas[i], step=0); q.z += 1; q.line(x - h * .50 + e * .55, Y + d * h * .44, x + e * .52, Y + d * .5, 1.1, (1, .52, .58), ch=s.flechas[i], step=0)
    k.z += 3; [k.disc(X + a * (W + 1.3), y, .55, (.40, .38, .40), step=0) for a in (-1, 1) for y in (y0 + 1.5, y1 - .5)]; M['signo'] = (V, Y, h, e)
def barrera(s, M, x0, x1, y0, y1):
    """tabla de aviso con franjas rojas y negras."""
    k = M['k']; k.box(x0, y0, x1, y1, (.060, .050, .058)); k.z += 1; a = x0 + 2; d = (y1 - y0) * .9
    while a + 8 < x1: k.quad((a, y0 + .5), (min(a + 6, x1), y0 + .5), (min(a + 6 + d, x1), y1 - .6), (a + d, y1 - .6), (.50, .135, .150), step=0); a += 12.4
    k.z += 1; k.box(x0, y1 - .7, x1, y1, (.42, .36, .37)); k.box(x0, y0, x1, y0 + .5, (.02, .018, .022))
def tubo(s, M, x0, x1, y):
    """tubo que corre al pie del muro y dobla hacia el piso."""
    k = M['k']; k.box(x0, y - 2.3, x1, y + 2.3, (.120, .110, .124)); k.box(x0, y + .7, x1, y + 1.5, (.30, .275, .295), step=1); k.box(x0, y - 2.3, x1, y - 1.2, (.050, .046, .054), step=0); [k.box(x - 1.2, y - 2.9, x + 1.2, y + 2.9, (.165, .150, .168), step=1) for x in (x0 + 14, (x0 + x1) / 2, x1 - 4)]; k.box(x1 - 2.3, M['R'], x1 + 2.3, y, (.105, .096, .110)); k.disc(x1, y, 2.4, (.145, .132, .148)); k.box(x1 - .9, M['R'], x1 - .1, y - 1, (.25, .23, .25))
def espejo14(s, M, R, rnd):
    """el muro visto en el asfalto, boca abajo: su cuerpo tapa las luces de atras y acaba en un difuminado; el filo, los tubos y las flechas salen a su altura, corridos hacia abajo."""
    rnd = random.Random(int(M['x0'] * 3 + M['yt']))                            # su propio azar: el agua no cambia de sitio los tubos del muro
    f = .90; x0, x1, H = M['x0'], M['x1'], M['yt'] - R; k = agua(s, -462, [M['g']]); B = min(H * f, 58); c = (.070, .063, .075)
    k.box(x0, R - B * .60, x1, R - .5, c, ch=s.ve(.76), step=0); k.lin((x1, R - B * .60), (x0, R - B * .60), (x1, R - min(B * 1.12, 58)), c, ch=s.ve(.76), step=0); k.z += 1
    for i in range(int((x1 - x0) / 24)): x = rnd.uniform(x0 + 4, x1 - 4); w = rnd.uniform(1.5, 6); y = rnd.uniform(.35, .95) * B; k.lin((x + w, R - 1.6), (x - w, R - 1.6), (x + w, R - y), (.170, .158, .182) if i % 2 else (.030, .028, .034), ch=s.ve(.30), step=0)      # los ladrillos, corridos
    k.box(x0, R - 1.6, x1, R - .3, (.010, .010, .013), ch=s.ve(.76), step=0); yc = R - H * f
    for u, v, r in M['S']:                                                     # el filo de arriba: luz suave, sin raya
        n = max(1, int(round((v - u) / 25))); d = (v - u) / n; y = max(yc, R - 50); t = sc(NEO, .90) if r else sc(FIR, .56); q0 = .42 if yc > R - 50 else .20
        for i in range(n): x = u + d * (i + .5); q = k.sub(gr=k.gr + [s.rizos[i % 3]]); q.z = k.z; q.glow(x, y - 1.5 + rnd.uniform(-1.4, 1.4), d * .82, rnd.uniform(6, 9.5), t, ch=s.ve(q0), step=0); q.glow(x + rnd.uniform(-.4, .4) * d, y - 5, rnd.uniform(2, 4.5), rnd.uniform(9, 15), t, ch=s.ve(.30 if q0 > .3 else .20), step=0)
        if r: s.luz(k, (u + v) / 2, y - 3, (v - u) * .54, 16, NEO, .20)
    for x, y, l in M['neon']: k.z += 1; barra_(s, k, x, max(R - (y - R) * f, R - 46), l, NEO, rnd, s.lz.r)
    if 'signo' in M:
        V, Y, h, e = M['signo']; Y = R - (Y - R) * f; k.z += 1; s.luz(k, sum(V) / 4, Y - 3, 52, 20, NEO, .30); k.z += 1; m = 8
        for i, x in enumerate(V):                                              # cada flecha: la misma forma, en tramos que siguen uno a otro y se ondulan; abajo mas apagada
            o = rnd.uniform(0, 6); xi = lambda u: x - h * .5 * abs(u) + (.5 + .5 * (1 - u)) * math.sin(u * 6.5 + o); q = k.sub(gr=k.gr + [s.rizos[i % 3]]); q.z = k.z; U = [1 - 2 * j / m for j in range(m + 1)]
            for a, b in zip(U, U[1:]): q.aff(SOLID, (xi(a) + xi(b) + e) / 2, Y + (a + b) / 2 * h * .66, e, 0, xi(a) - xi(b), (a - b) * h * .66 + .08, sc(NEO, .62 + .22 * (a + b) / 2), ch=s.flechas[i])
            k.glow(x + e * .5, Y - h * .55, e * 1.1, h * .8, NEO, ch=s.ve(.20), step=0)
def pinchos14(s, A, P, R):
    """pinchos: filo blanco grueso, centro negro con un poco de luz al pie, su grosor detras y el zigzag roto en el agua."""
    for y in sorted({q[1] for q in P}):
        xs = sorted(q[0] for q in P if q[1] == y); G = [[xs[0]]]; [G[-1].append(x) if x - G[-1][-1] < 30 else G.append([x]) for x in xs[1:]]
        for g in G:
            gr = s.L.group(); s.capas.append((gr, 2.)); k = Mesa(s, 3, -230, [gr]).k; m = (g[0] + g[-1]) / 2; rnd = random.Random(int(m)); s.luz(k, m, y + 8, (g[-1] - g[0]) / 2 + 22, 19, (.90, .88, .95), .20); k.z += 1
            for a, c, d in ((A[1], (.200, .195, .225), 0), (A[3], (.42, .41, .46), 0)):
                a.k.z += 40; [a.tri((x - 10, y - .2), (x, y + 21.4), (x + 10, y - .2), c, [gr]) for x in g]; a.k.z -= 40
            [k.tri((x - 10, y - .2), (x, y + 21.6), (x + 10, y - .2), NEB, ch=s.lz.b, step=0) for x in g]; k.z += 1; [k.tri((x - 7.3, y + 1.45), (x, y + 17.3), (x + 7.3, y + 1.45), (.020, .019, .026), step=0) for x in g]; k.z += 1; [k.tri((x - 7.3, y + 1.45), (x, y + 8.6), (x + 7.3, y + 1.45), (.105, .100, .122), ch=s.ve(.58), step=0) for x in g]; k.z += 1; [k.tri((x + 7.3, y + 1.45), (x + .2, y + 16.8), (x + 3.0, y + 1.45), (.060, .057, .072), ch=s.ve(.58), step=0) for x in g]
            y0 = R - (y - R) * .92
            if y0 < R - 40: continue
            q = agua(s, -440, [gr]); s.luz(q, m, y0 - 9, (g[-1] - g[0]) / 2 + 16, 13, (.62, .62, .70), .12); q.z += 1
            for x in g:                                                        # el pincho boca abajo: centro oscuro y filo claro que se ondula y se apaga hacia la punta
                q.tri((x - 9, y0 - .8), (x, y0 - 17.6), (x + 9, y0 - .8), (.030, .029, .036), ch=s.ve(.42), step=0); o = rnd.uniform(0, 6); p = q.sub(gr=q.gr + [s.rizos[int(x) % 3]]); p.z = q.z + 1
                for d in (-1, 1):                                              # cada filo, corrido hacia abajo por el agua: claro arriba y se deshace solo
                    A_, B_ = (x + d * 9.2, y0 - .8), (x + .3 * math.sin(o), y0 - 18.4)
                    for h, v in ((9.5, .42), (4.5, .30), (-2.6, .42)): p.lin(A_, B_, (A_[0], A_[1] - h), (.80, .80, .88), ch=s.ve(v), step=0)
def pad14(s, k, x, R, t, i):
    """placa de metal en el piso con anillo rojo, columna de luz y chispas que suben. Al pisarla la columna se dispara."""
    L, T = s.L, s.T; g = L.group(); rnd = random.Random(i + 40); k.quad((x - 25, R - 4.6), (x + 25, R - 4.6), (x + 20.5, R + 2.4), (x - 20.5, R + 2.4), (.060, .056, .066)); k.quad((x - 24, R - 3.9), (x + 24, R - 3.9), (x + 20, R + 1.9), (x - 20, R + 1.9), (.150, .140, .158)); k.quad((x - 25, R - 4.6), (x + 25, R - 4.6), (x + 24.6, R - 3.9), (x - 24.6, R - 3.9), (.36, .33, .35)); [k.disc(x + a * b, y, .7, (.42, .39, .41), ry=.36, step=0) for a in (-1, 1) for b, y in ((21.5, R - 3), (18.4, R + 1.2))]
    k.disc(x, R - 1, 17.2, (.030, .026, .032), ry=2.9); k.disc(x, R - .9, 15.8, (.44, .40, .43), ry=2.55); k.disc(x, R - .9, 14.4, (.040, .022, .030), ry=2.2); s.luz(k, x, R - .5, 30, 9, NEO, .58); k.disc(x, R - .8, 12.6, NEO, ry=1.75, ch=s.lz.r); k.disc(x, R - .7, 9.4, (1, .76, .78), ry=1.05, ch=s.lz.r)
    c = s.punto(k, x, R, g); q = k.sub(gr=g); q.z = k.z + 1; q.lin((x - 13, R - .5), (x + 13, R - .5), (x - 13, R + 47), (1, .20, .30), ch=s.ve(.42)); q.lin((x - 7, R - .5), (x + 7, R - .5), (x - 7, R + 34), (1, .46, .52), ch=s.ve(.42)); [q.lin((x + a - .5, R - .5), (x + a + .5, R - .5), (x + a - .5, R + b), (1, .62, .66), ch=s.ve(.42)) for a, b in ((-12.4, 40), (12.4, 44), (-5, 28), (6, 24))]; s.luz(q, x, R + 14, 22, 24, NEO, .30); k.z = q.z + 1
    [k.sub(gr=s.chis[j % 3]).box(x + a - e, R + 3 + b - e, x + a + e, R + 3 + b + e, (1, .60, .64), step=0) for j in range(9) for a, b, e in ((rnd.uniform(-10, 10), rnd.uniform(0, 12), rnd.uniform(.55, 1.15)),)]
    a = agua(s, -430, completo(s)); a.lin((x + 13, R - 2), (x - 13, R - 2), (x + 13, R - 40), NEO, ch=s.ve(.30), step=0); a.z += 1; columna(s, a, x, R - 13, 13, 12, 30, NEO, rnd, s.lz.r, .58, 7, .42); T.scale(t, g, c, 1.5, 2.6, .07, 3); T.scale(t + .08, g, c, 1.5, 2.6, .34, 3, div=True); onda(s, x, R + 1, t, 1.0, .20, NEO)
def orbe14(s, k, x, y, t, i, R): orbe(s, k, x, y, t, i); a = agua(s, -428, completo(s)); columna(s, a, x, R - 31, 12, 16, 22, NEO, random.Random(i + 90), s.lz.r, .42, 6)
def aro_agua(s, x, y, t, R, blanco, rnd):
    """el portal visto en el asfalto: el arco de abajo, boca abajo, con su orilla ondulada, y su luz. Se apaga junto con el portal."""
    g = completo(s); k = agua(s, -424, g); f = .90; yc = R - (y - R) * f; c = (.84, .84, .96) if blanco else NEO; b = (1, 1, 1) if blanco else (1, .60, .66); a, h = 20.5, 53 * f; u1 = math.acos(max(-1., min(1., (R - 56 - yc) / h))); n = 7
    columna(s, k, x, max(yc + h, R - 48), 17, 12, 26, c, rnd, None, .30, 6, .30); k.z += 1; P = lambda u, d: (x + d * a * math.sin(u) + .8 * math.sin(u * 9) * (u > 0), yc + h * math.cos(u))
    for d in (-1, 1):
        for i in range(n): u, v = u1 * i / n, u1 * (i + 1) / n; q = k.sub(gr=k.gr + [s.rizos[i // 3 % 3]]); q.z = k.z; o = s.ve((.58, .58, .42, .42, .30, .30, .20)[i]); q.line(*P(u, d), *P(v * 1.02, d), 4.2 + .3 * i, c, ch=o, step=0); q.z += 1; q.line(*P(u, d), *P(v * 1.02, d), 1.5, b, ch=o, step=0)
    s.T.alpha(t + .08, g[0], 0, .22)
def cubo_luz(s, r, ev):
    """la sombra del cubo sobre lo que pisa y su luz en el asfalto: van pegadas al jugador y cambian de altura al pasar de un muro a otro."""
    L, T = s.L, s.T; g, a = L.group(), L.group(); x0 = L.x(T0); R = r['R']; k = Mesa(s, 3, -60, [g]).k; P = sorted(r['plat']); s.luz(k, x0, R + .4, 21, 3.4, (0, 0, .004), .76); q = agua(s, -426, [a]); columna(s, q, x0, R - 17, 11, 14, 24, (.80, .80, .88), random.Random(8), None, .30, 6, .20); d = TF - T0
    for w in (g, a): T.lleva(T0 - .004, w, 1, d + .02)
    y = R; E = sorted([(p[0], p[2]) for p in P if p[0] > x0] + [(p[1], R) for p in P if p[1] > x0]); b0 = next((p[2] for p in P if p[0] <= x0 <= p[1]), R); E = [(x0 - 3, b0)] + E
    for i, (x, h) in enumerate(E):
        if i + 1 < len(E) and abs(E[i + 1][0] - x) < 2 and h == R: continue
        if h != y: T.move(max(T0 - .003, L.t(x)), g, 0, h - y, 0); T.alpha(max(T0 - .003, L.t(x)), a, {795.: 1, 825.: .55, 855.: .25}[h], .06); y = h
def juego(s):
    """todo lo que se juega entre los dos aros."""
    from fisica import corre; from ruta import mundo; import previa
    L, T, sh = s.L, s.T, s.sh; r = ruta(L); R = r['R']; rnd = random.Random(12); golpes(L, r); s.lz.n = s.ch; s.chis = [L.group() for _ in range(3)]; k = Mesa(s, 3, -200).k; P = r['plat']; X0 = r['X']; tu = lambda u: tq(44, u)
    A = [Atras(s, HONDO * f, -330 + 6 * j) for j, f in enumerate((1., .75, .5, .25))]
    D = [dict(rojo=.42, izq=False), dict(rojo=.36, izq=True), dict(rojo=.38, izq=True, falta=1), dict(rojo=.52, izq=True, tipo='signo'), dict(rojo=.40, izq=False, tipo='signo'), dict(rojo=.5, izq=True)]
    for i, ((a, b, y), d) in enumerate(zip(P, D)):
        if i == 2: w = b - a; d['neon'] = [(a + w * .30, R + 30, 30), (a + w * .72, R + 41, 13), (a + w * .235, R + 19, 7)]
        M = muro(s, A, a, b, R, y, rnd, **d); M['R'] = R
        if d.get('tipo') == 'signo': signo(s, M, (a + b) / 2, R, M['yb'] - 1.9)
        if i == 4: barrera(s, M, a + 6, a + 66, M['yb'] - 9.5, M['yb'] - 1.4)
        if i == 2: tubo(s, M, a + 1, a + 118, R + 9)
        espejo14(s, M, R, rnd)
    pinchos14(s, A, r['pin'], R)
    for i, ((x, y, _), u) in enumerate(zip(r['pads'], (8, 32, 56))): pad14(s, k, x, R, tu(u), i)
    for i, ((x, y, _), u) in enumerate(zip(r['orb'], (12, 36, 40, 60))): orbe14(s, k, x, y, tu(u), i, R)
    v, ev, tr = corre(mundo(r), 31940., 840., r['clics'], X0(63.76), suelo=True); assert v, ev; salpica(s, k, [(L.t(e[1]), e[1], e[2] - 15) for e in ev if e[0] == 'cae']); cubo_luz(s, r, ev)
    for i, (g, m) in enumerate(zip(s.chis, (0, 3, 5))):                        # chispas de los pads: suben, se apagan y vuelven abajo
        x = (3, -3, 2)[i]; s.compas([(m, 1007, alf_(g, 1, .08)), (m, 901, mov_(g, x, 42, .80, 0)), (m + 4, 1007, alf_(g, 0, .30)), (m + 7, 901, mov_(g, -x, -42, 0, 0))], 2); T.alpha(.06, g, 0)
        if i: T.move(.06, g, x, 42, 0)
    s.compas([(i, 1006, dict(k51=c, k45=.02, k46=.05, k47=.20, k7=int(red(1.5)[0] * 255), k8=0, k9=0)) for i, c in enumerate(s.flechas)], 4)
    for t, y, bl in ((T0, 877, False), (TF, r['aro'] and 890, True)): previa.anillo(sh, L.x(t), y, t, s.lz, rnd, 82.0 if t == T0 else 86.0, blanco=bl); aro_agua(s, L.x(t), y, t, R, bl, rnd)
