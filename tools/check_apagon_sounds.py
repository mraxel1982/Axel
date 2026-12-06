#!/usr/bin/env python3
"""Revisa los sonidos del Apagón ya codificados (packs/RP/sounds/desastres/apagon_*.ogg).

Uso: python3 tools/check_apagon_sounds.py

Decodifica cada .ogg con ffmpeg (mono, float, 48 kHz); los niveles son RMS en dBFS. Revisa:
- la duración, que va amarrada a los tiempos de src/core/blackout.ts;
- el volumen: el zumbido de la normal bajito, el rugido de la enojada fuertísimo y de golpe, la alarma fuerte;
- la sincronía: el corte tiene su subida más brusca en el clac (CLACK, cuando se pone negra la pantalla) y
  cada «ja» de la risa entra en su golpe (LAUGH_BEATS, cuando parpadea la pantalla).
Sale con 1 y la lista de problemas, o imprime «OK: sonidos del Apagón».
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import numpy as np

from snd_apagon import CLACK, LAUGH_BEATS

ROOT = Path(__file__).resolve().parent.parent
SOUNDS = ROOT / "packs" / "RP" / "sounds" / "desastres"
RATE = 48000
TOLERANCE = 0.02  # s, para duraciones y tiempos
# Duración (mínima, máxima) en segundos.
DURATIONS = {
    "corte": (2.2, 3.0),
    "voz": (4.2, 4.2),
    "risa": (3.2, 3.2),
    "alarma": (6.05, 6.05),
    "zumbido": (8.5, 8.5),
    "rugido": (6.5, 6.5),
}
STEP = 0.005  # ventana para buscar el golpe del corte
BEFORE = 0.02  # contra cuánto de antes se compara cada ventana
BEAT_WINDOW = 0.06  # la risa: lo que hay justo después de cada golpe contra lo que hay justo antes
BEAT_RISE = 2.0  # dB

problems: list[str] = []


def load(name: str) -> np.ndarray:
    raw = subprocess.run(
        ["ffmpeg", "-loglevel", "error", "-i", str(SOUNDS / f"apagon_{name}.ogg"),
         "-f", "f32le", "-ac", "1", "-ar", str(RATE), "-"],
        capture_output=True, check=True,
    ).stdout
    return np.frombuffer(raw, dtype="<f4").astype(float)


def level(x: np.ndarray) -> float:
    """RMS en dBFS; −inf si no hay muestras (antes del principio)."""
    if len(x) == 0:
        return -np.inf
    return float(20 * np.log10(np.sqrt(np.mean(x**2)) + 1e-12))


def span(x: np.ndarray, start: float, end: float) -> np.ndarray:
    return x[max(0, round(start * RATE)) : max(0, round(end * RATE))]


def sharpest_rise(x: np.ndarray, start: float, end: float) -> float:
    """El momento (s) entre start y end en que más sube el volumen: cada ventana de STEP contra los BEFORE de antes."""
    best, at = -np.inf, start
    for k in range(round((end - start) / STEP)):
        t = start + k * STEP
        rise = level(span(x, t, t + STEP)) - level(span(x, t - BEFORE, t))
        if rise > best:
            best, at = rise, t
    return at


def main() -> None:
    sounds = {name: load(name) for name in DURATIONS}
    for name, (low, high) in DURATIONS.items():
        seconds = len(sounds[name]) / RATE
        if not low - TOLERANCE <= seconds <= high + TOLERANCE:
            wanted = f"{low:g} s" if low == high else f"de {low:g} a {high:g} s"
            problems.append(f"apagon_{name}.ogg dura {seconds:.2f} s (debe durar {wanted})")

    hum = level(sounds["zumbido"])
    if not -24 <= hum <= -17:
        problems.append(f"apagon_zumbido.ogg: volumen de {hum:.1f} dB (va de −24 a −17: la normal se oye bajito)")

    roar = sounds["rugido"]
    whole, first, last = level(roar), level(span(roar, 0, 0.05)), level(roar[-round(0.05 * RATE) :])
    if whole < -5:
        problems.append(f"apagon_rugido.ogg: volumen de {whole:.1f} dB (mínimo −5)")
    if first < -10:
        problems.append(f"apagon_rugido.ogg: entra con {first:.1f} dB en los primeros 50 ms (mínimo −10: entra de golpe)")
    if last > -20:
        problems.append(f"apagon_rugido.ogg: acaba con {last:.1f} dB en los últimos 50 ms (máximo −20: se encima sin chasquido)")

    alarm = level(sounds["alarma"])
    if alarm < -5.5:
        problems.append(f"apagon_alarma.ogg: volumen de {alarm:.1f} dB (mínimo −5.5)")

    clack = sharpest_rise(sounds["corte"], 1.0, 1.6)
    if abs(clack - CLACK) > TOLERANCE:
        problems.append(f"apagon_corte.ogg: el golpe más brusco cae a los {clack:.3f} s y el clac va a los {CLACK:g} s")

    laugh = sounds["risa"]
    for beat in LAUGH_BEATS:
        after = level(span(laugh, beat, beat + BEAT_WINDOW))
        before = level(span(laugh, beat - BEAT_WINDOW, beat))
        if after < before + BEAT_RISE:
            problems.append(
                f"apagon_risa.ogg: el «ja» de los {beat:g} s no entra en su golpe "
                f"({after:.1f} dB después contra {before:.1f} dB antes; debe subir {BEAT_RISE:g} dB)"
            )

    if problems:
        print("PROBLEMAS:")
        for p in problems:
            print(" -", p)
        sys.exit(1)
    print("OK: sonidos del Apagón")


if __name__ == "__main__":
    main()
