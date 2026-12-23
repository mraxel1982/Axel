"""Texturas hechas con numeros: ruido, nubes, ventanas, luna, anillos."""
import numpy as np
def fbm(h, w, base=4, octs=6, seed=0, gain=.52, stretch=1.0):
    from scipy.ndimage import zoom, map_coordinates
    r = np.random.default_rng(seed); o = np.zeros((h, w), np.float32); a = 1; s = 0; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    for k in range(octs):
        n = base * 2 ** k; g = r.random((int(n) + 4, int(n * stretch) + 4)).astype(np.float32); u = yy / h * n + 1; v = xx / w * n * stretch + 1
        o += a * map_coordinates(g, [u, v], order=2, mode='nearest'); s += a; a *= gain
    return o / s
def smooth(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def windows(nx, ny, p, cols, seed, cw=8, ch=9, m=(2, 2), dark=.12, col_p=.8):
    r = np.random.default_rng(seed); A = np.zeros((ny * ch, nx * cw, 3), np.float32); cp = r.random(nx) < col_p
    for j in range(ny):
        q = r.random(); fl = p * (.35 + 1.3 * q)
        for i in range(nx):
            if cp[i] and r.random() < fl: A[j * ch + m[1]:j * ch + ch - m[1] + 1, i * cw + m[0]:i * cw + cw - m[0] + 1] = np.array(cols[r.integers(len(cols))]) * r.uniform(.2, 1.0)
    return A
def moon(n=512, seed=3):
    yy, xx = np.mgrid[-1:1:n * 1j, -1:1:n * 1j]; r = np.hypot(xx, yy); m = fbm(n, n, 3, 6, seed); mar = smooth(.50, .60, fbm(n, n, 2, 5, seed + 9)); a = .80 + .35 * (m - .5) - .38 * mar; rg = np.random.default_rng(seed)
    for _ in range(46):
        an, ra = rg.uniform(0, 6.28), rg.uniform(0, .93) ** .6; cx, cy, q = ra * np.cos(an), ra * np.sin(an), rg.choice([.03, .045, .06, .10]) * rg.uniform(.8, 1.2); d = np.hypot(xx - cx, yy - cy) / q; a += .16 * np.exp(-((d - 1) / .22) ** 2) - .10 * (d < 1)
    a = np.clip(a, .1, 1.1) * (1 - .25 * r ** 4); return (a[..., None] * np.array([.86, .94, 1.0])).astype(np.float32), (r < 1)
