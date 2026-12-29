"""heroe.py: la primera toma de la cinematica (91.44 - 94.30 s): el coche llega rodando bajo la lluvia, frena frente a la camara y prende los faros.
El cuadro sale de la imagen del coche separada en capas (planos/heroe.py): cielo, vallas, piso, reflejo del coche y carroceria. Lo que se mueve se calcula:
el coche avanza en perspectiva (crece alrededor de su punto de fuga), la suspension es un resorte con amortiguador, las llantas giran lo que el coche avanza y las gotas siguen tiro parabolico."""
from tomas import *
import placa as pc, guion as gu
from calle_vida import hoja
BRI, LIL, GOT = (.97, .95, 1.0), (.67, .61, .72), (.86, .82, .93)              # faro, panel del faro, agua
class Px:
    """tintero que recibe pixeles de la imagen (como Foto en la calle)."""
    def __init__(s, C, zl, z, gr=()): s.C = C; s.k = Tinta(Lay(C.L, (0, 0), [C.todo] + list(gr), zl=zl, ch=C.ch), z)
    def sub(s, gr=None, z=None, ch=None, hd=None): q = Px.__new__(Px); q.C = s.C; q.k = s.k.sub(gr=gr, ch=ch, z=z, hd=hd); return q
    def p(s, q, y): return s.C.X(q), s.C.Y(y)
    def box(s, a, b, c, d, col, **k): X, Y = s.C.X, s.C.Y; return s.k.box(X(a), Y(d), X(c), Y(b), col, **k)
    def quad(s, A, B, C, D, col, **k): return s.k.quad(*[s.p(*q) for q in (A, B, C, D)], col, **k)
    def tri(s, A, B, C, col, **k): return s.k.tri(*[s.p(*q) for q in (A, B, C)], col, **k)
    def poly(s, P, col, **k): return s.k.poly([s.p(*q) for q in P], col, **k)
    def line(s, a, b, c, d, w, col, **k): return s.k.line(*s.p(a, b), *s.p(c, d), w * s.C.e, col, **k)
    def disc(s, q, y, r, col, ry=None, **k): e = s.C.e; return s.k.disc(*s.p(q, y), r * e, col, ry=None if ry is None else ry * e, **k)
    def aro(s, q, y, rx, ry, col, **k): e = s.C.e; s.k.z += 1; return s.k._c(s.k.la.put(3636, *s.p(q, y), rx * e / 25, ry * e / 25, None, **s.k._kw(k)), col)
    def glow(s, q, y, rx, ry, col, v=.42, **k): e = s.C.e; return s.k.glow(*s.p(q, y), rx * e, ry * e, col, **{'ch': s.C.ve(v), **k})
class Cuadro:
    def __init__(s, sh):
        L = sh.L; s.sh, s.L, s.T, s.e = sh, L, sh.T, gu.CUADRO['e']; s.X0, s.Y0 = gu.CUADRO['lugar']; s.xc, s.yc = gu.CUADRO['centro']; s.lz = sh.rec.get('lz') or sh.rec.setdefault('lz', Noche(L)); s.ch, s.todo = L.channel(red(1)), L.group(); s.F = sh.rec['F0']; s.t0, s.t1 = gu.CUADRO['t0'], gu.CUADRO['t1']
    def X(s, q): return s.X0 + (q - s.xc) * s.e
    def Y(s, y): return s.Y0 - (y - s.yc) * s.e
    def ve(s, v): return veladura(s.sh, v)
    def px(s, zl, z, gr=()): return Px(s, zl, z, gr)
    def placa(s, n, zl, z0, gr=(), poco=.45, vivo=None, extra=None, tono=None):
        """las piezas de una capa. vivo(color, pieza) -> canal; extra(pieza) -> grupo."""
        P, N = pc.piezas(n); la = Lay(s.L, (0, 0), [s.todo] + list(gr), zl=zl, ch=s.ch); la.vivo = vivo; o = np.argsort(P[:, 12]); hd = np.zeros(len(P), bool); hd[o[:int(len(o) * poco)]] = True
        V = {i: g for i, g in ((i, extra(p)) for i, p in enumerate(P)) if g} if extra else None; return pc.pinta_piezas(la, P, N, z0, s.X, s.Y, e=s.e, hd=hd, vent=V, tono=tono)
    def punto(s, q, y, *gr): c = s.L.group(); o = Lay(s.L, (0, 0), [s.todo] + [g for g in gr if g] + [c], zl=-5, ch=s.ch).put(GLOWS, s.X(q), s.Y(y), .05, .05, (0, 0, 0)); o['135'] = '1'; return c
    def bucle(s, per, acts, t0=None, t1=None):
        """acts: [(retardo, id, {claves})]; se repite cada per segundos mientras dura la toma."""
        return s.sh.loop((t0 or s.t0) + .01, t1 or s.t1 - .02, lambda m: [s.sh.spawned(m, i, dly=round(d, 3), **kv) for d, i, kv in acts], per)
    def mece(s, g, dx, dy, per, fase=0., e=13):
        """vaiven suave: una vuelta es ida y regreso (dx, dy en pixeles)."""
        return [(fase, 901, mov_(g, dx * s.e, -dy * s.e, per / 2, e)), (fase + per / 2, 901, mov_(g, -dx * s.e, dy * s.e, per / 2, e))]
# ---------------------------------------------------------------- la fisica
FUGA = (-973., 510.)                                                          # hacia donde se aleja el coche en la imagen: sale de comparar la llanta de atras con la de adelante
ZF, R0, RADIO = 8.5, 2.1, .34                                                  # metros: distancia a la camara cuando para, lo que rueda en la toma y radio de la llanta
def rueda_(t0, tb, r0=R0, suelta=.18, n=960):
    """frenada: desaceleracion pareja que se suelta al final. Devuelve f(t) -> (lo que falta por rodar, velocidad, desaceleracion)."""
    ts = np.linspace(t0, tb, n); dt = ts[1] - ts[0]; a = np.clip((tb - ts) / suelta, 0, 1) * np.clip(.55 + (ts - t0) / .5, 0, 1); v = np.cumsum(a[::-1])[::-1] * dt; r = np.cumsum(v[::-1])[::-1] * dt; k = r0 / r[0]
    return lambda t: tuple(float(np.interp(t, ts, q, right=0.)) for q in (r * k, v * k, a * k))
def encoge(L, i0, g, V, f):
    """lo del grupo g dibujado desde i0 se guarda f veces mas chico alrededor de V (donde esta al empezar la toma)."""
    for o in L.new[i0:]:
        if o['1'] in TRIG or str(g) not in o.get('57', '').split('.'): continue
        for a, c in (('2', V[0]), ('3', V[1])): o[a] = f'{c + (float(o[a]) - c) * f:.4f}'
        for a in ('128', '129'): o[a] = f'{max(.0105, float(o.get(a, 1)) * f):.5f}'
# ---------------------------------------------------------------- llantas
def llanta_(C, zl, z, gr, fases, cx, cy, rx, ry, hx, hy, k_, ancho, chica=False):
    """una llanta en perspectiva: caucho, rin, disco de freno, pinza y diez rayos dibujados en cada fase (cada una gira 36/n grados mas). La luz se queda quieta: cada rayo toma el tono del lado al que apunta."""
    q = C.px(zl, z, gr); E = lambda a, r, x=cx, y=cy: (x + rx * r * math.cos(a), y + ry * r * math.sin(a)); NE = (.024, .018, .029)
    foco = lambda a: max(0, math.cos(a - 2.33)) ** 2.6; der = lambda a: max(0, math.cos(a - .15)) ** 2; luz = lambda a, b=1.: sc(mix(mix((.112, .084, .136), (.60, .415, .54), foco(a)), (.26, .085, .150), der(a) * .5), b)
    q.disc(cx + ancho[0], cy + ancho[1], rx * k_, (.014, .011, .017), ry=ry * k_); q.quad((cx - 2, cy + ry * k_), (cx + ancho[0], cy + ancho[1] + ry * k_), (cx + ancho[0], cy + ancho[1] - ry * .2), (cx, cy - ry * .2), (.014, .011, .017)); q.disc(cx, cy, rx * k_, NE, ry=ry * k_); n = 7 if chica else 16
    for i in range(n): a, b = (math.pi * (.56 + .74 * j / n) for j in (i, i + 1.05)); q.quad(E(a, k_ * .995), E(b, k_ * .995), E(b, k_ * .955), E(a, k_ * .955), mix(NE, (.33, .085, .165), math.sin(math.pi * (i + .5) / n) ** 1.6), step=0)      # la luz roja del piso en el hombro del caucho
    if not chica: q.aro(cx, cy, rx * 1.115, ry * 1.115, (.060, .046, .070)); q.aro(cx, cy, rx * 1.05, ry * 1.05, (.040, .031, .047))
    q.disc(cx, cy, rx * 1.005, (.200, .142, .215), ry=ry * 1.005); q.disc(cx + rx * .014, cy - ry * .012, rx * .950, (.010, .008, .012), ry=ry * .955); q.disc(cx - rx * .035, cy + ry * .010, rx * .885, (.040, .029, .044), ry=ry * .905); q.disc(cx + rx * .030, cy - ry * .008, rx * .865, (.012, .009, .014), ry=ry * .895)
    X, Y = hx - (hx - cx) * .25, hy; q.disc(X, Y, rx * .55, (.066, .052, .074), ry=ry * .55); q.disc(X, Y, rx * .525, (.050, .039, .057), ry=ry * .525); q.disc(X, Y, rx * .31, (.020, .015, .023), ry=ry * .31); c = [E(a, r, X, Y) for a, r in ((3.45, .40), (3.45, .62), (4.35, .62), (4.35, .40))]; q.quad(*c, (.30, .026, .056)); not chica and q.line(*c[1], *c[2], 2, (.50, .080, .120))
    z1 = q.k.z + 1; m = len(fases)
    for i, g in enumerate(fases):
        f = q.sub(gr=[g], z=z1)
        for j in range(10):
            a = math.radians(36 * j + 36 * i / m); T_ = lambda r, x, y, w: ((x + rx * r * math.cos(a - w), y + ry * r * math.sin(a - w)), (x + rx * r * math.cos(a + w), y + ry * r * math.sin(a + w))); (p0, p1), (r0, r1) = T_(.952, cx, cy, .078), T_(.16, hx, hy, .40); f.quad(p0, p1, r1, r0, luz(a), step=0)
            if not chica and (foco(a) > .02 or der(a) > .3): f.k.z += 1; h = lambda A, B, u: (A[0] + (B[0] - A[0]) * u, A[1] + (B[1] - A[1]) * u); f.quad(p0, h(p0, p1, .22), h(r0, r1, .22), r0, sc(luz(a), 1.42), step=0); f.quad(h(p0, p1, .80), p1, r1, h(r0, r1, .80), sc(luz(a), .55), step=0); f.k.z -= 1
    q.k.z = z1 + 2; n = 14 if chica else 30
    for i in range(n): a, b = (math.radians(92 + 142 * j / n) for j in (i, i + 1.05)); u = math.sin(math.pi * (i + .5) / n); q.quad(E(a, 1.005), E(b, 1.005), E(b, .955 - .040 * u), E(a, .955 - .040 * u), mix((.215, .150, .225), (.70, .50, .63), u ** 1.4), step=0)            # la luz en el canto de abajo del rin
    n = 6 if chica else 14
    for i in range(n): a, b = (math.radians(-50 + 118 * j / n) for j in (i, i + 1.05)); u = math.sin(math.pi * (i + .5) / n); q.quad(E(a, 1.005), E(b, 1.005), E(b, .972), E(a, .972), mix((.200, .142, .215), (.46, .125, .225), u), step=0)
    q.k.z += 1; q.disc(hx, hy, rx * .205, (.014, .011, .017), ry=ry * .205); q.disc(hx, hy, rx * .170, (.085, .066, .102), ry=ry * .170); u, v = rx * .155, ry * .155; q.tri((hx - u * .92, hy - v * .25), (hx - u * .1, hy - v), (hx + u * .05, hy + v * .15), (.70, .62, .73)); q.tri((hx - u * .1, hy - v), (hx + u * .9, hy - v * .2), (hx + u * .05, hy + v * .15), (.40, .32, .43)); return q.k.z
# ---------------------------------------------------------------- la toma
def t_heroe(sh):
    C = Cuadro(sh); L, T, e = C.L, C.T, C.e; t0, t1 = C.t0, C.t1; tb = tq(48, 12); rnd = random.Random(48); F = C.F; i0 = len(L.new); auto, cuerpo, lejos = L.group(), L.group(), L.group(); rz = [L.group() for _ in range(3)]; vi = [L.group() for _ in range(3)]; av = rueda_(t0, tb); esc = lambda t: ZF / (ZF + av(t)[0]); C.rz_ = rz
    # ---- camara: empieza junto a la llanta de adelante y se aleja despacio hasta el cuadro completo
    (xa, ya, za), (xb, yb, zb) = gu.CUADRO['ini'], gu.CUADRO['fin']; dc = ((xb - xa) * e, -(yb - ya) * e); a, d = t0 + .02, t1 - t0 - .04; E2 = lambda u: 2 * u * u if u < .5 else 1 - 2 * (1 - u) ** 2; T.zoom(t0 - .02, za, 0); T.zoom(a, zb, d, 1, 2); T.move(a, F.m, *dc, d, 1, 2); n = 14
    for i in range(n): u, v = i / n, (i + 1) / n; sh.zooms.append((a + d * u - (.02 if not i else 0), a + d * v, za + (zb - za) * E2(u), za + (zb - za) * E2(v), 0, 2, 1))
    # ---- atras: cielo, luna, nubes que pasan, niebla al fondo. Se corre un poco con la camara: es lo lejano
    b = C.px(-5, -995); b.box(-90, -70, 1960, 910, (.10, .07, .09)); C.placa('hlejos', -5, -950, [lejos]); q = C.px(-5, -900, [lejos]); nu = L.group(); w = q.sub(gr=[nu])
    q.glow(1490, 100, 330, 300, (.62, .52, .70), .12)
    for x, y, r, h, k, v in ((1330, 96, 190, 26, .34, .42), (1450, 140, 230, 30, .30, .42), (1260, 170, 240, 34, .26, .30), (1540, 66, 170, 20, .40, .30), (1130, 60, 200, 26, .24, .30)): w.glow(x, y, r, h, (k * .92, k * .78, k * 1.10), v)
    T.move(t0, nu, 74 * e, -3 * e, t1 - t0); par = (.055 * dc[0], .055 * dc[1])
    for o in L.new[i0:]:
        if str(lejos) in o.get('57', '').split('.'): o['2'], o['3'] = num(f(o, 2) - par[0]), num(f(o, 3) - par[1])
    T.move(a, lejos, *par, d, 1, 2)
    # ---- piso mojado: los reflejos de las luces tiemblan
    br = lambda p: max(p[7:10]) > .30 and p[0] != 4 and (p[3] < 60 if p[0] != 1 else True); C.placa('hpiso', -3, -950, extra=lambda p: rz[int(p[2] // 23 + p[1] // 190) % 3] if br(p) else None, vivo=lambda c, p: C.lz.r if c[0] > .5 and c[1] < .32 and c[2] < .45 else C.lz.c if c[0] > .5 and c[1] > .38 and c[2] < .40 else None)
    C.bucle(.62, [x for i, g in enumerate(rz) for x in C.mece(g, 3.4 - i * .7, .7, .62, .14 * i)])
    # ---- a los lados: vallas, casa, armazon, arbol. Las flechas corren hacia la meta, los focos del puente se persiguen y las hojas se mueven
    fl = [L.channel(red(.62)) for _ in range(4)]; fo = [L.channel(red(.8)) for _ in range(3)]
    def vivo(c, p):
        h, s_, v = colorsys.rgb_to_hsv(*[max(0, min(1, float(u))) for u in c]); h *= 360; x = p[1]; y = p[2]
        if s_ > .60 and v > .42 and (h > 335 or h < 12):
            if 440 < y < 575: return fl[int(abs(x - 849) // 47) % 4]
            if 260 < y < 312 and 330 < x < 1300: return fo[int(x // 84) % 3]
            return C.lz.r
        return C.lz.c if 15 < h < 58 and v > .60 and .18 < s_ else None
    X0_, X1_, XC_ = pc.cajas(pc.piezas('hcerca')[0]); idx = {id(p): i for i, p in enumerate(pc.piezas('hcerca')[0])}
    hojas_ = lambda p: vi[int(p[1] // 57 + p[2] // 43) % 3] if p[1] > 1510 and p[2] < 262 and not (1700 < p[1] < 1850 and 120 < p[2]) and (p[0] == 1 or max(p[3], p[4]) < 46) else None
    C.placa('hcerca', -1, -950, vivo=vivo, extra=hojas_); C.bucle(1.9, [x for i, g in enumerate(vi) for x in C.mece(g, 5.5 - i, 1.6, 1.9 if i else .95, .21 * i)] + C.mece(vi[0], 5.5, 1.6, .95, .95)); ma = [sh.macro([('pulse', ch, 1.42, .05, .26)]) for ch in fl]
    [sh.fire(t0 + .02 + .119 * i, ma[3 - i % 4]) for i in range(int((t1 - t0) / .119))]; mf = [sh.macro([('pulse', ch, 1.5, .06, .22)]) for ch in fo]; [sh.fire(t0 + .02 + .159 * i, mf[i % 3]) for i in range(int((t1 - t0) / .159))]
    pantalla_(C, t0, t1); banderas(C, t0, t1); q = C.px(-1, -790)
    for x, y in ((402, 126), (1336, 126)): q.glow(x, y + 10, 170, 130, FAR, .07, hd=True); q.glow(x, y + 4, 70, 48, (1, .80, .50), .20)
    q.glow(1700, 282, 90, 70, FAR, .12)
    # ---- reflejo del coche, sombra y pasos de rueda
    rf = L.group(); C.placa('hreflejo', 1, -950, [rf], extra=lambda p: rz[int(p[2] // 17) % 3] if p[2] > 742 and p[0] != 4 and (p[3] < 50 if p[0] != 1 else True) else None); q = C.px(1, -905, [auto]); NE = (.013, .010, .016)
    [q.glow(x, y, rx, ry, (.006, .005, .008), v) for x, y, rx, ry, v in ((1250, 722, 420, 20, .58), (820, 744, 190, 20, .76), (372, 690, 130, 14, .76), (560, 668, 190, 22, .42))]; q.k.z += 1; T.alpha(.06, rf, 0); T.alpha(tb - .16, rf, 1, .34)      # mientras rueda lleva solo su sombra suave; el reflejo completo aparece cuando ya casi para
    so = C.px(1, -960, [auto]); [so.glow(x, y, rx, ry, c, v) for x, y, rx, ry, c, v in ((470, 716, 250, 34, (.010, .007, .012), .58), (820, 768, 330, 34, (.010, .007, .012), .58), (1270, 758, 470, 40, (.010, .007, .012), .58), (640, 752, 260, 40, (.012, .008, .014), .42), (450, 742, 46, 34, (.44, .05, .11), .20), (600, 768, 60, 34, (.36, .04, .10), .20), (1000, 790, 90, 30, (.16, .10, .20), .20), (1450, 772, 70, 26, (.16, .10, .20), .20))];  q.quad((424, 618), (700, 655), (700, 676), (430, 636), NE); q = C.px(1, q.k.z + 2, [auto, cuerpo])
    q.poly([(734, 736), (704, 702), (690, 676), (678, 640), (666, 590), (669, 500), (677, 472), (698, 420), (722, 396), (768, 376), (800, 385), (830, 402), (852, 434), (870, 474), (884, 514), (897, 545), (899, 610), (899, 690), (860, 738)], NE); q.poly([(300, 668), (282, 606), (280, 524), (284, 466), (296, 434), (322, 417), (346, 436), (361, 472), (371, 523), (380, 569), (386, 624), (360, 668)], NE)
    # ---- llantas: nueve fases de cuatro grados; van detras de la salpicadera
    fa = [L.group() for _ in range(9)]; z = llanta_(C, 1, q.k.z + 2, [auto], fa, 325, 569, 31, 96, 332, 563, 1.22, (86, -6), True); z = llanta_(C, 1, z + 2, [auto], fa, 788, 586, 95, 131, 802, 585, 1.205, (70, -8)); mov = [(t0 + i / HZ, int((R0 - av(t0 + i / HZ)[0]) / RADIO / math.radians(4)) % 9) for i in range(int((tb - t0) * HZ) + 2)]; act = 0
    [T.toggle(.05, g, False) for g in fa[1:]]
    xa = 0
    for t, j in mov:                                                          # al entrar la toma cambia la velocidad del nivel y el orden de dos triggers muy juntos se invierte: ese cambio se salta
        if j != act and L.x(t) > xa + .5: T.toggle(t, fa[act], False); T.toggle(t, fa[j], True); act = j; xa = L.x(t)
    # ---- carroceria: las facetas agarran la luz de cada farola al pasar por debajo
    cc = [L.channel(red(1)) for _ in range(8)]; C.placa('hcarro', 3, -950, [auto, cuerpo], poco=.35, vivo=lambda c, p: cc[int(np.clip(((p[1] + p[3] + p[5]) / 3 if p[0] == 1 else p[1]) - 200, 0, 1440) / 181)]); zc = -690; luces = [sh.macro([('pulse', ch, 1.5, .03, .22)]) for ch in cc]
    for t, s_ in ((t0 + .16, .058), (t0 + .78, .080)): [sh.fire(t + s_ * i, luces[7 - i]) for i in range(8)]
    todo_ = sh.macro([('pulse', ch, 1.22, .03, .30) for ch in cc]); detalles(C, auto, cuerpo, zc, t0, t1, tb, rnd); faros(C, auto, cuerpo, zc + 40, tb, t1, todo_, rnd)
    # ---- el coche avanza: crece alrededor de su punto de fuga, 60 golpes por segundo; al frenar la trompa se clava y al parar rebota
    V = C.punto(*FUGA); piv = C.punto(430, 612, auto); s0 = esc(t0); encoge(L, i0, auto, (C.X(FUGA[0]), C.Y(FUGA[1])), s0); N = int((tb - t0) * HZ) + 1; ant = s0
    for i in range(1, N + 1):
        s1 = esc(t0 + i / HZ) if i < N else 1.; r = round(s1 / ant, 5)
        if r != 1: T.at(2067, t0 + i / HZ, k51=auto, k71=V, k150=f'{r:.5f}', k151=f'{r:.5f}', k10=0); ant *= r
    amax = max(av(t0 + j * .01)[2] for j in range(140)); gol = (tq(49), tq(49, 4)); fz = lambda t: 1.55 * av(t)[2] / amax + (.10 * math.sin(t * 61) + .07 * math.sin(t * 97 + 1)) * av(t)[1] / av(t0)[1] - sum(1.15 * math.exp(-((t - g - .05) / .055) ** 2) for g in gol)
    A = resorte(t0, t1 - .03, fz); T.rot(t0 - .20, cuerpo, piv, round(A[0], 3), 0); ac = round(A[0], 3)
    for i, v in enumerate(A[1:], 1):
        d_ = round(v - ac, 3)
        if abs(d_) >= .006: T.rot(t0 + i / HZ, cuerpo, piv, d_, 0); ac += d_
    agua(C, auto, esc, av, t0, t1, tb, rnd); humo_heroe(C, auto, esc, t0, t1, tb, gol, rnd); lluvia_heroe(C, t0, t1, tb, rnd); hojas_heroe(C, t0, t1, rnd)
    # ---- golpes de luz con la cancion
    m = sh.macro([('pulse', C.lz.r, 1.55, .04, .34), ('pulse', C.lz.c, 1.12, .04, .34)]); [sh.fire(tq(b_, q_) + .01, m) for b_, q_ in ((48, 0), (48, 4), (48, 8), (48, 12), (49, 0), (49, 4))]; L.new.append({'1': '3662', '2': num(C.X0), '3': num(C.Y0 + 400), '51': str(C.todo), '36': '1', '20': '4'})
    print('   heroe: piezas', sum(o['1'] not in TRIG for o in L.new[i0:]), 'triggers', sum(o['1'] in TRIG for o in L.new[i0:]), 'escala al llegar', round(s0, 3), 'velocidad', round(av(t0)[1], 2), 'm/s', 'angulos', round(min(A), 2), round(max(A), 2))
def pantalla_(C, t0, t1):
    """la pantalla del puente: barras que suben y bajan con la musica, corona y MIZ de neon, y una linea de barrido."""
    q = C.px(-1, -905); lz, L, T = C.lz, C.L, C.T; v1 = L.channel(red(1)); v2 = L.channel(red(1)); q.box(552, 40, 1177, 248, (.040, .010, .020)); q.glow(861, 150, 250, 130, (1, .10, .24), .20, ch=C.ve(.20)); q.k.z += 1
    B = (((553, 573, 164), (1143, 1163, 164)), ((579, 599, 149), (1117, 1137, 149)), ((608, 629, 47), (1087, 1107, 47)), ((638, 658, 175), (1058, 1078, 175)), ((665, 685, 103), (1034, 1054, 101)), ((693, 713, 149), (1003, 1024, 149))); G = [L.group() for _ in B]; ce = C.punto(861, 240)
    for g, par in zip(G, B):
        for a, b, y in par: o = q.sub(gr=[g]); o.k.z = q.k.z; o.box(a, y, b, 240, (.98, .13, .25), ch=v1, step=0); q.glow((a + b) / 2, (y + 240) / 2 + 20, 26, (240 - y) * .6, (1, .10, .22), .12, step=0, hd=True)
    q.k.z += 3; K = ((1.30, .62, 1.10), (.74, 1.36, .86), (.62, 1.02, .55), (1.42, .70, 1.62), (.80, 1.44, .92), (1.24, .72, 1.40)); A = []                # cada pareja de barras sigue su propio compas: arranca de golpe y cae despacio
    for i, (g, (a, b, c)) in enumerate(zip(G, K)):
        R = [1., a, b, c, 1.]; ts = [.0, .238, .476, .714, .952]
        for j in range(4): r = max(.05, R[j + 1] / R[j]); A.append((ts[j] + .010 * i, 2067, esc_(g, ce, 1, round(max(r, 1 / r), 4), .08 if r > 1 else .20, 3 if r > 1 else 2, r < 1)))
    C.bucle(.9524, A)
    for y in (67, 86, 103, 125, 148, 172, 196, 218):
        for a, b in ((548, 720), (998, 1170)): q.box(a, y - 1.3, b, y + 1.3, (.042, .009, .019), step=0)
    q.box(552, 239.4, 1177, 249, (.040, .010, .020)); s = q.sub(); ro, bl = (1, .10, .25), (1, .86, .88); s.glow(861, 90, 84, 62, (1, .16, .30), .30); s.glow(858, 184, 118, 74, (1, .12, .27), .30)
    s.k.z += 1; s.poly([(824, 113), (896, 113), (902, 74), (882, 91), (861, 63), (840, 91), (818, 74)], bl, ch=v2); s.box(824, 116.5, 896, 121.5, bl, ch=v2); [s.disc(x, y, 5.2, bl, ch=v2, step=0) for x, y in ((819, 71), (861, 58), (903, 71))]; s.k.z += 1
    M = (((795, 227), (795, 137)), ((795, 141), (821, 186)), ((821, 186), (847, 141)), ((847, 137), (847, 227)), ((866, 137), (866, 227)), ((882, 142), (931, 142)), ((928, 144), (884, 220)), ((880, 222), (931, 222)))
    for w, c, ch in ((16, ro, v1), (9.6, bl, v2)): s.k.z += 1; [s.line(a[0] - 2.4 * (a[1] == b[1]) * (w > 10), a[1] + (2.6 if a[0] == b[0] and w > 10 else 0) * (1 if a[1] > b[1] else -1), b[0] + 2.4 * (a[1] == b[1]) * (w > 10), b[1] - (2.6 if a[0] == b[0] and w > 10 else 0) * (1 if a[1] > b[1] else -1), w * (.92 if a[0] != b[0] and a[1] != b[1] else 1), c, ch=ch, step=0) for a, b in M]
    li = L.group(); s.k.z += 1; s.box(554, 44, 1175, 50, (1, .40, .50), ch=C.ve(.12), gr=[li]); C.bucle(1.9, [(0, 901, mov_(li, 0, -186 * C.e, 1.86, 0)), (1.88, 901, mov_(li, 0, 186 * C.e, 0, 0))]); m = C.sh.macro([('pulse', v1, 1.5, .04, .34), ('pulse', v2, 1.0, .05, .30)]); T.color(.06, v2, red(.86)); [C.sh.fire(tq(b, u) + .01, m) for b, u in ((48, 0), (48, 4), (48, 8), (48, 12), (49, 0), (49, 2), (49, 4), (49, 6))]
def banderas(C, t0, t1):
    """dos estandartes de tela con sus pliegues: seis tiras que ondean, cada una un poco despues que la de arriba y con mas vuelo."""
    Y = (217, 238, 259, 285, 312, 331, 352); G = [C.L.group() for _ in range(6)]; q = C.px(-1, -850); Q = ((.34, .010, .042), (.46, .014, .055), (.94, .070, .160), (1.0, .090, .180), (.44, .014, .056), (.68, .030, .092)); X = (0, .30, .335, .52, .66, .685, 1); B = (.86, .52, 1.02, 1.12, .60, .97); D = (0, 0, -3, -7, 0, 1.5)
    for x0, x1 in ((241, 297), (1440, 1499)):
        w = x1 - x0
        for i in range(5, -1, -1):
            o = q.sub(gr=[G[i]]); o.k.z = q.k.z + (5 - i) * 2; c = Q[i]
            for a, b, l, d in zip(X, X[1:], B, D): d0, d1 = d * (i in (2, 4, 5)), d * (i in (1, 3, 4)); o.box(x0 + w * a, Y[i] + d0 - (3 if i else 0), x0 + w * b + .5, Y[i + 1] + d1 + 3, sc(c, l), step=0)
        q.box(x0 - 14, 206, x1 + 14, 210, (.150, .115, .165)); q.box(x0 - 3, 212, x1 + 3, 214, (.090, .070, .098)); q.box(x0, 214.5, x1, 218, (1, .16, .26), ch=C.lz.r, zo=q.k.z + 14)
    q.k.z += 16; C.bucle(1.42, [x for i, g in enumerate(G) if i for x in C.mece(g, 1.55 * i ** 1.12, .30 * i, 1.42, .085 * i)])
def detalles(C, auto, cuerpo, z, t0, t1, tb, rnd):
    """limpiaparabrisas que barren, gotas que resbalan por el cofre y salpicaduras de lluvia en el techo."""
    T, L = C.T, C.L; q = C.px(3, z, [auto, cuerpo])
    for i, (x, y, l, a, gi) in enumerate(((800, 319, 212, 3, 21), (1012, 331, 186, 2.5, 15))):
        g, c = L.group(), C.punto(x, y, auto, cuerpo); o = q.sub(gr=[g]); X = x + l * math.cos(math.radians(a)); Y = y + l * math.sin(math.radians(a)); o.line(x, y, X, Y, 4.6, (.012, .010, .016)); o.line(x + 6, y - 1.6, X, Y - 1.6, 1.5, (.150, .125, .172)); q.disc(x, y, 5, (.05, .04, .06))
        for j in range(4): T.rot(t0 + .10 + .70 * j, g, c, -gi if j % 2 == 0 else gi, .56, 1, 1.6)
    q.k.z += 4; G = [L.group() for _ in range(3)]; techo = ((490, 288), (520, 269), (560, 251), (600, 239), (640, 231), (680, 231), (760, 239), (840, 246), (920, 256), (1000, 268), (1080, 293), (1160, 330), (1280, 367), (1360, 374), (1440, 388), (1520, 415)); P = lambda u: tuple(np.interp(u, range(len(techo)), [p[k] for p in techo]) for k in (0, 1))
    for i in range(26):                                                       # gotas gordas en el cofre: con el frenon se van hacia adelante
        x, y = rnd.uniform(930, 1500), 0; y = np.interp(x, (930, 1250, 1500), (338, 356, 392)) + rnd.uniform(4, 34) * (1 - .3 * (x > 1400)); r = rnd.choice((.8, 1.0, 1.4)); o = q.sub(gr=[G[i % 3]], hd=i % 2 == 0); o.disc(x, y, r * 1.5, (.74, .68, .82), ry=r, step=0, ch=C.ve(.58))
    q.k.z += 3; [T.move(tb - .10 + .05 * i, g, (26 + 9 * i) * C.e, -(6 + 2 * i) * C.e, .75, 3, 1.8) for i, g in enumerate(G)]; S = [L.group() for _ in range(4)]
    for i in range(28):
        x, y = P(rnd.uniform(0, len(techo) - 1)); o = q.sub(gr=[S[i % 4]], hd=i % 2 == 1); h = rnd.uniform(4, 8); [o.line(x + dx * .3, y - .5, x + dx, y - h * k, 1.0, GOT, step=0, ch=C.ve(.42)) for dx, k in ((-4, .8), (.6, 1.1), (4.6, .7))]
    C.bucle(.32, [(round(.08 * i + d_, 3), 1049, ver_(g, on)) for i, g in enumerate(S) for d_, on in ((0, 1), (.07, 0))]); [T.toggle(.05, g, False) for g in S]
def faros(C, auto, cuerpo, z, tb, t1, golpe, rnd):
    """el faro se prende por partes, de adentro hacia afuera; con el prenden el panel, el halo, el destello y su reflejo en el agua."""
    T, L, sh = C.T, C.L, C.sh; ch = L.channel(red(1.0)); q = C.px(3, z, [auto, cuerpo]); lin = lambda A, B, u: (A[0] + (B[0] - A[0]) * u, A[1] + (B[1] - A[1]) * u); S = [L.group() for _ in range(6)]; ha, pi_ = L.group(), L.group(); [T.toggle(.05, g, False) for g in S]
    for n, (A, B, D, E) in ((5, ((890, 397), (1267, 465), (1272, 482), (910, 425))), (2, ((1571, 452), (1592, 467), (1584, 497), (1565, 479)))):
        for i in range(n): u, v = i / n - (.002 if i else 0), (i + 1) / n; o = q.sub(gr=[S[i if n == 5 else i + 2]], ch=ch); o.quad(lin(A, B, u), lin(A, B, v), lin(E, D, v), lin(E, D, u), BRI, step=0)
    q.k.z += 2; o = q.sub(gr=[S[5]]); o.quad((912, 427), (1271, 484), (1276, 503), (961, 456), LIL); o.quad((1591, 467), (1622, 500), (1584, 516), (1576, 492), LIL); o.line(912, 426, 1270, 483, 1.8, (.36, .32, .40)); q.k.z = o.k.z + 1
    for i in range(5): T.toggle(tb + .034 * i, S[i], True)
    T.toggle(tb + .15, S[5], True); h = C.px(5, -900, [auto, cuerpo, ha])
    for x, y, rx, ry, v, c in ((1080, 440, 330, 120, .20, (.80, .76, .88)), (1080, 440, 230, 56, .30, (.92, .89, .98)), (1590, 474, 90, 72, .30, (.86, .82, .94)), (1250, 470, 620, 230, .07, (.66, .60, .76)), (1080, 440, 470, 3.4, .20, (.92, .88, 1)), (1582, 474, 150, 2.6, .20, (.92, .88, 1)), (930, 408, 60, 44, .30, (1, 1, 1))): h.glow(x, y, rx, ry, c, v)
    r = C.px(1, -915, [pi_])
    for x, y, rx, ry, v in ((1090, 772, 260, 60, .20), (1080, 768, 130, 50, .12), (1590, 752, 62, 44, .20), (1240, 738, 420, 20, .12)): r.glow(x, y, rx, ry, (.78, .73, .86), v)
    for i in range(12): x = rnd.gauss(1080, 90) if i % 4 else rnd.gauss(1590, 22); y = 746 + 6.6 * i; o = r.sub(gr=[C.rz_[i % 3]]) if hasattr(C, 'rz_') else r; o.disc(x, y, rnd.uniform(26, 80) if i % 4 else rnd.uniform(12, 30), (.86, .80, .96), ry=1.3, ch=C.ve(.20), step=0, hd=i % 2 == 1)
    for g in (ha, pi_): T.alpha(.06, g, 0); T.alpha(tb + .06, g, 1, .14); T.alpha(tb + .34, g, .66, .5)
    m = sh.macro([('pulse', ch, 1.0, .05, .3)]); sh.fire(tb + .02, golpe); T.shake(tb + .02, .5, .12)
    for g_ in (tq(49), tq(49, 4)): T.alpha(g_, ha, 1, .05); T.alpha(g_ + .10, ha, .66, .30); T.alpha(g_, pi_, 1, .05); T.alpha(g_ + .10, pi_, .66, .30); sh.fire(g_, m); sh.fire(g_ + .01, golpe)
def chorro(C, t, x, y, a0, a1, v0, v1, n, l, rnd, op=.58, tono=((.86, .80, .92), (.98, .66, .74), (.72, .64, .80), (1, .84, .70))):
    """un golpe de gotas: rayitas alargadas en la direccion en que salen (como se ven con el obturador abierto), todas en el mismo tiro parabolico, un poco en camara lenta."""
    T, L, e = C.T, C.L, C.e; G = 9.81 * 385 * .62; a, v = math.radians(rnd.uniform(a0, a1)), rnd.uniform(v0, v1); vx, vy = v * math.cos(a), v * math.sin(a); g = L.group(); j0 = len(L.new); o = C.px(5, -950, [g]); d = min(.62, (vy + math.sqrt(vy * vy + 2 * G * 16)) / G)
    for j in range(n):
        b = a + rnd.gauss(0, .24); u = rnd.uniform(0, 1) ** .8; r = rnd.uniform(.45, 1.15); q = 74 * u; X, Y = x + rnd.gauss(0, 7) + q * math.cos(b), y - q * math.sin(b) + rnd.gauss(0, 3)
        if j % 5 == 4: o.k.disc(C.X(X), C.Y(Y), rnd.uniform(1.4, 2.4) * e, rnd.choice(tono), step=0, ch=C.ve(op))
        else: o.k.rect(C.X(X), C.Y(Y), l * r * e, rnd.uniform(1.1, 2.4) * e, rnd.choice(tono), rot=math.degrees(b) * .8 + math.degrees(a) * .2, step=0, ch=C.ve(op if u < .7 else .42), hd=j % 3 == 2)
    aparta(T, L, j0, g, t); bala(T, t, g, vx * e, vy * e, G * e, d); T.alpha(t + d * .55, g, 0, d * .45); T.toggle(t + d, g, False)
def rocio(C, t, x, y, dx, dy, r, d, rnd, c=(.60, .46, .57), v=.20, rot=14):
    """cortina de agua muy fina: manchas alargadas que salen de la llanta, se abren y se deshacen."""
    T, L, e = C.T, C.L, C.e; g = L.group(); j0 = len(L.new); o = C.px(5, -960, [g]); s_ = 1 if dx < 0 else -1; [o.glow(x - s_ * r * u, y - r * u * .26, r * w, r * w * .30, sc(c, rnd.uniform(.85, 1.15)), v, rot=-s_ * rot) for u, w in ((0, .62), (.55, .85), (1.15, 1.0))]; aparta(T, L, j0, g, t); T.move(t, g, dx * e, dy * e, d, 3, 1.7); T.alpha(t + d * .25, g, 0, d * .75); T.toggle(t + d, g, False)
def agua(C, auto, esc, av, t0, t1, tb, rnd):
    """la llanta parte los charcos: gotas en tiro parabolico y cortinas de agua fina; mas las ondas que deja la lluvia en el piso."""
    T, L, e = C.T, C.L, C.e; pon = lambda q, y, t: (FUGA[0] + (q - FUGA[0]) * esc(t), FUGA[1] + (y - FUGA[1]) * esc(t)); n = 0
    for i in range(40):
        t = t0 + .04 + .036 * i; v = av(t)[1] / av(t0)[1]
        if t > tb or v < .14: break
        k = .50 + .50 * v; m = i % 4
        if m == 3: chorro(C, t, *pon(316, 682, t), 118, 156, 420 * k, 700 * k, 7, 15 * k, rnd, op=.42)
        elif m == 1: chorro(C, t, *pon(846, 738, t), 26, 62, 380 * k, 640 * k, 7, 17 * k, rnd)
        else: chorro(C, t, *pon(738, 740, t), 116, 158, 560 * k, 980 * k, 11, 23 * k, rnd)
        if i % 3 == 0: rocio(C, t, *pon(716, 730, t), -150 * k, 54 * k, 78 * k, .52, rnd, v=.30, rot=24)
        if i % 5 == 1: rocio(C, t, *pon(300, 676, t), -96 * k, 30 * k, 50 * k, .46, rnd, c=(.76, .36, .46), v=.30, rot=20); rocio(C, t + .02, *pon(872, 738, t), 84 * k, 26 * k, 46 * k, .42, rnd, c=(.50, .42, .54), v=.20, rot=20)
    q = C.px(1, -930); R = [L.group() for _ in range(6)]; A = []
    for i, g in enumerate(R):                                                 # ondas de lluvia: crecen y se borran
        for j in range(3): y = rnd.uniform(612, 806); x = rnd.uniform(-10, 1880); w = 6 + (y - 590) * .085; o = L.group(); c = C.punto(x, y); q.aro(x, y, w, w * .27, (.62, .46, .58), gr=[g, o], ch=C.ve(.30), hd=j == 2); p = .95; d_ = round(.158 * i, 3); A += [(d_, 2067, esc_(o, c, 2.6, 2.6, p * .62, 3)), (round(d_ + p * .66, 3), 2067, esc_(o, c, 2.6, 2.6, 0, 0, True))]
        A += [(round(.158 * i, 3), 1007, alf_(g, 1, .03)), (round(.158 * i + .16, 3), 1007, alf_(g, 0, .42))]; T.alpha(.06, g, 0)
    C.bucle(1.0, A)
def humo_heroe(C, auto, esc, t0, t1, tb, gol, rnd):
    """escape que late en ralenti y resopla con cada acelerada; vaho de los frenos; niebla baja que cruza la recta."""
    T, L, e = C.T, C.L, C.e; k = C.px(-1, -700)
    for t, m, sp, r, dx, dy in ((t0 + .30, 5, .20, 74, -150, 34), (tb + .06, 6, .22, 92, -170, 60), (gol[0], 3, .05, 150, -250, 80), (gol[1], 3, .05, 165, -260, 84)): s = esc(t); x, y = FUGA[0] + (292 - FUGA[0]) * s, FUGA[1] + (656 - FUGA[1]) * s; vaho(C.sh, k.k, C.X(x), C.Y(y), t, dx * e, dy * e, 14 * e, r * e, 1.25, rnd, m=m, sp=sp, op=.20, c=(.62, .38, .48), tf=t1, suave=True)
    n = L.group(); q = C.px(5, -990, [n])
    for x, y, rx, ry, v in ((120, 640, 330, 70, .20), (-40, 690, 300, 62, .20), (420, 712, 260, 40, .12), (1700, 660, 300, 50, .12), (1500, 700, 260, 36, .12)): q.glow(x, y, rx, ry, (.46, .33, .42), v)
    T.move(t0, n, 120 * e, 8 * e, t1 - t0)
def lluvia_heroe(C, t0, t1, tb, rnd):
    """dos cortinas de lluvia; al prender los faros, las rayas que cruzan su luz brillan."""
    T, L, e = C.T, C.L, C.e
    for n, H, D, l, w, c, v, zl, z in ((34, 190., .40, 12, .34, (.62, .56, .68), .20, 1, -700), (17, 230., .27, 27, .55, (.82, .77, .88), .20, 5, -860)):
        dx = H * .16; g = L.group(); q = C.px(zl, z, [g])
        for i in range(n):
            x, y, s_ = rnd.uniform(-375, 375) - dx, rnd.uniform(-165 - H, -165), rnd.uniform(.7, 1.25); [q.k.rect(C.X0 + x + j * dx, C.Y0 + y + j * H, l * s_, w, c, rot=-80.9, step=0, ch=C.ve(v), hd=i % 2 == 0) for j in (0, 1, 2)]
        C.bucle(D + .004, [(0, 901, mov_(g, dx, H, 0, 0)), (0, 901, mov_(g, -dx, -H, D, 0))])
        if zl == 5:
            b = L.group(); o = C.px(5, -858, [g, b]); T.toggle(.05, b, False); T.toggle(tb + .10, b, True)
            for i in range(20): x, y, s_ = rnd.uniform(890, 1760), rnd.uniform(330, 330 + H / e), rnd.uniform(.5, 1.0); [o.k.rect(C.X(x) + j * dx, C.Y(y) + j * H, 15 * s_, .55, (1, .98, 1), rot=-80.9, step=0, ch=C.ve(.42)) for j in (0, 1)]
def hojas_heroe(C, t0, t1, rnd):
    """hojas que se suelta el arbol: caen de lado a lado y girando; dos pasan pegadas a la camara, fuera de foco."""
    T, L, e = C.T, C.L, C.e; k = C.px(5, -830)
    for i, (x, y, t, l, dx, dy) in enumerate(((1560, 190, .1, 13, -520, 470), (1640, 250, .7, 11, -430, 420), (1500, 130, 1.2, 12, -480, 380), (980, 60, .3, 14, -560, 560), (1720, 120, 1.7, 12, -360, 300), (620, 180, .9, 11, -420, 470))):
        g, c = L.group(), L.group(); o = k.k.la.put(GLOWS, C.X(x), C.Y(y), .05, .05, (0, 0, 0), gr=k.k.gr + [g, c]); o['135'] = '1'; hoja(k.k.sub(gr=[g]), C.X(x), C.Y(y), l * e * 1.5, rnd.uniform(0, 180), rnd.choice(((.62, .34, .11), (.48, .24, .09), (.70, .42, .16)))); d = min(2.3, t1 - t0 - t); p = d / 2.3; T.move(t0 + t, g, dx * p * e, -dy * p * e, d); T.rot(t0 + t, g, c, rnd.choice((-1, 1)) * 420 * p, d)
        [T.move(t0 + t + .46 * j, g, (34 if j % 2 else -34) * e, (10 if j % 2 else -10) * e, .46, 13, 2) for j in range(int(d / .46))]
    for x, y, t, r, dx, dy in ((1240, 300, .35, 34, -900, 330), (1900, 420, 1.75, 46, -1500, 210)): g = L.group(); o = k.sub(gr=[g]); o.k.glow(C.X(x), C.Y(y), r * e * 1.5, r * e * .8, (.20, .09, .035), rot=32, ch=C.ve(.76)); o.k.glow(C.X(x), C.Y(y), r * e, r * e * .5, (.40, .20, .07), rot=32, ch=C.ve(.58)); T.toggle(.05, g, False); T.toggle(t0 + t, g, True); T.move(t0 + t, g, dx * e, -dy * e, 1.0); T.toggle(t0 + t + 1.0, g, False)
