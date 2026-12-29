"""Las tomas de la cinematica que se filman en el plato de la recta de salida (recta.py): un solo decorado para todas, con camara, coches y gente propios en cada una."""
from recta2 import *
from mojado import refleja, rugoso, anillos
from fuerzas import *
from detalle import *
PERIODO = .11
RECTA_R = ('cielo', 'ciudad', 'puente', 'suelo', 'arco', 'muros', 'bucles', 'faroles', 'arboles', 'cafe', 'moderno', 'paneles', 'publico', 'reflejos', 'lluvia', 'vaiven')      # lo que se alcanza a ver detras del juego
def sin_(P, *con):
    """partes sueltas del escenario (coches, gente, primer plano) que no salen en la toma: todas menos las pedidas. La recta entera sale siempre."""
    return tuple(n for n in P.sub_ if n not in con and n != 'recta')
def agua_(P, tope):
    """el piso mojado de la recta: reflejo, textura y gotas."""
    P.extra = [P.parte('recta')]; n = refleja(P, tope); rugoso(P); anillos(P); P.extra = []; print('reflejo:', n, 'piezas')
def plato2(sh):
    """la recta vista al reves, hacia los coches; la camara va casi pegada al asfalto."""
    return escenario(sh, 'P2', .46, lambda P, a, b: (base2(P, a, b), agua_(P, 900)), seed=11)
def plato1(sh):
    """la recta vista hacia adelante; el decorado se construye una vez y sirve para nueve tomas."""
    def hace(P, a, b): base(P, a, b); agua_(P, 1400); [sh.T.toggle(.06, g, False) for g in P.rojo + [P.verde]]
    return escenario(sh, 'P1', 1.2, hace)
def capa1(sh, t0, t1, zl=5):
    """capa por delante del plato, pegada a la pantalla (retrato, cabina, llanta). Devuelve pintor y grupo."""
    la, g = sh.layer(t0, t1, 1.0, zl=zl, ch=sh.L.channel(red(1))); return Tinta(la, -900), g
def luz2(s, k, x, y, rx, ry, c, v, gr): return s.luz(k, x, y, rx, ry, c, v, gr=k.gr + (gr if isinstance(gr, list) else [gr]))
def ralenti(sh, g, t0, t1, a=.4, per=PERIODO): return vibra(sh, g, t0, t1, a, per)
def vapores(P, k, x, y, t0, t1, dx, dy, r0, r1, n=6, sp=.16, op=.30, c=(.30, .22, .27), dur=1.1, gr=None):
    vaho(P.sh, k, x, y, t0, dx, dy, r0, r1, dur, P.rnd, m=n, sp=sp, op=op, c=c, tf=t1, gr=gr, suave=True)
def huella(P, k, x0, x1, y, h=12):
    """sombra bajo el coche."""
    k.poly([(x0, y + h * .3), (x1, y + h * .3), (x1 + h * .8, y - h * .2), (x1 - h, y - h * .8), (x0 + h, y - h * .8), (x0 - h * .8, y - h * .2)], (.008, .006, .010), ch=P.v.ve(.76))
def vetas(P, k, x, y, w, h, c, v=.42, n=5):
    """reflejo de un piloto en lo mojado."""
    s = P.v; s.luz(k, x, y - h * .48, w, h * .62, c, v); s.luz(k, x, y - h * .34, w * .45, h * .46, mix(c, (1, 1, 1), .25), v)
    for i in range(n): u = (i + P.rnd.random() * .8) / n; k.sub(gr=k.gr + [s.rizos[i % 3]]).glow(x + P.rnd.uniform(-.62, .62) * w, y - h * (.14 + .70 * u), max(.6, w * P.rnd.uniform(.12, .24)), h * P.rnd.uniform(.14, .28), mix(c, (1, 1, 1), .3), ch=s.ve(v), step=0)
# ---------------------------------------------------------------- 48.0: el coche de frente
def t_frente(sh):
    """de muy cerca, el faro apagado con gotas de lluvia; la linea de luz se prende por partes, luego el faro, y la camara se aleja hasta ver el coche y la recta."""
    P = plato2(sh); L, T, s = sh.L, sh.T, P.v; t0, t1 = tq(48), tq(48, 12); g = P.parte('frente'); on = tq(48, 4); z = 2.6; c = L.group(); ox, oy, b = -50, 77, -69; rnd = random.Random(14); X = lambda x, y: (x + ox, y + oy)
    fa, pi_ = L.channel(red(.13)), L.channel(red(.9)); dr = [L.channel(red(.12)) for _ in range(5)]; k = P.tinta(z, 4, [g, c], exacto=True, orden=z); tr = lambda Q: np.clip(((Q.mean(1)[:, 0] - ox - 44) / 119 * 5).astype(int), 0, 4)
    estampa(k, 'frente', 'coche', ox, 2 * b - oy, clases={1: pi_, 4: fa, 5: dr[2]}, orden=True, flipy=True, amin=16, gan=.55, sel=lambda Q, c_, l: Q[..., 1].max(1) > b - 88); k.quad((-210, b + 6), (232, b + 6), (232, b - 90), (-210, b - 90), (.028, .024, .034), ch=s.ve(.58)); huella(P, k, -196, 214, b + 8, 16)
    re = L.group(); q = k.sub(gr=k.gr + [re]); q.z = k.z + 1
    for u, w, h in ((54, 66, 1.0), (206, 15, .8)): s.luz(q, u, b - 26, w * 1.3, 40, (.92, .88, .95), .30); s.luz(q, u, b - 18, w * .8, 30, (.98, .94, 1), .30); [q.sub(gr=q.gr + [s.rizos[i % 3]]).glow(u + rnd.uniform(-.9, .9) * w, b - 14 - 6 * i * h, w * rnd.uniform(.05, .12), rnd.uniform(9, 20) * h, (.97, .93, 1), ch=s.ve(.42), step=0) for i in range(6)]
    k.z = q.z; est = lambda Q, c_, l: l != 5
    n0 = k.z; t, col, l = malla_('frente')['coche']; k.z = n0
    for i, (P3, cc, li) in enumerate(zip(t, col, l)):                                        # orden de la malla: de atras hacia adelante
        A = [(float(v[0]) + ox, float(v[1]) + oy) for v in P3]; ar = abs((A[1][0] - A[0][0]) * (A[2][1] - A[0][1]) - (A[1][1] - A[0][1]) * (A[2][0] - A[0][0])) / 2
        if ar < .25: continue
        k.z += 1; xm = sum(v[0] for v in A) / 3 - ox; j = int(np.clip((xm - 44) / 119 * 5, 0, 4)); ch = {4: fa, 5: dr[j] if xm < 200 else dr[4], 1: pi_}.get(int(li)); w = max(range(3), key=lambda e: math.dist(A[(e + 1) % 3], A[(e + 2) % 3])); k._tri(A[(w + 2) % 3], A[w], A[(w + 1) % 3], tuple(map(float, cc)), dict(ch=ch) if ch else {}, (1, 1, 1))
    # gotas en el cofre y en el faro; tres resbalan
    for i in range(46):
        u = rnd.uniform(-20, 206); v = (22 if u < 40 else 40 - .16 * (u - 40)) + rnd.uniform(-26, 14); r = rnd.choice((.45, .55, .7, .9)); q = k; q.disc(u, v, r * 1.1, (.03, .026, .036), ry=r * 1.3, ch=s.ve(.58), step=0, zo=k.z + 1); q.disc(u + r * .2, v + r * .35, r * .55, (.90, .86, .94), ry=r * .5, ch=s.ve(.58), step=0, zo=k.z + 2)
    k.z += 2
    for i, (u, v) in enumerate(((22, 40), (71, 35), (128, 27))): h = L.group(); q = k.sub(gr=k.gr + [h]); q.disc(u, v, 1.0, (.94, .90, .97), ry=1.5, ch=s.ve(.76), step=0); q.disc(u, v + 4.5, .45, (.70, .66, .74), ry=4.5, ch=s.ve(.30), step=0); T.move(t0 + .06 + .16 * i, h, 1.5, -21, .62, 2, 1.7)
    lu = L.group(); q = k.sub(gr=k.gr + [lu]); q.z = k.z + 1
    for u, v, a, h, o in ((54, 26, 150, 92, .12), (54, 26, 104, 46, .30), (54, 26, 66, 24, .42), (207, 14, 46, 40, .30), (207, 14, 22, 18, .42)): s.luz(q, u, v, a, h, (.96, .93, 1), o)
    q.z += 1; [q.quad((u - w, v), (u, v + .9), (u + w, v), (u, v - .9), (.98, .95, 1), ch=s.ve(.42)) for u, v, w in ((54, 27, 250), (207, 15, 120))]; [q.rect(rnd.uniform(-90, 220), rnd.uniform(-60, 110), 15 * f_, .5, (1, .97, 1), rot=-80.9, ch=s.ve(.42), step=0, gr=[P.llu]) for f_ in [rnd.uniform(.7, 1.5) for _ in range(20)]]; k.z = q.z
    for a in (lu, re): T.alpha(max(.05, t0 - .3), a, 0)
    [(T.color(t0 + .09 + .06 * i, ch, red(1.9), .04), T.color(t0 + .16 + .06 * i, ch, red(.95), .30)) for i, ch in enumerate(dr)]; T.color(on, fa, red(1.9), .03); T.color(on + .05, fa, red(1.05), .40); [T.alpha(on, a, 1, .04) for a in (lu, re)]; [T.alpha(on + .10, a, .62, .5) for a in (lu, re)]
    T.shake(on, 1.1, .18); ralenti(sh, c, on + .08, t1, .5, .11); q = P.tinta(z, 4, [g], exacto=True, orden=z + .4); vapores(P, q, -188, b + 14, on, t1, -90, 34, 14, 50, n=6, sp=.15); rt = sh.macro([('pulse', P.lz.r, 1.6, .04, .34), ('pulse', P.lz.c, 1.15, .04, .34)]); [sh.fire(tq(48, q_) + .012, rt) for q_ in (0, 4, 8)]
# ---------------------------------------------------------------- 48.75: la parte de atras
def t_tras(sh):
    """los pilotos se encienden de lado a lado; la camara se abre y sube hasta que se ve toda la recta. El tercer coche se va hacia la niebla."""
    P = plato1(sh); L, T, s = sh.L, sh.T, P.v; t0, t1 = tq(48, 12), tq(49, 8); g = P.parte('tras'); on = t0 + .06; e = .85; z = 3.6
    z2 = 12; cc = L.group(); k = P.tinta(14.5, 4, [g, cc], orden=z2); a, b = P.P(.35, 0, z2); huella(P, k, a - 28, a + 28, b, 5); estampa(k, 'tras', 'c2', a - 76 * .74, b + 103 * .74, .74, lz=P.lz); [s.luz(k, a + x, b + 17, 13, 9, ROV, .58) for x in (-21, 21)]; [vetas(P, k, a + x, b, 4, 40, ROV, .42, 3) for x in (-21, 21)]; T.scale(t0 + .30, cc, P.vp, 2.7, 2.7, t1 - t0 - .32, 2, 1.7, div=True)
    z3 = 6.8; cr = L.group(); k = P.tinta(z3, 4, [g, cr], exacto=True, orden=z3); a, b = P.P(3.7, 0, z3); ox, oy = a - 339 * e, b + 119 * e; huella(P, k, a - 80, a + 74, b, 11); p2 = L.channel(red(.12)); estampa(k, 'tras', 'c3', ox, oy, e, lz=trio(L, P.lz, p2)); fr = L.group(); [luz2(s, k, x * e + ox, -72 * e + oy, 40, 16, ROV, .42, fr) for x in (300, 402)]; [vetas(P, k, x * e + ox, b, 9, 62, ROV, .42) for x in (300, 402)]; T.alpha(max(.05, t0 - .3), fr, 0); T.alpha(t0 + .42, fr, 1, .10); T.color(t0 + .36, p2, red(1.8), .06); T.color(t0 + .44, p2, red(1.05), .4)
    # coche negro: pilotos en cinco canales que prenden de lado a lado
    ca = L.group(); k = P.tinta(z, 4, [g, ca], exacto=True, orden=z); ox, oy = 0, -P.f * P.H / z + 104 * e; t, c, l = malla_('tras')['c1']; X = t[l == 1].mean(1)[:, 0]; a, b = np.percentile(X, [1, 99]); C_ = [L.channel(red(.10)) for _ in range(5)]; gy = oy - 104 * e; huella(P, k, -470 * e, -66 * e, gy - 4, 20)
    fl = L.group(); q = k.sub(gr=k.gr + [fl]); [vetas(P, q, x * e, gy - 6, w, 74, ROV, .58, 7) for x, w in ((-406, 34), (-220, 44))]; k.z = q.z; estampa(k, 'tras', 'c1', ox, oy, e, lz=P.lz, sel=lambda Q, c, l: l != 1); tr = lambda Q: np.clip(((Q.mean(1)[:, 0] / e - a) / (b - a) * 5).astype(int), 0, 4)
    for i, ch in enumerate(C_): estampa(k, 'tras', 'c1', ox, oy, e, clases={1: ch}, sel=lambda Q, c, l, i=i: (l == 1) & (tr(Q) == i), step=1 if i == 0 else 0); T.color(on + .055 * i, ch, red(1.9), .05); T.color(on + .055 * i + .07, ch, red(1.12), .4)
    [(luz2(s, k, x * e, oy - 18 * e, 104 * e, 20 * e, ROV, .42, fl), luz2(s, k, x * e, oy - 18 * e, 62 * e, 54 * e, ROV, .20, fl)) for x in (-406, -220)]; T.alpha(max(.05, t0 - .3), fl, 0); T.alpha(on + .10, fl, 1, .12); T.alpha(on + .5, fl, .62, .7)
    k = P.tinta(z, 4, [g], exacto=True, orden=z - .2); vapores(P, k, -318 * e, gy + 4, t0 + .12, t1, -52, 30, 13, 46, n=8, sp=.15); ralenti(sh, ca, on + .2, t1, .45, .12); ralenti(sh, cr, t0 + .5, t1, .35, .10); rt = sh.macro([('pulse', ch, 1.55, .04, .34) for ch in C_] + [('pulse', p2, 1.5, .04, .34)]); [sh.fire(tq(b, q) + .01, rt) for b, q in ((49, 0), (49, 4))]
# ---------------------------------------------------------------- 49.5: grua sobre la recta
def t_pista(sh):
    """la camara sube como una grua desde el asfalto y se inclina hacia la luna; el helicoptero cruza y su foco barre la calle."""
    P = plato1(sh); L, T, s = sh.L, sh.T, P.v; t0, t1 = tq(49, 8), tq(50, 8); g = P.parte('grid'); P.grid = []; rnd = random.Random(19); li = L.group(); turnos(s, [li, L.group()], .19, t0, t1)
    for nom, z, x, tg in (('rojo', 7.0, 1.70, tq(50)), ('negro', 6.2, -1.75, tq(50, 4))):
        c, cr = L.group(), L.group(); k, r = P.tinta(z, 4, [g, c], exacto=True, orden=z), P.tinta(z, 4, [g, cr], exacto=True, orden=z + .01); oy = P.f * (1.35 - P.H) / z; a, b = P.P(x, 0, z - 2.2); w = P.u(z) * 1.05; e = P.u(z - 2.2)
        t, _, l = malla_('r1')[nom]; X = t[l == 1].reshape(-1, 2); x0, x1, y_ = float(X[:, 0].min()), float(X[:, 0].max()), float(X[:, 1].mean()) + oy
        # el reflejo es el mismo coche de cabeza sobre asfalto negro; cuando la suspension baja, el reflejo sube a encontrarlo
        estampa(r, 'reflejo', 'C' + nom[0], 0, oy, clases={1: P.lz.r}, orden=True, amin=1.2); gomas(s, r, x, z, P.P, P.lz); cola_r(s, r, 'r1/' + nom, b, o=(0, oy)); s.luz(r, a, 2 * b - y_ + 4, w * .8, 26, ROV, .20); [columna(s, r, u, 2 * b - y_ + 10, 20, 74, ROV, rnd) for u in (x0 + 9, x1 - 9)]
        huella(P, k, a - w, a + w, b, 9); estampa(k, 'r1', nom, 0, oy, clases={1: P.lz.r}, orden=True, amin=.25); ES = cola3(s, k, 'r1/' + nom, P.lz, li, o=(0, oy))
        [s.luz(k, u, y_, 30, 17, ROV, .42) for u in (x0 + 9, x1 - 9)]; s.luz(k, (x0 + x1) / 2, y_, (x1 - x0) * .6, 16, ROV, .30); ralenti(sh, c, t0 + .02, t1, .35, .10 + .01 * (nom == 'rojo'))
        # aceleradas: la cola se clava y regresa rebotando, sale fuego y el escape suelta vapor
        rebote(T, tg, c, -.024 * e, per=.36, z=.20, n=3); rebote(T, tg, cr, .024 * e, per=.36, z=.20, n=3); k.z += 1; fogonazo(P, k, ES, .19 * e, (tg + .02,), alto=.85, suelo=b - 4); [vapores(P, k, u, v, t0 + .10 * i + (.05 if nom == 'rojo' else 0), t1, (-1, 1)[i] * .30 * e, .16 * e, .09 * e, .30 * e, n=3, sp=.46, op=.30, c=(.40, .32, .37), dur=.9) for i, (u, v) in enumerate(ES)]; P.grid.append((nom, c))
# ---------------------------------------------------------------- 50.25: retrato
MECH = (  # (puntos, ancho, luz, giro de la raiz, giro de la punta): el viento sopla hacia la derecha
    ((118, 84), (146, 40), (136, -8), (176, -40), 9, 1.15, 7, 13), ((128, 44), (150, 4), (150, -34), (196, -62), 7, .95, 8, 15), ((132, 8), (152, -26), (160, -66), (206, -84), 8, 1.2, 7, 14), ((128, -24), (150, -58), (156, -98), (212, -118), 9, 1.0, 8, 15), ((124, -58), (142, -88), (160, -122), (204, -146), 7, 1.25, 8, 13), ((130, -84), (150, -112), (160, -140), (196, -166), 8, .9, 6, 12),
    ((-136, 96), (-164, 60), (-158, 16), (-176, -26), 7, .8, -5, 9), ((-150, 44), (-176, 4), (-162, -40), (-184, -76), 7, .7, -5, 10), ((-160, -10), (-178, -48), (-166, -84), (-190, -122), 8, .8, -6, 10), ((-156, -60), (-176, -92), (-168, -118), (-204, -142), 7, .7, -6, 9))
FINO = (((-122, 118), (-140, 70), (-128, 24), (-146, -22), 3.0, 1.5, 6, 14), ((-104, 132), (-118, 92), (-98, 60), (-108, 22), 2.6, .5, 6, 15), ((104, 120), (122, 78), (112, 40), (138, 6), 3.0, 1.6, 6, 14), ((92, 60), (84, 20), (98, -22), (86, -64), 2.4, .6, 5, 12), ((-92, 40), (-100, -6), (-84, -44), (-96, -92), 2.6, .55, 5, 12), ((66, 146), (96, 120), (92, 88), (120, 66), 2.6, 1.7, 7, 14))
def mechon(sh, k, X, m, t0, d0=0.0, per=.36, rim=None):
    """mechon de pelo en facetas: curva en S que se afina; se mece desde la raiz y la mitad de abajo ondea un poco despues."""
    p0, p1, p2, p3, w, l, a, b = m; s = sh.rec['P1'].v; L, T = sh.L, sh.T; n = 8; P_ = [X(*p0)] + bez(X(*p0), X(*p1), X(*p2), X(*p3), n); A, B = [], []
    for i, p in enumerate(P_): q = P_[min(n, i + 1)]; o = P_[max(0, i - 1)]; dx, dy = q[0] - o[0], q[1] - o[1]; d = math.hypot(dx, dy); r = w / 2 * (1 - (i / n) ** 2.2) * (.55 + .45 * math.sin(math.pi * min(1, .15 + 1.1 * i / n))); A.append((p[0] - dy / d * r, p[1] + dx / d * r)); B.append((p[0] + dy / d * r, p[1] - dx / d * r))
    C1, C2 = sc((.400, .345, .390), l), sc((.170, .145, .175), l); g, h = L.group(), L.group(); c1 = s.punto(k, *P_[0], g); c2 = s.punto(k, *P_[4], g, h); q0 = k.sub(gr=k.gr + [g]); q1 = k.sub(gr=k.gr + [g, h]); q0.z = q1.z = k.z + 1
    for i in range(n): q = q0 if i < 4 else q1; v = .86 + .28 * ((i * 7) % 5) / 4; q.quad(A[i], P_[i], P_[i + 1], A[i + 1], sc(C1, v) if rim is None else rim, step=0); q.quad(P_[i], B[i], B[i + 1], P_[i + 1], sc(C2, v), step=0)
    k.z += 1; t = t0 + d0; T.rot(t, g, c1, a, per, 13, 1); T.rot(t + per + .01, g, c1, -a * 1.3, per - .02, 13, 1); T.rot(t + 2 * per + .01, g, c1, a * .9, per, 13, 1); T.rot(t + .09, h, c2, b, per, 13, 1); T.rot(t + .10 + per, h, c2, -b * 1.4, per - .02, 13, 1); T.rot(t + .11 + 2 * per, h, c2, b * .9, max(.1, per - .11), 13, 1)
def t_mujer(sh):
    """retrato con el plato detras: respira, el viento le mueve el pelo, la calle se refleja en sus lentes y las luces de los coches le barren la cara."""
    P = plato1(sh); L, T, s = sh.L, sh.T, P.v; t0, t1 = tq(50, 8), tq(51); k, C = capa1(sh, t0, t1); rnd = random.Random(5); e = 1.02; ox, oy = -44, -12; X = lambda x, y: (x * e + ox, y * e + oy); g, cab = L.group(), L.group(); cue = s.punto(k, *X(-10, -120), g); k = k.sub(gr=[g]); BA = [L.channel(red(1)) for _ in range(5)]; tr = lambda Q: np.clip(((Q.mean(1)[:, 0] - ox) / e + 236) / 390 * 5, 0, 4).astype(int)
    # pelo de atras: mechones que ondean desde la raiz
    for i, m in enumerate(MECH): mechon(sh, k, X, m, t0, .03 * (i % 4), rim=(.70, .10, .17) if i in (6, 8) else None)
    # lentes: la calle reflejada (se ve solo por los huecos de los lentes)
    k.z += 1; estampa(k, 'mujer', 'lentes', ox, oy, e, lz=P.lz); re = L.group(); q = k.sub(gr=k.gr + [re]); q.z = k.z + 1
    for x0, y0, f_ in ((-36, 58, 1), (55, 40, .80)):
        a, b = X(x0, y0); q.quad((a - 62 * f_, b - 34 * f_), (a + 62 * f_, b - 34 * f_), (a + 62 * f_, b - 2 * f_), (a - 62 * f_, b - 2 * f_), (.050, .040, .058)); q.lin((a - 62 * f_, b - 2 * f_), (a + 62 * f_, b - 2 * f_), (a - 62 * f_, b + 30 * f_), (.150, .118, .160)); q.z += 1
        for j, (u, w, h) in enumerate(((-46, 13, 17), (-31, 11, 27), (-17, 15, 12), (16, 12, 24), (30, 15, 15), (47, 13, 30))): q.box(a + (u - w / 2) * f_, b - 3 * f_, a + (u + w / 2) * f_, b + (h - 3) * f_, (.020, .016, .026), step=0); [q.box(a + (u - w * .3 + 4 * m) * f_, b + (h * .55 - 5 * m) * f_, a + (u - w * .3 + 4 * m + 2.2) * f_, b + (h * .55 - 5 * m + 1.6) * f_, (.80, .56, .34), step=0, zo=q.z + 1) for m in (0, 1)]
        q.z += 2; q.disc(a + 27 * f_, b + 17 * f_, 9.5 * f_, (.86, .82, .82)); q.disc(a + 24 * f_, b + 19 * f_, 3.0 * f_, (.62, .58, .62)); [q.quad((a + (-2 - 26 * u_) * f_, b - 3 * f_), (a + (2 + 26 * u_) * f_, b - 3 * f_), (a + (2 + 26 * u_) * f_, b - 4.4 * f_), (a + (-2 - 26 * u_) * f_, b - 4.4 * f_), ROV, ch=P.lz.r, step=0) for u_ in (1,)]
        for j, ch in enumerate(P.fm): flecha(q, a + (-39 + 26 * j) * f_, b - 17 * f_, 13 * f_, 17 * f_, 6.5 * f_, ROV, ch)
    k.z = q.z; T.move(t0 - .02, re, 7, 0, 0); T.move(t0, re, -15, -3, t1 - t0, 0); tb = tq(50, 12) - .02
    for (x, y), an, d in ((X(-92, 58), 104, 0), (X(4, 40), 92, .10)):          # un destello cruza cada lente
        br = L.group(); q = k.sub(gr=k.gr + [br]); q.z = k.z + 1; [q.quad((x + a - 15, y + 56), (x + e_ - 15, y + 56), (x + e_ + 15, y - 56), (x + a + 15, y - 56), (1, .90, .86), ch=s.ve(v)) for a, e_, v in ((-8, 8, .42), (12, 16, .30))]; k.z = q.z; T.toggle(.05, br, False); T.toggle(tb + d, br, True); T.move(tb + d, br, an, 0, .26, 1, 1.5); T.toggle(tb + d + .26, br, False)
    for i, ch in enumerate(BA): estampa(k, 'mujer', 'mujer', ox, oy, e, lz=trio(L, P.lz, P.lz.r), sel=lambda Q, c, l, i=i: tr(Q) == i, step=1 if i == 0 else 0, clases={0: ch})
    r = [int(v * 255 + .5) for v in red(1.55)]; m = L.group(); [sh.spawned(m, 1006, dly=round(.055 * i, 3), k51=ch, k45=.07, k46=.03, k47=.26, k7=r[0], k8=r[1], k9=r[2]) for i, ch in enumerate(BA)]; [sh.fire(t, m) for t in (tb - .05,)]
    # pelo de adelante, llovizna
    for i, m in enumerate(FINO): mechon(sh, k, X, m, t0, .04 * (i % 3), .33)
    k.z += 1; [k.rect(x, y, 26 * f_, .55, (.86, .82, .92), rot=-80.9, step=0, ch=s.ve(.30), gr=[P.llu]) for x, y, f_ in ((rnd.uniform(-470, 470), rnd.uniform(-90, 370), rnd.uniform(.7, 1.3)) for _ in range(22))]
    T.move(t0, g, 0, 2.6, .36, 13, 1); T.move(t0 + .37, g, 0, -1.8, .33, 13, 1); T.move(t0, g, 3.4, 0, t1 - t0 - .02, 13, 1); rt = sh.macro([('pulse', P.lz.r, 1.6, .04, .30)]); sh.fire(tq(50, 8) + .01, rt); sh.fire(tq(50, 12) + .01, rt)
# ---------------------------------------------------------------- 50.6: dentro del coche
def t_cabina(sh):
    """dentro del coche: la aguja sube con cada acelerada, las luces de cambio se llenan, el limpiaparabrisas barre las gotas y se prende la primera luz roja."""
    P = plato1(sh); L, T, s = sh.L, sh.T, P.v; t0, t1 = tq(51), tq(51, 8); k, C = capa1(sh, t0, t1); L.new.append({'1': '3662', '2': num(k.la.bx), '3': num(k.la.by + 400), '51': str(C), '36': '1', '20': '4'}); g = L.group(); k = k.sub(gr=[g]); rnd = random.Random(8)
    # gotas en el vidrio: las que barre cada limpiaparabrisas se borran a su paso
    tw = tq(51, 1); dw = .36; piv = ((-96, -78), (150, -84)); la = 176; GG = [[L.group() for _ in range(5)] for _ in piv]; libre = L.group()
    for i in range(64):
        x, y = rnd.uniform(-330, 330), rnd.uniform(-52, 140); r = rnd.choice((1.0, 1.3, 1.7, 2.2, 2.8)); h = libre
        for (px_, py_), G_ in zip(piv, GG):
            d, a = math.hypot(x - px_, y - py_), math.degrees(math.atan2(y - py_, x - px_))
            if 30 < d < la + 4 and 12 < a < 172: h = G_[min(4, int((172 - a) / 160 * 5))]
        q = k.sub(gr=k.gr + [h]); q.disc(x, y, r * 1.15, (.10, .085, .11), ry=r * 1.4, ch=s.ve(.58)); q.disc(x + r * .25, y - r * .45, r * .55, rnd.choice(((.92, .86, .90), (.98, .72, .46), (1, .34, .42))), ry=r * .5, ch=s.ve(.76), step=0)
    for i in range(5): x = (-262, -40, 60, 236, 306)[i]; h = L.group(); q = k.sub(gr=k.gr + [h]); y = 60 + 14 * i; q.disc(x, y, 1.7, (.86, .80, .86), ry=2.6, ch=s.ve(.58)); q.disc(x + .8, y + 13, .8, (.60, .55, .62), ry=11, ch=s.ve(.30), step=0); T.move(t0 + .1 * i, h, -4, -92, t1 - t0 - .1 * i, 2, 1.6)       # gotas que escurren
    for (px_, py_), G_ in zip(piv, GG):
        h = L.group(); cen = s.punto(k, px_, py_, h); q = k.sub(gr=k.gr + [h]); a = math.radians(172); u = (math.cos(a), math.sin(a)); p = lambda d, o: (px_ + u[0] * d - u[1] * o, py_ + u[1] * d + u[0] * o); q.quad(p(0, -2.2), p(la * .62, -1.3), p(la * .62, 1.3), p(0, 2.2), (.020, .017, .024)); q.quad(p(la * .16, 1.6), p(la, 1.6), p(la, 3.6), p(la * .16, 3.6), (.012, .010, .015)); q.quad(p(la * .16, 3.4), p(la, 3.4), p(la, 4.1), p(la * .16, 4.1), (.190, .166, .205)); k.z = max(k.z, q.z); T.rot(tw, h, cen, 160, dw, 13, 1); T.rot(tw + dw + .02, h, cen, -160, dw, 13, 1); [T.toggle(tw + dw * (.5 - math.cos(math.pi * (i + .6) / 5) / 2), b, False) for i, b in enumerate(G_)]
    # espejo con un adorno que cuelga: corazon con borla
    ax = 176; m = L.group(); cen = s.punto(k, ax, 126, m); q = k.sub(gr=k.gr + [m]); q.z = k.z + 1; q.line(ax, 130, ax, 92, .9, (.30, .26, .31)); q._c(q.la.put(3623, ax, 84, .62, .60, None, **q._kw({})), (.86, .10, .20)); q.disc(ax - 3.2, 86.6, 1.7, (1, .62, .68), ry=1.2, rot=-35); q.box(ax - 1.4, 73.6, ax + 1.4, 76.4, (.62, .50, .22)); [q.quad((ax - 1.6 + 1.1 * i, 74), (ax - .5 + 1.1 * i, 74), (ax - .2 + 1.5 * i, 58), (ax - 1.6 + 1.5 * i, 58), sc((.66, .08, .15), (.7, 1, 1.35)[i]), step=0) for i in range(3)]; k.z = q.z; [T.rot(t0 + a, m, cen, d, b, 13, 1) for a, d, b in ((0, 13, .22), (.23, -22, .26), (.50, 17, .24), (.75, -10, .19))]; k.z += 1
    k.poly([(ax - 58, 140), (ax + 58, 140), (ax + 54, 124), (ax + 46, 121), (ax - 46, 121), (ax - 54, 124)], (.014, .012, .017)); k.quad((ax - 52, 137.5), (ax + 52, 137.5), (ax + 46, 124), (ax - 46, 124), (.055, .046, .060)); k.quad((ax - 44, 136), (ax - 6, 136), (ax - 12, 126), (ax - 42, 126), (.40, .07, .11), ch=P.lz.r); k.quad((ax + 14, 136), (ax + 22, 136), (ax + 16, 126), (ax + 8, 126), (.62, .46, .30), ch=P.lz.c)
    estampa(k, 'cabina', 'dentro', 0, 0, 1.0, lz=P.lz)
    # luces de cambio sobre el tablero: verdes, ambar y rojas
    LC = [L.group() for _ in range(3)]; k.z += 1; k.poly([(-46, -52.5), (46, -52.5), (42, -47.5), (-42, -47.5)], (.018, .015, .021))
    for i in range(11): x = -37.5 + 7.5 * i; j = 0 if i < 5 else 1 if i < 8 else 2; k.disc(x, -50 + .9 * math.cos(x / 28), 2.3, (.055, .046, .058), step=0); c = ((.20, .92, .45), (1, .66, .20), (1, .16, .22))[j]; q = k.sub(gr=k.gr + [LC[j]]); q.z = k.z + 1; q.disc(x, -50 + .9 * math.cos(x / 28), 2.0, c, step=0); s.luz(q, x, -50, 8, 7, c, .42)
    k.z += 3
    # aguja
    cx, cy = (830 - 835) * .44, (358 - 597) * .44; n = L.group(); c = s.punto(k, cx, cy, n); q = k.sub(gr=k.gr + [n]); a0 = math.radians(222); u, w = (math.cos(a0), math.sin(a0)), (-math.sin(a0), math.cos(a0)); q.z += 1; q.tri((cx - w[0] * 2.4, cy - w[1] * 2.4), (cx + u[0] * 41, cy + u[1] * 41), (cx + w[0] * 2.4, cy + w[1] * 2.4), (1, .16, .24)); q.line(cx, cy, cx + u[0] * 41, cy + u[1] * 41, 6, ROJ, ch=s.ve(.30)); k.z = max(k.z, q.z); k.disc(cx, cy, 7.2, (.060, .050, .066)); k.disc(cx, cy, 4.2, (.16, .13, .16)); s.luz(k, cx, cy, 58, 54, ROV, .12)
    [T.toggle(.06, h, False) for h in LC]
    for t, up, d, b, ni in ((t0 + .05, 120, .15, .20, 1), (tq(51, 4), 190, .16, .20, 2), (tq(51, 7), 252, .10, .12, 3)):
        T.rot(t, n, c, up, d, 3, 2); (T.rot(t + d + .03, n, c, -up + (26 if ni == 3 else 0), b, 1, 2) if ni < 3 else [T.rot(t + d + .02 + .05 * i, n, c, (-14, 14)[i % 2], .04) for i in range(2)]); T.shake(t, .8 + up / 200, .18)
        for j in range(ni): T.toggle(t + d * (.35 + .3 * j), LC[j], True); (T.toggle(t + d + .03 + b * (.5 - .18 * j), LC[j], False) if ni < 3 else None)
    [rebote(T, t, g, a, per=.34, z=.20, n=3) for t, a in ((t0 + .05, -1.7), (tq(51, 4), -2.4), (tq(51, 7), -1.4))]
    # manos en el volante: aprietan y corrigen
    ma = L.group(); cv_ = s.punto(k, 0, -170, ma); q = k.sub(gr=k.gr + [ma]); [estampa(q, 'cabina', h, 0, 0, 1.0, lz=P.lz) for h in ('mi', 'md')]; k.z = q.z; [T.rot(t0 + a, ma, cv_, d, b, 13, 1) for a, d, b in ((.04, 2.2, .20), (.26, -4.0, .28), (.56, 2.8, .22), (.79, -1.0, .15))]; ralenti(sh, g, t0 + .04, t1, .55, .09)
    P.luz1 = tq(51, 4); rt = sh.macro([('pulse', P.lz.r, 1.7, .04, .34)]); sh.fire(P.luz1 + .01, rt); T.toggle(P.luz1, P.rojo[0], True); numero(sh, P, [P.parte('tres')], '3', -2.75, 1.05, 8.8, 1.9, P.luz1, t1 + .1)
# ---------------------------------------------------------------- 51.1: linea de salida
def llama(k, x, y, r, sem=1, alto=1.0, ve=None, a0=-1.35):
    """fogonazo de escape visto de atras: bola de fuego con volumen. Petalos suaves que se estiran hacia a0 (hacia la camara), lenguas finas y desiguales adentro y el nucleo casi blanco."""
    rnd = random.Random(sem); ve = ve or (lambda v: None); at = lambda a, q: (x + r * q * math.cos(a), y + r * q * alto * math.sin(a)); k.z += 1
    for i in range(7): a = a0 + 6.2832 * (i + rnd.uniform(-.3, .3)) / 7; f = .62 + .50 * max(0, math.cos(a - a0)); petalo(k, x, y, a, r * 1.15 * f * rnd.uniform(.85, 1.2), r * .42, (1, .26, .06), ve(.58), step=0)
    k.z += 1; k.glow(x, y, r * 1.05, r * 1.0 * alto, (1, .50, .14), ch=ve(.76), step=0)
    for i in range(9): a = a0 + 6.2832 * (i + rnd.uniform(-.35, .35)) / 9; f = .55 + .60 * max(0, math.cos(a - a0)); w = rnd.uniform(.13, .22); k.tri(at(a - w, .24), at(a + rnd.uniform(-.12, .12), rnd.uniform(.75, 1.3) * f), at(a + w, .24), rnd.choice(((1, .56, .16), (1, .70, .28))), ch=ve(.76), step=0)
    k.z += 1; k.glow(x, y, r * .72, r * .66 * alto, (1, .80, .44), ch=ve(.76), step=0); k.z += 1; k.disc(x, y, r * .26, (1, .95, .80), ry=r * .26 * alto, step=0)
def fogonazo(P, k, pts, r, ts, gr=None, alto=.8, suelo=None):
    """llamas que salen de los escapes en los momentos ts: dos dibujos alternados, resplandor en la defensa y en el asfalto."""
    s, L, T = P.v, P.L, P.T; A, B = L.group(), L.group(); z0 = k.z
    for g, e, m in ((A, 1, 3), (B, .66, 8)):
        q = k.sub(gr=k.gr + [g] + ([gr] if gr else [])); q.z = z0 + 1
        for i, (x, y) in enumerate(pts): s.luz(q, x, y, r * 4.2 * e, r * 3.0 * e, (1, .44, .15), .42); s.luz(q, x, y - r * 2.4 if suelo is None else suelo, r * 2.4 * e, r * .7, (1, .50, .20), .42); llama(q, x, y, r * e * 1.25, m + i, alto, s.ve)
        k.z = max(k.z, q.z)
    [T.toggle(.06, g, False) for g in (A, B)]
    for t in ts:
        for i, d in enumerate((0, .05, .10)): g, o = (A, B) if i % 2 == 0 else (B, A); T.toggle(t + d, g, True); (T.toggle(t + d, o, False) if i else None)
        T.toggle(t + .155, A, False)
def coche_linea(sh, P, g, n, x, z=3.5, a=1.0, amin=.25):
    """uno de los dos coches de la linea de salida, visto de atras: sombra, reflejo, pilotos y grupo propio."""
    L, T, s = sh.L, sh.T, P.v; c = L.group(); k = P.tinta(z, 4, [g, c] if g else [c], exacto=True, orden=z); X, b = P.P(x, 0, z); m = (-154, 162)[n == 'rojo']; estampa(k, 'salida', n, X - m, b - 94, 1.0, lz=P.lz, orden=False, flipy=True, amin=max(9, amin * 4), sel=lambda Q, c_, l: Q[..., 1].mean(1) > b - 60, ch=None, gan=.55); k.quad((X - 104, b + 5), (X + 104, b + 5), (X + 112, b - 64), (X - 112, b - 64), (.034, .028, .040), ch=s.ve(.58)); huella(P, k, X - 88, X + 88, b, 12); estampa(k, 'salida', n, X - m, b + 94, 1.0, lz=P.lz, amin=amin); u = 66 if n == 'rojo' else 60; [(s.luz(k, X + d, b + 38, 34, 18, ROV, .42), vetas(P, k, X + d, b - 2, 9, 66, ROV, .42, 5)) for d in (-u, u)]; s.luz(k, X, b + 38, 92, 15, ROV, .30); return k, c, X, b
def t_salida(sh):
    """la linea de salida: segunda y tercera luz roja; los coches aceleran, se mecen y escupen fuego; los jueces se apartan y el que da la salida levanta la bandera."""
    P = plato1(sh); L, T, s = sh.L, sh.T, P.v; t0, t1 = tq(51, 2), tq(51, 10); g = P.parte('linea'); z = 3.5; l2, l3 = tq(51, 4), tq(51, 8); P.linea = {}
    for n, x, per in (('azul', -1.66, .10), ('rojo', 1.70, .088)):
        k, c, X, b = coche_linea(sh, P, g, n, x); P.linea[n] = c; cen = s.punto(k, X, b + 10, c); dx = -37 if n == 'azul' else 37; es = [(X + dx + d, b + 19) for d in (-33, 33)]; fogonazo(P, k, es, 15, (l2 + .10, l3 + .06) if n == 'azul' else (l2 + .16, l3 + .12)); ralenti(sh, c, t0 + .04, t1, .4, per); [(T.move(t, c, a, .5, .07, 3, 1.5), T.move(t + .08, c, -a, -.5, .22, 13, 1)) for t, a in ((l2 + (.06 if n == 'azul' else .12), 1.9), (l3 + (.02 if n == 'azul' else .08), -2.1))]; q = P.tinta(z, 4, [g], exacto=True, orden=z - .2); [vapores(P, q, X + dx + d, b + 6, t0 + .03 * i, t1, d * .7, 20, 9, 34, n=5, sp=.14, op=.30) for i, d in enumerate((-33, 33))]
    for n, x in (('p1', -3.6), ('p2', 3.7)): c, zz = L.group(), 4.4; k = P.tinta(zz, 4, [g, c], exacto=True, orden=zz); a, b = P.P(x, 0, zz); m = (-255, 271)[n == 'p2']; cen = s.punto(k, a, b, c); huella(P, k, a - 13, a + 13, b, 5); estampa(k, 'salida', n, a - m, b + 94, 1.0, lz=P.lz); u = 1 if x < 0 else -1; T.move(t0, c, 1.6 * u, 0, .42, 13, 1); T.move(t0 + .44, c, -2.4 * u, 0, .20, 13, 1); T.move(l3, c, -26 * u, 0, .42, 1, 1.6)
    numero(sh, P, [g], '3', -2.5, 1.10, 8.8, 1.9, l2, l3, (-1.66, 1.16, 3.5, 1.15, .34)); numero(sh, P, [g], '2', 2.5, 1.10, 8.8, 1.9, l3, t1 + .1, (1.70, 1.16, 3.5, 1.15, .34))
    m = sh.macro([('pulse', P.lz.r, 1.7, .04, .34)]); [(sh.fire(t + .01, m), T.toggle(t, P.rojo[i], True)) for i, t in ((1, l2), (2, l3))]; T.shake(l2 + .08, 1.2, .16); T.shake(l3 + .05, 1.8, .22)
def juez(sh, P=None):
    """el que da la salida: parado en medio de la pista, de espaldas al arco, sube la bandera con las luces y la baja con el verde."""
    solo = P is not None; P = P or plato1(sh); L, T, s = sh.L, sh.T, P.v; z = 11; k = P.tinta(z, 4, [] if solo else [P.parte('juez')], orden=10.6); e = P.u(z) * 1.12; x, y = P.P(-.15, 0, z); m = lambda a, b: (x + a * e, y + b * e); D, E, R = (.035, .029, .042), (.090, .078, .104), (.72, .09, .16); huella(P, k, x - .3 * e, x + .3 * e, y, 4); c = L.group(); k = k.sub(gr=k.gr + [c]); T_ = s.punto(k, *m(0, 0), c)
    [(k.quad(m(a - .09, .04), m(a + .09, .04), m(b + .11, .92), m(b - .10, .92), (.030, .026, .036)), k.quad(m(a + .04, .04), m(a + .09, .04), m(b + .11, .92), m(b + .05, .92), (.105, .090, .118))) for a, b in ((-.20, -.09), (.20, .09))]; k.poly([m(-.21, .86), m(.21, .86), m(.27, 1.40), m(.12, 1.52), m(-.12, 1.52), m(-.27, 1.40)], R); k.poly([m(-.21, .86), m(-.02, .86), m(-.04, 1.50), m(-.12, 1.52), m(-.27, 1.40)], sc(R, .62)); k.quad(m(-.25, 1.10), m(.25, 1.10), m(.255, 1.18), m(-.255, 1.18), (.92, .88, .84)); k.box(*m(-.05, 1.48), *m(.05, 1.58), (.24, .15, .13)); k.disc(*m(0, 1.69), .115 * e, (.34, .22, .18), ry=.135 * e); k.disc(*m(0, 1.73), .125 * e, D, ry=.10 * e); k.box(*m(-.13, 1.69), *m(.17, 1.73), D); BR = []
    for sg in (-1, 1):
        b = L.group(); cen = s.punto(k, *m(sg * .24, 1.38), b); q = k.sub(gr=k.gr + [b]); q.z = k.z + 1; q.line(*m(sg * .24, 1.38), *m(sg * .52, 1.10), .11 * e, sc(R, .8)); q.line(*m(sg * .52, 1.10), *m(sg * .60, .74), .09 * e, sc(R, .95)); q.disc(*m(sg * .60, .70), .06 * e, (.36, .23, .19)); q.line(*m(sg * .60, .78), *m(sg * .66, .02), .030 * e, (.62, .58, .62)); n = 4
        for i in range(n):
            for j in range(3): u0, v0 = .64 + .13 * i, .62 - .16 * j; q.quad(m(sg * u0, v0), m(sg * (u0 + .13), v0 - .02), m(sg * (u0 + .13), v0 - .18), m(sg * u0, v0 - .16), (.90, .86, .86) if (i + j) % 2 else (.030, .026, .034), step=0)
        BR.append((b, cen, sg)); k.z = q.z + 1
    P.juez = (c, T_, BR)
    if solo: return
    for b, cen, sg in BR: T.rot(tq(51, 4), b, cen, -sg * 62, .22, 3, 2); T.rot(tq(51, 8), b, cen, -sg * 64, .20, 3, 2); T.rot(tq(52) - .02, b, cen, sg * 118, .16, 2, 2)
# ---------------------------------------------------------------- neon y nitro
CIFRA = {'1': [[(1.15, 4), (1.15, 0)], [(.30, 3.10), (1.10, 3.90), None]], '2': [[(0, 4), (1.55, 4), (2, 3.55), (2, 2.5), (0, .75), (0, 0), (2, 0)]], '3': [[(0, 4), (1.55, 4), (2, 3.55), (2, 2.45), (1.55, 2), (.55, 2)], [(1.55, 2), (2, 1.55), (2, .45), (1.55, 0), (0, 0)]]}
def numero(sh, P, gr, d, X, y, z, h, t, hasta, brillo=None, charco=False):
    """cifra de neon parada en la pista, a z metros y de h metros de alto: tubo con corazon claro, resplandor y reflejo. Se prende con un parpadeo en su tiempo y se apaga antes del siguiente. brillo: (x, y, z, ancho, alto) de lo que ilumina."""
    s, L, T = P.v, P.L, P.T; g = L.group(); k = P.tinta(z, 4, gr + [g], orden=z); e = P.u(z) * h / 4; x0, y0 = P.P(X, y, z); m = lambda a, b: (x0 + ((a - 1) * .94 + .13 * (b - 2)) * e, y0 + b * e)
    s.luz(k, *m(1, 2), 4.4 * e, 4.4 * e, ROV, .42); s.luz(k, *m(1, 2), 2.5 * e, 3.0 * e, (1, .30, .42), .30)
    for w, c in ((1.12, (1, .11, .25)), (.96, (1, .87, .90)), (.77, (1, .15, .30)), (.62, (.27, .022, .055))):
        k.z += 1
        for Q in CIFRA[d]:
            seco = Q[-1] is None; Q = [m(*q) for q in Q if q]; n = len(Q) - 1                        # None: la punta acaba dentro de otro trazo
            for i, (a, b) in enumerate(zip(Q, Q[1:])):
                l = math.dist(a, b); u = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); f = [.5 if q is None or (q[0] * u[0] + q[1] * u[1]) < .4 else .21 for q in [None if j < 0 or j >= n else tuple((q1 - q0) / math.dist(Q[j], Q[j + 1]) for q0, q1 in zip(Q[j], Q[j + 1])) for j in (i - 1, i + 1)]]; p, r = f[0] * w * e, 0 if seco and i == n - 1 else f[1] * w * e
                k.line(a[0] - u[0] * p, a[1] - u[1] * p, b[0] + u[0] * r, b[1] + u[1] * r, w * e, c, step=0, ch=s.v1)
    if charco: x, b = P.P(X, 0, z); vetas(P, k, x, b, .75 * e, 1.9 * e, ROV, .58, 6)
    if brillo: a, b, c, rx, ry = brillo; q = P.tinta(c, 4, gr + [g], exacto=True, orden=c - .15); s.luz(q, *P.P(a, b, c), rx * P.u(c), ry * P.u(c), ROV, .42)
    T.alpha(.06, g, 0, 0); [T.alpha(t + a, g, v, 0) for a, v in ((0, 1), (.035, 0), (.065, 1))]; T.alpha(hasta - .04, g, 0, 0)
FUEGO = {True: ((.20, .42, 1), (.46, .76, 1), (.95, .98, 1)), False: ((1, .34, .09), (1, .64, .20), (1, .95, .76))}
def nitro(P, k, pts, w, l, F, azul=True, dr=(0, -1), suelo=None):
    """fuego de los escapes: cada boca echa tres lenguas que se afinan, y dos dibujos (grupos F) se turnan muy rapido. dr: hacia donde sale (uno, o uno por boca); suelo: altura del asfalto que ilumina."""
    s = P.v; A, B, C = FUEGO[azul]; z0 = z1 = k.z; rnd = random.Random(int(abs(pts[0][0]) * 7 + l)); DR = dr if isinstance(dr, list) else [dr] * len(pts)
    for j, g in enumerate(F):
        q = k.sub(gr=k.gr + [g]); q.z = z0 + 1; f = (1, .76)[j]
        for (x, y), d in zip(pts, DR):
            u = lambda a, b: (x + d[0] * a * l * f - d[1] * b * w, y + d[1] * a * l * f + d[0] * b * w); s.luz(q, *u(.40, 0), *((w * 2.7, l * .90) if abs(d[1]) > .7 else (l * .90, w * 2.7)), A, .42, step=0); s.luz(q, *u(.06, 0), w * 1.35, w * 1.35, B, .58, step=0)
            for i, (a, b, o, c, ch) in enumerate(((1, .94, rnd.uniform(-.12, .12), A, s.ve(.58)), (rnd.uniform(.66, .8), .60, rnd.uniform(.38, .55), A, s.ve(.58)), (rnd.uniform(.60, .74), .60, rnd.uniform(-.55, -.38), A, s.ve(.58)), (.74, .62, rnd.uniform(-.10, .10), B, s.ve(.76)), (.48, .36, 0, C, s.v1))): q.quad(u(-.02, o * .3), u(.22 * a, o * .5 - .5 * b), u(a, o), u(.22 * a, o * .5 + .5 * b), c, ch=ch, step=0, zo=q.z + 1 + i)
        q.z += 6
        if suelo is not None: x = sum(p[0] for p in pts) / len(pts); s.luz(q, x, suelo, w * 6.6, w * 1.6, A, .30); s.luz(q, x, suelo - w * 3.0, w * 2.6, w * 4.2, A, .20)
        z1 = max(z1, q.z)
    k.z = z1
# ---------------------------------------------------------------- 51.6: la llanta quema
def caucho(sh, k, x, y, R, su, g, giro):
    """la goma: costado redondo con la luz de la calle arriba y la del piloto atras, letras que giran y la banda aplastada contra el piso. giro: grupo que da vueltas."""
    s = sh.rec['P1'].v; u = lambda a, r: (x + r * math.cos(a), y + r * math.sin(a)); NE = (.022, .018, .027); k.disc(x - 3, y - 1, R + 1.5, (.012, .010, .015)); k.z += 1; k.disc(x, y, R, NE); k.z += 1; n = 40
    for r0, r1, m in ((R - 1, R - 7, 1.0), (R - 7, R - 19, .55), (R - 19, 86, .30)):
        for i in range(n): a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1.04) / n; c = (a + b) / 2; w = max(0, math.cos(c - 1.15)) ** 3; p = max(0, math.cos(c - 2.75)) ** 4; z = max(0, math.cos(c + 1.9)) ** 6; k.quad(u(a, r0), u(b, r0), u(b, r1), u(a, r1), tuple(min(1, q0 + m * (w * q1 + p * q2 + z * q3)) for q0, q1, q2, q3 in zip(NE, (.34, .27, .32), (.36, .030, .065), (.10, .085, .115))), step=0)
    k.z += 1; q = k.sub(gr=k.gr + [giro]); q.z = k.z
    for i in range(3):                                                         # rotulo de la goma: tres arcos de rayitas claras que corren
        for j in range(9): a = 2 * math.pi * i / 3 + .105 * j; d = (.055, .040, .062)[(i + j) % 3]; q.quad(u(a, R - 11.5), u(a + d, R - 11.5), u(a + d, R - 15.5), u(a, R - 15.5), (.44, .39, .43) if j < 6 else (.70, .09, .14), step=0, ch=s.ve(.58))
    k.z += 1; [k.disc(x + a, su + 3, 24, (.030, .025, .036), ry=5.5, step=0) for a in (-34, 34)]; k.z += 1; k.box(x - 62, su - 14, x + 62, su, (.011, .009, .014)); k.z += 1; [k.quad((x + a - 4, su), (x + a + 4, su), (x + a * .95 + 1.4, su + 9), (x + a * .95 - 1.4, su + 9), (.060, .050, .068), step=0) for a in range(-44, 46, 11)]
def llanta(sh, k, x, y, R, t0, t1, g, P, vueltas=1500, color=(1, .12, .23), extra=None):
    """rin de cinco brazos dobles: disco de freno con barrenos, mordaza quieta, brazos que giran, aro con la luz fija y dibujo de la llanta que corre."""
    s, L, T = P.v, P.L, P.T; r = extra or L.group(); c = s.punto(k, x, y, r); e = R / 90; u = lambda t, d, w=0: (x + e * (d * math.cos(t) - w * math.sin(t)), y + e * (d * math.sin(t) + w * math.cos(t))); n = 30; A_ = [2 * math.pi * i / n for i in range(n + 1)]; q = lambda: k.sub(gr=k.gr + [r]); k.disc(x, y, 89 * e, (.014, .012, .018)); v = q(); v.z = k.z + 1
    for i in range(22): a = 2 * math.pi * i / 22; v.quad(u(a, 80), u(a + .10, 81), u(a + .16, 90), u(a + .05, 90), (.050, .044, .055), step=0)                               # taquetes
    k.z = v.z + 1; k.disc(x, y, 77 * e, (.020, .017, .024)); k.disc(x, y, 54 * e, (.150, .132, .150)); k.disc(x, y, 51 * e, (.250, .222, .240)); k.disc(x, y, 30 * e, (.090, .078, .094)); v = q(); v.z = k.z + 1
    for i in range(18): a = 2 * math.pi * i / 18; v.disc(*u(a + .1 * (i % 3), 36 + 5.5 * (i % 3)), 1.7 * e, (.060, .052, .064), step=0)
    k.z = v.z + 1; an = lambda a, b, d0, d1, c_, m=5: [k.quad(u(a + (b - a) * i / m, d0), u(a + (b - a) * (i + 1) / m, d0), u(a + (b - a) * (i + 1) / m, d1), u(a + (b - a) * i / m, d1), c_, step=0) for i in range(m)]; an(-.62, .52, 33, 58, (.62, .070, .115)); k.z += 1; an(-.62, .52, 53, 58, (1, .30, .36)); s.luz(k, *u(-.05, 46), 22 * e, 34 * e, ROV, .20); v = q(); v.z = k.z + 1
    for i in range(5):
        for sg in (-1, 1): a = 2 * math.pi * i / 5 + .3 + sg * .16; b = 2 * math.pi * i / 5 + .3 + sg * .30; v.quad(u(a, 14, -4.8), u(b, 81, -6.4), u(b, 81, 6.4), u(a, 14, 4.8), (.150, .134, .156)); v.quad(u(a, 14, .6), u(b, 81, 1.2), u(b, 81, 5.6), u(a, 14, 4.2), (.52, .48, .52) if sg > 0 else (.34, .31, .34)); v.quad(u(a, 14, -4.6), u(b, 81, -6.2), u(b, 81, -5.0), u(a, 14, -3.8), (.27, .245, .275))
    k.z = v.z + 1
    for a, b in zip(A_, A_[1:]): w = .5 + .5 * math.sin((a + b) / 2 + .5); k.quad(u(a, 77), u(a, 84), u(b, 84), u(b, 77), mix((.075, .068, .084), (.66, .61, .66), w ** 1.8), step=0); k.quad(u(a, 84), u(a, 86.4), u(b, 86.4), u(b, 84), mix((.035, .032, .042), (.30, .27, .31), w), step=0)
    k.z += 1; k.disc(x, y, 18 * e, (.020, .017, .024)); k.disc(x, y, 14.8 * e, (.060, .050, .062)); v = q(); v.z = k.z + 1; [v.disc(*u(2 * math.pi * i / 5, 16.2), 1.3 * e, (.42, .38, .42), step=0) for i in range(5)]; k.z = v.z + 1; k._c(k.la.put(3623, x, y - .6 * e, .72 * e, .68 * e, None, **k._kw({})), color); s.luz(k, x, y, 30 * e, 28 * e, ROV, .42)
    d = (t1 - t0) * .42; T.rot(t0, r, c, vueltas * .22, d, 2, 1.7); T.rot(t0 + d, r, c, vueltas * .78, t1 - t0 - d + .02); return r
def cortina(sh, k, x, y, t0, t1, rnd, c=(.36, .30, .36)):
    """nube que se come la pantalla: cinco bolas grandes que salen de la llanta hacia todos lados y, detras de ellas, un velo liso que termina de cerrar los huecos. Con eso basta: cubre todo sin encimar decenas de humos."""
    L, T = sh.L, sh.T; h = L.group(); q = k.sub(gr=[h], ch=veladura(sh, .76)); q.z = k.z + 1; q.rect(0, 0, 900, 470, sc(c, .74)); T.alpha(.06, h, 0, 0); T.alpha(t1 - .27, h, 1, .22); T.toggle(.05, h, False); T.toggle(t1 - .28, h, True); k.z += 2
    for j, (u, v, r) in enumerate(((-60, -44, 104), (128, -22, 100), (-205, 6, 112), (34, 78, 116), (236, 66, 112))):
        i0 = len(L.new); g, cen = L.group(), L.group(); q = k.sub(gr=[g], z=k.z + 4 * j); o = k.la.put(GLOWS, x, y, .05, .05, (0, 0, 0), gr=k.gr + [g, cen]); o['135'] = '1'; humo_(sh, q, x, y, r, rnd, sc(c, rnd.uniform(.88, 1.12)), ligero=True, sombra=j == 3); nace(sh, i0, o, g, cen, t0 + j * .028, u - x, v - y, .50, 2.8, .97, t1, -(u - x) * .3)
    k.z += 20
def t_rueda(sh):
    """la llanta patina: la carroceria se agacha y rebota en su resorte, la llanta brinca y avienta agua hacia atras; el humo nace abajo, crece y tapa la pantalla justo cuando se pone el verde."""
    P = plato1(sh); L, T, s = sh.L, sh.T, P.v; t0, t1 = tq(51, 8), VER; l2, l3 = tq(51, 8), tq(51, 12); numero(sh, P, [P.parte('uno')], '2', -4.72, .06, 5.2, 1.5, l2 + .02, l3, charco=True); numero(sh, P, [P.parte('uno')], '1', -4.72, .06, 5.2, 1.5, l3, t1 + .1, charco=True); [T.toggle(t, P.rojo[i], True) for i, t in ((1, l2), (2, l3))]; k, C = capa1(sh, t0, t1); rnd = random.Random(4); g, cu, br = L.group(), L.group(), L.group(); ox, oy = 6, 2; x, y = 81 + ox, -29.5 + oy; RG = 112; su = y - 106; e = RG / .34
    # el asfalto bajo el coche: sombra que se deshace hacia afuera, la luz del otro lado que se cuela por debajo y brillos largos
    q = k.sub(gr=[g]); s.luz(q, 60, -146, 250, 26, (.004, .003, .006), .76); [s.luz(q, a, b, r, h, (.006, .005, .009), v) for a, b, r, h, v in ((-40, -100, 84, 44, .58), (-80, -74, 70, 26, .42), (-12, -84, 56, 54, .76))]; q.z += 1; q.poly([(-6, -40), (400, -40), (400, -170), (-6, -170)], (.012, .010, .016)); q.lin((160, -170), (400, -170), (160, -96), (.070, .058, .082)); q.z += 1; q.box(180, -101.5, 400, -97, (.22, .15, .20), ch=s.ve(.42)); q.z += 1
    for i in range(30): a = rnd.uniform(150, 390); b = -99 - 50 * rnd.random() ** 1.4; q.sub(gr=[g, s.rizos[i % 3]]).glow(a, b, rnd.uniform(4, 11) * (.6 + (-b - 90) / 90), rnd.uniform(7, 17), rnd.choice(((.40, .060, .11), (.20, .17, .22), (.62, .09, .15), (.32, .27, .34))), ch=s.ve(rnd.choice((.30, .42, .58))), step=0)
    k.z = q.z + 1; q = k.sub(gr=[g, cu]); u_ = lambda a, r: (x + r * math.cos(math.radians(a)), y + r * math.sin(math.radians(a))); [q.quad(u_(a, RG - 8), u_(a + 15.4, RG - 8), u_(a + 15.4, RG + 13), u_(a, RG + 13), (.011, .005, .010), step=0) for a in range(-33, 200, 15)]; q.z += 1; estampa(q, 'rueda', 'coche', ox, oy, 1.0, lz=P.lz, sel=lambda Q, c_, l: np.hypot(Q[..., 0].mean(1) - x, Q[..., 1].mean(1) - y) > RG + 1.5); k.z = q.z
    q = k.sub(gr=[g, br]); q.z = k.z + 1; giro = L.group(); caucho(sh, q, x, y, RG, su, g, giro); q.z += 1; llanta(sh, q, x, y, 90, t0, t1, g, P, extra=giro); k.z = q.z + 1
    q = k.sub(gr=[g, cu]); s.luz(q, -158 + ox, 82 + oy, 74, 40, ROV, .42); q.z = k.z + 1; [q.quad((a + ox, 126 + oy + b), (a + 46 + ox, 128 + oy + b), (a + 40 + ox, 121 + oy + b), (a - 4 + ox, 119 + oy + b), (1, .42, .50), ch=s.ve(.30), step=0) for a, b in ((-20, 0), (60, 2), (150, -2), (240, -8))]; k.z = q.z + 1
    # la suspension: con cada jalon la cola se hunde y rebota; la llanta brinca contra el piso
    for t, a in ((t0 + .01, -6.0), (l3, -4.4)): rebote(T, t, cu, a, per=.27, z=.20, n=3, hasta=t + .47)
    ralenti(sh, cu, t0 + .02, t1, .8, .06); ralenti(sh, br, t0 + .02, t1, 1.5, .078)
    # agua que la llanta arranca del piso y suelta por detras, siempre por la tangente: abanico cerrado de chorros, gotas gordas en arco y agua pulverizada
    F = Flujo(sh, s, t0, t1, M=12, paso=1 / 60); pr = lambda X, Y, Z: (x + e * X, su + e * Y, e)
    def suelta(v0, v1, f0, f1, dis=5):
        def f_(r): a = math.radians(r.uniform(f0, f1)); v = r.uniform(v0, v1); b = a - math.pi / 2 + math.radians(r.gauss(0, dis)); return (.335 * math.cos(a), max(.004, .322 + .335 * math.sin(a)), 0, v * math.cos(b), v * math.sin(b), 0)
        return f_
    TR = ((.92, .87, .96), (.80, .74, .86), (1, .62, .66), (1, .84, .66), (.66, .60, .72)); F.bruma(k, pr, suelta(3, 5, 236, 262), rnd, n=2, vida=1, r0=.05, r1=.24, c=(.46, .38, .46), op=(.42, .30, .20), gr=[g]); F.brota(k, pr, suelta(3.0, 5.6, 214, 250, 9), rnd, n=9, vida=2, obt=.011, w=(.006, .011), tono=TR, gr=[g], dura=.36)
    for t, a, v, n in ((t0 + .02, 148, 3.7, 26), (t0 + .11, 158, 2.9, 16), (t0 + .24, 151, 3.2, 14), (l3 + .01, 145, 3.8, 26), (l3 + .10, 156, 3.0, 16), (l3 + .22, 150, 3.1, 14)): chorro(T, L, s, k.sub(gr=[g]), t, x - 58, su + 5, a, v, e, rnd, n=n, d=.42, abre=.19, c=(.66, .56, .64), gota=.42)
    k.z += 2; humareda(sh, k, x - 96, -150 + oy, t0 - .16, -230, 96, 24, 62, .86, rnd, m=12, sp=.044, ab=90, op=.76, fin=.72, tf=t1, suave=True); humareda(sh, k, x - 30, -152 + oy, t0 - .06, -90, 30, 14, 40, .66, rnd, m=7, sp=.062, ab=70, op=.76, fin=.62, tf=t1, suave=True)
    F.brota(k, pr, suelta(4.5, 11, 232, 268, 4.5), rnd, n=54, vida=1, obt=.016, w=(.0032, .0070), tono=TR, gr=[g], dura=.062); cortina(sh, k, x - 50, -150 + oy, t1 - .46, t1, rnd)
    T.shake(t0, 1.8, t1 - t0); rt = sh.macro([('pulse', P.lz.r, 1.7, .04, .30)]); [sh.fire(tq(51, a) + .01, rt) for a in (8, 12)]
# ---------------------------------------------------------------- 52.8: salen coleando
def pelicula(sh, P, g, e, q, t0, t1, orden, extra=None, lz=None, clases=None):
    """los dibujos del coche en 3D, uno a la vez, puestos en una tira; entre dibujo y dibujo el coche crece o se encoge y se corre sin saltos, a golpes de 1/60 s (ver golpes)."""
    L, T, f_ = sh.L, sh.T, P.f; J = [v for v in json.load(open(HERE + '/malla/arranque.json'))[e][q]]; n = len(J); D = malla_('arranque'); GG, Q, ts = [], [], []; fin = None
    for i, (t, x, z) in enumerate(J):
        nom = f'{e}{q}{i:02d}'
        if len(D[nom][0]) < 12: fin = t0 + t; break
        u_ = (t1 - t0 - t) / (t - J[i - 1][0]) if e == 'A' and i else 1; t2, x2, z2 = J[i + 1] if i + 1 < n else (t1 - t0, x + (x - J[i - 1][1]) * .6, z + (z - J[i - 1][2]) * u_); h = L.group(); i0 = len(L.new); GG.append((h, t, x, z)); np_ = len(P.piezas); (estampa(P.tinta(None, 1, [g, h], orden=6905), 'reflejo', nom, 0, 0, lz=lz or P.lz, clases=clases, amin=.4) if nom in malla_('reflejo') else None); k = P.tinta(None, 4, [g, h], orden=orden(z) if callable(orden) else orden); P.turno.update({p: (e, q, P.piezas[p][0], (z > 3.4 or e == 'B')) for p in range(np_, len(P.piezas))}); (extra(k, nom, x, z, i, 0) if extra else None); k.z += 1; estampa(k, 'arranque', nom, 0, 0, lz=lz or P.lz, clases=clases, orden=False, gan=1 - .24 * min(1, max(0, 3.2 - z) / 1.3) if e + q == 'Ar' else 1); (extra(k, nom, x, z, i, 1) if extra else None)
        if e == 'A' and z < 3.2: z, z2 = z + 2, z2 + 2                      # ya pasa a nuestro lado: lo que marca el paso es su parte de atras
        z2 = max(.35, z2); d = min(t0 + t2, t1) - t0 - t; golpes(T, P.v, k, h, (f_ * x / z, -f_ * P.H / z), (f_ * x2 / z2, -f_ * P.H / z2), z / z2, t0 + t, d, i + 1 == n); Q.append([o for o in L.new[i0:] if o['1'] not in TRIG]); ts.append(t0 + t)
    cinta(T, L, Q, ts); (T.toggle(fin, GG[-1][0], False) if fin and fin < t1 - .02 else None); return GG
def estela(P, g, q, t0, t1, rnd, H=1.30, tt=(-.34, -.20, -.08, .04, .13, .23, .35, .50), dur=.66):
    """humo que cada coche deja a su paso: bolas bajas en las dos llantas de atras, que se quedan en su lugar, se abren y se deshacen."""
    sh, s, L, T = P.sh, P.v, P.L, P.T; J = json.load(open(HERE + '/malla/arranque.json'))['B'][q]; f_ = P.f
    for j, t in enumerate(tt):
        x, z = [float(np.interp(max(0, t), [v[0] for v in J], [v[i] for v in J])) for i in (1, 2)]; z -= .55; e = f_ / z; i0 = len(L.new); h, cen = L.group(), L.group(); k = P.tinta(None, 4, [g, h], orden=z - .1); b = -f_ * H / z; o = k.la.put(GLOWS, f_ * x / z, b, .05, .05, (0, 0, 0), gr=k.gr + [cen]); o['135'] = '1'; f0 = min(1.05, max(.45, 1 - t * 1.1))
        for sg in (-1, 1): X = f_ * (x + sg * .92) / z; r = .62 * e * f0; j % 2 and s.luz(k, X + sg * r * .3, b + r * .5, r * 1.9, r * 1.1, (.34, .29, .35), .30); humo_(sh, k, X + sg * .14 * r, b + .40 * r, r * 1.06, rnd, (.40, .345, .41), .92, .72, ligero=True, sombra=j % 2 == 0); k.z += 4
        a = t0 + t; nace(sh, i0, o, h, cen, a, 0, .10 * e, dur, 2.6, .35, t1)
def t_sale(sh):
    """la salida vista de atras: humo, llantas pintando el asfalto, los dos coches coleando hacia el arco con el semaforo en verde."""
    P = plato1(sh); L, T, s = sh.L, sh.T, P.v; t0, t1 = tq(52, 8), tq(53); g = P.parte('sale'); rnd = random.Random(6); H = 1.30; F = [L.group() for _ in range(2)]; turnos(s, F, 4 / 60, t0, t1); li = L.group(); turnos(s, [li, L.group()], .19, t0, t1)
    def extra(k, nom, x, z, i, enc):
        t, c, l = malla_('arranque')[nom]; e = P.f / z; X, b = P.f * x / z, -P.f * H / z; w = 1.0 * e
        Q = t[l == 1].reshape(-1, 2); a0, a1, y_ = Q[:, 0].min(), Q[:, 0].max(), Q[:, 1].mean()
        if not enc: huella(P, k, X - w, X + w, b, .10 * e); [columna(s, k, u, b - .04 * e, .15 * e, 1.0 * e, ROV, random.Random(7), n=6) for u in (a0 + .16 * e, a1 - .16 * e)]; return
        k.z += 1; ES = cola3(s, k, 'arranque/' + nom, P.lz, li)
        [s.luz(k, u, y_, .52 * e, .30 * e, ROV, .42) for u in (a0 + .1 * e, a1 - .1 * e)]; s.luz(k, (a0 + a1) / 2, y_, .9 * e, .26 * e, ROV, .30)
        if ES and (i < 4 or nom[1] == 'r'): r = det_('arranque/' + nom)['m']; k.z += 1; nitro3(s, k, ES, (.13 if i < 4 else .16) * r, F, (0, 0), -H * r, azul=i > 3, ligero=True, columnas=False)
    for q, o in (('r', 5.1), ('n', 3.9)): pelicula(sh, P, g, 'B', q, t0, t1, o, extra)
    # marcas de llanta que se van pintando, humo que se queda y llamas en el cambio
    for q, x0, sg in (('n', -1.75, 1), ('r', 1.72, -1)):
        Z = (3.2, 4.4, 5.9, 7.8, 10.4, 14, 19, 26); J = json.load(open(HERE + '/malla/arranque.json'))['B'][q]
        for j, (a, b) in enumerate(zip(Z, Z[1:])):
            h = L.group(); i0 = len(L.new); k = P.tinta(None, 1, [g, h], orden=40); wv = lambda z: x0 + sg * .10 * math.sin(z * 1.1); pt = lambda x, z: (P.f * x / z, -P.f * H / z); [k.quad(pt(wv(a) + d - .13, a), pt(wv(a) + d + .13, a), pt(wv(b) + d + .13, b), pt(wv(b) + d - .13, b), (.006, .005, .008), ch=s.ve(.76), step=0) for d in (-.80, .80)]; ta = next((t for t, x, z in J if z > a), None); (aparta(T, L, i0, h, t0 + ta if ta is not None else 160) if a > J[0][2] else None)
    for q, sg in (('n', 1), ('r', -1)): estela(P, g, q, t0, t1, rnd)
    JB = json.load(open(HERE + '/malla/arranque.json'))['B']; ks = P.tinta(None, 5, [g], orden=1.9)       # el agua que levantan las llantas traseras viene hacia la camara
    for q in 'nr':
        for i, d in enumerate((.02, .09, .17, .26, .36, .48)):
            x, z = [float(np.interp(d, [v[0] for v in JB[q]], [v[j] for v in JB[q]])) for j in (1, 2)]; lado = (-1, 1)[i % 2]; e = P.f / max(2.2, z - 1.4); chorro(T, L, s, ks, t0 + d, (x + lado * .92) * e, -H * e, 90 - lado * rnd.uniform(8, 44), rnd.uniform(3.4, 4.8), e, rnd, n=16, d=.40, abre=.36)
    k = P.tinta(None, 5, [g], orden=2)
    for i in range(16): h = L.group(); x, y = rnd.uniform(-330, 330), rnd.uniform(-140, -40); q = k.sub(gr=k.gr + [h]); cv.hoja(q, x, y, rnd.uniform(4, 8), rnd.uniform(0, 180), rnd.choice(((.50, .33, .12), (.42, .27, .09), (.70, .10, .16), (.80, .74, .74))), w=.5); T.move(t0 + .02, h, (90 + rnd.uniform(0, 160)) * (1 if x > 0 else -1), rnd.uniform(30, 150), t1 - t0 - .04, 3, 1.6); T.rot(t0 + .02, h, None, rnd.uniform(300, 800) * rnd.choice((-1, 1)), t1 - t0 - .04, 3, 1.4)
    vz = L.group(); G = [L.group() for _ in range(3)]; k = P.tinta(None, 5, [g, vz], orden=1.5)
    for i in range(30): a = rnd.uniform(0, 6.28); a = a if abs(math.sin(a)) < .93 else a + .5; u, v = math.cos(a), math.sin(a) * .62; d = rnd.uniform(130, 250); e = d * rnd.uniform(1.2, 1.55); w = rnd.uniform(.0022, .0048); k.sub(gr=k.gr + [G[i % 3]]).tri((u * d, v * d), (u * e - v * e * w, v * e + u * e * w), (u * e + v * e * w, v * e - u * e * w), rnd.choice(((.92, .88, .95), (1, .82, .62), (1, .50, .55))), ch=s.ve(rnd.choice((.30, .42))), step=0)
    turnos(s, G, .15, t0 + .36, t1); T.alpha(.06, vz, 0, 0); T.alpha(t0 + .40, vz, 1, .22)
    T.shake(t0, 3.0, .30); T.shake(t0 + .32, 1.4, .5); c, T_, BR = P.juez; [T.rot(t0 + .02, b, cen, sg * d, .20, 13, 1) for b, cen, sg in BR for d in (26,)]; [T.rot(t0 + .30, b, cen, -sg * 40, .22, 13, 1) for b, cen, sg in BR]; T.rot(t0 + .22, c, T_, 5, .14, 3, 2); T.rot(t0 + .40, c, T_, -5, .30, 13, 1)
# ---------------------------------------------------------------- 52.0: arrancan hacia la camara
def marshal(sh, P, g, X, z, t0, r_, n_):
    """el que da la salida, de espaldas y a contraluz, entre los dos coches: baja las banderas de golpe y el viento de cada coche lo sacude."""
    L, T, s = sh.L, sh.T, P.v; k = P.tinta(z, 4, [g], exacto=True, orden=z); e = P.u(z); x, y = P.P(X, 0, z); m = lambda a, b: (x + a * e, y + b * e); c = L.group(); huella(P, k, x - .32 * e, x + .32 * e, y, 6); k = k.sub(gr=k.gr + [c]); T_ = s.punto(k, *m(0, 0), c); R, D, PN, LU = (.34, .036, .072), (.150, .018, .036), (.026, .022, .032), (.96, .84, .84)
    for sg in (-1, 1):                                                       # botas, piernas y canto de luz de los faros
        k.poly([m(sg * .08, 0), m(sg * .27, 0), m(sg * .25, .12), m(sg * .10, .14)], (.012, .010, .015)); k.poly([m(sg * .10, .10), m(sg * .24, .10), m(sg * .23, .50), m(sg * .24, .92), m(sg * .01, .92), m(sg * .09, .50)], PN); k.quad(m(sg * .15, .12), m(sg * .19, .12), m(sg * .16, .88), m(sg * .11, .88), (.052, .044, .060)); k.quad(m(sg * .225, .12), m(sg * .245, .12), m(sg * .245, .90), m(sg * .215, .50), sc(LU, .62)); k.quad(m(sg * .095, .14), m(sg * .115, .14), m(sg * .035, .84), m(sg * .012, .88), sc(LU, .40))
    fa = L.group(); q = k.sub(gr=k.gr + [fa]); cf = s.punto(k, *m(0, 1.0), c, fa); q.z = k.z + 1; q.poly([m(-.27, .74), m(.27, .74), m(.24, 1.02), m(-.24, 1.02)], D); q.quad(m(-.10, .75), m(.02, .74), m(.01, 1.0), m(-.06, 1.0), sc(R, .75)); q.quad(m(-.27, .74), m(.27, .74), m(.265, .765), m(-.265, .765), sc(LU, .5)); k.z = q.z                 # faldon de la chamarra
    k.poly([m(-.24, .96), m(.24, .96), m(.29, 1.36), m(.22, 1.50), m(.08, 1.56), m(-.08, 1.56), m(-.22, 1.50), m(-.29, 1.36)], R)
    for A_, v in ((((-.24, .96), (-.06, .96), (-.12, 1.52), (-.29, 1.36)), .60), (((.10, .96), (.24, .96), (.29, 1.36), (.14, 1.50)), 1.30), (((-.06, .96), (.10, .96), (.02, 1.26)), .82), (((-.22, 1.50), (-.08, 1.56), (.02, 1.30), (-.12, 1.36)), 1.12)): k.poly([m(*p) for p in A_], sc(R, v))
    k.quad(m(-.245, 1.02), m(.245, 1.02), m(.255, 1.085), m(-.255, 1.085), (.78, .72, .66)); k.quad(m(-.245, 1.045), m(.245, 1.045), m(.25, 1.06), m(-.25, 1.06), (1, .97, .92)); texto(k, 'MIZ', *m(0, 1.285), .15 * e, .022 * e, (.92, .86, .84)); [k.line(*m(sg * .245, 1.0), *m(sg * .292, 1.36), .016 * e, LU) for sg in (-1, 1)]; [k.line(*m(sg * .292, 1.36), *m(sg * .22, 1.51), .018 * e, LU, step=0) for sg in (-1, 1)]
    k.box(*m(-.065, 1.52), *m(.065, 1.62), (.11, .070, .062)); k.disc(*m(0, 1.73), .118 * e, (.12, .078, .068), ry=.140 * e); k.disc(*m(0, 1.765), .126 * e, PN, ry=.118 * e); k.quad(m(-.12, 1.70), m(.12, 1.70), m(.12, 1.735), m(-.12, 1.735), (.050, .042, .058)); k.path([m(.13 * math.cos(a), 1.765 + .135 * math.sin(a)) for a in [math.pi * i / 8 for i in range(9)]], .020 * e, sc(LU, .8)); [k.disc(*m(sg * .125, 1.70), .042 * e, (.045, .038, .052), ry=.062 * e) for sg in (-1, 1)]; [k.disc(*m(sg * .14, 1.70), .018 * e, sc(LU, .8), ry=.05 * e) for sg in (-1, 1)]
    for sg in (-1, 1):
        b = L.group(); cen = s.punto(k, *m(sg * .25, 1.42), c, b); q = k.sub(gr=k.gr + [b]); q.z = k.z + 1; H_, E_, S_ = m(sg * .50, 2.02), m(sg * .46, 1.68), m(sg * .24, 1.42); q.line(*S_, *E_, .135 * e, sc(R, .72)); q.line(*E_, *H_, .110 * e, sc(R, .92)); q.disc(*E_, .062 * e, sc(R, .82)); q.disc(*H_, .060 * e, (.10, .070, .062)); u = lambda a, v: m(sg * (.50 + a), 2.02 + v); q.line(*u(-.02, -.10), *u(.12, .86), .026 * e, (.70, .64, .68)); q.line(*m(sg * .33, 1.40), *m(sg * .53, 1.70), .014 * e, LU); q.line(*m(sg * .53, 1.70), *m(sg * .555, 2.0), .014 * e, LU, step=0); nx, ny = 5, 4; w = .135
        for i in range(nx):
            o = q.sub(gr=q.gr + [s.fl[i % 3]]); o.z = q.z + 1; o.quad(u(.12 + w * i, .88 - .03 * i), u(.12 + w * (i + 1) + .006, .88 - .03 * (i + 1)), u(.04 + w * (i + 1) + .006, .88 - .03 * (i + 1) - .50), u(.04 + w * i, .88 - .03 * i - .50), sc((.88, .83, .84), (1, .78, .92, .70, .86)[i])); [o.quad(*[u(.12 + w * (i + d) - .08 * (j + v) / ny, .88 - .03 * (i + d) - .50 * (j + v) / ny) for d, v in ((0, 0), (1, 0), (1, 1), (0, 1))], (.022, .019, .027), step=0, zo=o.z + 1) for j in range(ny) if (i + j) % 2]
        k.z = q.z + 3; T.rot(t0 + .01, b, cen, sg * 128, .17, 2, 1.8); T.rot(t0 + .19, b, cen, -sg * 16, .16, 13, 1); T.rot((r_ if sg < 0 else n_) - .06, b, cen, -sg * 46, .13, 3, 2); T.rot((r_ if sg < 0 else n_) + .08, b, cen, sg * 22, .12, 13, 1)
    for t, a in ((r_, -1), (n_, 1)): T.rot(t - .05, c, T_, 5 * a, .08, 3, 2); T.rot(t + .04, c, T_, -5 * a, .14, 13, 1); T.rot(t - .07, fa, cf, 26 * a, .09, 3, 2); T.rot(t + .03, fa, cf, -26 * a, .14, 13, 1)
def rafaga(P, g, sg, t, dur=.15, k=None, cen=None):
    """lo que se siente cuando un coche pasa pegado a la camara: rayas de velocidad y una cortina de agua."""
    s, L, T = P.v, P.L, P.T; rnd = random.Random(40 + sg); h, w = L.group(), L.group(); k0 = k; i0 = len(L.new); k = P.tinta(None, 5, [g, h], orden=1.2) if k0 is None else k0.sub(gr=[h]); ch_ = s.punto(k, 0, 0, h)
    for i in range(16): a = math.radians(rnd.uniform(-34, 40)); u, v = sg * math.cos(a), math.sin(a); r0 = rnd.uniform(70, 170); r1 = r0 * rnd.uniform(1.5, 2.2); q = rnd.uniform(.006, .013); k.quad((u * r0 - v * r0 * q * .3, v * r0 + u * r0 * q * .3), (u * r1 - v * r1 * q, v * r1 + u * r1 * q), (u * r1 + v * r1 * q, v * r1 - u * r1 * q), (u * r0 + v * r0 * q * .3, v * r0 - u * r0 * q * .3), rnd.choice(((.92, .88, .94), (1, .40, .46), (1, .82, .62), (.70, .64, .74))), ch=s.ve(rnd.choice((.30, .42))), step=0)
    aparta(T, L, i0, h, t); T.scale(t, h, ch_, 2.3, 2.3, dur, 2, 1.5); T.toggle(t + dur, h, False); i0 = len(L.new); k = P.tinta(None, 5, [g, w], orden=1.1) if k0 is None else k0.sub(gr=[w]); x, y = sg * 170, -92; c = s.punto(k, x, y, w); oc = L.new[-1]
    [s.luz(k, x + sg * a, y + b, r * 1.5, r, (.60, .54, .64), v) for a, b, r, v in ((-6, 8, 34, .42), (24, 20, 46, .42), (62, 44, 54, .30), (104, 70, 50, .30), (70, 8, 60, .20))]; k.z += 1
    for i in range(22): a = math.radians(6 + 3.3 * i + rnd.uniform(-3, 3)); d = rnd.uniform(56, 132) * (1.08 - .010 * i); w_ = math.radians(rnd.uniform(.7, 1.9)); r0 = d * rnd.uniform(.10, .45); k.tri((x + sg * r0 * math.cos(a), y + r0 * math.sin(a)), (x + sg * d * math.cos(a - w_), y + d * math.sin(a - w_)), (x + sg * d * .92 * math.cos(a + w_), y + d * .92 * math.sin(a + w_)), rnd.choice(((.72, .66, .76), (.56, .50, .60), (.88, .82, .92), (.66, .34, .40))), ch=s.ve(rnd.choice((.30, .42))), step=0)
    k.z += 1
    for i in range(44): a = math.radians(rnd.uniform(4, 80)); d = 134 * rnd.random() ** .6; u, v = x + sg * d * math.cos(a), y + d * math.sin(a); l = rnd.uniform(.6, 1.7); k.disc(u, v, l, rnd.choice(((.94, .90, .97), (.78, .72, .82), (1, .70, .72))), ry=l * rnd.uniform(.8, 1.4), ch=s.ve(rnd.choice((.58, .76))), step=0)
    nace(P.sh, i0, oc, w, c, t, sg * 96, 30, .30, 2, .27, None, hasta=2.16, rm=1.4)
def t_arranca(sh):
    """luz verde: los coches se agachan, patinan echando humo, agarran y pasan volando a los dos lados de la camara."""
    P = plato2(sh); L, T, s = sh.L, sh.T, P.v; t0, t1 = VER, tq(52, 8); g = P.parte('arranca'); rnd = random.Random(16); H = .46; J = json.load(open(HERE + '/malla/arranque.json'))['A']; cruza = lambda q, z: t0 + float(np.interp(-z, [-v[2] for v in J[q]], [v[0] for v in J[q]])); fa = L.channel(red(1.8)); BL = (.96, .93, 1)
    def extra(k, nom, x, z, i, enc):
        sg, zr = (1 if x > 0 else -1), z + 2.3; za = P.f * H / 172; xi = abs(x) - .93; zn, zf = max(z - 1.75, xi * P.f / 390), z + 1.75
        if z < 3.4 and not enc and zf > zn + .05: k.quad(*[(P.f * sg * xi / v, P.f * y / v) for v, y in ((zn, -.30), (zf, -.30), (zf, .24), (zn, .24))], (.008, .006, .010)); k.z += 1      # el hueco de las llantas es oscuro, no se ve la calle a traves
        if z < 2.6:                                                   # el costado, a un palmo de la camara: sombra corrida en el piso
            if not enc and zr > za + .1: k.quad(*[(P.f * sg * (abs(x) + d) / v, -P.f * H / v) for v, d in ((za, .3), (za, -1.16), (zr, -1.12), (zr, .3))], (.006, .005, .009), ch=s.ve(.76))
            if z < 1.9: return
        e = P.f / z; X_, b = P.f * x / z, -P.f * H / z; w = 1.0 * e; F = extra.F.setdefault(nom, sorted(focos('arranque', nom, (4, 5), .60, junta=.12 * e, amin=.0012 * e * e), key=lambda q: -q[2])[:2])
        if not enc:
            huella(P, k, X_ - w * 1.05, X_ + w * 1.05, b + .02 * e, .12 * e); s.luz(k, X_, b - .34 * e, 1.05 * e, .42 * e, (.52, .055, .085) if nom[1] == 'r' else (.22, .19, .25), .12)
            for u, v, a, l in F: columna(s, k, u, b - .02 * e, .17 * e, 1.05 * e, BL, random.Random(7), n=6)
            return
        k.z += 1; frente3(s, k, 'arranque/' + nom, P.lz, fase=(-z / 6.6) % 1)
        for u, v, a, l in F:
            r = min(84, .56 * e); s.luz(k, u, v, r * 2.1, r * 1.3, BL, .20); s.luz(k, u, v, r * 1.05, r * .62, BL, .42); s.luz(k, u, v, r * .5, r * .3, (1, 1, 1), .58); k.z += 1; k.quad((u - r * 3.0, v), (u, v + .014 * e), (u + r * 3.0, v), (u, v - .014 * e), BL, ch=s.ve(.30))
    extra.F = {}
    for q in 'rn': pelicula(sh, P, g, 'A', q, t0, t1, lambda z: max(z, 1.2), extra, clases={4: fa, 5: fa})
    # humo de las llantas de atras: queda detras de los coches, tenido de rojo por los pilotos
    for z, X, dx, r1, c in ((9.0, -2.25, -64, 62, (.42, .30, .36)), (9.0, -.40, 6, 48, (.42, .25, .31)), (9.6, 1.30, -8, 46, (.40, .26, .32)), (9.6, 3.05, 70, 62, (.40, .31, .38))): k = P.tinta(None, 4, [g], orden=z); humareda(sh, k, P.f * X / z, -P.f * H / z - 3, t0 - .12, dx, 54, 16, r1, .95, rnd, m=6, sp=.058, ab=30, op=.76, c=c, fin=.70, tf=t1, suave=True, ligero=r1 < 60)
    T.move(t0, P.logo, -15, 0, 0)                                                # el logo de la pantalla se corre para que la cabeza no tape la Z
    # el humo de la toma anterior se abre como un telon
    k0 = P.tinta(None, 5, [g], orden=1.0)
    for sg in (-1, 1):
        h = L.group(); k = k0.sub(gr=k0.gr + [h]); k.z = k0.z
        for j, (a, b, r) in enumerate(((40, -40, 74), (120, 10, 84), (200, -46, 78), (96, 74, 62), (200, 66, 70))): humo_(sh, k, sg * a, b, r * 1.15, rnd, (.36, .30, .36), 1.3, ligero=True, sombra=j == 1)
        k0.z = k.z; T.move(t0, h, sg * 330, 20, .34, 3, 1.8); T.alpha(t0 + .08, h, 0, .24); T.toggle(t0 + .34, h, False)
    r_, n_ = cruza('r', 3.4), cruza('n', 3.4); marshal(sh, P, g, .43, 3.4, t0, r_, n_); rafaga(P, g, -1, t0 + .69); rafaga(P, g, 1, t0 + .84)
    # agua: patinando sale a chorros por detras; ya con agarre, las llantas de adelante la abren hacia los lados. Cada chorro cae como cae el agua, en metros
    zt = lambda q, t: float(np.interp(t, [v[0] for v in J[q]], [v[2] for v in J[q]])); xt = lambda q, t: float(np.interp(t, [v[0] for v in J[q]], [v[1] for v in J[q]])); kd, kf = P.tinta(None, 4, [g], orden=8.6), P.tinta(None, 5, [g], orden=1.6)
    for q, sg in (('r', -1), ('n', 1)):
        for d in (.03, .12, .21, .30): z = zt(q, d) + 1.4; e = P.f / z; chorro(T, L, s, kd, t0 + d, (xt(q, d) + sg * 1.0) * e, -H * e, 90 - sg * rnd.uniform(30, 56), rnd.uniform(4.4, 6.0), e, rnd, n=14, d=.42)
        for z in (3.9, 3.35, 2.8):
            ta = cruza(q, z) - t0; zf = z - 1.35; e = P.f / zf
            for lado in (-1, 1): x = xt(q, ta) + lado * 1.02; chorro(T, L, s, kf, t0 + ta, x * e, -H * e + 2, 90 - lado * rnd.uniform(46, 66), rnd.uniform(2.6, 3.6), e, rnd, n=16, d=.30, abre=.30)
    kl = P.tinta(None, 5, [g], orden=.6); lente(sh, s, kl, t0 + .75, t1, random.Random(11), n=5, zona=((-335, -70), (-116, 122))); lente(sh, s, kl, t0 + .88, t1, random.Random(13), n=5, zona=((60, 335), (-116, 122)), r=(1.8, 5))
    # resplandor verde del semaforo, que queda detras de la camara
    v = L.group(); k = P.tinta(None, 5, [g, v], orden=.9); s.luz(k, 0, 150, 420, 120, (.14, .86, .44), .20); s.luz(k, 0, -120, 300, 60, (.14, .80, .42), .20); T.alpha(t0 + .10, v, 0, .55)
    # hojas y papeles que levanta el aire
    k = P.tinta(None, 5, [g], orden=2)
    for i in range(14): h = L.group(); x, y = rnd.uniform(-300, 300), rnd.uniform(-110, -20); q = k.sub(gr=k.gr + [h]); cv.hoja(q, x, y, rnd.uniform(3, 7), rnd.uniform(0, 180), rnd.choice(((.50, .33, .12), (.42, .27, .09), (.70, .10, .16), (.80, .74, .74))), w=.5); T.move(t0 + .26, h, (60 + rnd.uniform(0, 150)) * (1 if x > 0 else -1), rnd.uniform(30, 150), t1 - t0 - .30, 2, 1.5); T.rot(t0 + .26, h, None, rnd.uniform(300, 700) * rnd.choice((-1, 1)), t1 - t0 - .30, 2, 1.4)
    T.shake(t0, 2.6, .24); T.shake(t0 + .25, 1.0, .40); T.shake(r_, 3.2, .22); T.shake(n_, 4.0, t1 - n_ - .02); rt = sh.macro([('pulse', P.lz.r, 1.8, .05, .40), ('pulse', P.lz.c, 1.25, .05, .40), ('pulse', P.lz.b, 1.3, .05, .30)]); sh.fire(t0 + .01, rt)
def verde(sh):
    """el semaforo cambia a verde y toda la recta lo siente."""
    P = plato1(sh); T = sh.T; [T.toggle(VER - .01, g, False) for g in P.rojo]; T.toggle(VER - .01, P.verde, True)
def recuerdo(sh):
    """la salida vuelve como recuerdo detras del juego (131.4-133.3 s): la misma recta en version ligera, las luces en cada tiempo y los coches que arrancan con el verde. Un velo oscuro lo deja atras para que se lean los bloques.
    Este escenario si va con la camara del juego: un Move pegado al avance del jugador, que cuesta una pasada por cuadro."""
    (a, b), tg = RECUERDO, tq(69, 12); L, T = sh.L, sh.T; P = sh.rec['PR'] = Plato(sh, a, vp=(4, -30), vida=Vida(sh, [RECUERDO], sh.rec['lz']), H=.80); s = P.v
    P.ralo = .62; base(P, a, b, partes=RECTA_R); [T.toggle(.06, g, False) for g in P.rojo + [P.verde]]; P.linea = {n: coche_linea(sh, P, None, n, x, amin=5)[1] for n, x in (('azul', -1.66), ('rojo', 1.70))}; juez(sh, P); V = s.comp('escape', 2)
    for n, x in (('p1', -3.6), ('p2', 3.7)): k = P.tinta(4.4, 4, exacto=True, orden=4.4); u, v = P.P(x, 0, 4.4); huella(P, k, u - 13, u + 13, v, 5); estampa(k, 'salida', n, u - (-255, 271)[n == 'p2'], v + 94, 1.0, lz=P.lz, amin=4)
    for x in (-1.66, 1.70):                                                    # humo de los escapes: dos bocanadas que se turnan
        X, v = P.P(x, 0, 3.5)
        for i, d in enumerate((-64, 58)): q = P.tinta(3.5, 4, [V[i]], exacto=True, orden=3.3); [s.luz(q, X + d + c, v + 20 + e_, 30 * r, 21 * r, (.38, .32, .39), .42) for c, e_, r in ((0, 0, 1), (12, 9, .74), (-13, 6, .66))]
    s.bucle(BEAT * 2, [(BEAT * i + d, q, kv) for i, g in enumerate(V) for d, q, kv in ((0, 1007, alf_(g, 1, .14)), (.01, 901, mov_(g, 0, 10, .80, 3)), (.46, 1007, alf_(g, 0, .34)), (.83, 901, mov_(g, 0, -10, 0, 0)))]); T.alpha(.06, V[1], 0, 0)
    k = P.tinta(None, 5, orden=.5); k.box(-470, -270, 470, 340, (.012, .009, .016), ch=s.ve(.42)); rnd = random.Random(69)
    [T.toggle(a - .10 if not i else tq(69, 4 * i), q, True) for i, q in enumerate(P.rojo)]; [T.toggle(tg, q, False) for q in P.rojo]; T.toggle(tg, P.verde, True)
    for n, c in P.linea.items(): golpes(T, s, P.k, c, (100, 0), (100 / 2.7, 0), 1 / 2.7, tg + .03 * (n == 'azul'), b - tg - .05, True, lambda u: u ** 1.7)
    [T.toggle(tg + .05, g, False) for g in V]
    h = L.group(); q = P.tinta(3.5, 4, [h], exacto=True, orden=3.2); e = P.u(3.5); T.toggle(.06, h, False); T.alpha(a, h, 0); T.toggle(tg, h, True); T.alpha(tg + .01, h, 1, .16); T.move(tg, h, 0, .16 * e, b - tg, 3, 2)
    for X in (-2.3, -1.0, 1.05, 2.4): u, v = P.P(X, 0, 3.5); humo_(sh, q, u, v + .30 * e, .62 * e, rnd, (.38, .30, .36), .9, ligero=True)
    for r, cen, sg in P.juez[2]: T.rot(tq(69, 4), r, cen, -sg * 62, .22, 3, 2); T.rot(tq(69, 8), r, cen, -sg * 64, .20, 3, 2); T.rot(tg - .02, r, cen, sg * 118, .16, 2, 2)
    T.shake(tg, 2.0, .30); P.cierra(); P.filma(a, b, [(a, 0, .80, 1, 4, -30)], zoom=False); print('recuerdo: niveles', P.niveles, 'objetos', P.n)
def rodaje(sh):
    """filma en orden lo que se preparo en cada escenario y pone en marcha su vida."""
    for n in LUGAR:
        if n not in sh.rec: continue
        P = sh.rec[n]; P.cierra()
        for a, b, K, con, cor in P.K: P.filma(a, b, K, sin=sin_(P, *con), corre=cor)
        print('escenario', n, 'niveles', P.niveles, 'objetos', P.n, 'enlazadas', P.enlazadas)
def prueba3(sh): t_frente(sh); t_tras(sh); t_pista(sh); t_mujer(sh); t_cabina(sh); t_salida(sh); juez(sh); t_rueda(sh); t_arranca(sh); t_sale(sh); verde(sh); rodaje(sh)
def prueba4(sh): t_frente(sh); t_arranca(sh); rodaje(sh)
