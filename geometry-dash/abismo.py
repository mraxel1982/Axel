"""ABISMO: arma el nivel completo y lo guarda.

  python3 abismo.py          -> ABISMO.gmd        (sincronizado con Close to Me)
  python3 abismo.py orbit    -> ABISMO_ORBIT_V2.gmd  (sincronizado con la canción 80273 original)
"""
from __future__ import annotations

import os
import pathlib
import sys

if sys.argv[1:2] and __name__ == "__main__":
    os.environ["ABISMO_SONG"] = sys.argv.pop(1)      # antes de cargar el mapa de la canción

import ab_level as G
import ab_physics as ph
import ab_song
import ab_visible
import ab_kit as AK
import ab_enter as EN
import ab_look as LK
from ab_kit import C_HIDE, L, LAST_K, B5, X, put
import remaster_kit as RK

OUT = pathlib.Path(__file__).with_name(G.FILE)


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
    if ab_song.SONG != "close":
        L.coins = len({i["coin"] for i in c.world.items if i["id"] == ph.COIN})
    LK.style_structs(c)
    LK.style_spikes(c)
    LK.style_orbs(c)
    if scenes:
        import ab_scenes
        ab_scenes.build_all(c)
        want |= ab_scenes.coda(c)
    RK.layer_triggers()
    dropped = RK.prune_dead_triggers()
    put(1764, X(LAST_K), -300, C_HIDE, sx=0.3, sy=0.3, layer=B5, z=-60)     # el nivel termina con la canción
    AK.finish_deco()
    return c, want, dropped


def revisa_techo(c):
    """El juego deja el techo fijo en la pantalla: si la cámara se aleja o se acerca donde hay techo, los picos que cuelgan
    de él quedan flotando (o enterrados). En esas partes el zoom tiene que ser 1."""
    if ab_song.SONG == "close":
        return
    zs = sorted((o for o in L.objects if o[1] == 1913), key=lambda o: o[2])
    fr = [(x, m) for x, _, m, _ in c.trace]
    z, meta, desde, dur, j, mal, cambio = 1.0, 1.0, 0.0, 0.0, 0, [], 0.0
    for i, (x, m) in enumerate(fr):
        t = i / 60
        while j < len(zs) and zs[j][2] <= x:
            z, meta, desde, dur = z, float(zs[j].get(371, 1)), t, float(zs[j].get(10, 0))
            j += 1
        z = meta if t >= desde + dur else z + (meta - z) * min(1.0, 1 / max(1, (desde + dur - t) * 60))
        if i and fr[i - 1][1] != m:
            cambio = t
        sale = fr[min(len(fr) - 1, i + 3)][1] not in ph.ZONE      # los 3 cuadros de antes de salir por el portal no cuentan
        if m in ph.ZONE and not sale and t - cambio > .4 and abs(z - 1) > .004:
            mal.append((round(ab_song.K(x), 1), m, round(z, 3)))
    if mal:
        raise SystemExit(f"el techo se despega de los picos en {len(mal)} cuadros, p. ej. {mal[:3]}")
    print("  techo pegado a los picos en todas las partes con techo")


def revisa_monedas(c, libre=52.0):
    """Cada moneda va en un lugar abierto: ningún bloque ni pico a menos de 'libre' del centro, ni cuando se mueven."""
    if ab_song.SONG == "close":
        return
    ms = [i for i in c.world.items if i["id"] == ph.COIN]
    if sorted(m["coin"] for m in ms) != [1, 2, 3]:
        raise SystemExit("tienen que ser 3 monedas, numeradas 1, 2 y 3")
    for m in ms:
        t0 = ab_song.T(ab_song.K(m["x"]))
        cerca = []
        for i in c.world.items:
            if i["id"] not in (ph.BLOCK, ph.SPIKE, ph.SMALL) or abs(i["x"] - m["x"]) > 400:
                continue
            w, h = ph.BOX[i["id"]]
            for t in [t0 - 1.2 + .1 * j for j in range(14)] if i.get("anim") else [t0]:
                dx, dy = ph.offset(i, t, ()) if i.get("anim") else (0, 0)
                a = max(0, abs(i["x"] + dx - m["x"]) - w / 2)
                b = max(0, abs(i["y"] + dy - m["y"]) - h / 2)
                if (a * a + b * b) ** .5 < libre:
                    cerca.append((i["id"], round(i["x"] + dx), round(i["y"] + dy)))
        if cerca:
            raise SystemExit(f"moneda {m['coin']} pegada a {cerca[:4]}")
    print("  las 3 monedas están en lugares abiertos")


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
    revisa_techo(c)
    revisa_monedas(c)
    RK.check_rotation_safety()
    RK.check_alpha_groups()
    OUT.write_text(L.to_gmd(), encoding="utf-8")
    nt = sum(1 for o in L.objects if o.get(36) == 1)
    if ab_visible.main(OUT):
        raise SystemExit("hay piezas que el juego no dibujaría bien")
    print(f"objetos {len(L.objects)} (triggers {nt}, jugables {len(want)}), grupos {L.next_group - 1}, "
          f"sin uso quitados {dropped}, {OUT.stat().st_size / 1024:.0f} KB")


if __name__ == "__main__":
    sys.exit(main())
