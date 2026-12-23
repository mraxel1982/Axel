#!/bin/bash
# prepara.sh: compila el simulador y saca de la version 8 lo que el generador necesita (una sola vez)
set -e
cd "$(dirname "$0")"
test -f entrada/Close_to_Miz_version_8.gmd || { echo "Falta entrada/Close_to_Miz_version_8.gmd"; exit 1; }
cd gdsim
for n in gdsim gdsim_vis gdsim_pos; do g++ -O2 -march=native -std=c++17 -pthread -o $n $n.cpp & done; wait
python3 -I - "$PWD" <<'PY'
import sys
sys.path.insert(0, sys.argv[1] + '/../lib')
import gmd
from v8 import FILES
open(sys.argv[1] + '/v8.txt', 'w').write(gmd.load(FILES['v8'])[2])
PY
./gdsim --level v8.txt --t0 0 --t1 154 --fps 60 --cam > ../v9/cam_v8.txt 2>/dev/null
echo "listo: $(wc -l < ../v9/cam_v8.txt) posiciones de camara"
