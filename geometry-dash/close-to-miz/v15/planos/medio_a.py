"""plano medio del cruce: cafe, tiendas, avenida, tanque y arbol; a la izquierda sigue con el edificio y los arboles de r1."""
from base import *
A = np.load('ave0.npy').copy(); I1, I3 = I['r1'].copy(), I['r3']; BR = np.array((.248, .318, .388), np.float32)
# restos: poste del portico y punta de pincho en el escaparate
A = pega(A, inp(A, pol(caja(923, 403, 948, 434)), 4), pol(caja(921, 401, 950, 436), soft=1)); A = clona(A, 960, 336, 1004, 418, 905, 336, soft=4)
# izquierda: r1 sin estela
m = ((I1.max(2) > .40) & (I1.max(2) - I1.min(2) < .22)).astype(np.float32); q = np.zeros((H, W), np.float32); q[408:476, 185:452] = 1; m = cv2.dilate(m * q, np.ones((7, 7))); I1 = pega(I1, inp(I1, m, 5), cv2.GaussianBlur(m, (0, 0), 1)); I1 = sin_lluvia(I1, 5)
f = I1[336:380, 200:404] * np.array((.50, .52, .50)); g = pol(caja(196, 404, 408, 470), soft=5); t = I1.copy(); t[402:470, 200:404] = np.vstack([f, f[::-1]])[:68]; I1 = pega(I1, t, g)
L = lienzo(); P1 = [(262, 244), (300, 244), (316, 244), (316, 232), (338, 232), (338, 243), (355, 238), (402, 264), (402, 470), (262, 470)]; pone(L, I1, P1, dx=-50); E = I1[:, ::-1].copy(); pone(L, E, [(W - 1 - 348, 243), (W - 1 - 262, 244), (W - 1 - 262, 470), (W - 1 - 348, 470)], dx=-(W - 1) + 2 * 262 - 50)
# avenida del fondo, entre brumas
v = A.copy(); mv = pol(caja(520, 368, 780, 470)); pone(L, v, mv)
pone(L, A, pal('a_tanque')); pone(L, A, [(1050, 470), (1050, 402), (1064, 385), (1062, 360), (1074, 336), (1090, 318), (1110, 306), (1130, 311), (1140, 322), (1140, 470)])
A = pega(A, inp(A, pol(caja(350, 402, 366, 462)), 4), pol(caja(348, 400, 368, 464), soft=1.5)); T = pal('a_tiendas'); C = pal('a_cafe'); pone(L, A, baja(C, 470)); pone(L, A, baja(T, 470)); 
# pie de los edificios: escaparate que baja hasta la acera, y acera mojada con la luz de los escaparates
for x0, x1, a, b in ((354, 549, 446, 458), (776, 1048, 450, 458)):
    for y in range(a, b): L[y, OX + x0:OX + x1, :3] = L[a - 1 - (y - a) // 3, OX + x0:OX + x1, :3] * (1 - .035 * (y - a))
L[440:458, OX + 1046:OX + 1170, :3] = L[422:440, OX + 1046:OX + 1170, :3][::-1] * .7; u = suelo_de(L, 0, 0, 438); acera(L, 120, 549, 457, 468, luz=u); acera(L, 772, 1170, 457, 468, luz=u, seed=1)
for x0, x1, s in ((522, 552, 1), (768, 800, -1)):                                     # la acera dobla hacia la avenida
    pass
E = L[:, OX + 1138 - 90:OX + 1138].copy(); L[:, OX + 1138:OX + 1228] = E[:, ::-1]; k = np.arange(90); L[:300, OX + 1138:OX + 1228, 3] = 0; L[:340, OX + 1150:OX + 1228, 3] *= (np.arange(340) > 318)[:, None]; L[468:, :, 3] = 0; guarda('medio_a', L)
