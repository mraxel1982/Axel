#!/usr/bin/env python3
"""Partículas de la v3.1 (efectos): destellos de transformador, polvo que entra al tornado, estelas de
los escombros, arcoíris y rayos de sol.

Las usa tools/gen_particles.py. Variables que pone el script (MolangVariableMap.setFloat):

  transformador:         ox, oy, oz, size (medio ancho del resplandor), r, g, b
  transformador_suelo:   ox, oy, oz, size (medio ancho de la luz en el suelo), r, g, b
  transformador_chispas: ox, oy, oz, count, r, g, b
  arcoiris:              ox, oy, oz, size (medio alto; el ancho es el doble), alpha, life
  rayo_sol:              ox, oy, oz, size (medio alto), width (medio ancho), alpha, life, tilt (grados)

afluencia va pegada al tornado (recibe variable.escala y variable.detalle del controlador, como las
demás capas del tornado) y estela va pegada a cada escombro.
"""
from __future__ import annotations

from gen_particles import AGE, along_velocity, effect, facing, gradient, once, tint, uv
from part_supercelda import DETAILED, ESC, LIGHT, LOCAL, LOOP, SKY_OFFSET, dust_colors, fade, orbit


def power_flash_effects() -> list[tuple[str, dict]]:
    # Tres resplandores por destello: los chicos, casi blancos (el centro caliente); el grande, del color.
    k = "(0.3 + 0.7 * variable.particle_random_1)"
    toward_white = f"(1 - {k}) * 0.85"
    return [
        effect(
            "transformador",
            "glow",
            "particles_add",
            {
                **once("3"),
                "minecraft:emitter_shape_point": {"offset": SKY_OFFSET},
                "minecraft:particle_lifetime_expression": {"max_lifetime": "math.random(0.28, 0.4)"},
                **facing([f"math.max(variable.size, 4) * {k} * (0.85 + {AGE} * 0.3)"] * 2, uv(32, 32)),
                **tint(
                    f"variable.r + (1 - variable.r) * {toward_white}",
                    f"variable.g + (1 - variable.g) * {toward_white}",
                    f"variable.b + (1 - variable.b) * {toward_white}",
                    f"math.pow(1 - {AGE}, 1.3) * (0.55 + 0.45 * math.random(0, 1))",
                ),
            },
        ),
        effect(
            "transformador_suelo",
            "glow",
            "particles_add",
            {
                **once(),
                "minecraft:emitter_shape_point": {"offset": SKY_OFFSET},
                "minecraft:particle_lifetime_expression": {"max_lifetime": 0.45},
                **facing(["math.max(variable.size, 6)"] * 2, uv(32, 32), "emitter_transform_xz"),
                **tint("variable.r", "variable.g", "variable.b", f"0.55 * math.pow(1 - {AGE}, 2) * (0.6 + 0.4 * math.random(0, 1))"),
            },
        ),
        effect(
            "transformador_chispas",
            "spark",
            "particles_add",
            {
                **once("math.max(variable.count, 6)", 0.1),
                "minecraft:emitter_shape_sphere": {"offset": SKY_OFFSET, "radius": 0.4, "surface_only": True, "direction": "outwards"},
                "minecraft:particle_initial_speed": "math.random(5, 12)",
                "minecraft:particle_lifetime_expression": {"max_lifetime": "math.random(0.4, 1.1)"},
                "minecraft:particle_motion_dynamic": {"linear_acceleration": [0, -16, 0], "linear_drag_coefficient": 1.4},
                "minecraft:particle_motion_collision": {
                    "collision_radius": 0.05,
                    "coefficient_of_restitution": 0.3,
                    "collision_drag": 4,
                },
                **along_velocity([f"0.22 * (1 - {AGE} * 0.6)", "0.03"], uv(16, 4), 0.05),
                **tint(
                    f"variable.r + (1 - variable.r) * math.max(0, 1 - {AGE} * 2)",
                    f"variable.g + (1 - variable.g) * math.max(0, 1 - {AGE} * 2)",
                    f"variable.b + (1 - variable.b) * math.max(0, 1 - {AGE} * 2)",
                    f"1 - math.pow({AGE}, 2)",
                ),
            },
        ),
    ]


def inflow_effect() -> tuple[str, dict]:
    """Polvo que entra en espiral desde 22-34 bloques y gira cada vez más rápido al acercarse a la base."""
    age = "variable.particle_age"
    r3 = "variable.particle_random_3"
    r4 = "variable.particle_random_4"
    return effect(
        "afluencia",
        "polvo",
        "particles_blend",
        {
            **LOCAL,
            "minecraft:emitter_rate_steady": {"spawn_rate": f"16 * {DETAILED}", "max_particles": 90},
            **LOOP,
            "minecraft:emitter_shape_point": {},
            "minecraft:particle_lifetime_expression": {"max_lifetime": "math.random(1.8, 2.6)"},
            "minecraft:particle_motion_parametric": {
                "relative_position": orbit(
                    f"math.max(4, 22 + {r3} * 12 - {age} * (8 + {r4} * 4)) * {ESC}",
                    f"0.2 + {r4} * 0.8 + {age} * 0.5",
                    f"(variable.particle_random_1 * 360 - {age} * (55 + {age} * 45 + variable.particle_random_2 * 30))",
                ),
                "rotation": f"variable.particle_random_2 * 360 + {age} * 30",
            },
            **facing([f"(0.7 + {AGE} * 1.1) * {ESC}", f"(0.45 + {AGE} * 0.7) * {ESC}"], uv(64, 64)),
            **dust_colors(0.38),
            **LIGHT,
        },
    )


def trail_effect() -> tuple[str, dict]:
    """Polvo que deja cada escombro al volar (el emisor va pegado a él; el polvo se queda en el aire)."""
    return effect(
        "estela",
        "polvo",
        "particles_blend",
        {
            "minecraft:emitter_rate_steady": {"spawn_rate": 26, "max_particles": 40},
            **LOOP,
            "minecraft:emitter_shape_point": {},
            "minecraft:particle_initial_speed": 0,
            "minecraft:particle_initial_spin": {"rotation": "math.random(0, 360)", "rotation_rate": "math.random(-40, 40)"},
            "minecraft:particle_lifetime_expression": {"max_lifetime": "math.random(0.5, 0.9)"},
            "minecraft:particle_motion_dynamic": {"linear_acceleration": [0, 0.4, 0], "linear_drag_coefficient": 2},
            **facing([f"0.12 + {AGE} * 0.45"] * 2, uv(64, 64)),
            **gradient({"0.0": [0.5, 0.45, 0.38, 0.5], "1.0": [0.45, 0.42, 0.38, 0.0]}),
            **LIGHT,
        },
    )


def after_storm_effects() -> list[tuple[str, dict]]:
    return [
        effect(
            "arcoiris",
            "arcoiris",
            "particles_add",
            {
                **once(),
                "minecraft:emitter_shape_point": {"offset": SKY_OFFSET},
                "minecraft:particle_lifetime_expression": {"max_lifetime": "math.max(variable.life, 4)"},
                **facing(["math.max(variable.size, 10) * 2", "math.max(variable.size, 10)"], uv(256, 128), "lookat_y"),
                **tint("1", "1", "1", f"variable.alpha * {fade(0.3, 0.3)}"),
            },
        ),
        effect(
            "rayo_sol",
            "rayo_sol",
            "particles_add",
            {
                **once(),
                "minecraft:emitter_shape_point": {"offset": SKY_OFFSET},
                "minecraft:particle_initial_spin": {"rotation": "variable.tilt"},
                "minecraft:particle_lifetime_expression": {"max_lifetime": "math.max(variable.life, 3)"},
                **facing(["math.max(variable.width, 1)", "math.max(variable.size, 8)"], uv(32, 256), "lookat_y"),
                **tint("1.0", "0.93", "0.72", f"variable.alpha * {fade(0.35, 0.35)}"),
            },
        ),
    ]


def all_effects() -> list[tuple[str, dict]]:
    return [*power_flash_effects(), inflow_effect(), trail_effect(), *after_storm_effects()]
