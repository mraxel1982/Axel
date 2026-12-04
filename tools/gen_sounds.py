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


def drizzle() -> np.ndarray:
    rng = np.random.default_rng(700)
    t = t_axis(8.0)
    n = len(t)
    hiss = filt(rng.standard_normal(n), low=7000, high=2500, order=2) * 0.12
    drops = droplets(n, rng, 70, 0.004, 1500, 9000)
    drops /= np.max(np.abs(drops)) or 1
    return normalize(loop_edges(hiss + drops * 0.6), 0.5)


def heavy_rain() -> np.ndarray:
    rng = np.random.default_rng(701)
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


def roof_rain() -> np.ndarray:
    rng = np.random.default_rng(702)
    t = t_axis(8.0)
    n = len(t)
    drum = droplets(n, rng, 380, 0.012, 150, 1400)
    drum /= np.max(np.abs(drum)) or 1
    muffled = filt(rng.standard_normal(n), low=900, high=80, order=2)
    muffled /= np.max(np.abs(muffled)) or 1
    return normalize(loop_edges(drum * 0.7 + muffled * 0.4), 0.6)


def hail(roof: bool) -> np.ndarray:
    rng = np.random.default_rng(710 + roof)
    t = t_axis(6.0)
    n = len(t)
    if roof:
        hits = droplets(n, rng, 260, 0.02, 250, 1800)
        clatter = droplets(n, rng, 120, 0.006, 1500, 6000)
    else:
        hits = droplets(n, rng, 320, 0.006, 1800, 9000)
        clatter = droplets(n, rng, 160, 0.003, 3000, 12000)
    hits /= np.max(np.abs(hits)) or 1
    clatter /= np.max(np.abs(clatter)) or 1
    bed = filt(rng.standard_normal(n), low=5000, high=400, order=1) * 0.15
    return normalize(loop_edges(hits * 0.8 + clatter * 0.5 + bed), 0.68)


def leaves_rustle() -> np.ndarray:
    rng = np.random.default_rng(720)
    t = t_axis(5.0)
    n = len(t)
    noise = filt(rng.standard_normal(n), low=7000, high=900, order=2)
    flutter = np.repeat(rng.random(n // 300 + 1), 300)[:n]
    flutter = filt(flutter, low=30, order=1)
    flutter = np.clip((flutter - flutter.min()) / (np.ptp(flutter) or 1), 0, 1) ** 2
    gust = swells(t, 3, rng, 0.8, 3.4)
    return normalize(loop_edges(noise * flutter * (0.4 + 0.6 * gust), 0.8), 0.55)


def wind_howl() -> np.ndarray:
    rng = np.random.default_rng(730)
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


def tornado_roar(seed: int) -> np.ndarray:
    """Rugido de "tren de carga": grave continuo, banda media que pulsa y golpes de escombros."""
    rng = np.random.default_rng(seed)
    t = t_axis(6.0)
    n = len(t)
    deep = filt(brown(n, rng), low=160, high=18, order=3)
    deep /= np.max(np.abs(deep)) or 1
    train = filt(rng.standard_normal(n), low=750, high=180, order=2)
    train /= np.max(np.abs(train)) or 1
    train *= 0.6 + 0.4 * np.sin(2 * np.pi * (1.3 + rng.random()) * t + rng.random() * 6) ** 2
    whine = filt(rng.standard_normal(n), low=2600, high=1200, order=3) * swells(t, 4, rng, 0.5, 5.0) * 0.3
    thumps = droplets(n, rng, 9, 0.05, 60, 600)
    thumps /= np.max(np.abs(thumps)) or 1
    mix = deep * 0.9 + train * 0.55 + whine + thumps * 0.35
    return normalize(loop_edges(np.tanh(mix * 1.3), 1.0), 0.78)


def touchdown() -> np.ndarray:
    rng = np.random.default_rng(740)
    t = t_axis(3.5)
    n = len(t)
    freq = 70 * np.exp(-t * 0.8) + 28
    thud = np.sin(2 * np.pi * np.cumsum(freq) / SR) * env_exp(t, 0.01, 0.9)
    burst = filt(rng.standard_normal(n), low=500, order=2) * env_exp(t, 0.005, 0.5)
    burst /= np.max(np.abs(burst)) or 1
    debris = droplets(n, rng, 60, 0.03, 120, 2500) * np.exp(-t / 1.4)
    debris /= np.max(np.abs(debris)) or 1
    whoosh = filt(rng.standard_normal(n), low=1800, high=300, order=2) * env_exp(t, 0.3, 1.0) * 0.4
    return normalize(fade_out(np.tanh((thud * 1.2 + burst * 0.8 + debris * 0.5 + whoosh) * 1.4), 0.8), 0.85)


def siren() -> np.ndarray:
    """Sirena de alerta: tono que sube, se sostiene y baja (dos tonos, timbre mecánico)."""
    t = t_axis(7.0)
    pitch = np.interp(t, [0, 2.2, 4.2, 7.0], [180, 620, 620, 220])
    phase = 2 * np.pi * np.cumsum(pitch) / SR
    tone = sum(np.sin(k * phase) / k for k in range(1, 7)) + 0.6 * sum(np.sin(k * phase * 1.26) / k for k in range(1, 5))
    tone = filt(tone, low=2500, high=120)
    amp = np.clip(t / 1.0, 0, 1) * np.clip((7.0 - t) / 1.8, 0, 1)
    return normalize(tone * amp, 0.6)


def debris_hit(seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    t = t_axis(0.45)
    n = len(t)
    thud = filt(rng.standard_normal(n), low=300, order=2) * env_exp(t, 0.002, 0.06)
    crack = filt(rng.standard_normal(n), low=4000, high=700, order=2) * env_exp(t, 0.001, 0.03)
    return normalize(fade_out(thud / (np.max(np.abs(thud)) or 1) + crack / (np.max(np.abs(crack)) or 1) * 0.5, 0.08), 0.75)


def eerie_calm() -> np.ndarray:
    rng = np.random.default_rng(750)
    t = t_axis(7.0)
    n = len(t)
    hum = np.sin(2 * np.pi * 48 * t) * 0.5 + np.sin(2 * np.pi * 72.5 * t) * 0.25
    hum *= 0.7 + 0.3 * np.sin(2 * np.pi * 0.25 * t)
    whisper = filt(rng.standard_normal(n), low=1200, high=300, order=2)
    whisper /= np.max(np.abs(whisper)) or 1
    return normalize(loop_edges(hum + whisper * 0.25 * swells(t, 3, rng, 1, 5), 1.5), 0.5)


# Definición de cada evento de sonido: (categoría, distancia mínima, distancia máxima o None, archivos)
DEFINITIONS: dict[str, tuple[str, float, float | None, list[str]]] = {
    "desastres.trueno.cercano": ("weather", 100.0, None, [f"trueno_cercano{i}" for i in range(1, 4)]),
    "desastres.trueno.lejano": ("weather", 100.0, None, [f"trueno_lejano{i}" for i in range(1, 4)]),
    "desastres.viento": ("weather", 100.0, None, ["viento1", "viento2"]),
    "desastres.chispa": ("block", 2.0, 24.0, [f"chispa{i}" for i in range(1, 4)]),
    "desastres.zumbido": ("block", 4.0, 32.0, ["zumbido"]),
    "desastres.centella": ("block", 2.0, 24.0, ["centella"]),
    "desastres.llovizna": ("weather", 100.0, None, ["llovizna"]),
    "desastres.lluvia": ("weather", 100.0, None, ["lluvia"]),
    "desastres.lluvia.techo": ("weather", 100.0, None, ["lluvia_techo"]),
    "desastres.granizo": ("weather", 100.0, None, ["granizo"]),
    "desastres.granizo.techo": ("weather", 100.0, None, ["granizo_techo"]),
    "desastres.hojas": ("weather", 100.0, None, ["hojas"]),
    "desastres.viento.aullido": ("weather", 100.0, None, ["viento_aullido"]),
    "desastres.tornado.rugido": ("weather", 100.0, None, [f"tornado_rugido{i}" for i in range(1, 4)]),
    "desastres.tornado.toque": ("weather", 100.0, None, ["tornado_toque"]),
    "desastres.sirena": ("weather", 100.0, None, ["sirena"]),
    "desastres.escombro": ("block", 2.0, 32.0, [f"escombro{i}" for i in range(1, 4)]),
    "desastres.calma": ("weather", 100.0, None, ["calma"]),
}


def write_definitions() -> None:
    defs = {}
    for event, (category, min_d, max_d, files) in DEFINITIONS.items():
        d: dict = {"category": category, "min_distance": min_d}
        if max_d is not None:
            d["max_distance"] = max_d
        d["sounds"] = [{"name": f"sounds/desastres/{f}"} for f in files]
        defs[event] = d
    path = ROOT / "packs" / "RP" / "sounds" / "sound_definitions.json"
    path.write_text(json.dumps({"format_version": "1.20.20", "sound_definitions": defs}, indent=2, ensure_ascii=False) + "\n")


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
    write_ogg("llovizna", drizzle())
    write_ogg("lluvia", heavy_rain())
    write_ogg("lluvia_techo", roof_rain())
    write_ogg("granizo", hail(False))
    write_ogg("granizo_techo", hail(True))
    write_ogg("hojas", leaves_rustle())
    write_ogg("viento_aullido", wind_howl())
    for i in range(1, 4):
        write_ogg(f"tornado_rugido{i}", tornado_roar(760 + i))
        write_ogg(f"escombro{i}", debris_hit(770 + i))
    write_ogg("tornado_toque", touchdown())
    write_ogg("sirena", siren())
    write_ogg("calma", eerie_calm())
    write_definitions()
    print("sonidos generados")


if __name__ == "__main__":
    main()
