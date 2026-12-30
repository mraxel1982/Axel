"""gente17.py: personas articuladas de los lugares nuevos. Cada hueso es un grupo que gira en su articulacion; el cuerpo solo se mueve (asi el juego trabaja poco). Caminan de lado o bailan de frente."""
from vida17 import *
from esqueleto import ang, gira, envu, hueso
PIEL = [(.78, .54, .40), (.60, .38, .26), (.88, .66, .52), (.44, .27, .18), (.70, .46, .32)]; PELO = [(.07, .045, .035), (.16, .09, .05), (.34, .20, .10), (.05, .04, .05), (.42, .30, .16)]
sc_ = lambda c, k: tuple(max(0, min(1, v * k)) for v in c)
def gz(f, c, w): return math.exp(-(((f - c + .5) % 1 - .5) / w) ** 2)
def paso(f):
    """angulos (muslo, rodilla, pie) de una pierna al caminar."""
    return 24 * math.cos(2 * math.pi * (f - .02)) + 3, 5 + 14 * gz(f, .13, .07) + 58 * gz(f, .72, .12), -14 * gz(f, 0, .07) + 34 * gz(f, .62, .08) + 6 * gz(f, .82, .08)
LADO8 = ('camina', 'jala', 'jalado')
class Persona:
    """h: estatura en unidades del plano. acc: 'camina', 'baila0'..'baila5', 'espera', 'platica'. dir 1: mira a la derecha."""
    def __init__(s, lu, k, x, y, h=52, acc='camina', per=None, dir=1, seed=0, ropa=None, pant=None, piel=None, pelo=None, mujer=None, falda=None, t0=None, t1=None, fase=0., maleta=None, luz=(1., 1., 1.), gr=(), poco=True):
        r = s.r = random.Random(seed * 7 + 3); s.lu, s.L, s.k, s.x, s.y, s.h, s.dir = lu, lu.L, k, x, y, h, dir; s.t = (t0, t1); s.poco = poco; m = lambda c: tuple(min(1, a * b) for a, b in zip(c, luz)); s.piel = m(piel or r.choice(PIEL)); s.pelo = m(pelo or r.choice(PELO)); s.mujer = r.random() < .5 if mujer is None else mujer
        s.ropa = m(ropa or r.choice([(.62, .16, .14), (.80, .74, .66), (.18, .26, .34), (.70, .46, .12), (.20, .34, .26), (.46, .20, .34), (.30, .30, .32), (.86, .60, .52)])); s.pant = m(pant or r.choice([(.10, .12, .18), (.20, .24, .32), (.08, .08, .09), (.34, .28, .20)])); s.falda = (s.mujer and r.random() < .45) if falda is None else falda; s.gr = list(gr); s.acts = []
        s.per = per or (1.04 if acc in LADO8 else 1.90476 if acc == 'mira' else 2 * BEAT); s.n = 8 if acc in LADO8 else 4 if acc.startswith('baila') else 2; s.e = 0 if acc in LADO8 else 1; s.fase = fase; s.B = s.L.group(); s.rl = int(round(fase / s.per * s.n)) % s.n; s.fase = 0.; s.z0 = k.z; (s.lado if acc in LADO8 + ('mira',) else s.frente)(acc, maleta) ; ciclo(lu, s.per, s.acts, t0, t1); k.z = s.z0
    def Q(s, *P): return [(s.x + s.dir * a * s.h, s.y + b * s.h) for a, b in P]
    def tin(s, z, *gr): q = s.k.sub(gr=s.gr + [s.B] + list(gr)); q.z = s.z0 + z; return q
    def giro(s, padre, C, A):
        g = s.L.group(); c = s.lu.punto(s.k, *s.Q(C)[0], *s.gr, s.B, *padre); d = s.per / s.n
        for j in range(s.n):
            q = envu(A[(j + 1) % s.n] - A[j])
            if abs(q) > .5: s.acts.append((j * d, 1346, rot_(g, c, -q * s.dir, d, s.e)))
        return g
    def mueve(s, D):
        d = s.per / s.n
        for j in range(s.n):
            a, b = (D[(j + 1) % s.n][i] - D[j][i] for i in (0, 1))
            if abs(a) + abs(b) > .002: s.acts.append((j * d, 901, mov_(s.B, a * s.dir * s.h, b * s.h, d, s.e)))
    def miembro(s, C, L1, L2, A1, A2, z, dib):
        """dos huesos: angulos absolutos del primero y del segundo (0 = abajo, + = al frente) en cada clave."""
        p = lambda a, C, l: (C[0] + l * math.sin(math.radians(a)), C[1] - l * math.cos(math.radians(a))); g = s.giro([], C, A1); K = p(A1[0], C, L1); g2 = s.giro([g], K, [b - a for a, b in zip(A1, A2)]); T_ = p(A2[0], K, L2); q1, q2 = s.tin(z, g), s.tin(z, g, g2); dib(q1, q2, *s.Q(C, K, T_)); return g, g2, K, T_
    def lado(s, acc, maleta):
        h, F = s.h, [((j + s.rl) % s.n) / s.n for j in range(s.n)]; s.mueve([(0, .010 * math.cos(4 * math.pi * (f - .30))) for f in F]); R, P = s.ropa, s.pant
        def pierna(fase, c, z):
            A = [paso((f - fase) % 1) for f in F]; A1 = [a[0] for a in A]; A2 = [a[0] - a[1] for a in A]; pi = [a[2] * -1 for a in A]
            def d(q1, q2, C, K, T_): hueso(q1, C, K, .105 * h, .076 * h, c); hueso(q2, K, T_, .076 * h, .050 * h, sc_(c, .92))
            g, g2, K, T_ = s.miembro((0, .515), .245, .232, A1, A2, z, d); g3 = s.giro([g, g2], T_, pi); q = s.tin(z + 1, g, g2, g3); a = math.radians(A2[0] + 86 + pi[0]); hueso(q, *s.Q(T_, (T_[0] + .085 * math.sin(a), T_[1] - .085 * math.cos(a) - .004)), .046 * h, .034 * h, (.07, .06, .06))
        def brazo(fase, c, z):
            A1 = [-20 * math.cos(2 * math.pi * (f - fase)) for f in F]; A2 = [a + 16 + 8 * math.cos(2 * math.pi * (f - fase)) for a, f in zip(A1, F)]
            def d(q1, q2, C, K, T_): hueso(q1, C, K, .060 * h, .048 * h, c); hueso(q2, K, T_, .048 * h, .034 * h, sc_(c, 1.08)); q2.disc(*T_, .023 * h, s.piel)
            s.miembro((-.005, .79), .165, .155, A1, A2, z, d)
        brazo(.5, sc_(R, .62), 0); pierna(.5, sc_(P, .66), 1); pierna(0, P, 4); q = s.tin(7); Q = s.Q
        q.poly(Q((-.075, .80), (-.055, .845), (.04, .85), (.075, .80), (.085, .66), (.070, .50), (-.075, .50), (-.085, .64)), R); q.poly(Q((.03, .845), (.075, .80), (.085, .66), (.070, .50), (.030, .50)), sc_(R, 1.22)); q.poly(Q((-.075, .80), (-.085, .64), (-.075, .50), (-.045, .50), (-.050, .80)), sc_(R, .70))
        if s.falda: q.poly(Q((-.075, .54), (.070, .54), (.125, .33), (-.125, .33)), sc_(R, .9)); q.poly(Q((.02, .54), (.070, .54), (.125, .33), (.05, .33)), sc_(R, 1.15))
        s.cabeza(q, 1); brazo(0, sc_(R, 1.05), 14)
        if maleta: c = maleta; q = s.tin(13); x, y = -.36, .02; q.box(*Q((x - .10, y + .02))[0], *Q((x + .10, y + .36))[0], c); q.box(*Q((x + .03, y + .02))[0], *Q((x + .10, y + .36))[0], sc_(c, 1.3)); [q.box(*Q((x + a, y + .05))[0], *Q((x + a + .012, y + .33))[0], sc_(c, .55)) for a in (-.07, -.02, .03)]; [q.disc(*Q((x + a, y))[0], .022 * h, (.05, .05, .05)) for a in (-.07, .07)]; q.line(*Q((x + .06, y + .36))[0], *Q((-.10, .48))[0], .012 * h, (.62, .62, .62))
    def cabeza(s, q, lado=0, cara=True):
        h, Q = s.h, s.Q; a = .012 * lado; q.box(*Q((-.028 + a, .825))[0], *Q((.028 + a, .875))[0], sc_(s.piel, .72)); c = Q((a, .915))[0]
        if s.mujer: [q.disc(*Q((a - .02 * lado + u, v))[0], w * h, s.pelo, ry=v2 * h) for u, v, w, v2 in ((0, .90, .072, .085), (-.045 * (1 if lado else 1), .84, .034, .080), (.045 * (0 if lado else 1) - .055 * lado, .84, .034, .080))]
        else: q.disc(*Q((a - .010 * lado, .930))[0], .064 * h, s.pelo, ry=.062 * h)
        q.disc(*Q((a + .014 * lado, .908))[0], .050 * h, s.piel, ry=.060 * h); q.disc(*Q((a - .012 * lado, .953))[0], .054 * h, s.pelo, ry=.026 * h)
        if s.h > 40 and cara:
            if lado: q.disc(*Q((a + .042, .915))[0], .007 * h, (.06, .04, .04), ry=.010 * h); q.disc(*Q((a + .064, .902))[0], .010 * h, sc_(s.piel, .95))
            else: [q.disc(*Q((v, .915))[0], .008 * h, (.06, .04, .04), ry=.011 * h) for v in (-.020, .020)]; q.box(*Q((-.016, .882))[0], *Q((.016, .888))[0], (.55, .16, .14))
    # ---- de frente: bailes. Claves en 4 tiempos de medio compas
    BAILES = {'baila0': dict(b=[(-.03, -.03), (0, 0), (.03, -.03), (0, 0)], bi=[(-150, -172), (-120, -150), (-155, -178), (-120, -150)], bd=[(120, 150), (155, 178), (120, 150), (150, 172)], pi=[(-14, 6), (-8, -4), (-20, 10), (-8, -4)], pd=[(20, -10), (8, 4), (14, -6), (8, 4)]),
              'baila1': dict(b=[(0, -.05), (0, 0), (0, -.05), (0, 0)], bi=[(-40, -130), (-70, -160), (-40, -130), (-20, -60)], bd=[(40, 130), (20, 60), (40, 130), (70, 160)], pi=[(-24, 14), (-10, -2), (-24, 14), (-10, -2)], pd=[(24, -14), (10, 2), (24, -14), (10, 2)]),
              'baila2': dict(b=[(-.05, 0), (.0, -.03), (.05, 0), (0, -.03)], bi=[(-100, -80), (-60, -100), (-80, -120), (-60, -100)], bd=[(80, 120), (60, 100), (100, 80), (60, 100)], pi=[(-6, 0), (-16, 8), (-22, 4), (-16, 8)], pd=[(22, -4), (16, -8), (6, 0), (16, -8)]),
              'baila3': dict(b=[(0, 0), (.02, -.045), (0, 0), (-.02, -.045)], bi=[(-170, -186), (-160, -140), (-170, -186), (-160, -140)], bd=[(170, 186), (160, 140), (170, 186), (160, 140)], pi=[(-8, 0), (-22, 14), (-8, 0), (-22, 14)], pd=[(8, 0), (22, -14), (8, 0), (22, -14)]),
              'baila4': dict(b=[(.03, -.02), (-.03, -.02), (.03, -.02), (-.03, -.02)], bi=[(-30, -100), (-140, -170), (-30, -100), (-140, -170)], bd=[(140, 170), (30, 100), (140, 170), (30, 100)], pi=[(-10, 0), (-20, 8), (-10, 0), (-20, 8)], pd=[(20, -8), (10, 0), (20, -8), (10, 0)]),
              'espera': dict(b=[(0, 0), (0, -.008)], bi=[(-9, 4), (-11, 6)], bd=[(9, -4), (11, -6)], pi=[(-5, 0), (-5, 0)], pd=[(5, 0), (5, 0)]), 'platica': dict(b=[(0, 0), (.01, -.010)], bi=[(-9, 4), (-11, 6)], bd=[(20, 110), (28, 140)], pi=[(-5, 0), (-5, 0)], pd=[(5, 0), (5, 0)])}
    def frente(s, acc, _):
        D = {a: v[s.rl:] + v[:s.rl] for a, v in s.BAILES[acc].items()}; h, Q, R, P = s.h, s.Q, s.ropa, s.pant; s.mueve(D['b'])
        def pierna(sg, A, c, z):
            def d(q1, q2, C, K, T_): hueso(q1, C, K, .098 * h, .070 * h, c); hueso(q2, K, T_, .070 * h, .048 * h, sc_(c, .92)); q2.disc(T_[0] + sg * s.dir * .012 * h, T_[1] - .012 * h, .040 * h, (.07, .06, .06), ry=.022 * h)
            s.miembro((sg * .045, .505), .235, .225, [a for a, _ in A], [b for _, b in A], z, d)
        def brazo(sg, A, c, z):
            def d(q1, q2, C, K, T_): hueso(q1, C, K, .056 * h, .045 * h, c); hueso(q2, K, T_, .042 * h, .032 * h, s.piel if s.mujer else sc_(c, 1.08)); q2.disc(*T_, .024 * h, s.piel)
            s.miembro((sg * .098, .785), .160, .150, [a for a, _ in A], [b for _, b in A], z, d)
        pierna(-1, D['pi'], sc_(P, .80), 1); pierna(1, D['pd'], P, 3); q = s.tin(6); q.poly(Q((-.115, .80), (-.05, .842), (.05, .842), (.115, .80), (.085, .64), (.090, .49), (-.090, .49), (-.085, .64)), R); q.poly(Q((.03, .842), (.05, .842), (.115, .80), (.085, .64), (.090, .49), (.035, .49)), sc_(R, 1.25)); q.poly(Q((-.115, .80), (-.05, .842), (-.045, .60), (-.050, .49), (-.090, .49), (-.085, .64)), sc_(R, .72))
        if s.falda: q.poly(Q((-.088, .53), (.088, .53), (.150, .34), (-.150, .34)), sc_(R, .92)); q.poly(Q((.02, .53), (.088, .53), (.150, .34), (.05, .34)), sc_(R, 1.2))
        s.cabeza(q); brazo(-1, D['bi'], sc_(R, .85), 12); brazo(1, D['bd'], sc_(R, 1.1), 15)
