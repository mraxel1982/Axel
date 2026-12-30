#!/bin/bash
# build.sh: genera el nivel, mide lo que se ve, quita lo que sobra, ordena los triggers y escribe el .gmd
set -e
cd "$(dirname "$0")"; mkdir -p sal ../salida
test -f ../v10/datos/cam.txt || ../v10/prepara.sh
test -f malla/derrape.npz || ./geo/mallas.sh
python3 gen11.py sal/crudo.txt
./vis.sh sal/crudo.txt sal/vis
python3 tidy.py sal/crudo.txt sal/vis sal/v11.txt
python3 escribe.py sal/v11.txt ../salida/Close_to_Miz_version_11.gmd
