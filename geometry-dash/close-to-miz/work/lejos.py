"""lejos.py nivel t0 t1 paso [margen]: objetos que se ven pero cuyo centro queda muy fuera de la pantalla (el juego podria dejar de dibujarlos)"""
import subprocess, sys, re, os, collections
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/gdsim'; lv, a, b, st = os.path.abspath(sys.argv[1]), *map(float, sys.argv[2:5]); mg = float(sys.argv[5]) if len(sys.argv) > 5 else 220; p = f'{G}/_l{os.getpid()}'; T = [round(a + i * st, 3) for i in range(int((b - a) / st) + 1)]
D = {}
for k in range(0, len(T), 12):
    q = T[k:k + 12]; e = subprocess.run(['./gdsim_perf', '--level', lv, '--times', ','.join('%.3f' % t for t in q), '--w', '800', '--h', '360', '--noshader', '--dump', p], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, cwd=G)
    for i, t in enumerate(q):
        fn = f'{p}_{i}.txt'
        if not os.path.exists(fn): continue
        for l in open(fn):
            m = re.match(r'(\d+) (\d+) zl(-?\d+) zo(-?\d+) c(\d+) a([\d.]+) \((-?[\d.]+),(-?[\d.]+)\) sc\((-?[\d.]+),(-?[\d.]+)\) px\[(-?\d+) (-?\d+) (-?\d+) (-?\d+)\].*g(.*)', l)
            if not m: continue
            id_, al = int(m[2]), float(m[6]); x0, y0, x1, y1 = map(int, m.groups()[10:14])
            if al < .02 or x1 <= 0 or x0 >= 800 or y1 <= 0 or y0 >= 360: continue
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; dx = max(0, -cx, cx - 800); dy = max(0, -cy, cy - 360); d = max(dx, dy) * 320 / 360        # unidades a zoom 1
            if d > mg: q_ = D.setdefault(int(m[1]), [id_, d, t, t, m[15].strip(), m[5], (x1 - x0, y1 - y0)]); q_[1] = max(q_[1], d); q_[3] = t
        os.remove(fn)
C = collections.defaultdict(list)
for i, v in D.items(): C[v[4]].append((i, v))
for g, v in sorted(C.items(), key=lambda q: -len(q[1]))[:25]: print(f"t {min(q[1][2] for q in v):.2f}-{max(q[1][3] for q in v):.2f} g[{g}] n {len(v)} lejos max {max(q[1][1] for q in v):.0f} ids {collections.Counter(q[1][0] for q in v).most_common(2)} canal {v[0][1][5]} ej px {v[0][1][6]}")
print('TOTAL', len(D))
