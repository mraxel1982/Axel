# NEON OVERDRIVE (nivel de Geometry Dash)

Nivel nuevo hecho desde cero para importarlo con **Geode + GDShare**.

- Archivo para importar: `NEON_OVERDRIVE.gmd` (impórtalo directo, **no** dentro de un .zip).
- Canción: **Electroman Adventures** (oficial del juego, no hay que descargar nada).
- Velocidad 1x, unos 83 segundos.
- Modos: cubo → nave → cubo → bola → cubo → ola → nave → ovni → nave (túnel) → cubo (clímax) → bola → cubo final.
- Dificultad pensada como Normal/Difícil, para que se pueda verificar.

## Qué tiene de decoración y animación

- Un sol synthwave de franjas que viaja contigo, con halo y dos anillos de puntos girando en sentidos opuestos.
- Dos reflectores que se mueven de lado a lado detrás del sol.
- Un ecualizador que rebota con cada beat, estrellas que parpadean y partículas que suben.
- Ciudad neón de fondo con ventanas que parpadean a distintos ritmos.
- Brillo neón detrás de bloques y picos, engranes y cuadros que giran solos.
- Pulsos de color con el ritmo (línea del piso, bloques, anillos, fondo).
- Paleta distinta en cada sección, destello y temblor en cada cambio de modo.
- Zoom por sección, acercamiento antes del clímax y vaivén de cámara en el clímax.

El gameplay nunca se mueve con triggers: si algún efecto no se viera, el nivel sigue siendo jugable.

## Cómo se generó (por si quieres cambiar algo)

Requiere Python 3 (y `numpy` + `Pillow` solo para la vista previa).

```
python3 neon_overdrive.py   # genera NEON_OVERDRIVE.gmd
python3 check_gmd.py NEON_OVERDRIVE.gmd   # revisa que el archivo esté sano
python3 sim.py              # simula la física y confirma que todo se puede pasar
python3 preview.py          # dibuja una vista aproximada en preview/frames.png
```

- `gdlevel.py`: escribe el formato del juego (level string comprimido dentro del .gmd).
- `gameplay.py`: bloques, picos, orbes, pads y portales, sincronizados al beat de la canción.
- `neon_overdrive.py`: decoración, colores, animaciones y efectos de cámara.
- `sim.py`: física basada en OpenGD; comprueba el nivel completo y el margen de cada salto.
