"""Mapa de "Close to Me" (126 BPM) para ABISMO, con cambios de velocidad.

El beat k suena en T(k) segundos. Como el nivel cambia de velocidad, la x de cada beat se calcula
por tramos: X(k). K(x) es la inversa.
"""
from __future__ import annotations

import bisect

T0, SPB = 0.280, 60.0 / 126.0
# unidades por segundo de cada portal de velocidad del juego
VEL = {0.5: 251.16, 1: 311.58, 2: 387.42, 3: 468.0}
# (beat desde el que rige, velocidad)
SPEEDS = [(-10, 1), (32, 2), (64, 1), (144, 2), (160, 1), (176, 2), (192, 0.5), (224, 2), (272, 3), (288, 1)]
END_K = 318.6

_ks = [k for k, _ in SPEEDS]
_xs = [VEL[1] * (T0 + SPB * _ks[0])]
for (_ka, _v), (_kb, _) in zip(SPEEDS, SPEEDS[1:]):
    _xs.append(_xs[-1] + VEL[_v] * SPB * (_kb - _ka))


def T(k):
    return T0 + SPB * k


def speed_at(k):
    return SPEEDS[max(0, bisect.bisect_right(_ks, k + 1e-9) - 1)][1]


def X(k):
    i = max(0, bisect.bisect_right(_ks, k) - 1)
    return _xs[i] + VEL[SPEEDS[i][1]] * SPB * (k - _ks[i])


def K(x):
    i = max(0, bisect.bisect_right(_xs, x) - 1)
    return _ks[i] + (x - _xs[i]) / (VEL[SPEEDS[i][1]] * SPB)


def sec(beats):
    return beats * SPB
