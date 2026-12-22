"""Mapa de la canción para ABISMO, con cambios de velocidad. Hay dos versiones del nivel:

  close  "Close to Me" (126 BPM)                          -> ABISMO.gmd
  orbit  "Animation Warrior Theme", ID 80273 (190 BPM)    -> ABISMO_ORBIT.gmd

Se elige con la variable de entorno ABISMO_SONG (o con `python3 abismo.py orbit`).

El beat k suena en T(k) segundos. Como el nivel cambia de velocidad, la x de cada beat se calcula
por tramos: X(k). K(x) es la inversa. Las escenas (ab_scenes) están escritas en "beats de escena",
que son los de la primera canción; M(k) los lleva al beat de la canción elegida.
"""
from __future__ import annotations

import bisect
import math
import os

SONG = os.environ.get("ABISMO_SONG", "close")
# unidades por segundo de cada portal de velocidad del juego
VEL = {0.5: 251.16, 1: 311.58, 2: 387.42, 3: 468.0}
SCENE_SPB = 60.0 / 126.0            # segundos que dura un beat de escena

# speeds: (beat desde el que rige, velocidad); scenes: (beat de escena, beat de la canción)
if SONG == "close":
    T0, SPB = 0.280, SCENE_SPB
    SPEEDS = [(-10, 1), (32, 2), (64, 1), (144, 2), (160, 1), (176, 2), (192, 0.5), (224, 2), (272, 3), (288, 1)]
    END_K, LAST_K = 318.6, 318.0
    SCENES = [(0, 0), (1, 1)]
elif SONG == "orbit":
    # Compases de 4 beats que empiezan en -2, 2, 6...  Partes de la canción (16 compases = 64 beats):
    #   -2 A (riff) | 30 B | 94 A | 158 B | 222 C (graves) | 286 B | 350 A | 398 lo más brillante | 414 cierre
    # En A y C el golpe fuerte cae en los beats pares. En B todo va a contratiempo (33.5, 34.5...):
    # nueve notas seguidas y un descanso de seis beats.
    T0, SPB = 1.6026, 60.0 / 190.0
    SPEEDS = [(-10, 1), (33.5, 2), (96, 1), (242, 2), (258, 1), (274, 2), (290, 0.5), (320, 2), (376, 3), (398, 1)]
    END_K, LAST_K = 429.8, 429.2
    SCENES = [(-10, -19.3), (0, -4.2), (7, 6.0), (28, 27.0), (32, 33.5), (48, 64), (64, 96), (80, 128), (96, 160), (112, 192), (128, 224),
              (144, 242), (160, 258), (176, 274), (192, 290), (219, 312.5), (224, 320), (240, 336), (256, 352), (272, 376), (288, 398),
              (318, 429.2), (330, 441.7)]
else:
    raise SystemExit(f"ABISMO_SONG={SONG!r}: solo 'close' u 'orbit'")

U = SCENE_SPB / SPB                 # beats de la canción que dura (en tiempo real) un beat de escena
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


def _lerp(k, src, dst):
    i = min(len(SCENES) - 2, max(0, bisect.bisect_right([p[src] for p in SCENES], k) - 1))
    p, q = SCENES[i], SCENES[i + 1]
    return p[dst] + (k - p[src]) * (q[dst] - p[dst]) / (q[src] - p[src])


def scene_of(k):
    """Beat de la canción -> beat de escena."""
    return k if SONG == "close" else _lerp(k, 1, 0)


class Hit(float):
    """Un beat de escena clavado a un golpe exacto de la canción. Sumarle beats de escena avanza en tiempo real."""

    def __new__(cls, song):
        h = super().__new__(cls, scene_of(song))
        h.song = song
        return h

    def __add__(self, o):
        return Hit(self.song + o * U)
    __radd__ = __add__

    def __sub__(self, o):
        return Hit(self.song - o * U)


def at(close, orbit):
    """Un momento que se elige a oído en cada canción: beat de escena en la primera, beat de la canción en la segunda."""
    return close if SONG == "close" else Hit(orbit)


ANCHORS = {a for a, _ in SCENES}


def _snap(q):
    """Beat de escena entero o medio -> el golpe más cercano: en B van a contratiempo, en lo demás a tiempo."""
    k = _lerp(q, 0, 1)
    if q in ANCHORS:
        return k
    off = .5 if 30 <= k < 94 or 158 <= k < 222 or 286 <= k < 350 else 0.0
    return round(k - off) + off


def M(k):
    """Beat de escena -> beat de la canción."""
    if SONG == "close":
        return k
    if isinstance(k, Hit):
        return k.song
    q = math.floor(k * 2 + 1e-9) / 2
    return _snap(q) + (k - q) * U
