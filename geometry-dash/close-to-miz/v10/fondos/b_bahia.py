"""Escenas 1 y 11: la bahia de noche. uso: b_bahia.py salida ancho alto muestras [final]"""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blib import *; from tex import *
rnd = random.Random(11)
BL, AZ, IC, PK = (.02, .09, 1), (.05, .26, 1), (.50, .76, 1), (1, .10, .40)
def plane_tex(name, img, x, y, z, w, h, group, k, cut=False):
    """cartel vertical que emite una textura (mirando a -y)"""
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); o = t.nodes.new('ShaderNodeOutputMaterial'); n = t.nodes.new('ShaderNodeTexImage'); n.image = img; n.extension = 'EXTEND'; e = t.nodes.new('ShaderNodeEmission'); e.inputs[1].default_value = k; t.links.new(n.outputs[0], e.inputs[0])
    if cut: tr = t.nodes.new('ShaderNodeBsdfTransparent'); mx = t.nodes.new('ShaderNodeMixShader'); t.links.new(n.outputs[1], mx.inputs[0]); t.links.new(tr.outputs[0], mx.inputs[1]); t.links.new(e.outputs[0], mx.inputs[2]); t.links.new(mx.outputs[0], o.inputs[0])
    else: t.links.new(e.outputs[0], o.inputs[0])
    return mesh(name, [(x - w / 2, y, z - h / 2), (x + w / 2, y, z - h / 2), (x + w / 2, y, z + h / 2), (x - w / 2, y, z + h / 2)], [(0, 1, 2, 3)], m, group, uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
def rgba(name, rgb, a):
    q = np.concatenate([rgb, a[..., None].astype(np.float32)], -1); h, w = a.shape; im = bpy.data.images.new(name, w, h, float_buffer=True, alpha=True); im.colorspace_settings.name = 'Non-Color'; im.alpha_mode = 'STRAIGHT'; im.pixels.foreach_set(q[::-1].astype(np.float32).ravel()); im.pack(); return im
def build(v=''):
    final = v == 'final'
    sc = reset(); world((.0008, .002, .009), 1.0, 'cielo')
    MX, MZ, MR = (330, 262, 165) if not final else (330, 280, 225)
    # --- cielo pintado: nubes con luna detras
    h, w = 420, 1400; yy, xx = np.mgrid[0:h, 0:w]; X = (xx / w - .5) * 7000; Zz = (1 - yy / h) * 2100; n = fbm(h, w, 5, 7, 5, stretch=1.15); c = smooth(.47, .68, n) * np.clip(1 - Zz / 2100 * .55, 0, 1); hor = np.exp(-Zz / 330)
    sky = hor[..., None] * np.array([.004, .032, .26]) * .8 + (np.exp(-Zz / 1100) * .22)[..., None] * np.array([.002, .012, .10]); sky *= (1 - .55 * c)[..., None]
    plane_tex('cielo', image('cielo', sky.astype(np.float32)), 0, 3300, 1050, 7000, 2100, 'cielo', 1.0)
    d = np.hypot(X - MX * 3.0, Zz - MZ * 2.6); glow = np.exp(-d / 420) * 1.1 + np.exp(-d / 1300) * .20; edge = np.clip((n - np.roll(np.roll(n, 5, 0), -9 if MX > 0 else 9, 1)) * 14, 0, 1); lum = glow * (.16 + .55 * c + .9 * c * edge)
    plane_tex('lunacielo', image('lc', (lum[..., None] * np.array([.045, .22, 1.0])).astype(np.float32)), 0, 3290, 1050, 7000, 2100, 'luna', 1.0, False).visible_camera = True
    # la capa de luna suma sobre el cielo: material transparente + emision
    m = bpy.data.materials['lunacielo']; t = m.node_tree; o = [q for q in t.nodes if q.type == 'OUTPUT_MATERIAL'][0]; e = [q for q in t.nodes if q.type == 'EMISSION'][0]; tr = t.nodes.new('ShaderNodeBsdfTransparent'); ad = t.nodes.new('ShaderNodeAddShader'); t.links.new(tr.outputs[0], ad.inputs[0]); t.links.new(e.outputs[0], ad.inputs[1]); t.links.new(ad.outputs[0], o.inputs[0])
    mo, mk = moon(); plane_tex('luna', rgba('luna', mo, mk), MX * 2.6, 3000, MZ * 2.25, MR * 2, MR * 2, 'luna', 5.5, True)
    # --- agua
    wa = mat('agua', (.001, .003, .010), .06, spec=.7); t = wa.node_tree; b = t.nodes['Principled BSDF']; tc = t.nodes.new('ShaderNodeTexCoord'); hs = []
    for sx, sy, k in ((.035, .13, 1.0), (.16, .55, .42), (.7, 2.0, .10)):
        mp = t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (sx, sy, 1); nn = t.nodes.new('ShaderNodeTexNoise'); nn.inputs['Scale'].default_value = 1; nn.inputs['Detail'].default_value = 2; t.links.new(tc.outputs['Object'], mp.inputs[0]); t.links.new(mp.outputs[0], nn.inputs['Vector']); mu = t.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = k; t.links.new(nn.outputs[0], mu.inputs[0]); hs.append(mu)
    a1 = t.nodes.new('ShaderNodeMath'); a2 = t.nodes.new('ShaderNodeMath'); t.links.new(hs[0].outputs[0], a1.inputs[0]); t.links.new(hs[1].outputs[0], a1.inputs[1]); t.links.new(a1.outputs[0], a2.inputs[0]); t.links.new(hs[2].outputs[0], a2.inputs[1]); bp = t.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 1; bp.inputs['Distance'].default_value = .62; t.links.new(a2.outputs[0], bp.inputs['Height']); t.links.new(bp.outputs[0], b.inputs['Normal'])
    mesh('agua', [(-3500, -40, 0), (3500, -40, 0), (3500, 3200, 0), (-3500, 3200, 0)], [(0, 1, 2, 3)], wa)
    # --- colinas y ciudad
    hill = mat('colina', (.004, .006, .012), .9, spec=0)
    for y, hh, sd in ((1750, 190, 1), (1420, 95, 2)):
        r = np.random.default_rng(sd); xs = np.linspace(-1700, 1700, 90); q = fbm(1, 90, 4, 4, sd + 20)[0]; V = [(x, y, 0) for x in xs] + [(x, y, 20 + hh * max(0, (v - .3) * 2.2) * (.55 + .45 * abs(x) / 1700)) for x, v in zip(xs, q)]; mesh('colina', V, [(i, i + 1, 91 + i, 90 + i) for i in range(89)], hill)
    cols = [IC, AZ, AZ, BL, BL, (.75, .86, 1)]; gm = {}
    for g in 'ABC':
        for i in range(3): gm[g, i] = texmat(f'v{g}{i}', image(f'v{g}{i}', windows(10, 24, .30, cols, 100 + ord(g) * 7 + i)), 1.7, (.004, .006, .013), .5)
    dk = mat('oscuro', (.004, .006, .013), .6)
    for row, (y, n, hm) in enumerate(((1320, 46, 1.0), (1180, 40, .72), (1060, 34, .42))):
        for i in range(n):
            x = -760 + 1520 * (i + rnd.random()) / n; ce = math.exp(-((x - (-40 if not final else -260)) / 270) ** 2) + .55 * math.exp(-((x + 420) / 130) ** 2); H = (38 + 215 * ce * rnd.uniform(.35, 1.0) + rnd.uniform(0, 26)) * hm; W = rnd.uniform(26, 58); a = W / 2; g = rnd.choice('ABC')
            V = [(-a, 0, 0), (a, 0, 0), (a, 0, H), (-a, 0, H), (-a, W, 0), (a, W, 0), (a, W, H), (-a, W, H)]; k, v = W / 80, H / 216; ox, oy = rnd.random(), rnd.random(); o = mesh('ed', V, [(0, 1, 2, 3), (1, 5, 6, 2), (4, 0, 3, 7), (3, 2, 6, 7)], gm[g, rnd.randrange(3)], 'city' + g, uv=[(ox, oy), (ox + k, oy), (ox + k, oy + v), (ox, oy + v)] * 3 + [(0, 0)] * 4); o.location = (x, y, 6)
            if H > 175 and rnd.random() < .8: cyl((x, y, H), (x, y, H + 34), .9, dk, n=6); sph((x, y - 1, H + 36), 3.2, emi('baliza', PK, 22), 'baliza', 10, 6)
    # paseo de la orilla: hilera de farolas
    for i in range(26): x = -840 + i * 66 + rnd.uniform(-14, 14); sph((x, 1035, 11), rnd.uniform(1.7, 2.6), emi('orilla', IC if i % 3 == 0 else AZ, rnd.uniform(14, 44)), 'orilla', 8, 6)
    box(0, 1040, 0, 2600, 30, 7, dk)
    # --- puente colgante
    P0, P1 = Vector((-760, 520, 0)), Vector((560, 1010, 0)); L = (P1 - P0).length; u = (P1 - P0) / L; nrm = Vector((-u.y, u.x, 0)); DH = 40; TW = (.30, .74); TH = 176; st = mat('acero', (.010, .014, .028), .5, metal=.3)
    at = lambda s, z=0: P0 + u * (s * L) + Vector((0, 0, z)); ang = math.atan2(u.y, u.x)
    o = box(0, 0, 0, L, 16, 5, st); o.location = at(.5, DH - 5); o.rotation_euler = (0, 0, ang)
    for s in TW:
        for q in (-9, 9): cyl(at(s) + nrm * q, at(s, TH) + nrm * q, 4.4, st, r2=3.2, n=8)
        for z in (62, 104, 150, 172): o = box(0, 0, 0, 5, 22, 6, st); o.location = at(s, z); o.rotation_euler = (0, 0, ang)
        sph(at(s, TH + 7), 3.4, emi('torre', PK, 26), 'baliza', 10, 6)
    def cab(s):
        a, b = TW
        if s < a: k = s / a; return DH + (TH - DH) * k ** 1.9
        if s > b: k = (1 - s) / (1 - b); return DH + (TH - DH) * k ** 1.9
        k = (s - (a + b) / 2) / ((b - a) / 2); return DH + 9 + (TH - DH - 9) * k * k
    N = 88; lm = emi('perla', IC, 46)
    for q in (-9, 9):
        pts = [at(i / N, cab(i / N)) + nrm * q for i in range(N + 1)]
        for i in range(N): cyl(pts[i], pts[i + 1], .9, st, n=6, caps=False)
        for i in range(2, N - 1, 2): cyl(pts[i], at(i / N, DH) + nrm * q, .35, st, n=4, caps=False)
    for i in range(N + 1): p = at(i / N, cab(i / N) + 2) - nrm * 9; sph(p, 1.9 + .8 * (1 - (p.y - 520) / 490), lm, f'pte{i % 4}', 8, 6)
    for i in range(60): p = at((i + .5) / 60, DH + 5) - nrm * 8; sph(p, 1.5 + .7 * (1 - (p.y - 520) / 490), emi('deck', AZ if i % 3 else IC, 24), 'deck', 8, 6)
    # --- faro sobre rocas a la derecha
    FX, FY = (395, 640) if not final else (-430, 560); rk = mat('roca', (.006, .009, .018), .8)
    for _ in range(26): r = rnd.uniform(8, 26); sph((FX + rnd.gauss(0, 34), FY + rnd.uniform(-14, 22), rnd.uniform(-9, 3)), r, rk, None, 7, 5, (1.3, 1, .62))
    cyl((FX, FY, 0), (FX, FY, 64), 7.5, mat('torre', (.05, .07, .12), .6), r2=5, n=20); cyl((FX, FY, 64), (FX, FY, 66), 8, st, n=20); cyl((FX, FY, 66), (FX, FY, 75), 4.2, emi('faro', IC, 90), 'faro', n=16); cyl((FX, FY, 75), (FX, FY, 82), 6.5, st, r2=.5, n=20)
    # --- dos barquitos: el tuyo (azul) y el de Miz (rosa)
    def boat(x, y, c, g, s=1.0):
        V = [(-9, 0, 2.6), (9, 0, 2.6), (6, -2.4, 0), (-6.5, -2.4, 0), (-9, 5, 2.6), (9, 5, 2.6), (6, 5, 0), (-6.5, 5, 0)]; o = mesh('barco', V, [(0, 1, 2, 3), (4, 0, 3, 7), (1, 5, 6, 2), (0, 4, 5, 1)], dk); o.location = (x, y, 0); o.scale = (s, s, s); cyl((x, y + 1, 2 * s), (x, y + 1, 13 * s), .28 * s, dk, n=6); sph((x, y, 13.5 * s), 1.25 * s, emi('bl' + g, c, 150), g, 12, 8)
    if not final: boat(-190, 330, IC, 'tu'); boat(150, 430, PK, 'miz', 1.15)
    else: boat(-34, 235, IC, 'tu'); boat(-8, 238, PK, 'miz')
    camera((0, 0, 9.5), (0, 1000, 24) if not final else (0, 1000, 44), 27)
    return sc
if __name__ == '__main__': main(build)
