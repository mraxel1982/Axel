"""Pasa cada plano 3D a pinceladas del juego: una pintura base (normal) y varias luces aparte (aditivas) para moverlas con la musica.
uso: fit.py plano [plano ...]"""
import sys, os, subprocess, numpy as np
from post import *
HERE = os.path.dirname(os.path.abspath(__file__)); R = HERE + '/../ren/'; O = os.environ.get('FO', HERE + '/../fit/')
def grade(k=.45, bp=.003, cool=(.10, .42, 1.55), pink=1.0):
    """gradacion negro + azul fuerte: los grises se van al azul, el rosa se respeta."""
    c = np.array(cool, np.float32); c = c / (c * (.25, .55, .20)).sum()
    def f(L):
        L = np.maximum(0, L - bp); Y = (L * (.25, .55, .20)).sum(-1, keepdims=True); m = L.max(-1, keepdims=True) + 1e-6; p = np.clip((L[..., :1] - np.maximum(L[..., 1:2], L[..., 2:3] * .8)) / m * 2.2, 0, 1) * pink; hi = np.clip(Y / 3.0, 0, .75); q = k * (1 - p) * (1 - hi); return L * (1 - q) + Y * c * q
    return f
# plano: render, exposicion, niebla, base {luz: peso}, luces {nombre: {luz: peso}}, n base, n por luz, capas de profundidad
P = {
 'bahia': dict(r='bahia', disco=dict(luna=(542.6, 108.4, 31.6, ((519.8, 109.5, 519.8, 142, 10.2), (505, 119.5, 515, 111.5, 1.5), (524.7, 113, 557, 137, 1.4), (524.7, 121, 549, 140, 1.1)))), k=.62, fog=0, base=dict(cielo=.9), L=dict(luna=dict(luna=1), cityA=dict(cityA=1, baliza=.4), cityB=dict(cityB=1, baliza=.3), cityC=dict(cityC=1, baliza=.3), orilla=dict(orilla=1), deck=dict(deck=1), pte0=dict(pte0=1), pte1=dict(pte1=1), pte2=dict(pte2=1), pte3=dict(pte3=1), faro=dict(faro=1), miz=dict(miz=1, tu=1)), n=420, nl=dict(luna=300, cityA=34, cityB=34, cityC=34, orilla=120, deck=60, pte0=40, pte1=40, pte2=40, pte3=40, faro=40, miz=60), pt=dict(cityA=250, cityB=250, cityC=250, orilla=50, deck=70, pte0=30, pte1=30, pte2=30, pte3=30), bins=2),
 'av_a': dict(r='av_a', lam=.0012, lamL=.0014, cut=.030, k=.60, fog=170, base=dict(amb=1, win=.75, neon=.30, lampA=.16, lampB=.16, cars=.30), L=dict(lampA=dict(lampA=.95), lampB=dict(lampB=.95), cars=dict(cars=.9), neon=dict(neon=.9)), n=1150, nl=dict(lampA=230, lampB=230, cars=190, neon=200), bins=3),
 'av_b': dict(r='av_b', lam=.0013, lamL=.0020, cut=.035, k=.62, fog=170, base=dict(amb=1, win=.8, neon=.30, lampA=.22, lampB=.22, cars=.30), L=dict(lampA=dict(lampA=1), lampB=dict(lampB=1), cars=dict(cars=.9), neon=dict(neon=.9)), n=1000, nl=dict(lampA=150, lampB=150, cars=230, neon=170), bins=3),
 'con_a': dict(r='con_a', lam=.0017, lamL=.0030, cut=.045, k=.62, fog=0, base=dict(amb=1, contra=.16, led1=.14, led2=.10, barA=.25, barB=.25, borde=.8), L=dict(barA=dict(barA=1.5), barB=dict(barB=1.7), suelo=dict(suelo=1.8), led1=dict(led1=.42), led2=dict(led2=.42), led3=dict(led3=.6), ceg=dict(ceg=.30, contra=.12)), n=950, nl=dict(barA=170, barB=170, suelo=130, led1=40, led2=40, led3=20, ceg=30), pt=dict(led1=330, led2=200, led3=80), bins=2),
 'con_b': dict(r='con_b', lam=.0017, lamL=.0030, cut=.045, k=.62, fog=0, base=dict(amb=1, contra=.16, led1=.14, led2=.10, barA=.25, barB=.25, borde=.8), L=dict(barA=dict(barA=1.5), barB=dict(barB=1.7), suelo=dict(suelo=1.8), led1=dict(led1=.45, led2=.45, led3=.6), ceg=dict(ceg=.30, contra=.12)), n=850, nl=dict(barA=170, barB=170, suelo=120, led1=50, ceg=30), pt=dict(led1=420), bins=2),
 'club_a': dict(r='club_a', lam=.0017, lamL=.0032, cut=.045, k=.62, fog=0, base=dict(amb=1, bolaA=.35, bolaB=.35, cenital=.22, hazA=.18, hazB=.18, lineaA=.25, lineaB=.25, muroA=.2, muroB=.2, piso0=.25, piso1=.25, piso2=.25), L=dict(haz=dict(hazA=1.5, hazB=1.5), bola=dict(bolaA=.8, bolaB=.8), muroA=dict(muroA=.7, lineaA=.8), muroB=dict(muroB=.7, lineaB=.8), piso0=dict(piso0=1.0), piso1=dict(piso1=1.0), piso2=dict(piso2=1.0)), n=950, nl=dict(haz=110, bola=150, muroA=170, muroB=170, piso0=130, piso1=130, piso2=120), bins=2),
 'club_b': dict(r='club_b', lam=.0017, lamL=.0032, cut=.045, k=.62, fog=0, base=dict(amb=1, bolaA=.35, bolaB=.35, cenital=.25, hazA=.2, hazB=.2, lineaA=.25, lineaB=.25, muroA=.2, muroB=.2, piso0=.4, piso1=.4, piso2=.4), L=dict(haz=dict(hazA=1.6, hazB=1.6), bolaA=dict(bolaA=.9), bolaB=dict(bolaB=.9), muroA=dict(muroA=.8, lineaA=.9), muroB=dict(muroB=.8, lineaB=.9)), n=900, nl=dict(haz=110, bolaA=170, bolaB=170, muroA=110, muroB=110), bins=2),
 'tun_a': dict(r='tun_a', k=.74, blm=.20, fog=190, base=dict(amb=1, arco0=.10, arco1=.10, arco2=.10, arco3=.10, barra=.35, techo=.14, coche=.35), L=dict(arco0=dict(arco0=.75), arco1=dict(arco1=.75), arco2=dict(arco2=.75), arco3=dict(arco3=.75), techo=dict(techo=.6, barra=.4), coche=dict(coche=.8)), n=950, nl=dict(arco0=210, arco1=210, arco2=210, arco3=210, techo=150, coche=90), bins=1),
 'tun_b': dict(r='tun_b', k=.74, blm=.20, fog=190, base=dict(amb=1, arco0=.10, arco1=.10, arco2=.10, arco3=.10, barra=.35, techo=.14, coche=.35), L=dict(arco0=dict(arco0=.75), arco1=dict(arco1=.75), arco2=dict(arco2=.75), arco3=dict(arco3=.75), techo=dict(techo=.6, barra=.4), coche=dict(coche=.8)), n=900, nl=dict(arco0=200, arco1=200, arco2=200, arco3=200, techo=150, coche=80), bins=1),
 'aurora': dict(r='aurora', vert=2.0, lam=.0014, lamL=.0014, k=.72, fog=0, base=dict(amb=1, cielo=1.0, luna=.85), L=dict(auA=dict(auroraA=.8), auB=dict(auroraB=.8), auC=dict(auroraC=.8)), n=950, nl=dict(auA=260, auB=260, auC=220), bins=2),
 'saturno': dict(r='saturno', k=.62, fog=0, base=dict(amb=1, contraluz=.7, cueva=.7, nebula=.30, sol=.05), L=dict(sol=dict(sol=.75), nebula=dict(nebula=.75), cueva=dict(cueva=.8)), n=1100, nl=dict(sol=620, nebula=170, cueva=110), bins=3),
 'corazon': dict(r='corazon', k=.60, fog=0, base=dict(amb=1, azulI=.65, azulD=.65, techo=.6, fondoA=.3, fondoB=.3, latido=.22), L=dict(latido=dict(latido=1.0), fondoA=dict(fondoA=1.8), fondoB=dict(fondoB=1.8), azul=dict(azulI=.6, azulD=.6, techo=.6)), n=1050, nl=dict(latido=420, fondoA=90, fondoB=90, azul=210), bins=3),
 'adn': dict(r='adn', lam=.0015, lamL=.0022, k=.60, fog=0, base=dict(amb=1, azulI=1.15, azulD=.85, llave=1.5, fondo=.13, nucleoA=.09, nucleoB=.09, polvoA=.07, polvoB=.07), L=dict(nucA=dict(nucleoA=.42, polvoA=.22), nucB=dict(nucleoB=.42, polvoB=.22), azul=dict(azulI=.55, azulD=.45), fondo=dict(fondo=.45)), n=1150, nl=dict(nucA=170, nucB=170, azul=260, fondo=60), bins=2),
 'papel': dict(r='papel', k=.46, g=dict(k=.62, cool=(.05, .34, 1.60)), lam=.0006, fog=0, base=dict(amb=1, llave=.55, capa1=.22, capa2=.22, capa3=.22, capa4=.20, latido=.2), L=dict(capa1=dict(capa1=.8), capa2=dict(capa2=.8), capa3=dict(capa3=.8), capa4=dict(capa4=.6, latido=.8)), n=1500, nl=dict(capa1=130, capa2=130, capa3=130, capa4=120), bins=5),
 'bahiaF': dict(r='bahiaF', disco=dict(luna=(541.9, 112.5, 42.6, ((519.3, 120.7, 519.3, 156, 10.8), (502, 136.5, 514, 125.5, 1.6), (524.5, 125, 560, 151.5, 1.5), (524.5, 131.8, 551.5, 153.5, 1.2)))), k=.62, fog=0, base=dict(cielo=.9), L=dict(luna=dict(luna=1), cityA=dict(cityA=.9, baliza=.4), cityB=dict(cityB=.9, baliza=.3), cityC=dict(cityC=.9, baliza=.3), orilla=dict(orilla=1, deck=1), pte0=dict(pte0=1), pte1=dict(pte1=1), pte2=dict(pte2=1), pte3=dict(pte3=1), tu=dict(tu=1), miz=dict(miz=1)), n=520, nl=dict(luna=330, cityA=34, cityB=34, cityC=34, orilla=150, pte0=40, pte1=40, pte2=40, pte3=40, tu=50, miz=50), pt=dict(cityA=260, cityB=260, cityC=260, orilla=110, pte0=30, pte1=30, pte2=30, pte3=30), bins=2),
}
# recuerdos: los mismos planos en version ligera, casi monocromos (azul) menos el rosa de Miz; una sola luz con todo
for _n, _r, _w in (('r_av', 'av_b', .45), ('r_con', 'con_b', .40), ('r_club', 'club_b', .45), ('r_sat', 'saturno', .55), ('r_tun', 'tun_b', .45)):
    _d = P[_r]; _b = dict(_d['base']); _t = {}
    for _l in _d['L'].values():
        for _g, _v in _l.items(): _t[_g] = _t.get(_g, 0) + _v
    for _g, _v in _t.items(): _b[_g] = _b.get(_g, 0) + _v * _w
    P[_n] = dict(r=_d['r'], lam=.0016 if _n == 'r_tun' else .0009, lamL=dict(r_tun=.0026).get(_n, .0010), rminL=dict(r_sat=6.0, r_club=4.0).get(_n, 2.0), k=_d['k'], fog=_d['fog'], blm=_d.get('blm', .09), base=_b, L=dict(todo={_g: _v * (1 - _w) for _g, _v in _t.items()}), n=620, nl=dict(todo=dict(r_sat=200, r_club=260).get(_n, 330)), bins=2, g=dict(k=.88, cool=(.10, .40, 1.45)), pt=dict(todo=420) if _n == 'r_con' else {})
def blobs(I, nmax, rmin=1.9, rmax=8.0, win=5):
    """puntos de luz sueltos (ventanas, farolas, LEDs): se sacan uno a uno para que queden nitidos y no como manchas."""
    from scipy.ndimage import maximum_filter, uniform_filter
    Y = I.max(-1); m = (maximum_filter(Y, win) == Y) & (Y > .10) & (Y - uniform_filter(Y, 11) > .05); j, i = np.nonzero(m); o = np.argsort(-(Y[j, i] - uniform_filter(Y, 11)[j, i]))[:nmax]; H, W = Y.shape; S = []; R = I.copy(); bg = np.stack([uniform_filter(I[..., c], 15) for c in range(3)], -1); used = np.zeros((H, W), bool)
    for q in o:
        y, x = j[q], i[q]
        if used[y, x]: continue
        a, b, c, d = max(0, y - 4), min(H, y + 5), max(0, x - 4), min(W, x + 5); w = np.clip(R[a:b, c:d].max(-1) - bg[y, x].max(), 0, None); s = w.sum()
        if s <= 0: continue
        yy, xx = np.mgrid[a:b, c:d]; cy, cx = (yy * w).sum() / s, (xx * w).sum() / s; col = np.clip(I[y, x] - bg[y, x] * .5, 0, 1); r = float(np.clip(np.sqrt(6 * s / (np.pi * max(.05, col.max()))), rmin, rmax)); S.append((cx, cy, r, r, 0, *col, 1, 0)); k = np.clip(1 - np.hypot(yy - cy, xx - cx) / r, 0, 1)[..., None] ** 2; R[a:b, c:d] = np.maximum(0, R[a:b, c:d] - k * col); used[max(0, y - 2):y + 3, max(0, x - 2):x + 3] = True
    return S, R
def run(n, nt=2):
    d = P[n]; o = O + n + '/'; os.makedirs(o, exist_ok=True); s = Shot(R + d['r'] + '.npz', fog=d['fog'] or None, blm=d.get('blm', .09), clean=d.get('clean', 24)); g = grade(**d.get('g', {})); B, L = s.split(d['base'], d['L'], d['k'], g, d.get('sat', 1.08)); W, H = s.w, s.h; save(B, o + 'base.f32'); bn = d['bins']; save(s.bins(bn), o + 'bins.f32') if bn > 1 else save(np.zeros((H, W), np.float32), o + 'bins.f32'); ex = os.path.join(HERE, os.environ.get('SPLAT', 'pincel')); jobs = [('base', B, d['n'], 'nor', d.get('it', 520))] + [(k, v, d['nl'][k], 'add', 320) for k, v in L.items()]; tot = B.copy(); out = [n, 'media base %.3f' % B.mean()]; over = 0
    for k, a, N, m, it in jobs:
        if m == 'add': c = d.get('cut', .03); a = np.maximum(0, a - c * np.clip(1.6 - a.max(-1, keepdims=True) * 4, 0, 1)); L[k] = a
        dk = None
        if k in d.get('disco', {}):                              # luna: un disco liso y nitido + solo el relieve en pinceladas; torre y cables como tapas
            cx, cy, rr, caps = d['disco'][k]; Y = a.max(-1); yy, xx = np.mgrid[0:H, 0:W]; th = np.radians(np.arange(-100, 60, 2.)); smp = lambda q, c: np.take(Y, np.clip((c[1] + q * np.sin(th)).round().astype(int), 0, H - 1) * W + np.clip((c[0] + q * np.cos(th)).round().astype(int), 0, W - 1)).mean()
            cx, cy, rr = max(((cx + u, cy + v, rr + w) for u in np.arange(-3, 3.1, .5) for v in np.arange(-3, 3.1, .5) for w in np.arange(-2, 2.1, .5)), key=lambda c: smp(c[2] - 1.2, c) - smp(c[2] + 1.2, c))
            dd = np.hypot(yy - cy, xx - cx); e = np.clip(rr - dd + .5, 0, 1)[..., None]; ok = (Y > .30)[..., None]; cie = a[(dd > rr + 2) & (dd < rr + 7) & (yy < cy)].mean(0); md = a[(dd < rr * .92) & (Y > .30)].mean(0); a = np.where((dd < rr * .97)[..., None] & ok, np.maximum(0, md + (a - md) * 1.7), a); fl = np.maximum(0, np.percentile(a[(dd < rr * .92) & (Y > .30)], 14, axis=0) - cie); a = np.where((dd < rr + 1)[..., None], np.where(ok, np.maximum(cie, a - fl), cie * .5), a); L[k] = a + fl * e * ok; ok = ok; dk = (cx, cy, rr, fl, caps)
        S, a2 = blobs(a, d['pt'][k]) if k in d.get('pt', {}) else ([], a); save(a2, o + k + '.f32'); r = subprocess.run([ex, o + k + '.f32', str(W), str(H), str(N), str(it), m, o + k + '.txt', '--bin', o + 'bins.f32', '--rmin', str(d.get('rminL', 2.0)) if m == 'add' else '2.0', '--rmax', '170' if m == 'nor' else '120', '--lam', str(d.get('lam', .0009)) if m == 'nor' else str(d.get('lamL', .0010)), '--nt', str(nt)] + (['--vert', str(d['vert'])] if m == 'add' and 'vert' in d else []) + ['--hp', os.environ.get('HP', str(d.get('hp', 14))), '--piso', os.environ.get('PISO', str(d.get('piso', .015)))], capture_output=True, text=True); q = [l for l in r.stderr.splitlines() if 'sobredibujo' in l][-1].split(); out.append(f"{k} {q[4]}/{q[6]}"); over += float(q[6])
        if dk:
            F = np.fromfile(o + k + '.txt.f32', np.float32).reshape(H, W, 3); F += dk[3] * e * ok; F.tofile(o + k + '.txt.f32'); f = open(o + k + '.txt', 'a'); f.write(f"{dk[0]:.2f} {dk[1]:.2f} {dk[2]:.3f} {dk[2]:.3f} 0 {dk[3][0]:.4f} {dk[3][1]:.4f} {dk[3][2]:.4f} 2 0\n")
            for x0, y0, x1, y1, w in dk[4]: f.write(f"{(x0 + x1) / 2:.2f} {(y0 + y1) / 2:.2f} {np.hypot(x1 - x0, y1 - y0) / 2:.3f} {w / 2:.3f} {np.degrees(np.arctan2(y1 - y0, x1 - x0)):.2f} .006 .012 .034 3 0\n")
            f.close(); print('disco', [round(float(z), 2) for z in dk[:3]], dk[3])
        if S:
            F = np.fromfile(o + k + '.txt.f32', np.float32).reshape(H, W, 3); yy, xx = np.mgrid[0:H, 0:W]; bz = np.fromfile(o + 'bins.f32', np.float32).reshape(H, W); f = open(o + k + '.txt', 'a')
            for x, y, rx, ry, t, r_, g_, b_, op, _ in S: a0, a1, b0, b1 = max(0, int(y - rx - 1)), int(y + rx + 2), max(0, int(x - rx - 1)), int(x + rx + 2); F[a0:a1, b0:b1] += np.clip(1 - np.hypot(yy[a0:a1, b0:b1] - y, xx[a0:a1, b0:b1] - x) / rx, 0, 1)[..., None] ** 2 * np.array([r_, g_, b_], np.float32); f.write(f"{x:.2f} {y:.2f} {rx:.3f} {ry:.3f} 0 {r_:.4f} {g_:.4f} {b_:.4f} 1 {int(bz[min(H-1,max(0,int(y))), min(W-1,max(0,int(x)))])}\n")
            f.close(); F.tofile(o + k + '.txt.f32'); out[-1] += f"+{len(S)}pt"
    pr = np.fromfile(o + 'base.txt.f32', np.float32).reshape(H, W, 3); al = pr.copy(); A = B.copy()
    for k in L: al = al + np.fromfile(o + k + '.txt.f32', np.float32).reshape(H, W, 3); A = A + L[k]
    from PIL import Image
    f = lambda x: (np.clip(x, 0, 1) * 255 + .5).astype(np.uint8); Image.fromarray(np.concatenate([np.concatenate([f(B), f(pr)], 1), np.concatenate([f(A), f(al)], 1)], 0)).save(o + 'ver.jpg', quality=91); print(*out, 'total %.1fx' % over, flush=True)
if __name__ == '__main__':
    for n in sys.argv[1:]: run(n, int(os.environ.get('NT', 2)))
