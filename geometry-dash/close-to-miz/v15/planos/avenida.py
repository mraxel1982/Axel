"""placa limpia de la avenida (r3 + r5): cada una tapa sitios distintos."""
from base import *
a, b = I['r3'], I['r5']
# lo que en r5 estorba y en r3 no, y al reves
A = b.copy()
def de3(*P, s=1.5): global A; A = pega(A, a, pol(*P, soft=s))
de3(caja(434, 252, 512, 334))                                                 # cubo de r5
m = pol([(296, 412), (300, 392), (335, 338), (360, 318), (400, 296), (440, 284), (440, 318), (400, 330), (372, 352), (345, 372), (318, 402)], soft=2)
A = pega(A, np.minimum(a, b), m)                                                # estela de r5
de3(caja(930, 336, 1000, 418)); A = pega(A, b, pol(caja(962, 90, 1004, 460), soft=1.5) * (1 - pol(caja(932, 338, 998, 416), soft=1.5)))
x = A.copy(); q = pol(caja(962, 336, 1000, 418), soft=1)                                                                     # orbe de r5 sobre el poste de r3: el trozo del poste sale del edificio vecino
A = clona(A, 960, 338, 1002, 418, 1010 - 48 - 42, 338, soft=2, src=b) if False else A
if __name__ == '__main__': ver(A, '../sal/ave.png', .65)
np.save('ave0.npy', A)
