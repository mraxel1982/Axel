#!/usr/bin/env python3
"""Genera la geometría 3D del Núcleo de Tormenta con UV cara por cara.

Uso: python3 tools/gen_models.py
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "packs" / "RP" / "models" / "blocks" / "nucleo_tormenta.geo.json"

# Regiones del atlas 64x64 (u, v, ancho, alto) — ver tools/gen_textures.py:block_base_texture
REGIONS = {
    "base_top": (0, 0, 14, 14),
    "base_side": (0, 14, 14, 2),
    "ped_top": (16, 0, 10, 10),
    "ped_side": (16, 10, 10, 2),
    "rod_side": (28, 0, 3, 7),
    "rod_top": (28, 8, 3, 3),
    "copper": (32, 0, 16, 8),
    "pylon": (48, 0, 8, 8),
    "tip": (56, 0, 4, 4),
}

FACES = ("north", "south", "east", "west", "up", "down")


def face_dims(size, face):
    x, y, z = size
    if face in ("north", "south"):
        return x, y
    if face in ("east", "west"):
        return z, y
    return x, z


def face_uv(region: str, size, face, material: str | None = None):
    u, v, rw, rh = REGIONS[region]
    fw, fh = face_dims(size, face)
    uv = {"uv": [u, v], "uv_size": [min(fw, rw), min(fh, rh)]}
    if material:
        uv["material_instance"] = material
    return uv


def cube(origin, size, side: str, top: str | None = None, material: str | None = None):
    top = top or side
    return {
        "origin": origin,
        "size": size,
        "uv": {f: face_uv(top if f in ("up", "down") else side, size, f, material) for f in FACES},
    }


def crystal(origin, size):
    full = {"uv": [0, 0], "uv_size": [64, 64], "material_instance": "cristal"}
    return {"origin": origin, "size": size, "uv": {f: dict(full) for f in FACES}}


def build():
    cubes = [
        cube([-7, 0, -7], [14, 2, 14], "base_side", "base_top"),
        cube([-5, 2, -5], [10, 2, 10], "ped_side", "ped_top"),
        cube([-1.5, 4, -1.5], [3, 7, 3], "rod_side", "rod_top"),
    ]
    # bobina: cuatro anillos de cobre alrededor de la columna
    h = 2.5
    for y in (4.5, 6.0, 7.5, 9.0):
        cubes += [
            cube([-h, y, -h], [2 * h, 1, 1], "copper"),
            cube([-h, y, h - 1], [2 * h, 1, 1], "copper"),
            cube([-h, y, -h + 1], [1, 1, 2 * h - 2], "copper"),
            cube([h - 1, y, -h + 1], [1, 1, 2 * h - 2], "copper"),
        ]
    # garras que sujetan el cristal
    for x, z in ((-2.5, -2.5), (1.5, -2.5), (-2.5, 1.5), (1.5, 1.5)):
        cubes.append(cube([x, 10.5, z], [1, 2.5, 1], "copper"))
    cubes.append(crystal([-2, 11, -2], [4, 5, 4]))
    # pilares en las esquinas con puntas brillantes
    for x, z in ((-6.5, -6.5), (5, -6.5), (-6.5, 5), (5, 5)):
        cubes.append(cube([x, 2, z], [1.5, 5, 1.5], "pylon"))
        cubes.append(cube([x, 7, z], [1.5, 1, 1.5], "tip", material="brillo"))
    return {
        "format_version": "1.12.0",
        "minecraft:geometry": [
            {
                "description": {
                    "identifier": "geometry.desastres.nucleo_tormenta",
                    "texture_width": 64,
                    "texture_height": 64,
                    "visible_bounds_width": 2,
                    "visible_bounds_height": 2,
                    "visible_bounds_offset": [0, 0.5, 0],
                },
                "bones": [{"name": "nucleo", "pivot": [0, 0, 0], "cubes": cubes}],
            }
        ],
    }


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(build(), indent=2) + "\n")
    print(f"geometría: {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
