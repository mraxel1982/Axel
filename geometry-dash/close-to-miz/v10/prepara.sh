#!/bin/bash
# prepara.sh: compila el simulador y saca de la version 9 lo que el generador necesita (una sola vez)
set -e
cd "$(dirname "$0")"; mkdir -p datos
test -f ../entrada/Close_to_Miz_version_9.gmd || { echo "Falta entrada/Close_to_Miz_version_9.gmd"; exit 1; }
for n in gdsim gdsim_vis gdsim_pos gdsim_visg gdsim_perf; do g++ -O2 -march=native -std=c++17 -pthread -o ../gdsim/$n ../gdsim/$n.cpp & done; wait
python3 -I - "$PWD" <<'PY'
import sys
H = sys.argv[1]; sys.path[:0] = [H, H + '/../lib']
import gmd
open(H + '/datos/v9.txt', 'w').write(gmd.load(H + '/../entrada/Close_to_Miz_version_9.gmd')[2])
import core
core.Level().save_txt(H + '/datos/v9t.txt')        # la v9 con los portales de velocidad puestos justo en el golpe
PY
# --viejo: el recorrido de la camara se midio con los tiempos de antes de la v13; asi el decorado cae siempre en el mismo sitio
(cd ../gdsim && ./gdsim --viejo --level ../v10/datos/v9t.txt --t0 0 --t1 154 --fps 60 --cam 2>/dev/null | grep '^[0-9.]* px' > ../v10/datos/cam.txt)
echo "listo: $(wc -l < datos/cam.txt) posiciones de camara"
