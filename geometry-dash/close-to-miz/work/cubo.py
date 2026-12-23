"""cubo.py nivel salida.txt fps t0 t1 : recorrido del cubo en la parte nueva (previa 83.90-91.40 y los dos cubos al salir del vidrio), con la fisica del juego, para dibujarlo en el video de muestra.
Tambien comprueba que ese recorrido no toca ningun pincho."""
import sys, os, math; RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, RAIZ + '/v11')
import core
L = core.Level(); NIV, OUT, FPS, T0, T1 = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5]); G, V = 2794.1, 603.72; dt = 1 / 480
s = open(NIV).read(); SOL, PIN = [], []
for t in s.split(';')[1:]:
    v = t.split(',')
    if len(v) < 4: continue
    o = dict(zip(v[::2], v[1::2])); x = float(o['2'])
    if o['1'] in ('1', '8') and 31500 < x < 39300 and o.get('121') != '1':
        w, h = (30, 30) if o['1'] == '1' else (6, 12); w *= abs(float(o.get('128', o.get('32', 1)))); h *= abs(float(o.get('129', o.get('32', 1)))); y = float(o['3']); (SOL if o['1'] == '1' else PIN).append((x - w / 2, x + w / 2, y - h / 2, y + h / 2))
def corre(t, y, salto, orbes, fin, sg=1, y0v=0.0, tmax=None):
    """salto: x donde se pulsa en el suelo. orbes: x del orbe -> (tipo, x donde se suelta). sg -1: gravedad al reves."""
    R = []; vy = y0v; suelo = False; giro = 0.0; dash = None; sal, orb = list(salto), dict(orbes); mal = []
    while t < fin:
        x = L.x(t)
        if dash is not None:
            if x >= dash: dash = None; vy = 0.0
            else: vy = 0.0; meta = round(giro / 90) * 90; giro += (meta - giro) * min(1, dt * 18)
        if dash is None:
            if suelo and sal and x >= sal[0]: vy = sg * V; suelo = False; sal.pop(0)
            for xo in list(orb):
                if x >= xo:
                    tipo, sue = orb.pop(xo)
                    if tipo == 'dash': dash = sue; vy = 0.0
                    else: vy = sg * V
                    suelo = False
        if dash is None and not suelo: vy -= sg * G * dt; vy = max(-810, min(810, vy)); y += vy * dt; giro += sg * 416.7 * dt
        if suelo: meta = round(giro / 90) * 90; giro += (meta - giro) * min(1, dt * 30)
        apoyo = [b[3] if sg > 0 else b[2] for b in SOL if b[0] - 15 < x < b[1] + 15 and (abs(y - sg * 15 - (b[3] if sg > 0 else b[2])) < 9)]
        if vy * sg <= 0 and apoyo and dash is None: y = apoyo[0] + sg * 15; vy = 0.0; suelo = True
        elif suelo and not apoyo: suelo = False
        for b in PIN:
            if x + 15 > b[0] and x - 15 < b[1] and y + 15 > b[2] and y - 15 < b[3]: mal.append((round(t, 3), round(x), round(y), [round(q) for q in b]))
        R.append((t, x, y, giro)); t += dt
    return R, mal
A, m1 = corre(L.t(31940), 840, (31971, 32360, 32548, 32990, 33150, 33731, 33899), {32037.6: ('dash', 32215), 32667.5: ('dash', 32820), 33260.4: ('salto', 0), 33371.9: ('dash', 33590), 33964.6: ('dash', 1e9)}, 91.41)
B, m2 = corre(L.t(38150), 670, (38635,), {}, 108.3); C, m3 = corre(L.t(38204), 670, (38635,), {}, 108.3, sg=-1)
print('toca pinchos:', m1[:3], m2[:3], m3[:3]); W = []
TA, TB = 83.9, 107.14
for k in range(int(round(T0 * FPS)), int(round(T1 * FPS)) + 1):
    t = k / FPS + .001
    for R, a, b, f in ((A, TA, 91.40, 0), (B, TB, 108.3, .35), (C, TB, 108.3, .35)):
        if a <= t < b: q = R[max(0, min(len(R) - 1, int(round((t - R[0][0]) / dt))))]; W.append('%.6f %.3f %.3f %.2f %.3f' % (t, q[1], q[2], q[3], min(1, (b - t) / f) if f else 1))
open(OUT, 'w').write('\n'.join(W) + '\n'); print(len(W), 'filas'); [print(round(q[0], 2), round(q[1]), round(q[2])) for q in A[::240]]
