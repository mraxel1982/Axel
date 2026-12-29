#!/bin/bash
# build.sh: genera el nivel, mide lo que se ve, quita lo que sobra, marca el poco detalle, ordena los triggers y escribe el .gmd
# Aqui solo esta lo nuevo y lo que cambia respecto a la v11; lo demas se toma de ../v11.
set -e
cd "$(dirname "$0")"; mkdir -p sal placas ../salida; export PYTHONPATH=$PWD:$PWD/../v11
test -f ../v10/datos/cam.txt || ../v10/prepara.sh
test -f ../v11/malla/derrape.npz || ../v11/geo/mallas.sh
if ! test -f ../v11/malla/arranque.npz; then
  test -f ../v11/dibujo/ras.so || g++ -O3 -march=native -std=c++17 -shared -fPIC -o ../v11/dibujo/ras.so ../v11/dibujo/ras.cpp
  ${PYTHON:-python3} geo/e_arranque.py
fi
test -f malla/reflejo.npz || geo/mallas14.sh        # el reflejo y los detalles de los coches
test -f placas/hcarro.npz || planos/placas.sh       # las imagenes del usuario convertidas en piezas
export AUTOR=$PWD/sal/autor.txt                     # que funcion dibuja cada pieza: lo usan tapa.py y tidy.py (poco.py)
QUIEN=sal/quien.json python3 -W ignore gen11.py sal/crudo.txt
../v11/vis.sh sal/crudo.txt sal/vis
python3 tapa.py sal/crudo.txt sal/vis.tap
python3 asoma.py sal/crudo.txt sal/vis.calle
python3 -W ignore tidy.py sal/crudo.txt sal/vis sal/v15.txt
python3 pintado.py sal/v15.txt                      # las capas de pintado de la calle, cortadas por donde menos trabajo dan
python3 escribe.py sal/v15.txt ../salida/Close_to_Miz_version_15.1.gmd
