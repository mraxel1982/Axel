"""Piezas de la ciudad de noche, siempre de borde nitido: torres, farolas, rayas, letreros, porticos, luna de vinilo."""
from via import *
K0, K1, NAVY, STEEL = (.002, .004, .014), (.005, .010, .036), (.009, .020, .080), (.018, .050, .200)
ICEC, AZC, BLC, CYC, PKC, WRM = (.80, .92, 1), (.16, .46, 1), (.05, .20, .90), (.18, .74, 1), (1, .16, .46), (1, .70, .42)
def sc(c, k): return tuple(v * k for v in c)
class Luces:
    """canales de luz de una escena: ventanas en 3 ritmos, letreros, farolas, reflejos, pilotos."""
    def __init__(s, L, n=3): s.w = [L.channel(red(1)) for _ in range(n)]; s.sg, s.lp, s.rf, s.tl, s.hl = (L.channel(red(1)) for _ in range(5))
def torre(k, V, sd, x0, W, H, rnd, lz, z=0, R=1.20, side=True):
    """torre junto a la calle: fachada de frente, costado que da a la calle, ventanas en tiras o celdas y remate."""
    P = V.P; a, b = P(sd * x0, 0), P(sd * (x0 + W), H); k.z = z; body = mix(K1, NAVY, rnd.uniform(.35, 1)); C_ = .28; ym = a[1] + (b[1] - a[1]) * C_; k.box(a[0], a[1], b[0], ym, body); k.box(a[0], ym - .1, b[0], b[1], body, step=0)   # en dos alturas: al pasar cerca, el centro de una pieza entera quedaria muy por encima de la pantalla
    if side: cs = sc(STEEL, rnd.uniform(.55, 1)); [k.poly([P(sd * x0, h0, 1), P(sd * x0, h0, R), P(sd * x0, h1, R), P(sd * x0, h1, 1)], cs, step=1 - i) for i, (h0, h1) in enumerate(((0, H * C_), (H * C_ - .01, H)))]
    u = V.n(1); st = rnd.choice(['fila', 'fila', 'col', 'celda']); cx = (a[0] + b[0]) / 2; w = V.n(W)
    if st == 'fila':
        n = max(3, min(8, int(H / 6)))
        for i in range(n):
            y = V.P(0, 5 + (H - 8) * (i + .5) / n)[1]; r = rnd.random(); k.rect(cx, y, w * rnd.choice([.84, .84, .6]), u * 1.15, sc(mix(BLC, AZC, r), rnd.uniform(.35, .95)), ch=rnd.choice(lz.w), hd=i % 2 == 1)
        for j in range(rnd.choice([1, 2, 3])): xx = a[0] + (b[0] - a[0]) * (j + 1) / 4 + rnd.uniform(-.04, .04) * w; k.rect(xx, (a[1] + ym) / 2, u * .55, abs(ym - a[1]), body); k.rect(xx, (ym + b[1]) / 2, u * .55, abs(b[1] - ym) + .1, body, step=0)
    elif st == 'col':
        n = max(2, min(5, int(W / 3.4)))
        for i in range(n): x = a[0] + (b[0] - a[0]) * (i + .5) / n; cc, hh = sc(mix(BLC, AZC, rnd.random() * .6), rnd.uniform(.30, .75)), rnd.choice(lz.w); [k.rect(x, V.P(0, H * (h0 + h1) / 2)[1], w / n * .42, V.n(H * (h1 - h0)), cc, ch=hh, step=1 - q) for q, (h0, h1) in enumerate(((.09, .30), (.299, .95)))]
        for j in range(3): k.rect(cx, V.P(0, H * (.2 + .25 * j))[1], w, u * 1.0, body)
    else:
        nx, ny = max(2, int(W / 3.2)), max(4, int(H / 5)); c = [(i, j) for i in range(nx) for j in range(ny)]; rnd.shuffle(c)
        for q, (i, j) in enumerate(c[:11]): k.rect(a[0] + (b[0] - a[0]) * (i + .5) / nx, V.P(0, 4 + (H - 6) * (j + .5) / ny)[1], w / nx * .62, u * 2.3, sc(rnd.choice([AZC, AZC, ICEC, BLC]), rnd.uniform(.4, .9)), ch=rnd.choice(lz.w), hd=q % 2 == 1)
    k.rect(cx, b[1], w + u * .8, u * .8, sc(AZC, .42))
    if H > 40: x = cx + rnd.uniform(-.2, .2) * w; k.rect(x, b[1] + V.n(3.5), u * .3, V.n(7), NAVY); k.disc(x, b[1] + V.n(7.2), u * .55, PKC, ch=lz.sg)
def farola(k, V, sd, lz, col=ICEC, x=9.2, h=8.0, arm=2.1, road=True, cone=True, halo=True):
    P, u = V.P, V.n(1); g = P(sd * x, 0); t = P(sd * x, h); hx = P(sd * (x - arm), h + .35); c2 = mix(col, AZC, .55)
    if road:
        z0 = k.z; k.z = z0 - 300; k.disc(hx[0], P(0, 0)[1], u * 3.3, sc(c2, .20), ry=max(.12, V.f * V.h / V.D * .125), ch=lz.lp); y = P(0, 0)[1]; [k.rect(hx[0] + u * dx, y - u * dy, u * w_, u * h_, sc(c2, v_), ch=lz.rf, hd=dy > 2) for dx, dy, w_, h_, v_ in ((0, .8, 1.5, .10, .80), (.15, 1.7, 1.05, .09, .60), (-.12, 3.0, .75, .08, .42))]; k.z = z0
    if cone: k.lin((hx[0] - u * .5, hx[1]), (hx[0] + u * .5, hx[1]), (hx[0] - u * 2.2, g[1]), sc(c2, .22), ch=lz.lp)
    k.rect(t[0], (g[1] + t[1]) / 2, u * .26, t[1] - g[1], sc(STEEL, .8)); k.line(t[0], t[1], hx[0], hx[1], u * .17, sc(STEEL, .9)); halo and k.glow(hx[0], hx[1] - u * .1, u * 2.3, u * 1.9, sc(c2, .62), ch=lz.lp); k.rect(hx[0], hx[1] - u * .12, u * 1.25, u * .24, col, ch=lz.lp)
def rayas(k, V, xs, L_=.34, w=.16, col=(.42, .60, .98)):
    for x in xs: q = [V.P(x - w, 0, 1), V.P(x + w, 0, 1), V.P(x + w, 0, 1 + L_), V.P(x - w, 0, 1 + L_)]; k.quad(*q, col)
def letrero(k, V, sd, y, w, h, c, lz, icon, x=11.6):
    p = V.P(sd * x, y); u = V.n(1); X = p[0] - sd * u * w / 2; k.rect(X, p[1], u * (w + .28), u * (h + .28), sc(c, .30), ch=lz.sg); k.rect(X, p[1], u * w, u * h, K1)
    n = {'cor': 1, 'tri': 1, 'disc': 1, 'bar': 3}[icon]
    for i in range(n):
        yy = p[1] + u * h * ((i + .5) / n - .5) * .9
        if icon == 'cor': k._c(k.la.put(3623, X, yy, u * w * .72 / 27, u * w * .72 / 27, None, **k._kw(dict(ch=lz.sg, zo=k.z + 1))), c); k.z += 1
        elif icon == 'tri': k.tri((X - u * w * .3, yy - u * w * .32), (X - u * w * .3, yy + u * w * .32), (X + u * w * .34, yy), c, ch=lz.sg, zo=k.z + 1); k.z += 1
        elif icon == 'disc': k.disc(X, yy, u * w * .33, c, ch=lz.sg); k.disc(X, yy, u * w * .18, K1)
        else: k.rect(X, yy, u * w * .72, u * h / n * .42, c, ch=lz.sg)
def aro(k, x, y, r, c, w=None, ry=None, n=None, **kw):
    """aro fino de segmentos rectos (nitido a cualquier tamano)."""
    w = w or r * .05; n = n or max(10, min(28, int(r * .55))); P = [(x + r * math.cos(2 * math.pi * i / n), y + (ry or r) * math.sin(2 * math.pi * i / n)) for i in range(n)]; k.z += 1
    for a, b in zip(P, P[1:] + P[:1]): d = math.dist(a, b); e = w * .28; u = vmul(vsub(b, a), e / d); k.line(a[0] - u[0], a[1] - u[1], b[0] + u[0], b[1] + u[1], w, c, step=0, **dict(kw))
def vinilo(sh, k, x, y, r, t0, t1, ch, spin=-33, lab=AZC):
    """la luna de vinilo de la v9, redibujada: disco con surcos, brillos que giran y etiqueta con corazon."""
    L, T = sh.L, sh.T; k.glow(x, y, r * 1.55, r * 1.55, (.03, .12, .55)); k.disc(x, y, r * 1.02, (.10, .30, .95)); k.disc(x, y, r, (.006, .012, .044)); g, c = L.group(), L.group(); o = k.la.put(GLOWS, x, y, .05, .05, (0, 0, 0), gr=c); o['135'] = '1'
    for i, q in enumerate((.94, .85, .76, .67, .58, .49)): k.disc(x, y, r * q, (.016, .040, .16) if i % 2 else (.022, .062, .25)); k.disc(x, y, r * (q - .013), (.006, .012, .044))
    for a in (35, 215):
        for d, v in ((0, .30), (9, .16)):
            A = math.radians(a + d); q = [(x + r * m * math.cos(A + s), y + r * m * math.sin(A + s)) for m, s in ((.38, -.05), (.96, -.055), (.96, .055), (.38, .05))]; k.poly(q, sc(AZC, v), gr=g)
    k.disc(x, y, r * .36, lab, ch=ch); k.disc(x, y, r * .30, sc(lab, .62), ch=ch)
    for i in range(3): A = math.radians(120 * i + 20); k.poly([(x, y), (x + r * .30 * math.cos(A), y + r * .30 * math.sin(A)), (x + r * .30 * math.cos(A + .55), y + r * .30 * math.sin(A + .55))], ICEC, gr=g, ch=ch)
    k.disc(x, y, r * .15, (.02, .06, .30)); k.z += 1; k._c(k.la.put(3623, x, y - r * .01, r * .20 / 27, r * .20 / 27, None, **k._kw(dict(gr=g, ch=ch, zo=k.z))), ICEC); T.rot(t0 - .03, g, c, spin * (t1 - t0) * 6 / 6, t1 - t0 + .05); return g
def cielo(k, rnd, y0, top=(.004, .008, .030), low=(.022, .070, .36), W=860, H=400, n=26):
    """cielo en franjas de degradado con estrellas; y0: horizonte."""
    k.rect(0, 0, W, H, top); k.lin((-W / 2, y0), (W / 2, y0), (-W / 2, y0 + 150), low); k.lin((-W / 2, y0), (W / 2, y0), (-W / 2, y0 + 52), mix(low, AZC, .40))
    for i in range(n): x, y = rnd.uniform(-W / 2, W / 2), y0 + rnd.uniform(30, 190); r = rnd.choice([.5, .6, .8, 1.1]); k.disc(x, y, r, sc(ICEC, rnd.uniform(.35, .95)), hd=i % 2 == 1)

def plano(sh, t0, t1, kx=1.0, ky=1.0, zl=-5, ch=None):
    """capa con paralaje: kx=1 va pegada a la camara, 0 pasa a la velocidad del nivel, negativo pasa mas rapido."""
    L = sh.L; g = L.group(); sh.planos[g] = (t0, t1, kx, ky); F = sh.quieta(t0, t1)
    if F: sh.turnos.append((g, t0, t1)); sh.T.toggle(.05, g, False); sh.T.toggle(t0 - .02, g, True); sh.T.toggle(sh.corte(t1), g, False); return Lay(L, (F.x, F.y), [g, F.m], zl=zl, ch=ch or L.channel(red(1))), g
    sh.sigue(t0 - antes(t0), g, kx, ky, t1 - t0 + .08)
    if t0 > .1: sh.T.toggle(.05, g, False); sh.T.toggle(t0 - .02, g, True)
    sh.T.toggle(t1, g, False); px, cx, cy, z, r = L.cam(t0 - antes(t0)); return Lay(L, (cx, cy), [g], zl=zl, ch=ch or L.channel(red(1))), g
def edificio(k, x, y0, w, h, rnd, lz, det=2, body=None, lit=.8):
    """edificio de perfil (vista de lado). det 0: silueta con motas; 1: tiras; 2: tiras, costado iluminado y azotea."""
    body = body or mix(K1, NAVY, rnd.random()); k.box(x - w / 2, y0, x + w / 2, y0 + h, body); c = lambda: sc(rnd.choice([BLC, BLC, AZC, AZC, ICEC]), lit * rnd.uniform(.35, 1))
    if det == 0:
        for i in range(max(2, int(h / 16))): k.rect(x + rnd.uniform(-.36, .36) * w, y0 + h * rnd.uniform(.15, .92), 2.2, 1.5, c(), ch=rnd.choice(lz.w), hd=i % 2 == 1)
        return
    st = rnd.choice(['fila', 'fila', 'col', 'celda'])
    if st == 'fila':
        n = max(3, min(7, int(h / 13)))
        for i in range(n): yy = y0 + h * (i + .7) / (n + .4); k.rect(x, yy, w * .78, h / n * .26, c(), ch=rnd.choice(lz.w))
        for j in range(rnd.choice([1, 2])): k.rect(x + rnd.uniform(-.3, .3) * w, y0 + h * .52, w * .07, h * .9, body)
    elif st == 'col':
        n = max(2, min(5, int(w / 11)))
        for i in range(n): k.rect(x - w / 2 + w * (i + .5) / n, y0 + h * .53, w / n * .36, h * .82, c(), ch=rnd.choice(lz.w))
        for j in range(3): k.rect(x, y0 + h * (.25 + .24 * j), w, 1.6, body)
    else:
        nx, ny = max(2, int(w / 11)), max(3, int(h / 13)); q = [(i, j) for i in range(nx) for j in range(ny)]; rnd.shuffle(q)
        for i, j in q[:9]: k.rect(x - w / 2 + w * (i + .5) / nx, y0 + h * (j + .75) / (ny + .5), 5.4, 5.2, c(), ch=rnd.choice(lz.w))
    if det > 1:
        k.rect(x + w / 2 - 1.2, y0 + h / 2, 2.4, h, sc(STEEL, .9)); k.rect(x, y0 + h, w + 3, 2.2, sc(AZC, .45)); r = rnd.random()
        if r < .35: xx = x + rnd.uniform(-.25, .25) * w; k.rect(xx, y0 + h + 9, 1.1, 18, NAVY); k.disc(xx, y0 + h + 18, 1.5, PKC, ch=lz.sg)
        elif r < .65: xx = x + rnd.uniform(-.2, .2) * w; k.rect(xx, y0 + h + 8, 13, 9, body); k.tri((xx - 8, y0 + h + 12), (xx, y0 + h + 17), (xx + 8, y0 + h + 12), sc(STEEL, .8)); [k.line(xx + s * 5, y0 + h, xx + s * 5, y0 + h + 5, 1, body) for s in (-1, 1)]
        else: k.rect(x - w * .2, y0 + h + 3, w * .3, 5, body)
def rueda(sh, k, x, y, r, t0, t1, g=None, vel=900, col=(.62, .76, 1)):
    """rueda vista de lado: goma, llanta de radios que gira, disco y pinza."""
    L, T = sh.L, sh.T; a = [g] if g else []; k.disc(x, y, r, (.004, .006, .016), gr=a); k.disc(x, y, r * .80, sc(col, .40), gr=a); k.disc(x, y, r * .72, (.006, .010, .028), gr=a); k.disc(x, y, r * .42, (.05, .08, .17), gr=a); q, c = L.group(), L.group(); o = k.la.put(GLOWS, x, y, .05, .05, (0, 0, 0), gr=k.gr + a + [c]); o['135'] = '1'; k.z += 1
    for i in range(5):
        for d in (-13, 13):
            A, B = math.radians(72 * i + d * .7), math.radians(72 * i + d * 1.15); k.line(x + r * .14 * math.cos(A), y + r * .14 * math.sin(A), x + r * .74 * math.cos(B), y + r * .74 * math.sin(B), r * .115, sc(col, .85 if d > 0 else .55), step=0, gr=a + [q])
    k.disc(x, y, r * .17, sc(col, .7), gr=a); T.rot(t0 - .02, q, c, vel * (t1 - t0), t1 - t0 + .04); return q
def coche_lado(sh, k, nm, x, y, s, skin, t0, t1, lz, vel=900, flip=False, **kw):
    """coche de lado (morro a la derecha) con ruedas que giran; (x,y): punto del suelo bajo el centro."""
    g = sh.L.group(); q = k.sub(gr=g); U_ = 38 * s; q.disc(x, y + .5, 2.42 * U_, (.001, .002, .008), ry=.13 * U_); q.dib(nm, x, y + .62 * U_, s, col=dict(chapa=skin), ch=dict(piloto=lz.tl, faro=lz.hl, drl=lz.hl), flipx=flip, **kw); d = -1 if flip else 1
    for z in (-1.30, 1.34): rueda(sh, q, x + d * z * U_, y + .345 * U_, .345 * U_, t0, t1, vel=vel * d)
    k.z = q.z; return g
LETRAS = {'M': [[(0, 0), (0, 1), (.5, .35), (1, 1), (1, 0)]], 'I': [[(.5, 0), (.5, 1)]], 'Z': [[(0, 1), (1, 1), (0, 0), (1, 0)]], 'C': [[(1, 1), (0, 1), (0, 0), (1, 0)]], 'L': [[(0, 1), (0, 0), (1, 0)]], 'O': [[(0, 0), (0, 1), (1, 1), (1, 0), (0, 0)]], 'S': [[(1, 1), (0, 1), (0, .5), (1, .5), (1, 0), (0, 0)]], 'E': [[(1, 1), (0, 1), (0, 0), (1, 0)], [(0, .5), (.8, .5)]], 'T': [[(0, 1), (1, 1)], [(.5, 1), (.5, 0)]], '1': [[(.2, .75), (.5, 1), (.5, 0)]], '2': [[(0, 1), (1, 1), (1, .5), (0, .5), (0, 0), (1, 0)]], '6': [[(1, 1), (0, 1), (0, 0), (1, 0), (1, .5), (0, .5)]], '3': [[(0, 1), (1, 1), (1, 0), (0, 0)], [(.1, .5), (1, .5)]], 'G': [[(1, 1), (0, 1), (0, 0), (1, 0), (1, .5), (.5, .5)]], ' ': []}
def texto(k, s, x, y, h, c, w=None, sp=.32, th=.15, **kw):
    """rotulo de trazos rectos, centrado en (x, y)."""
    w = w or h * .72; W = len(s) * w + (len(s) - 1) * h * sp; X = x - W / 2
    for ch in s:
        for P in LETRAS[ch]: Q = [(X + a * w, y - h / 2 + b * h) for a, b in P]; k.path(Q, h * th, c, **dict(kw)); [k.rect(q[0], q[1], h * th, h * th, c, step=0, **dict(kw)) for q in Q[1:-1]]
        X += w + h * sp
def lluvia(sh, k, rnd, n, t0, t1, ch, W=860, H=420, per=.60, sl=-.16, ln=(14, 30), c=(.30, .52, 1), w=.55):
    """lluvia nitida: trazos finos que caen en bucle (dos copias encadenadas, sin saltos)."""
    L = sh.L; g = L.group()
    for i in range(n):
        x, y, l = rnd.uniform(-W / 2, W / 2), rnd.uniform(-H / 2, H / 2), rnd.uniform(*ln); v = sc(c, rnd.uniform(.45, 1)); z = rnd.uniform(.7, 1.3) * w
        for q in (0, 1): X, Y = x - sl * H * q, y + H * q; k.line(X, Y, X + sl * l, Y - l, z, v, gr=g, ch=ch, hd=i % 2 == 1, step=0)
    sh.loop(t0 + .02, t1, lambda q: (sh.spawned(q, 901, k51=g, k28=sl * H, k29=-H, k10=per), sh.spawned(q, 901, dly=round(per + .01, 3), k51=g, k28=-sl * H, k29=H, k10=0)), round(per + .02, 3)); return g

def nube(k, x, y, w, h, c, rim, rnd, n=4):
    """nube de dibujo: discos con borde superior iluminado y base plana."""
    D_ = [(x + w * ((i + .5) / n - .5), y + h * .30 * math.sin(math.pi * (i + .5) / n) + rnd.uniform(-.06, .06) * h, w / n * rnd.uniform(.78, 1.0)) for i in range(n)]
    for a, b, r in D_: k.disc(a, b + 1.6, r, rim, ry=r * h / w * n * .62, step=0)
    k.z += 1
    for a, b, r in D_: k.disc(a, b, r, c, ry=r * h / w * n * .62, step=0)
    k.z += 1; k.rect(x, y - h * .20, w * 1.02, h * .40, c, step=0)

def nubecita(k, x, y, w, c, rim, rnd, sg=1):
    """nube de dibujo redondeada (9 piezas): lomos de distinto tamano, borde de luz arriba y panza plana."""
    D_ = [(-.36, .050, .115), (-.17, .105, .165), (.07, .150, .205), (.28, .070, .140)]; h = 1
    for a, b, r in D_: k.disc(x + sg * a * w, y + b * w * h + 1.3, r * w, rim, ry=r * w * .82, step=0)
    k.z += 1
    for a, b, r in D_: k.disc(x + sg * a * w, y + b * w * h, r * w, c, ry=r * w * .82, step=0)
    k.z += 1; k.rect(x - sg * .02 * w, y - .005 * w, .80 * w, .10 * w, c, step=0); [k.disc(x + s_ * .42 * w - sg * .02 * w, y - .005 * w, .05 * w, c, step=0) for s_ in (-1, 1)]
class Vis:
    """perspectiva quieta con la misma interfaz que Via: D es la distancia (m) a la que se dibuja."""
    def __init__(s, vp, f, h, D): s.vp, s.f, s.h, s.D = vp, f, h, D
    def P(s, x, y, z=1.0): z *= s.D; return (s.vp[0] + s.f * x / z, s.vp[1] + s.f * (y - s.h) / z)
    def n(s, w, z=1.0): return s.f * w / (z * s.D)
def luna(k, x, y, r, c=(.70, .85, 1), d=(.46, .64, .98), halo=True, ch=None):
    """luna llena con crateres (la del final de la v9), nitida."""
    kw = dict(ch=ch) if ch is not None else {}
    if halo: k.glow(x, y, r * 1.9, r * 1.9, (.03, .13, .60), **kw)
    k.disc(x, y, r * 1.03, sc(AZC, .9), **kw); k.disc(x, y, r, c, **kw)
    for a, b, q in ((-.42, .30, .20), (.18, .46, .13), (.44, -.02, .17), (-.10, -.18, .24), (-.50, -.34, .12), (.22, -.56, .15), (.60, .42, .09), (-.16, .70, .10), (.04, .14, .08)): k.disc(x + a * r, y + b * r, q * r, d, **kw); k.disc(x + a * r + q * r * .16, y + b * r - q * r * .16, q * r * .80, mix(d, c, .45), **kw)
def reflejo(k, x, y0, y1, w0, w1, c, rnd, n=9, **kw):
    """reflejo roto en agua o asfalto mojado: barras cortas y desiguales que se abren hacia nosotros."""
    k.z += 1
    for i in range(n): u = (i + rnd.uniform(.2, .8)) / n; y = y0 + (y1 - y0) * u ** 1.25; w = (w0 + (w1 - w0) * u) * rnd.uniform(.45, 1.1); k.rect(x + rnd.uniform(-.18, .18) * w, y, w, .9 + 2.0 * u, sc(c, 1 - .55 * u), step=0, **kw)
def cuadros(sh, k, names, t0, t1, per, x=0, y=0, s=1.0, seq=None, **kw):
    """animacion cuadro a cuadro: cada dibujo en su grupo y un bucle que los va cambiando. seq: orden en que salen (por defecto, seguidos)."""
    L, T = sh.L, sh.T; G = [L.group() for _ in names]; z = k.z; top = z; seq = list(seq or range(len(G)))
    for g, n in zip(G, names): q = k.sub(gr=g, z=z); q.dib(n, x, y, s, **kw); top = max(top, q.z)
    k.z = top
    for i, g in enumerate(G):
        if i != seq[0]: T.toggle(max(.05, t0 - .3), g, False)
    if per:
        def acts(m):
            for i in range(len(seq)):
                a, b = G[seq[i]], G[seq[(i + 1) % len(seq)]]; d = round(per * (i + 1), 3)
                if a != b: sh.spawned(m, 1049, dly=d, k51=b, k56=1); sh.spawned(m, 1049, dly=d, k51=a, k56=0)
        sh.pasos.append((G, seq[0], sh.loop(t0 + .02, t1 - .05, acts, round(per * len(seq), 3))))
    return G
def rebota(sh, gs, t0, t1, amp=2.4, per=BEAT):
    """el publico salta por turnos (bucle de un golpe)."""
    n = len(gs)
    def acts(m):
        for i, g in enumerate(gs): d = round(per * i / n, 3); sh.spawned(m, 901, dly=d, k51=g, k28=0, k29=amp, k10=round(per * .28, 3), k30=3, k85=2); sh.spawned(m, 901, dly=round(d + per * .28 + .01, 3), k51=g, k28=0, k29=-amp, k10=round(per * .34, 3), k30=2, k85=2)
    return sh.loop(t0 + .03, t1 - .1, acts, per)
def humo(sh, k, x, y, t0, n, dx, dy, r0, r1, dur, c, rim, rnd, sp=.05, spread=.5, m=4, ch=None):
    """nube de humo de dibujo: una sola silueta con borde claro y dos tonos; crece, se va y se deshace. m: bocanadas."""
    L, T = sh.L, sh.T; kw = dict(ch=ch) if ch is not None else {}; top = k.z
    for j in range(m):
        g, cen = L.group(), L.group(); q = k.sub(gr=g, z=k.z + j * 4); o = k.la.put(GLOWS, x, y, .05, .05, (0, 0, 0), gr=k.gr + [g, cen]); o['135'] = '1'; B = []; w = (j + .6) / m
        for i in range(max(3, n // m)): u = i / max(1, n // m - 1); a = rnd.uniform(-1, 1); r = r1 * rnd.uniform(.50, 1) * (.62 + .5 * w); B.append((x + w * dx * spread + (u - .5) * r1 * 2.0, y + r * .55 + abs(a) * r1 * .55 + w * dy * spread, r))
        q.z += 1; [q.disc(X, Y + r * .05, r * 1.07, rim, step=0, **kw) for X, Y, r in B]; q.z += 1; [q.disc(X, Y, r, c, step=0, **kw) for X, Y, r in B]; q.z += 1; [q.disc(X - r * .20, Y + r * .26, r * .60, mix(c, rim, .28), step=0, **kw) for X, Y, r in B if r > r1 * .45]; top = max(top, q.z)
        t = t0 + j * sp; s0 = max(.05, r0 / r1); T.toggle(.05, g, False); T.scale(max(.06, t0 - .35), g, cen, s0, s0, 0); T.toggle(t, g, True); T.scale(t, g, cen, s0, s0, dur, 3, 2, div=True); T.move(t, g, dx * (1 - spread), dy * (1 - spread), dur, 3, 2); T.alpha(t + dur * .5, g, 0, dur * .5); T.toggle(t + dur, g, False)
    k.z = top
def fuegos(sh, k, P_, t0, t1, r=4.5, per=.09, c=CYC):
    """llamas del escape: dos dibujos que se alternan muy rapido."""
    G = [sh.L.group(), sh.L.group()]; z = k.z
    for j, g in enumerate(G):
        q = k.sub(gr=g, z=z)
        for x, y in P_:
            e = r * (1.0 if j else 1.45); q.disc(x, y, e, c); [q.tri((x + e * .8 * math.cos(math.radians(a - 28)), y + e * .8 * math.sin(math.radians(a - 28))), (x + e * 1.9 * math.cos(math.radians(a)), y + e * 1.9 * math.sin(math.radians(a))), (x + e * .8 * math.cos(math.radians(a + 28)), y + e * .8 * math.sin(math.radians(a + 28))), c) for a in ((205, 270, 335) if j else (180, 235, 305, 0))]; q.disc(x, y, e * .56, ICEC)
        k.z = max(k.z, q.z)
    sh.T.toggle(max(.05, t0 - .3), G[1], False)
    def acts(m): [(sh.spawned(m, 1049, dly=d, k51=G[a], k56=1), sh.spawned(m, 1049, dly=d, k51=G[1 - a], k56=0)) for d, a in ((0, 0), (round(per, 3), 1))]
    sh.loop(t0 + .02, t1 - .05, acts, round(per * 2, 3)); return G
def esquirla(k, V, x, w, h, lean, c, z=1.0, ch=None):
    """cristal tallado que sale del suelo: cara oscura, cara clara, punta partida y filo (6 piezas)."""
    P = V.P; hb = h * .62; dx = lean * hb; a, b, d = P(x - w * .5, 0, z), P(x, 0, z), P(x + w * .5, 0, z); e, f_, g = P(x - w * .5 + dx, hb, z), P(x + dx, hb, z), P(x + w * .5 + dx, hb, z); t = P(x + lean * h, h, z); kw = dict(ch=ch) if ch else {}
    k.poly([a, b, f_, e], sc(c, .20), **kw); k.poly([b, d, g, f_], sc(c, .50), **kw); k.poly([e, f_, t], sc(c, .40), **kw); k.poly([f_, g, t], mix(c, ICEC, .42), **kw); k.line(*b, *f_, V.n(.12, z), mix(c, ICEC, .6), **kw)
def corazon(n=26, s=1.0, x=0, y=0):
    """contorno de corazon: ancho 32, de y -17 a 12 (por s)."""
    return [(x + s * 16 * math.sin(a) ** 3, y + s * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))) for a in [2 * math.pi * i / n for i in range(n)]]
def lamparas(k, x, y, s, c, n=3, dx=1.0, ch=None):
    """semaforo ya encendido de un solo color."""
    kw = dict(ch=ch) if ch else {}; w = (n * 2.3 + .5) * s * dx; k.rect(x, y, w + s * .3, s * 2.75, sc(AZC, .42)); k.rect(x, y, w, s * 2.5, (.010, .020, .070))
    for i in range(n): X = x + (i - (n - 1) / 2) * 2.3 * s * dx; k.disc(X, y, s * .95, c, **kw); k.disc(X, y, s * .55, mix(c, ICEC, .6), **kw)

def sin_cielo(L, ids, t=None):
    """el degradado de cielo de la v9 quedaria tapado por el fondo nuevo: se quita, o se crea mas tarde (t)."""
    ids = set(map(str, ids)); out = []
    for o in L.objs:
        if o['1'] == '2903' and o.get('209') in ids and o.get('208') != '1':
            if t is None: continue
            o['2'] = num(L.x(t))
        out.append(o)
    L.objs = out
def calla(L, macros, t0, t1):
    """en la v9 estos macros animan algo que ahora esta tapado entre t0 y t1: se quitan sus llamadas en ese tramo (las de otros macros se pasan a llamadas directas fuera de el)."""
    M = set(macros); dentro = [o for o in L.objs if o['1'] == '1268' and int(f(o, 51)) in M and o.get('62') == '1']; call = {}
    for o in L.objs:
        if o['1'] == '1268' and o.get('62') != '1': call.setdefault(int(f(o, 51)), []).append(o)
    fuera, extra = set(), []
    for o in dentro:
        for g in groups(o):
            for c in call.get(g, ()):
                t = L.t(f(c, 2)) + f(c, 63) + f(o, 63)
                if not t0 <= t < t1: q = dict(c); q['51'] = o['51']; q['2'] = num(L.x(t)); q['3'] = num(f(c, 3) + 6); q.pop('63', None); extra.append(q)
        fuera.add(id(o))
    for o in L.objs:
        if o['1'] == '1268' and o.get('62') != '1' and int(f(o, 51)) in M and t0 <= L.t(f(o, 2)) + f(o, 63) < t1: fuera.add(id(o))
    n = len(L.objs); L.objs = [o for o in L.objs if id(o) not in fuera] + extra; return n - len(L.objs)
def brinca(L, g, amp):
    """los latidos que agrandaban un dibujo enorme (lo que mas FPS cuesta) pasan a ser un saltito: mover casi no cuesta."""
    n = 0
    for o in L.objs:
        if o['1'] != '2067' or int(f(o, 51)) != g or not 1.005 < f(o, 150, 1) < 1.2: continue
        up = o.get('153') != '1'; [o.pop(q, None) for q in ('150', '151', '153', '154', '71')]; o['1'] = '901'; o['28'] = '0'; o['29'] = num(amp if up else -amp); n += 1
    return n
MONO = (((-14, 34), (-8, 50), (14, 33), (9, 51)), ((-13, 8), (-5, 14), (13, 34), (12, 52)), ((-16, 34), (-5, 45), (16, 34), (5, 45)), ((-20, 34), (-26, 50), (20, 34), (26, 50)), ((-13, 34), (-12, 52), (14, 8), (6, 15)), ((-15, 30), (-19, 47), (15, 34), (10, 50)), ((-17, 26), (-7, 38), (16, 35), (17, 53)))
def mono(k, n, x, y, s, c, flipx=False, pelo=False, pies=False):
    """persona de espaldas y lejos hecha con 14 piezas redondas (la dibujada a mano lleva 50)."""
    m = -s if flipx else s; P = lambda a, b: (x + a * m, y + b * s); eL, hL, eR, hR = MONO[n % len(MONO)]; k.disc(*P(0, 32), 6.2 * s, c, ry=7.0 * s)
    if pelo: k.disc(*P(0, 27), 7.2 * s, c, ry=8.6 * s)
    if pies: k.rect(x, y + 6 * s, 17 * s, 34 * s, c); [k.line(x + a * 4.4 * s, y - 9 * s, x + a * 7.5 * s, y - 43 * s, 7.4 * s, c) for a in (-1, 1)]
    else: k.rect(x, y - 1 * s, 17 * s, 50 * s, c)
    k.line(*P(-9, 20), *P(9, 20), 7.5 * s, c); k.rect(x, y + 25 * s, 5 * s, 8 * s, c)
    for sh_, e, h in ((-9.5, eL, hL), (9.5, eR, hR)): k.disc(*P(sh_, 20), 3.7 * s, c); k.line(*P(sh_, 20), *P(*e), 6.0 * s, c); k.line(*P(*e), *P(*h), 4.9 * s, c); k.disc(*P(*e), 2.9 * s, c); k.disc(*P(*h), 3.0 * s, c, ry=3.6 * s)
def publico(k, xs, y, s, rnd, gs, sil, rim=None, ch=None, tel=None, names=8, lejos=False, pies=False):
    """filas de publico a contraluz; gs: grupos que saltan por turnos. lejos: figuras ligeras sin borde de luz."""
    z = k.z; top = z; last = -1
    for i, x in enumerate(xs):
        n = rnd.randrange(names)
        while n == last: n = rnd.randrange(names)
        last = n; q = k.sub(gr=gs[i % len(gs)], z=z + (i % 3) * 14); yy, ss, fl = y + rnd.uniform(-3, 3) * s, s * rnd.uniform(.94, 1.06), rnd.random() < .5
        if lejos: mono(q, n, x, yy, ss, sil, fl, pelo=n % 3 == 1, pies=pies)
        else: q.dib(f'mas{n}', x, yy, ss, flipx=fl, col=dict(silueta=sil, borde=rim(i) if callable(rim) else rim, objeto=ICEC), **(dict(ch={'borde': ch, 'objeto': tel or ch}) if ch else {}))
        top = max(top, q.z)
    k.z = top
def palma(m, V, x, h, lean, c, c2):
    """palmera de contraluz: tronco y hojas en abanico."""
    P = V.P; u = V.n(1); a = P(x, 0); b = P(x + lean * .5, h * .6); t = P(x + lean, h); m.path([a, b, t], u * .34, c)
    for i, d in enumerate((-172, -140, -100, -62, -28, 8, 38, 150)):
        A = math.radians(d); l = u * (3.1 if i % 2 else 3.6); p = (t[0] + l * .55 * math.cos(A), t[1] + l * .55 * math.sin(A) + l * .20); q = (t[0] + l * math.cos(A), t[1] + l * math.sin(A) - l * .06); n = unit((-(q[1] - t[1]), q[0] - t[0])); m.poly([t, (p[0] + n[0] * u * .30, p[1] + n[1] * u * .30), q, (p[0] - n[0] * u * .30, p[1] - n[1] * u * .30)], c2 if i % 3 == 1 else c)
def llama(k, x, y, w, h, c1, c2, sg=1, **kw):
    """fuego de dibujo: silueta de tres lenguas y corazon claro."""
    for q, c in ((1.0, c1), (.56, c2)):
        W, H = w * q, h * q; P = [(-.50, 0, 1), (-.60, .22), (-.46, .46), (-.52, .70, 1), (-.28, .50), (-.20, .40, 1), (-.16, .66), (.06, 1.0, 1), (.10, .72), (.22, .46, 1), (.34, .58), (.50, .80, 1), (.52, .50), (.62, .24), (.50, 0, 1)]; k.poly(curve([(x + sg * a * W, y + b * H) + tuple(r) for a, b, *r in P], 2), c, e=.5, **kw)
