# Close to Miz, versión 10 (Geometry Dash 2.2)

Generador del nivel **Close to Miz** v10. Toma la versión 9, conserva todo su recorrido y le cambia la parte
visual: fondos nuevos de aspecto cinematográfico en negro y azul fuerte, cambios de plano, y más golpes al
ritmo de la canción (126 BPM).

**Esto no tiene que ver con el add-on de Minecraft de este repositorio.** Está en su propia carpeta y no
toca nada de lo demás.

## Qué no está aquí

- El nivel jugable (`.gmd`), ni el de la v9 ni el de la v10: el repositorio es público.
- La canción, ni los niveles y videos de otros creadores que se usaron como referencia.

## Cómo volver a crear el nivel

1. Pon el archivo de la versión 9 en `entrada/Close_to_Miz_version_9.gmd`.
2. `./v10/build.sh` prepara lo necesario la primera vez, genera el nivel, quita lo que nunca se ve, ordena
   los triggers y escribe `salida/Close_to_Miz_version_10.gmd`.

Tarda unos dos minutos. Hace falta `g++`, Python 3 con `numpy` y `Pillow`, y `ffmpeg` solo para el video.

## Cómo están hechos los fondos

Cada fondo es una escena 3D propia, escrita con código (sin modelos ni texturas de nadie):

1. `v10/fondos/b_*.py` montan la escena en Blender y dibujan **cada luz por separado**.
2. `v10/fondos/fit.py` y `pincel.cpp` convierten el dibujo en luces y manchas suaves del propio juego.
   La pintura base queda fija y cada luz va aparte, para que el nivel la encienda con la música.
3. `v10/fondos/fino.py` elige qué pinceladas se pueden quitar en *Low Detail Mode*.

El resultado de esos pasos ya está guardado en `v10/fit/`, así que no hace falta Blender para crear el nivel.
Para rehacerlo: `v10/fondos/renders.sh` y luego `v10/fondos/ajusta.sh`.

## Carpetas

| Carpeta | Contenido |
|---|---|
| `v10/` | El generador: núcleo (`core.py`), piezas (`prim.py`, `parts.py`), planos y cámara (`shot.py`), partitura de la canción (`song.py`), escenas (`e_a.py`, `e_b.py`, `e_c.py`, `e_s.py`), arreglos de todo el nivel (`e_g.py`), limpieza y orden de triggers (`tidy.py`) y escritura del `.gmd` (`escribe.py`). |
| `v10/fondos/` | Las escenas 3D y el programa que las pasa a objetos del juego. |
| `v10/fit/` | Los 20 fondos ya convertidos. |
| `v9/` | El generador de la versión anterior (parte de la v8, con `prepara.sh` y `v9/build.sh`). |
| `gdsim/` | Simulador propio en C++ que dibuja el nivel sin abrir el juego. El origen de su tabla de objetos está en `LICENCIAS_DATOS.md`. |
| `lib/` | Lectura de archivos `.gmd` y paso de posición X a segundos. |
| `work/` | Comprobaciones. Se ejecutan desde `gdsim/`. |

## Comprobaciones

Desde `gdsim/`, con `N=$PWD/../v10/sal/v10.txt`:

```bash
python3 -I ../work/pinchos.py $N ../work/pinchos.png     # cada pincho pegado a su bloque
python3 -I ../work/monedas.py $N                         # las 3 monedas se pueden coger, y con qué margen
python3 -I ../work/poscmp.py $PWD/../v10/datos/v9t.txt $N   # el recorrido sigue igual que en la v9
python3 -I ../work/valida.py $N                          # formato de cada objeto
python3 -I ../work/beatsync.py $N                        # golpes visuales que caen en el ritmo
python3 -I ../work/sync16.py $N                          # lo mismo, por instrumento y semicorchea
python3 -I ../work/perf.py $N                            # objetos en pantalla
python3 -I ../work/sobre.py $N 38,72.6,91                # cuántas capas se pintan una encima de otra, y de qué
python3 -I ../work/costuras.py $N 1                      # líneas finas donde dos piezas se unen mal
python3 -I ../work/mapa.py $N ../work/mapa.png 60 72     # cómo quedan los triggers en el editor
python3 -I ../work/hoja.py $N ../work/hoja.jpg 4 640 6,17,38,62.6   # fotogramas sueltos
python3 -I ../work/video10.py $N ../salida/vista.mp4     # video con un ritmo de guía (no es la canción)
python3 -I ../work/parpadeo.py ../salida/vista.mp4       # cuadros sueltos raros
```

El simulador es una aproximación: no dibuja el icono del jugador y no sustituye a probar el nivel en el
juego.
