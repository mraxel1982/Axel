# Close to Miz, versión 14.1 (Geometry Dash 2.2)

Generador del nivel **Close to Miz**. Toma la versión 9, conserva su recorrido y rehace la parte visual. La versión 14
vuelve sobre el centro del nivel (83.9–107 s) con lo que se vio al jugar la 13, que ya iba a 120 fps sin caídas:

- **La calle** (83.9–91.4 s) sale ahora de las imágenes de referencia: el cruce, el callejón y el puente, separados en capas
  que se mueven cada una a su distancia. Encima se mueven los faroles, el tren, los árboles, la gente, los coches, la lluvia y
  las plantas que pasan pegadas a la cámara. Ya no están el perro ni las paredes que parecían bloques inclinados.
- **El principio de la cinemática va con calma**: antes eran siete tomas de 0.7 a 1.4 s; ahora son cinco, y la primera dura 2.9.
- **Física en todas las tomas**: suspensión con resorte y amortiguador, llantas que giran lo que el coche avanza, y agua, humo,
  chispas y conos que vuelan con tiro parabólico y caen.
- **Reflejos y sombras calculados**: el asfalto mojado refleja lo que tiene encima, coches incluidos, y las sombras del neón se
  calculan ladrillo por ladrillo.

La 14.1 es la misma 14 con la calle más ligera: se ve igual con 22 % menos piezas a la vez.

Todo sigue el ritmo de la canción (126 BPM). Lo que se toca (bloques, pinchos, orbes, monedas) es igual que en la 13. El
resto del nivel es el de la versión 11, salvo el fondo de 131.4–133.3 s, que recuerda la carrera.

**Esto no tiene que ver con el add-on de Minecraft de este repositorio.** Está en su propia carpeta y no
toca nada de lo demás.

## Qué no está aquí

- El nivel jugable (`.gmd`) de ninguna versión: el repositorio es público.
- La canción, ni los niveles y videos de otros creadores que se usaron como referencia.
- Las imágenes de referencia, ni las mallas y las piezas que salen de ellas.

## Cómo volver a crear el nivel

1. Pon el archivo de la versión 9 en `entrada/Close_to_Miz_version_9.gmd`.
2. Pon las imágenes de referencia en `entrada/ref/<nombre>/000.png`. Los nombres son `p_pista`, `p_calle`, `p_mujer`,
   `p_hoja`, `p_juego`, `g4_corona`, `g6_torre` y `g7_cara`.
3. Pon las de la calle y la del coche en `entrada/ref14/`: `r1_parque.jpg`, `r2_callejon.jpg`, `r3_metro.jpg`,
   `r4_puente.jpg`, `r5_cruce.jpg`, `r6_viaducto.jpg` y `carro.png`.
4. `./v14/build.sh` prepara lo necesario la primera vez (compila el simulador, hace las mallas de los coches y convierte las
   imágenes en piezas), genera el nivel, quita lo que nunca se ve, apaga en cada toma lo que no se alcanza a ver, aligera la
   calle, marca el poco detalle, ordena los triggers y escribe `salida/Close_to_Miz_version_14.1.gmd`.

La primera vez tarda unos diez minutos; las siguientes, unos cuatro. Hace falta `g++`, Python 3 con `numpy` y `Pillow`;
para las mallas y las imágenes también `opencv`, `shapely` y `scipy` (se puede usar otro Python con
`PYTHON=ruta ./v14/build.sh`), y `ffmpeg` solo para el video.

Con las mismas piezas (`v14/placas/`) el nivel sale siempre idéntico. Si se vuelven a sacar de las imágenes, a la vista es lo
mismo pero las piezas no coinciden una por una: el ajuste reparte el trabajo entre hilos y no siempre suma en el mismo orden.

## Cómo están hechos los fondos

- **De imagen a piezas** (`v14/planos/` y `v14/pinta/`): cada imagen se recorta en capas (cielo, edificios de lejos, de en medio
  y de cerca, puente, árboles, piso), se borra lo que no es fondo y se rellena lo que quedaba tapado. `pinta.cpp` aproxima cada
  capa con unos cientos o miles de rectángulos, triángulos, círculos y manchas suaves: los pone uno por uno donde más error
  quitan, los ajusta todos a la vez y tira los que no aportan. `v14/placa.py` coloca cada capa a su distancia.
- **El piso mojado**: el reflejo de cada capa se calcula renglón por renglón, más borroso cuanto más lejos está de su base
  (`v14/planos/piso.py`). En la cinemática, cada cosa se repite de cabeza bajo su línea de piso en su mismo plano
  (`v14/mojado.py`), y los coches se dibujan desde una cámara puesta bajo el suelo (`v14/geo/e_reflejo.py`).
- **La física** (`v14/fuerzas.py`): todo se calcula en metros y segundos y se pasa a la pantalla con la cámara de cada toma.
- **Escenarios de la cinemática** (`v14/recta*.py`, `v14/carrera2.py`): se dibujan con código, con bordes limpios y en
  planos de profundidad. `plato.py` es el "plató": guarda una sola vez el decorado de la recta de salida y lo filma con otra
  cámara, otros coches y otra gente en cada toma, en lugar de repetirlo. La primera toma (`v14/heroe.py`) sale de una imagen.
- **Coches, retrato y derrape**: arte geométrico. Los coches salen de un modelo 3D propio de pocas caras
  (`v11/geo/lp.py`); el retrato, de una imagen convertida en triángulos (`v11/geo/escena.py` y `tri.cpp`). El derrape son
  41 dibujos a 40 por segundo, y cada uno sigue creciendo y avanzando hasta el siguiente.
- **Personas** (`v14/esqueleto.py`): cuerpos con articulaciones; cada parte gira sobre la suya.
- **Resto del nivel**: dibujos planos de borde limpio (`v11/arte/`), sacados de modelos 3D propios con
  `v11/dibujo/`, y carreteras, ciudad y público dibujados directamente con código (`v11/via.py`, `v11/ciudad.py`).

## La franja negra de la v12

Era la barra de cine de arriba, 134 unidades más abajo de su sitio. En el juego, los triggers Move, Scale y Rotate empiezan
un paso de física más tarde que los Follow. Si un Follow arranca justo después de un salto instantáneo del grupo al que
sigue, se come ese salto y todo lo que mueve queda corrido. Que pasara o no dependía de la fracción de paso en que llegara
el jugador: en la 12.1, la imagen de 147 de los 160 instantes revisados entre 91 y 107 s cambiaba según esa fracción; en la
13, la de 1; en la 14, la de ninguno.

Desde la v13, ni las barras ni los decorados siguen a la cámara: cada toma tiene su propia cámara quieta (trigger 1914), que
solo se acerca o se aleja, y lo que se mueve, plano por plano, es el escenario. La regla que queda: **nada empieza a
seguir a un grupo a menos de diez pasos de un salto de ese grupo.** `franja.py` y `fases.py` lo comprueban moviendo al
jugador fracciones de paso.

En la calle de la v13 quedaba otra, a la izquierda, solo al morir: la cámara se paraba, pero las capas avanzaban por tiempo y
seguían de largo. Desde la v14 van amarradas al jugador (*Lock to Player X*) y se paran con él. Lo comprueba `muerte.py`.

## Por qué ahora pesa menos

El juego reparte el trabajo en 240 pasos por segundo. Una pieza decorativa normal se recoloca una vez por cuadro dibujado,
pero si alguno de sus grupos gira o crece, se recoloca en **cada paso**. En la 12.1 eso le pasaba a casi todo el
decorado, porque los escenarios seguían a la cámara y crecían con ella. Desde la v13:

- cada toma usa una cámara quieta; lo que no tiene que moverse no lleva ningún trigger;
- lo que no sale en la toma está aparcado y apagado, y se comparte entre tomas en lugar de repetirse;
- casi todo lo que crece se actualiza 60 veces por segundo, no 240 (`golpes` en `noche.py`);
- lo que parpadea cambia de transparencia, no se quita y se pone: así el juego no tiene que rehacer la lista de dibujo.

La 14.1 aligera además la calle de la 14 (`v14/asoma.py`), que tenía el doble de piezas a la vez que la de la 13:

- **Quita las piezas que no se notan.** `gdsim_visg --poda` calcula, cuadro por cuadro, cuánto cambiaría la imagen sin cada
  pieza de los fondos y quita las 7 300 que menos, sin dejar que se junten cambios en un mismo cuadrito. Luego lo repasa con
  el triple de cuadros y devuelve las que hacían falta. Los bloques, los pinchos, la gente, los coches, la lluvia y los
  arbustos del frente no entran. Aparte se van unas 800 que se dibujaban sin llegar a asomar.
- **Prende cada pieza solo mientras se ve.** Las que no se ven toda la calle van en 170 grupos, cada uno con las que
  asoman más o menos a la vez, sin juntar cosas de un lugar con las del siguiente.
- **Reparte el orden de pintado en cuatro capas.** El juego lleva una lista de dibujo por capa y, cuando entra una pieza,
  repasa las que van después de ella en su lista; casi toda la calle estaba en una sola. Quien tapa a quien no cambia.
- **Un solo *enlace de vista* por pieza.** El trigger 3662 hace que todas las piezas de un grupo entren y salgan juntas de la
  pantalla. En el simulador, con dos a la vez uno mete la pieza y el otro la saca en cada cuadro.

| Trabajo por paso | 12.1 | 13 | 14 | 14.1 | 14.1 con poco detalle |
|---|---|---|---|---|---|
| Calle (83.9–91.4 s) | 7 683 | 2 888 | 1 183 | 1 130 | 729 |
| Cinemática (91.4–106.1 s) | 35 395 | 1 850 | 2 770 | 2 769 | 2 058 |
| Vidrio (106.1–107.4 s) | 12 406 | 6 740 | 6 813 | 6 813 | 6 448 |
| Recuerdo de la carrera (131.4–133.3 s) | 17 674 | 1 695 | 1 704 | 1 704 | 1 596 |

| Milisegundos por cuadro | 12.1 | 13 | 14 | 14.1 | 14.1 con poco detalle |
|---|---|---|---|---|---|
| Calle | 15.3 | 12.2 | 13.6 | 12.7 | 11.2 |
| Cinemática | 23.9 | 11.9 | 13.0 | 13.0 | 11.2 |
| Vidrio | 14.6 | 12.9 | 12.9 | 12.9 | 12.6 |
| Recuerdo de la carrera | 16.7 | 10.5 | 10.5 | 10.5 | 9.8 |

| Piezas activas en la calle | 12.1 | 13 | 14 | 14.1 | 14.1 con poco detalle |
|---|---|---|---|---|---|
| De media | 4 740 | 5 562 | 11 432 | 8 970 | 5 812 |
| La vez que más | 4 958 | 6 080 | 13 041 | 10 299 | 6 626 |

El trabajo por paso son las piezas que se recolocan en cada paso (crecer cuenta 3.8, girar 1.4 y seguir 0.6). Los
milisegundos salen de un modelo ajustado con capturas del juego real; sirven para comparar, no como promesa: la 13 tenía 11.9
de media en la cinemática y en el celular donde se probó fue a 120 fps estables. La calle de la 14 pone más piezas a la vista,
pero sus capas avanzan con triggers Move, que se recolocan una vez por cuadro y no en cada paso. El nivel completo tiene
203 504 objetos y 22 768 triggers (la 14, 207 649 y 22 746; la 13, 170 804 y 20 301).

**Modo de poco detalle.** `poco.py` marca como alto detalle (clave 103) unas 37 500 piezas: brillos suaves, hojas, gotas,
nubes, algunos reflejos, la mitad del humo y las piezas más pequeñas y tenues. Con la opción *Low Detail Mode* del juego (en
la página del nivel, botón del engrane) esas piezas ni se crean. No toca nada de lo que se juega, los coches, los personajes
ni la carretera.

Guías que se siguieron: [modo de poco detalle](https://www.gdcreatorschool.com/docs/guides/deco-1/low-detail-mode/) y
[montajes ligeros](https://www.gdcreatorschool.com/docs/guides/triggers-2/making-optimized-setups/) de GD Creator School, la
[guía oficial del editor](https://www.robtopgames.com/files/GDEditor-ES.pdf) y varios hilos del foro
[gdforum](https://gdforum.freeforums.net/thread/62160/geometry-dash-cpu-gpu-heavy).

## Carpetas

| Carpeta | Contenido |
|---|---|
| `v14/` | Lo nuevo y lo que cambia respecto a la v11 (el resto se toma de `../v11`): la calle (`previa.py`, `calle14.py`, `juego14.py`, `vida14.py` y las piezas sueltas de `calle*.py`), la cinemática (`guion.py` con la lista de tomas y cámaras, `cinema.py`, `heroe.py`, `tomas.py`, `carrera2.py`, `derrape2.py`), el plató y la recta (`plato.py`, `recta.py`, `recta2.py`), física, piso mojado y detalle de los coches (`fuerzas.py`, `mojado.py`, `detalle.py`), personas (`esqueleto.py`), física del cubo (`fisica.py`, `ruta.py`), piezas tapadas (`tapa.py`), la calle pieza por pieza (`asoma.py`), poco detalle (`poco.py`) y orden final (`tidy.py`). |
| `v14/planos/`, `v14/pinta/` | De imagen a capas y de capas a piezas (`placas.sh` lo hace todo). |
| `v11/` | El generador anterior: núcleo (`core.py`), dibujo (`prim.py`, `vec.py`), planos y cámara (`shot.py`), partitura de la canción (`song.py`), escenas (`n1.py` a `n11.py`), tramo de noche (`previa.py`), cinemática (`cinema.py`, `cine.py`, `carrera.py`, `vidrio.py`), arreglos de todo el nivel (`global11.py`, `e_g.py`), limpieza y orden de triggers (`tidy.py`) y escritura del `.gmd` (`escribe.py`). |
| `v11/geo/` | De imagen o modelo 3D a triángulos (`mallas.sh` hace todas las mallas). |
| `v11/dibujo/` | Modelos 3D propios (coche, personas) y su paso a dibujos planos. |
| `v11/arte/` | Esos dibujos ya hechos. |
| `v14/geo/` | Los dibujos del arranque, el reflejo de los coches en el piso y sus detalles, sacados del mismo coche 3D (`mallas14.sh`). |
| `v10/`, `v9/` | Los generadores anteriores. De la v10 se usan `prepara.sh` y los fondos de `v10/fit/`. |
| `gdsim/` | Simulador propio en C++ que dibuja el nivel sin abrir el juego. El origen de su tabla de objetos está en `LICENCIAS_DATOS.md`. |
| `lib/` | Lectura de archivos `.gmd` y paso de posición X a segundos. |
| `work/` | Comprobaciones. Se ejecutan desde `gdsim/`. |

## Comprobaciones

Desde `gdsim/`, con `N=$PWD/../v14/sal/v14.txt`:

```bash
python3 -I ../work/franja.py $N --tarde 1                # ninguna barra negra fuera de su sitio (también con --fase .3, .6, .9)
python3 -I ../work/fases.py $N 91 99 .1                  # la imagen no depende de en qué fracción de paso llegue el jugador
python3 -I ../work/muerte.py $N 84 91                    # al morir en la calle no asoma ninguna franja negra en las orillas
python3 -I ../work/coste.py $N 91.5 106 .5               # trabajo del juego por ventana y milisegundos calculados
python3 -I ../work/quienes.py $N $PWD/../v14/sal/quien.json 95,95.5   # qué grupos cuestan más ahí y qué función los pidió
python3 -I ../work/sinhd.py $N $PWD/../v14/sal/poco.txt  # el nivel como queda con el modo de poco detalle, para revisarlo
python3 -I ../work/iguales.py otro.txt $N 0.5 83.6 5     # en qué cambia la imagen respecto a otra versión (sin la sacudida de la cámara)
python3 -I ../work/pinchos.py $N ../work/pinchos.png     # cada pincho pegado a su bloque
python3 -I ../work/monedas.py $N                         # las 3 monedas se pueden coger, y con qué margen
python3 -I ../work/poscmp_todo.py $PWD/../v10/datos/v9t.txt $N   # qué cambió de lo que se toca respecto a la v9
python3 -I ../work/valida.py $N                          # formato de cada objeto
python3 -I ../work/claves.py $N                          # colores: nada comparte color con lo que no debe
python3 -I ../work/celdas.py $N                          # objetos juntos en cada cuadro de 100x100
python3 -I ../work/beatsync.py $N                        # golpes visuales que caen en el ritmo
python3 -I ../work/sync16.py $N                          # lo mismo, por instrumento y semicorchea
python3 -I ../work/perf.py $N                            # objetos en pantalla
python3 -I ../work/fps.py $N .5                          # cuadros por segundo que se esperan (modelo aproximado)
python3 -I ../work/objs.py $N 101.3                      # qué grupos ponen más piezas a la vista en un instante
python3 -I ../work/capas.py $N 101.3                     # y cuáles pintan más superficie
python3 -I ../work/escalan.py $N 101.3                   # y cuáles se están escalando (giran.py: girando)
python3 -I ../work/censo.py $N                           # triggers de cada toma y si alguno apunta a la nada
python3 -I ../work/dibujos.py $N                         # en el derrape siempre hay un dibujo del coche
python3 -I ../work/lejos.py $N 84 107 .25                # piezas que se ven con el centro lejos de la pantalla
python3 -I ../work/difdura.py $PWD/../v14/sal/crudo.txt $N 83 108   # el nivel ordenado se ve igual que el crudo
python3 -I ../work/difcuad.py $PWD/../v14/sal/crudo.txt $N ../work/dif.jpg 97.5,101.3   # dónde cambian dos niveles
python3 -I ../work/costuras.py $N 1                      # líneas finas donde dos piezas se unen mal
python3 -I ../work/hoja.py $N ../work/hoja.jpg 4 640 84.6,92.9,101.6,105.6   # fotogramas sueltos
python3 ../work/cubo12.py $PWD/../work/cubo.txt 60 82 110.5   # recorrido del cubo en la calle, con la física del juego
python3 ../work/video11.py $N ../salida/parte.mp4 cancion.mp3 82 110.5 60 1600 720 20 ../work/cubo.txt   # video
python3 -I ../work/suave.py ../salida/parte.mp4 60 82    # todos los cuadros avanzan y no hay destellos sueltos
```

**Claves de color.** Cada pieza guarda dos números (155 y 156) que el juego usa para compartir el color entre piezas
iguales. Escritos a mano pueden juntar piezas que no tienen nada que ver: en la v11 una de ellas era el cuadro negro que
cubre la pantalla, y al final de la cinemática quedaba todo en blanco con dos bloques negros. Desde la v12 el generador
no los escribe (los pone el juego) y `claves.py` lo comprueba.

Al terminar de cargar, el juego cuenta los objetos de cada cuadro de 100x100 y, si uno pasa de 4000 (8000 cuando casi no
hay cuadros vacíos), saca del nivel. Solo pasa al jugar, no en el editor. `escribe.py` se niega a escribir un nivel con más
de 3000 en un cuadro.

El simulador es una aproximación: solo dibuja el cubo si se le da su recorrido, y no sustituye a probar el nivel en
el juego.
