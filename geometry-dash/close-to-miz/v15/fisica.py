"""Fisica del cubo del juego (velocidad normal) para disenar y comprobar un recorrido: saltos, pads, orbes, bloques y pinchos.
Unidades del nivel y segundos. Las constantes son las del juego: salto 11.18, gravedad .958199 por paso de 1/60*.9, pad 16, orbe rojo x1.38, orbe rosa x.72."""
G, VJ, VMAX = .958199024 * 54 * 54, 11.1800318 * 54, 15 * 54.
VEL = 311.58
PAD = {'35': 16 * 54., '140': .65 * 16 * 54, '1332': 1.25 * 16 * 54}
ORBE = {'36': VJ, '141': .72 * VJ, '1333': 1.38 * VJ}
class Mundo:
    """bloques (x0, x1, y0, y1), pinchos (x0, x1, y0, y1), pads (x, y, id) y orbes (x, y, id)."""
    def __init__(s, bloques, pinchos, pads=(), orbes=()): s.B, s.P, s.pads, s.orb = list(bloques), list(pinchos), list(pads), list(orbes)
def corre(M, x, y, clics, x1, vy=0., suelo=False, hz=240, traza=False, mant=.06):
    """simula desde x hasta x1. clics: x donde se pulsa (se mantiene mant segundos). Devuelve (vivo, eventos, traza)."""
    dt = 1 / hz; C = sorted(clics); ci = 0; hasta = -1.; usado = True; ev = []; tr = []; hecho = set(); giro = 0.; ap = None
    while x < x1:
        x += VEL * dt
        if ci < len(C) and x >= C[ci]: hasta = C[ci] + VEL * mant; ci += 1; usado = False; ev.append(('clic', round(x, 1), round(y, 1)))
        pulsa = x <= hasta
        for i, (px, py, t) in enumerate(M.pads):
            if ('p', i) not in hecho and abs(x - px) < 15 + 12.5 and y - 15 < py + 2.5 and y + 15 > py - 2.5: hecho.add(('p', i)); vy = PAD[t]; suelo = False; ev.append(('pad', round(x, 1), round(y, 1)))
        if not suelo and pulsa and not usado:
            for i, (ox, oy, t) in enumerate(M.orb):
                if ('o', i) not in hecho and abs(x - ox) < 33 and abs(y - oy) < 33: hecho.add(('o', i)); vy = ORBE[t]; usado = True; ev.append(('orbe', round(x, 1), round(y, 1))); break
        if suelo and pulsa and (not usado or True): vy = VJ; suelo = False; usado = True; ev.append(('salto', round(x, 1), round(y, 1)))
        elif not suelo: vy = max(-VMAX, vy - G * dt)
        y0 = y; y += 0 if suelo else vy * dt; ap = None
        for a, b, c, d in M.B:
            if x + 15 <= a or x - 15 >= b: continue
            if vy <= 0 and y - 15 <= d and y0 - 15 >= d - 10 and y > d: ap = d
            elif x + 4.5 > a and x - 4.5 < b and y + 4.5 > c and y - 4.5 < d: return False, ev + [('choca', round(x, 1), round(y, 1))], tr
        if ap is not None:
            if not suelo: ev.append(('cae', round(x, 1), round(ap + 15, 1)))
            y = ap + 15; vy = 0.; suelo = True
        elif suelo: suelo = False
        for a, b, c, d in M.P:
            if x + 15 > a and x - 15 < b and y + 15 > c and y - 15 < d: return False, ev + [('pincho', round(x, 1), round(y, 1))], tr
        if y < 600: return False, ev + [('hueco', round(x, 1), round(y, 1))], tr
        if traza:
            giro = giro + 415.4 * dt if not suelo else giro + (round(giro / 90) * 90 - giro) * min(1, dt * 28)
            tr.append((x, y, giro))
    return True, ev, tr
def margenes(M, x, y, clics, x1, paso=1.5, **k):
    """cuantos milisegundos se puede adelantar o atrasar cada pulsacion sin morir (dejando las demas en su sitio)."""
    out = []
    for i in range(len(clics)):
        r = []
        for sg in (-1, 1):
            d = 0
            while d < 90:
                q = list(clics); q[i] += sg * (d + paso)
                if not corre(M, x, y, q, x1, **k)[0]: break
                d += paso
            r.append(round(d / VEL * 1000))
        out.append(tuple(r))
    return out
