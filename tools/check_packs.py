#!/usr/bin/env python3
"""Revisa que los paquetes estén completos y sean consistentes entre sí.

Revisa: manifests, texturas, geometrías (huesos, locators, UV), partículas (texturas, eventos, Molang),
nieblas, sonidos, textos, bloques, entidades (pares BP/RP, propiedades, eventos), animaciones y
controladores (huesos, estados, efectos), render controllers (llaves de geometría/textura/material)
y que las constantes de src/mc/constants.ts apunten a recursos que existen.

Uso: python3 tools/check_packs.py   (sale con código 1 si encuentra problemas)
     DESASTRES_ROOT=/otra/copia python3 tools/check_packs.py   (revisa otra copia del proyecto)
"""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(os.environ.get("DESASTRES_ROOT") or Path(__file__).resolve().parent.parent)
BP = ROOT / "packs" / "BP"
RP = ROOT / "packs" / "RP"
SRC = ROOT / "src" / "mc"

errors: list[str] = []


def err(msg: str) -> None:
    errors.append(msg)


def load(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception as e:  # noqa: BLE001
        err(f"JSON inválido: {path.relative_to(ROOT)}: {e}")
        return None


def png(path_no_ext: str) -> Path:
    return RP / f"{path_no_ext}.png"


def image_size(path_no_ext: str):
    p = png(path_no_ext)
    if not p.exists():
        err(f"falta textura {p.relative_to(ROOT)}")
        return None
    with Image.open(p) as im:
        return im.size


# --------------------------------------------------------------------------- Molang

MOLANG_PREFIXES = {"q", "v", "query", "variable", "math", "c", "context", "t", "temp"}
RENDER_PREFIXES = {"Array", "Geometry", "Texture", "Material"}
MATH_FUNCTIONS = {
    "abs", "acos", "asin", "atan", "atan2", "ceil", "clamp", "cos", "die_roll", "die_roll_integer", "exp",
    "floor", "hermite_blend", "lerp", "lerprotate", "ln", "max", "min", "min_angle", "mod", "pi", "pow",
    "random", "random_integer", "round", "sign", "sin", "sqrt", "trunc",
}
NOT_MOLANG_KEYS = {"effect", "locator", "event", "event_name", "type", "facing_camera_mode", "mode", "identifier",
                   "texture", "material"}


def check_molang(expr, where: str, extra_prefixes: set[str] | frozenset[str] = frozenset()) -> None:
    if not isinstance(expr, str):
        return
    s = re.sub(r"'[^']*'", "''", expr)  # los textos entre comillas no son código
    stack: list[str] = []
    pairs = {")": "(", "]": "["}
    for ch in s:
        if ch in "([":
            stack.append(ch)
        elif ch in ")]":
            if not stack or stack.pop() != pairs[ch]:
                err(f"{where}: paréntesis desbalanceados en {expr!r}")
                return
    if stack:
        err(f"{where}: paréntesis desbalanceados en {expr!r}")
        return
    for m in re.finditer(r"(?<![\w.])([A-Za-z_]\w*)\.([A-Za-z_]\w*)", s):
        prefix, name = m.group(1), m.group(2)
        if prefix not in MOLANG_PREFIXES and prefix not in extra_prefixes:
            err(f"{where}: prefijo desconocido '{prefix}.' en {expr!r}")
        elif prefix == "math" and name not in MATH_FUNCTIONS:
            err(f"{where}: función desconocida math.{name} en {expr!r}")


def walk_molang(node, where: str, extra_prefixes: set[str] | frozenset[str] = frozenset()) -> None:
    if isinstance(node, dict):
        for k, v in node.items():
            if k not in NOT_MOLANG_KEYS:
                walk_molang(v, f"{where}/{k}", extra_prefixes)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            walk_molang(v, f"{where}[{i}]", extra_prefixes)
    else:
        check_molang(node, where, extra_prefixes)


# --------------------------------------------------------------------------- JSON

for p in sorted(list(BP.rglob("*.json")) + list(RP.rglob("*.json"))):
    load(p)

# --------------------------------------------------------------------------- manifests

pkg_version = [int(n) for n in json.loads((ROOT / "package.json").read_text())["version"].split(".")]
bp_m, rp_m = load(BP / "manifest.json"), load(RP / "manifest.json")
uuids: list[str] = []
for name, m in (("BP", bp_m), ("RP", rp_m)):
    if not m:
        continue
    if m.get("format_version") != 2:
        err(f"{name}: format_version del manifest debe ser 2")
    if m["header"]["version"] != pkg_version:
        err(f"{name}: versión {m['header']['version']} != package.json {pkg_version}")
    uuids.append(m["header"]["uuid"])
    for mod in m["modules"]:
        uuids.append(mod["uuid"])
        if mod["version"] != pkg_version:
            err(f"{name}: módulo {mod['type']} con versión {mod['version']}")
if len(uuids) != len(set(uuids)):
    err("UUIDs repetidos en los manifests")
if bp_m and rp_m:
    bp_deps = {d.get("uuid"): d for d in bp_m["dependencies"] if "uuid" in d}
    rp_deps = {d.get("uuid"): d for d in rp_m["dependencies"] if "uuid" in d}
    if bp_deps.get(rp_m["header"]["uuid"], {}).get("version") != pkg_version:
        err("BP no depende del RP con la versión actual")
    if rp_deps.get(bp_m["header"]["uuid"], {}).get("version") != pkg_version:
        err("RP no depende del BP con la versión actual")
    modules = {d.get("module_name"): d.get("version") for d in bp_m["dependencies"] if "module_name" in d}
    if modules != {"@minecraft/server": "2.0.0", "@minecraft/server-ui": "2.0.0"}:
        err(f"módulos de script inesperados: {modules}")
    script = [m for m in bp_m["modules"] if m["type"] == "script"]
    if not script or not (BP / script[0]["entry"]).exists():
        err("falta el script de entrada (¿corriste npm run build?)")
    if bp_m["header"].get("min_engine_version") != [1, 21, 90]:
        err(f"BP: min_engine_version debe ser [1, 21, 90], es {bp_m['header'].get('min_engine_version')}")
for pack in (BP, RP):
    if not (pack / "pack_icon.png").exists():
        err(f"falta {pack.name}/pack_icon.png")

# --------------------------------------------------------------------------- texturas de bloques

terrain = load(RP / "textures/terrain_texture.json") or {"texture_data": {}}
terrain_keys = set(terrain["texture_data"])
for key, entry in terrain["texture_data"].items():
    image_size(entry["textures"])

for fb in load(RP / "textures/flipbook_textures.json") or []:
    if fb["atlas_tile"] not in terrain_keys:
        err(f"flipbook: atlas_tile desconocido {fb['atlas_tile']}")
    size = image_size(fb["flipbook_texture"])
    if size and size[1] % size[0] != 0:
        err(f"flipbook {fb['flipbook_texture']}: el alto no es múltiplo del ancho")

# --------------------------------------------------------------------------- geometrías

# id -> {"file", "texture": (w, h), "bones": {nombre: hueso}, "locators": set, "cubes": [(hueso, cubo)]}
geometries: dict[str, dict] = {}
for p in sorted((RP / "models").rglob("*.json")):
    data = load(p)
    if not data:
        continue
    for geo in data.get("minecraft:geometry", []):
        desc = geo["description"]
        gid = desc["identifier"]
        if gid in geometries:
            err(f"{p.name}: geometría repetida {gid}")
        tw, th = desc["texture_width"], desc["texture_height"]
        info = {"file": p.name, "texture": (tw, th), "bones": {}, "locators": set(), "cubes": []}
        geometries[gid] = info
        for bone in geo.get("bones", []):
            bname = bone["name"]
            if bname in info["bones"]:
                err(f"{p.name} {gid}: hueso repetido {bname}")
            parent = bone.get("parent")
            if parent is not None and parent not in info["bones"]:
                err(f"{p.name} {gid}: el hueso {bname} tiene padre {parent} que no existe (o va después)")
            info["bones"][bname] = bone
            info["locators"].update(bone.get("locators", {}))
            for cube in bone.get("cubes", []):
                info["cubes"].append((bname, cube))
                for x in cube["origin"] + cube["size"]:
                    if not isinstance(x, (int, float)):
                        err(f"{p.name}: coordenada inválida {x}")
                for face, uvf in cube.get("uv", {}).items():
                    (u, v), (w, h) = uvf["uv"], uvf["uv_size"]
                    if u < 0 or v < 0 or u + w > tw or v + h > th:
                        err(f"{p.name} {gid}: UV fuera de la textura en cara {face}: {uvf}")

# --------------------------------------------------------------------------- partículas

PARTICLE_MATERIALS = {"particles_alpha", "particles_blend", "particles_add", "particles_opaque"}
FACING_MODES = {None, "lookat_xyz", "lookat_y", "lookat_direction", "rotate_xyz", "rotate_y", "direction_x",
                "direction_y", "direction_z", "emitter_transform_xy", "emitter_transform_xz", "emitter_transform_yz"}
EVENT_TYPES = {"emitter", "emitter_bound", "particle", "particle_with_velocity"}

particles: dict[str, dict] = {}
for p in sorted((RP / "particles").glob("*.json")):
    data = load(p)
    if not data:
        continue
    eff = data["particle_effect"]
    ident = eff["description"]["identifier"]
    if ident in particles:
        err(f"{p.name}: partícula repetida {ident}")
    particles[ident] = eff
    if not ident.startswith("desastres:"):
        err(f"partícula sin namespace desastres: {ident}")
    render = eff["description"]["basic_render_parameters"]
    if render["material"] not in PARTICLE_MATERIALS:
        err(f"{p.name}: material {render['material']} no es de partículas vanilla")
    size = image_size(render["texture"])
    bill = eff["components"].get("minecraft:particle_appearance_billboard", {})
    uvb = bill.get("uv", {})
    if size and uvb:
        if [uvb["texture_width"], uvb["texture_height"]] != list(size):
            err(f"{p.name}: texture_width/height {uvb['texture_width']}x{uvb['texture_height']} != imagen {size}")
        fb = uvb.get("flipbook")
        if fb:
            frames_h = fb["size_UV"][1] * fb["max_frame"]
            if frames_h > size[1]:
                err(f"{p.name}: el flipbook pide {frames_h}px de alto y la imagen tiene {size[1]}")
    if bill.get("facing_camera_mode") not in FACING_MODES:
        err(f"{p.name}: facing_camera_mode inválido {bill.get('facing_camera_mode')}")
    walk_molang(eff["components"], p.name)
    walk_molang(eff.get("events", {}), p.name + "/events")
    walk_molang(eff.get("curves", {}), p.name + "/curves")

for ident, eff in particles.items():
    events = eff.get("events", {})
    collision = eff["components"].get("minecraft:particle_motion_collision", {})
    raw = collision.get("events", [])
    for ev in raw if isinstance(raw, list) else [raw]:
        if ev.get("event") not in events:
            err(f"{ident}: el choque dispara el evento {ev.get('event')} que no está en events")
        if ev.get("min_speed", 2) < 2:
            err(f"{ident}: min_speed menor que 2 (el juego usa 2 como mínimo)")
    for lifetime in ("creation_event", "expiration_event"):
        name = eff["components"].get("minecraft:particle_lifetime_events", {}).get(lifetime)
        if name and name not in events:
            err(f"{ident}: {lifetime} {name} no está en events")
    for name, ev in events.items():
        pe = ev.get("particle_effect")
        if not pe:
            continue
        if pe.get("type") not in EVENT_TYPES:
            err(f"{ident}: evento {name} con tipo inválido {pe.get('type')}")
        target = particles.get(pe.get("effect"))
        if target is None and not str(pe.get("effect", "")).startswith("minecraft:"):
            err(f"{ident}: evento {name} usa la partícula {pe.get('effect')} que no existe")
        if target is not None and pe.get("type") in ("particle", "particle_with_velocity"):
            if "minecraft:emitter_rate_manual" not in target["components"]:
                err(f"{ident}: el evento {name} es de tipo {pe['type']} y {pe['effect']} no usa emitter_rate_manual")

# --------------------------------------------------------------------------- nieblas, sonidos, textos

fogs: set[str] = set()
for p in (RP / "fogs").glob("*.json"):
    data = load(p)
    if data:
        fogs.add(data["minecraft:fog_settings"]["description"]["identifier"])

def ogg_channels(path: Path) -> int | None:
    """Canales de un OGG Vorbis (cabecera de identificación: "\\x01vorbis", versión de 4 bytes, canales)."""
    head = path.read_bytes()[:512]
    i = head.find(b"\x01vorbis")
    return head[i + 11] if i >= 0 and len(head) > i + 11 else None


sound_defs = (load(RP / "sounds/sound_definitions.json") or {}).get("sound_definitions", {})
for sid, d in sound_defs.items():
    for s in d["sounds"]:
        name = s if isinstance(s, str) else s["name"]
        ogg = RP / f"{name}.ogg"
        if not ogg.exists():
            err(f"sonido {sid}: falta {name}.ogg")
            continue
        # Bedrock solo ubica en 3D los archivos mono; los de ambiente (is3D: false) van en estéreo.
        is3d = s.get("is3D", True) if isinstance(s, dict) else True
        want = 1 if is3d else 2
        got = ogg_channels(ogg)
        if got != want:
            err(f"sonido {sid}: {name}.ogg tiene {got} canales y debe tener {want} ({'3D' if is3d else 'estéreo, is3D false'})")

langs = load(RP / "texts/languages.json") or []
lang_keys: dict[str, set[str]] = {}
for lang in langs:
    f = RP / "texts" / f"{lang}.lang"
    if not f.exists():
        err(f"falta texts/{lang}.lang")
        continue
    keys = set()
    for line in f.read_text(encoding="utf-8").splitlines():
        if "=" in line and not line.startswith("#"):
            keys.add(line.split("=", 1)[0].strip())
    lang_keys[lang] = keys
    if "tile.desastres:nucleo_tormenta.name" not in keys:
        err(f"{lang}.lang no tiene el nombre del bloque")
if "en_US" in lang_keys and "es_MX" in lang_keys and lang_keys["en_US"] != lang_keys["es_MX"]:
    err(f"en_US.lang y es_MX.lang no tienen las mismas llaves: {sorted(lang_keys['en_US'] ^ lang_keys['es_MX'])}")

# --------------------------------------------------------------------------- bloques (BP)

blocks_json = load(RP / "blocks.json") or {}
block_ids: set[str] = set()
block_geometries: set[str] = set()
for p in sorted((BP / "blocks").glob("*.json")) if (BP / "blocks").exists() else []:
    data = load(p)
    if not data:
        continue
    blk = data["minecraft:block"]
    ident = blk["description"]["identifier"]
    block_ids.add(ident)
    comps = blk["components"]
    geo = comps.get("minecraft:geometry")
    geo_id = geo if isinstance(geo, str) else (geo or {}).get("identifier")
    if geo_id and not geo_id.startswith("minecraft:"):
        block_geometries.add(geo_id)
        if geo_id not in geometries:
            err(f"{p.name}: geometría desconocida {geo_id}")
    for inst, mat in comps.get("minecraft:material_instances", {}).items():
        if mat.get("texture") not in terrain_keys:
            err(f"{p.name}: material {inst} usa textura desconocida {mat.get('texture')}")
    if ident not in blocks_json:
        err(f"blocks.json no tiene {ident}")
    for key in comps:
        if not key.startswith("minecraft:"):
            built = (BP / "scripts/main.js").read_text(encoding="utf-8") if (BP / "scripts/main.js").exists() else ""
            if f'"{key}"' not in built:
                err(f"{p.name}: el componente {key} no se registra en scripts/main.js")

# La geometría de un bloque tiene que caber en el bloque (las de entidades pueden ser enormes).
for gid in block_geometries & set(geometries):
    for _, cube in geometries[gid]["cubes"]:
        lo = [cube["origin"][i] for i in range(3)]
        hi = [cube["origin"][i] + cube["size"][i] for i in range(3)]
        if lo[0] < -8 or lo[2] < -8 or hi[0] > 8 or hi[2] > 8 or lo[1] < 0 or hi[1] > 16:
            err(f"{geometries[gid]['file']}: cubo fuera del bloque {cube['origin']} {cube['size']}")

# --------------------------------------------------------------------------- entidades (BP)

PROPERTY_TYPES = {"int", "float", "bool", "enum"}
bp_entities: dict[str, dict] = {}
for p in sorted((BP / "entities").glob("*.json")) if (BP / "entities").exists() else []:
    data = load(p)
    if not data:
        continue
    ent = data["minecraft:entity"]
    ident = ent["description"]["identifier"]
    if ident in bp_entities:
        err(f"{p.name}: entidad repetida {ident}")
    bp_entities[ident] = ent
    if not ident.startswith("desastres:"):
        err(f"{p.name}: entidad sin namespace desastres: {ident}")
    for prop, spec in ent["description"].get("properties", {}).items():
        if spec.get("type") not in PROPERTY_TYPES:
            err(f"{ident}: propiedad {prop} con tipo inválido {spec.get('type')}")
        elif spec["type"] in ("int", "float"):
            lo, hi = spec["range"]
            if not lo <= spec["default"] <= hi:
                err(f"{ident}: el valor inicial de {prop} ({spec['default']}) está fuera de {spec['range']}")
            if spec["type"] == "int" and not all(isinstance(x, int) for x in (lo, hi, spec["default"])):
                err(f"{ident}: la propiedad entera {prop} tiene valores con decimales")
    events = ent.get("events", {})
    groups = ent.get("component_groups", {})
    for m in re.finditer(r'"event":\s*"([^"]+)"', json.dumps(ent.get("components", {}))):
        if m.group(1) not in events:
            err(f"{ident}: un componente dispara {m.group(1)} que no está en events")
    for ev_name, ev in events.items():
        for action in ("add", "remove"):
            for g in ev.get(action, {}).get("component_groups", []):
                if g not in groups:
                    err(f"{ident}: el evento {ev_name} usa el grupo {g} que no existe")
    for lang, keys in lang_keys.items():
        if f"entity.{ident}.name" not in keys:
            err(f"{lang}.lang no tiene el nombre de la entidad {ident}")

# --------------------------------------------------------------------------- entidades (RP)

# entity_beam_additive: aditivo y emisivo (documentado en wiki.bedrock.dev/documentation/materials).
ENTITY_MATERIALS = {"entity_alphablend", "entity_alphatest", "entity_emissive_alpha", "entity_beam_additive"}

animations: dict[str, dict] = {}
for p in sorted((RP / "animations").glob("*.json")) if (RP / "animations").exists() else []:
    data = load(p)
    for name, anim in (data or {}).get("animations", {}).items():
        animations[name] = anim
        walk_molang(anim, f"{p.name}/{name}")
        loop = anim.get("loop")
        if loop not in (None, True, False, "hold_on_last_frame"):
            err(f"{p.name} {name}: loop inválido {loop}")

controllers: dict[str, dict] = {}
for p in sorted((RP / "animation_controllers").glob("*.json")) if (RP / "animation_controllers").exists() else []:
    data = load(p)
    for name, ctrl in (data or {}).get("animation_controllers", {}).items():
        controllers[name] = ctrl
        walk_molang(ctrl, f"{p.name}/{name}")

render_controllers: dict[str, dict] = {}
for p in sorted((RP / "render_controllers").glob("*.json")) if (RP / "render_controllers").exists() else []:
    data = load(p)
    for name, rc in (data or {}).get("render_controllers", {}).items():
        render_controllers[name] = rc
        walk_molang(rc, f"{p.name}/{name}", RENDER_PREFIXES)


def refs(node, kind: str) -> set[str]:
    """Nombres usados como Geometry.x / Texture.x / Material.x / Array.x en un render controller."""
    return set(re.findall(rf"\b{kind}\.(\w+)", json.dumps(node)))


rp_entities: dict[str, dict] = {}
for p in sorted((RP / "entity").glob("*.json")) if (RP / "entity").exists() else []:
    data = load(p)
    if not data:
        continue
    desc = data["minecraft:client_entity"]["description"]
    ident = desc["identifier"]
    where = f"{p.name} ({ident})"
    if ident in rp_entities:
        err(f"{where}: entidad cliente repetida")
    rp_entities[ident] = desc
    for key, mat in desc.get("materials", {}).items():
        if mat not in ENTITY_MATERIALS:
            err(f"{where}: material {key}={mat} no es uno de {sorted(ENTITY_MATERIALS)}")
    tex_sizes = {key: image_size(path) for key, path in desc.get("textures", {}).items()}
    geos = desc.get("geometry", {})
    for key, gid in geos.items():
        if gid not in geometries:
            err(f"{where}: geometría {key}={gid} no existe")
    entity_geos = [geometries[g] for g in geos.values() if g in geometries]
    all_bones = set().union(*(g["bones"] for g in entity_geos)) if entity_geos else set()
    all_locators = set().union(*(g["locators"] for g in entity_geos)) if entity_geos else set()
    anims = desc.get("animations", {})
    effects = desc.get("particle_effects", {})
    for key, pid in effects.items():
        if pid not in particles:
            err(f"{where}: particle_effects {key}={pid} no existe")
    for key, sid in desc.get("sound_effects", {}).items():
        if sid not in sound_defs:
            err(f"{where}: sound_effects {key}={sid} no existe")
    walk_molang(desc.get("scripts", {}), f"{where}/scripts")
    for item in desc.get("scripts", {}).get("animate", []):
        name = item if isinstance(item, str) else next(iter(item))
        if name not in anims:
            err(f"{where}: scripts.animate usa {name} que no está en animations")
    for key, full in anims.items():
        if full in animations:
            for bone in animations[full].get("bones", {}):
                if bone not in all_bones:
                    err(f"{where}: la animación {full} mueve el hueso {bone} que no está en sus geometrías")
            for kf in animations[full].get("particle_effects", {}).values():
                for e in kf if isinstance(kf, list) else [kf]:
                    if e.get("effect") not in effects:
                        err(f"{where}: la animación {full} usa el efecto {e.get('effect')} que no está en particle_effects")
        elif full in controllers:
            states = controllers[full].get("states", {})
            if controllers[full].get("initial_state", "default") not in states:
                err(f"{where}: {full} no tiene el estado inicial {controllers[full].get('initial_state', 'default')}")
            for sname, state in states.items():
                for item in state.get("animations", []):
                    name = item if isinstance(item, str) else next(iter(item))
                    if name not in anims:
                        err(f"{where}: {full}/{sname} usa la animación {name} que no está en animations")
                for tr in state.get("transitions", []):
                    for target in tr:
                        if target not in states:
                            err(f"{where}: {full}/{sname} pasa al estado {target} que no existe")
                for e in state.get("particle_effects", []):
                    if e.get("effect") not in effects:
                        err(f"{where}: {full}/{sname} usa el efecto {e.get('effect')} que no está en particle_effects")
                    if e.get("locator") and e["locator"] not in all_locators:
                        err(f"{where}: {full}/{sname} usa el locator {e['locator']} que no está en sus geometrías")
        else:
            err(f"{where}: la animación {key}={full} no existe")
    for item in desc.get("render_controllers", []):
        name = item if isinstance(item, str) else next(iter(item))
        rc = render_controllers.get(name)
        if rc is None:
            err(f"{where}: render controller {name} no existe")
            continue
        for g in refs(rc, "Geometry") - set(geos):
            err(f"{where}: {name} usa Geometry.{g} que la entidad no define")
        for t in refs(rc, "Texture") - set(tex_sizes):
            err(f"{where}: {name} usa Texture.{t} que la entidad no define")
        for m in refs(rc, "Material") - set(desc.get("materials", {})):
            err(f"{where}: {name} usa Material.{m} que la entidad no define")
        declared = {a.split(".", 1)[1] for group in rc.get("arrays", {}).values() for a in group}
        for a in refs(rc, "Array") - declared:
            err(f"{where}: {name} usa Array.{a} que no está declarado en arrays")
        for g in refs(rc, "Geometry") & set(geos):
            gw = geometries.get(geos[g], {}).get("texture")
            for t in refs(rc, "Texture") & set(tex_sizes):
                if gw and tex_sizes[t] and tuple(tex_sizes[t]) != tuple(gw):
                    err(f"{where}: Texture.{t} mide {tex_sizes[t]} y Geometry.{g} espera {gw}")

for ident in sorted(set(bp_entities) - set(rp_entities)):
    err(f"la entidad {ident} no tiene entidad cliente en el RP")
for ident in sorted(set(rp_entities) - set(bp_entities)):
    err(f"la entidad cliente {ident} no tiene entidad de comportamiento en el BP")
for ident, desc in rp_entities.items():
    used = set(re.findall(r"q(?:uery)?\.property\('([^']+)'\)", json.dumps(desc)))
    for name in desc.get("render_controllers", []):
        used |= set(re.findall(r"q(?:uery)?\.property\('([^']+)'\)", json.dumps(render_controllers.get(name, {}))))
    for full in desc.get("animations", {}).values():
        used |= set(re.findall(r"q(?:uery)?\.property\('([^']+)'\)", json.dumps(controllers.get(full, animations.get(full, {})))))
    props = bp_entities.get(ident, {}).get("description", {}).get("properties", {})
    for prop in sorted(used):
        if prop not in props:
            err(f"{ident}: el RP lee la propiedad {prop} que el BP no define")
        elif not props[prop].get("client_sync"):
            err(f"{ident}: la propiedad {prop} se lee en el RP pero no tiene client_sync")

# --------------------------------------------------------------------------- scripts vs recursos


def string_block(name: str, text: str) -> list[str]:
    m = re.search(rf"export const {name}\b[^=]*=\s*([\[{{].*?[\]}}])\s*(?:as const)?;", text, re.S)
    return re.findall(r'"([^"]+)"', m.group(1)) if m else []


def constant_strings(prefix: str, text: str) -> list[str]:
    """Textos de todas las constantes cuyo nombre empieza con `prefix` (bloques o textos sueltos)."""
    out: list[str] = []
    for m in re.finditer(rf"export const ({prefix}\w*)\b[^=]*=\s*(\"[^\"]*\"|[\[{{].*?[\]}}])\s*(?:as const)?;", text, re.S):
        out += re.findall(r'"([^"]+)"', m.group(2))
    return out


consts = (SRC / "constants.ts").read_text(encoding="utf-8") if (SRC / "constants.ts").exists() else ""
if consts:
    for pid in string_block("PARTICLES", consts):
        if pid not in particles:
            err(f"constants.ts usa la partícula {pid} que no existe")
    for fid in constant_strings("FOG", consts):
        if ":" in fid and fid not in fogs:
            err(f"constants.ts usa la niebla {fid} que no existe")
    for sid in string_block("SOUNDS", consts):
        if sid.startswith("desastres.") and sid not in sound_defs:
            err(f"constants.ts usa el sonido {sid} que no existe")
    for eid in string_block("ENTITIES", consts):
        if eid not in bp_entities:
            err(f"constants.ts usa la entidad {eid} que no existe")
    all_props = {prop for e in bp_entities.values() for prop in e["description"].get("properties", {})}
    for prop in string_block("ENTITY_PROPS", consts):
        if prop not in all_props:
            err(f"constants.ts usa la propiedad de entidad {prop} que ninguna entidad define")
    for icon in re.findall(r'"(textures/ui/desastres/[a-z_]+)"', consts):
        if not png(icon).exists():
            err(f"falta el ícono {icon}.png")


def shadow_measure(name: str, text: str) -> float | None:
    """`const NOMBRE = a / 16;` o `const NOMBRE = a;` (en bloques) → unidades de modelo (×16)."""
    m = re.search(rf"\bconst {name} = (-?[\d.]+)(?: / ([\d.]+))?;", text)
    if not m:
        return None
    return float(m.group(1)) / (float(m.group(2)) if m.group(2) else 1.0) * 16


# La criatura del Apagón: dónde cree el script que están sus ojos y la cara del susto contra lo que dibuja
# el modelo (si no cuadran, los ojos lejanos y el susto quedan chuecos).
shadow_src = (SRC / "shadow.ts").read_text(encoding="utf-8") if (SRC / "shadow.ts").exists() else ""
shadow_geo = geometries.get("geometry.desastres.apagon")
if shadow_src and shadow_geo:
    measures = {n: shadow_measure(n, shadow_src) for n in ("EYES_HEIGHT", "EYES_FORWARD", "SCARE_FACE_HEIGHT", "SCARE_FACE_FORWARD")}
    for n, v in measures.items():
        if v is None:
            err(f"src/mc/shadow.ts: no encontré la medida {n}")
    bones = shadow_geo["bones"]
    locs = {k: (v["offset"] if isinstance(v, dict) else v) for b in bones.values() for k, v in b.get("locators", {}).items()}
    # (qué, valor en el modelo, signo con que va en el modelo, medida del script): la z va negativa (el frente es -Z).
    pairs: list[tuple[str, float, int, str]] = []
    for bone in ("ojos", "cara"):
        if bone not in bones:
            err(f"apagon.geo.json: falta el hueso {bone}")
    for loc in ("ojo_izq", "ojo_der"):
        if loc not in locs:
            err(f"apagon.geo.json: falta el locator {loc}")
        else:
            pairs += [(f"la altura de {loc}", locs[loc][1], 1, "EYES_HEIGHT"), (f"la z de {loc}", locs[loc][2], -1, "EYES_FORWARD")]
    if "ojos" in bones:
        pairs.append(("la altura de ojos.pivot", bones["ojos"]["pivot"][1], 1, "EYES_HEIGHT"))
    if "cara" in bones:
        pairs += [("la altura de cara.pivot", bones["cara"]["pivot"][1], 1, "SCARE_FACE_HEIGHT"),
                  ("la z de cara.pivot", bones["cara"]["pivot"][2], -1, "SCARE_FACE_FORWARD")]
    for what, model, sign, name in pairs:
        script = measures[name]
        if script is not None and abs(model - sign * script) > 1e-6:
            err(f"apagon.geo.json: {what} es {model:g} y src/mc/shadow.ts dice {sign * script + 0:g} ({name})")

if errors:
    print("PROBLEMAS:")
    for e in errors:
        print(" -", e)
    sys.exit(1)
print(f"OK: {len(particles)} partículas, {len(fogs)} nieblas, {len(sound_defs)} sonidos, "
      f"{len(geometries)} geometrías, {len(block_ids)} bloques, {len(bp_entities)} entidades, "
      f"{len(animations)} animaciones, {len(controllers)} controladores")
