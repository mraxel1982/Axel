#!/bin/bash
# mallas14.sh: las mallas de la v11 con los espejos unidos al coche, mas el reflejo del piso y los detalles (rejillas, luces, placas) sacados del mismo coche 3D. Quedan en v14/malla
set -e
cd "$(dirname "$0")"; mkdir -p ../malla ../sal; PY=${PYTHON:-python3}; test -e ../arte || ln -s ../v11/arte ../arte
test -f ../../v11/dibujo/ras.so || g++ -O3 -march=native -std=c++17 -shared -fPIC -o ../../v11/dibujo/ras.so ../../v11/dibujo/ras.cpp
cp ../../v11/malla/*.npz ../../v11/malla/*.json ../malla/
$PY islas.py --escribe > /dev/null; $PY detalles.py > /dev/null; $PY e_reflejo.py > /dev/null
echo "listo: $(ls ../malla/*.npz | wc -l) mallas"
