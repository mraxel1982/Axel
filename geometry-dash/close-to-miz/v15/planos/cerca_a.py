"""edificios de cerca del cruce: izquierda (DINER, RECORDS, BAR, DELI) y derecha."""
from base import *
from borde import pega_borde
A = np.load('ave0.npy').copy(); R = np.random.RandomState(3)
def abajo(A, x0, x1, ya, yb, yz):
    """alarga lo que hay sobre ya hasta yb y pone un zocalo hasta yz."""
    h = 30; q = cv2.resize(A[ya - h:ya, x0:x1], (x1 - x0, yb - (ya - h)), interpolation=cv2.INTER_CUBIC); A[ya - h:yb, x0:x1] = q; z = q[-6:].mean(0, keepdims=True) * .30 + np.array((.085, .070, .070)); A[yb:yz, x0:x1] = z * (1 - .3 * np.linspace(0, 1, yz - yb)[:, None, None]); A[yb:yb + 2, x0:x1] = z * 1.7 + .03; return A
m = ((A.min(2) > .34) & (A.max(2) - A.min(2) < .16)).astype(np.float32); q = np.zeros((H, W), np.float32); q[374:446, 262:292] = 1; q[374:446, 304:350] = 1; m = cv2.dilate(m * q, np.ones((5, 5))); A = pega(A, inp(A, m, 4), cv2.GaussianBlur(m, (0, 0), .8))
# pinchos y poste: la tienda de la esquina sigue y el arbol baja oscuro
A = clona(A, 226, 404, 270, 450, 100, 402, soft=3); t = np.vstack([A[366:404, 266:352][::-1], A[366:404, 266:352]])[:60]; q = A.copy(); q[402:462, 266:352] = t * np.linspace(.8, .35, 60)[:, None, None]; A = pega(A, q, pol(caja(268, 404, 352, 462), soft=2)); A[300:450, 294:302] = A[300:301, 294:302] * np.linspace(1, .45, 150)[:, None, None]
B = A.copy(); abajo(B, 92, 352, 442, 474, 490); A[:, 92:352] = B[:, 92:352]; abajo(A, 1140, W, 444, 476, 490); A[490:] = A[489]
L = lienzo(); Z = baja(pal('a_izq'), 490); pone(L, A, Z); pone(L, I['r5'], pega_borde(I['r5'], [(300, 283), (312, 279), (336, 279), (347, 288), (330, 294), (308, 293)], 2)); pone(L, A, baja(pal('a_der'), 490)); pone(L, I['r5'], pega_borde(I['r5'], [(1141, 350), (1150, 346), (1168, 346), (1176, 356), (1166, 356), (1144, 354)], 2))
# hacia fuera de la imagen: espejo
L[:, :OX] = L[:, OX:2 * OX][:, ::-1]; L[338:382, 0:OX] = np.tile(L[338:382, OX + 2:OX + 12], (1, 8, 1)); guarda('cerca_a', L)
