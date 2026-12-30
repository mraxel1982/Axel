"""s13.py: el espacio: asteroides (secos y con lava en las grietas), planeta con anillos, luna, la Tierra, estacion, satelite roto y un astronauta. 1 m = 30 u."""
import sys, numpy as np
from b3 import *
from util import *
from mathutils import noise
que = sys.argv[1:]
U = 30.
def fbm(p, o=4, r=.5, l=2.1):
    v = 0.; a = 1.
    for _ in range(o): v += a * noise.noise(p); p = p * l; a *= r
    return v
def asteroide(S, m, c, R, sem, sx=1., sy=1., sz=1., n=150, k=.42, crat=16, lava=None, prof=.16, fino=.13, hondo=1., chico=1.):
    """piedra del espacio: bola con bultos, crateres y (si hay lava) grietas por donde se ve el fondo encendido."""
    r = random.Random(sem); o = Vector((sem * 5.3, sem * 1.7, sem * .9)); C = []
    for i in range(crat): d = Vector((r.gauss(0, 1), r.gauss(-.9, 1), r.gauss(0, 1))).normalized(); C.append((d, chico * r.uniform(.10, .42) * (1.25 if i < 3 else .8)))
    V = []; j_ = n // 2
    for j in range(j_ + 1):
        for i in range(n):
            a, b = math.pi * j / j_, 2 * math.pi * i / n; d = Vector((math.sin(a) * math.cos(b), math.sin(a) * math.sin(b), math.cos(a))); q = 1 + k * fbm(d * 1.05 + o, 2) + fino * fbm(d * 4.2 + o, 4, .55)
            for e, w in C:
                t = d.angle(e, 9) / w
                if t < 1.45: q += hondo * w * (-.34 * (1 - min(1, t) ** 2) + .11 * math.exp(-((t - 1.03) / .20) ** 2))
            if lava:
                g = abs(noise.noise(d * lava + o * 2)) + .35 * abs(noise.noise(d * lava * 2.3 - o)); w = max(0, 1 - g / .115); q -= prof * w ** .6
            V.append((c[0] + d.x * q * R * sx, c[1] + d.y * q * R * sy, c[2] + d.z * q * R * sz))
    S.malla(m, V, [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for j in range(j_) for i in range(n)])
    if lava:
        V = []; n2 = 90; j2 = 45
        for j in range(j2 + 1):
            for i in range(n2): a, b = math.pi * j / j2, 2 * math.pi * i / n2; d = Vector((math.sin(a) * math.cos(b), math.sin(a) * math.sin(b), math.cos(a))); q = 1 + k * fbm(d * 1.05 + o, 2) - prof * .62; V.append((c[0] + d.x * q * R * sx, c[1] + d.y * q * R * sy, c[2] + d.z * q * R * sz))
        S.malla('magma', V, [(j * n2 + i, (j + 1) * n2 + i, (j + 1) * n2 + (i + 1) % n2, j * n2 + (i + 1) % n2) for j in range(j2) for i in range(n2)])
def mats(S):
    S.mat('roca', (.235, .195, .165), .92, tex='concreto', esc=1.5, bump=.55, k=.9); S.mat('rocan', (.115, .092, .080), .9, tex='concreto', esc=1.5, bump=.55, k=.9); S.emi('magma', (1, .13, .006), 2.6)
    S.mat('blanco', (.72, .71, .68), .45, tex='ruido', esc=1.5, k=.25); S.mat('gris', (.30, .30, .31), .4, .6, tex='metal', esc=2., k=.5); S.mat('oscuro', (.06, .062, .07), .5, .4); S.mat('oro', (.80, .46, .13), .28, .9, tex='metal', esc=3., k=.5); S.mat('celda', (.018, .035, .10), .18, .3, coat=1.); S.mat('celdal', (.05, .09, .22), .2, .3, coat=1.); S.mat('rojo', (.50, .05, .03), .5); S.emi('luzc', (1, .78, .48), 6); S.emi('luzr', (1, .10, .05), 8); S.mat('visor', (.75, .42, .10), .08, 1.); S.mat('naranja', (.62, .20, .04), .55)
def luces(S, k=1., d=(-.62, .42, -.60)):
    """el corazon alumbra desde arriba a la derecha y atras; relleno apenas de las nebulosas."""
    S.mundo([(-1, (.020, .018, .026)), (0, (.030, .026, .034)), (1, (.045, .038, .044))], 1.); S.sol(d, (1., .72, .62) if d[1] > .3 else (1., .86, .78), 5.2 * k, 1.5); d[0] > -.7 and S.sol((.75, .35, .12), (.62, .30, .42), .55 * k, 6)
def escena(f, nom, w, h, px, n=44, sem=1, k=1., luz=.15, D=30.):
    S = Esc(sem); mats(S); luces(S, k, (-.80, .20, -.46) if nom in ('e_tierra', 'e_anillo', 'e_luna') else (-.62, .42, -.60)); S.capa = nom; f(S); S.suave = {'tierra', 'nubest', 'gas', 'blanco', 'visor', 'gris'} if nom != 'e_satelite' else {'blanco'}; S.camara(0, 0, D, U, w, h); S.rinde(nom, [nom], px=px, n=n, luz=luz); print(nom, 'listo', flush=True)
def panel(S, x0, x1, z, h, y=0., filas=2):
    """ala de celdas solares con marco dorado."""
    n = max(2, int(abs(x1 - x0) / .30)); a = min(x0, x1); w = abs(x1 - x0) / n
    S.caja('oro', a - .02, a + w * n + .02, y + .02, y + .05, z - h / 2 - .03, z + h / 2 + .03)
    for i in range(n):
        for j in range(filas): q = h / filas; S.caja('celdal' if (i * 7 + j * 3) % 5 == 0 else 'celda', a + i * w + .018, a + (i + 1) * w - .018, y - .01, y + .02, z - h / 2 + j * q + .018, z - h / 2 + (j + 1) * q - .018)
    S.viga('gris', (x0, y - .03, z), (x1, y - .03, z), .028, 8)
def estacion(S):
    for a, b, r in ((-3.1, -1.2, .52), (-1.15, .6, .60), (.65, 2.3, .46)): S.viga('blanco', (a, 0, 0), (b, 0, 0), r, 40); [S.viga('gris', (q, 0, 0), (q + .09, 0, 0), r * 1.07, 40) for q in (a, (a + b) / 2, b - .09)]
    S.viga('blanco', (2.3, 0, 0), (2.85, 0, 0), .46, 40, .22); S.viga('gris', (2.85, 0, 0), (3.1, 0, 0), .20, 24); S.viga('oscuro', (3.1, 0, 0), (3.13, 0, 0), .15, 24); S.viga('gris', (-3.1, 0, 0), (-3.5, 0, 0), .40, 32, .30); S.viga('blanco', (-.25, 0, .5), (-.25, 0, 1.7), .40, 32); S.bola('blanco', (-.25, 0, 1.7), .40, 32, 16); S.viga('blanco', (-.25, 0, -.5), (-.25, 0, -1.35), .34, 32); S.viga('oro', (-.25, 0, -1.35), (-.25, 0, -1.6), .24, 24, .12)
    for x in (-2.6, -2.1, -1.7, -.8, .2, 1.1, 1.6): S.bola('luzc', (x, -.60 if abs(x) < 1.2 else -.50, .10), .055, 10, 8)
    S.viga('gris', (-4.2, .35, .72), (4.2, .35, .72), .05, 8); S.viga('gris', (-4.2, .35, .98), (4.2, .35, .98), .05, 8)
    for i in range(28): a = -4.2 + i * .3; S.viga('gris', (a, .35, .72), (a + .15, .35, .98), .025, 6); S.viga('gris', (a + .15, .35, .98), (a + .3, .35, .72), .025, 6)
    for sg in (-1, 1):
        for z in (1.62, .08, -1.45 + .0): panel(S, sg * 4.35, sg * 7.7, z + .4, 1.12, .3, 3)
        S.viga('gris', (sg * 4.3, .35, -1.6), (sg * 4.3, .35, 2.6), .06, 8)
    S.viga('gris', (-.25, 0, 2.0), (-.25, 0, 2.7), .03, 8); torno(S, 'blanco', .0, .0, [(.02, 2.55), (.30, 2.75), (.42, 2.95)], 24) if False else None; S.bola('luzr', (-.25, 0, 2.74), .07, 10, 8); aro(S, 'gris', (1.45, -.1, .95), .42, .035, 28, 6); [S.viga('gris', (1.45, .1, .48), (1.45 + .4 * math.cos(q), -.1, .95 + .4 * math.sin(q)), .015, 5) for q in (0, 1.57, 3.14, 4.71)]
    for i in range(5): S.caja('gris', -2.9 + i * .3, -2.75 + i * .3, -.56, -.50, .22, .34); S.caja('rojo', -1.0, -.62, -.62, -.58, -.32, -.14)
def satelite(S):
    """satelite roto: cuerpo dorado, un ala doblada y cables (la chispa se pinta en el juego)."""
    cajab(S, 'oro', -.42, .42, -.35, .35, -.50, .50, .05)
    for i in range(3): S.caja('gris', -.34, .34, -.38, -.34, -.38 + i * .28, -.30 + i * .28)
    S.viga('gris', (0, 0, .5), (0, 0, .72), .10, 20); torno(S, 'blanco', 0, 0, [(.05, .72), (.26, .80), (.40, .96), (.42, .98)], 32); S.viga('gris', (0, 0, .8), (0, 0, 1.18), .018, 6); S.bola('luzr', (0, 0, 1.2), .05, 10, 8); panel(S, .55, 1.75, .05, .62, 0, 2); S.viga('gris', (.42, 0, .05), (.56, 0, .05), .05, 8); panel(S, -.55, -1.2, .05, .62, 0, 2)
    for i in range(3): S.viga('oscuro', (-1.2, 0, -.15 + i * .18), (-1.38 - .06 * i, -.05, -.25 + i * .24), .018, 5)
    S.viga('gris', (0, 0, -.5), (0, 0, -.72), .16, 20, .24); S.caja('rojo', -.28, -.02, -.40, -.36, -.06, .12)
def astronauta(S):
    b = 'blanco'; S.bola(b, (0, 0, .62), .30, 32, 20); S.bola('visor', (.05, -.13, .63), .235, 32, 20, 1, .8, .85); S.bola(b, (0, .02, .08), .36, 28, 18, .92, .75, 1.12); S.caja(b, -.30, .30, .20, .52, -.18, .48); S.caja('gris', -.26, .26, .50, .55, -.10, .40); S.caja('oscuro', -.14, .14, -.31, -.25, .04, .22); S.bola('luzr', (-.07, -.32, .16), .025, 8, 6); S.bola('luzc', (.05, -.32, .16), .025, 8, 6)
    def ext(P, r): S.tubo(b, P, r, 18); [S.bola(b, p, r * 1.02, 18, 12) for p in P]
    ext([(-.30, 0, .28), (-.62, -.06, .42), (-.80, -.08, .78)], .125); S.bola('gris', (-.83, -.08, .92), .12, 16, 10); ext([(.30, 0, .26), (.62, -.10, .06), (.78, -.20, -.18)], .125); S.bola('gris', (.82, -.22, -.30), .12, 16, 10); ext([(-.16, 0, -.28), (-.22, -.10, -.68), (-.34, .06, -1.02)], .15); ext([(.17, 0, -.28), (.34, -.16, -.62), (.32, .06, -.98)], .15); S.bola('gris', (-.36, -.02, -1.16), .16, 16, 10, 1, 1.4, .8); S.bola('gris', (.33, -.02, -1.12), .16, 16, 10, 1, 1.4, .8); S.caja('naranja', -.52, -.44, -.14, .06, .30, .50)
def bola3(S, m, R, n=140): S.bola(m, (0, 0, 0), R, n, n // 2)
def nodos(S, n): M = bpy.data.materials.new(n); M.use_nodes = True; S.mats[n] = M; N, K = M.node_tree.nodes, M.node_tree.links; b = next(x for x in N if x.type == 'BSDF_PRINCIPLED'); return M, N, K, b
def rampa(N, K, f, P): q = N.new('ShaderNodeValToRGB'); e = q.color_ramp.elements; [None if i < 2 else e.new(p) for i, (p, c) in enumerate(P)]; [(setattr(x, 'position', p), setattr(x, 'color', (*c, 1))) for x, (p, c) in zip(e, P)]; K.new(f, q.inputs['Fac']); return q.outputs['Color']
def ruido(N, K, v, e, d=8, r=.55, dist=0.): t = N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = e; t.inputs['Detail'].default_value = d; t.inputs['Roughness'].default_value = r; t.inputs['Distortion'].default_value = dist; K.new(v, t.inputs['Vector']); return t.outputs[0]
def tierra(S, R=5., giro=2.2):
    """la Tierra de verdad: mar, tierra verde y desierto, hielo en los polos, nubes y atmosfera."""
    M, N, K, b = nodos(S, 'tierra'); tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / R,) * 3; mp.inputs['Location'].default_value = (giro, 1.3, .4); K.new(tc.outputs['Object'], mp.inputs['Vector']); v = mp.outputs['Vector']; f = ruido(N, K, v, 1.55, 10, .56, .15)
    mar = rampa(N, K, f, [(.0, (.006, .022, .075)), (.50, (.010, .045, .125)), (.535, (.020, .13, .19))]); g = ruido(N, K, v, 3.4, 8, .6); suelo = rampa(N, K, g, [(.34, (.030, .085, .022)), (.47, (.065, .120, .035)), (.56, (.26, .185, .090)), (.68, (.34, .25, .14))])
    es = rampa(N, K, f, [(.533, (0, 0, 0)), (.543, (1, 1, 1))]); mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; K.new(es, mx.inputs['Factor']); K.new(mar, mx.inputs[6]); K.new(suelo, mx.inputs[7]); K.new(mx.outputs[2], b.inputs['Base Color']); K.new(rampa(N, K, f, [(.533, (.22,) * 3), (.543, (.95,) * 3)]), b.inputs['Roughness']); bola3(S, 'tierra', R)
    M, N, K, b = nodos(S, 'nubest'); tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / R, 1 / R, 1.7 / R); mp.inputs['Location'].default_value = (giro * 2, .3, 2.4); K.new(tc.outputs['Object'], mp.inputs['Vector']); f = ruido(N, K, mp.outputs['Vector'], 2.5, 12, .60, 1.1); b.inputs['Base Color'].default_value = (.92, .92, .93, 1); b.inputs['Roughness'].default_value = 1; K.new(rampa(N, K, f, [(.52, (0, 0, 0)), (.68, (.96, .96, .96))]), b.inputs['Alpha']); bola3(S, 'nubest', R * 1.012)
def gigante(S, R=5.):
    """gigante de gas con franjas ocres y anillos."""
    M, N, K, b = nodos(S, 'gas'); tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.045 / R * 5, .045 / R * 5, 1.15 / R * 5 / 2.4); K.new(tc.outputs['Object'], mp.inputs['Vector']); f = ruido(N, K, mp.outputs['Vector'], 1.9, 7, .62, .55)
    K.new(rampa(N, K, f, [(.30, (.20, .105, .055)), (.42, (.46, .285, .165)), (.50, (.70, .52, .34)), (.57, (.50, .27, .14)), (.66, (.80, .66, .47)), (.76, (.38, .20, .11))]), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .9; V0 = len(S.lotes); bola3(S, 'gas', R)
    r = random.Random(4); a = R * 1.32
    while a < R * 2.25:
        w = r.uniform(.05, .22); h = r.random(); n = f'an{int(h * 5)}'
        if n not in S.mats: q = (.16, .30, .46, .60, .74)[int(h * 5)]; S.mat(n, (q, q * .82, q * .62), .9, alpha=(.35, .6, .8, .9, .95)[int(h * 5)])
        if r.random() < .88:
            m = 160; V = [(c * math.cos(2 * math.pi * i / m), c * math.sin(2 * math.pi * i / m), 0) for c in (a, a + w) for i in range(m)]; S.malla(n, V, [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)])
        a += w + (.03 if r.random() < .8 else .12)
def inclina(S, ax, ay, az):
    from mathutils import Euler, Matrix
    M = Euler((ax, ay, az)).to_matrix()
    for (c, m), (V, F) in S.lotes.items(): V[:] = [tuple(M @ Vector(p)) for p in V]
def orilla(S, sem):
    """borde de un asteroide enorme: loma con crateres y piedras sueltas, para el piso y el techo."""
    r = random.Random(sem); n, m = 230, 60; V = []; o = Vector((sem * 3.1, 7, 0)); C = [(r.uniform(-7.5, 7.5), r.uniform(-1.2, 4.5), r.uniform(.35, 1.0)) for _ in range(15)]
    for j in range(m):
        for i in range(n):
            x, y = -8.6 + 17.2 * i / (n - 1), -2.2 + 8.2 * (j / (m - 1)) ** 1.2; p = Vector((x * .22, y * .30, 0)) + o; z = -.35 + .42 * fbm(p, 2) + .16 * fbm(p * 5, 4, .55) - .055 * max(0, y - 1.5) ** 2 * .4 - .5 * max(0, -y - .4) ** 1.6
            for a, b, w in C:
                t = math.hypot(x - a, y - b) / w
                if t < 1.5: z += w * (-.32 * (1 - min(1, t) ** 2) + .13 * math.exp(-((t - 1.03) / .2) ** 2))
            V.append((x, y, min(z, -.02 + .05 * fbm(p * 9, 2)) if y < .5 else min(z, .02)))
    S.malla('roca', V, [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(m - 1) for i in range(n - 1)]); V = [(-8.6, -2.2, -6), (8.6, -2.2, -6), (8.6, -2.2, -1.2), (-8.6, -2.2, -1.2)]; S.malla('roca', V, [(0, 1, 2, 3)])
    for i in range(16): x = r.uniform(-8, 8); q = r.uniform(.07, .24); asteroide(S, 'roca', (x, r.uniform(-.9, .6), -.22 + q * .3), q, sem * 31 + i, 1, 1, .8, 36, .4, 3)
def alto_(S): pass
PZ = {}
for i, (s_, a, b_) in enumerate(((3, 1.18, .92), (8, .95, 1.1), (14, 1.3, .84), (21, 1.0, 1.0)), 1): PZ[f'e_roca{i}'] = (lambda S, s_=s_, a=a, b_=b_: asteroide(S, 'roca', (0, 0, 0), 1.25, s_, a, 1, b_), 130, 120, 2.6, 40)
for i, (s_, a, b_) in enumerate(((5, 1.0, 1.02), (11, 1.12, .92), (17, .94, 1.1)), 1): PZ[f'e_lava{i}'] = (lambda S, s_=s_, a=a, b_=b_: asteroide(S, 'rocan', (0, 0, 0), 1.2, s_, a, 1, b_, crat=7, lava=2.1), 126, 126, 2.8, 40)
PZ.update(e_estacion=(estacion, 500, 190, 2.0, 44), e_satelite=(satelite, 120, 76, 2.8, 40), e_astro=(astronauta, 64, 84, 3.4, 44), e_tierra=(tierra, 320, 320, 2.2, 40), e_anillo=(lambda S: (gigante(S), inclina(S, math.radians(20), math.radians(-17), 0)), 780, 420, 1.5, 40), e_luna=(lambda S: asteroide(S, 'roca', (0, 0, 0), 3., 40, 1, 1, 1, 300, .010, 130, fino=.012, hondo=.42, chico=.62), 200, 200, 2.0, 40))
if __name__ == '__main__':
    for n in que or PZ:
        if n.startswith('e_piso'): S = Esc(1); mats(S); luces(S); S.capa = n; orilla(S, int(n[-1])); S.camara(0, 1.5, 30., U, 480, 110, yh=1.5 * U + 38); S.rinde(n, [n], px=2.2, n=40, luz=.15); continue
        f, w, h, px, sm = PZ[n]; escena(f, n, w, h, px, sm, k=.9 if n in ('e_tierra',) else 1.)
