"""ABISMO: arma el nivel completo y lo guarda como ABISMO.gmd.  Uso: python3 abismo.py"""
from __future__ import annotations

import pathlib
import sys

import ab_gameplay as G
import ab_visible
import ab_kit as AK
import ab_enter as EN
import ab_look as LK
from ab_kit import C_HIDE, L, B5, X, put
import remaster_kit as RK

OUT = pathlib.Path(__file__).with_name("ABISMO.gmd")


def check_solid(want):
    """Solo puede chocar lo jugable: todo lo demás debe llevar Passable y No Touch."""
    got = [(o[1], o[2], o[3]) for o in L.objects if o.get(36) != 1 and not (o.get(134) == 1 and o.get(121) == 1)]
    extra = [t for t in got if t not in want]
    if extra or len(set(got)) != len(want):
        raise SystemExit(f"decoración que choca: {len(extra)}, p. ej. {extra[:5]} ({len(set(got))} de {len(want)})")


def build(scenes=True):
    AK.setup_colors()
    c = G.build()
    want = LK.place_items(c)
    LK.style_structs(c)
    LK.style_spikes(c)
    LK.style_orbs(c)
    if scenes:
        import ab_scenes
        ab_scenes.build_all(c)
        want |= ab_scenes.coda(c)
    RK.layer_triggers()
    dropped = RK.prune_dead_triggers()
    put(1764, X(318.0), -300, C_HIDE, sx=0.3, sy=0.3, layer=B5, z=-60)     # el nivel termina con la canción
    AK.finish_deco()
    return c, want, dropped


def main():
    try:
        import ab_scenes  # noqa: F401
        scenes = True
    except ModuleNotFoundError:
        scenes = False
    c, want, dropped = build(scenes)
    check_solid(want)
    EN.report()
    bare = EN.check_cover(c)
    if bare:
        raise SystemExit(f"cajas que chocan sin dibujo encima: {len(bare)}, p. ej. {bare[:6]}")
    RK.check_rotation_safety()
    RK.check_alpha_groups()
    OUT.write_text(L.to_gmd(), encoding="utf-8")
    nt = sum(1 for o in L.objects if o.get(36) == 1)
    if ab_visible.main():
        raise SystemExit("hay piezas que el juego no dibujaría bien")
    print(f"objetos {len(L.objects)} (triggers {nt}, jugables {len(want)}), grupos {L.next_group - 1}, "
          f"sin uso quitados {dropped}, {OUT.stat().st_size / 1024:.0f} KB")


if __name__ == "__main__":
    sys.exit(main())
