from base import *
I1, I3, I5, I6 = I['r1'], I['r3'], I['r5'], I['r6']; BR = (.215, .270, .330)
L = lienzo(); q = pol(caja(-90, -5, 298, 440)); t0 = sigue_abajo(sin_lluvia(I3, 5), caja(0, 0, 298, 9), 100, 40)
# edificio de vidrio de la izquierda: en r6 y r3 se ve entero hasta la baranda; abajo se repite
g = I3.copy(); g[112:470, :250] = np.vstack([I3[18:104, :250]] * 6)[:358]; g[112:470, 250:300] = np.vstack([I3[40:104, 250:300]] * 7)[:358]; pone(L, g, caja(-90, -5, 298, 470))
T7 = [(1009, 196), (1022, 181), (1079, 182), (1082, 190), (1082, 330), (1009, 330)]
for n, im, yb, per in (('a_t1', I1, 234, 60), ('a_t2', I1, 330, 26), ('a_t3', I5, 290, 40), ('a_t5', I1, 285, 20), (T7, I6, 330, 60), ('a_t6', I1, 292, 20), ('a_t4', I5, 288, 60), ('a_t8', I1, 150, 40)): P = pal(n) if isinstance(n, str) else n; pone(L, sigue_abajo(im, P, yb, per), baja(P, 470))
GR = [[(473, 118), (488, 118), (488, 300), (473, 300)], [(466, 151), (489, 146), (521, 153), (522, 161), (512, 174), (506, 172), (500, 165), (466, 168)]]; N = lienzo(); [pone(N, sigue_abajo(I5, [(466, 0), (522, 0)], 255, 40), p) for p in GR]; m = L[..., 3:4]; L[..., :3] = L[..., :3] * m + N[..., :3] * (1 - m); L[..., 3] = np.maximum(L[..., 3], N[..., 3])
s = [(590, 440), (590, 306), (597, 305), (597, 292), (614, 292), (614, 312), (653, 312), (653, 296), (688, 296), (690, 302), (727, 302), (727, 372), (735, 372), (735, 440)]; F = lienzo(); pone(F, I1, s); bruma(F, 330, 430, BR, .55)
for x in (-240, 150, 390): pone(L, F[:, OX:OX + W, :3], F[:, OX:OX + W, 3] * (np.arange(W) > 560) * (np.arange(W) < 740), dx=x) if False else None
G = lienzo(); [pone(G, F[:, OX:OX + W][:, ::-1, :3] if e else F[:, OX:OX + W, :3], F[:, OX:OX + W][:, ::-1, 3] if e else F[:, OX:OX + W, 3], dx=x) for x, e in ((-560, 0), (-430, 1), (-280, 0), (-20, 1), (135, 0), (300, 1), (440, 0), (560, 1))]; pone(G, F[:, OX:OX + W, :3], F[:, OX:OX + W, 3])
m = L[..., 3:4]; O = lienzo(); a = m + G[..., 3:4] * (1 - m); O[..., :3] = (L[..., :3] * m + G[..., :3] * G[..., 3:4] * (1 - m)) / np.maximum(a, 1e-4); O[..., 3] = a[..., 0]
bruma(O, 230, 430, BR, .72); O[440:, :, 3] = 0; guarda('lejos_a', O)
