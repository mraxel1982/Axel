#!/usr/bin/env python3
"""Genera los efectos de partículas (formato Snowstorm 1.10.0).

Variables que pone el script (MolangVariableMap.setFloat("variable.x", ...)):
  dx, dy, dz   dirección unitaria del segmento (rayos)
  ox, oy, oz   desplazamiento del segmento respecto al emisor (rayos lejanos; 0 si no vienen)
  len          media longitud del segmento (bloques)
  width        grosor relativo (1 = canal principal)
  alpha        opacidad inicial
  life         vida en segundos
  count        cantidad de partículas
  radius       radio del emisor
  size         tamaño (destello, onda)
  power        fuerza (chispas)
  wx, wz       dirección del viento

Recordatorios: el tamaño del billboard es la MITAD del ancho/alto, y con
"lookat_direction" el eje X de la partícula (size[0]) sigue la dirección.

Uso: python3 tools/gen_particles.py
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "packs" / "RP" / "particles"
TEX = "textures/particle/desastres/"
AGE = "(variable.particle_age / variable.particle_lifetime)"


def effect(name: str, texture: str, material: str, components: dict, events: dict | None = None) -> tuple[str, dict]:
    body: dict = {
        "description": {
            "identifier": f"desastres:{name}",
            "basic_render_parameters": {"material": material, "texture": TEX + texture},
        },
    }
    if events:
        body["events"] = events
    body["components"] = components
    return name, {"format_version": "1.10.0", "particle_effect": body}


def once(n="1", active=0.05):
    return {
        "minecraft:emitter_rate_instant": {"num_particles": n},
        "minecraft:emitter_lifetime_once": {"active_time": active},
    }


def uv(w: int, h: int) -> dict:
    return {"texture_width": w, "texture_height": h, "uv": [0, 0], "uv_size": [w, h]}


def flipbook(w: int, h: int, fw: int, fh: int, frames: int) -> dict:
    return {
        "texture_width": w,
        "texture_height": h,
        "flipbook": {
            "base_UV": [0, 0],
            "size_UV": [fw, fh],
            "step_UV": [0, fh],
            "frames_per_second": 16,
            "max_frame": frames,
            "stretch_to_lifetime": True,
            "loop": False,
        },
    }


def along_velocity(size: list, uv_block: dict, threshold: float = 0.0001) -> dict:
    return {
        "minecraft:particle_appearance_billboard": {
            "size": size,
            "facing_camera_mode": "lookat_direction",
            "direction": {"mode": "derive_from_velocity", "min_speed_threshold": threshold},
            "uv": uv_block,
        }
    }


def facing(size: list, uv_block: dict, mode: str = "lookat_xyz") -> dict:
    return {"minecraft:particle_appearance_billboard": {"size": size, "facing_camera_mode": mode, "uv": uv_block}}


def tint(r, g, b, a) -> dict:
    return {"minecraft:particle_appearance_tinting": {"color": [r, g, b, a]}}


def gradient(stops: dict) -> dict:
    return {"minecraft:particle_appearance_tinting": {"color": {"interpolant": AGE, "gradient": stops}}}


def segment(core: bool) -> dict:
    """Un segmento de rayo orientado en la dirección (dx, dy, dz)."""
    comps = {
        **once(),
        # ox, oy, oz: desplazamiento para dibujar lejos desde un emisor cercano (0 si no vienen).
        "minecraft:emitter_shape_point": {
            "offset": ["variable.ox", "variable.oy", "variable.oz"],
            "direction": ["variable.dx", "variable.dy", "variable.dz"],
        },
        "minecraft:particle_initial_speed": 0.01,
        "minecraft:particle_lifetime_expression": {"max_lifetime": "math.max(variable.life, 0.05)"},
        "minecraft:particle_motion_dynamic": {},
    }
    if core:
        comps |= along_velocity(["variable.len", "0.07 * math.max(variable.width, 0.2)"], uv(32, 8))
        comps |= tint(
            "0.82 + 0.18 * variable.width",
            "0.93",
            "1.0",
            f"variable.alpha * (1 - math.pow({AGE}, 2)) * (0.65 + 0.35 * math.random(0, 1))",
        )
    else:
        comps |= along_velocity(["variable.len * 1.05", "0.34 * math.max(variable.width, 0.25)"], uv(32, 8))
        comps |= tint("0.5", "0.68", "1.0", f"variable.alpha * 0.45 * (1 - {AGE})")
    return comps


def all_effects() -> list[tuple[str, dict]]:
    return [
        effect("rayo_nucleo", "bolt", "particles_add", segment(core=True)),
        effect("rayo_halo", "bolt", "particles_add", segment(core=False)),
        effect(
            "chispas",
            "spark",
            "particles_add",
            {
                **once("math.max(variable.count, 4)", 0.1),
                "minecraft:emitter_shape_sphere": {"radius": 0.25, "surface_only": True, "direction": "outwards"},
                "minecraft:particle_initial_speed": "math.random(3.5, 9) * math.max(variable.power, 0.6)",
                "minecraft:particle_lifetime_expression": {"max_lifetime": "math.random(0.35, 1.0)"},
                "minecraft:particle_motion_dynamic": {"linear_acceleration": [0, -14, 0], "linear_drag_coefficient": 1.6},
                "minecraft:particle_motion_collision": {
                    "collision_radius": 0.04,
                    "coefficient_of_restitution": 0.35,
                    "collision_drag": 4,
                },
                **along_velocity([f"0.14 * (1 - {AGE} * 0.6)", "0.022"], uv(16, 4), 0.05),
                **gradient({"0.0": [1, 1, 1, 1], "0.35": [0.62, 0.92, 1, 1], "1.0": [0.5, 0.4, 1, 0]}),
            },
        ),
        effect(
            "humo",
            "smoke",
            "particles_blend",
            {
                "minecraft:emitter_rate_steady": {"spawn_rate": 30, "max_particles": 40},
                "minecraft:emitter_lifetime_once": {"active_time": 0.8},
                "minecraft:emitter_shape_disc": {"radius": 0.9, "plane_normal": [0, 1, 0], "direction": [0, 1, 0]},
                "minecraft:particle_initial_speed": "math.random(0.6, 1.6)",
                "minecraft:particle_initial_spin": {"rotation": "math.random(0, 360)", "rotation_rate": "math.random(-25, 25)"},
                "minecraft:particle_lifetime_expression": {"max_lifetime": "math.random(2.5, 4.0)"},
                "minecraft:particle_motion_dynamic": {
                    "linear_acceleration": ["variable.wx * 0.6", 0.9, "variable.wz * 0.6"],
                    "linear_drag_coefficient": 0.8,
                },
                **facing([f"0.35 + {AGE} * 1.4", f"0.35 + {AGE} * 1.4"], flipbook(32, 256, 32, 32, 8)),
                **gradient({"0.0": [0.3, 0.3, 0.32, 0], "0.1": [0.28, 0.28, 0.3, 0.75], "1.0": [0.42, 0.42, 0.45, 0]}),
                "minecraft:particle_appearance_lighting": {},
            },
        ),
        effect(
            "brasas",
            "glow",
            "particles_add",
            {
                **once("math.max(variable.count, 6)", 0.1),
                "minecraft:emitter_shape_sphere": {"radius": 0.6, "direction": "outwards"},
                "minecraft:particle_initial_speed": "math.random(0.8, 2.8)",
                "minecraft:particle_lifetime_expression": {"max_lifetime": "math.random(1.0, 2.6)"},
                "minecraft:particle_motion_dynamic": {
                    "linear_acceleration": [
                        "math.sin(variable.particle_age * 300 + variable.particle_random_1 * 360) * 1.5",
                        1.1,
                        "math.cos(variable.particle_age * 260 + variable.particle_random_2 * 360) * 1.5",
                    ],
                    "linear_drag_coefficient": 1.2,
                },
                **facing([f"0.05 * (1 - {AGE} * 0.5)", f"0.05 * (1 - {AGE} * 0.5)"], uv(32, 32)),
                **gradient({"0.0": [1, 0.85, 0.45, 1], "0.5": [1, 0.45, 0.12, 0.9], "1.0": [0.6, 0.1, 0.05, 0]}),
            },
        ),
        effect(
            "onda",
            "ring",
            "particles_add",
            {
                **once(),
                "minecraft:emitter_shape_point": {},
                "minecraft:particle_lifetime_expression": {"max_lifetime": 0.5},
                **facing(
                    [f"0.3 + {AGE} * math.max(variable.size, 2.5)", f"0.3 + {AGE} * math.max(variable.size, 2.5)"],
                    uv(64, 64),
                    "emitter_transform_xz",
                ),
                **tint("0.7", "0.9", "1.0", f"0.85 * (1 - {AGE})"),
            },
        ),
        effect(
            "destello",
            "glow",
            "particles_add",
            {
                **once(),
                "minecraft:emitter_shape_point": {},
                "minecraft:particle_lifetime_expression": {"max_lifetime": 0.28},
                **facing(
                    [f"math.max(variable.size, 2) * (1 + {AGE} * 0.4)", f"math.max(variable.size, 2) * (1 + {AGE} * 0.4)"],
                    uv(32, 32),
                ),
                **tint("0.88", "0.95", "1.0", f"1 - {AGE}"),
            },
        ),
        effect(
            "lluvia",
            "rain",
            "particles_blend",
            {
                **once("math.max(variable.count, 1)"),
                "minecraft:emitter_shape_box": {
                    "half_dimensions": ["math.max(variable.radius, 4)", 0.5, "math.max(variable.radius, 4)"],
                    "direction": ["variable.wx", -1, "variable.wz"],
                },
                "minecraft:particle_initial_speed": "math.random(20, 26)",
                "minecraft:particle_lifetime_expression": {"max_lifetime": 1.4},
                "minecraft:particle_motion_dynamic": {},
                "minecraft:particle_motion_collision": {
                    "collision_radius": 0.05,
                    "expire_on_contact": True,
                    "events": [{"event": "salpica", "min_speed": 2}],
                },
                **along_velocity([0.32, 0.012], uv(32, 4), 0.01),
                **tint("0.72", "0.78", "0.88", "0.55"),
                "minecraft:particle_appearance_lighting": {},
            },
            events={"salpica": {"particle_effect": {"effect": "desastres:salpicadura", "type": "particle"}}},
        ),
        effect(
            "viento",
            "debris",
            "particles_alpha",
            {
                **once("math.max(variable.count, 1)"),
                "minecraft:emitter_shape_box": {
                    "half_dimensions": [10, 2.5, 10],
                    "direction": ["variable.wx", 0.15, "variable.wz"],
                },
                "minecraft:particle_initial_speed": "math.random(5, 9)",
                "minecraft:particle_initial_spin": {"rotation": "math.random(0, 360)", "rotation_rate": "math.random(-540, 540)"},
                "minecraft:particle_lifetime_expression": {"max_lifetime": "math.random(2.0, 3.5)"},
                "minecraft:particle_motion_dynamic": {
                    "linear_acceleration": [
                        "variable.wx * 2",
                        "math.sin(variable.particle_age * 180 + variable.particle_random_3 * 360) * 3 - 1.5",
                        "variable.wz * 2",
                    ],
                    "linear_drag_coefficient": 0.5,
                },
                "minecraft:particle_motion_collision": {
                    "collision_radius": 0.05,
                    "coefficient_of_restitution": 0.2,
                    "collision_drag": 3,
                },
                **facing(
                    [0.07, 0.07],
                    {
                        "texture_width": 32,
                        "texture_height": 8,
                        "uv": ["math.floor(variable.particle_random_1 * 4) * 8", 0],
                        "uv_size": [8, 8],
                    },
                ),
                "minecraft:particle_appearance_lighting": {},
            },
        ),
        effect(
            "arco",
            "arc",
            "particles_add",
            {
                **once("math.max(variable.count, 1)"),
                "minecraft:emitter_shape_sphere": {"radius": "math.max(variable.radius, 0.2)", "direction": "outwards"},
                "minecraft:particle_initial_speed": 0,
                "minecraft:particle_initial_spin": {"rotation": "math.random(0, 360)"},
                "minecraft:particle_lifetime_expression": {"max_lifetime": "math.random(0.12, 0.28)"},
                **facing(
                    ["0.25 + variable.particle_random_1 * 0.35", "0.25 + variable.particle_random_1 * 0.35"],
                    flipbook(32, 128, 32, 32, 4),
                ),
                **tint("0.7", "0.9", "1.0", f"(1 - {AGE}) * (0.6 + 0.4 * math.random(0, 1))"),
            },
        ),
        effect(
            "centella_nucleo",
            "glow",
            "particles_add",
            {
                **once(),
                "minecraft:emitter_shape_point": {},
                "minecraft:particle_lifetime_expression": {"max_lifetime": 0.12},
                **facing(
                    [
                        "0.32 + 0.06 * math.sin(variable.particle_age * 3000)",
                        "0.32 + 0.06 * math.sin(variable.particle_age * 3000)",
                    ],
                    uv(32, 32),
                ),
                **tint("0.9", "0.97", "1.0", "1.0"),
            },
        ),
        effect(
            "centella_aura",
            "glow",
            "particles_add",
            {
                **once(),
                "minecraft:emitter_shape_point": {},
                "minecraft:particle_lifetime_expression": {"max_lifetime": 0.16},
                **facing(
                    [
                        "0.85 + 0.2 * math.sin(variable.particle_age * 1800 + variable.particle_random_1 * 360)",
                        "0.85 + 0.2 * math.sin(variable.particle_age * 1800 + variable.particle_random_1 * 360)",
                    ],
                    uv(32, 32),
                ),
                **tint("0.45", "0.55", "1.0", f"0.5 * (1 - {AGE})"),
            },
        ),
        effect(
            "carga",
            "spark",
            "particles_add",
            {
                **once("math.max(variable.count, 4)"),
                "minecraft:emitter_shape_sphere": {
                    "radius": "math.max(variable.radius, 1.5)",
                    "surface_only": True,
                    "direction": "inwards",
                },
                "minecraft:particle_initial_speed": "math.max(variable.radius, 1.5) / 0.45",
                "minecraft:particle_lifetime_expression": {"max_lifetime": 0.45},
                "minecraft:particle_motion_dynamic": {},
                **along_velocity([0.12, 0.02], uv(16, 4), 0.01),
                **gradient({"0.0": [0.5, 0.8, 1, 0], "0.2": [0.6, 0.9, 1, 1], "1.0": [1, 1, 1, 1]}),
            },
        ),
        effect(
            "agua_electrica",
            "arc",
            "particles_add",
            {
                **once("math.max(variable.count, 4)"),
                "minecraft:emitter_shape_disc": {
                    "radius": "math.max(variable.radius, 1)",
                    "plane_normal": [0, 1, 0],
                    "direction": "outwards",
                },
                "minecraft:particle_initial_speed": 0,
                "minecraft:particle_initial_spin": {"rotation": "math.random(0, 360)"},
                "minecraft:particle_lifetime_expression": {"max_lifetime": "math.random(0.15, 0.35)"},
                **facing(
                    ["0.35 + variable.particle_random_1 * 0.45", "0.35 + variable.particle_random_1 * 0.45"],
                    flipbook(32, 128, 32, 32, 4),
                    "emitter_transform_xz",
                ),
                **tint("0.65", "0.88", "1.0", f"(1 - {AGE}) * (0.5 + 0.5 * math.random(0, 1))"),
            },
        ),
    ]


def main() -> None:
    import part_apagon  # importados aquí: usan los ayudantes de este archivo
    import part_efectos
    import part_supercelda

    effects = all_effects() + part_supercelda.all_effects() + part_efectos.all_effects() + part_apagon.all_effects()
    names = [name for name, _ in effects]
    if len(names) != len(set(names)):
        raise SystemExit(f"partículas repetidas: {names}")
    OUT.mkdir(parents=True, exist_ok=True)
    for name, data in effects:
        (OUT / f"{name}.json").write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    print(f"{len(effects)} partículas")


if __name__ == "__main__":
    main()
