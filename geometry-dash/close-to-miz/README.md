# Close to Miz, versión 9 (Geometry Dash 2.2)

Generador del nivel **Close to Miz** v9. Toma la versión 8, conserva todo su recorrido y le cambia la
parte visual: fondos nuevos por capas, colores negro y azul fuerte, y más golpes al ritmo de la canción
(126 BPM).

**Esto no tiene que ver con el add-on de Minecraft de este repositorio.** Está en su propia carpeta y no
toca nada de lo demás. Se guarda aquí porque el generador de la versión 8 se perdió.

## Qué no está aquí

- El nivel jugable (`.gmd`), ni el de la v8 ni el de la v9: el repositorio es público.
- Los niveles y videos de otros creadores que se usaron como referencia.

## Cómo volver a crear el nivel

1. Pon el archivo de la versión 8 en `entrada/Close_to_Miz_version_8.gmd`.
2. `./prepara.sh` compila el simulador y mide la cámara de la v8 (una sola vez).
3. `./v9/build.sh` genera el nivel, quita lo que nunca se ve y escribe
   `salida/Close_to_Miz_version_9.gmd`.

Hace falta `g++`, Python 3 con `numpy` y `Pillow`, y `ffmpeg` solo para el video.

## Carpetas

| Carpeta | Contenido |
|---|---|
| `v9/` | El generador: colores (`palette.py`), piezas (`prim.py`, `parts.py`), una escena por archivo (`s1.py` a `s11.py`, `rec.py`), transiciones (`flash.py`), ritmo (`sync.py`), arreglos (`fix.py`) y optimización (`finish.py`). |
| `gdsim/` | Simulador propio en C++ que dibuja el nivel sin abrir el juego. El origen de su tabla de objetos está en `LICENCIAS_DATOS.md`. |
| `lib/` | Lectura de archivos `.gmd` y paso de posición X a segundos. |
| `work/` | Comprobaciones. Se ejecutan desde `gdsim/`. |

## Comprobaciones

Desde `gdsim/`:

```bash
python3 -I ../work/beatsync.py ../v9/v9f.txt          # golpes visuales que caen en el ritmo
python3 -I ../work/perf.py ../v9/v9f.txt              # objetos en pantalla y sobredibujo
python3 -I ../work/poscmp.py v8.txt ../v9/v9f.txt     # el recorrido sigue igual que en la v8
python3 -I ../work/monedas.py "$PWD/../v9/v9f.txt"    # las 3 monedas se pueden coger, y con qué margen
python3 -I ../work/pinchos.py "$PWD/../v9/v9f.txt" ../work/pinchos.png   # cada pincho pegado a su bloque
python3 -I ../work/valida.py ../v9/v9f.txt            # formato de cada objeto
python3 -I ../work/costuras.py ../v9/v9f.txt 1        # líneas finas donde dos piezas se unen mal
python3 -I ../work/aros.py ../v9/v9f.txt              # cuartos de aro que se montan o se separan
python3 -I ../work/video.py "$PWD/../v9/v9f.txt" "$PWD/../salida/vista_previa.mp4"   # video sin música ni icono
python3 -I ../work/parpadeo.py ../salida/vista_previa.mp4                          # cuadros sueltos raros
```

El simulador es una aproximación: no dibuja el icono del jugador y no sustituye a probar el nivel en el
juego.
