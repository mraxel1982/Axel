"""La carrera (compases 53 a 55): persecucion por detras, toma de lado con tunel y toma baja de frente. La calle avanza por modulos que crecen desde el punto de fuga (via.py);
lo que es continuo (muros, fachadas, asfalto) va fijo, porque avanzando no cambia. El cielo, la luna y la ciudad son los de los escenarios, y el viento, el publico y las flechas usan los mismos bucles."""
from tomas import *
from via import Via, ViaR, fit
from vec import recorta_caja
def plato3(sh):
    """cielo, luna y ciudad de la persecucion: lo que asoma por encima de la calle que corre."""
    return escenario(sh, 'P3', 1.2, lambda P, a, b: fondo(P, lambda: base(P, a, b, partes=LEJOS, ya=a - tq(48, 12))))
def plato4(sh):
    """lo mismo mirando para atras, para el rebase."""
    return escenario(sh, 'P4', .46, lambda P, a, b: fondo(P, lambda: base2(P, a, b, partes=LEJOS)), seed=11)
BRU = (.215, .186, .245)                                                        # bruma del horizonte
CAMPO = (440, 235)                                                              # lo que se llega a ver: lo demas se recorta
def ruta(clase, sh, k, g, cen, t0, t1, per, vp, f, h, D=20, S=7, near=.22, cuts=(3.2, 1.4, .6), off=0.0):
    """la calle que avanza (Via) o que se aleja (ViaR), pintada en la capa de la toma."""
    V = clase.__new__(clase); L = sh.L; V.sh, V.L, V.T, V.t0, V.t1, V.per, V.vp, V.f, V.h, V.D, V.S, V.near, V.cuts, V.off = sh, L, sh.T, t0, t1, per, vp, f, h, D, S, near, cuts, off; V.la, V.g, V.cen, V.mods, V.fin, V.B, V.ntr = k.la, g, cen, {}, {}, (t1 - t0) / per, 0; return V
TIC, NG = 1 / 60, 5                                                             # un golpe del reloj y cuantos golpes dura cada tramo (media distancia entre modulos)
PER = 2 * NG * TIC                                                              # segundos por modulo: dos tramos exactos
class Reloj:
    """lo que crece, gira o se corre en una toma de carrera va al compas de un solo reloj de 60 golpes por segundo. Un Scale o un Rotate que dura hace que el juego toque cada pieza en los 240 pasos
    de fisica de cada segundo; aqui cada golpe es instantaneo y se toca 60 veces: se ve igual a 60 cuadros y cuesta la cuarta parte. Cada tramo es un grupo que se vuelve a llamar solo NG veces."""
    def __init__(s, sh, t0, t1): s.sh, s.L, s.T, s.t0, s.t1 = sh, sh.L, sh.T, t0, t1; s.n = int(math.ceil((t1 - t0) / (NG * TIC) - .05)); s.A = [[] for _ in range(s.n)]
    def t(s, i): return s.t0 + i * NG * TIC
    def escala(s, i, g, c, F):
        """en el tramo i, el grupo g crece F veces alrededor de c."""
        if 0 <= i < s.n and abs(F - 1) > 1e-4: s.A[i].append((2067, dict(k51=g, k71=c, k150='%.5f' % F ** (1 / NG), k151='%.5f' % F ** (1 / NG), k10=0)))
    def gira(s, i, g, c, a):
        if 0 <= i < s.n and abs(a) > 1e-3: s.A[i].append((1346, dict(k51=g, k71=c, k68='%.4f' % (a / NG), k10=0)))
    def corre(s, i, g, dx, dy=0):
        if 0 <= i < s.n and abs(dx) + abs(dy) > 1e-2: s.A[i].append((901, dict(k51=g, k28='%.4f' % (dx / NG), k29='%.4f' % (dy / NG), k10=0)))
    def cierra(s):
        for i, A in enumerate(s.A):
            if not A: continue
            m = s.L.group(); [s.sh.spawned(m, q, **kv) for q, kv in A]; s.sh.spawned(m, 1268, k51=m, k63='.0166'); s.sh.fire(s.t(i), m); s.T.toggle(min(s.t1, s.t(i) + (NG - .5) * TIC), m, False)
        return s
def reparto(n, e=1.0, s=0.0):
    """n pesos que suman 1: suben y bajan como un seno (s = 0) o cargados hacia el final (s > 0) o hacia el principio (s < 0)."""
    w = [math.sin(math.pi * (i + .5) / n) ** e if not s else ((i + .7) / n) ** s if s > 0 else ((n - i - .3) / n) ** -s for i in range(n)]; return [v / sum(w) for v in w]
def temblor(sh, g, t0, t1, a=.6, per=4 * TIC):
    """vibracion del motor a saltitos: dos movimientos instantaneos por vuelta."""
    return sh.loop(t0, t1, lambda m: (sh.spawned(m, 901, k51=g, k28=0, k29=a, k10=0), sh.spawned(m, 901, dly=round(per / 2 - .0001, 4), k51=g, k28=0, k29=-a, k10=0)), round(per - .0001, 4))
def tres(V, R, n, cortes=(1.5, 3.5)):
    """modulo n en tres versiones: completa cerca de la camara, sencilla a media distancia y de pocas piezas a lo lejos, donde no se nota. Devuelve [(grupo, version)], con 0 la completa.
    Los dibujos se hacen a distancia 1, como en Via.group; el Reloj los acerca (o los aleja) tramo a tramo."""
    L, T, c, F = V.L, V.T, V.cen, []; atras = isinstance(V, ViaR); de = lambda z: sum(z > q + .01 for q in cortes)
    for i in range(R.n):
        a = V.near + i / 2 - n if atras else n - i / 2; b = a + .5 if atras else a - .5
        if (a < V.near - .01 or a > V.S - .01) if atras else (a > V.S + .01 or a < V.near + .01): continue
        v = de(max(a, b)); (F[-1][2].append((i, a, b)) if F and F[-1][1] == v else F.append((L.group(), v, [(i, a, b)])))
    for g, v, Q in F:
        i, z, _ = Q[0]; pre = max(.06, R.t(i) - .25 - (n % 7) * .01)
        if abs(z - 1) > .01: T.scale(pre, g, c, max(z, 1 / z), max(z, 1 / z), 0, div=z > 1)
        if i: T.toggle(max(.05, V.t0 - .15), g, False); T.toggle(R.t(i) - .002, g, True)
        for i, a, b in Q: R.escala(i, g, c, a / b if atras or b > V.near else (a / V.near) ** (.5 / (a - V.near)))
        e = R.t(i + 1) if atras or b > V.near else R.t(i) + (a - V.near) * V.per
        if e < V.t1 - .03: T.toggle(e - .002, g, False)
    return [(g, v) for g, v, _ in F]
def bruma(c, z): return mix(c, BRU, 1 - math.exp(-max(0, z - .4) / 7.5))
def placa(k, P, c, **kw):
    """poligono recortado a lo que se ve."""
    R = recorta_caja(list(P), *CAMPO)
    if len(R) >= 3: k.poly(R, c, **kw)
def capa2(sh, t0, t1, s, vp):
    """capa de la toma por delante de los escenarios; devuelve pintor, grupo y el centro de las perspectivas."""
    k, g = capa1(sh, t0, t1); return k, g, s.punto(k, *vp)
Z_ = (.15, .22, .33, .52, .85, 1.5, 2.8, 5.2, 9.5)
def reparte(sh, n0, zl=5, capas=None):
    """numera de corrido los niveles de pintado de lo que la toma puso desde n0 y los reparte en capas, dentro de lo que ya se sabe que el juego respeta (2400 niveles por capa).
    Cuando entra una pieza en pantalla el juego recorre todas las que van detras de ella en su capa: con las piezas repartidas en varias capas recorre muchas menos."""
    O = [o for o in sh.L.new[n0:] if o.get('24') == str(zl) and '25' in o]; r = {v: i for i, v in enumerate(sorted({int(o['25']) for o in O}))}; Z = capas or (zl, zl + 2); n = len(r); C = [0] * n
    for o in O: C[r[int(o['25'])]] += 1
    corte, ac, k = [0] * n, 0, 0; pide = max(0, n - 2400 * (len(Z) - 1)); ini = 0
    for i in range(n):
        if k < len(Z) - 1 and (ac >= sum(C) * (k + 1) / len(Z) or i - ini >= 2400) and n - i <= 2400 * (len(Z) - 1 - k): k += 1; ini = i
        corte[i] = (k, i - ini); ac += C[i]
    assert all(q < 2400 for _, q in corte)
    for o in O: k, q = corte[r[int(o['25'])]]; o['24'] = str(Z[k]); o['25'] = str(q - 990)
    return n
def corredor(k, s, V, X=7.6, alto=1.05, lz=None):
    """lo que no cambia al avanzar: el filo rojo, el muro y el barandal de cada lado."""
    P = V.P
    for sg in (-1, 1):
        q4 = lambda a, b, x0, x1, y0, y1, c, **q: placa(k, [P(sg * x0, y0, a), P(sg * x0, y0, b), P(sg * x1, y1, b), P(sg * x1, y1, a)], c, **q)
        for a, b in list(zip(Z_, Z_[1:]))[::-1]:                                # de lejos a cerca: el panel de atras no debe tapar el filo del tramo de adelante
            m = (a * b) ** .5; q4(a, b, X + .5, X + .5, alto - .2, alto + .78, bruma((.040, .034, .048), m)); q4(a, b, X + .5, X + .5, alto + .70, alto + .78, bruma((.170, .150, .190), m), step=0); q4(a, b, X, X, 0, alto, bruma((.054, .046, .064), m)); q4(a, b, X, X, 0, alto * .14, bruma((.020, .017, .026), m)); q4(a, b, X, X, alto * .82, alto, bruma((.118, .102, .136), m), step=0); q4(a, b, X, X, alto, alto + .12, ROV, ch=lz.r); q4(a, b, X, X, alto + .035, alto + .085, (1, .62, .66), ch=lz.r)
            for y in (alto + .55, alto + 1.05): q4(a, b, X, X, y, y + .035, bruma((.200, .176, .224), m), step=0)
            q4(a, b, X, X, 0, -alto - .75, (.016, .013, .020), ch=s.ve(.76)); q4(a, b, X, X, -alto - .02, -alto - .13, sc(ROV, .50), ch=lz.r); q4(a, b, X, X, -alto - .05, -alto - .092, (.70, .34, .38), ch=lz.r)      # el muro y su neon, de cabeza en lo mojado
            q4(a, b, X - .05, X - .95, 0, 0, (.62, .07, .13), ch=s.ve(.30)); q4(a, b, X - .95, X - 1.05, 0, 0, (.66, .60, .64), ch=s.ve(.58), step=0)
def fachadas(k, s, V, X=15.5, lz=None):
    """plano de edificios de cada lado: franjas de pisos que corren al punto de fuga y una linea de neon."""
    P = V.P
    for sg in (-1, 1):
        for a, b in zip(Z_, Z_[1:]):
            m = (a * b) ** .5; q4 = lambda y0, y1, c, **q: placa(k, [P(sg * X, y0, a), P(sg * X, y0, b), P(sg * X, y1, b), P(sg * X, y1, a)], c, **q); H = 12.5 if sg < 0 else 15.5; q4(0, H, bruma((.058, .048, .066), m)); q4(0, 3.5, bruma((.036, .030, .042), m)); [q4(y, y + .28, bruma((.112, .096, .126), m), step=0) for y in (3.5, 6.9, 10.3)]; q4(H - .5, H, bruma((.150, .130, .168), m), step=0); q4(3.86, 3.98, ROV if sg < 0 else (1, .72, .44), ch=lz.r if sg < 0 else lz.c); q4(-2.2, -H, (.013, .011, .017), ch=s.ve(.76)); q4(-3.80, -4.06, sc(ROV if sg < 0 else (1, .72, .44), .34), ch=lz.r if sg < 0 else lz.c)
def asfalto2(k, s, V, luna=None):
    """asfalto mojado liso: base, brillo del horizonte y rayas finas que parpadean (la textura que corre bajo la camara)."""
    vx, vy = V.vp; k.box(-CAMPO[0], -CAMPO[1], CAMPO[0], vy + .8, (.044, .037, .052)); k.lin((-CAMPO[0], vy + .8), (CAMPO[0], vy + .8), (-CAMPO[0], vy - 50), (.190, .162, .208)); k.lin((-CAMPO[0], -165), (CAMPO[0], -165), (-CAMPO[0], -60), (.020, .017, .026)); rnd = random.Random(21); G = s.comp('textura', 3)
    k.z += 1; [placa(k, [V.P(x - .17, 0, .15), V.P(x + .17, 0, .15), V.P(x + .17, 0, 6), V.P(x - .17, 0, 6)], c_, ch=s.ve(.42), step=0) for x, c_ in ((-2.55, (.020, .017, .025)), (-.92, (.020, .017, .025)), (.92, (.020, .017, .025)), (2.55, (.020, .017, .025)), (-2.32, (.170, .146, .186)), (1.16, (.170, .146, .186)))]
    if luna is not None: s.luz(k, luna, vy - 44, 60, 60, (.52, .46, .56), .30); s.luz(k, luna, vy - 40, 24, 56, (.86, .78, .82), .30)
    k.z += 1
    for i in range(42):
        x = rnd.uniform(-7, 7); a = rnd.uniform(.17, .62); b = a * rnd.uniform(1.25, 1.9); w = rnd.uniform(.012, .045); placa(k.sub(gr=G[i % 3]), [V.P(x - w, 0, a), V.P(x + w, 0, a), V.P(x + w, 0, b), V.P(x - w, 0, b)], rnd.choice(((.150, .130, .168), (.018, .015, .022), (.250, .215, .270), (.300, .100, .130))), ch=s.ve(rnd.choice((.42, .58))), step=0)
    k.z += 1
def textura(s, t0, t1):
    """tres juegos de rayas que se turnan 25 veces por segundo."""
    G = s.comp('textura', 3); turnos(s, G, .12, t0, t1)
def quietos(s):
    """los mismos canales de luz, sin los bucles de viento ni de brincos: lo que pasa volando en medio segundo no los necesita."""
    q = SimpleNamespace(**s.__dict__); q.luz, q.ve = s.luz, s.ve; q.vi = q.va = q.hj = q.fl = q.rizos = [None] * 3; q.vent = [None] * 5; return q
def farola(k, s, V, x, sg, lz, h=7.4, v=0):
    """farola de carretera: poste, brazo, lampara, halo y su reflejo largo en lo mojado."""
    P, u = V.P, V.n(1); (x0, y0), (x1, y1) = P(x, 0), P(x, h); br = P(x - sg * 2.1, h + .32); O, H = (.075, .066, .084), (.240, .200, .190)
    if v: k.line(x0, y0, x1, y1, .18 * u, O); k.line(x1, y1 - .05 * u, *br, .13 * u, O, step=0) if v == 1 else None; k.box(br[0] - .56 * u, br[1] - .17 * u, br[0] + .56 * u, br[1] + .02 * u, (1, .92, .74), ch=lz.c); s.luz(k, br[0], br[1] - .1 * u, 2.6 * u, 2.1 * u, FAR, .58); return
    k.quad((x0 - .11 * u, y0), (x0 + .11 * u, y0), (x1 + .07 * u, y1), (x1 - .07 * u, y1), O); k.line(x1, y1 - .05 * u, *br, .13 * u, O, step=0); k.line(x0 - sg * .06 * u, y0 + u, x1 - sg * .04 * u, y1, .045 * u, H); k.quad((br[0] - .62 * u, br[1] - .10 * u), (br[0] + .62 * u, br[1] - .10 * u), (br[0] + .44 * u, br[1] + .17 * u), (br[0] - .44 * u, br[1] + .17 * u), O); k.box(br[0] - .56 * u, br[1] - .17 * u, br[0] + .56 * u, br[1] - .03 * u, (1, .92, .74), ch=lz.c); s.luz(k, br[0], br[1] - .1 * u, 2.6 * u, 2.1 * u, FAR, .58)
def charco(k, s, V, x, c, w=.40, v=0):
    """la luz de arriba, estirada en el asfalto."""
    a, b = V.P(x, 0); u = V.n(1); s.luz(k, a, b - 1.6 * u, w * 2.6 * u, 2.6 * u, c, .58 if v else .42); v or s.luz(k, a, b - 1.2 * u, w * u, 2.0 * u, mix(c, (1, 1, 1), .3), .42)
def arbolito(k, s, V, x, h, rnd, sg, hojas=13, v=0):
    """arbol de la orilla: tronco y copa de bultos con hojas sueltas; el lado de la calle agarra la luz calida de las farolas. De mas lejos, menos hojas y mas grandes."""
    P, u = V.P, V.n(1); (x0, y0), (x1, y1) = P(x, 0), P(x, h * .62); O, M_, C_ = (.030, .036, .028), (.092, .106, .054), (.440, .320, .130); sem = rnd.randrange(10 ** 6); k.quad((x0 - .20 * u, y0), (x0 + .20 * u, y0), (x1 + .10 * u, y1), (x1 - .10 * u, y1), (.046, .036, .036))
    si, gr_ = ((lambda i: True), 1.0) if v == 0 else ((lambda i: i % 5 in (0, 3)), 1.55) if v == 1 else ((lambda i: i % 5 == 0), 1.9)
    for j, (a, b, r) in enumerate(((-1.25, .62, 1.35), (1.2, .68, 1.4), (0, .90, 1.6), (.1, .60, 1.3))):
        r1, r2 = random.Random(sem + j), random.Random(sem + 9 + j); q = k.sub(); q.z = k.z + 1; X, Y = x1 + a * u * h / 9, y0 + b * h * u; R = r * u * h / 9; q.disc(X, Y, R, O, ry=R * .82); [q.disc(X + R * .78 * math.cos(t), Y + R * .62 * math.sin(t), R * r1.uniform(.30, .46), O, step=0) for t in [r1.uniform(0, 6.28) for _ in range((2, 1, 0)[v])]]; q.z += 1
        for i in range(hojas):
            t, d = 6.2832 * (i + r2.uniform(-.4, .4)) / hojas * 2.4, R * (r2.uniform(.72, 1.06) if i % 2 else r2.uniform(.15, .75)); l, g, m = r2.uniform(.8, 1.3), r2.uniform(-50, 50), r2.uniform(.5, 1.4)
            if not si(i): continue
            X2, Y2 = X + d * math.cos(t), Y + d * .8 * math.sin(t); w = max(0, -sg * math.cos(t) * .8 + .25 * math.sin(t)) * d / R; cv.hoja(q, X2, Y2, .74 * gr_ * u * l, math.degrees(t) + g, mix(M_, C_, min(1, w * m)), w=.52 if v else .48)
        k.z = q.z
def tienda(k, s, V, sg, rnd, X=15.5, lz=None, n=0, rot=None, v=0):
    """trozo de fachada: pilastra, ventanas de tres pisos, vitrina con toldo y, a veces, un letrero de neon que sobresale. v: cuantas piezas (iguales colores y ventanas prendidas)."""
    P = V.P; q4 = lambda a, b, y0, y1, c, x=X, **q: k.quad(P(sg * x, y0, a), P(sg * x, y0, b), P(sg * x, y1, b), P(sg * x, y1, a), c, **q); H = 12.5 if sg < 0 else 15.5; q4(1.0, 1.045, 0, H, (.128, .110, .144)); Z = (1.09, 1.25, 1.44); W_ = ((.96, .78, .50), (.90, .84, .84), (.94, .62, .38))
    q4(1.08, 1.50, -.9, -2.9, sc(rnd.choice(W_), .50), ch=s.ve(.30))
    for y in (4.5, 7.9, 11.3):
        for a in Z:
            if rnd.random() < .62:
                c = rnd.choice(W_); rnd.random(); q4(a, a + .10, y, y + 1.7, sc(c, .74), ch=lz.c); (None if v else q4(a, a + .10, y + .82, y + .94, (.05, .042, .056), step=0))
                if v < 2 and y < 11: (xa, ya), (xb, yb) = P(sg * X, -y + .9, a), P(sg * X, -y - 3.3, a + .10); s.luz(k, (xa + xb) / 2, (ya + yb) / 2, abs(xb - xa) * .80, abs(yb - ya) * .60, sc(c, .74), .42)      # la luz de la ventana, corrida en el piso mojado
    c = rnd.choice(((.96, .74, .44), (.92, .84, .80), (.94, .30, .34))); t = rnd.choice(((.50, .05, .09), (.080, .070, .092), (.30, .26, .30))); T2 = lambda a, b: (P(sg * X, 3.3, a), P(sg * X, 3.3, b), P(sg * (X - 1.3), 2.6, b), P(sg * (X - 1.3), 2.6, a)); q4(1.08, 1.50, .5, 2.7, sc(c, .68 if v else .82), ch=lz.c)
    if v: k.quad(*T2(1.08, 1.51), mix(t, (.80, .74, .76), .42), step=0)
    else: q4(1.08, 1.50, .5, 1.2, sc(c, .40), step=0, ch=lz.c); q4(1.28, 1.292, .4, 2.8, (.040, .034, .046), step=0); k.quad(*T2(1.08, 1.51), t); [k.quad(*T2(a, b), mix(t, (.80, .74, .76), .7), step=0) for a, b in ((1.16, 1.24), (1.33, 1.42))]
    if rot:
        c = ROV if sg < 0 else (1, .70, .40); u = V.n(1); x, y = P(sg * (X - 1.4), 7.4); w, h = 1.25 * u, 5.2 * u; k.box(x - w / 2 - .12 * u, y - h / 2 - .12 * u, x + w / 2 + .12 * u, y + h / 2 + .12 * u, (.20, .17, .21)); k.box(x - w / 2, y - h / 2, x + w / 2, y + h / 2, (.036, .020, .030))
        if v: [k.box(x - w * .30, y + h * (.5 - (i + .80) / len(rot)), x + w * .30, y + h * (.5 - (i + .24) / len(rot)), mix(c, (1, 1, 1), .35), ch=s.v1, step=0) for i in range(len(rot))]
        else: texto(k, rot, x, y, h / len(rot) / 1.36, .17 * u, mix(c, (1, 1, 1), .45), vert=True, ch=s.v1)
        s.luz(k, x, y, 2.4 * u, 4.6 * u, c, .30)
def gente(k, V, sg, rnd, m=9, z1=1.9, v=0):
    """publico en la grada, detras del muro. De cerca: cuerpo con su canto de luz, cabeza y brazos arriba; a media distancia, cuerpo y cabeza; a lo lejos, solo el bulto."""
    sem = rnd.randrange(10 ** 6)
    for i in range(m):
        r = random.Random(sem + i); z = 1.02 * z1 ** ((m - 1 - i + r.uniform(-.2, .2)) / m); x, y = V.P(sg * (8.5 + 2.2 * ((i * .618) % 1)), 1.0 + .5 * ((i * .618) % 1), z); e = V.n(1, z); br = r.random() < .6; h = r.uniform(.94, 1.06)
        c = r.choice(((.150, .030, .048), (.060, .054, .074), (.090, .082, .104), (.046, .050, .070), (.170, .150, .150), (.110, .070, .050))); pi = r.choice(((.46, .30, .24), (.38, .23, .18), (.24, .145, .115)))
        if v == 2:
            if i % 2 == 0: k.box(x - .42 * e, y + .62 * e, x + .42 * e, y + 1.62 * e * h, sc(c, .92), step=0, hd=i % 4 == 2)
            continue
        q = k.sub(hd=i % 2 == 1); q.z = k.z + 1; q.box(x - .25 * e, y + .62 * e, x + .25 * e, y + 1.45 * e * h, c, step=0); q.disc(x, y + 1.63 * e * h, .13 * e, sc(pi, .80), step=0)
        if v == 0: q.box(min(x - sg * .25 * e, x - sg * .14 * e), y + .62 * e, max(x - sg * .25 * e, x - sg * .14 * e), y + 1.40 * e * h, mix(c, (1, .66, .38), .42), step=0, zo=q.z + 1); br and [q.line(x + d * .22 * e, y + 1.36 * e * h, x + d * .33 * e, y + 1.92 * e * h, .10 * e, sc(c, .84), step=0) for d in (-1, 1)]
        k.z = q.z
def banderines(k, s, V, z, rnd, y=8.2, v=0):
    """cable con banderines de lado a lado."""
    P = V.P; n = 13; Q_ = [P(-8.4 + 16.8 * i / n, y - 1.5 * math.sin(math.pi * i / n), z) for i in range(n + 1)]; u = V.n(1, z); [k.line(*a, *b, .035 * u, (.16, .14, .18), step=0) for a, b in zip(Q_[::3] + Q_[-1:], Q_[3::3] + Q_[-1:])]; k.z += 1
    for i, (a, b) in enumerate(zip(Q_, Q_[1:])):
        if v == 2 and i % 2: continue
        m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - .95 * u); k.tri(a, m, b, ((.80, .09, .17), (.84, .78, .80), (.12, .10, .13))[i % 3], step=0)
def portico(k, s, V, lz, FM, sg=1, v=0):
    """portico de acero sobre la pista con flechas y lamparas."""
    P, u = V.P, V.n(1); w = .055 * u; a, y = P(-8.4, 7.0); b, _ = P(8.4, 7.0)
    if v: [k.box(P(x - .40, 0)[0], P(x, 0)[1], P(x + .40, 0)[0], P(x, 7.2)[1], sc(ACL, .62)) for x in (-8.0, 8.0)]; k.box(a, y - .5 * u, b, y + .5 * u, sc(ACL, .62)); [k.line(a, y + g * .5 * u, b, y + g * .5 * u, w * 1.8, ACL, step=0) for g in (-1, 1)]
    else: [armazon(k, P(x, 0)[0], P(x, 0)[1], P(x, 0)[0], P(x, 7.2)[1], .8 * u, 7, w=w * 1.4, cruz=True) for x in (-8.0, 8.0)]; armazon(k, a, y, b, y, 1.0 * u, 18, w=w * 1.5)
    x, y = P(0, 7.05); k.box(x - 3.3 * u, y - .95 * u, x + 3.3 * u, y + .95 * u, (.24, .21, .26)); k.box(x - 3.15 * u, y - .80 * u, x + 3.15 * u, y + .80 * u, (.030, .018, .026)); [flecha(k, x + (-2.1 + 1.4 * i) * u, y, .85 * u, 1.1 * u, .55 * u, ROV, ch, dirx=sg) for i, ch in enumerate(FM)]; s.luz(k, x, y, 5 * u, 2.4 * u, ROV, .20)
    for a in (-6.2, -4.7, 4.7, 6.2): p = P(a, 6.35); k.box(p[0] - .45 * u, p[1] - .14 * u, p[0] + .45 * u, p[1] + .14 * u, (1, .94, .84), ch=lz.b); s.luz(k, *p, 1.5 * u, .9 * u, (1, .90, .78), .42)
def modulo(q, s, V, lz, n, rnd, v=0):
    """lo de afuera de la pista, de lejos a cerca: fachada, arbol, publico y farola (una por modulo, alternando de lado). Las tres versiones salen de la misma semilla: lo mismo en el mismo lugar."""
    sg = -1 if n % 2 else 1; R = {2: 'CAFE', 5: 'MIZ', 8: 'BAR', 11: 'LIVE', 14: 'MIZ'}; [tienda(q, s, V, b, rnd, lz=lz, n=n, rot=R.get(n) if b == sg else None, v=v) for b in (-1, 1)]; arbolito(q, s, V, -sg * rnd.uniform(11.6, 12.8), rnd.uniform(8.4, 10), rnd, -sg, v=v)
    [gente(q, V, b, rnd, v=v) for b in (-1, 1)]; farola(q, s, V, sg * 8.4, sg, lz, v=v); (banderines(q, s, V, 1.12, rnd, v=v) if n % 3 == 0 else None)
def pista_(q, s, V, lz, FM, n, rnd, X=7.6, alto=1.05, rev=False, v=0):
    """lo de adentro: juntas y flechas del muro, postes de la malla, rayas, junta del asfalto y reflejo de la farola."""
    P = V.P; sg = -1 if n % 2 else 1; v or q.quad(P(-7.4, 0, 1.0), P(7.4, 0, 1.0), P(7.4, 0, 1.014), P(-7.4, 0, 1.014), (.017, .014, .021)); q.quad(P(-7.4, 0, 1.014), P(7.4, 0, 1.014), P(7.4, 0, 1.022), P(-7.4, 0, 1.022), (.120, .104, .134), step=0); charco(q, s, V, sg * 6.2, FAR, v=v)
    for x in (-3.0, 3.0): q.quad(P(x - .08, 0, 1.04), P(x + .08, 0, 1.04), P(x + .08, 0, 1.32), P(x - .08, 0, 1.32), (.80, .74, .77))
    for b in (-1, 1):
        w = lambda y, z: P(b * (X - .01), y, z); v or q.quad(w(0, 1.0), w(alto, 1.0), w(alto, 1.012), w(0, 1.012), (.012, .010, .016)); q.z += 1; [q.line(*w(alto, z), *w(alto + 1.12, z), .05 * V.n(1, z), (.150, .132, .168), step=0) for z in ((1.0, 1.33), (1.0,), ())[v]]
        for i in range(5):
            a = 1.06 * 1.125 ** i; d = .055 * a; ch = FM[(n + i if not rev else n - i) % 4]; q.z += 1; u0, u1 = (a, a + d) if not rev else (a + d, a)
            if v == 2: q.tri(w(alto * .22, u0), w(alto * .5, u1 + d * .7), w(alto * .78, u0), ROV, ch=ch, step=0); continue
            for y in (.22, .78): (q.tri(w(alto * y, u0), w(alto * y, u0 + d), w(alto * .5, u1 + d * .5), ROV, ch=ch, step=0) if v else q.quad(w(alto * y, u0), w(alto * y, u0 + d * .8), w(alto * .5, u1 + d * .8), w(alto * .5, u1), ROV, ch=ch, step=0))
        for i in range(5 if v < 2 else 0): a = 1.06 * 1.125 ** i; d = .055 * a; ch = FM[(n + i if not rev else n - i) % 4]; u0, u1 = (a, a + d) if not rev else (a + d, a); [(q.tri(w(-alto * y, u0), w(-alto * y, u0 + d), w(-alto * .5, u1 + d * .5), sc(ROV, .42), ch=ch, step=0) if v else q.quad(w(-alto * y, u0), w(-alto * y, u0 + d * .8), w(-alto * .5, u1 + d * .8), w(-alto * .5, u1), sc(ROV, .42), ch=ch, step=0)) for y in (.22, .78)]
        x, y = P(b * (X - .3), -.10, 1.0); v or (s.luz(q, x, y - .34 * V.n(1), .26 * V.n(1), .62 * V.n(1), (1, .90, .86), .42), s.luz(q, x, y - .16 * V.n(1), .12 * V.n(1), .34 * V.n(1), (1, .96, .93), .58, step=0))
        x, y = P(b * (X - .3), .10, 1.0); v or q.box(x - .20 * V.n(1), y - .05 * V.n(1), x + .20 * V.n(1), y + .05 * V.n(1), (1, .95, .92), ch=lz.b); s.luz(q, x, y, .8 * V.n(1), .34 * V.n(1), (1, .90, .88), .76 if v else .42)
def calle_(k, s, V, P, lz, FM, N_, M_, np=None, sg=1, adentro=False):
    """pinta los modulos N_ en sus versiones (M_: ver tres). np: modulo que lleva el portico. adentro: lo de la pista."""
    z0 = k.z; s = quietos(s)
    for n in N_:
        z = z0 if adentro else k.z; zf = z
        for g, v in M_[n]:
            q = k.sub(gr=g); q.z = z + 1; rnd = random.Random(1000 + 37 * n)
            if adentro: pista_(q, s, V, lz, FM, n, rnd, rev=sg < 0, v=v)
            else: (portico(q, s, V, lz, FM, sg, v=v) if n == np else None); modulo(q, s, V, lz, n, rnd, v=v)
            zf = max(zf, q.z)
        k.z = max(k.z, zf)
# ---------------------------------------------------------------- los coches
def esquirlas(Q, ar, l, amin, sel, cerca=1.6):
    """en el reflejo del piso, los pedacitos que quedan sueltos al quitar las caras chicas parecen vidrios tirados: dice cuales se pintan (lo que toca al cuerpo del coche y las luces)."""
    I = [i for i in range(len(Q)) if ar[i] >= amin and (sel is None or sel(Q[i]))]; padre = {i: i for i in I}; celda = {}
    def raiz(i):
        while padre[i] != i: padre[i] = padre[padre[i]]; i = padre[i]
        return i
    for i in I:
        for p in Q[i]:
            a, b = int(p[0] // cerca), int(p[1] // cerca)
            for u in (a - 1, a, a + 1):
                for v in (b - 1, b, b + 1):
                    for j in celda.get((u, v), ()): padre[raiz(i)] = raiz(j)
            celda.setdefault((a, b), []).append(i)
    A = {}; [A.__setitem__(raiz(i), A.get(raiz(i), 0) + ar[i]) for i in I]; m = max(A.values(), default=0); return {i for i in I if A[raiz(i)] > .035 * m or int(l[i]) in (4, 5)}
def coche3(k, nom, capa, x, y, CH, luces, amin=.4, gan=1.0, sel=None, eje=1, paso_=1):
    """un coche de la malla en orden de pintado; la carroceria se reparte en canales CH a lo largo del eje (0: x, 1: y) para que la luz la recorra."""
    t, c, l = malla_(nom)[capa]; Q = np.stack([t[..., 0] + x, t[..., 1] + y], -1); m = Q.mean(1)[:, eje]; a, b = m[l != 1].min(), m[l != 1].max(); n = 0; si = esquirlas(Q, np.abs((Q[:, 1, 0] - Q[:, 0, 0]) * (Q[:, 2, 1] - Q[:, 0, 1]) - (Q[:, 1, 1] - Q[:, 0, 1]) * (Q[:, 2, 0] - Q[:, 0, 0])) / 2, l, amin, sel) if capa.endswith('_r') else None
    for i, (P3, cc, li, v) in enumerate(zip(Q, c, l, m)):
        if si is not None and i not in si: continue
        A = [tuple(map(float, p)) for p in P3]; ar = abs((A[1][0] - A[0][0]) * (A[2][1] - A[0][1]) - (A[1][1] - A[0][1]) * (A[2][0] - A[0][0])) / 2
        if ar < amin or (sel is not None and not sel(P3)): continue
        k.z += paso_; w = max(range(3), key=lambda e: math.dist(A[(e + 1) % 3], A[(e + 2) % 3])); ch = luces.get(int(li)) or (CH[int(min(len(CH) - 1, max(0, (v - a) / (b - a) * len(CH))))] if CH else None); n += k._tri(A[(w + 2) % 3], A[w], A[(w + 1) % 3], tuple(min(1, float(q) * gan) for q in cc), dict(ch=ch) if ch else {}, (1, 1, 1)) is not None
    return n
def barrido(sh, CH, t0, t1, per, hi=1.5, dly=.018, lo=0):
    """la luz de cada farola recorre la carroceria de una punta a la otra."""
    r = [int(v * 255 + .5) for v in red(hi)]; return sh.loop(t0 + .01, t1, lambda m: [sh.spawned(m, 1006, dly=round(dly * i, 3), k51=ch, k45=round(per * .12, 3), k46=.01, k47=round(per * .55, 3), k7=r[0], k8=r[1], k9=r[2]) for i, ch in enumerate(CH)], per)
def rocio(s, k, pts, t0, t1, rnd, gr=None, per=.135, c=(.50, .44, .54), dx=0.0, sq=1.0, gota=1.0):
    """agua que levantan las llantas: niebla suave, chorros finos y gotas, en tres dibujos que se turnan. pts: [(x, y, tamano, lado)]; dx: hacia donde la arrastra el aire."""
    L = s.L; G = [L.group() for _ in range(3)]; z0 = k.z
    for i, g in enumerate(G):
        q = k.sub(gr=[g] + (gr if isinstance(gr, list) else [gr] if gr else [])); q.z = z0 + 1
        for x, y, r, sg in pts:
            for a, b, w, v in ((.22, .22, .50, .42), (.55, .42, .62, .30), (.30, .74, .66, .20), (.95, .30, .60, .20)): s.luz(q, x + (sg * a + dx * b) * r * rnd.uniform(.85, 1.15), y + b * r * sq * rnd.uniform(.85, 1.1), w * r * 1.25, w * r * sq, mix(c, (.80, .74, .84), rnd.uniform(0, .3)), v, step=0)
            q.z += 1; u = lambda b, e: (x + sg * e * math.cos(b) + dx * e * .8, y + e * math.sin(b) * sq)
            for j in range(6): a = math.radians(16 + 21 * j + rnd.uniform(-10, 10)); d = r * rnd.uniform(.45, 1.10); w = math.radians(rnd.uniform(.7, 1.5)); q.tri(u(a, d * rnd.uniform(.25, .5)), u(a - w, d), u(a + w, d), mix(c, (1, .97, 1), rnd.uniform(.2, .7)), ch=s.ve(rnd.choice((.20, .30))), step=0)
            q.z += 1
            for j in range(13): a = math.radians(rnd.uniform(12, 150)); d = r * rnd.uniform(.35, 1.5); X, Y = u(a, d); w = max(.5 * gota, r * rnd.uniform(.010, .022) * gota); q.disc(X, Y, w, rnd.choice(((.94, .90, .97), (.78, .72, .82), (1, .60, .64))), ry=w * rnd.uniform(1.0, 1.9), ch=s.ve(.76), step=0)
        k.z = max(k.z, q.z)
    turnos(s, G, per, t0, t1)
def ojo(V, cerca=.62):
    """de metros (x, alto, distancia) a la pantalla, con la camara de la toma."""
    return lambda x, y, z: None if z < cerca else (V.vp[0] + V.f * x / z, V.vp[1] + V.f * (y - V.h) / z, V.f / z)
def estela3(F, k, V, x, z0, rnd, gr, viene=True, n=11, ancho=.92, zs=(0.,), lumbre=None):
    """agua que arrancan las llantas de un coche, en metros: abanico bajo hacia afuera, chorro alto que cae y agua pulverizada. viene: la camara va atras y el agua le llega encima; si no, se aleja con el aire. lumbre: grupo de las chispas del piso."""
    pr = ojo(V); m = -1 if viene else 1; k.z += 1
    for z_ in zs:
        for sg in (-1, 1):
            de = lambda a, b, c, sg=sg, z_=z_: lambda r: (x + sg * ancho + r.uniform(-.12, .12), r.uniform(.01, .10), z0 + z_ + r.uniform(-.05, .15), sg * r.uniform(*a), r.uniform(*b), m * r.uniform(*c))
            F.bruma(k, pr, de((.1, 1.0), (.5, 1.5), (2.5, 6.5)), rnd, n=3, vida=2, r0=.24, r1=1.05, c=(.50, .44, .53), op=(.42, .30, .20, .12, .07), gr=gr, g=0)
            F.brota(k, pr, de((1.6, 5.0), (.5, 2.2), (.8, 4)), rnd, n=n, vida=1, obt=.030, w=(.010, .024), op=(.76, .58, .42, .30), gr=gr, dura=.19)
            F.brota(k, pr, de((-.3, 1.6), (1.6, 4.0), (1.5, 6.5) if viene else (2, 6)), rnd, n=max(3, n // 2), vida=2, obt=.026, w=(.012, .026), op=(.76, .58, .42, .30), gr=gr, dura=.38)
    if lumbre: F.brota(k, pr, lambda r: (x + r.uniform(-.55, .55), r.uniform(.04, .12), z0, r.gauss(0, 1.5), r.uniform(.3, 2.6), m * r.uniform(2, 9)), rnd, n=26, vida=1, obt=.030, w=(.010, .020), tono=LUMBRE, op=(.76, .76, .76, .58), rebota=.5, gr=gr + [lumbre], dura=.2, tope=5)
def grano(F, k, V, rnd, viene=True, n=15, z0=2.4, tono=((.215, .186, .240), (.150, .130, .172), (.016, .013, .020), (.290, .250, .300))):
    """la textura del asfalto corriendo a la velocidad real de la calle: vetas largas (lo que se mueve el piso mientras el obturador esta abierto) en los M dibujos de F. Es lo que deja ver que el piso corre y rompe los reflejos."""
    v = V.D / V.per; d = v * F.paso; per = d * F.M; k.z += 1
    for j in range(n):
        x = rnd.uniform(-7.2, 7.2); z = rnd.uniform(0, per); w = rnd.uniform(.018, .060); c = rnd.choice(tono); l = d * rnd.uniform(.62, .95); q_ = j % 3 == 2
        for m in range(F.M):
            a = z0 + ((z - m * d) if viene else (z + m * d)) % per; b = a + l
            if a > 17: continue
            P = lambda x, z: (V.vp[0] + V.f * x / z, V.vp[1] - V.f * V.h / z); q = k.sub(gr=k.gr + [F.G[m]], hd=q_); q.z = k.z; placa(q, [P(x - w, a), P(x + w, a), P(x + w, b), P(x - w, b)], c, ch=F.v.ve(.58 if a < 6 else .42), step=0)
    k.z += 1
CARA = {'negro': dict(boca=[(-201, -18), (-97, -20), (-92.5, -34), (-99, -46.5), (-188, -46.5), (-205, -37)], chica=[(-82.5, -23.5), (-69, -15.8), (-51.5, -17.8), (-55, -34.5), (-86, -39.5)], filo=((-203, -49.6), (-96, -50.6), (-56, -46.5)), faro=((-107, -7), (-44, 6.2)), vidrio=[(-137, 21.4), (-120, 30), (-103, 36), (-47, 35.6), (-45, 22.4), (-92, 22.8)], cofre=[(-168, 19), (-150, 9.5), (-110, 9.5), (-60, 20.5)]),
        'rojo': dict(boca=[(101.5, -11), (156, -10), (159.5, -17), (153, -21.5), (107, -21.8), (100, -18)], chica=[(77, -10.2), (86, -8.2), (94, -12.2), (95.4, -20.8), (79, -18.8)], filo=((74, -24.4), (112, -26.6), (160, -24.6)), faro=((107, -4.0), (71.5, 2.8)), vidrio=[(72.5, 13.6), (67, 24), (103, 23.6), (112.5, 21), (127, 13), (100, 14.2)], cofre=[(76, 12.6), (96, 6), (142, 6), (146, 12)])}
def cara(s, q, nom, vp, lz, F, rnd):
    """detalle del frente: parrilla de lamas con filo de luz, tomas de aire, labio con linea roja, modulos dentro del faro, gotas que brillan sobre la pintura y los faroles de la calle que se reflejan corriendo hacia arriba por el parabrisas."""
    D = CARA[nom]; o = lambda P: [(x + vp[0], y + vp[1]) for x, y in P]; k_ = 1 if nom == 'negro' else .64
    for P, n, cl in ((D['boca'], 6, (.150, .130, .166)), (D['chica'], 4, (.140, .120, .154))):
        P = o(P); y0, y1 = min(p[1] for p in P), max(p[1] for p in P); q.z += 1; q.poly(P, (.020, .016, .023), step=0); q.z += 1; h = (y1 - y0) / n
        for i in range(n):
            a = y0 + h * (i + .30); R = franja_(P, a, a + h * .34); (q.poly(R, sc(cl, .50 + .10 * i), step=0) if R else None); R = franja_(P, a + h * .34, a + h * .44); (q.poly(R, sc(cl, 1.5 + .22 * i), step=0) if R else None)
        q.z += 1
    P = o(D['boca']); xs = [p[0] for p in P]; w = max(xs) - min(xs)
    for u in (.27, .52, .77): x = min(xs) + w * u; R = franja_(P, -999, 999, x - .55 * k_, x + .55 * k_); (q.poly(R, (.085, .072, .096), step=0) if R else None)
    cx = min(xs) + w * .52; cy = sum(p[1] for p in P) / len(P) + 6 * k_; q.z += 1; q.poly([(cx - 5.2 * k_, cy + 5 * k_), (cx + 5.2 * k_, cy + 5 * k_), (cx + 4.4 * k_, cy - 2.4 * k_), (cx, cy - 6.4 * k_), (cx - 4.4 * k_, cy - 2.4 * k_)], (.30, .26, .32)); q.poly([(cx - 4.3 * k_, cy + 4.2 * k_), (cx + 4.3 * k_, cy + 4.2 * k_), (cx + 3.6 * k_, cy - 2.0 * k_), (cx, cy - 5.2 * k_), (cx - 3.6 * k_, cy - 2.0 * k_)], (.34, .035, .060)); q.poly([(cx - 2.6 * k_, cy + 2.4 * k_), (cx, cy + .2 * k_), (cx + 2.6 * k_, cy + 2.4 * k_), (cx + 1.6 * k_, cy - 1.6 * k_), (cx - 1.6 * k_, cy - 1.6 * k_)], (.90, .84, .86))
    L_ = o(D['filo']); q.z += 1; [(q.line(*a, *b, 1.9 * k_, (.030, .025, .034), step=0), q.line(a[0], a[1] + .5 * k_, b[0], b[1] + .5 * k_, .75 * k_, ROV, ch=lz.r, step=0, zo=q.z + 1)) for a, b in zip(L_, L_[1:])]; q.z += 2
    P = o(D['vidrio']); y0, y1 = min(p[1] for p in P), max(p[1] for p in P); xs = [p[0] for p in P]; w = max(xs) - min(xs); h = y1 - y0
    for m in range(F.M):                                                          # el farol de cada tramo pasa reflejado: del cofre al techo
        u = m / F.M; b = q.sub(gr=q.gr + [F.G[m]]); b.z = q.z + 1
        for x_, a_, c_ in ((.30, .0, (1, .74, .46)), (.72, .5, (.92, .86, .92))):
            v = (u + a_) % 1; R = franja_(P, y0 + h * (1.2 * v - .16), y0 + h * (1.2 * v + .04 + .08 * v), min(xs) + w * (x_ - .13), min(xs) + w * (x_ + .13)); (b.poly(R, c_, ch=s.ve(.30), step=0) if R else None)
    q.z += 2; P = o(D['cofre']); C_ = np.array(P)
    for i in range(15): u = np.array([rnd.random() ** 1.0 for _ in P]); x, y = (C_ * (u / u.sum())[:, None]).sum(0); r = rnd.uniform(.5, 1.05) * k_; q.sub(gr=q.gr + ([s.rizos[i % 3]] if i % 2 else [])).disc(x, y, r * 1.5, (1, .95, .98), ry=r * .62, ch=s.ve(rnd.choice((.42, .58, .76))), step=0, hd=i % 3 == 2)
    q.z += 1
def viento_(s, k, vp, t0, t1, rnd, n=11, r0=150, r1=330, gr=None):
    """rayas de velocidad en la orilla del cuadro: tres juegos que se turnan."""
    G = [s.L.group() for _ in range(3)]; k.z += 1
    for i in range(3 * n): a = rnd.uniform(0, 6.28); a = a if abs(math.sin(a)) < .93 else a + .5; u, v = math.cos(a), math.sin(a) * .62; d = rnd.uniform(r0, r1); e = d * rnd.uniform(1.18, 1.5); w = rnd.uniform(.0022, .0048); x, y = vp; k.sub(gr=[G[i % 3]] + ([gr] if gr else [])).tri((x + u * d, y + v * d), (x + u * e - v * e * w, y + v * e + u * e * w), (x + u * e + v * e * w, y + v * e - u * e * w), rnd.choice(((.92, .88, .95), (1, .82, .62), (1, .50, .55))), ch=s.ve(rnd.choice((.20, .30))), step=0)
    turnos(s, G, .15, t0, t1)
def t_caza(sh):
    """la camara va pegada al asfalto detras de los dos coches: cambian de velocidad echando fuego, se cruzan de carril y levantan agua; la calle entera pasa volando."""
    P = plato3(sh); n0 = len(sh.L.new); L, T, s = sh.L, sh.T, P.v; t0, t1 = tq(53), tq(53, 8); vp = (0, 6); per = PER; k, C, cen = capa2(sh, t0, t1, s, vp); rnd = random.Random(8); V = ruta(Via, sh, k, C, cen, t0, t1, per, vp, 330, 1.35); R = Reloj(sh, t0, t1); FM = P.fm; lz = P.lz
    asfalto2(k, s, V, luna=10); fachadas(k, s, V, lz=lz); N_ = list(V.span())[::-1]; M_ = {n: tres(V, R, n) for n in N_}
    calle_(k, s, V, P, lz, FM, N_, M_, 5); corredor(k, s, V, lz=lz); calle_(k, s, V, P, lz, FM, N_, M_, adentro=True)
    textura(s, t0, t1); cg, ce = {}, {}; CH = [L.channel(red(1)) for _ in range(4)]; ts = tq(53, 4); FL = Flujo(sh, s, t0, t1, M=8, paso=1 / 40); grano(FL, k, V, rnd); li = L.group(); turnos(s, [li, L.group()], .19, t0, t1)
    for nom, x, d in (('negro', -1.75, 6.2), ('rojo', 1.70, 7.0)):
        g, ge = cg[nom], ce[nom] = L.group(), L.group(); q = k.sub(gr=[g, ge]); q.z = k.z + 1; t, _, l = malla_('r1')[nom]; X_ = t[l == 1].reshape(-1, 2); x0, x1, y_ = float(X_[:, 0].min()), float(X_[:, 0].max()), float(X_[:, 1].mean()) + vp[1]; e = V.f / (d - 2.2); xc = V.f * x / (d - 2.2); b = vp[1] - V.f * V.h / (d - 2.2)
        q.quad((xc - .98 * e, b), (xc + .98 * e, b), (xc + .92 * e, b - .75 * e), (xc - .92 * e, b - .75 * e), (.012, .009, .013)); coche3(q, 'r1', nom + '_r', *vp, None, {1: lz.r}, amin=4, gan=1.0, sel=lambda p: p[:, 1].mean() > -165); cola_r(s, q, 'r1/' + nom, b, o=vp); huella(P, q, xc - 1.02 * e, xc + 1.02 * e, b, 9); coche3(q, 'r1', nom, *vp, CH[::-1], {1: lz.r}, amin=1.1)
        [s.luz(q, u, y_, 34, 19, ROV, .42) for u in (x0 + 9, x1 - 9)]; s.luz(q, (x0 + x1) / 2, y_, (x1 - x0) * .62, 18, ROV, .30); [columna(s, q, u, 2 * b - y_ + 10, 20, 74, ROV, rnd) for u in (x0 + 9, x1 - 9)]; [q.quad((xc + d_ * .80 * e, b + 2), (xc + d_ * 1.04 * e, b + 2), (vp[0] + (xc + d_ * 1.04 * e - vp[0]) * 1.9, vp[1] + (b - vp[1]) * 1.9), (vp[0] + (xc + d_ * .80 * e - vp[0]) * 1.9, vp[1] + (b - vp[1]) * 1.9), (.012, .010, .016), ch=s.ve(.42)) for d_ in (-1, 1)]; k.z = q.z; lu = L.group(); estela3(FL, k, V, x, d - 2.1, rnd, [g, ge], lumbre=lu); tl = ts + (.0 if nom == 'negro' else .24); T.toggle(.06, lu, False); T.toggle(tl, lu, True); T.toggle(tl + .42, lu, False); rebote60(T, tl, g, -2.4, per=.25, z=.2, n=3)
        q = k.sub(gr=[g, ge]); q.z = k.z + 1; ES = cola3(s, q, 'r1/' + nom, lz, li, o=vp); k.z = q.z
        q = k.sub(gr=[g, ge]); q.z = k.z + 1; fogonazo(P, q, ES, .21 * e, (ts + (.0 if nom == 'negro' else .07),), alto=.85, suelo=b - 4)
        if nom == 'rojo': ni, tn = L.group(), ts + .235; F = [L.group() for _ in range(2)]; q.z += 1; nitro3(s, q.sub(gr=q.gr + [ni]), ES, .16 * e, F, vp, b - 4); [onda(T, L, q, s.ve, u, v, tn, .10 * e, .62 * e, .24, (.62, .80, 1)) for u, v in ES]; q.z += 14; T.toggle(.06, ni, False); T.toggle(tn, ni, True); turnos(s, F, 4 / 60, tn, t1)      # el rojo mete el nitro y se escapa
        k.z = q.z + 1; temblor(sh, g, t0 + .03, t1, .6, (4 if nom == 'negro' else 5) * TIC); c = s.punto(k, xc, b - 355)      # girar alrededor de un punto muy abajo corre el coche de carril y lo inclina a la vez
        for i0, m, dg in ((0, 3, -1.6), (3, 5, 2.6), (8, 4, -1.4)) if nom == 'negro' else ((0, 3, 1.8), (3, 5, -3.0), (8, 4, 1.5)): [R.gira(i0 + j, g, c, dg * w) for j, w in enumerate(reparto(m))]
    ca, cr = ce['negro'], ce['rojo']; T.scale(max(.06, t0 - .3), ca, cen, 1.26, 1.26, 0, div=True); [R.escala(j, ca, cen, 1.26 ** w) for j, w in enumerate(reparto(5))]; [R.escala(7 + j, cr, cen, 1.42 ** -w) for j, w in enumerate(reparto(5, s=1.0))]; R.cierra()          # primero se acerca el negro y luego se escapa el rojo: nunca se escalan los dos coches a la vez
    lente(sh, s, k, t0 + .30, t1, random.Random(9), n=7, zona=((-335, 335), (-60, 128)), r=(1.8, 4.6)); barrido(sh, CH, t0, t1, per * 2); viento_(s, k, vp, t0, t1, rnd); T.shake(t0, 1.0, ts - t0); T.shake(ts, 2.6, .20); T.shake(ts + .20, 1.3, t1 - ts - .22); rt = sh.macro([('pulse', lz.r, 1.7, .04, .30), ('pulse', lz.c, 1.2, .04, .30)]); [sh.fire(t + .01, rt) for t in (t0, ts)]
    print('niveles', reparte(sh, n0, capas=(-3, -1, 1, 3)))
# ---------------------------------------------------------------- de lado
def lengua(P, k, x, y, l, h, ts, sg=-1, suelo=None):
    """fuego de escape visto de lado: lenguas largas que se afinan hacia atras; dos dibujos que se alternan."""
    s, L, T = P.v, P.L, P.T; rnd = random.Random(int(abs(x)) + 3); G = [L.group() for _ in range(2)]; z0 = k.z
    for i, g in enumerate(G):
        q = k.sub(gr=k.gr + [g]); q.z = z0 + 1; e = (1, .68)[i]; s.luz(q, x + sg * l * .4, y, l * 1.1 * e, h * 3.4, (1, .44, .15), .42); suelo is not None and s.luz(q, x + sg * l * .4, suelo, l * .9 * e, h * .9, (1, .50, .20), .42)
        for a, b, c in ((1.0, 1.0, (1, .26, .09)), (.74, .66, (1, .58, .17)), (.46, .36, (1, .93, .72))):
            q.z += 1; [q.tri((x, y - h * b * .5), (x + sg * l * a * e * u, y + h * v * b), (x, y + h * b * .5), c, step=0) for u, v in ((rnd.uniform(.85, 1.1), rnd.uniform(-.2, .3)), (rnd.uniform(.5, .75), rnd.uniform(.4, .9)), (rnd.uniform(.45, .7), rnd.uniform(-.9, -.4)))]
        k.z = max(k.z, q.z)
    [T.toggle(.06, g, False) for g in G]
    for t in ts:
        for i in range(5): T.toggle(t + .034 * i, G[i % 2], True); (T.toggle(t + .034 * i, G[(i + 1) % 2], False) if i else None)
        T.toggle(t + .17, G[0], False)
def repite(rnd, a, b, paso, f, var=.12):
    """llama f(x) de a a b cada paso, con una pizca de desorden."""
    x, n = a, 0
    while x < b: f(x, n); x += paso * rnd.uniform(1 - var, 1 + var); n += 1
def rueda2(sh, s, k, cx, cy, R, g, t0, t1, vel=1250):
    """llanta de perfil: goma, disco con mordaza quieta, cinco brazos dobles que giran con su estela y el aro con la luz fija."""
    L, T = sh.L, sh.T; r = L.group(); c = s.punto(k, cx, cy, r); u = lambda t, d, w=0: (cx + R * (d * math.cos(t) - w * math.sin(t)), cy + R * (d * math.sin(t) + w * math.cos(t))); k.disc(cx, cy, R * 1.0, (.020, .017, .024)); k.disc(cx, cy, R * .60, (.130, .115, .135)); k.z += 1
    for i in range(4): a, b = -.9 + .42 * i, -.9 + .42 * (i + 1); k.quad(u(a, .38), u(b, .38), u(b, .62), u(a, .62), (.70, .08, .13), step=0)
    q = k.sub(gr=k.gr + [r]); q.z = k.z + 1
    for i in range(5):
        for sg in (-1, 1): a = 2 * math.pi * i / 5 + sg * .15; b = 2 * math.pi * i / 5 + sg * .32; q.quad(u(a + .20, .2, -.06), u(b + .22, .94, -.10), u(b + .22, .94, .10), u(a + .20, .2, .06), (.42, .39, .43), step=0, ch=s.ve(.20)); q.quad(u(a, .14, -.055), u(b, .94, -.07), u(b, .94, .07), u(a, .14, .055), (.46, .43, .47) if sg > 0 else (.29, .265, .30), zo=q.z + 1, step=0)
    k.z = q.z + 2; k.disc(cx, cy, R * .17, (.075, .064, .078)); k.disc(cx, cy, R * .09, (.70, .09, .15), step=1)
    for i in range(14): a, b = 2 * math.pi * i / 14, 2 * math.pi * (i + 1) / 14; w = .5 + .5 * math.sin((a + b) / 2 + .5); k.quad(u(a, .92), u(a, 1.02), u(b, 1.02), u(b, .92), mix((.060, .054, .068), (.62, .57, .63), w ** 2), step=0)
    T.rot(t0, r, c, vel * (t1 - t0), t1 - t0 + .02); k.z += 1; return r
def tunel_(k, s, x0, x1, y0, y1, alt, lz, rnd, lam):
    """pared de tunel que corre con el muro: losas, franja clara, tubos, linea roja y lamparas calidas cada tramo."""
    n = int((x1 - x0) / 240) + 1
    for i in range(n):
        a, b = x0 + 240 * i, x0 + 240 * (i + 1) + .6; k.z = k.z; k.box(a, y0, b, alt + 4, (.062, .053, .066), step=0)
    k.z += 1
    for i in range(n): a, b = x0 + 240 * i, x0 + 240 * (i + 1) + .6; k.lin((a, y1 + 72), (b, y1 + 72), (a, alt + 4), (.016, .013, .020), step=0) if 0 else None; k.box(a, y1 + 2, b, y1 + 30, (.150, .128, .140), step=0); k.box(a, y1 + 30, b, y1 + 32, (.250, .215, .225), step=0); k.box(a, y1 + 78, b, alt + 4, (.026, .022, .031), step=0); k.box(a, y1 + 36, b, y1 + 38.4, (.034, .029, .040), step=0); k.box(a, y1 + 41, b, y1 + 42.6, (.120, .104, .130), step=0)
    k.z += 1
    for i in range(int((x1 - x0) / 120)): a = x0 + 120 * i; k.box(a, y1 + 2, a + 1.6, y1 + 78, (.034, .029, .038), step=0); k.box(a + 1.6, y1 + 2, a + 2.4, y1 + 78, (.200, .172, .190), step=0)
    k.z += 1
    for i in range(int((x1 - x0) / lam)): a = x0 + lam * (i + .5); k.quad((a - 34, y1 + 70), (a + 34, y1 + 70), (a + 30, y1 + 77), (a - 30, y1 + 77), (1, .84, .58), ch=lz.c, step=0); s.luz(k, a, y1 + 72, 92, 44, FAR, .42); s.luz(k, a, y1 + 34, 70, 60, (1, .70, .42), .20)
def tribuna(k, PP, s, a, b, y0, y1, rnd, e=21.0):
    """gente en la grada: dos filas apretadas que brincan, con telefonos y banderas."""
    for fila, (dy, f, paso) in enumerate(((13, .62, 24), (0, 1.0, 21))):
        z0 = k.z
        def uno(x, n):
            nonlocal z0
            q = k.sub(gr=PP.salto[(n * 2 + fila) % 3], hd=n % 2 == 1); q.z = z0 + (n % 2) * 3; R = sc(rnd.choice(((.200, .040, .062), (.086, .078, .106), (.130, .118, .150), (.066, .072, .100), (.240, .212, .212), (.150, .095, .068))), f); PI = sc(rnd.choice(((.46, .30, .24), (.38, .23, .18), (.24, .145, .115))), f); y = y0 + dy; q.box(x - .23 * e, y - .2 * e, x + .23 * e, y + .62 * e, R, step=0); q.disc(x, y + .82 * e, .125 * e, PI, ry=.15 * e, step=0); q.disc(x - .02 * e, y + .88 * e, .13 * e, sc((.05, .036, .034), f), ry=.10 * e, step=0, zo=q.z + 1)
            if n % 3 != 1: v = PP.brazo[n % 4]; [q.line(x + sg * .21 * e, y + .52 * e, x + sg * .34 * e, y + 1.16 * e, .085 * e, sc(R, .85), step=0, gr=[v]) for sg in (-1, 1)]
            if n % 7 == 3 and fila: q.box(x + .30 * e, y + 1.10 * e, x + .42 * e, y + 1.32 * e, (.72, .80, 1), step=0, ch=PP.lz.b, zo=q.z + 2)
        repite(rnd, a, b, paso, uno); k.z = z0 + 6
def t_lado(sh):
    """la camara corre junto a los coches: publico, arboles y ciudad pasan a distinta velocidad, entran a un tunel de lamparas calidas y el rojo le gana al negro."""
    P = plato3(sh); n0 = len(sh.L.new); L, T, s = sh.L, sh.T, P.v; t0, t1 = tq(53, 8), tq(54, 4); d = t1 - t0; hy, f = 24, 470; k, C, cen = capa2(sh, t0, t1, s, (0, hy)); rnd = random.Random(8); lz, FM = P.lz, P.fm; Y = lambda y, z: hy + f * (y - .95) / z
    capas = {n: L.group() for n in ('casas', 'arboles', 'gente', 'muro', 'cerca')}; VEL = dict(casas=620, arboles=1050, gente=1600, muro=2100, cerca=4300); [T.move(t0, g, -VEL[n] * d, 0, d) for n, g in capas.items()]; tp = .62; XT = 372 + VEL['muro'] * tp      # la boca del tunel entra en cuadro a los tp segundos
    P.junta_([capas['casas'], capas['cerca']], 5)
    fin = lambda n: min(400 + VEL[n] * d, 400 + VEL[n] * (tp + .36))
    # edificios bajos y arboles
    VEN, FAL = [], []; q = k.sub(gr=capas['casas'])
    def casa(x, n):
        w = rnd.uniform(96, 150); h = rnd.uniform(66, 100); c = sc((.110, .094, .124), rnd.uniform(.75, 1.05)); q.box(x, hy - 16, x + w, hy + h, c); q.box(x - 2, hy + h - 3, x + w + 2, hy + h, sc(c, 1.8)); q.box(x, hy + 24, x + w, hy + 26.4, sc(c, 1.5)); q.z += 1; m = int(w / 19)
        for j in range(2 if h < 84 else 3):
            for i in range(m):
                a = x + 8 + i * (w - 16) / m; y = hy + 32 + j * 22; on = rnd.random() < .6; w_ = rnd.choice(((.96, .76, .46), (.92, .84, .80), (.94, .60, .36))); q.box(a, y, a + 9.5, y + 13, sc(w_, .8) if on else sc(c, .55), step=0, **({'ch': lz.c} if on else {})); on and VEN.append((a, 2 * hy - 32 - y, w_))
        q.box(x + 6, hy + 2, x + w - 6, hy + 19, sc(rnd.choice(((.96, .72, .42), (.95, .32, .38), (.90, .84, .84))), .85), ch=lz.c, step=0); q.z += 1; [q.box(x + 6 + i * (w - 12) / 5, hy + 2, x + 7.2 + i * (w - 12) / 5, hy + 19, (.040, .034, .046), step=0) for i in range(1, 5)]
        if n % 3 == 1: c = (ROV, (1, .66, .36))[n % 2]; t = ('CAFE', 'MIZ', 'BAR', 'LIVE')[n % 4]; texto(q, t, x + w / 2, hy + h + 12, 15, 1.9, mix(c, (1, 1, 1), .5), sp=1.55, ch=s.v1, borde=(c, s.v1, .8)); s.luz(q, x + w / 2, hy + h + 12, 60, 26, c, .30)
    repite(rnd, -400, fin('casas'), 168, casa); k.z = q.z + 1; q = k.sub(gr=capas['arboles']); q.z = k.z; cv.viento(s)
    def arb(x, n):
        h = rnd.uniform(92, 116); O, M_, C_ = (.026, .032, .025), (.086, .100, .050), (.420, .300, .125); q.quad((x - 3.4, hy - 18), (x + 3.4, hy - 18), (x + 2, hy + h * .42), (x - 2, hy + h * .42), (.050, .040, .038))
        for j, (a, b, r) in enumerate(((-21, .50, 21), (20, .54, 22), (0, .76, 25))):
            o = q.sub(gr=s.vi[j]); o.z = q.z + 1; X_, Y_ = x + a, hy + h * b; o.disc(X_, Y_, r, O, ry=r * .84); [o.disc(X_ + r * .8 * math.cos(t), Y_ + r * .64 * math.sin(t), r * rnd.uniform(.3, .45), O, step=0) for t in [rnd.uniform(0, 6.28) for _ in range(3)]]; o.z += 1; m = 11
            for i in range(m): t, e = 6.2832 * (i + rnd.uniform(-.4, .4)) / m * 2.4, r * (rnd.uniform(.72, 1.05) if i % 2 else rnd.uniform(.1, .75)); w = max(0, (math.cos(t) * .8 + .2 * math.sin(t))) * e / r; cv.hoja(o, X_ + e * math.cos(t), Y_ + e * .82 * math.sin(t), rnd.uniform(7, 11), math.degrees(t) + rnd.uniform(-50, 50), mix(M_, C_, min(1, w * rnd.uniform(.5, 1.4))), w=.48)
            q.z = o.z
        FAL.append(x + 106); x += 82; q.box(x - 1.6, hy - 18, x + 1.6, hy + 88, (.080, .070, .088)); q.path([(x, hy + 87), (x + 3, hy + 94), (x + 10, hy + 97), (x + 24, hy + 98)], 2.0, (.080, .070, .088)); q.quad((x + 12, hy + 95), (x + 34, hy + 95), (x + 30, hy + 100), (x + 15, hy + 100), (.095, .084, .104)); q.box(x + 14, hy + 93.4, x + 33, hy + 96, (1, .92, .74), ch=lz.c); s.luz(q, x + 24, hy + 94, 54, 44, FAR, .42); s.luz(q, x + 24, hy + 94, 20, 13, (1, .88, .64), .58)
    repite(rnd, -380, fin('arboles'), 196, arb); k.z = q.z + 1; y0, y1 = Y(0, 12.6), Y(1.30, 12.6); q = k.sub(gr=capas['gente']); q.z = k.z; tribuna(q, P, s, -400, fin('gente'), y1 + 4, y1, rnd); k.z = q.z + 1
    # muro con flechas, malla y tunel
    q = k.sub(gr=capas['muro']); q.z = k.z; x1_ = 420 + VEL['muro'] * d
    for i in range(int((XT + 400) / 240) + 1): a = -400 + 240 * i; q.box(a, y1, a + 240.6, y1 + 12, (.044, .038, .052), step=0); q.box(a, y1 + 11, a + 240.6, y1 + 12.4, (.190, .166, .208), step=0); [q.box(a, y1 + y, a + 240.6, y1 + y + .9, (.150, .132, .168), step=0) for y in (28, 44)]
    q.z += 1; repite(rnd, -400, XT, 60, lambda x, n: (q.box(x, y1, x + 1.8, y1 + 45, (.130, .114, .146), step=0), q.line(x, y1 + 12, x + 60, y1 + 44, .6, (.090, .080, .102), step=0), q.line(x, y1 + 44, x + 60, y1 + 12, .6, (.090, .080, .102), step=0)), 0); q.z += 1; tunel_(q, s, XT, x1_ + 60, y0, y1, 168, lz, rnd, 252); q.z += 1
    q.box(XT - 46, y0 - 2, XT, 176, (.090, .078, .098)); q.box(XT - 46, y0 - 2, XT - 41, 176, (.230, .200, .240)); [q.quad((XT - 41, y0 + 2 + 22 * i), (XT, y0 + 13 + 22 * i), (XT, y0 + 24 + 22 * i), (XT - 41, y0 + 13 + 22 * i), (.72, .10, .17) if i % 2 else (.74, .68, .70), step=0) for i in range(3)]; s.luz(q, XT - 20, 118, 70, 60, ROV, .30)
    for i in range(int((x1_ + 400) / 240) + 1): a = -400 + 240 * i; q.box(a, y0, a + 240.6, y1, (.052, .044, .060), step=0); q.box(a, y1, a + 240.6, y1 + 3.6, ROV, ch=lz.r, step=0); q.box(a, y1 + 1.1, a + 240.6, y1 + 2.4, (1, .62, .66), ch=lz.r, step=0, zo=q.z + 1); q.box(a, y0, a + 240.6, y0 + 5, (.020, .017, .025), step=0, zo=q.z + 1)
    q.z += 2
    def pan(x, n): q.box(x, y0, x + 2.2, y1, (.016, .013, .020), step=0); q.box(x + 2.2, y0 + 1, x + 3.1, y1, (.150, .132, .166), step=0); [flecha(q, x + 24 + 27 * i, (y0 + y1) / 2 + 2, 15, 26, 9.5, ROV, FM[(n * 3 + i) % 4]) for i in range(3)]; q.box(x + 40, y0 + 1.4, x + 58, y0 + 4, (1, .95, .92), ch=lz.b, step=0); s.luz(q, x + 49, y0 + 2, 30, 11, (1, .90, .88), .42)
    repite(rnd, -400, x1_, 102, pan, 0); k.z = q.z + 1
    # asfalto
    k.box(-430, -240, 430, y0 + .4, (.044, .037, .052)); k.lin((-430, y0 + .4), (430, y0 + .4), (-430, y0 - 46), (.180, .152, .196)); k.lin((-430, -170), (430, -170), (-430, -70), (.018, .015, .023)); k.box(-430, y0 - 7, 430, y0 - .4, (.62, .07, .13), ch=s.ve(.30)); q = k.sub(gr=capas['cerca']); q.z = k.z + 1; W1 = 420 + VEL['cerca'] * d
    for _ in range(46): x, y = rnd.uniform(-400, W1), y0 - 10 - 124 * rnd.random() ** 1.3; w, h = rnd.uniform(70, 230), rnd.uniform(.5, 1.7); q.quad((x, y), (x + w, y + .3), (x + w * .95, y - h), (x + w * .06, y - h), rnd.choice(((.36, .31, .38), (.72, .50, .32), (.62, .12, .20), (.016, .013, .020))), ch=s.ve(rnd.choice((.20, .30))), step=0)
    q.z += 1; repite(rnd, -300, W1, 430, lambda x, n: q.quad((x, -20), (x + 150, -20), (x + 142, -24.6), (x - 9, -24.6), (.80, .74, .77), step=0), 0); k.z = q.z + 1; [s.luz(k, x, y0 - 40, w, 52, c, v) for x, w, c, v in ((-170, 120, FAR, .20), (160, 140, ROV, .12))]
    # el piso mojado es un espejo: muro, flechas, ventanas y faroles de cabeza, cada uno con la velocidad de lo que refleja
    ym = lambda y: 2 * y0 - y; q = k.sub(gr=capas['casas']); q.z = k.z + 1; [(s.luz(q, x + 4.8, y - h * .42, 7.5, h * .86, sc(c_, .85), .42), [q.sub(gr=q.gr + [s.rizos[(i + j) % 3]], hd=j == 2).glow(x + 4.8 + (j - 1) * 3.4 + d_, y - h * rnd.uniform(.30, .58), rnd.uniform(1.1, 2.2), h * rnd.uniform(.34, .60), sc(c_, 1.0), ch=s.ve((.42, .42, .30)[j]), step=0) for j, d_ in enumerate((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)))]) for i, (x, y, c_) in enumerate(VEN) for h in (rnd.uniform(18, 34),) if y < ym(y1)]; q = k.sub(gr=capas['arboles']); q.z = k.z + 1; [(s.luz(q, x, 2 * hy - 36 - (hy + 94), 17, 46, FAR, .42), s.luz(q, x, 2 * hy - 36 - (hy + 90), 5, 30, (1, .88, .64), .42)) for x in FAL]; k.z = q.z + 1
    q = k.sub(gr=capas['muro']); q.z = k.z + 1
    for i in range(int((x1_ + 400) / 240) + 1): a = -400 + 240 * i; q.box(a, ym(y1 + 5), a + 240.6, y0, (.030, .024, .035), ch=s.ve(.58), step=0)
    q.z += 1
    for i in range(int((x1_ + 400) / 80) + 1): a = -400 + 80 * i; o = q.sub(gr=q.gr + [s.rizos[i % 3]]); yc = ym(y1 + 2.4); o.glow(a + 40, yc - 5, 62, 19, ROV, ch=s.ve(.30), step=0); o.glow(a + 40, yc, 58, 3.4, sc(ROV, .80), ch=lz.r, step=0, zo=q.z + 1); [o.glow(a + rnd.uniform(4, 76), yc - 9, rnd.uniform(3, 7), rnd.uniform(12, 22), ROV, ch=s.ve(.30), step=0, zo=q.z + 1) for _ in range(2)]      # el neon en el agua: sin orilla recta, corrido hacia abajo
    q.z += 2; repite(rnd, -400, x1_, 102, lambda x, n: ([flecha(q.sub(gr=q.gr + [s.rizos[i]]), x + 24 + 27 * i, ym((y0 + y1) / 2 + 2), 15, 24, 9.5, sc(ROV, .42), FM[(n * 3 + i) % 4]) for i in range(3)], s.luz(q, x + 49, y0 - 9, 15, 17, (.86, .80, .80), .42), [q.sub(gr=q.gr + [s.rizos[j]]).glow(x + 49 + d_, y0 - 9 - 2 * j, 3.4 - .5 * j, 10 + 3 * j, (.88, .82, .82), ch=s.ve(.42), step=0) for j, d_ in enumerate((0, -7, 6.4))]), 0); k.z = q.z + 1
    q = k.sub(gr=capas['muro']); q.z = k.z + 1
    for i in range(int((x1_ - XT) / 252) + 1): a = XT + 252 * (i + .5); s.luz(q, a, y0 - 50, 40, 74, FAR, .42); s.luz(q, a, y0 - 44, 13, 62, (1, .88, .66), .42); [q.sub(gr=q.gr + [s.rizos[j % 3]]).glow(a + 5.6 * (j - 2) + rnd.uniform(-2, 2), y0 - 46 - rnd.uniform(-12, 16), rnd.uniform(1.6, 3.4), rnd.uniform(18, 36), (1, .84, .62), ch=s.ve(.42), step=0) for j in range(5)]
    k.z = q.z + 1; J = json.load(open(HERE + '/malla/derrape.json'))['ruedas']; CH = [L.channel(red(1)) for _ in range(6)]; tu = t0 + tp; cb = tq(54); FL = Flujo(sh, s, t0, t1, M=8, paso=1 / 40)
    for nom, xs in (('negro', (168, 128, 34, -66)), ('rojo', (-212, -168, -40, 96))):
        ro = nom == 'rojo'; g, cu = L.group(), L.group(); q = k.sub(gr=g); q.z = k.z + 1; W = max(abs(J[nom][0][0]), abs(J[nom][1][0])) + J[nom][0][2] * 2.0; R = J[nom][0][2]; yb = hy + J[nom][0][1] - R; e = R / .36        # e: unidades por metro
        q.poly([(-W * .90, yb), (W * .90, yb), (W * .84, yb - .50 * e), (W * .30, yb - 1.0 * e), (-W * .45, yb - 1.0 * e), (-W * .88, yb - .62 * e)], (.011, .008, .012)); [q.disc(cx, 2 * yb - cy - hy, r * 1.36, (.009, .007, .010)) for cx, cy, r in J[nom]]; coche3(q, 'r2', nom + '_r', 0, hy, None, {1: lz.r}, amin=2.4, gan=1.0, sel=lambda p: p[:, 1].mean() > -160); s.luz(q, 0, yb - 2, W * 1.25, 11, (.006, .005, .009), .76); q.z += 1
        for i in range(13): x, y = rnd.uniform(-W * .9, W * .8), yb - 8 - 58 * rnd.random() ** 1.2; q.sub(gr=[g, s.rizos[i % 3]]).glow(x, y, rnd.uniform(2.4, 7), rnd.uniform(8, 20), rnd.choice(((.020, .016, .024), (.150, .030, .045) if ro else (.085, .072, .094), (.30, .10, .13))), ch=s.ve(rnd.choice((.42, .58))), step=0)
        q.z += 1; q.poly([(-W, yb + 1), (-W * .86, yb + 6), (W * .86, yb + 6), (W, yb + 1), (W * .8, yb - 4), (-W * .8, yb - 4)], (.008, .006, .011))
        # carroceria: va en su propio grupo, sobre el resorte
        z_ = q.z; q = k.sub(gr=[g, cu]); q.z = z_; piv = s.punto(q, J[nom][0][0] if J[nom][0][0] < 0 else J[nom][1][0], yb, cu); coche3(q, 'r2', nom, 0, hy, CH[::-1], {1: lz.r, 4: lz.b, 5: lz.b}, amin=.7, eje=0); t, _, l = malla_('r2')[nom]
        G_ = t[l == 7].reshape(-1, 2); gx, gy = float(np.median(G_[:, 0])), float(np.median(G_[:, 1])) + hy; q.disc(gx - .1 * e, gy - .02 * e, .115 * e, (.60, .10, .16) if ro else (.52, .48, .54), ch=s.ve(.58)); q.box(gx - .06 * e, gy - .05 * e, gx + .02 * e, gy + .01 * e, (.06, .05, .07), ch=s.ve(.76)); ny = hy + J[nom][0][1] + .33 * e; q.disc(-.22 * e, ny, .235 * e, (.86, .80, .82) if ro else (.62, .09, .15)); q.disc(-.22 * e, ny, .20 * e, (.62, .05, .10) if ro else (.060, .050, .066)); texto(q, '7' if ro else '24', -.22 * e, ny, .23 * e, .045 * e, (.92, .86, .86))
        X_ = t[l == 1].reshape(-1, 2); xt, yt = float(X_[:, 0].min()), float(X_[:, 1].mean()) + hy; s.luz(q, xt + 4, yt, .62 * e, .42 * e, ROV, .58); q.z += 1; [q.quad((xt + 2, yt + a - h), (xt + 2, yt + a + h), (xt - ln, yt + a + h * .2), (xt - ln, yt + a - h * .2), (1, .16, .26), ch=s.ve(v)) for a, h, ln, v in ((0, 3.0, 90, .30), (1, 1.6, 160, .42))]; X_ = t[l == 5].reshape(-1, 2); xf, yf = float(X_[:, 0].max()), float(X_[:, 1].mean()) + hy; s.luz(q, xf - 4, yf, .60 * e, .38 * e, (.96, .93, 1), .58); s.luz(q, xf + .9 * e, yf - .22 * e, 1.5 * e, .42 * e, (.90, .86, .94), .20); q.quad((xf - 1.6 * e, yf), (xf, yf + 1), (xf + 1.9 * e, yf), (xf, yf - 1), (1, .97, 1), ch=s.ve(.42)); k.z = q.z + 1
        q = k.sub(gr=g); q.z = k.z; s.luz(q, xf + 1.5 * e, yb - 4, 1.9 * e, .16 * e, (.92, .88, .96), .30); [rueda2(sh, s, q, cx, cy + hy, r * .98, g, t0, t1) for cx, cy, r in J[nom]]; k.z = q.z + 1
        # agua: cada llanta la arranca del piso y la suelta por detras; el aire se la lleva
        for cx, cy, r in J[nom]:
            tr_ = cx < 0; pr = lambda X, Y, Z, cx=cx: (cx - R * .30 + e * X, yb + 1.5 + e * Y, e); de = lambda v0, v1, a0, a1: lambda r_: (r_.uniform(-.08, .04), r_.uniform(0, .05), 0, -r_.uniform(v0, v1), r_.uniform(v0, v1) * math.tan(math.radians(r_.uniform(a0, a1))), 0)
            FL.bruma(k, pr, de(7, 11, 5, 17), rnd, n=3 if tr_ else 1, vida=1, r0=.16, r1=.80 if tr_ else .42, c=(.62, .54, .63), op=(.42, .42, .30, .20, .12), gr=[g]); FL.brota(k, pr, de(8, 17, 3, 25), rnd, n=30 if tr_ else 12, vida=1, obt=.020, w=(.010, .026), op=(.76, .76, .58, .42, .30), gr=[g], dura=.165 if tr_ else .09); FL.brota(k, pr, de(4, 8, 14, 42), rnd, n=7 if tr_ else 3, vida=2, obt=.014, w=(.014, .030), gr=[g], dura=.34)
        q = k.sub(gr=[g, cu]); q.z = k.z + 1; lengua(P, q, xt + .06 * e, yb + .32 * e, .95 * e, .16 * e, (tq(53, 12) + (.10 if ro else .0), cb + (.02 if ro else .12)), suelo=yb - 3)
        if ro: ni = L.group(); F = [L.group() for _ in range(2)]; q.z += 1; nitro(P, q.sub(gr=q.gr + [ni]), [(xt + .06 * e, yb + .32 * e)], .19 * e, 1.30 * e, F, dr=(-1, 0), suelo=yb - 3); q.z += 14; T.toggle(.06, ni, False); T.toggle(cb + .175, ni, True); turnos(s, F, 4 / 60, cb + .17, t1); onda(T, L, q, s.ve, xt - .10 * e, yb + .32 * e, cb + .172, .10 * e, .80 * e, .26, (.62, .80, 1)); k.z = q.z + 1      # el empujon con el que rebasa
        # chispas del piso del coche cuando la suspension llega al tope: caen, rebotan y se quedan atras
        for a in ((cb - .06, cb + .21) if ro else (t0 + .39,)): raspa(T, L, s, k, xt + .42 * e, yb + .05 * e, e, a, .20, rnd, gr=[g])
        k.z = max(k.z, q.z) + 2; T.move(max(.06, t0 - .3), g, xs[0], 0, 0); ts = (t0 + .02, t0 + .50, cb + .06, t1); [T.move(a, g, x1 - x0, 0, b - a - .02, 13, 1) for a, b, x0, x1 in zip(ts, ts[1:], xs, xs[1:])]; vibra(sh, g, t0 + .03, t1, .5, .066 if ro else .072)
        # la trompa se levanta con el gas, se clava al cambiar de marcha y brinca con cada junta del piso (positivo: trompa abajo)
        fz = lambda x, ro=ro: (-1.5 if x < t0 + .34 else 1.9 if x < t0 + .44 else -1.3) + (2.6 if cb - .07 < x < cb + .02 else 0) + ((-2.4 if cb + .17 < x < cb + .55 else 0) if ro else 0) + (2.4 if any(0 < x - j < .035 for j in ((t0 + .16, tu + .10, cb + .42) if ro else (t0 + .24, tu - .02, cb + .30))) else 0); cabecea(T, cu, piv, resorte(t0, t1 - .02, fz, w=2 * math.pi * 2.6, z=.24, th=-1.0), t0)
    # columnas del tunel que cruzan pegadas a la camara
    q = k.sub(gr=capas['cerca']); q.z = k.z + 1
    for i in range(4): x = 420 + VEL['cerca'] * (tp + .12 + .20 * i); q.box(x - 26, -200, x + 26, 200, (.018, .015, .022)); q.box(x - 26, -200, x - 20, 200, (.115, .096, .108), step=0, zo=q.z + 1); q.box(x + 18, -200, x + 26, 200, (.42, .27, .16), step=0, zo=q.z + 1, ch=s.ve(.58)); s.luz(q, x + 30, 40, 40, 190, FAR, .20); q.z += 2
    [s.luz(q, -200 + 620 * i, -112, 90, 26, (FAR, ROV)[i % 2], .30) for i in range(int((420 + VEL['cerca'] * tp) / 620) + 1)]; k.z = q.z + 1
    G = [L.group() for _ in range(3)]
    for i in range(30): x, y = rnd.uniform(-330, 330), rnd.uniform(-128, 128); w = rnd.uniform(40, 150); k.sub(gr=G[i % 3]).quad((x, y), (x + w, y + .5), (x + w * 1.05, y), (x + w, y - .5), rnd.choice(((.92, .88, .95), (1, .82, .62))), ch=s.ve(rnd.choice((.20, .30))), step=0)
    turnos(s, G, .15, t0, t1); barrido(sh, CH, t0, tu + .05, .187, 1.35, .022); barrido(sh, CH, tu + .07, t1, .12, 1.8, .014); T.shake(t0, .9, d); T.shake(cb + .02, 1.6, .12); sacude(T, cb + .17, 3.0, .50); T.shake(tu, 1.8, .16); rt = sh.macro([('pulse', lz.r, 1.7, .04, .30), ('pulse', lz.c, 1.2, .04, .30)]); [sh.fire(t + .01, rt) for t in (t0, tq(53, 12), cb)]
    print('niveles', reparte(sh, n0, capas=(-3, -1, 1, 3)))
# ---------------------------------------------------------------- de frente
def boca(k, s, V, lz, rnd):
    """la salida del tunel que se va quedando atras: muro de concreto con la boca encendida, senales y edificios encima."""
    P, u = V.P, V.n(1); A, B, H = 8.6, 60, 6.6; bx = lambda x0, y0, x1, y1, c, **q: k.quad(P(x0, y0), P(x1, y0), P(x1, y1), P(x0, y1), c, **q)
    bx(-B, 0, B, 17, (.070, .060, .078)); bx(-B, 16.4, B, 17, (.190, .166, .206), step=0); k.z += 1
    for sg in (-1, 1):
        for i in range(8): a = A + 1.6 + 4.4 * i; bx(sg * a, 9, sg * (a + 3.2), 15.4, (.050, .043, .058), step=0); [bx(sg * (a + .3 + 1.0 * j), y, sg * (a + .95 + 1.0 * j), y + 1.5, sc(rnd.choice(((.96, .76, .46), (.92, .84, .80), (.94, .60, .36))), .8), step=0, ch=lz.c, zo=k.z + 1) for j in range(3) for y in (9.8, 12.6) if rnd.random() < .6]
    k.z += 2; [bx(sg * (A + .2 + 1.35 * i), H + .4, sg * (A + 1.0 + 1.35 * i), H + 1.2, (ROV, (.80, .74, .76))[i % 2], step=0, **({'ch': lz.r} if i % 2 == 0 else {})) for sg in (-1, 1) for i in range(7)]; bx(-A - .7, 0, A + .7, H + .9, (.200, .172, .200)); bx(-A, 0, A, H, (.052, .042, .050)); k.lin(P(-A, 0), P(A, 0), P(-A, H), (.52, .35, .20), ch=s.ve(.58)); z0 = k.z
    for i, z in enumerate((1.25, 1.6, 2.1, 2.9, 4.2)):                          # lamparas del techo que se pierden adentro
        a, y = V.P(-A, H, z)[0], V.P(0, H - .5, z)[1]; e = V.n(1, z); k.z = z0 + 6 - i
        for sg in (-1, 1): x = V.P(sg * 4.2, 0, z)[0]; k.quad((x - 1.4 * e, y), (x + 1.4 * e, y), (x + 1.2 * e, y + .26 * e), (x - 1.2 * e, y + .26 * e), (1, .84, .58), ch=lz.c, step=0); s.luz(k, x, y, 3.6 * e, 1.8 * e, FAR, .42)
    k.z = z0 + 7; bx(-3.4, H + 1.6, 3.4, H + 4.0, (.030, .018, .026)); texto(k, 'MIZ', *P(0, H + 2.8), 1.7 * u, .24 * u, (1, .90, .92), ch=s.v1, borde=(ROV, s.v1, .10 * u)); s.luz(k, *P(0, H + 2.8), 6 * u, 3 * u, ROV, .30)
def t_rebasa(sh):
    """la camara va adelante, casi en el suelo: los coches salen del tunel, el rojo la rebasa por un lado y el negro se queda llenando el cuadro con los faros."""
    P = plato4(sh); n0 = len(sh.L.new); L, T, s = sh.L, sh.T, P.v; t0, t1 = tq(54, 4), tq(55); d = t1 - t0; vp = (0, -26); per = PER; k, C, cen = capa2(sh, t0, t1, s, vp); R = Reloj(sh, t0, t1); rnd = random.Random(8); V = ruta(ViaR, sh, k, C, cen, t0, t1, per, vp, 330, .62, S=6, near=.24, cuts=(.6, 1.5, 3.2), off=.0); FM = P.fm; lz = P.lz
    asfalto2(k, s, V); fachadas(k, s, V, lz=lz); N_ = list(V.span()); vivo = [n for n in N_ if n >= 0]; tn = V.B
    # la boca del tunel tapa todo lo de atras al empezar; se aleja como un modulo mas
    (gb, _), = tres(V, R, -1, cortes=()); q = k.sub(gr=gb); q.z = k.z + 1; boca(q, s, V, lz, rnd); k.z = q.z
    M_ = {n: tres(V, R, n) for n in vivo}; calle_(k, s, V, P, lz, FM, vivo, M_, 4, -1); corredor(k, s, V, lz=lz); calle_(k, s, V, P, lz, FM, vivo, M_, sg=-1, adentro=True)
    textura(s, t0, t1); cg = {}; CH = [L.channel(red(1)) for _ in range(4)]; fa = {n: L.channel(red(1.4)) for n in ('rojo', 'negro')}; tr = t0 + .74; BL = (.96, .93, 1); FL = Flujo(sh, s, t0, t1, M=8, paso=1 / 40); grano(FL, k, V, rnd, viene=False, z0=1.6)
    for nom, x, dz in (('rojo', 2.1, 8.2), ('negro', -1.15, 5.4)):
        g = cg[nom] = L.group(); q = k.sub(gr=g); q.z = k.z + 1; t, _, l = malla_('r3')[nom]; F = t[l == 5].reshape(-1, 2); xm = float(F[:, 0].mean()); LU = [(float(F[m][:, 0].mean()), float(F[m][:, 1].mean()) + vp[1]) for m in (F[:, 0] < xm, F[:, 0] >= xm)]; e = V.f / (dz - 2.1); xc = V.f * x / (dz - 2.1); b = vp[1] - V.f * V.h / (dz - 2.1)
        q.quad((xc - 1.0 * e, b), (xc + 1.0 * e, b), (xc + .94 * e, b - .8 * e), (xc - .94 * e, b - .8 * e), (.012, .009, .013)); coche3(q, 'r3', nom + '_r', *vp, None, {1: lz.r, 4: fa[nom], 5: fa[nom]}, amin=4, gan=1.0, sel=lambda p: p[:, 1].mean() > -165); huella(P, q, xc - 1.04 * e, xc + 1.04 * e, b, .12 * e); s.luz(q, xc, b - .30 * e, 1.2 * e, .40 * e, (.52, .055, .085) if nom == 'rojo' else (.22, .19, .25), .30)
        s.luz(q, xc, b - .62 * e, 1.7 * e, .62 * e, BL, .20); [columna(s, q, u, 2 * b - v + .16 * e, .20 * e, 1.05 * e, BL, rnd, n=12) for u, v in LU]
        k.z = q.z; estela3(FL, k, V, x, dz - 1.4, rnd, [g], viene=False, n=9, ancho=1.0, zs=(0., 2.5)); q = k.sub(gr=g); q.z = k.z + 1; coche3(q, 'r3', nom, *vp, CH, {1: lz.r, 4: fa[nom], 5: fa[nom]}, amin=1.0)
        cara(s, q, nom, vp, lz, FL, rnd)
        hx, hy, hr, c = ((-72, 25.4, 6.2, (.50, .46, .52)) if nom == 'negro' else (111, 16.0, 4.3, (.86, .80, .82))); hy += vp[1]; q.poly([(hx - 1.9 * hr, hy - 1.0 * hr), (hx + 1.9 * hr, hy - 1.0 * hr), (hx + 1.2 * hr, hy - .5 * hr), (hx - 1.2 * hr, hy - .5 * hr)], sc(c, .30), ch=s.ve(.76)); q.disc(hx, hy, hr, sc(c, .62), ry=hr * .92, ch=s.ve(.76)); q.quad((hx - .82 * hr, hy - .30 * hr), (hx + .82 * hr, hy - .30 * hr), (hx + .80 * hr, hy + .28 * hr), (hx - .80 * hr, hy + .28 * hr), (.03, .025, .035)); q.quad((hx - .4 * hr, hy + .02 * hr), (hx + .3 * hr, hy + .02 * hr), (hx + .4 * hr, hy + .22 * hr), (hx - .3 * hr, hy + .22 * hr), (.34, .30, .38), step=0, zo=q.z + 1); q.z += 1
        for u, v in LU: r = .56 * e; s.luz(q, u, v, r * 1.9, r * 1.1, BL, .20); s.luz(q, u, v, r * .95, r * .60, BL, .30); s.luz(q, u, v, r * .5, r * .3, (1, 1, 1), .58); q.z += 1; q.quad((u - r * 3.0, v), (u, v + .016 * e), (u + r * 3.0, v), (u, v - .016 * e), BL, ch=s.ve(.42))
        [s.luz(q, xc + d_ * 1.12 * e, b + .10 * e, .50 * e, .22 * e, (.62, .56, .66), .30) for d_ in (-1, 1)]; k.z = q.z; c = s.punto(k, xc, b + 4); temblor(sh, g, t0 + .03, t1, .5, (4 if nom == 'rojo' else 5) * TIC)
        for i0, m, dg in ((0, 4, 1.4), (4, 4, -2.8)) if nom == 'rojo' else ((0, 4, -1.0), (5, 4, 2.2), (10, 4, -1.8)): [R.gira(i0 + j, g, c, dg * w) for j, w in enumerate(reparto(m))]
    ca, cr = cg['negro'], cg['rojo']; n = R.n; [R.escala(8 + j, ca, cen, 1.86 ** w) for j, w in enumerate(reparto(n - 9, s=1.0))]; [R.corre(10 + j, ca, 16 * w) for j, w in enumerate(reparto(n - 11))]; [(R.escala(j, cr, cen, 1.7 ** w), R.corre(j, cr, 8 * w)) for j, w in enumerate(reparto(5))]; [(R.escala(5 + j, cr, cen, 5.4 ** w), R.corre(5 + j, cr, 60 * w)) for j, w in enumerate(reparto(4, s=1.0))]; R.cierra(); T.toggle(t0 + .752, cr, False)
    k.z += 2; g5 = L.group(); rafaga(P, g5, 1, tr - .03, k=k, cen=cen); lente(sh, s, k, tr + .05, t1, random.Random(5), n=9, zona=((-120, 335), (-118, 122))); barrido(sh, CH, t0, t1, per * 2, 1.55, .03); viento_(s, k, vp, t0, t1, rnd, r0=170)
    fl = sh.macro([('pulse', fa['negro'], 2.0, .05, .16)]); [sh.fire(tq(54, q_) + .01, fl) for q_ in (12, 14)]; rt = sh.macro([('pulse', lz.r, 1.7, .04, .30), ('pulse', lz.c, 1.2, .04, .30)]); [sh.fire(tq(54, q_) + .01, rt) for q_ in (4, 8, 12)]; T.shake(t0, 1.0, .5); sacude(T, tr - .06, 4.4, .55); T.shake(tr + .50, 1.2, t1 - tr - .52)
    print('niveles', reparte(sh, n0, capas=(-3, -1, 1, 3)))
def prueba5(sh): t_caza(sh); rodaje(sh)
def prueba6(sh): t_lado(sh); rodaje(sh)
def prueba7(sh): t_rebasa(sh); rodaje(sh)
