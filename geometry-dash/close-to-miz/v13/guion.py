"""El guion de la cinematica: en que escenario se filma cada toma, donde esta la camara y que partes salen.
Los escenarios estan quietos, uno al lado de otro, muy por encima del nivel; la que salta de toma en toma es la camara (trigger Static). Se apunta todo antes de
dibujar nada: asi lo que va pegado a la pantalla sabe en que toma cae y se pone en su lugar definitivo."""
from plato import *
import json
VER, DER = tq(52), tq(55)                                                         # luz verde; empieza el derrape
RECUERDO = (tq(69), tq(70))                                                       # la salida vuelve detras del juego
LUGAR = {'P2': (34950, 3000), 'P1': (36250, 3000), 'P3': (37550, 3000), 'P4': (38850, 3000)}      # punto de fuga de cada escenario
_J = json.load(open(HERE + '/malla/derrape.json')); TS = DER + _J['TA']; TN = TS + _J['TD']       # el coche entra derrapando; tapa la pantalla
# (toma, escenario, empieza, acaba, [(t, x, altura, zoom, punto de fuga en pantalla x, y[, suavizado, fuerza])], partes que salen, {pieza que se corre: (dx, dy)})
GUION = (
    ('frente', 'P2', tq(48), tq(48, 12), [(tq(48), .30, .44, 2.05, -78, -30), (tq(48, 4), .24, .45, 1.86, -70, -30, 0, 2), (tq(48, 12), -.22, .46, 1.12, -14, -34, 1, 1.9)], ('frente',), {}),
    ('tras', 'P1', tq(48, 12), tq(49, 8), [(tq(48, 12), -1.2, .42, 1.62, 140, -34), (tq(49, 1), -.7, .50, 1.36, 104, -36, 3, 1.8), (tq(49, 8), .35, .86, 1.0, 44, -52, 1, 2.0)], ('tras',), {}),
    ('pista', 'P1', tq(49, 8), tq(50, 4), [(tq(49, 8), .95, .55, 1.34, -44, 6), (tq(50, 4), -.15, 1.70, 1.0, -4, -72, 1, 1.9)], ('grid', 'delante', 'helicoptero'), {}),
    ('mujer', 'P1', tq(50, 4), tq(50, 10), [(tq(50, 4), -2.5, 1.50, 1.08, 96, -40), (tq(50, 10), -1.7, 1.62, 1.26, 74, -30, 0, 2)], (), {'luna': (52, -14)}),
    ('cabina', 'P1', tq(50, 10), tq(51, 2), [(tq(50, 10), -1.75, 1.10, 1.26, 12, 2), (tq(51), -1.75, 1.10, 1.10, 10, 14, 3, 2), (tq(51, 2), -1.75, 1.10, 1.06, 10, 16, 0, 2)], (), {}),
    ('salida', 'P1', tq(51, 2), tq(51, 10), [(tq(51, 2), -.9, 1.25, 1.42, 62, 34), (tq(51, 8), .0, 1.42, 1.06, 6, 14, 3, 1.8), (tq(51, 10), .0, 1.42, 1.0, -2, 10, 0, 2)], ('linea', 'juez'), {}),
    ('rueda', 'P1', tq(51, 10), VER, [(tq(51, 10), -2.5, .78, 1.08, -88, -54), (VER, -2.5, .78, 1.28, -52, -40, 1, 1.7)], ('uno',), {}),
    ('arranca', 'P2', VER, tq(52, 8), [(VER, 0, .46, 1.52, -8, -44), (VER + .24, 0, .46, 1.44, -6, -42, 3, 1.8), (tq(52, 8), 0, .46, 1.02, 0, -42, 1, 1.8)], ('arranca',), {}),
    ('sale', 'P1', tq(52, 8), tq(53), [(tq(52, 8), 0, 1.30, 1.0, 0, 20), (tq(52, 8) + .34, 0, 1.30, 1.12, 4, 12, 3, 1.8), (tq(53), 0, 1.30, 1.46, 0, -4, 1, 1.6)], ('sale', 'juez'), {}),
    ('caza', 'P3', tq(53), tq(53, 8), [(tq(53), 0, 1.35, 1.04, 0, 6), (tq(53, 4), 0, 1.35, 1.12, 0, 6, 0, 2), (tq(53, 8), 0, 1.35, 1.34, 0, 6, 1, 1.8)], (), {'luna': (-46, -46)}),
    ('lado', 'P3', tq(53, 8), tq(54, 4), [(tq(53, 8), -20, .95, 1.06, 0, 24), (tq(54), 12, .95, 1.14, 0, 24, 0, 2), (tq(54, 4), 24, .95, 1.26, 0, 24, 1, 1.7)], (), {'luna': (-190, -62)}),
    ('rebasa', 'P4', tq(54, 4), DER, [(tq(54, 4), 0, .62, 1.02, 0, -26), (tq(54, 4) + .74, 0, .62, 1.08, 0, -26, 0, 2), (DER, 0, .62, 1.30, 0, -26, 1, 1.8)], (), {}),
    ('derrape', 'P1', DER, TN - .035, [(DER, -1.3, .92, 1.06, 55, -77), (TS, 0, _J['h'], 1.09, 55, -77, 3, 1.8), (TN - .035, 0, _J['h'], 1.17, 55, -77, 2, 1.8)], ('deriva', 'delante', 'helicoptero'), {}))
def guion(sh):
    """pone las camaras de todas las tomas (una sola vez) y devuelve lo que se filma en cada escenario."""
    if 'guion' not in sh.rec:
        R = sh.rec['guion'] = {}
        for nom, e, t0, t1, K, con, cor in GUION: sh.fija(t0, t1, LUGAR[e][0] - K[0][4], LUGAR[e][1] - K[0][5]); R.setdefault(e, []).append((t0, t1, K, con, cor))
    return sh.rec['guion']
def ventanas(K, junta=3.0):
    """cuando se ve un escenario; dos tomas separadas por menos de 'junta' segundos cuentan como una (a los bucles no les daria tiempo de acabar su vuelta y volver a empezar)."""
    R = []
    for a, b, *_ in sorted(K, key=lambda q: q[0]):
        if R and a - R[-1][1] < junta: R[-1][1] = b
        else: R.append([a, b])
    return R
def escenario(sh, nom, H, hace, **q):
    """construye un escenario la primera vez que se pide. Cada uno tiene su propia vida (viento, publico, neones), que solo corre mientras se ve; las tres luces de la noche son las mismas en todos."""
    if nom not in sh.rec:
        K = guion(sh)[nom]; lz = sh.rec.setdefault('lz', None) or Noche(sh.L); sh.rec['lz'] = lz; P = sh.rec[nom] = Plato(sh, K[0][0], vida=Vida(sh, ventanas(K), lz), H=H, lugar=LUGAR[nom], **q); hace(P, K[0][0], K[-1][1]); P.K = K
    return sh.rec[nom]
