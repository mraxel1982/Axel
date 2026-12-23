"""noche3d.py : pinta el coche 3D propio con luz de noche (luna, farolas, neon rojo, asfalto mojado) y devuelve la imagen lineal y las mascaras."""
import sys, numpy as np, math, cv2
sys.path.insert(0, '../dibujo')
from coche3d import *
import malla as ml
def banda(x, c, w, s): return 1 / (1 + np.exp((np.abs(x - c) - w) / s))
def cielo_(D, giro=0.0, rojo=1.0, ancha=1.0):
    """entorno de noche: color que llega desde la direccion D (n,3)."""
    x, y, z = D[..., 0], D[..., 1], D[..., 2]; az = np.degrees(np.arctan2(x, z)) + giro; az = (az + 180) % 360 - 180; el = np.degrees(np.arcsin(np.clip(y, -1, 1))); o = np.zeros(D.shape); up = np.clip(el / 90, 0, 1)
    a = np.array((.105, .092, .130)); b = np.array((.022, .020, .034)); o += np.where(el[..., None] > 0, a + (b - a) * up[..., None] ** .55, np.array((.020, .017, .024)))
    def pon(m, c): nonlocal o; o = o + m[..., None] * np.array(c)
    if ancha > 1:                                                   # version difusa para el metalizado
        d = np.hypot((az - 38 + 180) % 360 - 180, el - 34); pon(np.exp(-(d / 30) ** 2), (.95, .87, .92)); pon(np.exp(-((el - 24) / 20) ** 2) * (.6 + .4 * np.cos(np.radians(2 * az))), (.30, .21, .14)); pon(np.exp(-((el - 7) / 10) ** 2) * banda(np.abs(az), 96, 58, 12), (.42 * rojo, .05 * rojo, .09 * rojo)); return o
    d = np.hypot((az - 38 + 180) % 360 - 180, el - 34); pon(1 / (1 + np.exp((d - 9) / 1.6)), (5.2, 4.8, 4.9)); pon(np.exp(-(d / 26) ** 2), (.34, .30, .36))      # luna
    for k in range(-3, 5):
        for sg in (-1, 1): e = np.hypot((az - (sg * 62 + k * 24) + 180) % 360 - 180, (el - 26 + 2.2 * abs(k)) * 1.5); pon(1 / (1 + np.exp((e - 3.4) / 1.0)), (3.4, 2.35, 1.45)); pon(np.exp(-(e / 11) ** 2), (.20, .135, .085))    # farolas
    pon(banda(el, 7.5, 1.2, .5) * banda(np.abs(az), 96, 58, 3), (2.6 * rojo, .20 * rojo, .42 * rojo)); pon(banda(el, 15, .8, .4) * banda(np.abs(az), 120, 30, 3), (.9, .78, .78)); pon(banda(el, 3, 2.6, 1.2) * (.5 + .5 * np.sin(np.radians(az * 9))), (.10, .075, .10))
    pon(banda(el, -9, 2.5, 1.5) * banda(np.abs(az), 90, 60, 6), (.42 * rojo, .035 * rojo, .08 * rojo)); pon(np.exp(-((el + 6) / 5) ** 2) * (np.sin(np.radians(az * 14)) > .72), (.40, .30, .22)); return o
def rot_y(D, a): c, s = math.cos(a), math.sin(a); return np.stack([D[..., 0] * c + D[..., 2] * s, D[..., 1], -D[..., 0] * s + D[..., 2] * c], -1)
def pinta3d(M, cam, win, res, chapa=(.020, .019, .027), faros=1.0, pilotos=1.0, giro=0.0, rojo=1.0, metal=.30, esp=1.0, zl=lambda p: p, facetas=0, sem=4):
    """zl: pasa de mundo a coordenadas del coche (para repartir materiales)."""
    g = GBuf(M, cam, win, res); on = g.z < 1e8; o = np.zeros((g.h, g.w, 3)); p, n, v, r, nv, m = g.p[on], g.n[on], g.v[on], g.r[on], g.nv[on], g.m[on].copy(); loc = zl(p); z = (m == 1) | (m == 14); m[z] = zonas(loc[z], m[z]); C = np.zeros((len(p), 3))
    sh = np.clip(.35 + .65 * p[:, 1] / .5, .15, 1)[:, None]                                  # oclusion cerca del suelo
    if facetas:                                                # arte geometrico: la carroceria se parte en caras planas, cada una con su propia normal
        from scipy.spatial import cKDTree
        rg = np.random.default_rng(sem)
        for mt, nf in ((1, facetas), (2, max(8, facetas // 7))):
            k = np.where(m == mt)[0]
            if len(k) < 50: continue
            X = np.concatenate([loc[k], n[k] * .30], 1); S_ = [X[rg.integers(len(X))]]; dd = np.linalg.norm(X[::17] - S_[0], axis=1); Y = X[::17]
            for _ in range(nf - 1): q_ = rg.random(6); c_ = np.argsort(-dd)[(q_ * len(dd) * .10).astype(int)]; j_ = c_[np.argmax(dd[c_])]; S_.append(Y[j_]); dd = np.minimum(dd, np.linalg.norm(Y - Y[j_], axis=1))
            ix = cKDTree(np.array(S_)).query(X)[1]; cnt = np.maximum(np.bincount(ix, minlength=nf), 1)[:, None]; mm_ = lambda A_: np.stack([np.bincount(ix, A_[:, e], minlength=nf) for e in range(3)], 1) / cnt; nm = mm_(n[k]) + rg.normal(0, .045, (nf, 3)); nm /= np.linalg.norm(nm, axis=1, keepdims=True); vm = mm_(v[k]); vm /= np.linalg.norm(vm, axis=1, keepdims=True); n[k] = nm[ix]; v[k] = vm[ix]; nv[k] = np.clip((n[k] * v[k]).sum(1), 0.02, 1); r[k] = 2 * nv[k][:, None] * n[k] - v[k]
    F = (.045 + .955 * (1 - nv) ** 5)[:, None]; E = cielo_(r, giro, rojo); lisa = cielo_(r, giro, rojo, 2)
    dif = np.clip(n[:, 1], 0, 1)[:, None] * np.array((.30, .27, .34)) + np.clip(.6 * n[:, 0] + .3, 0, 1)[:, None] * np.array((.12, .05, .06)) + .10
    k = m == 1; C[k] = (np.array(chapa) * dif[k] * 3.2 + F[k] * E[k] * 1.1 * esp + metal * lisa[k] * np.array(chapa) / max(chapa) * .8 + .030 * E[k]) * sh[k]
    k = m == 2; C[k] = .006 + F[k] * E[k] * 1.0 + .055 * E[k]
    k = (m == 3) | (m == 8); C[k] = np.array((.008, .007, .010)) * (1 + 1.5 * dif[k]) + .10 * F[k] * E[k]
    k = m == 4; C[k] = np.array((.016, .014, .018)) * (.6 + 2.2 * dif[k]) + .05 * F[k] * lisa[k]
    k = (m == 5) | (m == 11); C[k] = np.array((.42, .40, .44)) * lisa[k].mean(1, keepdims=True) * 1.7 + np.array((.075, .070, .082)) * dif[k] * 3
    k = m == 6; y = loc[k][:, 1]; C[k] = np.array((.16, .15, .18)) * (.35 + .4 * F[k]) + np.array((1.0, .97, .98)) * faros * np.clip(1.5 - np.abs(np.abs(loc[k][:, 0]) - .70) / .16, 0, 1)[:, None] * .95 + .25 * faros
    k = m == 12; C[k] = np.array((1, .98, 1)) * (.10 + 1.0 * faros)
    k = m == 7; C[k] = np.array((.95, .045, .115)) * (.12 + .95 * pilotos)
    k = m == 9; C[k] = (.010, .009, .012); k = m == 10; C[k] = (.40, .38, .40); k = m == 13; C[k] = (.05, .045, .05)
    o[on] = C; mm = np.zeros(on.shape, np.uint8); mm[on] = m; return np.clip(o, 0, 1), on, mm, g
def baja(I, on, mm, k):
    """reduce la imagen k veces con antialias."""
    h, w = I.shape[0] // k, I.shape[1] // k; return cv2.resize(I.astype(np.float32), (w, h), interpolation=cv2.INTER_AREA), cv2.resize(on.astype(np.float32), (w, h), interpolation=cv2.INTER_AREA), mm[k // 2::k, k // 2::k][:h, :w]
