"""El recorrido de la versión elegida (ver ab_song)."""
from __future__ import annotations

from ab_song import SONG

if SONG == "orbit":
    from ab_gameplay_orbit import build  # noqa: F401
    NAME, FILE = "ABISMO ORBIT V2", "ABISMO_ORBIT_V2.gmd"
else:
    from ab_gameplay import build  # noqa: F401
    NAME, FILE = "ABISMO", "ABISMO.gmd"
