#!/usr/bin/env python3
"""Genera los sonidos del add-on (síntesis procedural) y los codifica en OGG Vorbis con ffmpeg.

Uso: python3 tools/gen_sounds.py
"""
from __future__ import annotations

import json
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
    """Chasquido seco, estallido grave y un retumbo largo que rueda (7-9 s) con ecos."""
    rng = np.random.default_rng(seed)
    dur = 7.5 + rng.random() * 1.5
    t = t_axis(dur)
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
    boom = filt(rng.standard_normal(n), low=140, order=3) * env_exp(t, 0.015, 0.8)
    boom = boom / (np.max(np.abs(boom)) or 1)
    # 3) retumbo largo que rueda, con ecos que regresan de los cerros
    rumble = filt(brown(n, rng), low=220, high=22, order=2)
    rumble = rumble / (np.max(np.abs(rumble)) or 1)
    rumble *= swells(t, 10, rng, 0.3, dur - 2.5) * np.exp(-t / (dur * 0.45))
    echoes = np.zeros(n)
    for _ in range(3):
        c = 1.4 + rng.random() * (dur - 4)
        echoes += filt(rng.standard_normal(n), low=110, order=3) * np.exp(-((t - c) ** 2) / 0.18) * (0.4 + rng.random() * 0.4)
    echoes /= np.max(np.abs(echoes)) or 1
    mid = filt(rng.standard_normal(n), low=900, high=180, order=2) * env_exp(t, 0.01, 0.4) * 0.25
    mix = crack + boom + rumble * 0.95 + echoes * 0.45 + mid
    return normalize(fade_out(np.tanh(mix * 1.1), 1.2), 0.72)


def thunder_far(seed: int) -> np.ndarray:
    """Retumbo lejano y grave que rueda 9-12 s."""
    rng = np.random.default_rng(seed)
    dur = 9.0 + rng.random() * 3.0
    t = t_axis(dur)
    n = len(t)
    rumble = filt(brown(n, rng), low=110, high=18, order=3)
    rumble /= np.max(np.abs(rumble)) or 1
    rumble *= swells(t, 12, rng, 0.4, dur - 3.0)
    rumble *= np.clip(t / 0.6, 0, 1) * np.exp(-np.maximum(t - dur * 0.6, 0) / 1.4)
    grit = filt(rng.standard_normal(n), low=400, high=90, order=2) * swells(t, 7, rng, 0.6, dur - 3.5) * 0.12
    return normalize(fade_out(rumble + grit, 1.5), 0.7)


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


# ----------------------------------------------------------------------------- supercelda


def loop_edges(x: np.ndarray, seconds: float = 1.0) -> np.ndarray:
    """Entrada y salida suaves para que el sonido se pueda repetir encimado sin cortes."""
    n = min(len(x) // 2, int(seconds * SR))
    x = x.copy()
    ramp = np.sin(np.linspace(0, np.pi / 2, n)) ** 2
    x[:n] *= ramp
    x[-n:] *= ramp[::-1]
    return x


def droplets(n: int, rng: np.random.Generator, per_second: float, length: float, low: float, high: float) -> np.ndarray:
    """Gotitas/golpecitos: impulsos cortos filtrados repartidos al azar."""
    out = np.zeros(n)
    count = int(per_second * n / SR)
    size = int(length * SR)
    k = np.arange(size)
    for _ in range(count):
        i = rng.integers(0, max(1, n - size))
        out[i : i + size] += rng.standard_normal(size) * np.exp(-k / (size / 4)) * (0.3 + rng.random() * 0.7)
    return filt(out, low=high, high=low, order=2)


def drizzle(seed: int = 700) -> np.ndarray:
    rng = np.random.default_rng(seed)
    t = t_axis(8.0)
    n = len(t)
    hiss = filt(rng.standard_normal(n), low=7000, high=2500, order=2) * 0.12
    drops = droplets(n, rng, 70, 0.004, 1500, 9000)
    drops /= np.max(np.abs(drops)) or 1
    return normalize(loop_edges(hiss + drops * 0.6), 0.5)


def heavy_rain(seed: int = 701) -> np.ndarray:
    rng = np.random.default_rng(seed)
    t = t_axis(8.0)
    n = len(t)
    body = filt(rng.standard_normal(n), low=6000, high=300, order=1)
    body /= np.max(np.abs(body)) or 1
    body *= 0.8 + 0.2 * swells(t, 5, rng, 0.5, 7.0)
    drops = droplets(n, rng, 500, 0.003, 1200, 10000)
    drops /= np.max(np.abs(drops)) or 1
    low = filt(rng.standard_normal(n), low=250, order=2)
    low /= np.max(np.abs(low)) or 1
    return normalize(loop_edges(body * 0.7 + drops * 0.45 + low * 0.25), 0.62)


def roof_rain(seed: int = 702) -> np.ndarray:
    rng = np.random.default_rng(seed)
    t = t_axis(8.0)
    n = len(t)
    drum = droplets(n, rng, 380, 0.012, 150, 1400)
    drum /= np.max(np.abs(drum)) or 1
    muffled = filt(rng.standard_normal(n), low=900, high=80, order=2)
    muffled /= np.max(np.abs(muffled)) or 1
    return normalize(loop_edges(drum * 0.7 + muffled * 0.4), 0.6)


def ice_tick(rng: np.random.Generator, freq: float, decay: float, ring: float, click: float) -> np.ndarray:
    """Un golpe de hielo: chasquido seco (ruido derivado) y un brillo agudo que suena muy poco."""
    n = int(SR * max(decay * 6, click * 4, 0.004))
    k = np.arange(n) / SR
    c = np.diff(rng.standard_normal(n) * np.exp(-k / max(click / 3, 1e-5)), prepend=0.0)
    r = np.sin(2 * np.pi * freq * k + rng.random() * 6) * np.exp(-k / decay)
    r2 = np.sin(2 * np.pi * freq * 2.31 * k + rng.random() * 6) * np.exp(-k / (decay * 0.55)) * 0.5
    return c * 0.7 + (r + r2) * ring


def wood_knock(rng: np.random.Generator, f0: float, decay: float) -> np.ndarray:
    """Golpe sobre madera o lámina: modos de una tabla que resuenan unas decenas de ms."""
    n = int(SR * decay * 6)
    k = np.arange(n) / SR
    x = np.zeros(n)
    for ratio, amp, dk in ((1.0, 1.0, 1.0), (1.62, 0.6, 0.8), (2.43, 0.45, 0.6), (3.31, 0.3, 0.45)):
        x += amp * np.sin(2 * np.pi * f0 * ratio * k + rng.random() * 6) * np.exp(-k / (decay * dk))
    click = rng.standard_normal(n) * np.exp(-k / 0.0015) * 0.5
    return x + click


def add_panned(left: np.ndarray, right: np.ndarray, x: np.ndarray, at: int, theta: float, gain: float) -> None:
    """Suma un golpe en `at` con paneo de potencia constante (theta 0 = izquierda, pi/2 = derecha)."""
    end = min(len(left), at + len(x))
    if end <= at:
        return
    seg = x[: end - at] * gain
    left[at:end] += seg * np.cos(theta)
    right[at:end] += seg * np.sin(theta)


def hail(roof: bool) -> np.ndarray:
    """Granizo estéreo: piedras cercanas distintas y repartidas a los lados, rebotes, y un lavado lejano denso.

    En el suelo: tic de hielo con golpe sordo (pasto/tierra). En el techo: tamborileo de madera que resuena.
    """
    rng = np.random.default_rng(810 + roof)
    dur = 6.0
    t = t_axis(dur)
    n = len(t)
    left = np.zeros(n)
    right = np.zeros(n)
    # Lavado lejano: miles de tics chiquitos (el "chisporroteo" del granizo a lo lejos).
    for _ in range(int(900 * dur)):
        at = int(rng.integers(0, n))
        if roof:
            x = wood_knock(rng, rng.uniform(260, 700), rng.uniform(0.006, 0.014)) * 0.5
        else:
            x = ice_tick(rng, rng.uniform(4000, 9000), rng.uniform(0.0008, 0.0025), 0.35, rng.uniform(0.0005, 0.0014))
        add_panned(left, right, x, at, rng.uniform(0, np.pi / 2), rng.uniform(0.03, 0.08))
    # Piedras medianas, con un rebote a veces.
    for _ in range(int(240 * dur)):
        at = int(rng.integers(0, n))
        theta = rng.uniform(0, np.pi / 2)
        gain = rng.uniform(0.18, 0.45)
        if roof:
            f0 = rng.uniform(170, 420)
            x = wood_knock(rng, f0, rng.uniform(0.02, 0.05))
        else:
            f0 = rng.uniform(2500, 7000)
            x = ice_tick(rng, f0, rng.uniform(0.003, 0.009), 0.6, rng.uniform(0.001, 0.003))
        add_panned(left, right, x, at, theta, gain)
        if rng.random() < 0.3:
            gap = int(SR * rng.uniform(0.05, 0.14))
            y = wood_knock(rng, f0 * 1.1, 0.02) if roof else ice_tick(rng, f0 * 1.1, 0.004, 0.6, 0.001)
            add_panned(left, right, y, at + gap, theta, gain * 0.35)
    # Piedras cercanas: fuertes y bien separadas a los lados, con 1-2 rebotes.
    for _ in range(int(32 * dur)):
        at = int(rng.integers(0, n))
        theta = rng.choice([rng.uniform(0, 0.45), rng.uniform(1.1, np.pi / 2), rng.uniform(0, np.pi / 2)])
        gain = rng.uniform(0.55, 1.0)
        if roof:
            f0 = rng.uniform(150, 320)
            x = wood_knock(rng, f0, rng.uniform(0.04, 0.08)) * 1.2
        else:
            f0 = rng.uniform(2000, 5000)
            m = int(SR * 0.05)
            k = np.arange(m) / SR
            thump = np.sin(2 * np.pi * rng.uniform(160, 380) * k) * np.exp(-k / rng.uniform(0.012, 0.025)) * 0.55
            x = ice_tick(rng, f0, rng.uniform(0.005, 0.012), 0.55, rng.uniform(0.002, 0.004))
            x = np.pad(x, (0, max(0, m - len(x)))) + np.pad(thump, (0, max(0, len(x) - m)))
        add_panned(left, right, x, at, theta, gain)
        pos = at
        for b in range(int(rng.integers(1, 3))):
            pos += int(SR * rng.uniform(0.07, 0.2))
            y = wood_knock(rng, f0 * 1.15, 0.025) if roof else ice_tick(rng, f0 * (1.1 + 0.1 * b), 0.004, 0.6, 0.0012)
            add_panned(left, right, y, pos, theta + rng.uniform(-0.15, 0.15), gain * (0.4 / (b + 1)))
    out = []
    for ch in (left, right):
        bed = filt(rng.standard_normal(n), low=4000 if roof else 7000, high=500 if roof else 1500, order=1)
        bed /= np.max(np.abs(bed)) or 1
        x = ch / (np.max(np.abs(ch)) or 1) + bed * 0.05 * (0.8 + 0.2 * swells(t, 3, rng, 0.5, 5.0))
        if roof:
            rumble = filt(brown(n, rng), low=260, high=35, order=2)
            x = filt(x, low=5000, order=1) + rumble / (np.max(np.abs(rumble)) or 1) * 0.25
        else:
            x = filt(x, high=180, order=1)
        out.append(x)
    peak = max(np.max(np.abs(c)) for c in out) or 1
    return np.stack([loop_edges(c / peak * 0.72) for c in out])


def leaves_rustle(seed: int = 720) -> np.ndarray:
    rng = np.random.default_rng(seed)
    t = t_axis(5.0)
    n = len(t)
    noise = filt(rng.standard_normal(n), low=7000, high=900, order=2)
    flutter = np.repeat(rng.random(n // 300 + 1), 300)[:n]
    flutter = filt(flutter, low=30, order=1)
    flutter = np.clip((flutter - flutter.min()) / (np.ptp(flutter) or 1), 0, 1) ** 2
    gust = swells(t, 3, rng, 0.8, 3.4)
    return normalize(loop_edges(noise * flutter * (0.4 + 0.6 * gust), 0.8), 0.55)


def wind_howl(seed: int = 730) -> np.ndarray:
    rng = np.random.default_rng(seed)
    t = t_axis(8.0)
    n = len(t)
    roar = filt(brown(n, rng), low=300, high=30, order=2)
    roar /= np.max(np.abs(roar)) or 1
    # Silbido: ruido por un filtro estrecho cuya frecuencia sube y baja.
    noise = rng.standard_normal(n)
    howl = np.zeros(n)
    block = 2048
    center = 380 + 260 * swells(t, 4, rng, 0.5, 7.0)
    for start in range(0, n, block):
        seg = noise[start : start + block]
        c = float(center[start])
        howl[start : start + block] = filt(seg, low=c * 1.25, high=c * 0.8, order=4)
    howl /= np.max(np.abs(howl)) or 1
    return normalize(loop_edges(roar * 0.6 + filt(howl, low=1500) * 0.7, 1.5), 0.62)


def sweep_band(noise: np.ndarray, center: np.ndarray, width: float, block: int = 2048) -> np.ndarray:
    """Ruido por un filtro de banda estrecha cuya frecuencia central sigue a `center` (aullidos, silbidos)."""
    out = np.zeros(len(noise))
    for start in range(0, len(noise), block):
        seg = noise[start : start + block]
        c = float(center[start])
        out[start : start + block] = filt(seg, low=c * (1 + width), high=c * (1 - width), order=4)
    return out / (np.max(np.abs(out)) or 1)


def train_clacks(t: np.ndarray, rng: np.random.Generator, rate: float) -> np.ndarray:
    """Pulso rítmico de "tren de carga": golpes que se repiten como ruedas sobre las juntas del riel."""
    env = np.zeros(len(t))
    pos = rng.random() / rate
    while pos < t[-1]:
        env += np.exp(-np.maximum(t - pos, 0) / 0.05) * (t >= pos) * (0.6 + 0.4 * rng.random())
        pos += (1 / rate) * (0.85 + 0.3 * rng.random())
    return env / (np.max(env) or 1)


def tornado_roar(seed: int) -> np.ndarray:
    """Tren de carga (3D, mono): rugido grave continuo, banda media con pulso rítmico, silbido y golpes."""
    rng = np.random.default_rng(seed)
    t = t_axis(6.0)
    n = len(t)
    deep = filt(brown(n, rng), low=150, high=20, order=3)
    deep /= np.max(np.abs(deep)) or 1
    train = filt(rng.standard_normal(n), low=800, high=170, order=2)
    train /= np.max(np.abs(train)) or 1
    train *= 0.45 + 0.55 * train_clacks(t, rng, 5.5 + rng.random() * 1.5)
    whine = sweep_band(rng.standard_normal(n), 1100 + 300 * swells(t, 3, rng, 0.4, 5.2), 0.12) * 0.22
    thumps = droplets(n, rng, 12, 0.05, 60, 600)
    thumps /= np.max(np.abs(thumps)) or 1
    mix = deep * 0.95 + train * 0.6 + whine + thumps * 0.35
    return normalize(loop_edges(np.tanh(mix * 1.4), 1.0), 0.8)


def tornado_near() -> np.ndarray:
    """Tornado encima (estéreo): el tren de carga envuelve, con escombros que giran alrededor de la cabeza."""
    rng = np.random.default_rng(790)
    dur = 6.0
    t = t_axis(dur)
    n = len(t)
    clacks = train_clacks(t, rng, 6.0)
    swirl = 2 * np.pi * 0.45 * t  # escombros dando vueltas alrededor
    debris = droplets(n, rng, 28, 0.04, 70, 3500)
    debris /= np.max(np.abs(debris)) or 1
    crackle = droplets(n, rng, 90, 0.004, 2000, 7000)
    crackle /= np.max(np.abs(crackle)) or 1
    out = []
    for ch in range(2):
        sub = filt(brown(n, rng), low=110, high=18, order=3)
        sub /= np.max(np.abs(sub)) or 1
        mid = filt(rng.standard_normal(n), low=900, high=160, order=2)
        mid /= np.max(np.abs(mid)) or 1
        whine = sweep_band(rng.standard_normal(n), 1250 + 250 * swells(t, 3, rng, 0.3, 5.0), 0.1)
        side = (np.cos(swirl) if ch == 0 else np.sin(swirl)) ** 2
        x = sub * 1.0 + mid * (0.4 + 0.5 * clacks) + whine * 0.18 + (debris * 0.5 + crackle * 0.25) * (0.3 + 0.7 * side)
        out.append(np.tanh(x * 1.3))
    peak = max(np.max(np.abs(c)) for c in out) or 1
    return np.stack([loop_edges(c / peak * 0.85, 1.0) for c in out])


# Cada variante del golpe tiene su tono (Hz al empezar) y su caída: si bajan varios seguidos, no suenan
# al mismo golpe repetido.
TOUCHDOWN_PITCH = (75.0, 62.0, 90.0)
TOUCHDOWN_DECAY = (1.1, 0.85, 1.4)


def touchdown(variant: int) -> np.ndarray:
    """Golpe del tornado al tocar el suelo (3D, mono): subgrave que cae, estruendo de escombros y retumbo."""
    rng = np.random.default_rng(741 + variant)
    t = t_axis(4.5)
    n = len(t)
    freq = TOUCHDOWN_PITCH[variant] * np.exp(-t * TOUCHDOWN_DECAY[variant]) + 24
    boom = np.sin(2 * np.pi * np.cumsum(freq) / SR) * env_exp(t, 0.006, 1.3)
    crack = filt(rng.standard_normal(n), low=3500, high=300, order=2) * env_exp(t, 0.002, 0.12)
    crack /= np.max(np.abs(crack)) or 1
    burst = filt(rng.standard_normal(n), low=600, order=2) * env_exp(t, 0.004, 0.55)
    burst /= np.max(np.abs(burst)) or 1
    debris = droplets(n, rng, 110, 0.035, 90, 3000) * np.exp(-t / 1.1)
    debris /= np.max(np.abs(debris)) or 1
    rumble = filt(brown(n, rng), low=140, high=18, order=3)
    rumble = rumble / (np.max(np.abs(rumble)) or 1) * env_exp(t, 0.15, 1.8)
    mix = boom * 1.3 + crack * 0.45 + burst * 0.7 + debris * 0.5 + rumble * 0.7
    return normalize(fade_out(np.tanh(mix * 1.5), 1.0), 0.9)


def reverb(x: np.ndarray, seconds: float, rng: np.random.Generator) -> np.ndarray:
    """Cola de eco sencilla (convolución con ruido que se apaga): suena a lo lejos, entre casas y cerros."""
    m = int(seconds * SR)
    ir = rng.standard_normal(m) * np.exp(-np.arange(m) / (m / 5))
    ir[0] = 4.0
    size = 1 << int(np.ceil(np.log2(len(x) + m)))
    y = np.fft.irfft(np.fft.rfft(x, size) * np.fft.rfft(ir, size), size)[: len(x)]
    return y / (np.max(np.abs(y)) or 1)


def transformer(seed: int) -> np.ndarray:
    """Transformador que revienta (3D, mono): chasquido seco, zumbido eléctrico que tiembla y un golpe grave con eco."""
    rng = np.random.default_rng(seed)
    t = t_axis(1.6)
    n = len(t)
    crack = filt(rng.standard_normal(n), low=8000, high=1800, order=2) * env_exp(t, 0.001, 0.03)
    crack /= np.max(np.abs(crack)) or 1
    # Zumbido de 60 Hz saturado (arco eléctrico), inestable: tiembla y se corta a ratos.
    f0 = 58 + rng.random() * 6
    phase = 2 * np.pi * f0 * t
    hum = np.tanh(3 * (np.sin(phase) + 0.45 * np.sin(2 * phase + 0.4) + 0.3 * np.sin(3 * phase + 1.1)))
    flutter = np.repeat(0.45 + 0.55 * rng.random(n // 441 + 1), 441)[:n]
    hum_len = 0.22 + rng.random() * 0.18
    hum_env = np.clip(t / 0.004, 0, 1) * np.clip((hum_len - t) / 0.05, 0, 1)
    hum = filt(hum * flutter, high=50, low=5000, order=1) * hum_env
    gate = np.repeat(rng.random(n // 96 + 1) < 0.5, 96)[:n].astype(float)
    sizzle = filt(rng.standard_normal(n), high=2500, low=9000, order=2) * gate * hum_env
    sizzle /= np.max(np.abs(sizzle)) or 1
    freq = 70 * np.exp(-t * 3) + 32
    thump = np.sin(2 * np.pi * np.cumsum(freq) / SR) * env_exp(t, 0.004, 0.22)
    dry = crack * 0.9 + hum * 0.75 + sizzle * 0.35 + thump * 1.1
    wet = reverb(dry, 0.9, rng)
    return normalize(fade_out(np.tanh((dry + wet * 0.35) * 1.3), 0.4), 0.9)


def siren() -> np.ndarray:
    """Sirena de alerta (estéreo): sube, se sostiene y baja, con timbre de rotor y eco a lo lejos."""
    rng = np.random.default_rng(745)
    dur = 8.0
    t = t_axis(dur)
    pitch = np.interp(t, [0, 3.0, 4.5, 7.6, 8.0], [170, 720, 720, 160, 150])
    phase = 2 * np.pi * np.cumsum(pitch) / SR
    tone = sum(np.sin(k * phase) / k for k in range(1, 8))
    tone *= 0.75 + 0.25 * np.sign(np.sin(phase * 0.5))  # "picado" del rotor
    tone = filt(tone, low=3000, high=140)
    amp = np.clip(t / 0.8, 0, 1) * np.clip((dur - t) / 0.8, 0, 1)
    out = []
    for ch in range(2):
        delay = int(SR * (0.0 if ch == 0 else 0.009))
        dry = np.roll(tone * amp, delay)
        out.append(dry * 0.65 + reverb(dry, 1.2, rng) * 0.5)
    peak = max(np.max(np.abs(c)) for c in out) or 1
    return np.stack([fade_out(c / peak * 0.62, 0.4) for c in out])


def hurricane_rain() -> np.ndarray:
    """Lluvia de huracán (estéreo): rugido de agua, láminas de lluvia que cruzan de un lado al otro y ráfagas."""
    rng = np.random.default_rng(820)
    dur = 8.0
    t = t_axis(dur)
    n = len(t)
    gust = 0.6 + 0.4 * swells(t, 4, rng, 0.3, 7.4)
    left = np.zeros(n)
    right = np.zeros(n)
    # Láminas: golpes de lluvia de medio segundo que pasan de un lado al otro.
    for _ in range(9):
        start = rng.uniform(0, dur - 1.0)
        length = rng.uniform(0.4, 1.0)
        i0, i1 = int(start * SR), int((start + length) * SR)
        k = np.arange(i1 - i0) / (i1 - i0)
        sheet = filt(rng.standard_normal(i1 - i0), low=3200, high=380, order=2) * np.sin(np.pi * k) ** 2
        theta = np.pi / 2 * (k if rng.random() < 0.5 else 1 - k)
        g = rng.uniform(0.5, 1.0)
        left[i0:i1] += sheet * np.cos(theta) * g
        right[i0:i1] += sheet * np.sin(theta) * g
    sheets_peak = max(np.max(np.abs(left)), np.max(np.abs(right))) or 1
    out = []
    for ch in (left, right):
        body = filt(rng.standard_normal(n), low=5500, high=220, order=1)
        body /= np.max(np.abs(body)) or 1
        drops = droplets(n, rng, 1600, 0.002, 1500, 11000)
        drops /= np.max(np.abs(drops)) or 1
        low = filt(brown(n, rng), low=170, high=22, order=2)
        low /= np.max(np.abs(low)) or 1
        x = (body * 0.75 + drops * 0.35 + low * 0.35) * gust + ch / sheets_peak * 0.55 * gust
        out.append(x)
    peak = max(np.max(np.abs(c)) for c in out) or 1
    return np.stack([loop_edges(c / peak * 0.74) for c in out])


def hurricane_wind() -> np.ndarray:
    """Viento de huracán (estéreo): rugido grave, aullido que sube y baja, silbido agudo y ráfagas."""
    rng = np.random.default_rng(830)
    dur = 8.0
    t = t_axis(dur)
    n = len(t)
    gust = 0.55 + 0.45 * swells(t, 4, rng, 0.4, 7.2)
    out = []
    for ch in range(2):
        roar = filt(brown(n, rng), low=230, high=25, order=2)
        roar /= np.max(np.abs(roar)) or 1
        howl = sweep_band(rng.standard_normal(n), 420 + 380 * swells(t, 4, rng, 0.4, 7.0), 0.18)
        whistle = sweep_band(rng.standard_normal(n), 2100 + 900 * swells(t, 3, rng, 0.6, 6.5), 0.06)
        x = (roar * 0.8 + howl * 0.65 + whistle * 0.22) * (gust if ch == 0 else np.roll(gust, int(SR * 0.35)))
        out.append(np.tanh(x * 1.2))
    peak = max(np.max(np.abs(c)) for c in out) or 1
    return np.stack([loop_edges(c / peak * 0.7, 1.2) for c in out])


def creak(seed: int) -> np.ndarray:
    """Crujido de madera (3D, mono): "pegar y resbalar" de una viga, con resonancias de tabla y un quejido grave."""
    rng = np.random.default_rng(seed)
    dur = 1.6 + rng.random() * 1.2
    t = t_axis(dur)
    n = len(t)
    glide = np.interp(t, np.linspace(0, dur, 5), rng.uniform(35, 110, 5))
    phase = np.cumsum(glide * (1 + 0.15 * rng.standard_normal(n).cumsum() / np.sqrt(np.arange(1, n + 1)))) / SR
    ticks = np.zeros(n)
    ticks[1:][np.diff(np.floor(phase)) > 0] = 1.0
    grain = np.exp(-np.arange(int(SR * 0.002)) / (SR * 0.0005)) * rng.standard_normal(int(SR * 0.002))
    x = np.convolve(ticks, grain)[:n]
    body = sum(filt(x, low=f * 1.12, high=f * 0.9, order=3) * a for f, a in ((310, 1.0), (590, 0.7), (930, 0.5), (1420, 0.3)))
    groan = filt(brown(n, rng), low=170, high=45, order=2) * 0.25
    env = np.clip(t / 0.25, 0, 1) * np.clip((dur - t) / 0.4, 0, 1) * (0.6 + 0.4 * swells(t, 2, rng, 0.2, dur - 0.4))
    return normalize(fade_out((body / (np.max(np.abs(body)) or 1) + groan) * env, 0.2), 0.7)


def debris_hit(seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    t = t_axis(0.45)
    n = len(t)
    thud = filt(rng.standard_normal(n), low=300, order=2) * env_exp(t, 0.002, 0.06)
    crack = filt(rng.standard_normal(n), low=4000, high=700, order=2) * env_exp(t, 0.001, 0.03)
    return normalize(fade_out(thud / (np.max(np.abs(thud)) or 1) + crack / (np.max(np.abs(crack)) or 1) * 0.5, 0.08), 0.75)


def eerie_calm(seed: int = 750) -> np.ndarray:
    rng = np.random.default_rng(seed)
    t = t_axis(7.0)
    n = len(t)
    hum = np.sin(2 * np.pi * 48 * t) * 0.5 + np.sin(2 * np.pi * 72.5 * t) * 0.25
    hum *= 0.7 + 0.3 * np.sin(2 * np.pi * 0.25 * t)
    whisper = filt(rng.standard_normal(n), low=1200, high=300, order=2)
    whisper /= np.max(np.abs(whisper)) or 1
    return normalize(loop_edges(hum + whisper * 0.25 * swells(t, 3, rng, 1, 5), 1.5), 0.5)


# Definición de cada evento de sonido: (categoría, distancia mínima, distancia máxima o None, archivos, 3D).
# Los de ambiente van en estéreo y sin posición (is3D false): se oyen igual en todas direcciones, sin lado.
# Los que vienen de un lugar (truenos, tornado, impactos, chispas, crujidos) son mono y 3D.
DEFINITIONS: dict[str, tuple[str, float, float | None, list[str], bool]] = {
    "desastres.trueno.cercano": ("weather", 100.0, None, [f"trueno_cercano{i}" for i in range(1, 4)], True),
    "desastres.trueno.lejano": ("weather", 100.0, None, [f"trueno_lejano{i}" for i in range(1, 4)], True),
    "desastres.viento": ("weather", 100.0, None, ["viento1", "viento2"], False),
    "desastres.chispa": ("block", 2.0, 24.0, [f"chispa{i}" for i in range(1, 4)], True),
    "desastres.zumbido": ("block", 4.0, 32.0, ["zumbido"], True),
    "desastres.centella": ("block", 2.0, 24.0, ["centella"], True),
    "desastres.llovizna": ("weather", 100.0, None, ["llovizna"], False),
    "desastres.lluvia": ("weather", 100.0, None, ["lluvia"], False),
    "desastres.lluvia.techo": ("weather", 100.0, None, ["lluvia_techo"], False),
    "desastres.lluvia.furia": ("weather", 100.0, None, ["lluvia_furia"], False),
    "desastres.granizo": ("weather", 100.0, None, ["granizo"], False),
    "desastres.granizo.techo": ("weather", 100.0, None, ["granizo_techo"], False),
    "desastres.hojas": ("weather", 100.0, None, ["hojas"], False),
    "desastres.viento.aullido": ("weather", 100.0, None, ["viento_aullido"], False),
    "desastres.viento.huracan": ("weather", 100.0, None, ["viento_huracan"], False),
    "desastres.tornado.rugido": ("weather", 100.0, None, [f"tornado_rugido{i}" for i in range(1, 7)], True),
    "desastres.tornado.cerca": ("weather", 100.0, None, ["tornado_cerca"], False),
    "desastres.tornado.toque": ("weather", 100.0, None, [f"tornado_toque{i}" for i in range(1, 4)], True),
    "desastres.sirena": ("weather", 100.0, None, ["sirena"], False),
    "desastres.escombro": ("block", 2.0, 32.0, [f"escombro{i}" for i in range(1, 4)], True),
    "desastres.calma": ("weather", 100.0, None, ["calma"], False),
    "desastres.crujido": ("block", 3.0, 28.0, [f"crujido{i}" for i in range(1, 4)], True),
    "desastres.transformador": ("weather", 100.0, None, [f"transformador{i}" for i in range(1, 4)], True),
}


def write_definitions() -> None:
    import snd_apagon  # importado aquí: usa los ayudantes de este archivo

    defs = {}
    for event, (category, min_d, max_d, files, is3d) in {**DEFINITIONS, **snd_apagon.DEFINITIONS}.items():
        d: dict = {"category": category, "min_distance": min_d}
        if max_d is not None:
            d["max_distance"] = max_d
        d["sounds"] = [{"name": f"sounds/desastres/{f}", **({} if is3d else {"is3D": False})} for f in files]
        defs[event] = d
    path = ROOT / "packs" / "RP" / "sounds" / "sound_definitions.json"
    path.write_text(json.dumps({"format_version": "1.20.20", "sound_definitions": defs}, indent=2, ensure_ascii=False) + "\n")


# ----------------------------------------------------------------------------- salida


def stereo(fn, seed: int) -> np.ndarray:
    """Versión estéreo de un bucle mono: izquierda y derecha con ruido distinto (se siente amplio y sin lado)."""
    return np.stack([fn(seed), fn(seed + 5000)])


def write_ogg(name: str, x: np.ndarray) -> None:
    """x de forma (n,) = mono, o (2, n) = estéreo."""
    OUT.mkdir(parents=True, exist_ok=True)
    channels = 1 if x.ndim == 1 else x.shape[0]
    frames = x if x.ndim == 1 else x.T.reshape(-1)
    pcm = (np.clip(frames, -1, 1) * 32767).astype("<i2")
    with tempfile.TemporaryDirectory() as tmp:
        wav = Path(tmp) / f"{name}.wav"
        with wave.open(str(wav), "wb") as w:
            w.setnchannels(channels)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes(pcm.tobytes())
        subprocess.run(
            [
                "ffmpeg", "-loglevel", "error", "-y", "-i", str(wav), "-c:a", "libvorbis", "-q:a", "4",
                "-fflags", "+bitexact", "-flags:a", "+bitexact", "-serial_offset", "7", str(OUT / f"{name}.ogg"),
            ],
            check=True,
        )


def main() -> None:
    for i in range(1, 4):
        write_ogg(f"trueno_cercano{i}", thunder_close(100 + i))
        write_ogg(f"trueno_lejano{i}", thunder_far(200 + i))
        write_ogg(f"chispa{i}", spark(300 + i))
        write_ogg(f"escombro{i}", debris_hit(770 + i))
        write_ogg(f"crujido{i}", creak(880 + i))
        write_ogg(f"transformador{i}", transformer(910 + i))
    # Seis rugidos y tres golpes: los tornados de un brote no suenan al mismo audio a la vez.
    for i in range(1, 7):
        write_ogg(f"tornado_rugido{i}", tornado_roar(860 + i))
    for i in range(3):
        write_ogg(f"tornado_toque{i + 1}", touchdown(i))
    write_ogg("zumbido", charge_hum())
    write_ogg("centella", ball_buzz())
    for i in range(1, 3):
        write_ogg(f"viento{i}", stereo(wind, 400 + i))
    write_ogg("llovizna", stereo(drizzle, 700))
    write_ogg("lluvia", stereo(heavy_rain, 701))
    write_ogg("lluvia_techo", stereo(roof_rain, 702))
    write_ogg("lluvia_furia", hurricane_rain())
    write_ogg("granizo", hail(False))
    write_ogg("granizo_techo", hail(True))
    write_ogg("hojas", stereo(leaves_rustle, 720))
    write_ogg("viento_aullido", stereo(wind_howl, 730))
    write_ogg("viento_huracan", hurricane_wind())
    write_ogg("tornado_cerca", tornado_near())
    write_ogg("sirena", siren())
    write_ogg("calma", stereo(eerie_calm, 750))
    import snd_apagon  # importado aquí: usa los ayudantes de este archivo

    for name, x in snd_apagon.all_sounds():
        write_ogg(name, x)
    write_definitions()
    print("sonidos generados")


if __name__ == "__main__":
    main()
