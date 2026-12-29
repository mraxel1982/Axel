"""ajusta_todo.py [nombre=piezas ...]: convierte cada placa recortada en piezas (motor pinta) y guarda pz_<nombre>.npz en pixeles de la imagen."""
from base import *
import sys, time; sys.path.insert(0, AQ + '/../pinta')
from pinta import ajusta, peso
MG = 60
LAMA = float(os.environ.get('LAMA', .35))
CU = dict(cielo=950, lejos_a=1700, via_a=480, tren=240, medio_a=3100, cerca_a=3300, cerca_b=4300, medio_b=2100, lejos_b=1150, cerca_c=950, via_c=260, tren_c=240, medio_c=2000, lejos_c=1300, puente_c=850, agua_c=600, metro=900, mata_d=480, mata_i=480)
if __name__ == '__main__':
    q = [a for a in sys.argv[1:]] or list(CU)
    for a in q:
        k, _, n = a.partition('='); n = int(n) if n else CU[k]; t = time.time(); L = np.load(AQ + f'/{"" if k == "cielo" else "c_"}{k}.npy').astype(np.float32); ox = 0 if L.shape[1] == W else OX
        if L.shape[2] == 4:
            m = L[..., 3]; ys, xs = np.where(m > .02); x0, x1, y0, y1 = xs.min() - MG, xs.max() + MG + 1, ys.min() - (MG if ys.min() > 95 else 4), ys.max() + MG + 1; C = np.pad(L, ((MG, MG), (MG, MG), (0, 0)))[y0 + MG:y1 + MG, x0 + MG:x1 + MG]
        else: x0, y0 = -MG, 0; C = np.pad(L, ((0, 0), (MG, MG), (0, 0)), mode='reflect')
        a = ['-cand', 48, '-its', 130, '-lama', LAMA] + (['-mx', 140, '-tipos', 'rtemd'] if k == 'cielo' else ['-tipos', 'rtem'] if k in ('agua_c', 'lejos_c') else ['-tipos', 'rted'] if k[:4] in ('mata',) else [])
        P, v = ajusta(C, n, args=a, quieto=True); P = P.copy(); t2 = P[:, 0] == 1
        for j in (1, 2): P[:, j] += (x0 - ox, y0)[j - 1]
        for j in (3, 4, 5, 6): P[t2, j] += (x0 - ox, y0)[(j - 1) % 2]
        np.savez(AQ + f'/pz_{k}.npz', P=P.astype(np.float32), v=(v * 255).clip(0, 255).astype(np.uint8), o=np.array([x0 - ox, y0])); m = C[..., 3] if C.shape[2] == 4 else np.ones(C.shape[:2]); e = ((v[..., :3] - C[..., :3]) ** 2).mean(2)[m > .9].mean(); print(f'{k:9s} {len(P):5d} piezas  {C.shape[1]}x{C.shape[0]}  psnr {-10 * np.log10(e):.1f}  tipos {np.bincount(P[:, 0].astype(int), minlength=5)}  {time.time() - t:.1f}s', v.shape, flush=True)
