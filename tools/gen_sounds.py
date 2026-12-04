#!/usr/bin/env python3
"""Genera los sonidos del add-on (síntesis procedural) y los codifica en OGG Vorbis con ffmpeg.

Uso: python3 tools/gen_sounds.py
"""
from __future__ import annotations

import subprocess
import tempfile
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "packs" / "RP" / "sounds" / "desastres"
SR = 44100


def t_axis(seconds: float) -> np.ndarray:
    return np.arange(int(seconds * SR)) / SR


def filt(x: np.ndarray, low: float | None = None, high: float | None = None, order: int = 2) -> np.ndarray:
    """Filtro de fase cero en frecuencia (magnitud tipo Butterworth). low = pasa-bajas, high = pasa-altas."""
    spec = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    h = np.ones_like(f)
    if low is not None:
        h *= 1 / np.sqrt(1 + (f / low) ** (2 * order))
    if high is not None:
        with np.errstate(divide="ignore"):
            h *= 1 / np.sqrt(1 + (high / np.maximum(f, 1e-6)) ** (2 * order))
    return np.fft.irfft(spec * h, len(x))


def env_exp(t: np.ndarray, attack: float, decay: float) -> np.ndarray:
    a = np.clip(t / max(attack, 1e-4), 0, 1)
    return a * np.exp(-np.maximum(t - attack, 0) / decay)


def fade_out(x: np.ndarray, seconds: float = 0.25) -> np.ndarray:
    n = min(len(x), int(seconds * SR))
    x = x.copy()
    x[-n:] *= np.linspace(1, 0, n) ** 2
    return x


def normalize(x: np.ndarray, peak: float = 0.89) -> np.ndarray:
    m = np.max(np.abs(x)) or 1.0
    return x / m * peak


def brown(n: int, rng: np.random.Generator) -> np.ndarray:
    b = np.cumsum(rng.standard_normal(n))
    b -= np.linspace(b[0], b[-1], n)  # quita la deriva
    return b / (np.max(np.abs(b)) or 1)


def swells(t: np.ndarray, count: int, rng: np.random.Generator, start: float, spread: float) -> np.ndarray:
    """Suma de "olas" de volumen: el retumbar irregular del trueno."""
    e = np.zeros_like(t)
    for _ in range(count):
        c = start + rng.random() * spread
        w = 0.15 + rng.random() * 0.6
        e += (0.4 + rng.random() * 0.6) * np.exp(-((t - c) ** 2) / (2 * w * w))
    return e / (np.max(e) or 1)


# ----------------------------------------------------------------------------- sonidos


def thunder_close(seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    t = t_axis(5.5)
    n = len(t)
    # 1) chasquido: ráfaga de impulsos que "rasgan" el aire durante ~180 ms
    crack = np.zeros(n)
    pos = 0.0
    while pos < 0.18:
        i = int(pos * SR)
        length = int(SR * (0.002 + rng.random() * 0.006))
        burst = rng.standard_normal(length) * np.exp(-np.arange(length) / (length / 3))
        crack[i : i + length] += burst * (1.0 - pos / 0.22)
        pos += 0.004 + rng.random() * 0.018
    crack = filt(crack, high=350, low=4500, order=2) * 0.55
    # 2) estallido grave
    boom = filt(rng.standard_normal(n), low=140, order=3) * env_exp(t, 0.015, 0.7)
    boom = boom / (np.max(np.abs(boom)) or 1)
    # 3) retumbo que rueda
    rumble = filt(brown(n, rng), low=220, high=25, order=2)
    rumble = rumble / (np.max(np.abs(rumble)) or 1)
    rumble *= swells(t, 6, rng, 0.3, 3.2) * np.exp(-t / 2.6)
    mid = filt(rng.standard_normal(n), low=900, high=180, order=2) * env_exp(t, 0.01, 0.35) * 0.25
    mix = crack + boom * 1.0 + rumble * 0.9 + mid
    return normalize(fade_out(np.tanh(mix * 1.1)), 0.7)


def thunder_far(seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    t = t_axis(7.0)
    n = len(t)
    rumble = filt(brown(n, rng), low=110, high=18, order=3)
    rumble /= np.max(np.abs(rumble)) or 1
    rumble *= swells(t, 8, rng, 0.4, 5.0)
    rumble *= np.clip(t / 0.5, 0, 1) * np.exp(-np.maximum(t - 4.5, 0) / 1.0)
    grit = filt(rng.standard_normal(n), low=400, high=90, order=2) * swells(t, 5, rng, 0.6, 4.0) * 0.12
    return normalize(fade_out(rumble + grit, 0.6), 0.7)


def spark(seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    dur = 0.18 + rng.random() * 0.17
    t = t_axis(dur)
    n = len(t)
    gate = np.repeat(rng.random(n // 64 + 1) < 0.55, 64)[:n].astype(float)
    crackle = filt(rng.standard_normal(n), high=1800, low=7000, order=2) * gate
    f0 = 90 + rng.random() * 60
    buzz = np.sign(np.sin(2 * np.pi * f0 * t)) * 0.3 + ((t * f0) % 1 - 0.5) * 0.5
    buzz = filt(buzz, high=200, order=1)
    mix = (crackle * 0.8 + buzz * 0.6) * env_exp(t, 0.003, dur / 3)
    return normalize(fade_out(mix, 0.03), 0.7)


def charge_hum() -> np.ndarray:
    rng = np.random.default_rng(5)
    t = t_axis(3.2)
    n = len(t)
    freq = 55 * (240 / 55) ** (t / 3.0)  # sube de 55 a 240 Hz
    phase = 2 * np.pi * np.cumsum(freq) / SR
    tone = np.sin(phase) * 0.6 + np.sin(2 * phase) * 0.3 + np.sign(np.sin(phase)) * 0.15
    tone *= 0.8 + 0.2 * np.sin(2 * np.pi * 7 * t)  # trémolo
    density = (t / 3.2) ** 2
    crackle = filt(rng.standard_normal(n), high=1500, order=1) * (rng.random(n) < density * 0.02) * 2
    crackle = filt(crackle, low=4000)
    amp = np.clip(t / 2.6, 0, 1) ** 1.5
    return normalize(fade_out((tone + crackle) * amp, 0.08), 0.7)


def ball_buzz() -> np.ndarray:
    rng = np.random.default_rng(6)
    t = t_axis(1.5)
    n = len(t)
    base = np.sin(2 * np.pi * 100 * t) + 0.5 * np.sin(2 * np.pi * 200 * t + 0.3) + 0.25 * np.sign(np.sin(2 * np.pi * 50 * t))
    base *= 0.7 + 0.3 * np.sin(2 * np.pi * 3 * t + rng.random() * 6)
    pops = np.zeros(n)
    for _ in range(25):
        i = rng.integers(0, n - 400)
        pops[i : i + 400] += rng.standard_normal(400) * np.exp(-np.arange(400) / 60)
    pops = filt(pops, high=700, low=5000, order=2)
    amp = np.clip(t / 0.08, 0, 1) * np.clip((1.5 - t) / 0.2, 0, 1)
    return normalize((base * 0.6 + pops * 0.5) * amp, 0.7)


def wind(seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    t = t_axis(5.0)
    n = len(t)
    noise = rng.standard_normal(n)
    low = filt(noise, low=500, high=60, order=2)
    high = filt(noise, low=1600, high=500, order=2)
    low /= np.max(np.abs(low)) or 1
    high /= np.max(np.abs(high)) or 1
    lfo = swells(t, 4, rng, 0.6, 3.6)
    mix = low * (0.5 + 0.5 * lfo) + high * lfo**2 * 0.6
    amp = np.clip(t / 1.2, 0, 1) * np.clip((5.0 - t) / 1.5, 0, 1)
    return normalize(mix * amp, 0.65)


# ----------------------------------------------------------------------------- salida


def write_ogg(name: str, x: np.ndarray) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    pcm = (np.clip(x, -1, 1) * 32767).astype("<i2")
    with tempfile.TemporaryDirectory() as tmp:
        wav = Path(tmp) / f"{name}.wav"
        with wave.open(str(wav), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes(pcm.tobytes())
        subprocess.run(
            [
                "ffmpeg", "-loglevel", "error", "-y", "-i", str(wav), "-c:a", "libvorbis", "-q:a", "3",
                "-fflags", "+bitexact", "-flags:a", "+bitexact", "-serial_offset", "7", str(OUT / f"{name}.ogg"),
            ],
            check=True,
        )


def main() -> None:
    for i in range(1, 4):
        write_ogg(f"trueno_cercano{i}", thunder_close(100 + i))
        write_ogg(f"trueno_lejano{i}", thunder_far(200 + i))
        write_ogg(f"chispa{i}", spark(300 + i))
    write_ogg("zumbido", charge_hum())
    write_ogg("centella", ball_buzz())
    for i in range(1, 3):
        write_ogg(f"viento{i}", wind(400 + i))
    print("sonidos generados")


if __name__ == "__main__":
    main()
