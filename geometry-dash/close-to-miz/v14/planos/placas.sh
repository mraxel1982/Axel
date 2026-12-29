#!/bin/bash
# placas.sh: convierte las 6 imagenes de la calle y la del carro (entrada/ref14) en capas recortadas, sus reflejos en el piso, y todo ello en piezas del juego (v14/placas)
# Hace falta Python con numpy y opencv (se puede elegir con PYTHON=...). Los numeros son cuantas piezas lleva cada capa.
set -e
cd "$(dirname "$0")"; mkdir -p ../sal ../placas; PY=${PYTHON:-python3}
for n in r1_parque.jpg r2_callejon.jpg r3_metro.jpg r4_puente.jpg r5_cruce.jpg r6_viaducto.jpg carro.png; do test -f ../../entrada/ref14/$n || { echo "Falta entrada/ref14/$n"; exit 1; }; done
test -x ../pinta/pinta || g++ -O3 -march=native -ffast-math -fopenmp -std=c++17 -o ../pinta/pinta ../pinta/pinta.cpp
for p in avenida p2 lejos_a medio_a cerca_a via_a calle_b calle_c cielo suelto piso franja heroe; do $PY $p.py > /dev/null; done
$PY ajusta_todo.py cielo=800 lejos_a=1300 via_a=480 tren=240 medio_a=2350 cerca_a=2650 cerca_b=3300 medio_b=1700 lejos_b=950 cerca_c=850 via_c=260 tren_c=240 medio_c=1600 lejos_c=1000 puente_c=760 agua_c=560 metro=780 mata_d=230 mata_i=230
$PY ajusta_suelo.py r_cerca_a=300 r_cerca_b=330 r_cerca_c=120 r_medio_a=340 r_medio_b=170 r_medio_c=140 r_metro=90 asf1=190 asf2=190 bordillo=130 banqueta=80 luna1=90 luna2=50 fr1=130 fr2=140 fr3=170 fr4=130 fr5=210 fr6=120
$PY heroe.py hlejos=800 hcerca=2000 hpiso=950 hcarro=1550 hreflejo=521
$PY niveles.py
