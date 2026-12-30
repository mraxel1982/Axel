#!/bin/bash
# build.sh: arma la v16 completa. La calle, la cinematica y el vidrio se recortan de la 15.2 terminada; todo lo demas sale de esc01.py ... esc15.py.
# La primera vez hace falta: entrada/ref16 (la portada y las imagenes de estilo), Blender como modulo de Python (bpy) para las escenas de b3/, y las piezas de la v15 (../v15/build.sh).
set -e
D="$(cd "$(dirname "$(realpath "$0")")" && pwd)"; cd "$D"; mkdir -p sal sal/chk pz b3/r ../salida; P=${PYTHON:-python3}; BL=${BLENDER:-$P}
for n in gdsim gdsim_visg; do test -x ../gdsim/$n || g++ -O2 -march=native -std=c++17 -pthread -o ../gdsim/$n ../gdsim/$n.cpp; done
if ! test -f base/base17u.txt; then                                            # lo que se queda de la 15.2: 83.76-107.42 s
  test -f ../v15/sal/v15.txt || ../v15/build.sh
  base/mide.sh "$D/../v15/sal/v15.txt" "$D/base/vis"; $P base/corta.py ../v15/sal/v15.txt base/vis 12 base/corte.txt; $P base/poda.py; $P base/uno.py
fi
if ! test -f pz/z_mano.npz && ! ls pz/*.npz > /dev/null 2>&1; then             # escenas 3D -> imagenes con luz -> piezas (horas la primera vez)
  test -x pinta/pinta || g++ -O3 -march=native -std=c++17 -pthread -o pinta/pinta pinta/pinta.cpp
  (cd b3; for s in s0[1-9].py s1[0-5].py; do $BL $s; done)
  for c in c0[1-9].py c1[0-6].py; do test -f $c && $P -W ignore $c; done
fi
LISTA=sal/quita.json
if ! test -f $LISTA; then                                                       # que piezas se pueden quitar sin que se note, parte por parte
  $P -W ignore todo17.py "$D/sal/k"; vis/todas.sh "$D/sal/k.txt" "$D/vis/k_"; vis/base3.sh "$D/sal/k.txt" "$D/vis/b3_"; (cd ../gdsim; ./gdsim_visg --level "$D/sal/k.txt" --w 1008 --h 432 --quieto --t0 83.8 --t1 107.4 --fps 30 --vis "$D/sal/base.vis" --tiempos "$D/sal/base.tie" --out /dev/null); (cd vis; $P quita.py ../$LISTA)
fi
fin/final.sh a "$D/$LISTA"; $P cifras17.py sal/ar.txt; fin/final.sh b "$D/$LISTA"      # dos veces: las cifras de las esquinas son las del propio nivel
$P -I fin/escribe.py sal/br.txt ../salida/Close_to_Miz_version_16.1.gmd
