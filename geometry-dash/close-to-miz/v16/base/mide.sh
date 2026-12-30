#!/bin/bash
# mide.sh NIVEL PREFIJO : que piezas se ven en cada paso de fisica, 83.7-107.6 s, en 12 tramos (4 a la vez)
export D="$(cd "$(dirname "$(realpath "$0")")/.." && pwd)"
S=$D; cd $D/../gdsim
seq 0 11 | xargs -P 4 -I{} bash -c 'a=$(python3 -c "print(83.7+{}*2)"); b=$(python3 -c "print(83.7+{}*2+2)"); $D/../gdsim/gdsim_visg --level '"$1"' --t0 $a --t1 $b --fps 240 --w 1008 --h 432 --vis '"$2"'.{} --out /dev/null > /dev/null 2>&1'
echo listo > $2.listo
