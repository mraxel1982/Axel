# NEON OVERDRIVE (nivel de Geometry Dash)

Nivel nuevo hecho desde cero para importarlo con **Geode + GDShare**.

- **Archivo para importar: `NEON_OVERDRIVE_V2.gmd`** (impórtalo directo, **no** dentro de un .zip).
- Canción: **Electroman Adventures** (oficial del juego, no hay que descargar nada).
- Velocidad 1x, unos 83 segundos.
- Modos: cubo → nave → cubo → bola → cubo → ola → nave → ovni → nave (túnel) → cubo (clímax) → bola → cubo final.
- Dificultad pensada como Normal/Difícil, para que se pueda verificar.

## Versión 2: qué se arregló

En la versión 1 (`NEON_OVERDRIVE.gmd`) la decoración grande salía de un solo color plano y sin
transparencia, tapando media pantalla. La causa:

- Cada objeto traía la llave `155` (en 2.2 es `color_1_index`). Venía copiada de un nivel de
  ejemplo; los niveles reales no la traen y con ella el juego pinta mal los colores.
- Los canales de color se guardaban como `..._7_<opacidad>_15_<opacidad>_...`; el juego siempre
  escribe `..._7_<opacidad>_15_1_...`.

Ahora `gdlevel.py` escribe igual que los niveles reales y se niega a escribir la llave 155.

**Muerte al inicio de la V2 (corregido):** las líneas de la deco (`467`, `468`, `1202`) son
objetos **sólidos** en el juego, y el cubo chocaba con una línea vertical al empezar. Otras piezas
de deco (cuadros 211/917 de los edificios que se mueven contigo, etc.) también son sólidas, y la
bola se apoyaba en ellas como si hubiera bloques invisibles. Ahora **toda** la deco lleva
**Passable** (llave `134`) y No Touch (`121`): solo bloques, picos, aros y portales del gameplay
tocan al jugador. El generador y `check_gmd.py` fallan si alguna deco queda sin Passable.
`check_gmd.py` detecta ambos problemas y además avisa si hay figuras grandes y brillantes que
puedan tapar la pantalla. Tampoco hay giro de cámara.

## Qué tiene de decoración y animación (V2)

Estilo tomado de niveles con deco avanzada (The Eschaton, Ultra Violence):

- **Bloques**: relleno oscuro, contorno neón grueso, contorno interior fino, cara trasera en 3D
  con aristas, brillo que sale de los bordes, tiras de luz, remaches y un motivo por sección.
- **Picos, orbes y pads** con brillo; **puertas de anillos** que giran en cada portal de modo.
- **Fondo en 3 capas con profundidad**: cielo fijo (horizonte que brilla, estrellas que
  parpadean, núcleo de anillos que gira y da golpes de giro en el clímax, reflectores), ciudad
  lejana con ventanas (se mueve al 90% del jugador) y torres medias con luces y engranes (al 65%).
- **Piezas cercanas**: pilares con luces, arcos, letreros de neón que parpadean (NEON, TURBO,
  BASS...), flechas que corren con el beat, cuadros que giran, armaduras de metal con lámparas.
- **Por sección**: rayos de luz en las partes de nave, relámpagos en la ola, tubos con luces que
  corren en la bola, estallidos de luz al final y "GG".
- **Ritmo**: contornos, brillos, piso y fondo pulsan con el beat; ecualizador que salta; luces
  del piso que se encienden en cadena; partículas que suben.
- Paleta distinta en cada sección, destello suave y temblor en cada cambio de modo, zoom por
  sección y acercamiento antes del clímax.

El gameplay nunca se mueve con triggers: si algún efecto no se viera, el nivel sigue siendo jugable.

## Cómo se generó (por si quieres cambiar algo)

Requiere Python 3.

```
python3 neon_overdrive_v2.py               # genera NEON_OVERDRIVE_V2.gmd
python3 check_gmd.py NEON_OVERDRIVE_V2.gmd # revisa formato, llave 155, figuras que tapen y deco que choque
python3 sim.py                             # simula la física y confirma que todo se puede pasar
```

- `gdlevel.py`: escribe el formato del juego (level string comprimido dentro del .gmd).
- `gameplay.py`: bloques, picos, orbes, pads y portales, sincronizados al beat de la canción.
- `neon_overdrive_v2.py`: decoración, colores, animaciones y efectos de la versión 2.
- `neon_overdrive.py`: la versión 1 (si lo vuelves a correr ya sale con el formato corregido).
- `sim.py`: física basada en OpenGD; comprueba el nivel completo y el margen de cada salto.
