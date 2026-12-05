#!/usr/bin/env python3
"""Partículas del Apagón. Las usa tools/gen_particles.py.

Pegadas a la criatura (el controlador les pone variable.enojado y variable.escala en pre_effect_script):

  apagon_cuerpo   humo negro que se queda en el cuerpo (espacio local: la sigue)
  apagon_estela   humo que se queda atrás en el aire
  apagon_ojo      brillo de cada ojo (en los locators ojo_izq y ojo_der); parpadea con la animación
  apagon_chispas  chispas que le saltan del cuerpo

Del script (MolangVariableMap.setFloat):

  apagon_ojos     ox, oy, oz, size (medio ancho del par), r, g, b, alpha, open (0 cerrados - 1 abiertos), life
                  Entra y sale en 0.08 s: si el script la vuelve a lanzar cada 0.1 s con life = 0.18,
                  una se apaga mientras la otra se prende y la suma (aditiva) queda pareja, sin parpadeo.
  apagon_rafaga   size (tamaño de la nube), count, r, g, b
  apagon_ceniza   count, radius
  apagon_grito    r, g, b
"""
from __future__ import annotations

from gen_particles import AGE, along_velocity, effect, facing, flipbook, once, tint, uv
from part_supercelda import LOCAL, LOOP, SKY_OFFSET, atlas, fade

ANGRY = "(variable.enojado > 0 ? 1 : 0)"
SCALE = "(variable.escala > 0 ? variable.escala : 1)"
SMOKE = flipbook(32, 256, 32, 32, 8)
# Tiene que ir igual que la animación parpadeo (gen_entities.py): ciclo de 3.7 s, ojos cerrados de 2.96 a 3.14 s.
BLINK_CYCLE, BLINK_FROM, BLINK_TO = 3.7, 2.96, 3.14


def by_kind(normal: float, angry: float) -> str:
    return f"(variable.enojado > 0 ? {angry} : {normal})"


def colored(normal: tuple[float, float, float], angry: tuple[float, float, float], alpha: str) -> dict:
    return tint(*(by_kind(n, a) for n, a in zip(normal, angry)), alpha)


def body_effects() -> list[tuple[str, dict]]:
    smoke_fade = fade(0.12, 0.45)
    blink = f"((math.mod(variable.emitter_age, {BLINK_CYCLE}) > {BLINK_FROM} && math.mod(variable.emitter_age, {BLINK_CYCLE}) < {BLINK_TO}) ? 0.08 : 1)"
    return [
        effect(
            "apagon_cuerpo",
            "smoke",
            "particles_blend",
            {
                **LOCAL,
                "minecraft:emitter_rate_steady": {"spawn_rate": f"24 + 14 * {ANGRY}", "max_particles": 70},
                **LOOP,
                "minecraft:emitter_shape_box": {
                    "offset": [0, f"2.3 * {SCALE}", 0],
                    "half_dimensions": [f"0.75 * {SCALE}", f"2.0 * {SCALE}", f"0.75 * {SCALE}"],
                    "direction": "outwards",
                },
                "minecraft:particle_initial_speed": "math.random(0.2, 0.8)",
                "minecraft:particle_initial_spin": {"rotation": "math.random(0, 360)", "rotation_rate": "math.random(-70, 70)"},
                "minecraft:particle_lifetime_expression": {"max_lifetime": "math.random(0.9, 1.6)"},
                "minecraft:particle_motion_dynamic": {"linear_acceleration": [0, 0.9, 0], "linear_drag_coefficient": 1.6},
                **facing([f"(0.55 + {AGE} * 0.9) * {SCALE}"] * 2, SMOKE),
                # Sin luz del mundo: un negro apenas más claro que la niebla, para que se vea la silueta.
                **colored((0.05, 0.05, 0.07), (0.08, 0.02, 0.02), f"0.92 * {smoke_fade}"),
            },
        ),
        effect(
            "apagon_estela",
            "smoke",
            "particles_blend",
            {
                "minecraft:emitter_rate_steady": {"spawn_rate": f"16 + 12 * {ANGRY}", "max_particles": 100},
                **LOOP,
                "minecraft:emitter_shape_box": {
                    "offset": [0, f"1.9 * {SCALE}", 0],
                    "half_dimensions": [f"0.9 * {SCALE}", f"1.7 * {SCALE}", f"0.9 * {SCALE}"],
                },
                "minecraft:particle_initial_speed": 0,
                "minecraft:particle_initial_spin": {"rotation": "math.random(0, 360)", "rotation_rate": "math.random(-30, 30)"},
                "minecraft:particle_lifetime_expression": {"max_lifetime": "math.random(1.8, 3.2)"},
                "minecraft:particle_motion_dynamic": {"linear_acceleration": [0, 0.35, 0], "linear_drag_coefficient": 1.2},
                **facing([f"(0.5 + {AGE} * 1.7) * {SCALE}"] * 2, SMOKE),
                **colored((0.04, 0.04, 0.05), (0.07, 0.015, 0.015), f"0.8 * {fade(0.1, 0.6)}"),
            },
        ),
        effect(
            "apagon_ojo",
            "apagon_ojo",
            "particles_add",
            {
                **LOCAL,
                "minecraft:emitter_rate_steady": {"spawn_rate": 9, "max_particles": 5},
                **LOOP,
                "minecraft:emitter_shape_point": {},
                "minecraft:particle_initial_spin": {"rotation": "math.random(-25, 25)"},
                "minecraft:particle_lifetime_expression": {"max_lifetime": 0.32},
                **facing([f"(0.28 + 0.14 * variable.particle_random_1) * {SCALE}"] * 2, uv(32, 32)),
                **colored((0.7, 0.85, 1.0), (1.0, 0.12, 0.06), f"(0.45 + 0.3 * variable.particle_random_2) * {fade(0.3, 0.4)} * {blink}"),
            },
        ),
        effect(
            "apagon_chispas",
            "spark",
            "particles_add",
            {
                "minecraft:emitter_rate_steady": {"spawn_rate": f"9 + 10 * {ANGRY}", "max_particles": 50},
                **LOOP,
                "minecraft:emitter_shape_box": {
                    "offset": [0, f"2.4 * {SCALE}", 0],
                    "half_dimensions": [f"0.8 * {SCALE}", f"2.0 * {SCALE}", f"0.8 * {SCALE}"],
                    "direction": "outwards",
                },
                "minecraft:particle_initial_speed": "math.random(2, 6.5)",
                "minecraft:particle_lifetime_expression": {"max_lifetime": "math.random(0.25, 0.6)"},
                "minecraft:particle_motion_dynamic": {"linear_acceleration": [0, -9, 0], "linear_drag_coefficient": 2},
                **along_velocity([f"0.17 * (1 - {AGE} * 0.5)", "0.025"], uv(16, 4), 0.05),
                **colored((0.65, 0.82, 1.0), (1.0, 0.3, 0.12), f"1 - math.pow({AGE}, 2)"),
            },
        ),
    ]


def script_effects() -> list[tuple[str, dict]]:
    quick = "math.clamp(variable.particle_age / 0.08, 0, 1) * math.clamp((variable.particle_lifetime - variable.particle_age) / 0.08, 0, 1)"
    size = "math.max(variable.size, 0.05)"
    cloud = "math.max(variable.size, 0.5)"
    return [
        effect(
            "apagon_ojos",
            "apagon_ojos",
            "particles_add",
            {
                **once(),
                "minecraft:emitter_shape_point": {"offset": SKY_OFFSET},
                "minecraft:particle_lifetime_expression": {"max_lifetime": "math.max(variable.life, 0.05)"},
                # El alto se achica con "open": así se entrecierran y se cierran.
                **facing([size, f"{size} * 0.5 * math.clamp(variable.open, 0, 1)"], uv(128, 64)),
                **tint("variable.r", "variable.g", "variable.b", f"variable.alpha * {quick}"),
            },
        ),
        effect(
            "apagon_rafaga",
            "smoke",
            "particles_blend",
            {
                **once("math.max(variable.count, 6)", 0.1),
                "minecraft:emitter_shape_sphere": {"radius": f"{cloud} * 0.4", "direction": "outwards"},
                "minecraft:particle_initial_speed": f"math.random(1.5, 4.5) * {cloud}",
                "minecraft:particle_initial_spin": {"rotation": "math.random(0, 360)", "rotation_rate": "math.random(-90, 90)"},
                "minecraft:particle_lifetime_expression": {"max_lifetime": "math.random(1.2, 2.2)"},
                "minecraft:particle_motion_dynamic": {"linear_acceleration": [0, 0.5, 0], "linear_drag_coefficient": 2.2},
                **facing([f"(0.4 + {AGE} * 1.4) * {cloud}"] * 2, SMOKE),
                **tint("variable.r", "variable.g", "variable.b", f"0.9 * {fade(0.08, 0.6)}"),
            },
        ),
        effect(
            "apagon_ceniza",
            "hoja",
            "particles_alpha",
            {
                **once("math.max(variable.count, 1)"),
                "minecraft:emitter_shape_sphere": {"radius": "math.max(variable.radius, 2)"},
                "minecraft:particle_initial_speed": "math.random(0.1, 0.4)",
                "minecraft:particle_initial_spin": {"rotation": "math.random(0, 360)", "rotation_rate": "math.random(-120, 120)"},
                "minecraft:particle_lifetime_expression": {"max_lifetime": "math.random(3, 5.5)"},
                "minecraft:particle_motion_dynamic": {
                    "linear_acceleration": [
                        "math.sin(variable.particle_age * 140 + variable.particle_random_1 * 360) * 0.5",
                        "-0.25 + math.cos(variable.particle_age * 110 + variable.particle_random_3 * 360) * 0.3",
                        "math.cos(variable.particle_age * 125 + variable.particle_random_2 * 360) * 0.5",
                    ],
                    "linear_drag_coefficient": 1.2,
                },
                **facing(["0.035 + 0.03 * variable.particle_random_2"] * 2, atlas(32, 8, 8, "math.floor(variable.particle_random_4 * 4) * 8")),
                # Sin luz del mundo: gris oscuro que apenas se distingue en lo negro.
                **tint("0.17", "0.16", "0.155", f"0.9 * {fade(0.15, 0.25)}"),
            },
        ),
        effect(
            "apagon_grito",
            "spark",
            "particles_add",
            {
                **once("40", 0.15),
                "minecraft:emitter_shape_sphere": {"radius": 0.6, "surface_only": True, "direction": "outwards"},
                "minecraft:particle_initial_speed": "math.random(9, 18)",
                "minecraft:particle_lifetime_expression": {"max_lifetime": "math.random(0.35, 0.8)"},
                "minecraft:particle_motion_dynamic": {"linear_drag_coefficient": 3},
                **along_velocity([f"0.5 * (1 - {AGE} * 0.6)", "0.04"], uv(16, 4), 0.05),
                **tint("variable.r", "variable.g", "variable.b", f"1 - math.pow({AGE}, 1.5)"),
            },
        ),
    ]


def all_effects() -> list[tuple[str, dict]]:
    return [*body_effects(), *script_effects()]
