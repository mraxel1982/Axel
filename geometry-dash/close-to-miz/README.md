# Close to Miz, versión 16.1 (Geometry Dash 2.2)

Generador del nivel **Close to Miz**. La versión 16 rehizo el nivel completo, de principio a fin. De la 15.2 solo se conservan
la calle y la cinemática (83.9–106.8 s), tal cual. Todo lo demás es nuevo: lugares, recorrido, obstáculos y animaciones.

| Segundos | Parte | Cómo se juega |
|---|---|---|
| 0–15 | Ciudad, puente colgante y agua, de noche | cubo; al final cae por una alcantarilla abierta |
| 15–20 | Alcantarilla con ácido y vapor | cubo |
| 20–30 | Vecindad al amanecer | cubo |
| 30–38 | Aeropuerto: asientos, maletas y un escáner que se pone verde al pasar | cubo |
| 38–46 | El avión despega y vuela, visto por dentro | cubo |
| 46–53 | El avión cae y el cubo baja en paracaídas | nave |
| 53–61 | Bosque con niebla y rayos de sol | cubo |
| 61–76 | Casas al anochecer y fiesta por dentro; dos personas se conocen y salen de la mano | cubo |
| 76–84 | Autobús y calle de la ciudad | cubo |
| 84–107 | Calle y cinemática de la 15.2 | cubo; la cinemática no se juega |
| 107–114 | Espacio, con el corazón como sol, y caída a la Tierra | nave |
| 114–122 | Campo con reflejo en el agua | onda doble |
| 122–137 | El estilo del dibujo cambia con cada golpe del bajo | cubo y nave |
| 137–147 | Muelle de noche: llegan los coches de la cinemática y la pareja se abraza | cubo en una lancha |
| 147–156 | Las manos de la portada, los datos del nivel en las esquinas y fundido a negro | no se juega |

Todo sigue el ritmo de la canción (126 BPM). Los obstáculos son del lugar donde salen (ácido, maletas, ramas, copas,
asteroides…), no siempre pinchos.

La 16.1 corrige dos cosas de la 16: el cubo atravesaba los bloques en el juego (ver *Por qué el cubo atravesaba los bloques*) y
había cosas flotando. Solo se ha probado con el simulador de esta carpeta.

**Esto no tiene que ver con el add-on de Minecraft de este repositorio.** Está en su propia carpeta y no
toca nada de lo demás.

## Qué no está aquí

- El nivel jugable (`.gmd`) de ninguna versión: el repositorio es público.
- La canción, ni los niveles y videos de otros creadores que se usaron como referencia.
- Las imágenes de referencia, ni las mallas y las piezas que salen de ellas (`v16/pz/`, `v15/placas/`, `v11/malla/`).

## Cómo volver a crear el nivel

1. Pon el archivo de la versión 9 en `entrada/Close_to_Miz_version_9.gmd`.
2. Pon las imágenes de referencia en `entrada/ref/<nombre>/000.png`. Los nombres son `p_pista`, `p_calle`, `p_mujer`,
   `p_hoja`, `p_juego`, `g4_corona`, `g6_torre` y `g7_cara`.
3. Pon las de la calle y la del coche en `entrada/ref14/`: `r1_parque.jpg`, `r2_callejon.jpg`, `r3_metro.jpg`,
   `r4_puente.jpg`, `r5_cruce.jpg`, `r6_viaducto.jpg` y `carro.png`.
4. Pon la portada de la canción y las imágenes de estilo en `entrada/ref16/`, con los nombres que piden `v16/c14.py` y
   `v16/manos/partes.py`, y la canción en `entrada/cancion.wav` si quieres hacer videos.
5. `./v15/build.sh` hace la 15.2, de donde salen la calle y la cinemática. Prepara lo necesario la primera vez (compila el simulador, hace las mallas de los coches y convierte las
   imágenes en piezas), genera el nivel, quita lo que nunca se ve, apaga en cada toma lo que no se alcanza a ver, aligera la
   calle, marca el poco detalle, ordena los triggers y escribe `salida/Close_to_Miz_version_15.2.gmd`.
6. `./v16/build.sh` recorta de ahí la calle y la cinemática, hace las escenas 3D y sus piezas, arma las partes nuevas, corre un
   robot que las juega, quita las piezas que no se notan, ordena los triggers y escribe `salida/Close_to_Miz_version_16.1.gmd`.

La v15 tarda unos diez minutos la primera vez. La v16 tarda horas la primera vez, por las escenas 3D, y unos cuatro minutos después. Hace falta `g++`, Python 3 con `numpy` y `Pillow`;
para las mallas, las imágenes y la v16 también `opencv`, `shapely` y `scipy`; para las escenas 3D, Blender como módulo de Python (`bpy`), y para `work/salto.py`, `opencv` y `scipy`
(se puede usar otro Python con `PYTHON=ruta ./v15/build.sh`), y `ffmpeg` solo para el video.

Con las mismas piezas (`v15/placas/`) el nivel sale siempre idéntico. Si se vuelven a sacar de las imágenes, a la vista es lo
mismo pero las piezas no coinciden una por una: el ajuste reparte el trabajo entre hilos y no siempre suma en el mismo orden.

## Cómo están hechas las partes nuevas

- **Escenas 3D con luz de verdad** (`v16/b3/`): cada lugar se modela con código en Blender (`b3.py`, `util.py`, `casas.py` y un
  `s*.py` por lugar) y se fotografía por capas, de lo más lejano a lo más cercano, con sus sombras y sus reflejos.
- **De imagen a piezas** (`v16/ajusta17.py`, `v16/c*.py`): cada capa se aproxima con cientos de rectángulos, triángulos, círculos y
  manchas suaves, con el mismo `pinta.cpp` de la calle.
- **Un archivo por lugar** (`v16/esc01.py` a `esc15.py`): coloca las capas, cada una a su distancia, y anima cada cosa. `e17.py` y
  `vida17.py` son el motor: planos, agua, nubes, luces y ciclos.
- **Personas** (`v16/gente17.py`, `actor17.py`): cuerpos con articulaciones, con pasos de baile distintos.
- **Lo que se juega** (`v16/juego17.py`, `fis17.py`): la física de cubo, nave y onda. Un robot (`ruta17.py`) recorre las partes
  nuevas cada vez que se arma el nivel y dice si llega vivo y qué toques caen fuera del ritmo.
- **La calle y la cinemática** (`v16/base/`): se recortan de la 15.2 terminada, con todo lo que necesitan para verse igual.
- **Quitar lo que no se nota** (`v16/vis/`): el simulador calcula, cuadro por cuadro, cuánto cambiaría la imagen sin cada pieza y quita
  las que menos: 49 342 en todo el nivel.
- **El editor** (`v16/fin/orden17.py`): los triggers van en escalones con etiqueta, por lugar y por función, sin encimarse, y arriba a la
  izquierda dice "hola".
- **Las cifras de las esquinas** (`v16/cifras17.py`) son las del propio nivel. Escribir otro número cambia cuántas piezas se usan, así que se
  busca el que coincide.

## Cómo están hechos los fondos de la calle y la cinemática

- **Los edificios de la calle** (`v15/arq15.py`): la cámara solo se desliza de lado, así que un punto que está al doble de
  distancia avanza la mitad y su altura en la pantalla nunca cambia. Con esa regla cada casa es una caja. Su muro de lado son
  tiras, cada una a la distancia de su orilla más lejana; la siguiente, más cercana, le tapa lo que sobra, y por eso el muro se
  abre y se cierra solo, sin que nada gire ni crezca. Lo que está a la misma distancia comparte un solo trigger. Las casas de
  cerca y la estación están en `casas15.py`, `cruce15.py` y `estacion15.py`; la avenida y las manzanas de atrás, en
  `medio15.py` y `callejon15.py`; el río y el puente, en `muelle15.py`; las torres, el viaducto y el tren, en `lejos15.py`.
- **De imagen a piezas** (`v15/planos/` y `v15/pinta/`): así salen el cielo, la luna, el asfalto, las plantas del frente y la
  primera toma de la cinemática. Cada imagen se recorta en capas, se borra lo que no es fondo y se rellena lo que quedaba
  tapado. `pinta.cpp` aproxima cada capa con unos cientos o miles de rectángulos, triángulos, círculos y manchas suaves: los
  pone uno por uno donde más error quitan, los ajusta todos a la vez y tira los que no aportan. `v15/placa.py` coloca cada capa
  a su distancia.
- **El piso mojado**: en la calle, cada casa, ventana, letrero y farol se repite boca abajo en su mismo plano
  (`v15/reflejos15.py`), y lo que se toca también (`v15/juego14.py`). El asfalto es rugoso, así que una luz no se refleja
  como un punto ni como una raya acostada: se corre hacia abajo. Por eso cada una es un brillo suave y alargado, más ancho y
  más tenue cuanto más lejos queda de lo que refleja, con unas hebras que tiemblan. En la cinemática, cada cosa se repite de
  cabeza bajo su línea de piso (`v15/mojado.py`), las luces se corren igual, y los coches se dibujan desde una cámara puesta
  bajo el suelo (`v15/geo/e_reflejo.py`).
- **Prender y apagar sin que se vea**: cada pieza de la calle está prendida solo un rato. El momento sale de la geometría:
  cuándo entra por la orilla, contando su brillo, y cuándo la tapa o la destapa la esquina de una casa (`velo`, `tras` y
  `se_ve`). `work/salto.py` busca los que quedaron mal: atrasa todos los cambios 0.05 s y compara cuadro por cuadro.
- **La física** (`v15/fuerzas.py`): todo se calcula en metros y segundos y se pasa a la pantalla con la cámara de cada toma.
- **Escenarios de la cinemática** (`v15/recta*.py`, `v15/carrera2.py`): se dibujan con código, con bordes limpios y en
  planos de profundidad. `plato.py` es el "plató": guarda una sola vez el decorado de la recta de salida y lo filma con otra
  cámara, otros coches y otra gente en cada toma, en lugar de repetirlo. La primera toma (`v15/heroe.py`) sale de una imagen.
- **Coches, retrato y derrape**: arte geométrico. Los coches salen de un modelo 3D propio de pocas caras
  (`v11/geo/lp.py`); el retrato, de una imagen convertida en triángulos (`v11/geo/escena.py` y `tri.cpp`). El derrape son
  41 dibujos a 40 por segundo, y cada uno sigue creciendo y avanzando hasta el siguiente.
- **Personas** (`v15/esqueleto.py`): cuerpos con articulaciones; cada parte gira sobre la suya.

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

## Por qué el cubo atravesaba los bloques

El juego reparte los objetos en casillas de 100x100 según su **centro** y solo revisa los choques con los de la casilla del
jugador y las ocho vecinas. La 16 tenía bloques invisibles de hasta 6 249 unidades de largo: con el centro tan lejos, para el
juego no estaban ahí. En la 15.2 el más largo medía 159 y no pasaba. Desde la 16.1 todo lo que se toca va en trozos de 120x120
o menos (`trozos` en `v16/juego17.py`), también los pinchos invisibles y los portales. Cada trozo de un teletransporte lleva su
propia altura de salida, porque el juego la cuenta desde el centro del trozo. `work/alcance.py` recorre el camino del robot y
avisa si toca algo cuyo centro queda fuera de las casillas vecinas: en la 16 salen 32 piezas; en la 16.1, ninguna.

## Cuánto pesa

| | 15.2 | 16.1 |
|---|---|---|
| Objetos | 208 579 | 216 124 |
| Triggers | 24 714 | 17 097 |
| Archivo | 5.24 MB | 5.0 MB |
| Piezas que quita el poco detalle | 36 978 | 46 344 |

Milisegundos por cuadro calculados por parte (sirven para comparar, no como promesa; la 13 tenía 11.9 en la cinemática y fue a
120 fps estables en el celular donde se probó):

| Parte | De media | La vez que más | De media, con poco detalle |
|---|---|---|---|
| Inicio (0–15 s) | 11.9 | 13.1 | 10.6 |
| Alcantarilla | 12.6 | 13.4 |  |
| Vecindad | 13.6 | 14.7 | 11.3 |
| Aeropuerto | 11.5 | 12.0 |  |
| Avión | 9.9 | 10.3 |  |
| Paracaídas | 10.8 | 11.7 |  |
| Bosque | 11.5 | 12.0 |  |
| Casas | 10.7 | 11.6 |  |
| Fiesta | 11.9 | 12.5 | 11.6 |
| Autobús y calle de la ciudad | 11.7 | 12.5 |  |
| Calle | 11.8 | 12.5 | 10.8 |
| Cinemática | 12.0 | 13.1 | 10.6 |
| Vidrio | 10.6 | 12.3 |  |
| Espacio | 12.0 | 12.7 | 11.0 |
| Campo | 11.4 | 13.5 | 10.7 |
| Cambios de estilo | 10.1 | 10.8 |  |
| Muelle | 11.4 | 12.4 | 10.7 |
| Manos | 9.6 | 11.6 |  |

## Cómo se aligeró la calle y la cinemática

El juego reparte el trabajo en 240 pasos por segundo. Una pieza decorativa normal se recoloca una vez por cuadro dibujado,
pero si alguno de sus grupos gira o crece, se recoloca en **cada paso**. En la 12.1 eso le pasaba a casi todo el
decorado, porque los escenarios seguían a la cámara y crecían con ella. Desde la v13:

- cada toma usa una cámara quieta; lo que no tiene que moverse no lleva ningún trigger;
- lo que no sale en la toma está aparcado y apagado, y se comparte entre tomas en lugar de repetirse;
- casi todo lo que crece se actualiza 60 veces por segundo, no 240 (`golpes` en `noche.py`);
- lo que parpadea cambia de transparencia, no se quita y se pone: así el juego no tiene que rehacer la lista de dibujo.

En la 14 la calle tenía el doble de piezas a la vez que en la 13. La 14.1 y la 15 la aligeran así (`v15/asoma.py` y
`v15/pintado.py`):

- **Quitan las piezas que no se notan.** `gdsim_visg --poda` calcula, cuadro por cuadro, cuánto cambiaría la imagen sin cada
  pieza de los fondos y quita las 9 137 que menos, sin dejar que se junten cambios en un mismo cuadrito. A lo delgado que
  sostiene algo (cables, barandales, barrotes, letreros) se le pone un límite más estricto, y también a lo que pasa en un
  momento, porque quitarlo ahorra poco. Luego lo repasa con el triple de cuadros y devuelve las que hacían falta. Los bloques,
  los pinchos, la gente, los coches, la lluvia y los arbustos del frente no entran.
- **Prenden cada pieza solo mientras se ve**, en 88 grupos de piezas que asoman más o menos a la vez. Los grupos se prenden
  en instantes compartidos: cada vez que entra algo, el juego repasa su lista de dibujo, y así la repasa una vez y no quince.
- **Reparten el orden de pintado en cinco capas.** El juego lleva una lista de dibujo por capa y, cuando entra una pieza,
  repasa las que van después de ella en su lista. `gdsim --entradas` dice qué entra en cada cuadro, y con eso se corta por
  donde menos se repasa. Quien tapa a quien no cambia.
- **Mueven todo lo que late con un solo reloj de un compás**, en las semicorcheas de la canción, en lugar de uno por letrero.
- **Usan un solo *enlace de vista* por pieza.** El trigger 3662 hace que todas las piezas de un grupo entren y salgan juntas de
  la pantalla. En el simulador, con dos a la vez uno mete la pieza y el otro la saca en cada cuadro.

| Trabajo por paso | 12.1 | 13 | 14.1 | 15.2 | 15.2 con poco detalle |
|---|---|---|---|---|---|
| Calle (83.9–91.4 s) | 7 683 | 2 888 | 1 130 | 1 339 | 913 |
| Cinemática (91.4–106.1 s) | 35 395 | 1 850 | 2 769 | 2 795 | 2 025 |
| Vidrio (106.1–107.4 s) | 12 406 | 6 740 | 6 813 | 6 883 | 6 448 |
| Recuerdo de la carrera (131.4–133.3 s) | 17 674 | 1 695 | 1 704 | 1 704 | 1 596 |

| Milisegundos por cuadro | 12.1 | 13 | 14.1 | 15.2 | 15.2 con poco detalle |
|---|---|---|---|---|---|
| Calle | 15.3 | 12.2 | 12.7 | 13.0 | 11.5 |
| Cinemática | 23.9 | 11.9 | 13.0 | 12.9 | 11.2 |
| Vidrio | 14.6 | 12.9 | 12.9 | 12.9 | 12.6 |
| Recuerdo de la carrera | 16.7 | 10.5 | 10.5 | 10.6 | 9.8 |

| Piezas activas en la calle | 12.1 | 13 | 14.1 | 15.2 | 15.2 con poco detalle |
|---|---|---|---|---|---|
| De media | 4 740 | 5 562 | 8 970 | 9 074 | 6 693 |
| La vez que más | 4 958 | 6 080 | 10 299 | 10 261 | 7 618 |

El trabajo por paso son las piezas que se recolocan en cada paso (crecer cuenta 3.8, girar 1.4 y seguir 0.6). Los
milisegundos salen de un modelo ajustado con capturas del juego real; sirven para comparar, no como promesa: la 13 tenía 11.9
de media en la cinemática y en el celular donde se probó fue a 120 fps estables. La calle pone más piezas a la vista que la de
la 13, pero sus capas avanzan con triggers Move, que se recolocan una vez por cuadro y no en cada paso. La 15.2
completa tiene 208 579 objetos y 24 714 triggers (la 14.1, 203 504 y 22 768; la 13, 170 804 y 20 301).

**Modo de poco detalle.** `poco.py` marca como alto detalle (clave 103) unas 37 000 piezas: brillos suaves, hojas, gotas,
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
| `v16/` | El nivel completo menos la calle y la cinemática: las escenas (`esc01.py` a `esc15.py`), el motor (`e17.py`, `vida17.py`), lo que se juega (`juego17.py`, `fis17.py`), las comprobaciones (`rev17.sh`, `juega17.py`, `tresmonedas.py`, `escape17.py`, `dificil17.py`) y los pasos finales (`fin/`). |
| `v16/b3/`, `v16/pinta/` | Escenas 3D y su paso a piezas. |
| `v16/base/`, `v16/vis/` | El recorte de la 15.2 y las piezas que no se notan. |
| `v15/` | La calle y la cinemática: lo que cambia respecto a la v11 (el resto se toma de `../v11`): la calle (`previa.py`; los edificios, en `arq15.py` y los demás `*15.py`; `juego14.py`, lo que se toca; y las piezas sueltas de `calle*.py`), la cinemática (`guion.py` con la lista de tomas y cámaras, `cinema.py`, `heroe.py`, `tomas.py`, `carrera2.py`, `derrape2.py`), el plató y la recta (`plato.py`, `recta.py`, `recta2.py`), física, piso mojado y detalle de los coches (`fuerzas.py`, `mojado.py`, `detalle.py`), personas (`esqueleto.py`), física del cubo (`fisica.py`, `ruta.py`), piezas tapadas (`tapa.py`), la calle pieza por pieza (`asoma.py`) y su orden de pintado (`pintado.py`), poco detalle (`poco.py`) y orden final (`tidy.py`). |
| `v15/planos/`, `v15/pinta/` | De imagen a capas y de capas a piezas (`placas.sh` lo hace todo). |
| `v11/` | El generador anterior: núcleo (`core.py`), dibujo (`prim.py`, `vec.py`), planos y cámara (`shot.py`), partitura de la canción (`song.py`), escenas (`n1.py` a `n11.py`), tramo de noche (`previa.py`), cinemática (`cinema.py`, `cine.py`, `carrera.py`, `vidrio.py`), arreglos de todo el nivel (`global11.py`, `e_g.py`), limpieza y orden de triggers (`tidy.py`) y escritura del `.gmd` (`escribe.py`). |
| `v11/geo/` | De imagen o modelo 3D a triángulos (`mallas.sh` hace todas las mallas). |
| `v11/dibujo/` | Modelos 3D propios (coche, personas) y su paso a dibujos planos. |
| `v11/arte/` | Esos dibujos ya hechos. |
| `v15/geo/` | Los dibujos del arranque, el reflejo de los coches en el piso y sus detalles, sacados del mismo coche 3D (`mallas14.sh`). |
| `v10/`, `v9/` | Los generadores anteriores. De la v10 se usan `prepara.sh` y los fondos de `v10/fit/`. |
| `gdsim/` | Simulador propio en C++ que dibuja el nivel sin abrir el juego. El origen de su tabla de objetos está en `LICENCIAS_DATOS.md`. |
| `lib/` | Lectura de archivos `.gmd` y paso de posición X a segundos. |
| `work/` | Comprobaciones. Se ejecutan desde `gdsim/`. |

## Comprobaciones

De la v16, desde `v16/`, con `N=sal/br.txt`:

```bash
./rev17.sh $N                                   # pinchos, claves, grupos vacíos, franjas al morir, celdas, formato y límites
python3 juega17.py $N sal/b.seg.json sal/juega  # un robot juega el archivo terminado, no lo que el generador cree haber puesto
python3 tresmonedas.py sal/b.cubo               # las 3 monedas están libres y se alcanzan sin morir
python3 escape17.py sal/b.txt 0.5:15.2:15       # que no se pueda salir de la pantalla por ningún lado
python3 vis/carga17.py $PWD/$N                  # milisegundos calculados por parte
python3 cmp17.py $N otro.txt 0 30 2             # en qué cambia la imagen entre dos versiones
python3 -I ../work/alcance.py $N sal/b.cubo     # que el juego sí revise cada cosa que se toca
```

De la calle y la cinemática:

Desde `gdsim/`, con `N=$PWD/../v15/sal/v15.txt`:

```bash
python3 -I ../work/franja.py $N --tarde 1                # ninguna barra negra fuera de su sitio (también con --fase .3, .6, .9)
python3 -I ../work/fases.py $N 91 99 .1                  # la imagen no depende de en qué fracción de paso llegue el jugador
python3 ../work/salto.py $N ../work/salto.jpg            # cosas de la calle que aparecen, desaparecen o quedan flotando de golpe
python3 -I ../work/muerte.py $N 84 91                    # al morir en la calle no asoma ninguna franja negra en las orillas
python3 -I ../work/coste.py $N 91.5 106 .5               # trabajo del juego por ventana y milisegundos calculados
python3 -I ../work/quienes.py $N $PWD/../v15/sal/quien.json 95,95.5   # qué grupos cuestan más ahí y qué función los pidió
python3 -I ../work/sinhd.py $N $PWD/../v15/sal/poco.txt  # el nivel como queda con el modo de poco detalle, para revisarlo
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
python3 -I ../work/difdura.py $PWD/../v15/sal/crudo.txt $N 83 108   # el nivel ordenado se ve igual que el crudo
python3 -I ../work/difcuad.py $PWD/../v15/sal/crudo.txt $N ../work/dif.jpg 97.5,101.3   # dónde cambian dos niveles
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
