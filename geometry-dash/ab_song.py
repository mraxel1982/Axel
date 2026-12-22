"""Mapa de la canción para ABISMO, con cambios de velocidad. Hay dos versiones del nivel:

  close  "Close to Me" (126 BPM)                          -> ABISMO.gmd
  orbit  "Animation Warrior Theme", ID 80273 (190 BPM)    -> ABISMO_ORBIT_V2.gmd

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
VEL = {0.5: 251.16, 1: 311.58, 2: 387.42, 3: 468.0, 4: 576.0}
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
    SPEEDS = [(-10, 1), (14, 2), (33.5, 3), (96, 2), (128, 3), (160, 2), (192, 3), (224, 2), (242, 3), (258, 2), (274, 3), (290, 2),
              (314.5, 0.5), (320, 3), (376, 4), (398, 3), (414, 2)]
    END_K, LAST_K = 429.8, 429.2
    SCENES = [(-10, -19.3), (0, -4.2), (7, 6.0), (28, 27.0), (32, 33.5), (48, 64), (64, 96), (80, 128), (96, 160), (112, 192), (128, 224),
              (144, 242), (160, 258), (176, 274), (192, 290), (219, 312.5), (224, 320), (240, 336), (256, 352), (272, 376), (288, 398),
              (318, 429.2), (330, 441.7)]
else:
    raise SystemExit(f"ABISMO_SONG={SONG!r}: solo 'close' u 'orbit'")

# Qué tan fuerte pega la canción 80273 en cada corchea (0-8), desde el beat -2; medido del audio.
ACC0 = -2.0
ACC = {
    'golpe': (
        '86834612502501505120370260360150703137045045035050304705804503504011120624042308343644083510301100000105252544084456660836122100'
        '00010004040614083436451835012000000000052405240825464608363332120200420370433030803053056043406032006305805340217040620570533050'
        '21006306705423408030620480632250100064078063233170306305806412601001000614142408352645182500201100010004251564082436640844313000'
        '00010206150523083536560846113120000000051515440824365408565353331200300040307430840274107040740233107200605081217510720080307000'
        '54207540403086348400622051306300440073018040742264007502502050001001210534153408253646083500400000000005140544083445440833313000'
        '00000205150523084536561846113110000000051305540834365508353242210200530480442040803043047044207032005303805410318040630360431150'
        '210064068043233080204304706412503010340650460630800234054044155360210830820100222210223545822000'
    ),
    'melodia': (
        '85548436215003105410440410310200414174061052042050506417505304305003051607060706180706270801010110060615080707040508060607051311'
        '00060614070706070708082717010110000604080708170607170527173623320100110110220320613024062065028375015508216403106420320500410182'
        '31314508405404407000350340630670303166176184064070102504304404603006061607060806070707260802012020060514080737170718061606220300'
        '00060716070706071708071618020110100405160707270707180627083313100100000000100140300826401236030272424200001043708550304024023050'
        '81400020213120817100123020200305058070000011305013103411301020000011031507070708070707250803121010040505060827060708070606230200'
        '00050705080706071607173718030100100506050707270708181726071413101100110220310510613022072162048273104404006601108220351300320220'
        '413044178135063070104604304605303080751652570560815066066156365182000700800001012173443438700000'
    ),
    'graves': (
        '42443353048063047116300304226187050000320740140311007007034083631241011605130708071016050521080706300607062207080610260706101606'
        '05200606063107080600250605110807062005070531070806201516061015161010200731800326004000250150511600642104208010272070003601583113'
        '02364002005010373080100700832213001120141050201700402007218002241050001604230807051025070611070707200507053108070720260605101516'
        '14200607052208070610251706111708073205070523070708102606061016170332105400600755003033852060134100602512511007880402017050301332'
        '04100383100000350311028373350740003020380243001814330734012014302300010704340708071024060511080707210608063206080610161707101716'
        '14200607072206070710250605111808072005050521070807101607061015070020000506612666056000320480330720532004136241750480205207382503'
        '042360070362835303804113055317250201001401708120631310022500078607420664570210002050802341180203'
    ),
    'bateria': (
        '85822511401500404030170170260050604027027026025040201702600501302030300651316007604281287140702300003004515160067071810871305001'
        '00003005403251076072812861317012000030056041610851738407734240030200610380325031804062037022503111006203804250217040720480325030'
        '10006204704251227030710480425030000063058042512370307205805340310100200540416007614381286030601400003005604170076042810781416002'
        '00003005412270077162821871416012000030055041600650518106835271240200300050308320740173007140730003106100705080116500620070307000'
        '34208320403075227300720061307200240062008030741153007401402061000100300551326008516372187020701300004006503160067051710881417002'
        '00003006413360078162822771316013000030066041700770528207814160230200520380333031804053037033304021106202803330217040630280222040'
        '210052048032411180205203704230301101152551160710500622222022133340420860840410322210123543823000'
    ),
}


def acc(k, kind="golpe"):
    """Fuerza (0-8) del golpe de la canción en el beat k."""
    i = round((k - ACC0) * 2)
    return int(ACC[kind][i]) if 0 <= i < len(ACC[kind]) else 0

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
