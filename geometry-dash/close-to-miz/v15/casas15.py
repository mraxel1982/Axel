"""casas15.py: las tres casas de cerca, que son las que dan la profundidad: el edificio de la esquina (entre el cruce y el callejon) y el de la cochera (entre el callejon y el muelle)."""
from arq15 import *
X2, X3, X4, X5 = 607., 848., 1445., 1789.                                      # orillas de las dos casas
AF = .69                                                                       # tamano al que se ve su frente
HB2, HB3 = 575., 640.                                                          # altura de sus techos
FOCO = 970.                                                                    # distancia focal en los mismos pixeles que h: z = FOCO / a
# ---------------------------------------------------------------- luz
class Luz:
    def __init__(s, X, h, a, c, f, R): s.p, s.c, s.f, s.R = (X * E_, h, FOCO / a), c, f, R
FAROL = (1., .62, .32)
LUCES = [Luz(500, 372, .76, FAROL, 1.15, 165), Luz(556, 208, .60, FAROL, .95, 110), Luz(820, 372, .76, FAROL, 1.45, 160), Luz(872, 122, .62, (1., .66, .34), 1.1, 58), Luz(1690, 362, .76, FAROL, 1.45, 160), Luz(1960, 372, .76, FAROL, 1.45, 160), Luz(1880, 150, .60, (1., .72, .42), .8, 90), Luz(1868, 330, .54, (1., .16, .20), .7, 70)]
NIEB = (.105, .128, .165)
def ilum(alb, X, h, a, n, amb, niebla=.30, solo=None):
    """color de un punto: lo que refleja por la luz del cielo nublado mas la de cada farol segun su distancia y el angulo en que le pega."""
    p = (X * E_, h, FOCO / a); r = list(amb)
    for l in (LUCES if solo is None else solo):
        d = [u - v for u, v in zip(l.p, p)]; D = math.sqrt(sum(v * v for v in d)) + 1e-6; c = max(0., sum(u * v for u, v in zip(d, n)) / D) * .85 + .15; k = l.f * c / (1 + (D / l.R) ** 2)
        if sum(u * v for u, v in zip(d, n)) < -20: continue
        r = [u + v * k for u, v in zip(r, l.c)]
    c = [u * v for u, v in zip(alb, r)]; w = niebla * max(0., 1 - a / AF); return tuple(max(0., min(1., u * (1 - w) + v * w)) for u, v in zip(c, NIEB))
IZQ_, DER_, FRE = (-1, 0, 0), (1, 0, 0), (0, 0, -1)
LADR, PIED, FIER = (.50, .375, .355), (.60, .56, .58), (.20, .195, .23)          # ladrillo, piedra y fierro (cuanto reflejan)
# ---------------------------------------------------------------- piezas de los muros de lado
def cristal(r, luz):
    """colores de una ventana: (arriba, abajo, cortina o reflejo)."""
    if luz: k = r.uniform(.72, 1.02); return mul((1., .80, .50), k), mul((.96, .70, .40), k * .92), mul((1., .90, .68), k)
    k = r.uniform(.78, 1.2); return mul((.105, .135, .175), k), mul((.075, .092, .122), k), mul((.21, .26, .32), k)
def cornisa(t, h, alto, sal, col, dz=6, mens=True, sombra=(.018, .018, .026)):
    """cornisa que sobresale: friso, mensulas, asiento oscuro, cara y remate con luz."""
    c = col(h, t.a); t.banda(h - alto * 1.5, h - alto * .62, mul(c, .60), dz); t.banda(h - alto * 1.62, h - alto * 1.5, mul(c, 1.15), dz + 1, sal=2)
    if mens and t.i % 2 == 0: t.banda(h - alto * 1.45, h - alto * .62, mul(c, .48), dz + 1, u0=.35, u1=.95, sal=sal * .72); t.cara(h - alto * 1.45, h - alto * .62, 0, sal * .72, mul(c, 1.05), dz + 2, u=.35)
    t.repisa(h - alto * .62, 0, sal, mul(c, .22), dz + 3); t.banda(h - alto * .62, h - alto * .16, mul(c, .92), dz + 4, sal=sal); t.filo(h - alto * .24, h, mul(c, 1.32), dz + 5, sal=sal + 3.5); t.filo(h - 1.6, h, mul(c, 1.9), dz + 6, sal=sal + 3.5)
def ventana_lado(t, h0, h1, orilla, vid, muro, borde, luz, dz=3, fondo=10.):
    """tira de una ventana metida en un muro de lado: dintel, vidrio, travesano, repisa y, en la orilla lejana, el canto que mira a la camara."""
    a, b, c = vid; hm = h0 + (h1 - h0) * .50; pi = borde(h1 + 6, t.a); t.banda(h1, h1 + 9, pi, dz, sal=1.5); t.banda(h1 + 7.4, h1 + 9, mul(pi, 1.45), dz + 1, sal=1.5); t.banda(h0, h1, mul(a, .92) if luz else (.028, .030, .040), dz)
    t.banda(hm + 2, h1 - 7, a, dz + 1); t.banda(h0 + 3, hm - 2, b, dz + 1); t.banda(h1 - 7, h1, (.020, .020, .028), dz + 1); t.banda(hm - 2, hm + 2, (.060, .060, .075) if not luz else (.30, .19, .10), dz + 1)
    if t.i % 2: t.banda(hm + 6, h1 - 14, c, dz + 2, u0=.25, u1=.62)
    if orilla: q = muro(hm, t.a, FRE); t.cara(h0, h1, -fondo, 0, suma(q, (.10, .06, .02) if luz else (.012, .014, .020)), dz + 2); t.cara(h0, h1, -fondo - 1.6, -fondo, (.022, .022, .030), dz + 2)
    s_ = borde(h0 - 3, t.a); t.banda(h0 - 6, h0, mul(s_, 1.12), dz + 1, sal=3.5); t.banda(h0 - 11, h0 - 6, (.015, .013, .018), dz)
def ladrillos(t, h0, h1, col, r, n, dz=1, evita=()):
    """unos cuantos ladrillos sueltos, mas claros o mas oscuros."""
    for _ in range(n):
        h = r.uniform(h0, h1); u = r.uniform(.02, .7)
        if any(a - 4 < h < b + 4 for a, b in evita): continue
        t.banda(h, h + 5.2, mul(col(h, t.a), r.choice((.62, .74, 1.28, 1.5))), dz, u0=u, u1=u + r.uniform(.35, .75), hd=True)
def balcon(M, h, a0, a1, sal, col, base=8, alto=40, hd=None):
    """balcon de fierro de una escalera de emergencia: piso visto desde abajo, orilla, barandal largo y sus dos cabeceras."""
    T_ = [t for t in M if a1 - .004 < t.a < a0 - .004]
    for t in T_:
        c = col(h, t.a); w = mul(c, 1.9); fin, ini = t is T_[0], t is T_[-1]; u1 = 1. if ini else None
        if fin: t.cara(h + alto - 2.5, h + alto, 0, sal, c, base); t.cara(h + alto * .5, h + alto * .5 + 1.6, 0, sal, c, base); [t.cara(h, h + alto, sal * v, sal * v + 1.8, c, base) for v in (.33, .66)]
        t.repisa(h, 0, sal, mul(c, .52), base, u1=u1); [t.repisa(h, sal * v, sal * v + 2.2, mul(c, 1.15), base + 1, u1=u1) for v in (.18, .42, .66)]; t.cara(h - 1.6, h + 1.0, 0, sal, mul(c, .9), base + 1, u=.5)
        t.banda(h - 5, h + 1, mul(c, 1.1), base + 2, sal=sal, u1=u1); t.banda(h - .4, h + 1, w, base + 3, sal=sal, u1=u1); t.banda(h + alto - 3, h + alto, mul(c, 1.25), base + 2, sal=sal, u1=u1); t.banda(h + alto - 1., h + alto, w, base + 3, sal=sal, u1=u1)
        for u in (0., .5): t.cara(h, h + alto - 2, sal - 1.1, sal + 1.1, c, base + 2, u=u)
    if T_:                                                                     # la cabecera que mira a la camara
        a = round(T_[-1].a + .01, 2); t = next((q for q in M if abs(q.a - a) < .004), None)
        if t: c = mul(col(h, t.a), 1.25); [t.cara(h + alto * v - 1.4, h + alto * v + 1.4, 0, sal, mul(c, g), base + 1) for v, g in ((0, 1.), (.5, .9), (1, 1.5))]; [t.cara(h, h + alto, sal * v - 1, sal * v + 1.1, c, base + 2) for v in (.03, .34, .66, .97)]
def escalera(M, h0, h1, a0, a1, s0, s1, col, base=8):
    """tramo inclinado entre dos balcones: sube de (a0, h0) a (a1, h1) a lo largo del muro."""
    al = lambda a: h0 + (h1 - h0) * (1 / a - 1 / a0) / (1 / a1 - 1 / a0); T_ = [t for t in M if min(a0, a1) - .004 < t.a < max(a0, a1) - .004]
    for t in T_:
        c = col((h0 + h1) / 2, t.a); H0, H1 = al(t.a), al(t.a + .01)
        for sal, k in ((s0, .75), (s1, 1.35)): t.pon(((t.q(0, sal), t.y(H0 - 5, 0)), (t.q(1, sal), t.y(H1 - 5, 1)), (t.q(0, sal), t.y(H0 + 5, 0))), mul(c, k), base + (1 if sal == s0 else 4))
        for u in (.12, .62): t.cara(H0 + (H1 - H0) * u - 1.2, H0 + (H1 - H0) * u + 1.4, s0, s1, mul(c, 1.2), base + 3, u=u)
# ---------------------------------------------------------------- edificio de la esquina
PISOS2 = ((195, 268), (316, 389), (437, 510))
def esquina(C):
    W = VA; C.casas = getattr(C, 'casas', {})
    # muro que da a la avenida
    amb = (.35, .35, .43); r = random.Random(31); M = Lado(C, W, X2, .69, .49, -1, 1, -950, vuelo=150); C.casas['W2'] = M
    muro = lambda h, a, n=IZQ_: ilum(LADR, X2, h, a, n, amb); pied = lambda h, a: ilum(PIED, X2, h, a, IZQ_, amb); fier = lambda h, a: suma(ilum(FIER, X2 - 14, h, a, IZQ_, (.34, .34, .42)), (.004, .004, .006)); V = ((.67, .65), (.62, .60), (.58, .56), (.55, .53), (.51, .50)); luz = {(0, 1), (1, 1), (3, 0), (2, 2), (4, 1), (1, 0)}
    for t in M:
        v = next((j for j, (a, b) in enumerate(V) if b - .004 < t.a < a - .004), None); hu = PISOS2 if v is not None else ()
        for h0, h1, c in tramos(0, 552, lambda h: muro(h, t.a)): t.banda(h0, h1, c, 0)
        ladrillos(t, 190, 530, muro, t.r, 7 if v is None else 4, evita=[(a - 12, b + 10) for a, b in hu])
        for j, (h0, h1) in enumerate(hu): ventana_lado(t, h0, h1, abs(t.a - V[v][1]) < .004, cristal(random.Random(97 * v + j), (v, j) in luz), muro, pied, (v, j) in luz)
        if t.i < 1: [t.banda(h, h + 15, mul(pied(h, t.a), .80 if i % 2 else .95), 1, u1=.9 if i % 2 else 1.6) for i, h in enumerate(range(186, 520, 20))]
        cornisa(t, HB2, 30, 17, lambda h, a: mul(pied(h, a), .62))
        # planta baja: cortinas metalicas, puerta y un local con luz
        c = lambda h: ilum((.44, .43, .42), X2, h, t.a, IZQ_, amb); q = t.a
        t.banda(0, 142, mul(c(60), .55), 1); t.repisa(142, 0, 12, (.035, .034, .042), 6); t.banda(142, 172, mul(c(150), .80), 7, sal=12); t.banda(168, 174, mul(c(170), 1.35), 8, sal=14); t.banda(142, 145, mul(c(140), .42), 8, sal=12)
        if .60 <= q < .679:                                                    # cortina de fierro
            [t.banda(12 + 8 * i, 12 + 8 * i + 6.4, mul(c(20 + 8 * i), .72 + .10 * (i % 2)), 2) for i in range(13)]; t.banda(114, 126, mul(c(120), .95), 3, sal=4)
        elif .545 <= q < .584: t.banda(14, 116, (.98, .76, .46), 2); t.banda(66, 72, (.34, .22, .13), 3); t.banda(20, 58, (.80, .56, .32), 3, u0=.2, u1=.6); t.banda(110, 118, (.05, .045, .05), 3); t.banda(0, 14, mul(c(8), .5), 3)
        elif .515 <= q < .535: t.banda(4, 112, (.055, .060, .072), 2); t.banda(66, 104, (.13, .16, .19), 3, u0=.1, u1=.7)
        else: t.banda(0, 140, mul(c(70), .78), 2); t.banda(0, 26, mul(c(12), .45), 3)
    for h in (430, 309, 188): balcon(M, h, .60, .52, 30, fier)
    escalera(M, 309, 430, .585, .545, 8, 22, fier); escalera(M, 188, 309, .55, .585, 8, 22, fier)
# ---------------------------------------------------------------- frentes
def fachada(F, col, h0, h1, vanos, hil=9.4, sueltos=.30, sem=5, evita=(), paso=26., linea=.62, tol=.026):
    """pared de ladrillo de h0 a h1 con huecos de verdad: vanos = [(x0, x1, h0, h1)]. Color por tramos segun la luz, juntas entre hiladas y ladrillos sueltos."""
    r = random.Random(sem); H = sorted({h0, h1, *[v for q in vanos for v in q[2:] if h0 < v < h1]}); n = 0
    for a, b in zip(H, H[1:]):
        m = (a + b) / 2; V = [(q[0], q[1]) for q in vanos if q[2] < m < q[3]]
        for x0, x1 in huecos(F.L, V):
            k = max(1, int(round((x1 - x0) / paso / 2))); w = (x1 - x0) / k
            for i in range(k):
                for c0, c1, c in tramos(a, b, lambda h: col(x0 + w * (i + .5), h), tol=tol, paso=13.): F.r(x0 + w * i, x0 + w * (i + 1), c0, c1, c, 0, 0)
    y = h0 + hil
    while y < h1 - 2:
        V = [(q[0], q[1]) for q in vanos if q[2] - 1 < y < q[3] + 1]
        for x0, x1 in huecos(F.L, V): F.r(x0, x1, y - .75, y + .75, mul(col((x0 + x1) / 2, y), linea), 0, 1, hd=x1 - x0 < 40 or None)
        y += hil
    for _ in range(int((h1 - h0) * F.L / 9000)):                                # manchas de humedad y partes mas claras
        x, h = r.uniform(0, F.L), r.uniform(h0 + 20, h1 - 20); a, b = r.uniform(24, 60), r.uniform(30, 90); x = min(max(x, a * .7), F.L - a * .7); F.brillo(x, min(max(h, h0 + b * .7), h1 - b * .7), a, b, (.02, .017, .022) if r.random() < .7 else mul(col(x, h), 1.7), .42 if r.random() < .5 else .3, 0, 3, hd=True)
    for _ in range(int((h1 - h0) * F.L / hil / 21 * sueltos)):
        i = r.randrange(int((h1 - h0) / hil)); h = h0 + i * hil; w = r.choice((10, 20, 20, 20)); x = 10 * (i % 2) + 21 * r.randrange(int(F.L / 21)); x1 = min(F.L, x + w)
        if any(q[0] - 1 < x1 and x < q[1] + 1 and q[2] - 2 < h + hil and h < q[3] + 2 for q in list(vanos) + list(evita)): continue
        F.r(x, x1, h + .9, h + hil - .9, mul(col(x, h), r.choice((.58, .70, .80, 1.20, 1.34, 1.5))), 0, 2, hd=True)
def ventana(F, x, h0, h1, w, col, luz, sem, hoja=.01, dint=True, ac=False, cortina=True):
    """ventana metida: vidrio, marco y cantos un plano atras; dintel y repisa de piedra adelante. x: centro."""
    r = random.Random(sem); d = -hoja; x0, x1, hm = x - w / 2, x + w / 2, h0 + (h1 - h0) * .52; b = col(x, h0); a, c, e = cristal(r, luz); W = F.W; ja = suma(mul(b, .72), (.16, .10, .04) if luz else (0, 0, .004)); mar = (.085, .075, .080) if not luz else (.20, .125, .075)
    F.r(x0 - 14, x0 + 1, h0 - 4, h1 + 6, ja, d, 0); F.r(x1 - 1, x1 + 14, h0 - 4, h1 + 6, mul(ja, .82), d, 0); F.r(x0, x1, h0 - 4, h1 + 4, mar, d, 1)
    F.r(x0 + 3, x1 - 3, hm + 2, h1 - 3.5, a, d, 2); F.r(x0 + 3, x1 - 3, h0 + 3, hm - 2, b_ := c, d, 2)
    if luz:
        F.r(x0 + 3, x1 - 3, h1 - 3.5 - (h1 - hm) * r.uniform(.22, .75), h1 - 3.5, mul(a, .80), d, 3); F.velar(x0 + 3, x1 - 3, h0 + 3, hm - 2, (.30, .16, .06), .42, d, 3)
        for q in ((x0 + 3, x0 + 3 + w * r.uniform(.12, .20)), (x1 - 3 - w * r.uniform(.12, .20), x1 - 3)) if cortina else (): F.r(*q, h0 + 3, h1 - 3.5, mul(a, .70), d, 4); F.r((q[0] + q[1]) / 2 - .8, (q[0] + q[1]) / 2 + .8, h0 + 3, h1 - 3.5, mul(a, .52), d, 5, hd=True)
        if r.random() < .5: q = x + r.uniform(-w * .16, w * .16); F.r(q - 5, q + 5, h0 + 3, h0 + 11, (.20, .11, .06), d, 5); F.disco(q, h0 + 17, 7, (.17, .20, .09), d, 5, rh=9)
    else:
        q = x0 + 3 + w * r.uniform(.05, .3); F.cuad((q, h1 - 3.5), (q + w * .26, h1 - 3.5), (q + w * .26 - 13, hm + 2), (q - 13, hm + 2) if q - 13 > x0 + 3 else (x0 + 3, hm + 2), e, d, 3)
        if r.random() < .6: F.r(x0 + 3, x1 - 3, h1 - 3.5 - (h1 - hm) * r.uniform(.3, .8), h1 - 3.5, mul((.17, .165, .17), r.uniform(.7, 1.1)), d, 3)
    F.r(x0, x1, hm - 2, hm + 2, mul(mar, 1.5), d, 6); F.r(x0, x1, h1 - 6, h1 + 5, (.014, .013, .018), d, 6)
    p = lambda k: ilum(PIED, F.X0 + x / E_, h0, F.a, FRE, F.amb) if k == 1 else mul(ilum(PIED, F.X0 + x / E_, h1, F.a, FRE, F.amb), k)
    if dint: F.r(x0 - 5, x1 + 5, h1, h1 + 12, mul(p(1.0001), .92), 0, 4); F.r(x0 - 5, x1 + 5, h1 + 10.4, h1 + 12, mul(p(1.0001), 1.45), 0, 5); F.r(x0 - 5, x1 + 5, h1, h1 + 1.6, mul(p(1.0001), .45), 0, 5); F.r(x - 5, x + 5, h1 - .5, h1 + 14, mul(p(1.0001), 1.16), 0, 6)
    F.r(x0 - 6, x1 + 6, h0 - 7, h0, mul(p(1), 1.10), 0, 6); F.r(x0 - 6, x1 + 6, h0 - 1.6, h0, mul(p(1), 1.65), 0, 7); F.r(x0 - 4, x1 + 4, h0 - 14, h0 - 7, mul(b, .42), 0, 4)
    for q in (x0 - 2, x1 - 3) if r.random() < .7 else (): F.velar(q, q + 5, h0 - 14 - r.uniform(20, 44), h0 - 9, (.02, .017, .02), .42, 0, 5, 'arriba', hd=True)
    if ac: aire(F, x, h0 + 1, w * .62, 27, col)
def aire(F, x, h0, w, alto, col, da=.01):
    """aparato de aire acondicionado, con sus cantos."""
    c = suma(mul(col(x, h0), .55), (.155, .155, .17)); F.caja(x - w / 2, x + w / 2, h0, h0 + alto, c, mul(c, .52), mul(c, .24), da, 12); z = 12 + 3 * int(da * 100) + 1; F.r(x - w / 2, x + w / 2, h0 + alto - 2, h0 + alto, mul(c, 1.5), da, z)
    [F.r(x - w / 2 + 3, x + w / 2 - 3, h0 + 4 + 4.4 * i, h0 + 6 + 4.4 * i, mul(c, .42), da, z, hd=True if i % 2 else None) for i in range(int((alto - 8) / 4.4))]
def remate(F, h, alto, col, n=2):
    """cornisa del frente: friso con mensulas en el muro y dos escalones que vuelan."""
    p = lambda x, k: mul(ilum(PIED, F.X0 + x / E_, h, F.a, FRE, F.amb), k); L = F.L; m = 6; F.r(0, L, h - alto * 1.7, h, mul(p(L / 2, .40), 1), 0, 8)
    for i in range(m): x0, x1 = L * i / m, L * (i + 1) / m; c = p((x0 + x1) / 2, 1); F.r(x0, x1, h - alto * 1.55, h - alto * .75, mul(c, .60), 0, 9); F.r(x0, x1, h - alto * 1.7, h - alto * 1.55, mul(c, 1.05), 0, 9); F.r(x0 - .5, x1 + .5, h - alto * .55, h - alto * .1, mul(c, .92), .01, 16); F.r(x0 - .5, x1 + .5, h - alto * .1, h + alto * .1, mul(c, 1.25), .02, 20)
    k = int(L / 31); [F.caja(L * (i + .5) / k - 5, L * (i + .5) / k + 5, h - alto * 1.45, h - alto * .55, p(L * (i + .5) / k, .95), p(L * (i + .5) / k, .5), None, .01, 10) for i in range(k)]
    F.r(-3, L + 3, h - alto * .62, h - alto * .52, (.018, .017, .024), .01, 17); F.r(-6, L + 6, h - alto * .16, h - alto * .06, (.020, .019, .026), .02, 21)
def toldo(F, x0, x1, h1, h0, c, vuela=4, fr=9, z=30, tela2=(.42, .40, .38), luz=1., base=0.):
    """toldo de tela a rayas que vuela hacia la calle. La lona y su costado se dibujan una vez por cada tramo del camino, con la inclinacion justa (en escalones se le veian los dientes); la cenefa va en su propio plano."""
    C, W = F.C, F.W; n = max(5, int(round((x1 - x0) / 24))) | 1; w = (x1 - x0) / n; a0 = round(F.a + base, 2); a1 = round(a0 + vuela * .01, 2); m = 2 if vuela > 2 else 1; alt = lambda b: h1 + (h0 - h1) * (b - a0) / (a1 - a0)
    for D, g in miradas(F, x0, x1, a0):
        def capa(b, dz): f, ap = F.pl(round(b - F.a, 2)); f = f.sub(gr=[g] if g else None); f.k.z = F.z0 + z + dz + F.hondo(round(b - F.a, 2)); return f, lambda x, h, b: f.p(W.q(F.X0 + x / E_, b) - D * E_ * (b - ap), W.y(h, b))
        x = x0 if D < F.X0 + x0 / E_ else x1 if D > F.X0 + x1 / E_ else None
        if x is not None: f, P = capa((a0 + a1) / 2, 0); f.k.quad(P(x, h1, a0), P(x, h0, a1), P(x, h0 - fr, a1), P(x, h0 - fr, a0), mul(c, .40 * luz), step=0)
        for j in range(m):
            b0, b1 = [a0 + (a1 - a0) * i / m for i in (j, j + 1)]; k = (.86 if m > 1 else .84) * luz * (1. if j == 0 else .78); f, P = capa((b0 + b1) / 2, 2 + 2 * j); f.k.quad(P(x0, alt(b0), b0), P(x1, alt(b0), b0), P(x1, alt(b1) - .8, b1), P(x0, alt(b1) - .8, b1), mul(c, k), step=0); f.k.z += 1
            for i in range(1, n, 2): A, B, E, G = [P(x0 + w * u, alt(b) - (.8 if b == b1 else 0), b) for b in (b0, b1) for u in (i, i + 1)]; f.k.aff(SOLID, (A[0] + B[0] + E[0] + G[0]) / 4, (A[1] + B[1] + E[1] + G[1]) / 4, (B[0] - A[0] + G[0] - E[0]) / 2, (B[1] - A[1] + G[1] - E[1]) / 2, (E[0] - A[0] + G[0] - B[0]) / 2, (E[1] - A[1] + G[1] - B[1]) / 2, mul(tela2, k))
    e, zz = round(vuela * .01 + base, 2), z + 7; F.r(x0, x1, h0 - fr, h0, mul(c, .60 * luz), e, zz); [F.r(x0 + w * i, x0 + w * (i + 1), h0 - fr, h0, mul(tela2, .60 * luz), e, zz + 1) for i in range(1, n, 2)]; F.r(x0, x1, h0 - 1.4, h0 + .6, mul(tela2, .95 * luz), e, zz + 2)
def neon(F, t, x, h, alto, w, c, da=0., z=40, vert=False, ch=None, hal=.34, sp=.9, tubo=(1, .80, .80)):
    """letrero de tubo: resplandor, tubo de color y alma clara."""
    f, a = F.pl(da); f.k.z = F.z0 + z; X, Y = F.p(x, h, da); e = a / E_; k = f.k; texto(k, t, X, Y, alto * e, w * e, tubo, sp=sp, vert=vert, borde=(c, ch, w * 1.1 * e) if ch else None); return X, Y
def frente2(C):
    F = Frente(C, VA, X2, X3, AF, 1, -700); F.amb = (.215, .21, .275); C.casas['B2'] = F; L = F.L; col = lambda x, h: ilum(LADR, X2 + x / E_, h, AF, FRE, F.amb); Xc = [54, 150, 247, 343]; luz = {(1, 0), (2, 1), (0, 2), (3, 1), (3, 2)}; w = 47
    pu = [(172, 216, 0, 112)]; ti = [(22, 146, 26, 112)]; V = [(x - w / 2, x + w / 2, a, b) for x in Xc for a, b in PISOS2]
    fachada(F, col, 174, 545, V, evita=[(x - w / 2 - 8, x + w / 2 + 8, a - 15, b + 16) for x in Xc for a, b in PISOS2]); fachada(F, lambda x, h: mul(col(x, h), .80), 0, 146, pu + ti, sem=9, sueltos=.12)
    for i, x in enumerate(Xc):
        for j, (a, b) in enumerate(PISOS2): ventana(F, x, a, b, w, col, (i, j) in luz, 40 + 7 * i + j, ac=(i, j) in {(0, 1), (3, 0), (2, 2)})
    p = lambda x, h, k: mul(ilum(PIED, X2 + x / E_, h, AF, FRE, F.amb), k)
    for i in range(18): h = 178 + 20.3 * i; q = 17 if i % 2 else 25; F.r(0, q, h, h + 18.4, p(8, h, .82 if i % 3 else .95), 0, 3); F.r(L - q, L, h, h + 18.4, p(L - 8, h, .82 if i % 3 else .95), 0, 3)
    remate(F, HB2, 30, col)
    # cornisa sobre la planta baja
    for i in range(5): x0, x1 = L * i / 5, L * (i + 1) / 5; F.r(x0, x1, 146, 174, p((x0 + x1) / 2, 160, .55), 0, 5); F.r(x0, x1, 158, 172, p((x0 + x1) / 2, 165, .88), .01, 14); F.r(x0, x1, 170, 176, p((x0 + x1) / 2, 172, 1.3), .01, 15)
    F.r(0, L, 156, 159, (.02, .018, .024), .01, 15); F.velar(0, L, 118, 146, (.01, .01, .014), .5, 0, 4, 'arriba')
    local2(F, col, p)
def local2(F, col, p):
    """planta baja de la esquina: un cafe abierto con su toldo, la puerta del edificio con su farolito, y la pared del callejon con respiradero, tubo y el grafiti."""
    W, d = F.W, -.02; x0, x1, h0, h1 = 22, 146, 26, 112; r = random.Random(3)
    # interior: fondo iluminado a .66, repisas y gente a .67
    e = -.03; F.r(x0 - 30, x1 + 30, h0 - 6, h1 + 8, (.62, .40, .20), e, 0); [F.r(x0 - 30 + 23 * i, x0 - 30 + 23 * i + 20, 74, 104, mul((.78, .54, .30), r.uniform(.7, 1.12)), e, 1) for i in range(8)]; [F.r(x0 - 30, x1 + 30, h, h + 2, (.27, .15, .08), e, 2) for h in (72, 88)]
    [F.r(x0 - 26 + 9.3 * i, x0 - 26 + 9.3 * i + r.uniform(3, 6), h + 2, h + r.uniform(8, 13), mul(r.choice(((.75, .30, .16), (.86, .70, .42), (.30, .34, .22), (.40, .22, .14))), r.uniform(.7, 1.1)), e, 3, hd=True if i % 2 else None) for h in (74, 90) for i in range(18)]
    F.r(x0 - 30, x1 + 30, h0 - 6, 50, (.33, .18, .10), d, 0); F.r(x0 - 30, x1 + 30, 48, 52, (.92, .66, .38), d, 1); [F.brillo(x, 104, 26, 20, (1, .86, .56), .55, d, 2) for x in (44, 86, 128)]; [F.disco(x, 107, 4.5, (1, .95, .78), d, 3) for x in (44, 86, 128)]
    for x, c in ((60, (.13, .10, .10)), (104, (.16, .09, .08))): F.disco(x, 70, 7, mul(c, 1.2), d, 3, rh=8); F.disco(x, 53, 13, c, d, 3, rh=13)
    F.r(x0 - 14, x0, h0 - 6, h1 + 6, (.12, .075, .05), -.01, 0); F.r(x1, x1 + 14, h0 - 6, h1 + 6, (.12, .075, .05), -.01, 0); [F.r(x - 1.7, x + 1.7, h0, h1, (.055, .045, .045), -.01, 2) for x in (x0 + 2, 63, 105, x1 - 2)]; F.r(x0, x1, 92, 94.6, (.055, .045, .045), -.01, 2); F.r(x0, x1, h1 - 4, h1 + 4, (.03, .025, .03), -.01, 3)
    F.velar(x0, x1, h0, 66, (1, .80, .52), .22, -.01, 1); F.cuad((30, h1), (47, h1), (33, h0), (16 + 6, h0), (.95, .86, .70), -.01, 1, ch=F.C.ve(.12)); [F.r(x0 - 6, x1 + 6, h0 - 8 - 9 * i, h0 - 9 * i, mul((.115, .165, .135), k), 0, 4 + i) for i, k in ((0, 1.25), (1, .8), (2, .62))]; F.r(x0 - 8, x1 + 8, h0 - 1.5, h0 + 1.5, (.26, .33, .27), 0, 7)
    F.r(x0 - 7, x0, h0, h1 + 4, (.085, .125, .105), 0, 4); F.r(x1, x1 + 7, h0, h1 + 4, (.085, .125, .105), 0, 4)
    F.r(x0 - 7, x1 + 7, h1, h1 + 32, (.050, .072, .062), 0, 5); F.r(x0 - 7, x1 + 7, h1 + 30, h1 + 33, (.17, .22, .18), 0, 6); toldo(F, x0 - 9, x1 + 9, h1 + 9, h1 - 16, (.42, .085, .085), 4, 9, 30, (.60, .52, .44), .95)
    # puerta
    a, b = 172, 216; F.r(a - 12, b + 12, 0, 118, mul(col(190, 60), .55), -.01, 0); F.r(a, b, 0, 112, (.055, .045, .048), -.01, 1); F.r(a + 4, b - 4, 4, 92, (.115, .060, .050), -.01, 2); F.r(a + 9, b - 9, 46, 86, (.60, .42, .22), -.01, 3); F.r(a + 9, b - 9, 46, 60, (.42, .27, .14), -.01, 4); F.r(a + 9, b - 9, 12, 38, (.085, .044, .038), -.01, 3); F.r(a + 4, b - 4, 96, 109, (.72, .52, .28), -.01, 3); F.disco(b - 11, 42, 1.8, (.80, .62, .34), -.01, 5)
    F.r(a - 6, b + 6, 112, 121, p(194, 116, .95), 0, 5); F.r(a - 6, b + 6, 119, 121, p(194, 120, 1.5), 0, 6); F.caja(a - 7, b + 7, 0, 7, p(194, 4, .62), p(194, 4, .4), None, .01, 10, p(194, 4, .95)); F.caja(a - 3, b + 3, 0, 3.4, p(194, 2, .50), p(194, 4, .3), None, .02, 20, p(194, 4, .8))
    F.caja(228, 236, 88, 104, (1., .90, .64), (.10, .08, .07), (.05, .04, .04), .01, 12); F.r(226, 238, 103, 107, (.07, .06, .065), .01, 17); F.brillo(232, 92, 54, 62, (1, .60, .26), .5, 0, 8)
    # pared del callejon
    F.r(262, 304, 96, 126, (.030, .027, .032), 0, 4); [F.r(264, 302, 98.5 + 4.6 * i, 100.6 + 4.6 * i, mul(col(283, 110), 1.15), 0, 5) for i in range(6)]; F.r(260, 306, 125, 128, mul(col(283, 110), 1.6), 0, 5)
    F.caja(372, 379, 0, 545, mul(col(376, 200), .62), mul(col(376, 200), .35), None, .01, 24); [F.r(369, 382, h, h + 6, mul(col(376, h), .95), .01, 29) for h in (60, 150, 292, 414, 520)]
    grafiti(F, 'MIZ', 262, 36, 38)
    F.r(238, F.L, 0, 13, mul(col(300, 6), .42), 0, 4); F.velar(238, F.L, 0, 46, (.012, .012, .016), .6, 0, 5)
TAG = dict(N=[[(0, 0), (.30, .03), (.34, 1.), (.04, 1.05)], [(.04, 1.05), (.40, 1.), (1., .04), (.64, 0)], [(.66, 0), (.96, .04), (1.02, 1.08), (.72, 1.02)]],
           E=[[(0, 0), (.32, 0), (.34, 1.), (.02, 1.04)], [(.02, 1.04), (.05, .75), (.84, .81), (.90, 1.12)], [(.10, .39), (.10, .65), (.72, .67), (.68, .43)], [(0, 0), (.02, .28), (.90, .22), (.84, -.07)]],
           O=[[(.28, 1.05), (.72, 1.08), (.62, .74), (.36, .72)], [(.72, 1.08), (1.02, .72), (.70, .60), (.60, .76)], [(1.02, .74), (1., .28), (.69, .40), (.70, .62)], [(1., .30), (.70, -.02), (.58, .27), (.70, .42)], [(.72, -.02), (.28, 0), (.37, .28), (.62, .26)], [(.30, 0), (0, .30), (.31, .42), (.40, .27)], [(0, .28), (.01, .74), (.31, .62), (.31, .40)], [(.01, .72), (.30, 1.05), (.40, .74), (.31, .60)]],
           M=[[(0, 0), (.28, 0), (.34, 1.), (.04, 1.06)], [(.04, 1.06), (.38, 1.03), (.74, .44), (.56, .20)], [(.56, .20), (.74, .46), (1.24, 1.08), (.92, 1.10)], [(.94, 0), (1.24, -.05), (1.26, 1.08), (.96, 1.02)]],
           I=[[(0, 0), (.32, -.03), (.36, 1.04), (.04, 1.07)]], Z=[[(0, 1.05), (.02, .76), (.92, .80), (.98, 1.10)], [(.56, .84), (.94, .84), (.42, .20), (.04, .20)], [(0, -.02), (.02, .28), (.98, .24), (1.02, -.07)]])
AVANCE = dict(I=.50, M=1.40)
def grafiti(F, t, x, h, alto, c=(.50, .10, .12), da=0., gira=7, z=8):
    """firma de aerosol con letras gordas de planchas: sombra corrida, contorno negro, orilla clara, relleno en dos tonos, brillos y escurridos."""
    f, a = F.pl(da); r = random.Random(4); g = math.radians(gira); ca, sa = math.cos(g), math.sin(g); X = 0.; L = []
    for l in t:
        k = r.uniform(.95, 1.06); b = r.uniform(-.05, .05); L.append([[(X + u * alto * .86, (v * k + b) * alto) for u, v in q] for q in TAG[l]]); X += alto * AVANCE.get(l, 1.12) * .92
    gi = lambda u, v: (x + u * ca - v * sa, h + u * sa + v * ca)
    def hincha(q, d):
        """la plancha con d pixeles mas por cada lado."""
        n = len(q); s = 1 if sum(q[i][0] * q[(i + 1) % n][1] - q[(i + 1) % n][0] * q[i][1] for i in range(n)) > 0 else -1; R = []
        for i in range(n):
            (ax, ay), (bx, by), (cx, cy) = q[i - 1], q[i], q[(i + 1) % n]; l0, l1 = math.hypot(bx - ax, by - ay) or 1, math.hypot(cx - bx, cy - by) or 1; n0, n1 = (s * (by - ay) / l0, -s * (bx - ax) / l0), (s * (cy - by) / l1, -s * (cx - bx) / l1); m = 1 + n0[0] * n1[0] + n0[1] * n1[1]; e = d / max(.55, m); R.append((bx + (n0[0] + n1[0]) * e, by + (n0[1] + n1[1]) * e))
        return R
    def capa(d, c, dz, v=1., dx=0., dy=0., hd=None):
        la = f.k.sub(ch=F.C.ve(v) if v < 1 else None, hd=hd); la.z = F.z0 + z + F.hondo(da) + dz
        for q in L:
            for p in q: la.quad(*[f.p(*F_(u + dx, w + dy)) for u, w in hincha(p, d)], c, step=0)
    F_ = lambda u, w: (F.W.q(F.X0 + gi(u, w)[0] / E_, a), F.W.y(gi(u, w)[1], a))
    capa(alto * .085, (.016, .013, .018), 0, .76, alto * .10, -alto * .10); capa(alto * .115, mix(c, (1, .96, .92), .46), 1, .58, hd=True); capa(alto * .070, (.030, .024, .032), 2); capa(-alto * .005, c, 3)
    for q in L:
        for p in q[:2]: A, B, D, E = p; m = lambda P, Q, u: (P[0] + (Q[0] - P[0]) * u, P[1] + (Q[1] - P[1]) * u); f.k.z = F.z0 + z + F.hondo(da) + 4; f.k.sub(hd=True).quad(*[f.p(*F_(*w)) for w in (m(E, A, .06), m(E, A, .34), m(m(D, B, .34), m(E, A, .34), .66), m(m(D, B, .06), m(E, A, .06), .66))], mix(c, (1, 1, 1), .34), step=0)
        u, w = min((v for p in q for v in p), key=lambda k: k[1]); s = r.uniform(.22, .42) * alto; f.k.z = F.z0 + z + F.hondo(da) + 2; f.k.sub(hd=True).line(*f.p(*F_(u + alto * .10, w)), *f.p(*F_(u + alto * .10, w - s)), 1.5 * a / E_, mul(c, .75), step=0)
def muro_lado(C, W, X, a0, a1, mira, z0, H, vanos, pisos, luces, amb, sem, corn=30, alto=30, cantera=(), aires=(), zoc=(0, 0), sal=17, nieb=.30, alb=None, zona=None):
    """muro de lado completo: ladrillo, ventanas, aparatos de aire, cantera en la esquina y cornisa. Devuelve (muro, color de ladrillo, piedra, fierro)."""
    M = Lado(C, W, X, a0, a1, mira, 1, z0, zona=zona, vuelo=150); n = IZQ_ if mira < 0 else DER_; r = random.Random(sem); up = X + mira * 14
    muro = lambda h, a, n=n: ilum(alb or LADR, X, h, a, n, amb, nieb); pied = lambda h, a: ilum(PIED, X, h, a, n, amb, nieb); fier = lambda h, a: suma(ilum(FIER, up, h, a, n, tuple(v * .95 for v in amb), nieb), (.004, .004, .006))
    for t in M:
        v = next((j for j, (a, b) in enumerate(vanos) if b - .004 < t.a < a - .004), None); hu = pisos if v is not None else ()
        for h0, h1, c in tramos(zoc[1], H - alto * .8, lambda h: muro(h, t.a)): t.banda(h0, h1, c, 0)
        ladrillos(t, zoc[1] + 10, H - 45, muro, t.r, 8 if v is None else 5, evita=[(a - 12, b + 10) for a, b in hu])
        for j, (h0, h1) in enumerate(hu): ventana_lado(t, h0, h1, abs(t.a - vanos[v][1]) < .004, cristal(random.Random(sem + 97 * v + j), (v, j) in luces), muro, pied, (v, j) in luces)
        if t.i < 1 and cantera: [t.banda(h, h + 15, mul(pied(h, t.a), .80 if i % 2 else .95), 1, u1=.9 if i % 2 else 1.6) for i, h in enumerate(range(cantera[0], cantera[1], 20))]
        cornisa(t, H, alto, sal, lambda h, a: mul(pied(h, a), .62))
    for v, j in aires:                                                         # aparatos que cuelgan de las ventanas
        a_, b_ = vanos[v]; h0 = pisos[j][0]; T_ = [t for t in M if b_ - .004 < t.a < a_ - .004]
        for t in T_:
            c = suma(mul(muro(h0, t.a), .5), (.13, .13, .145)); u1 = 1. if t is T_[-1] else None; t.repisa(h0, 0, 22, mul(c, .25), 6, u1=u1); t.banda(h0, h0 + 27, c, 7, sal=22, u1=u1); t.banda(h0 + 25, h0 + 27, mul(c, 1.5), 8, sal=22, u1=u1); [t.banda(h0 + 5 + 5 * i, h0 + 7 + 5 * i, mul(c, .5), 8, sal=22, u1=u1, hd=True) for i in range(4)]
            if t is T_[0]: t.cara(h0, h0 + 27, 0, 22, mul(c, 1.12), 6)
    return M, muro, pied, fier
def callejon_izq(C):
    """el mismo edificio de la esquina, por el callejon: ventanas con aparatos de aire, farolito sobre la puerta de servicio y tubos."""
    V = ((.66, .64), (.61, .59), (.56, .54), (.52, .51)); amb = (.265, .262, .335); M, muro, pied, fier = muro_lado(C, VA, X3, .69, .48, 1, -950, HB2, V, PISOS2, {(0, 2), (2, 1), (1, 0), (3, 2)}, amb, 77, cantera=(178, 520), aires=((0, 1), (2, 0), (1, 2)), zoc=(0, 0)); C.casas['W3'] = M
    for t in M:
        q = t.a; t.banda(0, 16, mul(muro(8, q), .42), 1); t.banda(146, 172, mul(pied(160, q), .62), 2, sal=5); t.banda(169, 173, mul(pied(170, q), 1.05), 3, sal=5); t.banda(140, 146, (.02, .018, .024), 2)
        if .615 <= q < .645: t.banda(0, 104, (.055, .06, .075), 3); t.banda(4, 98, mul(ilum((.30, .36, .42), X3, 50, q, DER_, amb), .9), 4, u0=.12); t.banda(104, 112, mul(pied(108, q), .9), 3)
        if abs(q - .60) < .004 or abs(q - .54) < .004: t.banda(16, 545, mul(muro(200, q), .50), 4, u0=.25, u1=.72, sal=4); t.banda(16, 545, mul(muro(200, q), .95), 5, u0=.25, u1=.38, sal=4); [t.banda(h, h + 6, mul(muro(h, q), .9), 6, u0=.12, u1=.85, sal=4) for h in (120, 280, 420)]
        if abs(q - .62) < .004: t.cara(118, 130, 0, 26, (.08, .07, .07), 7, u=.5); t.cara(112, 120, 12, 26, (1, .90, .62), 8, u=.5)
# ---------------------------------------------------------------- edificio de la cochera
LAD2 = (.43, .325, .315)                                                       # ladrillo mas viejo y oscuro
PISOS3 = ((292, 398), (456, 562))
def arco(F, x, w, h1, sube, col, p):
    """arco rebajado sobre una ventana: tapa las esquinas del hueco con ladrillo y pone la vuelta de piedras."""
    n = 6; P = [(x - w / 2 + w * i / n, h1 - sube * (2 * i / n - 1) ** 2) for i in range(n + 1)]
    for (a, ha), (b, hb) in zip(P, P[1:]):
        c = col((a + b) / 2, h1 + 4); lo = min(ha, hb); F.r(a, b, max(ha, hb), h1 + 1.5, c, 0, 2) if h1 - max(ha, hb) > .4 else None; F.cuad((a, ha), (b, hb), (b, max(ha, hb)), (a, max(ha, hb)), c, 0, 2)
        F.cuad((a, ha), (b, hb), (b + (b - x) * .16, hb + 13), (a + (a - x) * .16, ha + 13), mul(p(x, h1, .72 if (a + b) / 2 < x else .80), 1), 0, 4)
    [F.linea([(a, ha), (a + (a - x) * .16, ha + 13)], 1.1, mul(p(x, h1, .40), 1), 0, 6) for a, ha in P[1:-1]]; F.linea([(a + (a - x) * .16, ha + 13) for a, ha in P], 1.4, p(x, h1, 1.25), 0, 7)
def escape_frente(F, x0, x1, H, da=.02, alto=42, baja=None, z=40):
    """escalera de emergencia en el frente: pisos de rejilla vistos por debajo, barandales a un metro del muro y tramos entre piso y piso."""
    W = F.W; c = lambda x, h, k=1.: mul(suma(ilum(FIER, F.X0 + x / E_, h, F.a + da, FRE, F.amb), (.012, .012, .016)), k); n = int(round(da * 100))
    for h in H:
        for i in range(n + 1):
            e = i * .01; d = (h - W.hc) * .0112 / F.a
            if i < n: F.r(x0, x1, h - 1, h + d, c((x0 + x1) / 2, h, .40), e, z + 6 * i); [F.r(x0 + (x1 - x0) * j / 13, x0 + (x1 - x0) * j / 13 + 2.4, h - 1, h + d, c((x0 + x1) / 2, h, 1.05), e, z + 6 * i + 1, hd=j % 2 == 1 or None) for j in range(14)]
            for x in (x0, x1): F.r(x - 1.1, x + 1.1, h, h + alto, c(x, h, .85), e, z + 6 * i + 2); F.r(x - 1.6, x + 1.6, h - 3, h + 1, c(x, h), e, z + 6 * i + 2)
        F.velar(x0 - 4, x1 + 4, h - 52, h - 1, (.008, .008, .012), .62, 0, 9, 'arriba')
        zz = z + 6 * n + 4; k = max(2, int((x1 - x0) / 15)); F.r(x0 - 1.5, x1 + 1.5, h - 4, h + 1.5, c((x0 + x1) / 2, h, 1.15), da, zz); F.r(x0 - 1.5, x1 + 1.5, h + .4, h + 1.6, c((x0 + x1) / 2, h, 2.1), da, zz + 1)
        F.r(x0 - 1.5, x1 + 1.5, h + alto - 2.6, h + alto, c((x0 + x1) / 2, h, 1.3), da, zz + 1); F.r(x0 - 1.5, x1 + 1.5, h + alto - .9, h + alto, c((x0 + x1) / 2, h, 2.3), da, zz + 2); F.r(x0, x1, h + alto * .52, h + alto * .52 + 1.7, c((x0 + x1) / 2, h, 1.1), da, zz + 1); [F.r(x0 + (x1 - x0) * i / k - .75, x0 + (x1 - x0) * i / k + .75, h, h + alto - 1, c(x0 + (x1 - x0) * i / k, h, 1.05), da, zz, hd=True if i % 2 else None) for i in range(k + 1)]
    for i, (h0, h1) in enumerate(zip(H, H[1:])):                               # tramo inclinado, a medio camino entre el muro y el barandal
        a, b = (x0 + 22, x1 - 26) if i % 2 == 0 else (x1 - 22, x0 + 26); m = 11
        for e, k, q in ((da - .01, .75, 0), (da, 1.2, 7)): F.linea([(a, h0 + 2), (b, h1 + 2)], 4.6, c((a + b) / 2, h0, k), e, z + 6 * n + 2 + q); F.linea([(a, h0 + 34), (b, h1 + 34)], 1.8, c((a + b) / 2, h0, k), e, z + 6 * n + 2 + q)
        for j in range(1, m): u = j / m; x = a + (b - a) * u; h = h0 + (h1 - h0) * u + 2; F.r(x - 7, x + 7, h - 1, h + 1.6, c(x, h, 1.3), da - .01, z + 6 * n + 3)
    if baja: x = x0 + 30; [F.r(x + v - 1.2, x + v + 1.2, baja, H[0], c(x, 200, 1.1), da, z + 9) for v in (0, 15)]; [F.r(x, x + 15, h, h + 1.8, c(x, h, 1.2), da, z + 9) for h in range(int(baja) + 6, int(H[0]), 12)]
def cochera(C):
    W = VA; amb = (.225, .22, .29)
    # lado que da al callejon
    V = ((.67, .65), (.62, .60), (.57, .55), (.53, .52)); M, muro, pied, fier = muro_lado(C, W, X4, .69, .51, -1, -950, HB3, V, PISOS3, {(1, 0), (2, 1), (0, 1)}, amb, 131, corn=30, zoc=(0, 0), alb=LAD2, aires=((3, 0), (0, 0))); C.casas['W4'] = M
    for t in M:
        q = t.a; t.banda(0, 18, mul(muro(8, q), .42), 1); t.banda(252, 274, mul(pied(262, q), .62), 2, sal=6); t.banda(270, 275, mul(pied(272, q), 1.1), 3, sal=6); t.banda(246, 252, (.018, .017, .022), 2)
        if .635 <= q < .665: t.banda(110, 190, (.030, .032, .042), 3); t.banda(114, 186, (.085, .105, .135), 4, u0=.12); t.banda(148, 151, (.05, .05, .06), 5); [t.banda(112, 190, (.115, .11, .125), 6, u0=u, u1=u + .10, sal=3) for u in (.3, .75)]; t.banda(104, 110, pied(107, q), 5, sal=4); t.banda(190, 200, mul(pied(195, q), .8), 4, sal=2)
        if .565 <= q < .595: t.banda(0, 118, (.05, .05, .06), 3); t.banda(3, 112, mul(ilum((.42, .30, .26), X4, 50, q, IZQ_, amb), .9), 4, u0=.1); t.banda(118, 128, mul(pied(122, q), .9), 3, sal=3)
        if abs(q - .68) < .004: t.banda(18, 600, mul(muro(300, q), .52), 4, u0=.2, u1=.75, sal=5); t.banda(18, 600, mul(muro(300, q), 1.05), 5, u0=.2, u1=.34, sal=5); [t.banda(h, h + 7, mul(muro(h, q), .95), 6, u0=.05, u1=.9, sal=5) for h in (150, 320, 500)]
    for h in (440, 276): balcon(M, h, .64, .54, 34, fier, alto=44)
    escalera(M, 276, 440, .62, .56, 8, 24, fier)
    # frente
    F = Frente(C, W, X4, X5, AF, 1, -700, sal=.04); F.amb = (.19, .185, .245); C.casas['B3'] = F; L = F.L; col = lambda x, h: ilum(LAD2, X4 + x / E_, h, AF, FRE, F.amb); p = lambda x, h, k: mul(ilum(PIED, X4 + x / E_, h, AF, FRE, F.amb), k); w = 62; Xc = [60 + 112 * i for i in range(5)]; luz = {(0, 0), (3, 0), (4, 1), (1, 1)}
    V = [(x - w / 2, x + w / 2, a, b) for x in Xc for a, b in PISOS3]; SU = [(150, 336, 0, 206), (462, 556, 26, 128)]
    fachada(F, col, 274, HB3, V, sem=21, evita=[(x - w / 2 - 12, x + w / 2 + 12, a - 16, b + 18) for x in Xc for a, b in PISOS3], hil=10.4, tol=.022); fachada(F, lambda x, h: mul(col(x, h), .86), 0, 250, SU, sem=22, hil=10.4, tol=.022, evita=((24, 130, 20, 232),))
    for i, x in enumerate(Xc):
        for j, (a, b) in enumerate(PISOS3): ventana(F, x, a, b, w, col, (i, j) in luz, 140 + 11 * i + j, dint=False, ac=(i, j) == (0, 1)); arco(F, x, w, b, 14, col, p); [F.r(x + v - .9, x + v + .9, a + 2, b - 3, (.07, .062, .068) if (i, j) not in luz else (.20, .125, .075), -.01, 6) for v in (-w / 6, w / 6)]
    for i in range(5): x0, x1 = L * i / 5, L * (i + 1) / 5; F.r(x0, x1, 250, 274, p((x0 + x1) / 2, 262, .52), 0, 5); F.r(x0, x1, 260, 272, p((x0 + x1) / 2, 266, .85), .01, 14); F.r(x0, x1, 270, 276, p((x0 + x1) / 2, 272, 1.3), .01, 15)
    F.r(0, L, 257, 260, (.018, .017, .022), .01, 15); F.velar(0, L, 216, 250, (.008, .008, .012), .58, 0, 4, 'arriba'); [F.r(0, 15 + 9 * (i % 2), 278 + 21 * i, 297 + 21 * i, p(8, 280 + 21 * i, .85), 0, 3) for i in range(17)]; [F.r(L - 15 - 9 * (i % 2), L, 278 + 21 * i, 297 + 21 * i, p(L - 8, 280 + 21 * i, .85), 0, 3) for i in range(17)]
    escape_frente(F, 232, 446, (280, 444), baja=228)
    # planta baja: aire industrial, cortina de la cochera, puerta y la tienda de la esquina
    x0, x1, h0, h1 = 22, 104, 172, 232; c = suma(p(76, 200, .55), (.10, .10, .115)); F.caja(x0, x1, h0, h1, c, mul(c, .48), mul(c, .22), .02, 12); z = 20; F.r(x0, x1, h1 - 2.5, h1, mul(c, 1.6), .02, z); F.disco(53, 202, 25, (.022, .022, .028), .02, z); C.vent15 = (F, 53, 202, 22, c); [F.r(82, 100, 180 + 7 * i, 183 + 7 * i, mul(c, .5), .02, z) for i in range(7)]; [F.r(x, x + 4, h0 - 9, h0, mul(c, .6), .01, 14) for x in (30, 92)]
    [F.disco(53, 202, r, mul(c, k), .02, z + 6 + i) for i, (r, k) in enumerate(((3.6, 1.2),))]; F.velar(x0, x1, 128, 172, (.01, .01, .014), .5, 0, 5, 'arriba'); F.linea([(104, 184), (109, 184), (109, 150)], 3, mul(c, .5), 0, 6); grafiti(F, 'NEO', 10, 50, 31, (.40, .43, .46), gira=4)
    a, b, t = 150, 336, 206; r = random.Random(8); F.r(a - 12, b + 12, 0, t + 6, mul(col(240, 60), .6), -.01, 0); cc = lambda h: ilum((.46, .42, .40), X4 + 243 / E_, h, AF, FRE, F.amb); [F.r(a - 2, b + 2, h0, h1, c, -.01, 1) for h0, h1, c in tramos(0, t, cc, .02)]; [F.r(a - 2, b + 2, 4 + 8.6 * i, 4 + 8.6 * i + 2.2, mul(cc(8.6 * i), .55), -.01, 2) for i in range(23)]; [F.r(a - 2, b + 2, 6.2 + 8.6 * i, 6.2 + 8.6 * i + 1.3, mul(cc(8.6 * i), 1.45), -.01, 2, hd=True) for i in range(23)]
    F.r(a, b, t - 9, t + 2, (.014, .013, .017), -.01, 4); F.r(a - 7, a, 0, t + 5, p(a, 100, .55), 0, 4); F.r(b, b + 7, 0, t + 5, p(b, 100, .55), 0, 4); F.caja(a - 7, b + 7, t, t + 22, p(243, t + 10, .62), p(243, t, .35), (.02, .02, .026), .01, 10); F.r(a - 7, b + 7, t + 20, t + 22, p(243, t + 20, 1.2), .01, 15); F.r(a, b, 0, 6, (.05, .045, .05), -.01, 4)
    grafiti(F, 'ZONE', 166, 62, 41, (.13, .33, .36), -.01, 3, 5); [F.r(152, 334, 4 + 8.6 * i, 4 + 8.6 * i + 1.7, (.020, .020, .026), -.01, 13, ch=C.ve(.42)) for i in range(6, 13)]; garabato(F, 262, 132, 58, 26, -.01, 5)      # mural viejo: las duelas de la cortina se le marcan encima
    a, b = 366, 420; F.r(a - 12, b + 12, 0, 134, mul(col(390, 60), .55), -.01, 0) if False else None; F.r(a - 5, b + 5, 0, 136, p(393, 70, .60), 0, 4); F.r(a, b, 0, 130, (.040, .042, .052), 0, 5); F.r(a + 4, b - 4, 3, 126, (.080, .095, .115), 0, 6); F.r(a + 4, b - 4, 60, 64, (.05, .055, .068), 0, 7); F.disco(b - 11, 56, 2, (.55, .52, .48), 0, 7); F.caja(a - 7, b + 7, 136, 142, p(393, 140, .8), p(393, 140, .4), (.02, .02, .026), .02, 12); F.caja(a - 8, b + 8, 0, 6, p(393, 4, .6), p(393, 4, .4), None, .01, 10, p(393, 4, .9))
    tienda3(F, col, p)
    F.r(0, 150, 0, 14, mul(col(80, 6), .42), 0, 4); F.r(343, 361, 0, 14, mul(col(350, 6), .42), 0, 4); F.velar(0, 145, 0, 50, (.010, .010, .014), .6, 0, 5); F.caja(113, 120, 0, HB3, mul(col(116, 200), .60), mul(col(116, 200), .35), None, .01, 24); [F.r(110, 123, h, h + 7, mul(col(116, h), .95), .01, 29) for h in (70, 180, 300, 430, 560)]
def garabato(F, x, h, w, alto, da, z):
    """firmas viejas en la cortina, casi borradas."""
    r = random.Random(12)
    for c, v, q in (((.10, .12, .15), .5, 6.), ((.55, .16, .15), .42, 4.4), ((.62, .60, .56), .36, 2.6)):
        P = [(x + w * (i / 8 + r.uniform(-.05, .05)), h + alto * (.5 + (.42 if i % 2 else -.42) * r.uniform(.5, 1))) for i in range(9)]; f, a = F.pl(da); la = f.k.sub(ch=F.C.ve(v)); la.z = F.z0 + z + F.hondo(da); [la.line(*F.p(*A, da), *F.p(*B, da), q * a / E_, c) for A, B in zip(P, P[1:])]; z += 1
def tienda3(F, col, p):
    """tienda de la esquina, con el interior a mas profundidad y toldo rojo."""
    x0, x1, h0, h1 = 462, 556, 26, 128; r = random.Random(14); e, d = -.03, -.02
    F.r(x0 - 30, x1 + 30, h0 - 6, h1 + 8, (.70, .50, .28), e, 0); [F.r(x0 - 28, x1 + 28, h, h + 2.4, (.34, .21, .11), e, 1) for h in (46, 68, 90)]; [F.r(x0 - 28 + 8.6 * i, x0 - 28 + 8.6 * i + r.uniform(4, 7), h, h + r.uniform(9, 16), mul(r.choice(((.72, .20, .14), (.82, .66, .30), (.24, .34, .42), (.32, .44, .22), (.86, .82, .74))), r.uniform(.7, 1.05)), e, 2, hd=True if i % 3 == 1 else None) for h in (48.4, 70.4, 92.4) for i in range(17)]
    [F.r(x - 14, x + 14, 110, 114, (1, .97, .86), d, 3) for x in (482, 536)]; [F.brillo(x, 106, 34, 18, (1, .90, .66), .5, d, 2) for x in (482, 536)]; F.r(x0 - 24, x1 + 24, h0 - 6, 44, (.26, .15, .09), d, 0); F.r(x0 - 24, x1 + 24, 42, 46, (.72, .52, .30), d, 1)
    # el tendero, detras del mostrador: hombros, brazos, mandil, cuello, cara y pelo
    F.disco(522, 59, 12.5, (.17, .15, .19), e, 4, rh=9); F.r(509.5, 534.5, 40, 59, (.17, .15, .19), e, 4); F.r(515, 529, 40, 60, (.42, .11, .10), e, 5); [F.r(x - .8, x + .8, 60, 67, (.42, .11, .10), e, 5) for x in (516.5, 527.5)]; F.r(519.4, 524.6, 65, 72, (.40, .25, .18), e, 5); F.disco(522, 76, 5.6, (.56, .37, .27), e, 6, rh=6.8); F.disco(522, 80.4, 6.3, (.10, .07, .06), e, 7, rh=4.2)
    F.r(x0 - 14, x0, h0 - 6, h1 + 6, (.10, .065, .05), -.01, 0); F.r(x1, x1 + 14, h0 - 6, h1 + 6, (.10, .065, .05), -.01, 0); [F.r(x - 1.7, x + 1.7, h0, h1, (.05, .045, .05), -.01, 2) for x in (x0 + 2, 509, x1 - 2)]; F.r(x0, x1, h1 - 4, h1 + 4, (.03, .025, .03), -.01, 3); F.velar(x0, x1, h0, 60, (1, .82, .55), .2, -.01, 1); F.cuad((470, h1), (488, h1), (474, h0), (x0, h0 + 8), (.95, .88, .74), -.01, 1, ch=F.C.ve(.12))
    [F.r(x0 - 7, x1 + 7, h0 - 8 - 9 * i, h0 - 9 * i, mul((.17, .075, .065), k), 0, 4 + i) for i, k in ((0, 1.25), (1, .8), (2, .62))]; F.r(x0 - 8, x1 + 8, h0 - 1.5, h0 + 1.5, (.36, .18, .15), 0, 7); F.r(x0 - 7, x0, h0, h1 + 4, (.13, .06, .055), 0, 4); F.r(x1, x1 + 7, h0, h1 + 4, (.13, .06, .055), 0, 4); F.r(x0 - 7, x1 + 7, h1, h1 + 34, (.07, .035, .035), 0, 5); F.r(x0 - 7, x1 + 7, h1 + 32, h1 + 35, (.22, .11, .10), 0, 6); toldo(F, x0 - 9, x1 + 10, h1 + 8, h1 - 18, (.46, .075, .075), 4, 9, 30, (.62, .55, .48), 1.)
def esquina_plaza(C):
    """el lado de la cochera que da al muelle: la tienda da la vuelta a la esquina, con su toldo, y al fondo el letrero PLAZA."""
    W = VC; X = X5 + 11; amb = (.27, .27, .335); V = ((.67, .65), (.62, .60), (.57, .55)); M, muro, pied, fier = muro_lado(C, W, X, .69, .52, 1, -950, HB3, V, PISOS3, {(0, 1), (1, 0), (2, 0)}, amb, 171, cantera=(278, 600), alb=LAD2, sal=17); C.casas['W5'] = M
    for t in M:
        q = t.a; t.banda(0, 16, mul(muro(8, q), .42), 1); t.banda(250, 273, mul(pied(262, q), .62), 2, sal=6); t.banda(269, 275, mul(pied(272, q), 1.1), 3, sal=6); t.banda(244, 250, (.018, .017, .022), 2)
        if .605 <= q < .685:                                                   # la tienda: vidrio con luz, repisas, zoclo rojo, letrero y toldo
            k = .92 + .10 * (t.i % 3); t.banda(26, 128, mul((.86, .62, .35), k), 2); t.banda(104, 128, mul((1., .84, .56), k), 3); t.banda(26, 44, (.30, .17, .10), 3); [t.banda(h, h + 2.4, (.36, .22, .12), 4) for h in (46, 68, 90)]
            [t.banda(h, h + t.r.uniform(8, 15), mul(t.r.choice(((.70, .20, .14), (.80, .64, .30), (.24, .34, .42), (.32, .44, .22))), .9), 4, u0=u, u1=u + .3, hd=True) for h in (48.4, 70.4) for u in (.1, .55)]
            if t.i % 3 == 0: t.banda(26, 128, (.05, .045, .05), 5, u0=.0, u1=.14)
            [t.banda(26 - 9 * i - 8, 26 - 9 * i, mul((.17, .075, .065), g), 3 + i) for i, g in ((0, 1.25), (1, .8), (2, .62))]; t.banda(128, 162, (.075, .036, .036), 3); t.banda(160, 163, (.24, .12, .11), 4)
            c = (.60, .53, .46) if t.i % 2 else (.46, .075, .075); t.pon(((t.q(0, 0), t.y(138, 0)), (t.q(0, 30), t.y(112, 0)), (t.q(t.e, 0), t.y(138, t.e))), mul(c, .92), 10); t.banda(102, 113, mul(c, .58), 11, sal=30); t.banda(111, 113, mul(c, 1.1), 12, sal=30)
        elif .575 <= q < .600: t.banda(0, 132, (.05, .045, .05), 3); t.banda(3, 126, (.10, .065, .055), 4, u0=.1); t.banda(64, 118, (.66, .48, .26), 5, u0=.3, u1=.8); t.banda(132, 142, mul(pied(136, q), .9), 4, sal=3)
        elif .535 <= q < .565: t.banda(60, 150, (.030, .032, .042), 3); t.banda(64, 146, (.80, .58, .32) if q > .545 else (.66, .47, .26), 4, u0=.12); t.banda(104, 107, (.10, .07, .05), 5); t.banda(54, 60, pied(57, q), 5, sal=4)
        if abs(q - .60) < .004: t.banda(16, 600, mul(muro(300, q), .52), 4, u0=.2, u1=.75, sal=5); t.banda(16, 600, mul(muro(300, q), 1.05), 5, u0=.2, u1=.34, sal=5)
    g = Foto(hoja(C, 'calle', .69, 1, velo(C, X - (ANCHO - W.V) / (E_ * .69) - 30, FIN)), 1, -700 + 40); P = [g.p(W.q(X, .69) + v * .69, W.y(h, .69)) for v, h in ((0, 138), (30, 112), (30, 102), (0, 102))]; g.k.quad(*P, (.235, .045, .048), step=0); g.k.z += 1; g.k.line(*P[0], *P[1], 1. / E_, (.62, .16, .15), step=0)      # costado del toldo
    for h in (440, 276): balcon(M, h, .62, .54, 34, fier, alto=44)
    escalera(M, 276, 440, .60, .56, 8, 24, fier)
    # letrero de canto. De: desde donde su brillo (62 pixeles) asoma por la esquina, que es antes de que se vea el muro
    De = X - 62 / (E_ * .15); f = Foto(hoja(C, donde(C, .54, *entero(De, M.Vb)), .54, 1, velo(C, De, M.Vb)), 1, -950 + 16 * 12 + 14); q0 = W.q(X, .54); y = lambda h: W.y(h, .54); f.box(q0, y(414), q0 + 14, y(410), (.10, .09, .10)); f.box(q0, y(322), q0 + 14, y(318), (.10, .09, .10)); f.box(q0 + 5, y(424), q0 + 27, y(306), (.030, .012, .018)); f.box(q0 + 6.4, y(421.4), q0 + 25.6, y(308.6), (.95, .20, .28), ch=C.v1); f.box(q0 + 8, y(418.6), q0 + 24, y(311.4), (.075, .018, .028)); f.k.z += 2
    X_, Y_ = f.p(q0 + 16, y(365)); texto(f.k, 'PLAZA', X_, Y_, 7.2 / E_, 1.9 / E_, (1, .66, .68), vert=True, borde=((1, .18, .27), C.v1, 1.2)); f.glow(q0 + 16, y(365), 46, 62, (1, .16, .24), .42)
def cerca15(s): esquina(s); callejon_izq(s); frente2(s); cochera(s); esquina_plaza(s)
