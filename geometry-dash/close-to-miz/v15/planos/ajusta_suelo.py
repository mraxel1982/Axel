"""ajusta_suelo.py [nombre=piezas ...]: lo mismo que ajusta_todo.py para el piso (s_*.npz)."""
from base import *
import sys, time; sys.path.insert(0, AQ + '/../pinta')
from pinta import ajusta
MG = 40
CU = dict(r_cerca_a=300, r_cerca_b=330, r_cerca_c=120, r_medio_a=340, r_medio_b=170, r_medio_c=140, r_metro=90, asf1=240, asf2=240, bordillo=170, banqueta=100, luna1=90, luna2=50, fr1=150, fr2=170, fr3=210, fr4=150, fr5=250, fr6=120)
for a in sys.argv[1:] or list(CU):
    k, _, n = a.partition('='); n = int(n) if n else CU[k]; t = time.time(); z = np.load(AQ + f'/s_{k}.npz'); C, o = z['C'].astype(np.float32), z['o']; b = k in ('bordillo', 'banqueta'); mx = 0 if b else MG
    ys, xs = np.where(C[..., 3] > .02); x0, x1, y0, y1 = xs.min() - mx, xs.max() + mx + 1, ys.min() - MG, ys.max() + MG + 1; D = np.pad(C, ((MG, MG), (MG, MG), (0, 0)))[y0 + MG:y1 + MG, x0 + MG:x1 + MG]
    P, v = ajusta(D, n, args=['-cand', 48, '-its', 150, '-lama', .3, '-mx', 120, '-tipos', 'rte' if k[:3] in ('asf', 'bor', 'lun') else 'rtem'], quieto=True); P = P.copy(); t2 = P[:, 0] == 1; d = (x0 + o[0], y0 + o[1])
    for j in (1, 2): P[:, j] += d[j - 1]
    for j in (3, 4, 5, 6): P[t2, j] += d[(j - 1) % 2]
    np.savez(AQ + f'/pz_{k}.npz', P=P.astype(np.float32), v=(v * 255).clip(0, 255).astype(np.uint8), o=np.array(d)); m = D[..., 3]; e = ((v[..., :3] - D[..., :3]) ** 2).mean(2)[m > .9].mean(); print(f'{k:10s} {len(P):4d} piezas  {D.shape[1]}x{D.shape[0]}  psnr {-10 * np.log10(e):.1f}  {time.time() - t:.1f}s', flush=True)
