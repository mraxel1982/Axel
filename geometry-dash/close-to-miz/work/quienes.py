"""quienes.py NIVEL QUIEN.json t0,t1 [t0,t1 ...] : que grupos cuestan mas en cada ventana y quien los pidio en el generador"""
import subprocess, sys, os, json
from concurrent.futures import ThreadPoolExecutor
S = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/gdsim'
N, Q = sys.argv[1], json.load(open(sys.argv[2])); W = [w for w in sys.argv[3:]]
def corre(w):
    return subprocess.run([S + '/gdsim', '--level', N, '--shapes', S + '/shapes.txt', '--coste', '--quienes', '--paso', '3', '--w', '800', '--h', '360', '--times', w], capture_output=True, text=True).stdout.strip().split('\n')
with ThreadPoolExecutor(4) as ex: R = list(ex.map(corre, W))
for w, o in zip(W, R):
    d = dict(zip(o[0].split(), map(float, o[1].split()))); print(f"== {w}: activas {d['activas']:.0f} entran {d['entran']:.0f} seguir {d['seguir']:.0f} mover {d['moverE']:.0f}+{d['moverC']:.0f} girar {d['girar']:.0f} estirar {d['estirar']:.0f} relleno {d['relleno']:.1f} corridas {d['corridas']:.0f}")
    for l in o[2:]:
        a = l.split()
        if len(a) == 5 and a[0] != 'mete' and float(a[2]) > 3: print(f"   {a[0]:7} g{a[1]:5} {a[2]:>6}/paso de {a[3]:>6} (cada paso {a[4]:>5})  {Q.get(a[1], '?')[:90]}")
