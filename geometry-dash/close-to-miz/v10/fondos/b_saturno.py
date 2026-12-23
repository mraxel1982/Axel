"""Escena 7: Saturno visto desde una cueva de hielo."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blib import *; from tex import *; from b_aurora import sky_mat
def build(v=''):
    rnd = random.Random(6); sc = reset(); world((.0003, .0008, .003), 1.0, 'amb'); W, H, D = 340, 200, 200
    def card(name, arr, k, g, d): mesh(name, [(-W / 2, D + d, -H / 2), (W / 2, D + d, -H / 2), (W / 2, D + d, H / 2), (-W / 2, D + d, H / 2)], [(0, 1, 2, 3)], sky_mat(name, image(name, arr), k), g, uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
    h, w = 520, 900; yy, xx = np.mgrid[0:h, 0:w]; n = fbm(h, w, 3, 7, 41, stretch=1.7); q = fbm(h, w, 5, 7, 17, stretch=1.7); den = np.clip((n - .44) * 3.4, 0, 1) * (1 - .8 * np.clip((q - .5) * 4, 0, 1)); band = np.exp(-(((yy / h - .42) + (xx / w - .5) * .45) / .30) ** 2)
    neb = (den * band)[..., None] * (np.array([.008, .085, .60]) * (1 - n[..., None]) * 1.7 + np.array([.045, .045, .55]) * n[..., None] * .7); card('nebulosa', neb.astype(np.float32), 1.0, 'nebula', 20); r = np.random.default_rng(3); st = (r.random((h, w)) > .9972) * r.random((h, w)) ** 3; pass
    # planeta con bandas
    cx, cy, cz, R = 10.5, 92, 1.0, 14.5; tl = Matrix.Rotation(math.radians(24), 4, 'Y') @ Matrix.Rotation(math.radians(-17), 4, 'X'); hh = 256; lat = np.linspace(0, 1, hh); b = fbm(hh, 8, 14, 5, 8)[:, 4]; b2 = fbm(hh, 8, 40, 3, 9)[:, 4]; tone = .42 + .9 * (b - .5) + .4 * (b2 - .5); T = np.zeros((hh, 512, 3), np.float32); wob = fbm(hh, 512, 10, 5, 12, stretch=3)
    for i in range(512): s = np.clip((np.arange(hh) + (wob[:, i] - .5) * 16).astype(int), 0, hh - 1); T[:, i] = np.stack([tone[s] * .42, tone[s] * .62, tone[s] * 1.0], -1)
    T = np.clip(T, .01, 1); im = image('bandas', T); N, M = 96, 64; V = []; F = []; UV = []
    for j in range(M + 1):
        for i in range(N + 1): a, p = math.pi * j / M, 2 * math.pi * i / N; V.append((math.sin(a) * math.cos(p) * R, math.sin(a) * math.sin(p) * R, math.cos(a) * R * .93))
    for j in range(M):
        for i in range(N): a = j * (N + 1) + i; F.append((a, a + N + 1, a + N + 2, a + 1)); UV += [(i / N, 1 - j / M), (i / N, 1 - (j + 1) / M), ((i + 1) / N, 1 - (j + 1) / M), ((i + 1) / N, 1 - j / M)]
    o = mesh('planeta', V, F, texmat('planeta', im, 1, rough=.75, emit=False), smooth=True, uv=UV); o.matrix_world = Matrix.Translation((cx, cy, cz)) @ tl
    # anillos: disco con textura radial y transparencia
    nr = 512; u = np.linspace(0, 1, nr); d = np.clip(.62 + 1.5 * (fbm(1, nr, 40, 4, 3)[0] - .5) + .7 * (fbm(1, nr, 9, 2, 4)[0] - .5), .05, 1); d *= smooth(0, .05, u) * smooth(1, .97, u); d *= 1 - .93 * np.exp(-((u - .66) / .022) ** 2); d *= 1 - .6 * np.exp(-((u - .30) / .012) ** 2); d *= np.where(u < .22, .35, 1); A = np.ones((4, nr, 4), np.float32); A[..., :3] = np.stack([.62 + .2 * d, .74 + .16 * d, np.ones(nr)], -1)[None]; A[..., 3] = d[None]
    im = bpy.data.images.new('anillo', nr, 4, float_buffer=True, alpha=True); im.colorspace_settings.name = 'Non-Color'; im.alpha_mode = 'CHANNEL_PACKED'; im.pixels.foreach_set(A.ravel()); im.pack(); m = mat('anillo', (.6, .7, .9), .8, spec=0); t = m.node_tree; bs = t.nodes['Principled BSDF']; ti = t.nodes.new('ShaderNodeTexImage'); ti.image = im; ti.extension = 'EXTEND'; t.links.new(ti.outputs[0], bs.inputs['Base Color']); t.links.new(ti.outputs[1], bs.inputs['Alpha']); K = 180; r0, r1 = R * 1.25, R * 2.25; V = []; F = []; UV = []
    for i in range(K): a = 2 * math.pi * i / K; V += [(r0 * math.cos(a), r0 * math.sin(a), 0), (r1 * math.cos(a), r1 * math.sin(a), 0)]
    for i in range(K): j = (i + 1) % K; F.append((2 * i, 2 * i + 1, 2 * j + 1, 2 * j)); UV += [(0, .5), (1, .5), (1, .5), (0, .5)]
    o = mesh('anillos', V, F, m, uv=UV); o.matrix_world = Matrix.Translation((cx, cy, cz)) @ tl
    def sun(d, c, k, g): o = light('SUN', (0, 0, 0), c, k, g); o.rotation_euler = Vector(d).to_track_quat('-Z', 'Y').to_euler(); o.data.angle = .01
    sun((.93, .02, -.36), (.50, .76, 1), 7.5, 'sol'); sun((-.85, -.35, .30), (.02, .14, 1), 2.6, 'contraluz')
    # lunas
    for x, y, z, r in ((-22, 74, 12.5, 1.7), (-31, 90, -7, 1.0)): sph((x, y, z), r, mat('luna', (.35, .42, .55), .9, spec=0), None, 40, 24)
    # boca de la cueva: cristales de hielo oscuros y desenfocados en los bordes
    ice = mat('hielo', (.10, .26, .55), .08, spec=.9, trans=.75, ior=1.31); rk = mat('roca', (.010, .016, .034), .55)
    def crystal(p, d, L, r, m):
        p = Vector(p); d = Vector(d).normalized(); x = d.orthogonal().normalized(); y = d.cross(x); n = 6; V = [p + (x * math.cos(2 * math.pi * i / n) + y * math.sin(2 * math.pi * i / n)) * r for i in range(n)] + [p + d * L * .78 + (x * math.cos(2 * math.pi * i / n) + y * math.sin(2 * math.pi * i / n)) * r * .82 for i in range(n)] + [p + d * L]; F = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [(n + i, n + (i + 1) % n, 2 * n) for i in range(n)]; mesh('cristal', V, F, m)
    for s, z0 in ((-1, -3.05), (1, 3.15)):
        for i in range(46):
            x = -6.4 + 12.8 * i / 45 + rnd.uniform(-.2, .2); y = 8.6 + rnd.uniform(-1.4, 2.6); e = (abs(x) / 6.4) ** 2 * 1.0; L = rnd.uniform(.35, .95) * (1.5 if rnd.random() < .15 else 1); crystal((x, y, z0 - s * e * .8), (rnd.uniform(-.35, .35) - x * .02, rnd.uniform(-.2, .2), -s), L, rnd.uniform(.08, .20), ice if rnd.random() < .7 else rk)
        for i in range(30): x = -7 + 14 * i / 29; sph((x, 9.4 + rnd.uniform(-.8, .8), z0 + s * .62 - s * (abs(x) / 6.4) ** 2 * .9), rnd.uniform(.8, 1.3), rk, None, 7, 5, (1.2, 1, .7))
    light('AREA', (-6, 13, 0), (.04, .30, 1), 260, 'cueva', 4, (-2, 9, -3)); light('AREA', (6, 13, 1), (.03, .5, 1), 200, 'cueva', 3, (2, 9, 3)); light('AREA', (0, 14, -2), (.03, .22, 1), 160, 'cueva', 4, (0, 9, -3))
    camera((0, 0, 0), (0, 80, 0), 32, fstop=.5, focus=60)
if __name__ == '__main__': main(build)
