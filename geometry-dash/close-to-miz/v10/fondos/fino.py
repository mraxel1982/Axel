"""fino.py [carpeta fit] : elige que pinceladas de cada fondo sobran en "Low Detail Mode" (se marcan como alto detalle).
Luces: las mas tenues, hasta el 28 % de la energia de su capa. Base: las que menos cambian la imagen por superficie pintada.
Escribe fit/<plano>/fino.lst: una linea por capa con los numeros de pincelada. En detalle normal no cambia nada."""
import os, sys, numpy as np
from concurrent.futures import ProcessPoolExecutor
F = (sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'fit')).rstrip('/') + '/'; W, H, Q = 760, 420, 4
def load(p): return [tuple(map(float, l.split())) for l in open(p)]
def area(q):                                       # superficie que toca de verdad la pantalla
    x, y, rx, ry, th = q[:5]; c, s = abs(np.cos(th)), abs(np.sin(th)); a, b = rx * c + ry * s, rx * s + ry * c
    w = max(0, min(W, x + a) - max(0, x - a)); h = max(0, min(H, y + b) - max(0, y - b)); return w * h * min(1, rx * ry / max(1e-6, a * b))
def cone(q, X, Y):
    x, y, rx, ry, th = q[:5]; c, s = np.cos(th), np.sin(th); u, v = (X - x) * c + (Y - y) * s, -(X - x) * s + (Y - y) * c
    return np.maximum(0, 1 - np.sqrt((u / max(rx, .5)) ** 2 + (v / max(ry, .5)) ** 2)).astype(np.float32)
def base(sp, share=.42, rounds=9):
    Y, X = np.mgrid[Q / 2:H:Q, Q / 2:W:Q]; ix = [i for i, q in enumerate(sp) if not (len(q) > 8 and q[8] >= 2)]; A = np.stack([cone(sp[i], X, Y).ravel() for i in ix]); C = np.array([sp[i][5:8] for i in ix], np.float32); S = np.array([area(sp[i]) for i in ix])
    on = np.ones(len(ix), bool); goal = share * S.sum(); gone = 0
    for r in range(rounds):
        k = np.flatnonzero(on); a = A[k]; T = np.ones_like(a); T[:-1] = np.cumprod((1 - a)[:0:-1], 0)[::-1]; U = np.zeros((a.shape[1], 3), np.float32); E = np.zeros(len(k))
        for n in range(len(k)): d = C[k[n]] - U; E[n] = ((T[n] * a[n])[:, None] ** 2 * d * d).sum(); U += a[n][:, None] * d
        score = E * Q * Q / np.maximum(S[k], 1); lim = goal * (r + 1) / rounds
        for n in np.argsort(score):
            if gone >= lim: break
            on[k[n]] = False; gone += S[k[n]]
    def final(k):
        U = np.zeros((A.shape[1], 3), np.float32)
        for n in k: U += A[n][:, None] * (C[n] - U)
        return U
    return [ix[n] for n in np.flatnonzero(~on)], gone / S.sum(), float(np.abs(final(np.flatnonzero(on)) - final(range(len(ix)))).mean())
def light(sp, share=.28):
    ix = [i for i, q in enumerate(sp) if not (len(q) > 8 and q[8] >= 2)]; lum = {i: .299 * sp[i][5] + .587 * sp[i][6] + .114 * sp[i][7] for i in ix}; S = {i: area(sp[i]) for i in ix}; E = sum(lum[i] * S[i] for i in ix); e = 0; out = []
    for i in sorted(ix, key=lum.get):
        e += lum[i] * S[i]
        if e > share * E: break
        out.append(i)
    return sorted(out), sum(S[i] for i in out) / max(1, sum(S.values()))
def one(n):
    d = F + n + '/'; txt = []; msg = []
    for f in sorted(os.listdir(d)):
        if not f.endswith('.txt') or f in ('foco.txt',): continue
        sp = load(d + f); k = f[:-4]
        if not sp: continue
        if k == 'base': out, a, err = base(sp); msg.append('base %d/%d area -%.0f%% cambio %.4f' % (len(out), len(sp), a * 100, err))
        else: out, a = light(sp); msg.append('%s %d/%d -%.0f%%' % (k, len(out), len(sp), a * 100))
        txt.append(k + ' ' + ' '.join(map(str, out)))
    open(d + 'fino.lst', 'w').write('\n'.join(txt) + '\n'); return n + ': ' + ' | '.join(msg)
if __name__ == '__main__':
    os.environ['OMP_NUM_THREADS'] = '1'
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(one, sorted(x for x in os.listdir(F) if os.path.exists(F + x + '/base.txt'))): print(r, flush=True)
