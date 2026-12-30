#!/bin/bash
# build.sh: genera el nivel, mide lo que se ve, quita lo que sobra, ordena los triggers y escribe el .gmd
set -e
cd "$(dirname "$0")"; mkdir -p sal ../salida
test -f datos/cam.txt || ./prepara.sh
python3 gen.py sal/crudo.txt
./vis.sh sal/crudo.txt sal/vis
python3 tidy.py sal/crudo.txt sal/vis sal/v10.txt
python3 escribe.py sal/v10.txt ../salida/Close_to_Miz_version_10.gmd
