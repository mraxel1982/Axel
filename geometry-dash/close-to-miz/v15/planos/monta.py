"""monta.py salida D1 D2 ...: junta las capas (dibujo de las piezas) como se veran con la camara avanzada D unidades."""
from base import *
import sys
def cap(k): z = np.load(AQ + f'/pz_{k}.npz'); return z['v'].astype(np.float32) / 255, z['o']
K = dict(near=1.65 - 1.65 * .31, via=1.65 * .22, medA=1.65 * .42, medB=1.65 * .48, medC=1.65 * .43, lej=1.65 * .11, lejB=1.65 * .12, pue=1.65 * .2, met=1.65 - 1.65 * .2)
N = [('cielo', 0, 0, 0)]
C = [('lejos_a', 'lej', 0), ('via_a', 'via', 0), ('tren', 'via', 0), ('lejos_b', 'lejB', 1181), ('lejos_c', 'lej', 2362), ('agua_c', 'lej', 2362), ('puente_c', 'pue', 2362), ('via_c', 'via', 2362), ('tren_c', 'via', 2362), ('medio_a', 'medA', 0), ('medio_b', 'medB', 1181), ('medio_c', 'medC', 2362), ('cerca_a', 'near', 0), ('cerca_b', 'near', 1181), ('cerca_c', 'near', 2362)]
Z = {k: cap(k) for k, *_ in C + N}; Z['metro'] = cap('metro')
def cuadro(D, gap=((345, 1180), (1734, 2272), (2831, 9999))):
    O = np.zeros((560, 1365, 3), np.float32); O[:] = (.2, .24, .3)
    def pon(k, dx, mask=None):
        v, o = Z[k]; v4 = v if v.shape[2] == 4 else np.dstack([v, np.ones(v.shape[:2], np.float32)]); M = np.float32([[1, 0, o[0] + dx], [0, 1, o[1]]]); w = cv2.warpAffine(v4, M, (1365, 560)); a = w[..., 3:4]
        if mask is not None: a = a * mask
        O[:] = O * (1 - a) + w[..., :3] * a if k != 'cielo' else np.where(a > 0, w[..., :3], O)
    pon('cielo', 10); kn = K['near']; X = np.arange(1365)
    for k, p, D0 in C:
        s = 'ABC'.index({'a': 'A', 'b': 'B', 'c': 'C', 'n': 'A'}[k[-1]] if k != 'tren' else 'A'); m = None
        if p != 'near': g0, g1 = gap[s]; m = ((X >= g0 - kn * D) & (X < g1 - kn * D)).astype(np.float32)[None, :, None] * 1.
        pon(k, -K[p] * (D - D0) + 10, m)
    pon('metro', 1344 - 114 - kn * 0 - K['met'] * (D - 700) - kn * 700)
    return O
if __name__ == '__main__': F = [cuadro(float(d)) for d in sys.argv[2:]]; ver(np.vstack([f[80:525] for f in F]), sys.argv[1], .6)
