"""Personas propias hechas con volumenes suaves (distancias con union suave) y ropa por piezas. Materiales: 21 piel, 22 chaqueta, 23 pantalon, 24 zapato, 25 pelo, 26 camiseta, 27 detalle claro, 28 objeto."""
from malla import *
from skimage.measure import marching_cubes
U = lambda v: A(v, float) / max(1e-9, np.linalg.norm(v))
def cap(P, a, b, ra, rb=None):
    a, b = A(a, float), A(b, float); rb = ra if rb is None else rb; d = b - a; t = np.clip(((P - a) @ d) / max(1e-9, d @ d), 0, 1); return np.linalg.norm(P - a - t[..., None] * d, axis=-1) - (ra + (rb - ra) * t)
def eli(P, c, r, R=None):
    q = P - A(c, float); r = A(r, float); q = q if R is None else q @ R; k0 = np.linalg.norm(q / r, axis=-1); k1 = np.linalg.norm(q / (r * r), axis=-1); return k0 * (k0 - 1) / np.maximum(k1, 1e-9)
def smin(L, k):
    d = L[0]
    for e in L[1:]: h = np.clip(.5 + .5 * (e - d) / k, 0, 1); d = e + (d - e) * h - k * h * (1 - h)
    return d
def solid(M, parts, mat, k=.03, h=.011, cut=None):
    """parts: lista de (tipo, ...). Malla de la union suave."""
    lo, hi = A([9, 9, 9.]), A([-9, -9, -9.])
    for p in parts:
        if p[0] == 'c': r = max(p[3], p[4] if len(p) > 4 else p[3]); pts = A([p[1], p[2]], float); lo, hi = np.minimum(lo, pts.min(0) - r), np.maximum(hi, pts.max(0) + r)
        else: r = max(p[2]); lo, hi = np.minimum(lo, A(p[1]) - r), np.maximum(hi, A(p[1]) + r)
    lo, hi = lo - 3 * h - k, hi + 3 * h + k; ax = [np.arange(a, b, h) for a, b in zip(lo, hi)]; P = np.stack(np.meshgrid(*ax, indexing='ij'), -1).astype(np.float32); D = smin([cap(P, *p[1:]) if p[0] == 'c' else eli(P, *p[1:]) for p in parts], k)
    if cut is not None: D = np.maximum(D, cut(P))
    V, F, N, _ = marching_cubes(D, 0, spacing=(h, h, h)); M.add(V + lo, F, mat, N); return M
def fig(pose=None, **kw):
    """pose: angulos simples en vectores (x derecha de la figura, y arriba, z hacia donde mira)."""
    p = dict(h=1.75, fem=False, lean=(0, 0), twist=0, head=(0, 0), armL=((-.35, -1, .05), (-.10, -1, .25)), armR=((.35, -1, .05), (.10, -1, .25)), legL=((-.10, -1, 0), (-.02, -1, -.04)), legR=((.10, -1, 0), (.02, -1, -.04)), hair='corto', wind=(0, 0, 0), coat='chaqueta', footL=(-.12, 0, 1), footR=(.12, 0, 1), pelvis=None, obj=None); p.update(pose or {}); p.update(kw); f = p['fem']; M = Mesh(); s = p['h'] / 1.75
    SH, HP, TH, SHN, UA, FA = (.165, .098, .43, .42, .27, .245) if f else (.195, .092, .43, .425, .285, .255); pel = A(p['pelvis'] if p['pelvis'] is not None else (0, .93, 0), float); T = rot(yaw=p['twist'], pitch=p['lean'][0], roll=p['lean'][1]); up = lambda x, y, z: pel + A([x, y, z]) @ T.T; neck = up(0, .50, -.01); hd = neck + A([0, .165, .025]) @ (T @ rot(yaw=p['head'][0], pitch=p['head'][1])).T; HR_ = T @ rot(yaw=p['head'][0], pitch=p['head'][1]); shL, shR = up(-SH, .445, 0), up(SH, .445, 0)
    def limb(o, a, b, l1, l2): j = o + U(a) * l1; return j, j + U(b) * l2
    def ik(o, t, pole):
        t = A(t, float) / s; d = t - o; L_ = min(np.linalg.norm(d), (UA + FA) * .995); d = U(d); a = (UA ** 2 - FA ** 2 + L_ ** 2) / (2 * L_); q = A(pole, float); q = U(q - d * (q @ d)); return o + d * a + q * math.sqrt(max(0, UA ** 2 - a * a)), o + d * L_
    eL, hL = ik(shL, *p['ikL']) if p.get('ikL') else limb(shL, *p['armL'], UA, FA); eR, hR = ik(shR, *p['ikR']) if p.get('ikR') else limb(shR, *p['armR'], UA, FA); hpL, hpR = pel + A([-HP, -.03, 0]) @ rot(yaw=p['twist'] * .4).T, pel + A([HP, -.03, 0]) @ rot(yaw=p['twist'] * .4).T; kL, fL = limb(hpL, *p['legL'], TH, SHN); kR, fR = limb(hpR, *p['legR'], TH, SHN)
    # piernas
    w = .9 if f else 1.0
    for a, k, e, ft in ((hpL, kL, fL, p['footL']), (hpR, kR, fR, p['footR'])):
        solid(M, [('c', a, k, .088 * w, .060 * w), ('c', k, e + (k - e) * .06, .060 * w, .047 * w), ('e', k * .45 + e * .55 + A([0, .03, -.012]), (.058 * w, .13, .060 * w))], 23, .03); d = U(ft); t = e + d * .15 + A([0, -.045, 0]); solid(M, [('c', e + A([0, -.035, 0]) - d * .03, t, .046, .036), ('c', e + A([0, .02, 0]), e + A([0, -.03, 0]), .044, .046)], 24, .03, cut=lambda P, y=e[1] - .075: y - P[..., 1])
    solid(M, [('e', pel + A([0, .015, 0]), (.155 if f else .160, .105, .108)), ('c', hpL, hpL * .7 + kL * .3, .090 * w, .082 * w), ('c', hpR, hpR * .7 + kR * .3, .090 * w, .082 * w)], 23, .05)
    # torso y brazos
    if f: tors = [('e', up(0, .33, .01), (.145, .165, .100), T), ('e', up(0, .12, 0), (.112, .13, .085), T), ('e', up(0, .37, .045), (.125, .07, .085), T)]
    else: tors = [('e', up(0, .33, 0), (.185, .185, .118), T), ('e', up(0, .10, 0), (.150, .16, .104), T)]
    tors += [('c', up(-SH * .9, .43, 0), up(SH * .9, .43, 0), .062, .062)]
    if p['coat'] == 'chaqueta': tors += [('e', up(0, .02, 0), (.168 if not f else .13, .075, .118 if not f else .095), T)]
    if p['coat'] == 'capucha': tors += [('e', up(0, .02, 0), (.168, .075, .118), T), ('e', up(0, .50, -.085), (.125, .085, .075), T)]
    solid(M, tors + [('c', shL, shL * .6 + eL * .4, .066 * w, .058 * w), ('c', shR, shR * .6 + eR * .4, .066 * w, .058 * w)], 22, .045)
    for a, e, h in ((shL, eL, hL), (shR, eR, hR)):
        solid(M, [('c', a, e, .064 * w, .052 * w), ('c', e, e + (h - e) * .93, .053 * w, .042 * w)], 22, .025); d = U(h - e); solid(M, [('c', h - d * .015, h + d * .045, .032 * w, .034 * w), ('c', h + d * .05, h + d * .105, .030 * w, .016 * w)], 21, .02)
    # cuello y cabeza
    solid(M, [('c', neck - A([0, .03, 0]), hd - A([0, .05, .01]), .050 * w, .047 * w)], 21, .02)
    q = lambda x, y, z: hd + A([x, y, z]) @ HR_.T
    solid(M, [('e', q(0, .025, 0), (.076, .098, .092), HR_), ('e', q(0, -.055, .025), (.055, .060, .062), HR_), ('e', q(0, -.02, .095), (.011, .022, .014), HR_)], 21, .025); W = A(p['wind'], float)
    if p.get('cara', True):
        for sx in (-1, 1): solid(M, [('e', q(sx * .030, .012, .079), (.0125, .0075, .010), HR_)], 29, .004, h=.004); solid(M, [('c', q(sx * .016, .034, .083), q(sx * .046, .036, .070), .0045, .0035)], 29, .004, h=.004); solid(M, [('e', q(sx * .076, -.002, -.004), (.012, .024, .016), HR_)], 21, .008, h=.006)
        solid(M, [('e', q(0, -.066, .080), (.021, .0075, .010), HR_)], 30, .004, h=.004)
    if p['hair'] == 'corto': solid(M, [('e', q(0, .055, -.012), (.084, .084, .098), HR_), ('e', q(0, .10, .035), (.066, .035, .062), HR_), ('e', q(0, .01, -.052), (.078, .075, .060), HR_)], 25, .03, cut=lambda P: -(((P - q(0, .035, .055)) @ HR_)[..., 1] + 2.2 * np.maximum(0, -((P - q(0, .035, .055)) @ HR_)[..., 2])) * .4)
    elif p['hair'] in ('largo', 'coleta'):
        L_ = [('e', q(0, .045, -.015), (.090, .092, .104), HR_), ('e', q(0, -.02, -.050), (.088, .110, .066), HR_)]
        if p['hair'] == 'largo':
            for x, l in ((-.062, .25), (-.03, .30), (0, .33), (.03, .30), (.062, .25)): a = q(x, -.05, -.055); b = a + A([x * .3, -l * .55, -.03]) + W * .35; c = b + A([x * .2, -l * .5, .005]) + W; L_ += [('c', a, b, .042, .036), ('c', b, c, .036, .014)]
        else: a = q(0, .07, -.105); b = a + A([0, -.03, -.06]) + W * .3; c = b + A([0, -.17, -.01]) + W * .8; d = c + A([0, -.15, .02]) + W * .9; L_ += [('c', a, b, .030, .036), ('c', b, c, .040, .034), ('c', c, d, .034, .010)]
        solid(M, L_, 25, .03, cut=lambda P: -(((P - q(0, .035, .060)) @ HR_)[..., 1] * .5 + 1.6 * np.maximum(0, -((P - q(0, .035, .060)) @ HR_)[..., 2])) if True else None)
    elif p['hair'] == 'gorra': solid(M, [('e', q(0, .050, -.008), (.086, .080, .100), HR_), ('e', q(0, .040, .105), (.066, .014, .062), HR_)], 27, .015, cut=lambda P: -(((P - q(0, .035, .0)) @ HR_)[..., 1])); solid(M, [('e', q(0, .005, -.045), (.077, .070, .058), HR_)], 25, .02)
    if p.get('cascos'):
        for sx in (-1, 1): solid(M, [('e', q(sx * .088, .004, -.004), (.026, .046, .042), HR_)], 28, .01, h=.007)
        B_ = [q(.092 * math.cos(a), .02 + .125 * math.sin(a), -.006) for a in np.linspace(0, math.pi, 9)]; solid(M, [('c', a, b, .012, .012) for a, b in zip(B_, B_[1:])], 28, .01, h=.007)
    if p.get('gafas'): solid(M, [('e', q(0, .014, .062), (.070, .021, .038), HR_)], 28, .01, h=.006)
    if p['obj'] == 'tel': d = hR + U(hR - eR) * .11; M.box(d, (.075, .15, .010), 28)
    if p['obj'] == 'varas':
        for e, h in ((eL, hL), (eR, hR)): d = U(h - e); M.cyl(h + d * .04, h + d * .42, .017, 28, n=14)
    if s != 1: V = M.V; M.V = [v * s for v in V]
    M.J = dict(hL=hL * s, hR=hR * s, eL=eL * s, eR=eR * s, hd=hd * s, pel=pel * s, fL=fL * s, fR=fR * s); return M
POSES = dict(
    cruzado=dict(armL=((-.30, -.95, .20), (.95, .05, .30)), armR=((.30, -.95, .20), (-.95, .12, .42)), legL=((-.12, -1, .22), (.10, -1, -.10)), legR=((.02, -1, .30), (-.24, -1, -.08)), footR=(-.25, 0, 1), head=(18, -4)),
    cadera=dict(armL=((-.35, -1, -.05), (-.05, -1, .10)), armR=((.72, -.75, -.15), (-.80, -.42, .32)), legL=((-.05, -1, .02), (.0, -1, 0)), legR=((.20, -1, .05), (.06, -1, -.04)), lean=(0, 5), head=(-15, 0)),
    arriba=dict(armL=((-.42, .90, .05), (-.10, 1, .05)), armR=((.42, .90, .05), (.10, 1, .05)), legL=((-.20, -1, 0), (-.12, -1, 0)), legR=((.20, -1, 0), (.12, -1, 0))),
    andar=dict(armL=((-.15, -1, .35), (0, -.8, .6)), armR=((.15, -1, -.35), (.05, -1, -.05)), legL=((-.05, -1, -.40), (0, -.85, -.50)), legR=((.05, -1, .38), (.0, -1, .06))))
