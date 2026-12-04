#!/usr/bin/env python3
"""Genera las nieblas de la tormenta: 6 niveles según la oscuridad y una verdosa para el aviso de tornado.

Las distancias son fracciones de la distancia de renderizado. "weather" es la niebla que se usa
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


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.glob("*.json"):
        if old.stem not in FOGS:
            old.unlink()
    for ident, (air, weather) in FOGS.items():
        (OUT / f"{ident}.json").write_text(json.dumps(fog(ident, air, weather), indent=2, ensure_ascii=False) + "\n")
    print(f"{len(FOGS)} nieblas")


if __name__ == "__main__":
    main()
