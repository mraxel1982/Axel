"""Mapa musical de "Close to Me" (my!lane), la canción con la que se juega el remaster.

Se sacó analizando el MP3 que mandó el usuario (librosa: tempo, energía por bandas y golpes en
cada dieciseisavo). El archivo de audio no se guarda en el repo; aquí solo quedan los datos.

- 126 BPM constantes. El beat k suena en t = 0.280 + k * 60/126 segundos.
- A velocidad 1x (311.58 unidades/s) el beat k queda en x = 311.58 * t.
- Frases de 32 beats (15.24 s). La canción dura 152.4 s (beats 0..319).
"""
from __future__ import annotations

T0 = 0.280                 # primer beat (s)
SPB = 60.0 / 126.0         # segundos por beat
SPEED = 311.58             # unidades por segundo a 1x
BX0 = SPEED * T0           # x del beat 0
BEAT = SPEED * SPB         # unidades por beat (148.37)
SONG_END = 152.39          # s
LAST_BEAT = 319


def X(k: float) -> float:
    """x del beat k (acepta fracciones: 0.75 = el cuarto dieciseisavo)."""
    return BX0 + BEAT * k


def T(k: float) -> float:
    """segundo en el que suena el beat k."""
    return T0 + SPB * k


def K(x: float) -> float:
    """beat (con fracción) que suena cuando el jugador pasa por x."""
    return (x - BX0) / BEAT


# Escenas (beat inicial, beat final, nombre). Cada una es una frase de la canción.
SCENES = [
    (0, 32, "neon_city_intro"),
    (32, 64, "neon_city"),
    (64, 96, "moon_district"),
    (96, 128, "entertainment"),
    (128, 160, "industrial"),
    (160, 192, "warning"),
    (192, 224, "orbital_core"),
    (224, 256, "dimensional"),
    (256, 288, "hyperdrive"),
    (288, 320, "finale"),
]

# Momentos de la canción (beats). Medidos en el análisis:
EVENTS = {
    "intro_build": (0, 27),       # sube poco a poco, sin bajo fuerte
    "breath": (28, 30),           # se va el bajo: respiro antes del drop
    "pickup1": 31,                # golpe de entrada (15.04 s)
    "drop1": 32,                  # DROP 1 (15.52 s): patrón #+#+ / #..# en cada par de beats
    "dip1": (78, 79),             # bajón corto (37.4 s)
    "mid": (128, 155),            # menos agudos, primer beat de cada par más cargado (###.)
    "transition": (155, 159),     # se apaga el bajo y luego los agudos (74-76 s)
    "groove2": (160, 191),        # ritmo sincopado (.++. / +.#. / .+.. / #..#)
    "melodic": (192, 219),        # sin golpes marcados: bajo largo y melodía
    "silence": (220, 222),        # casi silencio total (105.0-106.5 s)
    "pickup2": 223,               # golpes de entrada (106.47 s)
    "drop2": 224,                 # DROP 2 / clímax (106.95 s)
    "fill": (256, 263),           # relleno más suave antes de la última subida
    "climax": (264, 287),
    "outro": (288, 311),          # se va apagando (medio tiempo)
    "tail": (312, 319),           # casi nada; la canción termina en 152.4 s
}


def drop_accents(k0: int, k1: int):
    """Golpes fuertes del patrón de los drops: cada beat y el cuarto dieciseisavo de los impares."""
    out = []
    for k in range(k0, k1):
        out.append(float(k))
        if k % 2 == 1:
            out.append(k + 0.75)
    return out
