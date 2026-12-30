"""franja.py NIVEL [--fase F] [--tarde N]: filas negras de lado a lado en siete tomas de la cinematica: solo deben salir las dos barras de cine, arriba y abajo.
   --fase adelanta al jugador una fraccion de paso; --tarde 1 retrasa un paso los movimientos (asi fallaba la v12)."""
import subprocess, numpy as np, sys, os
S = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/gdsim'; ts = [92.0, 92.7, 95.55, 96.11, 97.55, 99.6, 104.90]; W, H = 1200, 540; lvl = sys.argv[1]; ex = sys.argv[2:]
e = subprocess.run([S + '/gdsim', '--level', lvl, '--shapes', S + '/shapes.txt', '--times', ','.join(map(str, ts)), '--w', str(W), '--h', str(H)] + ex, capture_output=True); F = np.frombuffer(e.stdout, np.uint8).reshape(len(ts), H, W, 3).astype(int)
for t, f in zip(ts, F):
    m = f[:, 60:1140].max(2).mean(1) < 1.5; r = []; a = None                              # tramos de filas negras
    for y in range(H + 1):
        n = y < H and m[y]
        if n and a is None: a = y
        if not n and a is not None: r.append((a * 2, y * 2 - 1)); a = None
    print(t, 'filas negras (de 1080):', [q for q in r if q[1] - q[0] > 8])
