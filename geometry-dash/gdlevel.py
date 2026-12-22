"""Librería mínima para armar niveles de Geometry Dash 2.2 y guardarlos como .gmd (para GDShare).

El formato sigue lo que escribe el propio juego (revisado contra niveles oficiales y contra el
.gmd de referencia del usuario, que sí importa bien con GDShare):

- El .gmd es un plist XML con k4 = datos del nivel, k2 = nombre, k3 = descripción en base64, etc.
- k4 es el "level string" comprimido con gzip y codificado en base64 URL-safe (con '=').
- El level string es "<cabecera>;<objeto>;<objeto>;...;" y cada objeto es "llave,valor,llave,valor".
"""
from __future__ import annotations

import base64
import gzip
import re
from dataclasses import dataclass, field

# --- Llaves de propiedades (las mismas que usa el juego) -------------------------------------
ID, X, Y = 1, 2, 3
FLIP_X, FLIP_Y, ROTATION = 4, 5, 6
RED, GREEN, BLUE, DURATION = 7, 8, 9, 10
BLENDING = 17
COLOR, COLOR2, TARGET_COLOR = 21, 22, 23
Z_LAYER, Z_ORDER = 24, 25
MOVE_X, MOVE_Y, EASING = 28, 29, 30
TEXT = 31
OPACITY = 35
IS_TRIGGER = 36
FADE_IN, HOLD, FADE_OUT, PULSE_HSV, HSV_STR, COPY_COLOR = 45, 46, 47, 48, 49, 50
TARGET, TARGET_TYPE = 51, 52
ACTIVATE_GROUP = 56
GROUPS = 57
LOCK_PLAYER_X, LOCK_PLAYER_Y = 58, 59
SPAWN_TRIGGERED, SPAWN_DELAY = 62, 63
DEGREES, TIMES_360, LOCK_OBJ_ROT, CENTER = 68, 69, 70, 71
STRENGTH, INTERVAL, EASING_RATE, EXCLUSIVE, MULTI_TRIGGER = 75, 84, 85, 86, 87
SCALE_X, SCALE_Y = 128, 129
DONT_FADE, DONT_ENTER = 64, 67
MOVE_MOD_X, MOVE_MOD_Y = 143, 144   # multiplicador del "lock to player" del move trigger (2.2)
ZOOM = 371
# OJO: la llave 155 es "color_1_index" (2.2). La versión 1 la ponía en todos los objetos
# (copiada de un nivel de ejemplo) y eso hacía que el juego pintara la deco grande con un solo
# color plano y sin transparencia. Los niveles reales no la traen; aquí nunca se escribe.
FORBIDDEN_KEYS = {155, 156}
# Opciones de colisión (2.2): Passable = el jugador atraviesa el objeto; No Touch = un pico no mata.
PASSABLE, NO_TOUCH = 134, 121
# Objetos que usamos y que chocan con el jugador: cuadro 1 y las líneas 467/468/1202 son SÓLIDOS
# en el juego (aunque parezcan deco); el 8 es un pico.
COLLIDING_IDS = {1, 467, 468, 1202, 8}

# --- Capas Z ---------------------------------------------------------------------------------
B5, B4, B3, B2, B1, T1, T2, T3, T4 = -5, -3, -1, 1, 3, 5, 7, 9, 11

# --- Easing ----------------------------------------------------------------------------------
EASE_NONE = 0
EASE_IN_OUT, EASE_IN, EASE_OUT = 1, 2, 3
ELASTIC_IN_OUT, ELASTIC_IN, ELASTIC_OUT = 4, 5, 6
BOUNCE_IN_OUT, BOUNCE_IN, BOUNCE_OUT = 7, 8, 9
EXPO_IN_OUT, EXPO_IN, EXPO_OUT = 10, 11, 12
SINE_IN_OUT, SINE_IN, SINE_OUT = 13, 14, 15
BACK_IN_OUT, BACK_IN, BACK_OUT = 16, 17, 18

# --- IDs de objetos --------------------------------------------------------------------------
O_BLOCK = 1            # bloque básico (sólido), contorno coloreable
O_SPIKE = 8            # pico (peligro)
O_SQUARE = 211         # cuadro liso de decoración (sin colisión), coloreable
O_TEXT = 914
O_COG_A, O_COG_B, O_COG_C = 85, 86, 87   # engranes de decoración que giran solos
O_ROT_SQUARE = 1525    # cuadro de decoración que gira solo
O_YELLOW_PAD, O_PINK_PAD, O_BLUE_PAD = 35, 140, 67
O_YELLOW_ORB, O_PINK_ORB, O_BLUE_ORB = 36, 141, 84
O_PORTAL_CUBE, O_PORTAL_SHIP, O_PORTAL_BALL = 12, 13, 47
O_PORTAL_UFO, O_PORTAL_WAVE = 111, 660
O_GRAVITY_NORMAL, O_GRAVITY_FLIP = 10, 11
# triggers
T_COLOR, T_MOVE, T_PULSE, T_ALPHA, T_TOGGLE = 899, 901, 1006, 1007, 1049
T_SPAWN, T_ROTATE, T_FOLLOW, T_SHAKE, T_STOP = 1268, 1346, 1347, 1520, 1616
T_ZOOM, T_CAM_ROTATE = 1913, 2015

TRIGGER_IDS = {T_COLOR, T_MOVE, T_PULSE, T_ALPHA, T_TOGGLE, T_SPAWN, T_ROTATE, T_FOLLOW,
               T_SHAKE, T_STOP, T_ZOOM, T_CAM_ROTATE}

# Canales de color especiales del juego
BG, GROUND, LINE, OBJ, GROUND2 = 1000, 1001, 1002, 1004, 1009

MAX_GROUP = 9999


def fmt(value) -> str:
    """Convierte un valor al texto que espera el juego (sin notación científica)."""
    if isinstance(value, bool):
        return "1" if value else "0"
    if isinstance(value, int):
        return str(value)
    if isinstance(value, float):
        if abs(value - round(value)) < 1e-9:
            return str(int(round(value)))
        text = f"{value:.4f}".rstrip("0").rstrip(".")
        return "0" if text in ("-0", "") else text
    if isinstance(value, (list, tuple)):
        return ".".join(str(int(v)) for v in value)
    if isinstance(value, str):
        if "," in value or ";" in value:
            raise ValueError(f"valor con separador prohibido: {value!r}")
        return value
    raise TypeError(f"tipo no soportado: {type(value)}")


def b64_text(text: str) -> str:
    """Base64 para textos del juego (los niveles oficiales lo guardan con '=' al final).
    Exigimos que no salgan '+' ni '/' para no depender de qué variante de base64 use el juego."""
    enc = base64.b64encode(text.encode("utf-8")).decode("ascii")
    if any(c in enc for c in "+/"):
        raise ValueError(f"el texto {text!r} da base64 con caracteres ambiguos: {enc}")
    return enc


@dataclass
class Channel:
    r: int
    g: int
    b: int
    opacity: float = 1.0
    blending: bool = False
    copy: int = 0          # canal del que copia el color (0 = no copia)
    hsv: str | None = None  # ajuste HSV de la copia: "tono a sat a valor a sumaSat a sumaValor"

    def to_string(self, channel_id: int) -> str:
        """Mismo orden y llaves que escribe el juego (comparado con niveles reales guardados en 2.2):
        1_r_2_g_3_b_11_255_12_255_13_255_4_-1_6_id[_5_1]_7_opacidad_15_1[_9_copia[_10_hsv]]_18_0_8_1"""
        parts = [1, self.r, 2, self.g, 3, self.b, 11, 255, 12, 255, 13, 255, 4, -1, 6, channel_id]
        if self.blending:
            parts += [5, 1]
        parts += [7, round(float(self.opacity), 2), 15, 1]
        if self.copy:
            parts += [9, self.copy]
            if self.hsv:
                parts += [10, self.hsv]
        parts += [18, 0, 8, 1]
        return "_".join(fmt(p) for p in parts)


@dataclass
class Level:
    name: str
    description: str
    official_song: int
    objects: list = field(default_factory=list)
    channels: dict = field(default_factory=dict)
    next_group: int = 1
    custom_song: int = 0           # ID de Newgrounds; si se pone, reemplaza a la canción oficial

    # --- grupos y colores ---------------------------------------------------------------
    def new_group(self) -> int:
        group = self.next_group
        self.next_group += 1
        if group > MAX_GROUP:
            raise RuntimeError("se acabaron los grupos")
        return group

    def set_channel(self, channel_id: int, rgb, opacity: float = 1.0, blending: bool = False,
                    copy: int = 0, hsv: str | None = None):
        """copy/hsv: el canal sigue al canal 'copy' (con ese ajuste HSV) aunque éste cambie."""
        r, g, b = rgb
        if hsv is not None and not re.fullmatch(r"-?[\d.]+a[\d.]+a[\d.]+a[01]a[01]", hsv):
            raise ValueError(f"HSV mal escrito: {hsv!r}")
        self.channels[channel_id] = Channel(int(r), int(g), int(b), float(opacity), blending,
                                            int(copy), hsv)

    # --- objetos ------------------------------------------------------------------------
    def add(self, obj_id: int, x: float, y: float, **props) -> dict:
        obj = {ID: obj_id, X: float(x), Y: float(y)}
        for key, value in props.items():
            obj[int(key.lstrip("k"))] = value
        self.objects.append(obj)
        return obj

    def add_obj(self, obj: dict) -> dict:
        self.objects.append(obj)
        return obj

    # --- serialización ------------------------------------------------------------------
    @staticmethod
    def object_string(obj: dict) -> str:
        bad = FORBIDDEN_KEYS.intersection(obj)
        if bad:
            raise ValueError(f"llave prohibida {bad} en objeto {obj.get(ID)}")
        keys = [ID, X, Y] + sorted(k for k in obj if k not in (ID, X, Y))
        parts = []
        for key in keys:
            value = obj[key]
            if value is None:
                continue
            parts.append(f"{key},{fmt(value)}")
        return ",".join(parts)

    # ajustes del nivel (mismo orden que los niveles reales); se pueden cambiar antes de guardar
    coins: int = 0              # cuántas monedas tiene (0: no se escribe)
    bg_texture: int = 0
    ground_texture: int = 0
    ground_line: int = 0
    font: int = 0

    def header(self) -> str:
        colors = "|".join(ch.to_string(cid) for cid, ch in sorted(self.channels.items())) + "|"
        settings = ["kA13", 0, "kA15", 0, "kA16", 0, "kA14", "", "kA6", self.bg_texture,
                    "kA7", self.ground_texture, "kA17", self.ground_line, "kA18", self.font,
                    "kS39", 0, "kA2", 0, "kA3", 0, "kA8", 0, "kA4", 0, "kA9", 0, "kA10", 0,
                    "kA11", 0, "kA22", 0]
        return "kS38," + colors + "," + ",".join(str(s) for s in settings)

    def level_string(self) -> str:
        return self.header() + ";" + ";".join(self.object_string(o) for o in self.objects) + ";"

    def to_gmd(self) -> str:
        raw = self.level_string().encode("utf-8")
        data = base64.urlsafe_b64encode(gzip.compress(raw, compresslevel=9, mtime=0)).decode("ascii")
        desc = base64.urlsafe_b64encode(self.description.encode("utf-8")).decode("ascii")
        if not re.fullmatch(r"[A-Za-z0-9 !\-]+", self.name):
            raise ValueError("el nombre solo debe tener letras, números y espacios")
        song = (f"<k>k45</k><i>{self.custom_song}</i>" if self.custom_song
                else f"<k>k8</k><i>{self.official_song}</i>")
        return ('<?xml version="1.0"?><plist version="1.0" gjver="2.0"><dict>'
                f"<k>k4</k><s>{data}</s><k>k2</k><s>{self.name}</s><k>k3</k><s>{desc}</s>"
                "<k>k16</k><i>1</i><k>k21</k><i>2</i><k>k50</k><i>40</i><k>kCEK</k><i>4</i>"
                + (f"<k>k64</k><i>{self.coins}</i>" if self.coins else "") +
                f"{song}</dict></plist>")


# --- Lectura (para verificar lo que generamos) -------------------------------------------
def decode_gmd(text: str) -> dict:
    """Lee un .gmd y devuelve {'name', 'song', 'header', 'objects': [dict llave->texto]}."""
    keys = dict(re.findall(r"<k>([^<]+)</k><[si]>([^<]*)</[si]>", text))
    data = keys["k4"]
    raw = gzip.decompress(base64.urlsafe_b64decode(data + "=" * (-len(data) % 4))).decode("utf-8")
    head, *rest = raw.split(";")
    objects = []
    for chunk in rest:
        if not chunk:
            continue
        parts = chunk.split(",")
        if len(parts) % 2:
            raise ValueError(f"objeto con número impar de campos: {chunk[:80]}")
        objects.append({parts[i]: parts[i + 1] for i in range(0, len(parts), 2)})
    return {"name": keys.get("k2"), "song": keys.get("k8"), "keys": keys, "header": head,
            "objects": objects, "raw": raw}
