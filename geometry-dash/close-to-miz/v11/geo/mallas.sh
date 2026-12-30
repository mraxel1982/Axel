#!/bin/bash
# mallas.sh: convierte las imagenes de referencia (entrada/ref) y el coche 3D en capas de triangulos, y las deja en v11/malla
# Hace falta Python con numpy, Pillow y opencv (se puede elegir con PYTHON=...).
set -e
cd "$(dirname "$0")"; mkdir -p ../ver ../malla; PY=${PYTHON:-python3}
for n in p_pista p_calle p_mujer p_hoja p_juego g4_corona g6_torre g7_cara; do test -f ../../entrada/ref/$n/000.png || { echo "Falta entrada/ref/$n/000.png"; exit 1; }; done
g++ -O3 -march=native -std=c++17 -o tri tri.cpp
g++ -O3 -march=native -std=c++17 -shared -fPIC -o ../dibujo/ras.so ../dibujo/ras.cpp
printf '%s\n' "e_pista.py" "e_pista.py ligera" "e_calle.py" "e_mujer.py" "e_cabina.py" "e_salida.py" "e_rueda.py" "e_tras.py" "e_frente.py" "e_juego.py" "e_gifs.py cara" "e_gifs.py torre" "e_gifs.py corona" | OMP_NUM_THREADS=1 xargs -P 4 -I{} sh -c "$PY {} > /dev/null"
$PY e_carrera.py > /dev/null
echo "listo: $(ls ../malla/*.npz | wc -l) mallas"
