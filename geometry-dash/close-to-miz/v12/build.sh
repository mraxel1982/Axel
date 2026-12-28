#!/bin/bash
# build.sh: genera el nivel, mide lo que se ve, quita lo que sobra, ordena los triggers y escribe el .gmd
# Aqui solo esta lo nuevo y lo que cambia respecto a la v11; lo demas se toma de ../v11.
set -e
cd "$(dirname "$0")"; mkdir -p sal ../salida; export PYTHONPATH=$PWD:$PWD/../v11
test -f ../v10/datos/cam.txt || ../v10/prepara.sh
test -f ../v11/malla/derrape.npz || ../v11/geo/mallas.sh
if ! test -f ../v11/malla/arranque.npz; then
  test -f ../v11/dibujo/ras.so || g++ -O3 -march=native -std=c++17 -shared -fPIC -o ../v11/dibujo/ras.so ../v11/dibujo/ras.cpp
  ${PYTHON:-python3} geo/e_arranque.py
fi
python3 ../v11/gen11.py sal/crudo.txt
../v11/vis.sh sal/crudo.txt sal/vis
python3 tapa.py sal/crudo.txt sal/vis.tap
python3 tidy.py sal/crudo.txt sal/vis sal/v12.txt
python3 ../v11/escribe.py sal/v12.txt ../salida/Close_to_Miz_version_12.gmd
