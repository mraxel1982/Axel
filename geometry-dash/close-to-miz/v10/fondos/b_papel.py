"""Escena 10: teatro de papel recortado, capas con sombras suaves y luz por detras."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blib import *; from tex import *
W0, H0, PX = 22.0, 12.4, 90
def grid(): w, h = int(W0 * PX), int(H0 * PX); yy, xx = np.mgrid[0:h, 0:w]; return (xx / PX - W0 / 2).astype(np.float32), (H0 / 2 - yy / PX).astype(np.float32)
X, Z = grid()
def discs(P): 
    m = np.zeros(X.shape, bool)
    for x, z, r in P:
        i0, i1 = int((x - r + W0 / 2) * PX), int((x + r + W0 / 2) * PX) + 1; j0, j1 = int((H0 / 2 - z - r) * PX), int((H0 / 2 - z + r) * PX) + 1; s = (slice(max(0, j0), max(0, j1)), slice(max(0, i0), max(0, i1))); m[s] |= (X[s] - x) ** 2 + (Z[s] - z) ** 2 < r * r
    return m
def clouds(rnd, f, r, top=False):
    P = []; x = -W0 / 2 - 1
    while x < W0 / 2 + 1: q = r * rnd.uniform(.65, 1.3); P.append((x, f(x), q)); x += q * rnd.uniform(.75, 1.15)
    base = np.interp(X[0], np.linspace(-W0 / 2, W0 / 2, 60), [f(x) for x in np.linspace(-W0 / 2, W0 / 2, 60)])[None]; return discs(P) | ((Z > base) if top else (Z < base))
def heart2(cx, cz, s): x, z = (X - cx) / s, (Z - cz) / s; return (x * x + z * z - 1) ** 3 - x * x * z ** 3 < 0
def crane(cx, cz, s, fl=1):
    m = np.zeros(X.shape, bool)
    for A, B, C in (((-1.0, .15), (.15, -.15), (.05, .25)), ((-.1, .1), (.35, .15), (-.35, 1.0)), ((.0, .05), (.45, .2), (.75, .95)), ((.1, -.12), (1.05, .55), (.35, .18)), ((1.05, .55), (1.32, .38), (.98, .45)), ((-.3, .05), (.3, -.35), (.5, .1))):
        P = [(cx + fl * a * s, cz + b * s) for a, b in (A, B, C)]; e = [(P[(i + 1) % 3][0] - P[i][0]) * (Z - P[i][1]) - (P[(i + 1) % 3][1] - P[i][1]) * (X - P[i][0]) for i in range(3)]; m |= ((e[0] >= 0) & (e[1] >= 0) & (e[2] >= 0)) | ((e[0] <= 0) & (e[1] <= 0) & (e[2] <= 0))
    return m
def build(v=''):
    rnd = random.Random(15); sc = reset(); sc.cycles.transparent_max_bounces = 40; world((.0006, .002, .008), 1.0, 'amb'); gr = fbm(X.shape[0] // 3, X.shape[1] // 3, 90, 4, 3); from scipy.ndimage import zoom; gr = zoom(gr, 3, order=1); gr = np.pad(gr, ((0, max(0, X.shape[0] - gr.shape[0])), (0, max(0, X.shape[1] - gr.shape[1]))), mode='edge')[:X.shape[0], :X.shape[1]]
    def sheet(name, mask, y, col, k=1.0):
        from scipy.ndimage import gaussian_filter
        a = gaussian_filter(mask.astype(np.float32), .8); A = np.zeros((*X.shape, 4), np.float32); A[..., :3] = np.array(col) * (.82 + .36 * gr[..., None]); A[..., 3] = a; h, w = X.shape; im = bpy.data.images.new(name, w, h, float_buffer=True, alpha=True); im.colorspace_settings.name = 'Non-Color'; im.alpha_mode = 'CHANNEL_PACKED'; im.pixels.foreach_set(A[::-1].ravel()); im.pack(); m = mat(name, col, .85, spec=.1); t = m.node_tree; b = t.nodes['Principled BSDF']; n = t.nodes.new('ShaderNodeTexImage'); n.image = im; n.extension = 'CLIP'; t.links.new(n.outputs[0], b.inputs['Base Color']); t.links.new(n.outputs[1], b.inputs['Alpha']); s = k; o = mesh(name, [(-W0 / 2 * s, y, -H0 / 2 * s), (W0 / 2 * s, y, -H0 / 2 * s), (W0 / 2 * s, y, H0 / 2 * s), (-W0 / 2 * s, y, H0 / 2 * s)], [(0, 1, 2, 3)], m, uv=[(0, 0), (1, 0), (1, 1), (0, 1)]); return o
    sn = math.sin; pal = [(.010, .018, .060), (.016, .034, .13), (.022, .060, .24), (.03, .10, .40), (.05, .18, .62), (.10, .34, .86)]
    # de delante a atras
    sheet('c0', clouds(rnd, lambda x: -4.1 + .55 * (abs(x) / 8) ** 2 * 2 + .3 * sn(x * .9), .85) | clouds(rnd, lambda x: 4.4 - .6 * (abs(x) / 8) ** 2 * 2 + .25 * sn(x * 1.1 + 1), .8, True), 7.0, pal[0])
    sheet('c1', clouds(rnd, lambda x: -3.2 + 1.0 * (abs(x + .5) / 8) ** 2 * 1.6 + .35 * sn(x * 1.3), .72) | clouds(rnd, lambda x: 3.7 - .9 * (abs(x) / 8) ** 2 * 1.4 + .25 * sn(x * 1.5), .62, True), 7.9, pal[1])
    hill = Z < (-2.35 + .5 * np.sin(X * .55 + .6) + .28 * np.sin(X * 1.35) + .55 * (np.abs(X) / 7) ** 2); ci = np.zeros(X.shape, bool); x = -9.5
    while x < 9.5:
        w = rnd.uniform(.45, .95); h = -1.15 + rnd.uniform(-.3, 1.25) * (.55 + abs(x) / 9); q = (abs(X - x) < w / 2) & (Z < h); ci |= q
        for j in range(5):
            for i in (-1, 1): ci &= ~((abs(X - x - i * w * .2) < w * .10) & (abs(Z - h + .32 + j * .36) < .10))
        x += w * rnd.uniform(1.0, 1.5)
    sheet('c2', hill | ci, 8.8, pal[2]); cr = crane(-4.4, 1.5, .95) | crane(4.6, 2.05, .72, -1) | crane(-1.9, 2.55, .5) ; sheet('c2b', cr, 8.4, (.55, .70, 1.0))
    for hx, hz in ((-6.1, 1.1), (-3.0, 2.0), (3.1, 1.55), (6.2, .9)): cyl((hx * 1.12, 8.6, hz * 1.12), (hx * 1.12, 8.6, 7), .012, mat('hilo', (.2, .3, .6), .8), n=5)
    sheet('c2c', heart2(-6.1, .75, .30) | heart2(-3.0, 1.65, .24) | heart2(3.1, 1.2, .28) | heart2(6.2, .55, .26), 8.6, (1.0, .10, .34))
    R = np.hypot(X - .6, Z - .2); an = np.arctan2(Z - .2, X - .6); sheet('c3', (R > 3.55 + .22 * np.abs(np.sin(an * 11))) , 9.7, pal[3]); sheet('c4', (R > 2.75 + .20 * np.abs(np.sin(an * 9 + .6))), 10.5, pal[4]); sheet('c5', (R > 1.95 + .17 * np.abs(np.sin(an * 7 + 1.1))), 11.3, pal[5])
    mesh('fondo', [(-14, 12.4, -8), (14, 12.4, -8), (14, 12.4, 8), (-14, 12.4, 8)], [(0, 1, 2, 3)], mat('fondo', (.55, .78, 1), .9)); hh = sheet('corazon', heart2(.6, .15, .95), 11.7, (1.0, .10, .34))
    # luz: principal suave arriba a la izquierda (sombras) y una lampara escondida entre cada par de capas
    light('AREA', (-6.5, .5, 7.5), (.45, .68, 1), 900, 'llave', 1.6, (0, 9, 0)); light('AREA', (7, 1, -4), BL, 420, 'llave', 2.5, (0, 9, 0))
    for y, g, k in ((9.25, 'capa1', 150), (10.1, 'capa2', 150), (10.9, 'capa3', 130), (11.55, 'capa4', 110)):
        n = 10; r = {9.25: 4.3, 10.1: 3.95, 10.9: 3.15, 11.55: 2.4}[y]
        for i in range(n): a = 2 * math.pi * i / n; light('POINT', (.6 + r * math.cos(a), y, .2 + r * math.sin(a)), (.12, .45, 1) if g != 'capa4' else (.6, .85, 1), k / n * 2.2, g, .25)
    light('POINT', (.6, 9.9, .2), (1, .10, .32), 24, 'latido', .4); camera((0, 0, 0), (0, 9, 0), 30, fstop=.9, focus=9.2)
if __name__ == '__main__': main(build)
