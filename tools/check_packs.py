#!/usr/bin/env python3
"""Revisa que los paquetes estén completos y sean consistentes entre sí.

Uso: python3 tools/check_packs.py   (sale con código 1 si encuentra problemas)
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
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
for pack in (BP, RP):
    if not (pack / "pack_icon.png").exists():
        err(f"falta {pack.name}/pack_icon.png")

# --------------------------------------------------------------------------- RP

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

geometries: set[str] = set()
for p in (RP / "models").rglob("*.json"):
    data = load(p)
    if not data:
        continue
    for geo in data.get("minecraft:geometry", []):
        desc = geo["description"]
        geometries.add(desc["identifier"])
        tw, th = desc["texture_width"], desc["texture_height"]
        for bone in geo.get("bones", []):
            for cube in bone.get("cubes", []):
                for x in cube["origin"] + cube["size"]:
                    if not isinstance(x, (int, float)):
                        err(f"{p.name}: coordenada inválida {x}")
                for face, uv in cube.get("uv", {}).items():
                    (u, v), (w, h) = uv["uv"], uv["uv_size"]
                    if u < 0 or v < 0 or u + w > tw or v + h > th:
                        err(f"{p.name}: UV fuera de la textura en cara {face}: {uv}")
                lo = [cube["origin"][i] for i in range(3)]
                hi = [cube["origin"][i] + cube["size"][i] for i in range(3)]
                if lo[0] < -8 or lo[2] < -8 or hi[0] > 8 or hi[2] > 8 or lo[1] < 0 or hi[1] > 16:
                    err(f"{p.name}: cubo fuera del bloque {cube['origin']} {cube['size']}")

particles: set[str] = set()
for p in sorted((RP / "particles").glob("*.json")):
    data = load(p)
    if not data:
        continue
    eff = data["particle_effect"]
    ident = eff["description"]["identifier"]
    particles.add(ident)
    if not ident.startswith("desastres:"):
        err(f"partícula sin namespace desastres: {ident}")
    tex = eff["description"]["basic_render_parameters"]["texture"]
    size = image_size(tex)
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
    mode = bill.get("facing_camera_mode")
    if mode not in (None, "lookat_xyz", "lookat_y", "lookat_direction", "rotate_xyz", "rotate_y",
                    "direction_x", "direction_y", "direction_z", "emitter_transform_xy",
                    "emitter_transform_xz", "emitter_transform_yz"):
        err(f"{p.name}: facing_camera_mode inválido {mode}")

fogs: set[str] = set()
for p in (RP / "fogs").glob("*.json"):
    data = load(p)
    if data:
        fogs.add(data["minecraft:fog_settings"]["description"]["identifier"])

sound_defs = (load(RP / "sounds/sound_definitions.json") or {}).get("sound_definitions", {})
for sid, d in sound_defs.items():
    for s in d["sounds"]:
        name = s if isinstance(s, str) else s["name"]
        if not (RP / f"{name}.ogg").exists():
            err(f"sonido {sid}: falta {name}.ogg")

langs = load(RP / "texts/languages.json") or []
for lang in langs:
    f = RP / "texts" / f"{lang}.lang"
    if not f.exists():
        err(f"falta texts/{lang}.lang")
    elif "tile.desastres:nucleo_tormenta.name=" not in f.read_text(encoding="utf-8"):
        err(f"{lang}.lang no tiene el nombre del bloque")

# --------------------------------------------------------------------------- BP

blocks_json = load(RP / "blocks.json") or {}
block_ids: set[str] = set()
for p in (BP / "blocks").glob("*.json") if (BP / "blocks").exists() else []:
    data = load(p)
    if not data:
        continue
    blk = data["minecraft:block"]
    ident = blk["description"]["identifier"]
    block_ids.add(ident)
    comps = blk["components"]
    geo = comps.get("minecraft:geometry")
    geo_id = geo if isinstance(geo, str) else (geo or {}).get("identifier")
    if geo_id and not geo_id.startswith("minecraft:") and geo_id not in geometries:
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

# --------------------------------------------------------------------------- scripts vs recursos


def string_block(name: str, text: str) -> list[str]:
    m = re.search(rf"export const {name}\b[^=]*=\s*([\[{{].*?[\]}}])\s*(?:as const)?;", text, re.S)
    return re.findall(r'"([^"]+)"', m.group(1)) if m else []


consts = (SRC / "constants.ts").read_text(encoding="utf-8") if (SRC / "constants.ts").exists() else ""
if consts:
    for pid in string_block("PARTICLES", consts):
        if pid not in particles:
            err(f"constants.ts usa la partícula {pid} que no existe")
    for fid in string_block("FOG_IDS", consts):
        if fid not in fogs:
            err(f"constants.ts usa la niebla {fid} que no existe")
    for sid in string_block("SOUNDS", consts):
        if sid.startswith("desastres.") and sid not in sound_defs:
            err(f"constants.ts usa el sonido {sid} que no existe")
    for icon in re.findall(r'"(textures/ui/desastres/[a-z_]+)"', consts):
        if not png(icon).exists():
            err(f"falta el ícono {icon}.png")

if errors:
    print("PROBLEMAS:")
    for e in errors:
        print(" -", e)
    sys.exit(1)
print(f"OK: {len(particles)} partículas, {len(fogs)} nieblas, {len(sound_defs)} sonidos, "
      f"{len(geometries)} geometrías, {len(block_ids)} bloques")
