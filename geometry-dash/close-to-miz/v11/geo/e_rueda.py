from escena import *
hoja = abre('../../entrada/ref/p_hoja/000.png'); C = amplia(hoja[340:690, 840:1672], 2); I = C[30:686, 10:1662]; H, W = I.shape[:2]; q = lambda P: [(x - 10, y - 30) for x, y in P]
CAR = q([(398, 220), (394, 180), (412, 160), (414, 118), (408, 104), (446, 56), (470, 28), (1662, 28), (1662, 576), (1292, 576), (1262, 566), (1236, 610), (1190, 640), (1150, 660), (900, 660), (780, 560), (740, 470), (700, 460), (600, 440), (470, 430), (424, 380), (404, 300)])
HUMO = q([(300, 540), (330, 460), (420, 440), (440, 360), (500, 316), (570, 306), (640, 330), (672, 390), (674, 440), (700, 440), (740, 398), (800, 392), (850, 420), (866, 470), (900, 510), (960, 530), (1000, 512), (1060, 520), (1080, 570), (1130, 600), (1132, 650), (1100, 664), (700, 655), (420, 625), (330, 600)])
# el humo se quita (lo pone el nivel, animado): lo de detras se rehace a mano por zonas
h = poli((H, W), [HUMO]); J = I.copy(); yy, xx = np.mgrid[0:H, 0:W]
cx, cy = 1020 - 10, 425 - 30; r = np.hypot(xx - cx, yy - cy); suelo = yy > 590 - 30
J = rellena(I, ~h, h, 2); goma = (.030, .028, .036); J[h & (r < 262)] = goma; J[h & (r < 262) & (r > 222)] = (.055, .050, .062); J[h & (r >= 262) & (r < 300) & ~suelo] = (.012, .008, .014)
pasa = h & (r >= 300) & ~suelo & (xx > 400 - 10); J[pasa] = np.array((.050, .008, .020))
J[h & suelo & (r >= 262)] = (.040, .036, .052); J[h & ~suelo & (xx <= 400 - 10)] = np.where((yy[h & ~suelo & (xx <= 400 - 10)] > 430 - 30)[:, None], (.030, .026, .036), (.05, .045, .06))
J[r < 200] = (.012, .012, .018)                                        # hueco de la llanta: los radios giran aparte
peso = pesos(H, W, [(q(caja(430, 120, 575, 215)), 1.6), (q(caja(180, 435, 275, 520)), 2)])
capas = [('fondo', None, dict(n=.9)), ('coche', [CAR], dict(n=1.1, ext=0))]
out = escena('rueda', J, capas, .44, W / 2, H / 2, N=2600, peso=peso, filtro=(8, 13), ext=30)
guarda('../ver/e_rueda.png', vista(out, z=1.06))
