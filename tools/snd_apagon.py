"""Sonidos del Apagón (los usa gen_sounds.py): todo sintetizado aquí, nada grabado.

La voz y los susurros salen de espeak-ng (síntesis de voz libre, en español) y se procesan hasta que no
suenan a robot: más lentos y graves, con una octava abajo, modulación en anillo, saturación, eco y una
copia al revés debajo. Los tiempos van sincronizados con `INTRO` de `src/core/blackout.ts`:
- corte: huecos a 0 / 0.35 / 0.7 s (los parpadeos) y el clac a 1.3 s (el negro);
- voz: la segunda frase empieza a los 2.4 s exactos;
- risa: un «ja» en cada `laughBeats` (ticks / 20);
- alarma: 11 gritos de 0.55 s (6.05 s = ALARM_EVERY), cada uno con su pico a los 0.42 s.
Los bucles (dron, zumbido, rugido) duran medio segundo más que lo que tardan en repetirse: así las
entradas y salidas suaves se enciman y no hay hueco.
"""
from __future__ import annotations

import shutil
import subprocess
import tempfile
import wave
from pathlib import Path

import numpy as np

from gen_sounds import SR, brown, droplets, env_exp, fade_out, filt, loop_edges, normalize, reverb, sweep_band, swells, t_axis

# Ticks → segundos de la línea de tiempo (iguales que INTRO en src/core/blackout.ts).
FLICKERS = (0.0, 0.35, 0.7)
CLACK = 1.3
VOICE_PART2 = 2.4
LAUGH_BEATS = tuple(b / 20 for b in (0, 6, 12, 17, 22, 26, 30, 34))
LAUGH_STRONG = (0, 2, 4, 7)  # los «ja» con destello rojo (laughFlashes 0, 12, 22, 34)
YELP = 0.55
YELP_PEAK = 0.42
YELPS = 11

# Evento → (categoría, distancia mínima, distancia máxima o None, archivos, 3D). Como en gen_sounds.py:
# los 3D llevan la distancia mínima en 100 y el script controla el volumen y la dirección.
DEFINITIONS: dict[str, tuple[str, float, float | None, list[str], bool]] = {
    "desastres.apagon.corte": ("weather", 100.0, None, ["apagon_corte"], False),
    "desastres.apagon.voz": ("hostile", 100.0, None, ["apagon_voz"], False),
    "desastres.apagon.risa": ("hostile", 100.0, None, ["apagon_risa"], False),
    "desastres.apagon.alarma": ("weather", 100.0, None, ["apagon_alarma"], False),
    "desastres.apagon.dron": ("weather", 100.0, None, ["apagon_dron"], False),
    "desastres.apagon.zumbido": ("hostile", 100.0, None, ["apagon_zumbido"], True),
    "desastres.apagon.rugido": ("hostile", 100.0, None, ["apagon_rugido"], True),
    "desastres.apagon.grito": ("hostile", 100.0, None, ["apagon_grito"], False),
    "desastres.apagon.latido": ("player", 100.0, None, ["apagon_latido"], False),
    "desastres.apagon.susurro": ("hostile", 100.0, None, [f"apagon_susurro{i}" for i in range(1, 5)], True),
    "desastres.apagon.estatica": ("hostile", 100.0, None, ["apagon_estatica"], True),
    "desastres.apagon.desvanece": ("hostile", 100.0, None, ["apagon_desvanece"], True),
    "desastres.apagon.vuelve": ("weather", 100.0, None, ["apagon_vuelve"], False),
}

WHISPERS = ("te veo", "aquí estoy", "no corras", "ya casi")


# ----------------------------------------------------------------------------- voz (espeak-ng)


def require_espeak() -> str:
    exe = shutil.which("espeak-ng")
    if exe is None:
        raise SystemExit(
            "Falta espeak-ng (la voz y los susurros del Apagón salen de ahí).\n"
            "Instálalo con: apt-get install -y espeak-ng"
        )
    return exe


def espeak(text: str, variant: str, speed: int, pitch: int) -> np.ndarray:
    """Frase hablada por espeak-ng (español latino), a SR y sin el silencio de las orillas."""
    exe = require_espeak()
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "voz.wav"
        subprocess.run(
            [exe, "-v", f"es-419+{variant}", "-s", str(speed), "-p", str(pitch), "-w", str(path), text],
            check=True, capture_output=True,
        )
        with wave.open(str(path), "rb") as w:
            rate = w.getframerate()
            raw = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(float) / 32768
    x = np.interp(np.arange(int(len(raw) * SR / rate)) * rate / SR, np.arange(len(raw)), raw)
    loud = np.flatnonzero(np.abs(x) > 0.02 * (np.max(np.abs(x)) or 1))
    if len(loud) == 0:
        return x
    return x[max(0, loud[0] - 200) : loud[-1] + 400]


def varispeed(x: np.ndarray, rate) -> np.ndarray:
    """Como cinta a otra velocidad: rate < 1 = más lento y más grave. `rate` puede cambiar en el tiempo."""
    if np.isscalar(rate):
        pos = np.arange(0, len(x) - 1, float(rate))
    else:
        pos = np.cumsum(rate)
        pos = pos[pos < len(x) - 1]
    return np.interp(pos, np.arange(len(x)), x)


def octave_down(x: np.ndarray) -> np.ndarray:
    """Una octava abajo (como un pedal octavador): cambia de signo cada dos cruces de la fundamental."""
    fund = filt(x, low=260, high=60, order=2)
    up = np.flatnonzero((fund[:-1] <= 0) & (fund[1:] > 0))
    square = np.ones(len(x))
    sign = 1.0
    last = 0
    for i in up:
        square[last:i] = sign
        sign = -sign
        last = i
    square[last:] = sign
    env = np.sqrt(filt(x * x, low=25, order=1).clip(0))
    return filt(square * env, low=320, order=2)


def demon(x: np.ndarray, rng: np.random.Generator, slow: float = 0.8, ring_hz: float = 34.0) -> np.ndarray:
    """Más lento y grave, con una octava abajo, anillo y saturación (mono, sin eco)."""
    y = varispeed(x, slow)
    y = y / (np.max(np.abs(y)) or 1)
    t = np.arange(len(y)) / SR
    ringed = y * np.sin(2 * np.pi * ring_hz * t + rng.random() * 6.28)
    sub = octave_down(y)
    sub /= np.max(np.abs(sub)) or 1
    mix = y * 0.75 + ringed * 0.4 + sub * 0.55
    mix = filt(mix, high=45, order=2)
    return np.tanh(mix * 2.4)


def haunted(dry: np.ndarray, length: float, seed: int, wet: float = 0.4, backwards: float = 0.2) -> np.ndarray:
    """Estéreo con eco largo y una copia al revés debajo (el eco "que llega antes")."""
    rng = np.random.default_rng(seed)
    n = int(length * SR)
    dry = np.pad(dry, (0, max(0, n - len(dry))))[:n]
    out = []
    for ch in range(2):
        tail = reverb(dry, 1.8, rng)
        rev = filt(tail[::-1], low=1600, high=90)
        rev /= np.max(np.abs(rev)) or 1
        shift = int(SR * (0.0 if ch == 0 else 0.011))
        out.append(np.roll(dry, shift) * (1 - wet * 0.5) + tail * wet + rev * backwards)
    peak = max(np.max(np.abs(c)) for c in out) or 1
    return np.stack([fade_out(c / peak * 0.95, 0.35) for c in out])


def place(buf: np.ndarray, x: np.ndarray, at: float, gain: float = 1.0) -> None:
    i = int(round(at * SR))
    m = min(len(x), len(buf) - i)
    if m > 0:
        buf[i : i + m] += x[:m] * gain


def voice() -> np.ndarray:
    """«La tormenta se fue...» y, a los 2.4 s exactos, «...pero yo no.» (4.2 s, estéreo)."""
    rng = np.random.default_rng(1101)
    part1 = demon(espeak("La tormenta se fue...", "croak", 150, 8), rng, 0.8)
    part2 = demon(espeak("pero yo no.", "croak", 115, 4), rng, 0.74)
    buf = np.zeros(int(4.2 * SR))
    place(buf, part1, 0.05)
    place(buf, part2, VOICE_PART2, 1.1)
    return haunted(buf, 4.2, 1102, wet=0.3, backwards=0.12)


def laugh() -> np.ndarray:
    """Risa: un «ja» en cada golpe de LAUGH_BEATS, los fuertes más fuerte, y el último que se arrastra (3.2 s)."""
    rng = np.random.default_rng(1111)
    buf = np.zeros(int(3.2 * SR))
    pitches = (14, 10, 16, 9, 13, 8, 11, 2)
    for i, at in enumerate(LAUGH_BEATS):
        last = i == len(LAUGH_BEATS) - 1
        ja = espeak("já", "croak", 95 if last else 190, pitches[i])
        if last:
            # El último «jaaa» se alarga y baja de tono como cinta que se frena.
            rate = np.linspace(0.78, 0.5, int(len(ja) / 0.6))
            syl = demon(varispeed(ja, rate), rng, 1.0)
        else:
            syl = demon(ja, rng, 0.82)
        # El golpe de cada «ja» es su vocal, no la «j» que suena antes: la vocal cae justo en el tiempo.
        vowel = vowel_onset(syl)
        if not last:
            syl = syl[: vowel + int((LAUGH_BEATS[i + 1] - at) * SR * 1.1)]
            syl = fade_out(syl, min(0.05, len(syl) / SR / 3))
        start = int(round(at * SR)) - vowel
        if start < 0:
            syl = syl[-start:].copy()
            ramp = min(len(syl), int(0.01 * SR))
            syl[:ramp] *= np.linspace(0, 1, ramp)
            start = 0
        place(buf, syl, start / SR, 1.0 if i in LAUGH_STRONG else 0.62)
    return haunted(buf, 3.2, 1112, wet=0.3, backwards=0.12)


def vowel_onset(x: np.ndarray) -> int:
    """Muestra donde empieza la vocal: la subida de volumen más brusca (en 20 ms) que llega cerca del máximo."""
    step = int(0.005 * SR)
    env = np.array([np.sqrt(np.mean(x[i : i + step] ** 2)) for i in range(0, max(1, len(x) - step), step)])
    level = 20 * np.log10(np.maximum(env, 1e-6))
    best, at = -np.inf, 0
    for i in range(len(level) - 4):
        if level[i + 4] < level.max() - 12:
            continue
        rise = level[i + 4] - level[i]
        if rise > best:
            best, at = rise, i
    return (at + 2) * step


def whisper(text: str, seed: int) -> np.ndarray:
    """Susurro (mono, 3D): voz soplada, un poco más grave, con aire y eco corto."""
    rng = np.random.default_rng(seed)
    x = varispeed(espeak(text, "whisper", 125, 25), 0.88)
    x = x / (np.max(np.abs(x)) or 1)
    env = np.sqrt(filt(x * x, low=18, order=1).clip(0))
    breath = filt(rng.standard_normal(len(x)), low=6500, high=1200) * env * 0.6
    y = filt(x + breath, low=6000, high=220)
    y = np.pad(y, (int(0.05 * SR), int(0.7 * SR)))
    tail = reverb(y, 0.9, rng)
    out = y * 0.8 + tail * 0.3
    return normalize(fade_out(out, 0.3), 0.75)


# ----------------------------------------------------------------------------- electricidad


def mains_hum(t: np.ndarray, freq: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """Zumbido de la corriente: armónicos de la red, un poco saturado, con chisporroteo."""
    phase = 2 * np.pi * np.cumsum(freq) / SR
    tone = sum(np.sin(k * phase) / k ** 0.8 for k in range(1, 14))
    buzz = np.tanh(np.sin(2 * phase) * 3) * 0.35
    fizz = filt(rng.standard_normal(len(t)), low=9000, high=2500) * 0.12
    return tone * 0.5 + buzz + fizz


def zap(n: int, rng: np.random.Generator) -> np.ndarray:
    k = np.arange(n)
    return filt(rng.standard_normal(n), low=7000, high=900) * np.exp(-k / (n / 5))


def power_cut() -> np.ndarray:
    """Se va la luz (2.2 s, estéreo): zumbido con tres huecos (los parpadeos), se muere y ¡clac! a los 1.3 s."""
    rng = np.random.default_rng(1121)
    dur = 2.2
    t = t_axis(dur)
    n = len(t)
    sag = np.clip((t - 0.75) / (CLACK - 0.75), 0, 1) ** 1.5
    freq = 60 * (1 - 0.38 * sag) * (1 + 0.012 * np.sin(2 * np.pi * 7 * t))
    on = (t < CLACK).astype(float)
    for g in FLICKERS:
        on *= 1 - 0.92 * np.clip(np.minimum((t - g) / 0.005, (g + 0.11 - t) / 0.005), 0, 1)
    on = filt(on, low=400, order=1)
    out = []
    for ch in range(2):
        hum = mains_hum(t, freq * (1 + 0.003 * ch), rng) * on * (1 - 0.5 * sag)
        sparks = np.zeros(n)
        for g in FLICKERS:
            z = zap(int(0.03 * SR), rng)
            i = int(g * SR)
            sparks[i : i + len(z)] += z
        clack = np.zeros(n)
        i = int(CLACK * SR)
        for j, gain in ((0, 1.0), (int(0.008 * SR), 0.6)):
            c = zap(int(0.012 * SR), rng) * gain
            clack[i + j : i + j + len(c)] += c
        tt = np.maximum(t - CLACK, 0)
        thump = np.sin(2 * np.pi * np.cumsum(45 * np.exp(-tt * 3) + 25) / SR) * env_exp(tt, 0.003, 0.25) * (t >= CLACK)
        x = hum + sparks * 0.9 + clack * 1.3 + thump * 0.9
        tail = reverb(x * (t >= CLACK), 1.2, rng) * 0.25
        out.append(np.tanh((x + tail) * 1.2))
    peak = max(np.max(np.abs(c)) for c in out) or 1
    return np.stack([fade_out(c / peak * 0.9, 0.3) for c in out])


def power_back() -> np.ndarray:
    """Vuelve la luz (2.0 s, estéreo): ¡clac!, el zumbido arranca desde abajo, parpadea y se queda."""
    rng = np.random.default_rng(1161)
    dur = 2.0
    t = t_axis(dur)
    n = len(t)
    spin = np.clip((t - 0.05) / 0.85, 0, 1)
    freq = 22 + 38 * (1 - (1 - spin) ** 2)
    flick = np.ones(n)
    for a, b in ((0.0, 0.05), (0.22, 0.3), (0.38, 0.42)):
        flick *= 1 - 0.85 * ((t >= a) & (t < b))
    flick = filt(flick, low=300, order=1)
    amp = np.clip((t - 0.05) / 0.4, 0, 1) * np.clip((dur - t) / 0.9, 0, 1)
    out = []
    for ch in range(2):
        hum = mains_hum(t, freq * (1 + 0.004 * ch), rng) * flick * amp
        clack = np.zeros(n)
        c = zap(int(0.015 * SR), rng)
        clack[: len(c)] += c
        thump = np.sin(2 * np.pi * np.cumsum(55 * np.exp(-t * 4) + 30) / SR) * env_exp(t, 0.002, 0.2)
        lights = filt(np.sign(np.sin(2 * np.pi * 120 * t)), low=6000, high=1800) * flick * amp * 0.25
        x = hum * 0.8 + clack * 1.2 + thump * 0.8 + lights
        out.append(np.tanh(x * 1.2))
    peak = max(np.max(np.abs(c)) for c in out) or 1
    return np.stack([fade_out(c / peak * 0.85, 0.5) for c in out])


# ----------------------------------------------------------------------------- alarma y ambiente


def alarm() -> np.ndarray:
    """Sirena rápida (6.05 s, estéreo): 11 gritos de 0.55 s que suben hasta su pico a los 0.42 s y caen."""
    rng = np.random.default_rng(1131)
    dur = YELPS * YELP
    t = t_axis(dur)
    c = np.mod(t, YELP)
    rise = np.clip(c / YELP_PEAK, 0, 1)
    fall = np.clip((c - YELP_PEAK) / (YELP - YELP_PEAK), 0, 1)
    low, high = 620.0, 1550.0
    freq = np.where(c < YELP_PEAK, low + (high - low) * (1 - (1 - rise) ** 2), high - (high - low) * fall ** 0.8)
    amp = np.where(c < YELP_PEAK, 0.75 + 0.25 * rise, 1 - 0.25 * fall)
    out = []
    for ch in range(2):
        horns = 0
        for detune in (1.0, 1.013):
            phase = 2 * np.pi * np.cumsum(freq * detune) / SR + rng.random() * 6.28
            horns = horns + sum(np.sin(k * phase) / k for k in (1, 3, 5, 7, 9))
        x = filt(horns * amp, low=4500, high=350)
        x = np.tanh(x * 1.4)
        shift = int(SR * (0.0 if ch == 0 else 0.007))
        x = np.roll(x, shift)
        echo = np.roll(x, int(0.23 * SR)) * 0.25
        tail = reverb(x, 1.0, rng) * 0.22
        out.append(x + echo + tail)
    peak = max(np.max(np.abs(c)) for c in out) or 1
    edge = int(0.006 * SR)
    ramp = np.linspace(0, 1, edge)
    res = []
    for ch in out:
        y = ch / peak * 0.85
        y[:edge] *= ramp
        y[-edge:] *= ramp[::-1]
        res.append(y)
    return np.stack(res)


def drone() -> np.ndarray:
    """Fondo del intro (8.5 s, estéreo): subgrave, notas que chocan, aire de túnel y rechinidos lejanos."""
    rng = np.random.default_rng(1141)
    dur = 8.5
    t = t_axis(dur)
    n = len(t)
    out = []
    for ch in range(2):
        sub = np.sin(2 * np.pi * 36 * t + 0.4 * np.sin(2 * np.pi * 0.13 * t)) * 0.55
        cluster = sum(np.sin(2 * np.pi * f * t + rng.random() * 6.28) for f in (73.4, 77.8, 110.0, 116.5)) * 0.11
        cluster *= 0.65 + 0.35 * np.sin(2 * np.pi * (0.07 + 0.02 * ch) * t)
        air = sweep_band(rng.standard_normal(n), 380 + 260 * swells(t, 3, rng, 0.5, 7.5), 0.25) * 0.2
        scrape = sweep_band(rng.standard_normal(n), 2600 + 900 * swells(t, 2, rng, 1.0, 6.5), 0.02)
        scrape *= swells(t, 2, rng, 1.5, 5.5) * 0.12
        out.append(np.tanh((sub + cluster + air + scrape) * 1.3))
    peak = max(np.max(np.abs(c)) for c in out) or 1
    return np.stack([loop_edges(c / peak * 0.8, 0.5) for c in out])


def heartbeat() -> np.ndarray:
    """Latido (0.6 s): «pum-pum» grave."""
    rng = np.random.default_rng(1151)
    t = t_axis(0.6)
    x = np.zeros(len(t))
    for at, f0, gain in ((0.0, 70.0, 1.0), (0.17, 84.0, 0.75)):
        tt = np.maximum(t - at, 0)
        f = f0 * 0.6 + f0 * 0.4 * np.exp(-tt * 12)
        thump = np.sin(2 * np.pi * np.cumsum(f) / SR) * env_exp(tt, 0.004, 0.07) * (t >= at)
        click = filt(rng.standard_normal(len(t)), low=500, high=60) * env_exp(tt, 0.001, 0.012) * (t >= at)
        x += (thump + click * 0.3) * gain
    return normalize(fade_out(np.tanh(x * 1.5), 0.1), 0.95)


# ----------------------------------------------------------------------------- la criatura


def hum() -> np.ndarray:
    """La normal (8.5 s, mono, 3D, bajito): zumbido grave que ronronea y un siseo cada 4 s."""
    rng = np.random.default_rng(1171)
    dur = 8.5
    t = t_axis(dur)
    n = len(t)
    base = np.sin(2 * np.pi * 55 * t) * 0.4 + np.sin(2 * np.pi * 110.7 * t) * 0.15
    base *= 0.8 + 0.2 * np.sin(2 * np.pi * 0.5 * t)
    growl = filt(brown(n, rng), low=300, high=60)
    growl = growl / (np.max(np.abs(growl)) or 1) * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * t)) * 0.35
    hiss = np.zeros(n)
    for at in (1.0, 5.0):
        tt = t - at
        shape = np.exp(-(tt**2) / (2 * 0.3**2))
        hiss += filt(rng.standard_normal(n), low=9000, high=2800) * shape
    x = base + growl + hiss * 0.45
    return normalize(loop_edges(np.tanh(x * 1.2), 0.5), 0.5)


def roar() -> np.ndarray:
    """La enojada (6.5 s, mono, 3D, fuertísimo): gruñido distorsionado sin parar con dos rugidos encima."""
    rng = np.random.default_rng(1181)
    dur = 6.5
    t = t_axis(dur)
    n = len(t)
    f0 = 52 + 10 * swells(t, 4, rng, 0.2, 6.0) + 2 * np.sin(2 * np.pi * 5.5 * t)
    phase = 2 * np.pi * np.cumsum(f0) / SR
    saw = sum(np.sin(k * phase) / k for k in range(1, 22))
    noise = filt(rng.standard_normal(n), low=2600, high=140)
    noise /= np.max(np.abs(noise)) or 1
    swell = np.zeros(n)
    center = np.full(n, 450.0)
    for at in (0.4, 3.4):
        tt = t - at
        e = np.clip(tt / 0.25, 0, 1) * np.exp(-np.maximum(tt - 0.25, 0) / 0.9) * (tt >= 0)
        swell = np.maximum(swell, e)
        center += e * (450 * np.exp(-((tt - 0.6) ** 2) / 0.3))
    throat = sweep_band(rng.standard_normal(n), center, 0.35)
    breathing = 0.8 + 0.2 * np.sin(2 * np.pi * 0.33 * t)
    bed = (saw * 0.45 + noise * 0.2) * breathing
    howl = throat * 1.4 * swell + saw * 0.4 * swell
    x = np.tanh((bed + howl) * 2.5)
    x = np.round(x * 24) / 24  # un poco "roto"
    return normalize(loop_edges(x, 0.5), 0.98)


def scream() -> np.ndarray:
    """El susto (1.6 s, fuertísimo): chillido áspero con golpe grave al principio."""
    rng = np.random.default_rng(1191)
    t = t_axis(1.6)
    n = len(t)
    pitch = 820 + 380 * np.exp(-t / 0.18) - 300 * np.clip((t - 1.0) / 0.6, 0, 1) ** 2
    pitch *= 1 + 0.035 * np.sin(2 * np.pi * 7.5 * t)
    voices = 0
    for detune in (0.96, 0.98, 1.0, 1.02, 1.045):
        phase = 2 * np.pi * np.cumsum(pitch * detune) / SR + rng.random() * 6.28
        voices = voices + sum(np.sin(k * phase) / k for k in range(1, 9))
    hiss = filt(rng.standard_normal(n), low=7000, high=900)
    hiss /= np.max(np.abs(hiss)) or 1
    env = np.clip(t / 0.006, 0, 1) * np.clip((1.6 - t) / 0.55, 0, 1)
    sub = np.sin(2 * np.pi * np.cumsum(60 * np.exp(-t * 4) + 32) / SR) * env_exp(t, 0.002, 0.25)
    x = np.tanh((voices / 5 * 0.8 + hiss * 0.6) * env * 3.0 + sub * 1.3)
    return normalize(fade_out(x, 0.3), 0.99)


def static_burst() -> np.ndarray:
    """Estática (0.8 s, mono, 3D): cuando desaparece y reaparece."""
    rng = np.random.default_rng(1201)
    t = t_axis(0.8)
    n = len(t)
    noise = filt(rng.standard_normal(n), low=7000, high=250)
    noise /= np.max(np.abs(noise)) or 1
    block = int(0.015 * SR)
    gate = np.repeat((rng.random(n // block + 1) > 0.35).astype(float), block)[:n]
    gate = filt(gate, low=600, order=1)
    crackle = droplets(n, rng, 60, 0.003, 1500, 9000)
    crackle /= np.max(np.abs(crackle)) or 1
    buzz = filt(np.sign(np.sin(2 * np.pi * 120 * t)), low=5000, high=400) * 0.3
    env = np.clip(t / 0.01, 0, 1) * np.clip((0.8 - t) / 0.35, 0, 1)
    x = (noise * gate * 0.8 + crackle * 0.5 + buzz) * env
    return normalize(np.tanh(x * 1.5), 0.85)


def dissolve() -> np.ndarray:
    """Se deshace (2.5 s, mono, 3D): un lamento que cae y se vuelve humo que se lleva el aire."""
    rng = np.random.default_rng(1211)
    dur = 2.5
    t = t_axis(dur)
    n = len(t)
    pitch = 180 + 770 * np.exp(-t / 0.7)
    pitch *= 1 + (0.01 + 0.05 * t / dur) * np.sin(2 * np.pi * 6 * t)
    wail = 0
    for detune in (0.99, 1.0, 1.012):
        phase = 2 * np.pi * np.cumsum(pitch * detune) / SR + rng.random() * 6.28
        wail = wail + sum(np.sin(k * phase) / k for k in range(1, 7))
    wail = np.tanh(wail * 0.8) * np.clip(t / 0.02, 0, 1) * np.exp(-t / 0.8)
    smoke = sweep_band(rng.standard_normal(n), 300 + 3700 * np.clip(t / dur, 0, 1) ** 1.5, 0.3)
    smoke *= np.clip(t / 0.3, 0, 1) * np.clip((dur - t) / 1.2, 0, 1)
    x = wail * 0.8 + smoke * 0.5
    tail = reverb(x, 1.4, rng)
    return normalize(fade_out(x * 0.8 + tail * 0.35, 0.6), 0.9)


def all_sounds() -> list[tuple[str, np.ndarray]]:
    require_espeak()
    sounds = [
        ("apagon_corte", power_cut()),
        ("apagon_voz", voice()),
        ("apagon_risa", laugh()),
        ("apagon_alarma", alarm()),
        ("apagon_dron", drone()),
        ("apagon_zumbido", hum()),
        ("apagon_rugido", roar()),
        # Sin posición (is3D false) tienen que ir en estéreo: el mismo sonido en los dos lados, al centro.
        ("apagon_grito", np.stack([scream()] * 2)),
        ("apagon_latido", np.stack([heartbeat()] * 2)),
        ("apagon_estatica", static_burst()),
        ("apagon_desvanece", dissolve()),
        ("apagon_vuelve", power_back()),
    ]
    for i, text in enumerate(WHISPERS, start=1):
        sounds.append((f"apagon_susurro{i}", whisper(text, 1220 + i)))
    return sounds
