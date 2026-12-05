#!/usr/bin/env python3
"""Genera las nieblas de la tormenta: 6 niveles según la oscuridad, una verdosa para el aviso de tornado
y la de polvo cerca de un tornado (3 densidades para cada nivel de oscuridad: polvo_<nivel>_<densidad>).
Además, las del Apagón (negra casi total, negra y roja muy oscura).

Las distancias de la tormenta son fracciones de la distancia de renderizado; las del Apagón van en
bloques, para que se vea igual de cerrado con cualquier distancia. "weather" es la niebla que se usa
mientras llueve (más cerrada).

Uso: python3 tools/gen_fogs.py
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "packs" / "RP" / "fogs"

# id: ((inicio, fin, color) en aire, (inicio, fin, color) con lluvia)
FOGS: dict[str, tuple[tuple[float, float, str], tuple[float, float, str]]] = {
    "tormenta_1": ((0.55, 1.0, "#8d939b"), (0.4, 0.95, "#858b93")),
    "tormenta_2": ((0.4, 0.9, "#7a8089"), (0.3, 0.85, "#737981")),
    "tormenta_3": ((0.25, 0.78, "#646a73"), (0.2, 0.72, "#5e646c")),
    "tormenta_4": ((0.12, 0.65, "#4f555e"), (0.1, 0.6, "#4a5058")),
    "tormenta_5": ((0.05, 0.52, "#3c4149"), (0.03, 0.48, "#383d45")),
    "tormenta_6": ((0.0, 0.42, "#2c3037"), (0.0, 0.38, "#282c33")),
    "tornado": ((0.0, 0.45, "#3f4a3c"), (0.0, 0.4, "#3a4537")),
}


# Polvo café, del brillo de la niebla de nivel 1; en niveles más oscuros se oscurece igual que ella.
DUST = (0.5, 0.42, 0.33)
# Por densidad: cuánto se acerca el inicio y el fin de la niebla, y cuánto café se mezcla.
DUST_LEVELS = {1: (0.5, 0.8, 0.35), 2: (0.25, 0.6, 0.55), 3: (0.0, 0.42, 0.72)}


# Apagón: (inicio, fin, color) en bloques; igual en el aire, con lluvia y bajo el agua.
FIXED_FOGS: dict[str, tuple[float, float, str]] = {
    "apagon_negro": (2.5, 6.0, "#000000"),
    "apagon": (5.0, 30.0, "#020203"),
    "apagon_enojado": (4.0, 34.0, "#160000"),
}


def to_rgb(h: str) -> tuple[float, float, float]:
    h = h.lstrip("#")
    return tuple(int(h[i : i + 2], 16) / 255 for i in (0, 2, 4))  # type: ignore[return-value]


def to_hex(c: tuple[float, float, float]) -> str:
    return "#" + "".join(f"{round(max(0.0, min(1.0, v)) * 255):02x}" for v in c)


def dusty(part: tuple[float, float, str], density: int) -> tuple[float, float, str]:
    start, end, color = part
    k_start, k_end, mix = DUST_LEVELS[density]
    rgb = to_rgb(color)
    ref = sum(to_rgb(FOGS["tormenta_1"][0][2])) / 3
    shade = (sum(rgb) / 3) / ref
    dust = tuple(v * shade for v in DUST)
    return (round(start * k_start, 3), round(end * k_end, 3), to_hex(tuple(a * (1 - mix) + b * mix for a, b in zip(rgb, dust))))


def all_fogs() -> dict[str, tuple[tuple[float, float, str], tuple[float, float, str]]]:
    fogs = dict(FOGS)
    for level in range(1, 7):
        air, weather = FOGS[f"tormenta_{level}"]
        for density in DUST_LEVELS:
            fogs[f"polvo_{level}_{density}"] = (dusty(air, density), dusty(weather, density))
    return fogs


def fog(ident: str, air: tuple[float, float, str], weather: tuple[float, float, str]) -> dict:
    def part(start: float, end: float, color: str) -> dict:
        return {"fog_start": start, "fog_end": end, "fog_color": color, "render_distance_type": "render"}

    return {
        "format_version": "1.16.100",
        "minecraft:fog_settings": {
            "description": {"identifier": f"desastres:{ident}"},
            "distance": {"air": part(*air), "weather": part(*weather)},
        },
    }


def fixed_fog(ident: str, start: float, end: float, color: str) -> dict:
    part = {"fog_start": start, "fog_end": end, "fog_color": color, "render_distance_type": "fixed"}
    return {
        "format_version": "1.16.100",
        "minecraft:fog_settings": {
            "description": {"identifier": f"desastres:{ident}"},
            "distance": {"air": part, "weather": part, "water": part},
        },
    }


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    fogs = all_fogs()
    for old in OUT.glob("*.json"):
        if old.stem not in fogs and old.stem not in FIXED_FOGS:
            old.unlink()
    for ident, (air, weather) in fogs.items():
        (OUT / f"{ident}.json").write_text(json.dumps(fog(ident, air, weather), indent=2, ensure_ascii=False) + "\n")
    for ident, (start, end, color) in FIXED_FOGS.items():
        (OUT / f"{ident}.json").write_text(json.dumps(fixed_fog(ident, start, end, color), indent=2, ensure_ascii=False) + "\n")
    print(f"{len(fogs) + len(FIXED_FOGS)} nieblas")


if __name__ == "__main__":
    main()
