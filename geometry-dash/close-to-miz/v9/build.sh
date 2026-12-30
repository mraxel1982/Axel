#!/bin/bash
# build.sh: genera el nivel, mide que objetos se ven de verdad, lo optimiza y escribe el .gmd
set -e
cd "$(dirname "$0")"
python3 -I gen.py
../gdsim/vis2.sh ../v9/v9.txt ../work/vis2.txt
python3 -I finish.py v9.txt ../work/vis2.txt v9f.txt
mkdir -p ../salida && python3 -I escribe.py v9f.txt ../salida/Close_to_Miz_version_9.gmd
