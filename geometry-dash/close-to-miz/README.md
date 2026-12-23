# Close to Miz, versión 11 (Geometry Dash 2.2)

Generador del nivel **Close to Miz**. Toma la versión 9, conserva su recorrido y rehace la parte visual. Lo nuevo
de la versión 11 está en el centro del nivel (83.9–107 s): un tramo de cubo en una ciudad de noche, una cinemática de
carrera con muchos cambios de cámara, un derrape de 180° que tapa la pantalla y el cubo que la rompe desde dentro.
Todo sigue el ritmo de la canción (126 BPM).

**Esto no tiene que ver con el add-on de Minecraft de este repositorio.** Está en su propia carpeta y no
toca nada de lo demás.

## Qué no está aquí

- El nivel jugable (`.gmd`) de ninguna versión: el repositorio es público.
- La canción, ni los niveles y videos de otros creadores que se usaron como referencia.
- Las imágenes de referencia de la cinemática, ni las mallas de triángulos que salen de ellas.

## Cómo volver a crear el nivel

1. Pon el archivo de la versión 9 en `entrada/Close_to_Miz_version_9.gmd`.
2. Pon las imágenes de referencia en `entrada/ref/<nombre>/000.png`. Los nombres son `p_pista`, `p_calle`, `p_mujer`,
   `p_hoja`, `p_juego`, `g4_corona`, `g6_torre` y `g7_cara`.
3. `./v11/build.sh` prepara lo necesario la primera vez, genera el nivel, quita lo que nunca se ve, ordena los
   triggers y escribe `salida/Close_to_Miz_version_11.gmd`.

Tarda unos cuatro minutos la primera vez y poco más de dos las siguientes. Hace falta `g++`, Python 3 con `numpy` y
`Pillow`; para las mallas también `opencv` (se puede usar otro Python con `PYTHON=ruta ./v11/build.sh`) y `ffmpeg`
solo para el video.

## Cómo están hechos los fondos

- **Arte geométrico** (cinemática y el tramo de antes): `v11/geo/escena.py` separa una imagen en capas de
  profundidad, rellena lo que tapan las de delante y `tri.cpp` convierte cada capa en triángulos de color plano que
  siguen los bordes. En el nivel cada capa se mueve a su propia velocidad.
- **Coches de la carrera y derrape**: salen de un modelo 3D propio de pocas caras (`v11/geo/lp.py`). El derrape son
  41 dibujos a 40 por segundo, y cada uno sigue creciendo y avanzando hasta el siguiente.
- **Resto del nivel**: dibujos planos de borde limpio (`v11/arte/`), sacados de modelos 3D propios con
  `v11/dibujo/`, y carreteras, ciudad y público dibujados directamente con código (`v11/via.py`, `v11/ciudad.py`).

## Carpetas

| Carpeta | Contenido |
|---|---|
| `v11/` | El generador: núcleo (`core.py`), dibujo (`prim.py`, `vec.py`), planos y cámara (`shot.py`), partitura de la canción (`song.py`), escenas (`n1.py` a `n11.py`), tramo de noche (`previa.py`), cinemática (`cinema.py`, `cine.py`, `carrera.py`, `vidrio.py`), arreglos de todo el nivel (`global11.py`, `e_g.py`), limpieza y orden de triggers (`tidy.py`) y escritura del `.gmd` (`escribe.py`). |
| `v11/geo/` | De imagen o modelo 3D a triángulos (`mallas.sh` hace todas las mallas). |
| `v11/dibujo/` | Modelos 3D propios (coche, personas) y su paso a dibujos planos. |
| `v11/arte/` | Esos dibujos ya hechos. |
| `v10/`, `v9/` | Los generadores anteriores. La v11 usa de la v10 `prepara.sh` y los fondos de `v10/fit/`. |
| `gdsim/` | Simulador propio en C++ que dibuja el nivel sin abrir el juego. El origen de su tabla de objetos está en `LICENCIAS_DATOS.md`. |
| `lib/` | Lectura de archivos `.gmd` y paso de posición X a segundos. |
| `work/` | Comprobaciones. Se ejecutan desde `gdsim/`. |

## Comprobaciones

Desde `gdsim/`, con `N=$PWD/../v11/sal/v11.txt`:

```bash
python3 -I ../work/pinchos.py $N ../work/pinchos.png     # cada pincho pegado a su bloque
python3 -I ../work/monedas.py $N                         # las 3 monedas se pueden coger, y con qué margen
python3 -I ../work/poscmp_todo.py $PWD/../v10/datos/v9t.txt $N   # qué cambió de lo que se toca respecto a la v9
python3 -I ../work/valida.py $N                          # formato de cada objeto
python3 -I ../work/celdas.py $N                          # objetos juntos en cada cuadro de 100x100
python3 -I ../work/beatsync.py $N                        # golpes visuales que caen en el ritmo
python3 -I ../work/sync16.py $N                          # lo mismo, por instrumento y semicorchea
python3 -I ../work/perf.py $N                            # objetos en pantalla
python3 -I ../work/fps.py $N .5                          # cuadros por segundo que se esperan (modelo aproximado)
python3 -I ../work/censo.py $N                           # triggers de cada toma y si alguno apunta a la nada
python3 -I ../work/dibujos.py $N                         # en el derrape siempre hay un dibujo del coche
python3 -I ../work/lejos.py $N 84 107 .25                # piezas que se ven con el centro lejos de la pantalla
python3 -I ../work/cmpq.py $PWD/../v11/sal/crudo.txt $N 60 95 108   # el nivel ordenado se ve igual que el crudo
python3 -I ../work/costuras.py $N 1                      # líneas finas donde dos piezas se unen mal
python3 -I ../work/hoja.py $N ../work/hoja.jpg 4 640 84.6,92.9,101.6,105.6   # fotogramas sueltos
python3 ../work/cubo.py $N ../work/cubo.txt 60 82 110.5  # recorrido del cubo en el tramo nuevo: no toca pinchos
python3 ../work/video11.py $N ../salida/parte.mp4 cancion.mp3 82 110.5 60 1600 720 20 ../work/cubo.txt   # video
python3 -I ../work/suave.py ../salida/parte.mp4 60 82    # todos los cuadros avanzan y no hay destellos sueltos
```

Al terminar de cargar, el juego cuenta los objetos de cada cuadro de 100x100 y, si uno pasa de 4000 (8000 cuando casi no
hay cuadros vacíos), saca del nivel. Solo pasa al jugar, no en el editor. `escribe.py` se niega a escribir un nivel con más
de 3000 en un cuadro.

El simulador es una aproximación: solo dibuja el cubo si se le da su recorrido, y no sustituye a probar el nivel en
el juego.
