#!/usr/bin/env python3
"""Genera las entidades de la v2: tornado, escombro y aura del Núcleo.

Escribe, en el BP, las entidades de comportamiento y, en el RP, la entidad cliente, las geometrías
(armadas con planos de grosor cero en anillos), animaciones, controladores y render controllers.

Uso: python3 tools/gen_entities.py
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import tex_supercelda as T

ROOT = Path(__file__).resolve().parent.parent
BP = ROOT / "packs" / "BP"
RP = ROOT / "packs" / "RP"

# ----------------------------------------------------------------------------- medidas del tornado
HEIGHT = 52.0  # bloques, del suelo a la base de la nube
SEG_H = 6.0  # alto de cada anillo (se enciman)
SEGMENTS = 11
R_BOTTOM, R_TOP = 3.2, 12.0
OUTER_QUADS = {"alto": 12, "bajo": 8}
INNER_QUADS = {"alto": 6, "bajo": 0}
UV_W = 32


def write(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")


def r3(v: float) -> float:
    return round(v, 3)


def ring_y(j: int) -> float:
    return j * (HEIGHT - SEG_H) / (SEGMENTS - 1)


def ring_r(j: int) -> float:
    t = j / (SEGMENTS - 1)
    return R_BOTTOM + (R_TOP - R_BOTTOM) * t**1.6


def vertical_quad(radius: float, y: float, height: float, angle: float, n: int, uv: list, uv_size: list, overlap: float = 1.18) -> dict:
    """Plano vertical de grosor cero a `radius` del eje, girado `angle` grados (se ve por los dos lados)."""
    w = 2 * math.pi * radius / n * overlap
    face = {"uv": uv, "uv_size": uv_size}
    return {
        "origin": [r3(-w * 8), r3(y * 16), r3(radius * 16)],
        "size": [r3(w * 16), r3(height * 16), 0],
        "pivot": [0, r3(y * 16), 0],
        "rotation": [0, r3(angle), 0],
        "uv": {"north": face, "south": face},
    }


def flat_quad(radius: float, y: float, size: float, angle: float, uv: list, uv_size: list) -> dict:
    """Plano horizontal de grosor cero (se ve desde arriba y desde abajo)."""
    face = {"uv": uv, "uv_size": uv_size}
    return {
        "origin": [r3(-size * 8), r3(y * 16), r3((radius - size / 2) * 16)],
        "size": [r3(size * 16), 0, r3(size * 16)],
        "pivot": [0, r3(y * 16), 0],
        "rotation": [0, r3(angle), 0],
        "uv": {"up": face, "down": face},
    }


def funnel_geometry(detail: str) -> dict:
    n_out, n_in = OUTER_QUADS[detail], INNER_QUADS[detail]
    bones: list[dict] = [
        {"name": "raiz", "pivot": [0, 0, 0]},
        {"name": "embudo", "parent": "raiz", "pivot": [0, r3(HEIGHT * 16), 0]},
    ]
    # Cadena de abajo hacia arriba: cada tramo gira sobre su base, así la punta del embudo se queda
    # fija en el suelo (donde el servidor destruye) y el resto se curva como cuerda.
    for j in range(SEGMENTS):
        y, r = ring_y(j), ring_r(j)
        band = (SEGMENTS - 1 - j) * T.FUNNEL_BAND_H
        parent = "embudo" if j == 0 else f"s{j - 1}"
        bones.append({"name": f"s{j}", "parent": parent, "pivot": [0, r3(y * 16), 0]})
        outer = []
        for i in range(n_out):
            u = (i * T.FUNNEL_W // n_out + j * 37) % (T.FUNNEL_W - UV_W)
            outer.append(vertical_quad(r, y, SEG_H, i * 360 / n_out + j * 13, n_out, [u, band], [UV_W, T.FUNNEL_BAND_H]))
        bones.append({"name": f"g{j}", "parent": f"s{j}", "pivot": [0, r3(y * 16), 0], "cubes": outer})
        inner = []
        for i in range(n_in):
            u = (i * T.FUNNEL_W // max(1, n_in) + 101 + j * 53) % (T.FUNNEL_W - UV_W)
            inner.append(vertical_quad(r * 0.55, y, SEG_H, i * 360 / n_in + 30 + j * 17, n_in, [u, band], [UV_W, T.FUNNEL_BAND_H], 1.25))
        bone = {"name": f"gi{j}", "parent": f"s{j}", "pivot": [0, r3(y * 16), 0]}
        if inner:
            bone["cubes"] = inner
        bones.append(bone)
    ident = "geometry.desastres.tornado_embudo" + ("" if detail == "alto" else "_bajo")
    return {
        "description": {
            "identifier": ident,
            "texture_width": T.FUNNEL_W,
            "texture_height": T.FUNNEL_H,
            "visible_bounds_width": 72,
            "visible_bounds_height": 96,
            "visible_bounds_offset": [0, 44, 0],
        },
        "bones": bones,
    }


def cloud_geometry() -> dict:
    tile = T.CLOUD_TILE
    per_row = T.CLOUD_TEX // tile
    counter = 0

    def next_tile() -> list:
        nonlocal counter
        t = counter % (per_row * per_row)
        counter += 1
        return [(t % per_row) * tile, (t // per_row) * tile]

    disk = [flat_quad(0, HEIGHT + 1.2, 18, 0, next_tile(), [tile, tile])]
    for ring, (radius, count, size, lift) in enumerate(((9, 8, 15, 0.4), (17, 12, 15, 0.0), (25, 14, 13, -0.6))):
        for i in range(count):
            y = HEIGHT + lift + ((i * 7 + ring * 3) % 5) * 0.45
            disk.append(flat_quad(radius, y, size, i * 360 / count + ring * 11, next_tile(), [tile, tile]))
    for i in range(6):  # capa de arriba, más chica, para dar grosor
        disk.append(flat_quad(8, HEIGHT + 4.5 + (i % 3) * 0.6, 12, i * 60 + 20, next_tile(), [tile, tile]))
    collar = []
    for i in range(14):
        collar.append(vertical_quad(12.5, HEIGHT - 4, 6.5, i * 360 / 14, 14, next_tile(), [tile, tile], 1.3))
    for i in range(10):
        collar.append(vertical_quad(7.5, HEIGHT - 6.5, 5, i * 36 + 9, 10, next_tile(), [tile, tile], 1.3))
    return {
        "description": {
            "identifier": "geometry.desastres.tornado_nube",
            "texture_width": T.CLOUD_TEX,
            "texture_height": T.CLOUD_TEX,
            "visible_bounds_width": 96,
            "visible_bounds_height": 110,
            "visible_bounds_offset": [0, 50, 0],
        },
        "bones": [
            {"name": "raiz", "pivot": [0, 0, 0]},
            {"name": "nube", "parent": "raiz", "pivot": [0, r3(HEIGHT * 16), 0]},
            {"name": "nube_disco", "parent": "nube", "pivot": [0, r3(HEIGHT * 16), 0], "cubes": disk},
            {"name": "nube_collar", "parent": "nube", "pivot": [0, r3(HEIGHT * 16), 0], "cubes": collar},
        ],
    }


def debris_geometry() -> dict:
    face = {"uv": [0, 0], "uv_size": [16, 16]}
    return {
        "description": {
            "identifier": "geometry.desastres.escombro",
            "texture_width": 16,
            "texture_height": 16,
            "visible_bounds_width": 2,
            "visible_bounds_height": 2,
            "visible_bounds_offset": [0, 0.5, 0],
        },
        "bones": [
            {
                "name": "cubo",
                "pivot": [0, 4, 0],
                "cubes": [{"origin": [-4, 0, -4], "size": [8, 8, 8], "uv": {f: face for f in ("north", "south", "east", "west", "up", "down")}}],
            }
        ],
    }


def aura_geometry() -> dict:
    ring = {"uv": [0, 0], "uv_size": [64, 64]}
    beam = {"uv": [0, 64], "uv_size": [64, 64]}

    def flat(name: str, y: float, size: float) -> dict:
        return {
            "name": name,
            "parent": "raiz",
            "pivot": [0, y, 0],
            "cubes": [{"origin": [-size / 2, y, -size / 2], "size": [size, 0, size], "uv": {"up": ring, "down": ring}}],
        }

    return {
        "description": {
            "identifier": "geometry.desastres.aura",
            "texture_width": 64,
            "texture_height": 128,
            "visible_bounds_width": 5,
            "visible_bounds_height": 6,
            "visible_bounds_offset": [0, 2, 0],
        },
        "bones": [
            {"name": "raiz", "pivot": [0, 0, 0]},
            flat("anillo1", 4, 48),
            flat("anillo2", 18, 36),
            flat("anillo3", 30, 56),
            {
                "name": "columna",
                "parent": "raiz",
                "pivot": [0, 0, 0],
                "cubes": [
                    {"origin": [-12, 0, 0], "size": [24, 64, 0], "uv": {"north": beam, "south": beam}},
                    {"origin": [-12, 0, 0], "size": [24, 64, 0], "pivot": [0, 0, 0], "rotation": [0, 90, 0], "uv": {"north": beam, "south": beam}},
                ],
            },
        ],
    }


# ----------------------------------------------------------------------------- animaciones


def tornado_animations() -> dict:
    spin, sway = {}, {}
    last = SEGMENTS - 1
    squash: dict = {}
    for j, peak in enumerate((1.8, 1.4, 1.2)):
        keys = {
            "0.0": [1.0, 1.0, 1.0],
            f"{0.1 + j * 0.03:.2f}": [peak, 1.0, peak],
            "0.32": [r3(1 - (peak - 1) * 0.1), 1.0, r3(1 - (peak - 1) * 0.1)],
            "0.6": [1.0, 1.0, 1.0],
        }
        squash[f"g{j}"] = {"scale": keys}
        squash[f"gi{j}"] = {"scale": keys}
    for j in range(SEGMENTS):
        w = 420 - (420 - 90) * (j / last)
        spin[f"g{j}"] = {"rotation": [0, f"-q.life_time * {w:.0f} - v.semilla * {7 + j}", 0]}
        spin[f"gi{j}"] = {"rotation": [0, f"q.life_time * {w * 0.6:.0f} + {j * 20}", 0]}
        # Onda que recorre el embudo: misma frecuencia en todos los tramos (si no, con el tiempo se
        # alinean y la punta de arriba se va hasta 20 bloques); desfase de 20-32° por tramo.
        sway[f"s{j}"] = {
            "rotation": [
                f"math.sin(q.life_time * 34 + v.semilla + {j * 20}) * 1.5",
                0,
                f"math.cos(q.life_time * 27 + v.semilla * 1.3 + {j * 32}) * 1.5",
            ]
        }
    return {
        "format_version": "1.8.0",
        "animations": {
            "animation.desastres.tornado.girar": {"loop": True, "bones": spin},
            "animation.desastres.tornado.balanceo": {"loop": True, "bones": sway},
            "animation.desastres.tornado.nube_giro": {
                "loop": True,
                "bones": {
                    "nube_disco": {"rotation": [0, "-q.life_time * 18", 0]},
                    "nube_collar": {"rotation": [0, "-q.life_time * 42", 0]},
                },
            },
            "animation.desastres.tornado.oculto": {"loop": True, "bones": {"embudo": {"scale": [0.55, 0.02, 0.55]}}},
            # Baja en 1.5 s (DESCEND_TICKS del servidor).
            "animation.desastres.tornado.bajar": {
                "animation_length": 1.5,
                "loop": "hold_on_last_frame",
                "bones": {
                    "embudo": {
                        "scale": {
                            "0.0": [0.55, 0.02, 0.55],
                            "0.5": [0.62, 0.12, 0.62],
                            "1.0": [0.78, 0.4, 0.78],
                            "1.3": [0.94, 0.8, 0.94],
                            "1.5": [1.0, 1.0, 1.0],
                        }
                    },
                    "nube": {"scale": {"0.0": [0.75, 0.75, 0.75], "0.75": [0.95, 0.95, 0.95], "1.5": [1.0, 1.0, 1.0]}},
                },
            },
            # Al pegar en el suelo la parte de abajo se aplasta hacia afuera y se acomoda (0.6 s).
            # Se escalan los anillos visibles (g, gi) y no la cadena (s): la escala de s pasaría a todo lo de arriba.
            "animation.desastres.tornado.toque": {"animation_length": 0.6, "loop": False, "bones": squash},
            "animation.desastres.tornado.subir": {
                "animation_length": 2.5,
                "loop": "hold_on_last_frame",
                "bones": {
                    "embudo": {
                        "scale": {
                            "0.0": [1.0, 1.0, 1.0],
                            "0.8": [0.86, 0.66, 0.86],
                            "1.6": [0.62, 0.26, 0.62],
                            "2.5": [0.4, 0.02, 0.4],
                        }
                    },
                    "nube": {"scale": {"0.0": [1.0, 1.0, 1.0], "2.5": [0.7, 0.7, 0.7]}},
                },
            },
        },
    }


def tornado_controller() -> dict:
    fase = "q.property('desastres:fase')"
    return {
        "format_version": "1.10.0",
        "animation_controllers": {
            "controller.animation.desastres.tornado.fase": {
                "initial_state": "inicio",
                "states": {
                    "inicio": {
                        "animations": ["oculto"],
                        "transitions": [{"bajando": f"{fase} == 0"}, {"activo": f"{fase} == 1"}, {"subiendo": f"{fase} == 2"}],
                    },
                    "bajando": {
                        "animations": ["bajar"],
                        "particle_effects": [{"effect": "polvo_inicio"}],
                        "transitions": [{"activo": f"{fase} == 1"}, {"subiendo": f"{fase} == 2"}],
                        "blend_transition": 0.15,
                    },
                    "activo": {
                        "animations": ["toque"],
                        "particle_effects": [{"effect": "polvo"}, {"effect": "escombros"}, {"effect": "hilos"}],
                        "transitions": [{"subiendo": f"{fase} == 2"}],
                        "blend_transition": 0.2,
                    },
                    "subiendo": {"animations": ["subir"], "particle_effects": [{"effect": "polvo_inicio"}]},
                },
            }
        },
    }


def simple_animations() -> dict:
    grow = "math.clamp(q.life_time / 3, 0, 1)"
    ring_scale = f"1.7 - {grow} * 1.1"
    return {
        "format_version": "1.8.0",
        "animations": {
            "animation.desastres.escombro.girar": {
                "loop": True,
                "bones": {"cubo": {"rotation": ["q.life_time * 540", "q.life_time * 390", "q.life_time * 270"]}},
            },
            "animation.desastres.aura.girar": {
                "loop": True,
                "bones": {
                    "anillo1": {"rotation": [0, "q.life_time * 220", 0], "scale": [ring_scale, 1, ring_scale]},
                    "anillo2": {"rotation": [0, "-q.life_time * 300", 0], "scale": [ring_scale, 1, ring_scale]},
                    "anillo3": {"rotation": [0, "q.life_time * 160", 0], "scale": [ring_scale, 1, ring_scale]},
                    "columna": {"rotation": [0, "q.life_time * 90", 0], "scale": [1, f"0.3 + {grow} * 1.2", 1]},
                },
            },
        },
    }


# ----------------------------------------------------------------------------- entidades


def bp_entity(ident: str, properties: dict, extra: dict, despawn_seconds: float) -> dict:
    components = {
        "minecraft:type_family": {"family": [ident.split(":")[1], "desastres", "inanimate"]},
        "minecraft:damage_sensor": {"triggers": [{"cause": "all", "deals_damage": "no"}]},
        "minecraft:pushable": {"is_pushable": False, "is_pushable_by_piston": False},
        "minecraft:timer": {"looping": False, "time": despawn_seconds, "time_down_event": {"event": "desastres:quitar"}},
    }
    components.update(extra)
    description = {"identifier": ident, "is_spawnable": False, "is_summonable": True, "is_experimental": False}
    if properties:
        description["properties"] = properties
    return {
        # 1.21.90: en 1.21.0 el sensor de daño ignora "deals_damage": "no" y la entidad muere como un mob
        # (probado en el servidor 1.26.66: rayos y asfixia mataban al tornado).
        "format_version": "1.21.90",
        "minecraft:entity": {
            "description": description,
            "component_groups": {"desastres:quitar": {"minecraft:instant_despawn": {}}},
            "components": components,
            "events": {"desastres:quitar": {"add": {"component_groups": ["desastres:quitar"]}}},
        },
    }


DUMMY = {
    "minecraft:collision_box": {"width": 0.1, "height": 0.1},
    "minecraft:physics": {"has_gravity": False, "has_collision": False},
    "minecraft:custom_hit_test": {"hitboxes": [{"pivot": [0, 1000, 0], "width": 0.01, "height": 0.01}]},
    "minecraft:knockback_resistance": {"value": 1},
}


def behavior_entities() -> dict[str, dict]:
    sync = {"client_sync": True}
    return {
        "tornado": bp_entity(
            "desastres:tornado",
            {
                "desastres:fase": {"type": "int", "range": [0, 2], "default": 0, **sync},
                "desastres:escala": {"type": "float", "range": [0.5, 2.0], "default": 1.0, **sync},
                "desastres:semilla": {"type": "int", "range": [0, 999], "default": 0, **sync},
                "desastres:detalle": {"type": "int", "range": [0, 2], "default": 2, **sync},
            },
            DUMMY,
            90,
        ),
        "escombro": bp_entity(
            "desastres:escombro",
            {
                "desastres:tipo": {"type": "int", "range": [0, T.DEBRIS_KINDS - 1], "default": 0, **sync},
                "desastres:tam": {"type": "float", "range": [0.3, 1.5], "default": 0.8, **sync},
            },
            {
                "minecraft:collision_box": {"width": 0.4, "height": 0.4},
                "minecraft:physics": {},
                "minecraft:projectile": {
                    # Sin remove_on_hit ni destroy_on_hit: el motor "mataba" al escombro (animación de muerte).
                    # Lo quita el script con remove() al chocar (onDebrisHitBlock / onDebrisHitEntity).
                    "on_hit": {"impact_damage": {"damage": 3, "knockback": True, "destroy_on_hit": False}},
                    "power": 1.0,
                    "gravity": 0.05,
                    "inertia": 0.99,
                    "liquid_inertia": 0.6,
                    "uncertainty_base": 0,
                    "uncertainty_multiplier": 0,
                },
            },
            10,
        ),
        "aura": bp_entity("desastres:aura", {}, DUMMY, 8),
    }


def client_entities() -> dict[str, dict]:
    def client(ident: str, desc: dict) -> dict:
        return {"format_version": "1.10.0", "minecraft:client_entity": {"description": {"identifier": ident, **desc}}}

    offscreen = {"should_update_bones_and_effects_offscreen": "1.0", "should_update_effects_offscreen": "1.0"}
    return {
        "tornado": client(
            "desastres:tornado",
            {
                "materials": {"default": "entity_alphablend"},
                "textures": {
                    "embudo": "textures/entity/desastres/tornado_embudo",
                    "nube": "textures/entity/desastres/tornado_nube",
                },
                "geometry": {
                    "embudo": "geometry.desastres.tornado_embudo",
                    "embudo_bajo": "geometry.desastres.tornado_embudo_bajo",
                    "nube": "geometry.desastres.tornado_nube",
                },
                "scripts": {
                    "pre_animation": ["v.semilla = q.property('desastres:semilla');"],
                    "scale": "q.property('desastres:escala')",
                    "animate": ["girar", "balanceo", "nube_giro", "fase"],
                    **offscreen,
                },
                "animations": {
                    "girar": "animation.desastres.tornado.girar",
                    "balanceo": "animation.desastres.tornado.balanceo",
                    "nube_giro": "animation.desastres.tornado.nube_giro",
                    "oculto": "animation.desastres.tornado.oculto",
                    "bajar": "animation.desastres.tornado.bajar",
                    "toque": "animation.desastres.tornado.toque",
                    "subir": "animation.desastres.tornado.subir",
                    "fase": "controller.animation.desastres.tornado.fase",
                },
                "particle_effects": {
                    "polvo": "desastres:tornado_polvo",
                    "polvo_inicio": "desastres:tornado_polvo_inicio",
                    "escombros": "desastres:tornado_escombros",
                    "hilos": "desastres:tornado_hilos",
                },
                "render_controllers": ["controller.render.desastres.tornado_embudo", "controller.render.desastres.tornado_nube"],
            },
        ),
        "escombro": client(
            "desastres:escombro",
            {
                "materials": {"default": "entity_alphatest"},
                "textures": {f"t{k}": f"textures/entity/desastres/escombro_{k}" for k in range(T.DEBRIS_KINDS)},
                "geometry": {"default": "geometry.desastres.escombro"},
                "scripts": {"scale": "q.property('desastres:tam')", "animate": ["girar"]},
                "animations": {"girar": "animation.desastres.escombro.girar"},
                "render_controllers": ["controller.render.desastres.escombro"],
            },
        ),
        "aura": client(
            "desastres:aura",
            {
                "materials": {"default": "entity_emissive_alpha"},
                "textures": {"default": "textures/entity/desastres/aura"},
                "geometry": {"default": "geometry.desastres.aura"},
                "scripts": {"animate": ["girar"]},
                "animations": {"girar": "animation.desastres.aura.girar"},
                "render_controllers": ["controller.render.desastres.aura"],
            },
        ),
    }


def render_controllers() -> dict:
    return {
        "format_version": "1.8.0",
        "render_controllers": {
            "controller.render.desastres.tornado_embudo": {
                # detalle 0 = Baja, 1 = Normal/Alta, 2 = Máxima (mismo modelo completo, con capas extra en sus animaciones).
                "arrays": {"geometries": {"Array.geos": ["Geometry.embudo_bajo", "Geometry.embudo", "Geometry.embudo"]}},
                "geometry": "Array.geos[q.property('desastres:detalle')]",
                "materials": [{"*": "Material.default"}],
                "textures": ["Texture.embudo"],
                "uv_anim": {"offset": ["q.life_time * 0.07", 0.0], "scale": [1.0, 1.0]},
            },
            "controller.render.desastres.tornado_nube": {
                "geometry": "Geometry.nube",
                "materials": [{"*": "Material.default"}],
                "textures": ["Texture.nube"],
            },
            "controller.render.desastres.escombro": {
                "arrays": {"textures": {"Array.tipos": [f"Texture.t{k}" for k in range(T.DEBRIS_KINDS)]}},
                "geometry": "Geometry.default",
                "materials": [{"*": "Material.default"}],
                "textures": ["Array.tipos[q.property('desastres:tipo')]"],
            },
            "controller.render.desastres.aura": {
                "geometry": "Geometry.default",
                "materials": [{"*": "Material.default"}],
                "textures": ["Texture.default"],
                "ignore_lighting": True,
            },
        },
    }


def main() -> None:
    for name, data in behavior_entities().items():
        write(BP / "entities" / f"{name}.json", data)
    for name, data in client_entities().items():
        write(RP / "entity" / f"{name}.entity.json", data)
    geos = {
        "tornado": [funnel_geometry("alto"), funnel_geometry("bajo"), cloud_geometry()],
        "escombro": [debris_geometry()],
        "aura": [aura_geometry()],
    }
    for name, geometries in geos.items():
        write(RP / "models" / "entity" / f"{name}.geo.json", {"format_version": "1.12.0", "minecraft:geometry": geometries})
    write(RP / "animations" / "tornado.animation.json", tornado_animations())
    write(RP / "animations" / "desastres.animation.json", simple_animations())
    write(RP / "animation_controllers" / "tornado.animation_controllers.json", tornado_controller())
    write(RP / "render_controllers" / "desastres.render_controllers.json", render_controllers())
    print("entidades generadas")


if __name__ == "__main__":
    main()
