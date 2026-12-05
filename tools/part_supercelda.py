#!/usr/bin/env python3
"""Partículas de la supercelda (v2): cielo, llovizna, granizo, hojas, tornado, escombros y líder del rayo.

Las usa tools/gen_particles.py. Variables que pone el script (MolangVariableMap.setFloat):

  Cielo (nube_bola, nube_base, cortina):
    ox, oy, oz   desplazamiento del racimo respecto al emisor (para llevar las nubes más lejos)
    spread       medio ancho del racimo · count cuántas piezas · size medio tamaño de cada pieza
    shade        gris de la nube al nacer (0 negro, 1 blanco) · alpha opacidad máxima
    life         segundos de vida · wx, wz dirección del viento (unitaria) · ws velocidad de deriva
  nube_brillo: ox, oy, oz, size
  llovizna, granizo: count, radius, wx, wz
  hoja, pasto: r, g, b (color 0-1), wx, wz, power (fuerza del viento 0.3-1.6), count
  escombro_choque: count, k (color de los pedacitos: 0 madera, 1 tierra, 2 piedra, 3 hojas)
  lider: dx, dy, dz, len, alpha, life (igual que rayo_nucleo)

  Huracán (v3):
    lluvia_furia: count, radius, wx, wz (viento ya multiplicado por lo inclinado)
    rafaga_lluvia: spread, count, size (medio alto), alpha, life, wx, wz (unitaria), ws (bloques/s)
    rocio: count, spread, alpha, wx, wz (unitaria), ws (bloques/s)
  Techo y jirones (v3): techo_nube, jiron: ox, oy, oz, spread, count, size, r, g, b, alpha, life, wx, wz, ws
  Suelo (v3): charco: radius, life · charco_onda: radius, life, rate (ondas por segundo) · vidrio_trozos: count
    granizo: size (1 normal, ~1.8 granizo grande)
  Impacto del rayo (v3):
    marca: size (medio ancho), life (segundos) · vapor: count, wx, wz
    terrones: count, radius, power, mix (1 = todo el atlas: astillas, pasto, tablas, ladrillo...), ox, oy, oz
  Toque del tornado (v3), todas con ox, oy, oz (emisor cerca del jugador, efecto donde tocó):
    onda_polvo: count, power (velocidad), rise (cuánto sube), size, life
    grietas: count, radius, size, life · columna_polvo: count, size · destello_polvo: size

Las partículas pegadas al tornado (tornado_polvo, tornado_polvo_inicio, tornado_escombros,
tornado_hilos y, en la v3, remolino_suelo, nube_polvo, relampago_nube, jirones_tornado) reciben del
controlador de animación variable.escala (tamaño del tornado; están medidas para ~1.1) y
variable.detalle (0 Baja). Giran en contra de las manecillas del reloj vistas desde arriba (como el
modelo y las fuerzas del servidor).
"""
from __future__ import annotations

from gen_particles import AGE, along_velocity, effect, facing, gradient, once, tint, uv

LIGHT = {"minecraft:particle_appearance_lighting": {}}
LOCAL = {"minecraft:emitter_local_space": {"position": True, "rotation": False}}
LOOP = {"minecraft:emitter_lifetime_looping": {"active_time": 1}}
SKY_OFFSET = ["variable.ox", "variable.oy", "variable.oz"]
SPREAD = "math.max(variable.spread, 1)"
# Dirección de la deriva: el 0.0001 evita un vector nulo si el viento no viene en las variables.
DRIFT = ["variable.wx", 0.0001, "variable.wz"]


def fade(fade_in: float, fade_out: float) -> str:
    return f"math.clamp({AGE} / {fade_in}, 0, 1) * math.clamp((1 - {AGE}) / {fade_out}, 0, 1)"


def shrink_at_end(part: float = 0.15) -> str:
    return f"math.clamp((1 - {AGE}) / {part}, 0, 1)"


def atlas(w: int, h: int, cell: int, columns: str, rows: str = "0") -> dict:
    return {"texture_width": w, "texture_height": h, "uv": [columns, rows], "uv_size": [cell, cell]}


def spin_ccw(base: int, extra: int) -> str:
    """Ángulo (grados) que gira en contra de las manecillas vistas desde arriba: x=cos, z=sin, va bajando."""
    return f"(variable.particle_random_1 * 360 - variable.particle_age * ({base} + variable.particle_random_2 * {extra}))"


def orbit(radius: str, height: str, angle: str) -> list[str]:
    return [f"({radius}) * math.cos({angle})", height, f"({radius}) * math.sin({angle})"]


# ----------------------------------------------------------------------------- cielo


def sky_piece(name: str, texture: str, uv_block: dict, size: str, mode: str, shade_mul: float, spin: dict) -> tuple[str, dict]:
    return effect(
        name,
        texture,
        "particles_blend",
        {
            **once("math.max(variable.count, 1)"),
            "minecraft:emitter_shape_box": {
                "offset": SKY_OFFSET,
                "half_dimensions": [SPREAD, f"{SPREAD} * 0.22", SPREAD],
                "direction": DRIFT,
            },
            "minecraft:particle_initial_speed": "variable.ws",
            "minecraft:particle_initial_spin": spin,
            "minecraft:particle_lifetime_expression": {"max_lifetime": "math.max(variable.life, 4) * math.random(0.85, 1.15)"},
            "minecraft:particle_motion_dynamic": {},
            **facing([size, size], uv_block, mode),
            **tint(
                f"variable.shade * {shade_mul}",
                f"variable.shade * {shade_mul}",
                f"math.min(1, variable.shade * {shade_mul} * 1.04 + 0.02)",
                f"variable.alpha * {fade(0.12, 0.2)}",
            ),
            **LIGHT,
        },
    )


def sky_effects() -> list[tuple[str, dict]]:
    grow = f"(0.85 + 0.15 * math.min(1, {AGE} * 6))"
    return [
        sky_piece(
            "nube_bola",
            "nube_bola",
            atlas(256, 256, 128, "math.floor(variable.particle_random_2 * 2) * 128", "math.floor(variable.particle_random_4 * 2) * 128"),
            f"math.max(variable.size, 2) * (0.7 + 0.6 * variable.particle_random_1) * {grow}",
            "lookat_xyz",
            1.0,
            {"rotation": "math.random(-12, 12)", "rotation_rate": "math.random(-0.8, 0.8)"},
        ),
        sky_piece(
            "nube_base",
            "nube_base",
            uv(128, 128),
            f"math.max(variable.size, 2) * (1.2 + 0.5 * variable.particle_random_1) * {grow}",
            "emitter_transform_xz",
            0.82,
            {"rotation": "math.random(0, 360)", "rotation_rate": "math.random(-0.6, 0.6)"},
        ),
        effect(
            "nube_brillo",
            "glow",
            "particles_add",
            {
                **once(),
                "minecraft:emitter_shape_point": {"offset": SKY_OFFSET},
                "minecraft:particle_lifetime_expression": {"max_lifetime": "math.random(0.35, 0.6)"},
                **facing([f"math.max(variable.size, 6) * (1 + {AGE} * 0.35)"] * 2, uv(32, 32)),
                **tint("0.72", "0.8", "1.0", f"0.85 * math.pow(1 - {AGE}, 1.4) * (0.55 + 0.45 * math.random(0, 1))"),
            },
        ),
        effect(
            "cortina",
            "cortina",
            "particles_blend",
            {
                **once("math.max(variable.count, 1)"),
                "minecraft:emitter_shape_box": {"offset": SKY_OFFSET, "half_dimensions": [SPREAD, 0, SPREAD], "direction": DRIFT},
                "minecraft:particle_initial_speed": "variable.ws",
                "minecraft:particle_lifetime_expression": {"max_lifetime": "math.max(variable.life, 2) * math.random(0.8, 1.2)"},
                "minecraft:particle_motion_dynamic": {},
                **facing(
                    ["math.max(variable.size, 4) * (0.3 + 0.12 * variable.particle_random_1)", "math.max(variable.size, 4)"],
                    uv(64, 256),
                    "lookat_y",
                ),
                **tint(
                    "0.55 + 0.35 * variable.shade",
                    "0.58 + 0.35 * variable.shade",
                    "0.64 + 0.33 * variable.shade",
                    f"variable.alpha * {fade(0.25, 0.3)}",
                ),
                **LIGHT,
            },
        ),
    ]


# ----------------------------------------------------------------------------- lluvia, granizo, hojas


def weather_effects() -> list[tuple[str, dict]]:
    wind_push = "math.clamp(variable.power, 0.3, 1.6)"
    leaf = f"0.075 * {shrink_at_end()}"
    return [
        effect(
            "llovizna",
            "rain",
            "particles_blend",
            {
                **once("math.max(variable.count, 1)"),
                "minecraft:emitter_shape_box": {
                    "half_dimensions": ["math.max(variable.radius, 4)", 0.5, "math.max(variable.radius, 4)"],
                    "direction": ["variable.wx * 0.5", -1, "variable.wz * 0.5"],
                },
                "minecraft:particle_initial_speed": "math.random(6.5, 9)",
                "minecraft:particle_lifetime_expression": {"max_lifetime": 3.2},
                "minecraft:particle_motion_dynamic": {},
                "minecraft:particle_motion_collision": {"collision_radius": 0.05, "expire_on_contact": True},
                **along_velocity([0.13, 0.007], uv(32, 4), 0.01),
                **tint("0.74", "0.79", "0.88", "0.4"),
                **LIGHT,
            },
        ),
        effect(
            "salpicadura",
            "salpicadura",
            "particles_blend",
            {
                # La emite la lluvia al chocar (evento de tipo "particle"): un solo emisor manual que no se acaba.
                "minecraft:emitter_rate_manual": {"max_particles": 160},
                "minecraft:emitter_lifetime_expression": {"activation_expression": 1, "expiration_expression": 0},
                "minecraft:emitter_shape_point": {},
                "minecraft:particle_lifetime_expression": {"max_lifetime": "math.random(0.25, 0.4)"},
                **facing([f"0.09 + {AGE} * 0.12"] * 2, uv(16, 16), "lookat_y"),
                **tint("0.82", "0.87", "0.95", f"0.75 * (1 - {AGE})"),
                **LIGHT,
            },
        ),
        effect(
            # size: 1 normal, ~1.8 granizo grande (cae más rápido). Una de cada ~8 piedras se queda
            # en el suelo 20-40 s antes de derretirse (sin costo de script).
            "granizo",
            "granizo",
            "particles_alpha",
            {
                **once("math.max(variable.count, 1)"),
                "minecraft:emitter_shape_box": {
                    "half_dimensions": ["math.max(variable.radius, 4)", 0.5, "math.max(variable.radius, 4)"],
                    "direction": ["variable.wx * 0.25", -1, "variable.wz * 0.25"],
                },
                "minecraft:particle_initial_speed": "math.random(17, 23) * (0.85 + 0.15 * math.max(variable.size, 1))",
                "minecraft:particle_initial_spin": {"rotation": "math.random(0, 360)", "rotation_rate": "math.random(-300, 300)"},
                "minecraft:particle_lifetime_expression": {
                    "max_lifetime": "variable.particle_random_4 < 0.12 ? math.random(20, 40) : math.random(3, 4.5)"
                },
                "minecraft:particle_motion_dynamic": {"linear_acceleration": [0, -22, 0], "linear_drag_coefficient": 0.15},
                "minecraft:particle_motion_collision": {
                    "collision_radius": 0.07,
                    "coefficient_of_restitution": 0.42,
                    "collision_drag": 5,
                    # Solo el primer golpe (rápido) lo despedaza; los rebotes ya van lentos.
                    "events": [{"event": "rompe", "min_speed": 10}],
                },
                **facing(
                    [f"(0.05 + 0.035 * variable.particle_random_1) * math.max(variable.size, 1) * {shrink_at_end(0.1)}"] * 2,
                    atlas(16, 8, 8, "math.floor(variable.particle_random_2 * 2) * 8"),
                ),
                **LIGHT,
            },
            events={"rompe": {"particle_effect": {"effect": "desastres:granizo_trozo", "type": "emitter"}}},
        ),
        effect(
            "granizo_trozo",
            "hielo",
            "particles_alpha",
            {
                **once("3"),
                "minecraft:emitter_shape_point": {
                    "offset": [0, 0.05, 0],
                    "direction": ["math.random(-1, 1)", "math.random(0.8, 1.6)", "math.random(-1, 1)"],
                },
                "minecraft:particle_initial_speed": "math.random(1.8, 3.5)",
                "minecraft:particle_lifetime_expression": {"max_lifetime": "math.random(0.35, 0.65)"},
                "minecraft:particle_motion_dynamic": {"linear_acceleration": [0, -16, 0]},
                "minecraft:particle_motion_collision": {"collision_radius": 0.03, "coefficient_of_restitution": 0.3, "collision_drag": 4},
                **facing(["0.025 + 0.015 * variable.particle_random_1"] * 2, uv(8, 8)),
                **LIGHT,
            },
        ),
        effect(
            "hoja",
            "hoja",
            "particles_alpha",
            {
                **once("math.max(variable.count, 1)"),
                "minecraft:emitter_shape_box": {
                    "half_dimensions": [0.5, 0.5, 0.5],
                    "direction": ["variable.wx", "math.random(0.1, 0.6)", "variable.wz"],
                },
                "minecraft:particle_initial_speed": f"math.random(1.5, 4) * {wind_push}",
                "minecraft:particle_initial_spin": {"rotation": "math.random(0, 360)", "rotation_rate": "math.random(-420, 420)"},
                "minecraft:particle_lifetime_expression": {"max_lifetime": "math.random(3.5, 6)"},
                "minecraft:particle_motion_dynamic": {
                    "linear_acceleration": [
                        f"variable.wx * 5 * {wind_push} + math.sin(variable.particle_age * 230 + variable.particle_random_1 * 360) * 2.4",
                        "-1.4 + math.cos(variable.particle_age * 180 + variable.particle_random_3 * 360) * 1.8",
                        f"variable.wz * 5 * {wind_push} + math.cos(variable.particle_age * 210 + variable.particle_random_2 * 360) * 2.4",
                    ],
                    "linear_drag_coefficient": 0.9,
                },
                "minecraft:particle_motion_collision": {"collision_radius": 0.05, "coefficient_of_restitution": 0.1, "collision_drag": 6},
                **facing(
                    # El ancho late con un coseno: la hoja da vueltas en el aire.
                    [
                        f"{leaf} * (0.3 + 0.7 * math.abs(math.cos(variable.particle_age * 320 + variable.particle_random_2 * 360)))",
                        leaf,
                    ],
                    atlas(32, 8, 8, "math.floor(variable.particle_random_4 * 4) * 8"),
                ),
                **tint("variable.r", "variable.g", "variable.b", "1"),
                **LIGHT,
            },
        ),
        effect(
            "pasto",
            "pasto",
            "particles_alpha",
            {
                **once("math.max(variable.count, 1)"),
                "minecraft:emitter_shape_box": {"half_dimensions": [1.5, 0.1, 1.5], "direction": ["variable.wx", 0.5, "variable.wz"]},
                "minecraft:particle_initial_speed": f"math.random(1, 3) * {wind_push}",
                "minecraft:particle_initial_spin": {"rotation": "math.random(0, 360)", "rotation_rate": "math.random(-500, 500)"},
                "minecraft:particle_lifetime_expression": {"max_lifetime": "math.random(1.2, 2.4)"},
                "minecraft:particle_motion_dynamic": {
                    "linear_acceleration": [
                        f"variable.wx * 4 * {wind_push} + math.sin(variable.particle_age * 260 + variable.particle_random_1 * 360) * 1.6",
                        -3.5,
                        f"variable.wz * 4 * {wind_push} + math.cos(variable.particle_age * 240 + variable.particle_random_2 * 360) * 1.6",
                    ],
                    "linear_drag_coefficient": 1.0,
                },
                "minecraft:particle_motion_collision": {"collision_radius": 0.04, "coefficient_of_restitution": 0.1, "collision_drag": 6},
                **facing([f"0.05 * {shrink_at_end()}"] * 2, atlas(16, 8, 8, "math.floor(variable.particle_random_4 * 2) * 8")),
                **tint("variable.r", "variable.g", "variable.b", "1"),
                **LIGHT,
            },
        ),
    ]


# ----------------------------------------------------------------------------- tornado


def dust_colors(alpha: float) -> dict:
    return gradient(
        {
            "0.0": [0.46, 0.41, 0.35, 0.0],
            "0.15": [0.43, 0.38, 0.32, alpha],
            "0.7": [0.41, 0.37, 0.32, alpha * 0.72],
            "1.0": [0.4, 0.37, 0.33, 0.0],
        }
    )


# Tamaño del tornado relativo al que se usó para medir las partículas (~1.1); lo pone el
# pre_effect_script del controlador (variable.escala = q.property('desastres:escala')).
ESC = "(variable.escala > 0 ? variable.escala / 1.1 : 1)"
# Detalle del modelo (0 Baja): algunas capas solo salen de Normal para arriba.
DETAILED = "(variable.detalle > 0 ? 1 : 0)"


def tornado_effects() -> list[tuple[str, dict]]:
    r4 = "variable.particle_random_4"
    r3 = "variable.particle_random_3"
    age = "variable.particle_age"
    debris_h = f"{ESC} * math.max(0.2, {age} * (2.5 + {r4} * 6) - {age} * {age} * (0.7 + variable.particle_random_2 * 0.6))"
    wisp_h = f"({age} * (5 + {r4} * 4))"
    return [
        effect(
            "tornado_polvo",
            "polvo",
            "particles_blend",
            {
                **LOCAL,
                "minecraft:emitter_rate_steady": {"spawn_rate": 34, "max_particles": 130},
                **LOOP,
                "minecraft:emitter_shape_point": {},
                "minecraft:particle_lifetime_expression": {"max_lifetime": "math.random(2.2, 3.4)"},
                "minecraft:particle_motion_parametric": {
                    "relative_position": orbit(
                        f"(3.4 + {r3} * 2.6 + {age} * 1.3) * {ESC}",
                        f"{age} * (0.5 + {r4} * 1.4) * {ESC}",
                        spin_ccw(170, 90),
                    ),
                    "rotation": f"variable.particle_random_2 * 360 + {age} * 25",
                },
                **facing([f"(1.1 + {AGE} * 1.9) * {ESC}"] * 2, uv(64, 64)),
                **dust_colors(0.62),
                **LIGHT,
            },
        ),
        effect(
            "tornado_polvo_inicio",
            "polvo",
            "particles_blend",
            {
                **LOCAL,
                "minecraft:emitter_rate_steady": {"spawn_rate": 30, "max_particles": 110},
                **LOOP,
                "minecraft:emitter_shape_point": {},
                "minecraft:particle_lifetime_expression": {"max_lifetime": "math.random(2.0, 3.0)"},
                "minecraft:particle_motion_parametric": {
                    "relative_position": orbit(
                        f"math.max(1.5, 4.5 + {r3} * 5 - {age} * 2.2) * {ESC}",
                        f"{age} * (0.8 + {r4} * 2.2) * {ESC}",
                        spin_ccw(110, 70),
                    ),
                    "rotation": f"variable.particle_random_2 * 360 + {age} * 20",
                },
                **facing([f"(1.0 + {AGE} * 2.2) * {ESC}"] * 2, uv(64, 64)),
                **dust_colors(0.5),
                **LIGHT,
            },
        ),
        effect(
            "tornado_escombros",
            "escombros",
            "particles_alpha",
            {
                **LOCAL,
                "minecraft:emitter_rate_steady": {"spawn_rate": 26, "max_particles": 120},
                **LOOP,
                "minecraft:emitter_shape_point": {},
                "minecraft:particle_lifetime_expression": {"max_lifetime": "math.random(2.5, 4.5)"},
                "minecraft:particle_motion_parametric": {
                    "relative_position": orbit(
                        f"(2.6 + {r3} * 2.4 + {age} * (0.5 + {r4} * 0.9)) * {ESC}",
                        debris_h,
                        spin_ccw(230, 140),
                    ),
                    "rotation": f"variable.particle_random_1 * 360 + {age} * (300 + variable.particle_random_2 * 400)",
                },
                **facing(
                    [f"(0.12 + variable.particle_random_1 * 0.24) * {ESC}"] * 2,
                    atlas(64, 8, 8, "math.floor(variable.particle_random_2 * 8) * 8"),
                ),
                **LIGHT,
            },
        ),
        effect(
            "tornado_hilos",
            "hilo",
            "particles_blend",
            {
                **LOCAL,
                "minecraft:emitter_rate_steady": {"spawn_rate": 10, "max_particles": 50},
                **LOOP,
                "minecraft:emitter_shape_point": {},
                "minecraft:particle_lifetime_expression": {"max_lifetime": "math.random(3, 5)"},
                "minecraft:particle_motion_parametric": {
                    # Suben pegados a la pared del embudo (radio 3.2 abajo a 12 arriba, como el modelo).
                    "relative_position": orbit(
                        f"(3.2 + 8.8 * math.pow(math.min({wisp_h}, 52) / 52, 1.6)) * 1.04 * {ESC}",
                        f"{wisp_h} * {ESC}",
                        spin_ccw(140, 60),
                    ),
                },
                **facing([f"0.55 * {ESC}", f"2.0 * {ESC}"], uv(32, 64), "lookat_y"),
                **tint("0.74", "0.75", "0.77", f"0.32 * {fade(0.2, 0.3)}"),
                **LIGHT,
            },
        ),
        effect(
            # Polvo que entra en espiral por el suelo hacia la base.
            "remolino_suelo",
            "polvo",
            "particles_blend",
            {
                **LOCAL,
                "minecraft:emitter_rate_steady": {"spawn_rate": f"18 * {DETAILED}", "max_particles": 80},
                **LOOP,
                "minecraft:emitter_shape_point": {},
                "minecraft:particle_lifetime_expression": {"max_lifetime": "math.random(1.6, 2.4)"},
                "minecraft:particle_motion_parametric": {
                    "relative_position": orbit(
                        f"math.max(2.5, 15 + {r3} * 3 - {age} * 6) * {ESC}",
                        f"0.25 + {age} * 0.35",
                        spin_ccw(140, 80),
                    ),
                    "rotation": f"variable.particle_random_2 * 360 + {age} * 40",
                },
                **facing([f"(0.8 + {AGE} * 1.2) * {ESC}"] * 2, uv(64, 64)),
                **dust_colors(0.45),
                **LIGHT,
            },
        ),
        effect(
            # Nube de polvo y escombro que gira y sube alrededor de la base.
            "nube_polvo",
            "polvo",
            "particles_blend",
            {
                **LOCAL,
                "minecraft:emitter_rate_steady": {"spawn_rate": 22, "max_particles": 120},
                **LOOP,
                "minecraft:emitter_shape_point": {},
                "minecraft:particle_lifetime_expression": {"max_lifetime": "math.random(2.5, 3.8)"},
                "minecraft:particle_motion_parametric": {
                    "relative_position": orbit(
                        f"(4.2 + {r3} * 3.5 + {age} * 1.4) * {ESC}",
                        f"{age} * (1.2 + {r4} * 2.6) * {ESC}",
                        spin_ccw(120, 60),
                    ),
                    "rotation": f"variable.particle_random_2 * 360 + {age} * 15",
                },
                **facing([f"(2.2 + {AGE} * 3.6) * {ESC}"] * 2, uv(64, 64)),
                **dust_colors(0.55),
                **LIGHT,
            },
        ),
        effect(
            # Relámpagos dentro de la nube del tornado: destellos cortos que parpadean.
            "relampago_nube",
            "polvo",
            "particles_add",
            {
                **LOCAL,
                "minecraft:emitter_rate_steady": {"spawn_rate": f"1.4 * {DETAILED}", "max_particles": 6},
                **LOOP,
                "minecraft:emitter_shape_point": {},
                "minecraft:particle_lifetime_expression": {"max_lifetime": "math.random(0.1, 0.28)"},
                "minecraft:particle_motion_parametric": {
                    "relative_position": [
                        f"(variable.particle_random_1 * 2 - 1) * 10 * {ESC}",
                        f"(46 + variable.particle_random_2 * 7) * {ESC}",
                        f"({r3} * 2 - 1) * 10 * {ESC}",
                    ],
                },
                **facing([f"(6 + {r4} * 8) * {ESC}"] * 2, uv(64, 64)),
                **tint(
                    "0.72",
                    "0.82",
                    "1.0",
                    "math.mod(math.floor(variable.particle_age * 40), 2) == 0 ? 0.9 : 0.35",
                ),
            },
        ),
        effect(
            # Jirones que giran rápido alrededor de la nube pared.
            "jirones_tornado",
            "polvo",
            "particles_blend",
            {
                **LOCAL,
                "minecraft:emitter_rate_steady": {"spawn_rate": f"9 * {DETAILED}", "max_particles": 60},
                **LOOP,
                "minecraft:emitter_shape_point": {},
                "minecraft:particle_lifetime_expression": {"max_lifetime": "math.random(2.5, 4)"},
                "minecraft:particle_motion_parametric": {
                    "relative_position": orbit(
                        f"(14 + {r3} * 7) * {ESC}",
                        f"(43 + {r4} * 6 + {age} * 0.8) * {ESC}",
                        spin_ccw(75, 45),
                    ),
                    "rotation": f"variable.particle_random_2 * 360",
                },
                **facing([f"(5 + variable.particle_random_1 * 4) * {ESC}", f"(2 + variable.particle_random_2 * 1.5) * {ESC}"], uv(64, 64)),
                **tint("0.33", "0.35", "0.38", f"0.7 * {fade(0.15, 0.3)}"),
                **LIGHT,
            },
        ),
        effect(
            "escombro_choque",
            "escombros",
            "particles_alpha",
            {
                **once("math.max(variable.count, 8)"),
                "minecraft:emitter_shape_sphere": {
                    "radius": 0.3,
                    "direction": ["math.random(-1, 1)", "math.random(0.4, 1.3)", "math.random(-1, 1)"],
                },
                "minecraft:particle_initial_speed": "math.random(2.5, 6)",
                "minecraft:particle_initial_spin": {"rotation": "math.random(0, 360)", "rotation_rate": "math.random(-600, 600)"},
                "minecraft:particle_lifetime_expression": {"max_lifetime": "math.random(0.8, 1.6)"},
                "minecraft:particle_motion_dynamic": {"linear_acceleration": [0, -18, 0], "linear_drag_coefficient": 0.4},
                "minecraft:particle_motion_collision": {"collision_radius": 0.05, "coefficient_of_restitution": 0.25, "collision_drag": 4},
                **facing(
                    [f"(0.06 + variable.particle_random_1 * 0.07) * {shrink_at_end(0.2)}"] * 2,
                    atlas(64, 8, 8, "math.clamp(math.floor(variable.k), 0, 3) * 8"),
                ),
                **LIGHT,
            },
        ),
    ]


# ----------------------------------------------------------------------------- rayo


def leader_effect() -> tuple[str, dict]:
    """Líder escalonado: tramo tenue, delgado y titilante que se dibuja antes de la descarga."""
    return effect(
        "lider",
        "bolt",
        "particles_add",
        {
            **once(),
            "minecraft:emitter_shape_point": {"direction": ["variable.dx", "variable.dy", "variable.dz"]},
            "minecraft:particle_initial_speed": 0.01,
            "minecraft:particle_lifetime_expression": {"max_lifetime": "math.max(variable.life, 0.05)"},
            "minecraft:particle_motion_dynamic": {},
            **along_velocity(["variable.len", "0.03"], uv(32, 8)),
            **tint("0.78", "0.82", "1.0", "math.max(variable.alpha, 0.15) * (0.35 + 0.4 * math.random(0, 1))"),
        },
    )


# ----------------------------------------------------------------------------- techo de nubes y jirones (v3)


def deck_effects() -> list[tuple[str, dict]]:
    color = ["variable.r", "variable.g", "variable.b"]
    return [
        effect(
            # Láminas oscuras y planas arriba de nuestras nubes: tapan las nubes blancas vanilla.
            "techo_nube",
            "nube_base",
            "particles_blend",
            {
                **once("math.max(variable.count, 1)"),
                "minecraft:emitter_shape_box": {
                    "offset": SKY_OFFSET,
                    "half_dimensions": [SPREAD, 0.5, SPREAD],
                    "direction": DRIFT,
                },
                "minecraft:particle_initial_speed": "variable.ws",
                "minecraft:particle_initial_spin": {"rotation": "math.random(0, 360)", "rotation_rate": "math.random(-0.4, 0.4)"},
                "minecraft:particle_lifetime_expression": {"max_lifetime": "math.max(variable.life, 4) * math.random(0.85, 1.15)"},
                "minecraft:particle_motion_dynamic": {},
                **facing(
                    ["math.max(variable.size, 4) * (1 + 0.3 * variable.particle_random_1)"] * 2,
                    uv(128, 128),
                    "emitter_transform_xz",
                ),
                **tint(*color, f"variable.alpha * {fade(0.12, 0.2)}"),
            },
        ),
        effect(
            # Jirones: pedazos de nube bajos y oscuros, estirados, que corren rápido con el viento.
            "jiron",
            "nube_base",
            "particles_blend",
            {
                **once("math.max(variable.count, 1)"),
                "minecraft:emitter_shape_box": {
                    "offset": SKY_OFFSET,
                    "half_dimensions": [SPREAD, 2, SPREAD],
                    "direction": DRIFT,
                },
                "minecraft:particle_initial_speed": "variable.ws * math.random(0.85, 1.2)",
                "minecraft:particle_lifetime_expression": {"max_lifetime": "math.max(variable.life, 4) * math.random(0.85, 1.15)"},
                "minecraft:particle_motion_dynamic": {
                    # Se retuercen un poco al correr.
                    "linear_acceleration": [0, "math.sin(variable.particle_age * 70 + variable.particle_random_3 * 360) * 0.6", 0],
                },
                **along_velocity(
                    [
                        "math.max(variable.size, 2) * (1 + 0.6 * variable.particle_random_1)",
                        "math.max(variable.size, 2) * (0.28 + 0.12 * variable.particle_random_2)",
                    ],
                    uv(128, 128),
                    0.01,
                ),
                **tint(*color, f"variable.alpha * {fade(0.15, 0.25)}"),
            },
        ),
    ]


# ----------------------------------------------------------------------------- suelo mojado y vidrios (v3)


def ground_effects() -> list[tuple[str, dict]]:
    return [
        effect(
            # Mancha de agua del charco: plana, oscura y brillosa; dura `life` segundos.
            "charco",
            "polvo",
            "particles_blend",
            {
                **once(),
                "minecraft:emitter_shape_point": {"offset": [0, 0.02, 0]},
                "minecraft:particle_initial_spin": {"rotation": "math.random(0, 360)"},
                "minecraft:particle_lifetime_expression": {"max_lifetime": "math.max(variable.life, 5)"},
                **facing(
                    ["math.max(variable.radius, 0.5) * (1.1 + 0.2 * variable.particle_random_1)"] * 2,
                    uv(64, 64),
                    "emitter_transform_xz",
                ),
                **tint("0.3", "0.36", "0.45", f"0.55 * {fade(0.08, 0.25)}"),
                **LIGHT,
            },
        ),
        effect(
            # Ondas del charco: anillitos que se abren donde caen las gotas, mientras dura el charco.
            "charco_onda",
            "ring",
            "particles_blend",
            {
                "minecraft:emitter_rate_steady": {"spawn_rate": "math.max(variable.rate, 1)", "max_particles": 12},
                "minecraft:emitter_lifetime_once": {"active_time": "math.max(variable.life, 5) * 0.9"},
                "minecraft:emitter_shape_disc": {
                    "offset": [0, 0.04, 0],
                    "radius": "math.max(variable.radius, 0.5) * 0.85",
                    "plane_normal": [0, 1, 0],
                },
                "minecraft:particle_lifetime_expression": {"max_lifetime": "math.random(0.45, 0.7)"},
                **facing([f"0.05 + {AGE} * (0.22 + 0.12 * variable.particle_random_1)"] * 2, uv(64, 64), "emitter_transform_xz"),
                **tint("0.78", "0.84", "0.92", f"0.6 * (1 - {AGE})"),
                **LIGHT,
            },
        ),
        effect(
            # Trozos de vidrio que saltan cuando el granizo grande rompe una ventana.
            "vidrio_trozos",
            "hielo",
            "particles_blend",
            {
                **once("math.max(variable.count, 10)"),
                "minecraft:emitter_shape_box": {
                    "half_dimensions": [0.45, 0.45, 0.45],
                    "direction": ["math.random(-1, 1)", "math.random(0.2, 1.2)", "math.random(-1, 1)"],
                },
                "minecraft:particle_initial_speed": "math.random(1.5, 4)",
                "minecraft:particle_initial_spin": {"rotation": "math.random(0, 360)", "rotation_rate": "math.random(-720, 720)"},
                "minecraft:particle_lifetime_expression": {"max_lifetime": "math.random(1.2, 2.4)"},
                "minecraft:particle_motion_dynamic": {"linear_acceleration": [0, -18, 0], "linear_drag_coefficient": 0.3},
                "minecraft:particle_motion_collision": {"collision_radius": 0.04, "coefficient_of_restitution": 0.25, "collision_drag": 6},
                **facing([f"(0.04 + variable.particle_random_1 * 0.06) * {shrink_at_end(0.2)}"] * 2, uv(8, 8)),
                **tint("0.86", "0.95", "1.0", "0.8"),
                **LIGHT,
            },
        ),
    ]


# ----------------------------------------------------------------------------- impacto del rayo (v3)


def strike_ground_effects() -> list[tuple[str, dict]]:
    age = "variable.particle_age"
    cool = f"math.clamp({age} / 0.9, 0, 1)"
    return [
        effect(
            # Marca quemada: brilla naranja al caer el rayo, se enfría a negro y se borra en unos segundos.
            "marca",
            "polvo",
            "particles_blend",
            {
                **once(),
                "minecraft:emitter_shape_point": {"offset": [0, 0.03, 0]},
                "minecraft:particle_initial_spin": {"rotation": "math.random(0, 360)"},
                "minecraft:particle_lifetime_expression": {"max_lifetime": "math.max(variable.life, 3)"},
                **facing(
                    ["math.max(variable.size, 0.8) * (0.9 + 0.25 * variable.particle_random_1)"] * 2,
                    uv(64, 64),
                    "emitter_transform_xz",
                ),
                **tint(
                    f"math.lerp(1.0, 0.07, {cool})",
                    f"math.lerp(0.42, 0.06, {cool})",
                    f"math.lerp(0.1, 0.05, {cool})",
                    f"0.95 * {fade(0.01, 0.3)}",
                ),
                **LIGHT,
            },
        ),
        effect(
            # Terrones de tierra y piedra que saltan del impacto.
            "terrones",
            "escombros",
            "particles_alpha",
            {
                **once("math.max(variable.count, 6)"),
                "minecraft:emitter_shape_disc": {
                    "offset": SKY_OFFSET,
                    "radius": "math.max(variable.radius, 0.4)",
                    "plane_normal": [0, 1, 0],
                    "direction": ["math.random(-1, 1)", "math.random(1.2, 2.4)", "math.random(-1, 1)"],
                },
                "minecraft:particle_initial_speed": "math.random(4, 8) * math.max(variable.power, 0.5)",
                "minecraft:particle_initial_spin": {"rotation": "math.random(0, 360)", "rotation_rate": "math.random(-720, 720)"},
                "minecraft:particle_lifetime_expression": {"max_lifetime": "math.random(1.2, 2.2)"},
                "minecraft:particle_motion_dynamic": {"linear_acceleration": [0, -20, 0], "linear_drag_coefficient": 0.3},
                "minecraft:particle_motion_collision": {"collision_radius": 0.06, "coefficient_of_restitution": 0.3, "collision_drag": 5},
                **facing(
                    [f"(0.07 + variable.particle_random_1 * 0.09) * {shrink_at_end(0.2)}"] * 2,
                    # Tierra y piedra; con `mix` también astillas y pasto (todo el atlas).
                    atlas(
                        64,
                        8,
                        8,
                        "(variable.mix > 0 ? math.floor(variable.particle_random_2 * 8) : 1 + math.floor(variable.particle_random_2 * 2)) * 8",
                    ),
                ),
                **LIGHT,
            },
        ),
        effect(
            # Vapor: el suelo mojado hierve donde cayó el rayo.
            "vapor",
            "polvo",
            "particles_blend",
            {
                "minecraft:emitter_rate_steady": {"spawn_rate": "math.max(variable.count, 4)", "max_particles": 60},
                "minecraft:emitter_lifetime_once": {"active_time": 1.4},
                "minecraft:emitter_shape_disc": {"radius": 0.9, "plane_normal": [0, 1, 0], "direction": [0, 1, 0]},
                "minecraft:particle_initial_speed": "math.random(0.8, 1.8)",
                "minecraft:particle_initial_spin": {"rotation": "math.random(0, 360)", "rotation_rate": "math.random(-30, 30)"},
                "minecraft:particle_lifetime_expression": {"max_lifetime": "math.random(1.8, 3.0)"},
                "minecraft:particle_motion_dynamic": {
                    "linear_acceleration": ["variable.wx * 0.8", 0.7, "variable.wz * 0.8"],
                    "linear_drag_coefficient": 0.6,
                },
                **facing([f"0.3 + {AGE} * 1.1"] * 2, uv(64, 64)),
                **tint("0.9", "0.92", "0.95", f"0.5 * {fade(0.08, 0.5)}"),
                **LIGHT,
            },
        ),
    ]


# ----------------------------------------------------------------------------- toque del tornado (v3)


def touchdown_effects() -> list[tuple[str, dict]]:
    age = "variable.particle_age"
    r3 = "variable.particle_random_3"
    r4 = "variable.particle_random_4"
    size = "math.max(variable.size, 0.6)"
    return [
        effect(
            # Onda expansiva: anillo de polvo que sale disparado a ras del suelo y se frena de golpe.
            "onda_polvo",
            "polvo",
            "particles_blend",
            {
                **once("math.max(variable.count, 16)"),
                "minecraft:emitter_shape_disc": {
                    "offset": ["variable.ox", "0.4 + variable.oy", "variable.oz"],
                    "radius": f"1.2 * {size}",
                    "plane_normal": [0, 1, 0],
                    "direction": "outwards",
                },
                "minecraft:particle_initial_speed": "math.random(28, 38) * math.max(variable.power, 0.3)",
                "minecraft:particle_initial_spin": {"rotation": "math.random(0, 360)", "rotation_rate": "math.random(-50, 50)"},
                "minecraft:particle_lifetime_expression": {"max_lifetime": "math.max(variable.life, 0.6) * math.random(0.8, 1.2)"},
                "minecraft:particle_motion_dynamic": {"linear_acceleration": [0, "variable.rise", 0], "linear_drag_coefficient": 2.2},
                **facing([f"(1.2 + {AGE} * 2.6) * {size}"] * 2, uv(64, 64)),
                **dust_colors(0.72),
                **LIGHT,
            },
        ),
        effect(
            # Grietas planas en el suelo alrededor del golpe; se borran en los últimos segundos.
            "grietas",
            "grietas",
            "particles_blend",
            {
                **once("math.max(variable.count, 3)"),
                "minecraft:emitter_shape_disc": {
                    "offset": ["variable.ox", "0.04 + variable.oy", "variable.oz"],
                    "radius": "math.max(variable.radius, 1)",
                    "plane_normal": [0, 1, 0],
                },
                "minecraft:particle_initial_spin": {"rotation": "math.random(0, 360)"},
                "minecraft:particle_lifetime_expression": {"max_lifetime": "math.max(variable.life, 4) * math.random(0.85, 1.1)"},
                **facing(
                    ["math.max(variable.size, 1) * (0.7 + 0.6 * variable.particle_random_1)"] * 2,
                    {
                        "texture_width": 128,
                        "texture_height": 128,
                        "uv": ["math.floor(variable.particle_random_2 * 2) * 64", f"math.floor({r3} * 2) * 64"],
                        "uv_size": [64, 64],
                    },
                    "emitter_transform_xz",
                ),
                **tint("1", "1", "1", fade(0.02, 0.3)),
                **LIGHT,
            },
        ),
        effect(
            # Columna de polvo que sube en espiral por el embudo justo al pegar.
            "columna_polvo",
            "polvo",
            "particles_blend",
            {
                "minecraft:emitter_rate_steady": {"spawn_rate": "math.max(variable.count, 12) * 2", "max_particles": 260},
                "minecraft:emitter_lifetime_once": {"active_time": 0.5},
                "minecraft:emitter_shape_point": {},
                "minecraft:particle_lifetime_expression": {"max_lifetime": "math.random(1.8, 2.8)"},
                "minecraft:particle_motion_parametric": {
                    "relative_position": [
                        f"variable.ox + (2.0 + {r3} * 1.6 + {age} * 0.6) * {size} * math.cos({spin_ccw(150, 80)})",
                        f"variable.oy + {age} * (7 + {r4} * 7) - {age} * {age} * 1.2",
                        f"variable.oz + (2.0 + {r3} * 1.6 + {age} * 0.6) * {size} * math.sin({spin_ccw(150, 80)})",
                    ],
                    "rotation": f"variable.particle_random_2 * 360 + {age} * 30",
                },
                **facing([f"(1.0 + {AGE} * 2.5) * {size}"] * 2, uv(64, 64)),
                **dust_colors(0.66),
                **LIGHT,
            },
        ),
        effect(
            # Destello de polvo en la base: se abre de golpe y se apaga en medio segundo.
            "destello_polvo",
            "polvo",
            "particles_blend",
            {
                **once("3"),
                "minecraft:emitter_shape_point": {"offset": ["variable.ox", "1.2 + variable.oy", "variable.oz"]},
                "minecraft:particle_initial_spin": {"rotation": "math.random(0, 360)", "rotation_rate": "math.random(-30, 30)"},
                "minecraft:particle_lifetime_expression": {"max_lifetime": "math.random(0.45, 0.6)"},
                **facing([f"math.max(variable.size, 3) * (0.35 + 0.65 * math.pow({AGE}, 0.4))"] * 2, uv(64, 64)),
                **tint("0.78", "0.7", "0.58", f"0.85 * math.pow(1 - {AGE}, 1.6)"),
            },
        ),
    ]


# ----------------------------------------------------------------------------- huracán (v3)

SHEET_FRAMES = 4


def hurricane_effects() -> list[tuple[str, dict]]:
    return [
        effect(
            # Gotas de huracán: más largas, más rápidas y muy inclinadas; encima de la lluvia normal.
            "lluvia_furia",
            "rain",
            "particles_blend",
            {
                **once("math.max(variable.count, 1)"),
                "minecraft:emitter_shape_box": {
                    "half_dimensions": ["math.max(variable.radius, 4)", 0.5, "math.max(variable.radius, 4)"],
                    "direction": ["variable.wx", -1, "variable.wz"],
                },
                "minecraft:particle_initial_speed": "math.random(27, 34)",
                "minecraft:particle_lifetime_expression": {"max_lifetime": 1.2},
                "minecraft:particle_motion_dynamic": {},
                "minecraft:particle_motion_collision": {
                    "collision_radius": 0.05,
                    "expire_on_contact": True,
                    "events": [{"event": "salpica", "min_speed": 2}],
                },
                **along_velocity(["0.5 + 0.15 * variable.particle_random_1", 0.014], uv(32, 4), 0.01),
                **tint("0.76", "0.81", "0.9", "0.5"),
                **LIGHT,
            },
            events={"salpica": {"particle_effect": {"effect": "desastres:salpicadura", "type": "particle"}}},
        ),
        effect(
            # Cortinas de lluvia que cruzan con el viento: las "olas" del huracán. Las rayitas caen en bucle.
            "rafaga_lluvia",
            "lamina",
            "particles_blend",
            {
                **once("math.max(variable.count, 1)"),
                "minecraft:emitter_shape_box": {"half_dimensions": [SPREAD, 1, SPREAD], "direction": DRIFT},
                "minecraft:particle_initial_speed": "variable.ws * math.random(0.85, 1.15)",
                "minecraft:particle_lifetime_expression": {"max_lifetime": "math.max(variable.life, 2) * math.random(0.85, 1.15)"},
                "minecraft:particle_motion_dynamic": {},
                # Se deshace al chocar con un cerro o una pared (no atraviesa las casas).
                "minecraft:particle_motion_collision": {"collision_radius": 0.4, "expire_on_contact": True},
                "minecraft:particle_appearance_billboard": {
                    "size": [
                        "math.max(variable.size, 4) * (0.7 + 0.3 * variable.particle_random_1)",
                        "math.max(variable.size, 4) * (1 + 0.25 * variable.particle_random_2)",
                    ],
                    "facing_camera_mode": "lookat_y",
                    "uv": {
                        "texture_width": 128,
                        "texture_height": 128 * SHEET_FRAMES,
                        "flipbook": {
                            "base_UV": [0, 0],
                            "size_UV": [128, 128],
                            "step_UV": [0, 128],
                            "frames_per_second": 14,
                            "max_frame": SHEET_FRAMES,
                            "loop": True,
                        },
                    },
                },
                **tint("0.8", "0.83", "0.9", f"variable.alpha * {fade(0.18, 0.3)}"),
                **LIGHT,
            },
        ),
        effect(
            # Rocío: neblina baja que corre pegada al suelo con el viento.
            "rocio",
            "polvo",
            "particles_blend",
            {
                **once("math.max(variable.count, 1)"),
                "minecraft:emitter_shape_box": {"half_dimensions": [SPREAD, 0.35, SPREAD], "direction": DRIFT},
                "minecraft:particle_initial_speed": "variable.ws * math.random(0.75, 1.25)",
                "minecraft:particle_initial_spin": {"rotation": "math.random(0, 360)", "rotation_rate": "math.random(-40, 40)"},
                "minecraft:particle_lifetime_expression": {"max_lifetime": "math.random(1.6, 2.6)"},
                "minecraft:particle_motion_dynamic": {"linear_acceleration": [0, 0.25, 0], "linear_drag_coefficient": 0.2},
                "minecraft:particle_motion_collision": {"collision_radius": 0.2, "expire_on_contact": True},
                **facing([f"(1.1 + 0.9 * variable.particle_random_1) * (1 + {AGE} * 0.6)"] * 2, uv(64, 64)),
                **tint("0.86", "0.88", "0.92", f"variable.alpha * {fade(0.2, 0.4)}"),
                **LIGHT,
            },
        ),
    ]


def all_effects() -> list[tuple[str, dict]]:
    return [
        *sky_effects(),
        *weather_effects(),
        *tornado_effects(),
        *deck_effects(),
        *ground_effects(),
        *strike_ground_effects(),
        *touchdown_effects(),
        *hurricane_effects(),
        leader_effect(),
    ]
