# Close to Miz, versión 12 (Geometry Dash 2.2)

Generador del nivel **Close to Miz**. Toma la versión 9, conserva su recorrido y rehace la parte visual. La versión 12
rehace el centro del nivel (83.9–107 s) con escenarios nítidos en los que se mueve cada cosa por separado:

- **La calle** (83.9–91.4 s): una calle de noche con árboles al viento, hojas que caen, un tren elevado, coches, un perro
  que corre, gente, letreros, lluvia y nubes; bloques de ladrillo con neón, orbes, resortes y portal.
- **La cinemática** (91.4–107 s): catorce tomas en escenarios de tres planos de profundidad: la salida de los coches con
  humo, patinazo y chispas, que pasan a cada lado de la cámara; la carrera; el derrape de 180° que tapa la pantalla; y el
  cubo, que golpea el vidrio desde el otro lado hasta romperlo.

Todo sigue el ritmo de la canción (126 BPM). El resto del nivel es el de la versión 11, salvo el fondo de 131.4–133.3 s, que
recuerda la carrera y por eso usa los coches nuevos.

**Esto no tiene que ver con el add-on de Minecraft de este repositorio.** Está en su propia carpeta y no
toca nada de lo demás.

## Qué no está aquí

- El nivel jugable (`.gmd`) de ninguna versión: el repositorio es público.
- La canción, ni los niveles y videos de otros creadores que se usaron como referencia.
- Las imágenes de referencia, ni las mallas de triángulos que salen de ellas.

## Cómo volver a crear el nivel

1. Pon el archivo de la versión 9 en `entrada/Close_to_Miz_version_9.gmd`.
2. Pon las imágenes de referencia en `entrada/ref/<nombre>/000.png`. Los nombres son `p_pista`, `p_calle`, `p_mujer`,
   `p_hoja`, `p_juego`, `g4_corona`, `g6_torre` y `g7_cara`.
3. `./v12/build.sh` prepara lo necesario la primera vez, genera el nivel, quita lo que nunca se ve, apaga en cada toma lo
   que no se alcanza a ver, ordena los triggers y escribe `salida/Close_to_Miz_version_12.gmd`.

Tarda unos cinco minutos la primera vez y unos tres las siguientes. Hace falta `g++`, Python 3 con `numpy` y
`Pillow`; para las mallas también `opencv` (se puede usar otro Python con `PYTHON=ruta ./v12/build.sh`) y `ffmpeg`
solo para el video.

## Cómo están hechos los fondos

- **Escenarios de la calle y la cinemática** (`v12/calle*.py`, `v12/recta*.py`, `v12/carrera2.py`): se dibujan con
  código, con bordes limpios y en planos de profundidad. `plato.py` es el "plató": guarda una sola vez el decorado de la
  recta de salida y lo filma con otra cámara, otros coches y otra gente en cada toma, en lugar de repetirlo.
- **Coches, retrato y derrape**: arte geométrico. Los coches salen de un modelo 3D propio de pocas caras
  (`v11/geo/lp.py`); el retrato, de una imagen convertida en triángulos (`v11/geo/escena.py` y `tri.cpp`). El derrape son
  41 dibujos a 40 por segundo, y cada uno sigue creciendo y avanzando hasta el siguiente.
- **Personas y animales** (`v12/esqueleto.py`): cuerpos con articulaciones; cada parte gira sobre la suya.
- **Resto del nivel**: dibujos planos de borde limpio (`v11/arte/`), sacados de modelos 3D propios con
  `v11/dibujo/`, y carreteras, ciudad y público dibujados directamente con código (`v11/via.py`, `v11/ciudad.py`).

## Carpetas

| Carpeta | Contenido |
|---|---|
| `v12/` | Lo nuevo y lo que cambia respecto a la v11 (el resto se toma de `../v11`): la calle (`previa.py`, `calle*.py`), la cinemática (`cinema.py`, `tomas.py`, `carrera2.py`, `derrape2.py`), el plató y la recta (`plato.py`, `recta.py`, `recta2.py`), coches y personas (`autos.py`, `esqueleto.py`), física del cubo (`fisica.py`, `ruta.py`), piezas tapadas (`tapa.py`) y limpieza y orden de triggers (`tidy.py`). `toma.py` dibuja una sola toma para probarla en segundos. |
| `v11/` | El generador anterior: núcleo (`core.py`), dibujo (`prim.py`, `vec.py`), planos y cámara (`shot.py`), partitura de la canción (`song.py`), escenas (`n1.py` a `n11.py`), tramo de noche (`previa.py`), cinemática (`cinema.py`, `cine.py`, `carrera.py`, `vidrio.py`), arreglos de todo el nivel (`global11.py`, `e_g.py`), limpieza y orden de triggers (`tidy.py`) y escritura del `.gmd` (`escribe.py`). |
| `v11/geo/` | De imagen o modelo 3D a triángulos (`mallas.sh` hace todas las mallas). |
| `v11/dibujo/` | Modelos 3D propios (coche, personas) y su paso a dibujos planos. |
| `v11/arte/` | Esos dibujos ya hechos. |
| `v12/geo/` | Los dibujos del arranque, sacados del mismo coche 3D. |
| `v10/`, `v9/` | Los generadores anteriores. De la v10 se usan `prepara.sh` y los fondos de `v10/fit/`. |
| `gdsim/` | Simulador propio en C++ que dibuja el nivel sin abrir el juego. El origen de su tabla de objetos está en `LICENCIAS_DATOS.md`. |
| `lib/` | Lectura de archivos `.gmd` y paso de posición X a segundos. |
| `work/` | Comprobaciones. Se ejecutan desde `gdsim/`. |

## Comprobaciones

Desde `gdsim/`, con `N=$PWD/../v12/sal/v12.txt`:

```bash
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
python3 -I ../work/difdura.py $PWD/../v12/sal/crudo.txt $N 83 108   # el nivel ordenado se ve igual que el crudo
python3 -I ../work/difcuad.py $PWD/../v12/sal/crudo.txt $N ../work/dif.jpg 97.5,101.3   # dónde cambian dos niveles
python3 -I ../work/costuras.py $N 1                      # líneas finas donde dos piezas se unen mal
python3 -I ../work/hoja.py $N ../work/hoja.jpg 4 640 84.6,92.9,101.6,105.6   # fotogramas sueltos
python3 ../work/cubo12.py ../work/cubo.txt 60 82 110.5   # recorrido del cubo en la calle, con la física del juego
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
