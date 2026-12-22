# Niveles de Geometry Dash

Niveles hechos desde cero para importarlos con **Geode + GDShare**.

## Nivel nuevo: ABISMO

- **Archivo para importar: `ABISMO.gmd`** (impórtalo directo, no dentro de un .zip).
- **Tema:** un viaje al fondo del mar y de regreso, en un solo recorrido: muelle al atardecer, arrecife, barco
  hundido, medusas y pulpo, fosa volcánica, pez abisal, ballenas, cueva de cristal, ascenso y amanecer.
- **Música:** mismo ritmo que "Close to Me" (126 BPM). Usa la canción de Newgrounds 80273, igual que CLOSE TO ME.
- Dura 2:32. Cambia de velocidad (0.5x a 3x) y usa cubo, nave, robot, bola, ovni, ola, araña y swing.
- Si tu celular se traba, activa **Low Detail Mode** (solo quita decoración).

**Interacciones y caminos**

- 3 caminos alternos, cada uno con una moneda: bajo el toldo del muelle (0:09), por debajo de la isla del
  arrecife (0:27) y el fondo de la perla y la almeja (1:38), donde tocar la perla hace que la almeja suelte la moneda.
- Plataformas que se mueven de verdad: barcos que suben con la ola, rocas que levanta un géiser, el mástil que cae
  y queda de puente, tentáculos y anémonas que salen, corales que se arman antes de que llegues, tortugas y una
  ballena que nadan mientras corres encima.
- Medusas trampolín, burbujas (aros), corrientes (aros de impulso), gravedad invertida bajo los arcos y modo mini.

**Segunda versión (correcciones después de probarlo en el juego)**

- **Banquetas invisibles:** el juego solo dibuja un objeto si su centro está cerca de la pantalla, así que las piezas
  muy largas aparecían de golpe. Ahora toda pieza grande se arma en tramos, y `ab_visible.py` detiene la creación del
  nivel si queda alguna que pueda desaparecer.
- **Título:** se quitó el brillo automático del juego en toda la decoración y las letras se hicieron de nuevo.
- **Pulpo nuevo:** ocho brazos con ventosas que se mueven por tramos, ojos que te siguen y parpadean, y se va soltando tinta.
- **Entradas:** cada tipo de plataforma se arma a su manera (`ab_enter.py`): tablas del muelle que caen en fila, barcos que
  salen del agua, corales que se abren, columnas que suben como teclas, cristales que crecen, tortugas que llegan nadando.
- **Tortugas y ballena:** las cabezas ya no se atraviesan; la que va pegada a otra se mete en su caparazón.
- **Tabla colgante de la parte de bola:** el dibujo estaba 30 unidades abajo de donde se toca; ya coinciden.
- **Final:** el muelle sigue más allá del último beat, para que no te caigas al agua mientras el juego cierra el nivel.
- El recorrido no cambió (solo se agregó ese tramo de muelle).

**Archivos:** `ab_song.py` (mapa de la canción), `ab_physics.py` (simulador), `ab_course.py` y `ab_gameplay.py`
(recorrido), `ab_check.py` (márgenes de cada toque), `ab_kit.py`, `ab_art.py`, `ab_look.py` y `ab_scenes.py` (arte y
animaciones), `ab_enter.py` (entradas), `ab_visible.py` (revisa que nada desaparezca), `abismo.py` (genera el `.gmd`).

```
python3 abismo.py                                      # genera ABISMO.gmd
python3 ab_check.py                                    # juega el nivel completo y mide cada toque
python3 ab_visible.py                                  # busca piezas que el juego dejaría de dibujar
python3 check_gmd.py ABISMO.gmd NEON_OVERDRIVE_V3.gmd  # revisa el archivo
```

**Estado de pruebas:** pasa completo en el simulador (camino principal y los 3 alternos). La primera versión se
probó dentro del juego; esta segunda, todavía no. Después se dibujaron 3 picos que chocaban pero no se veían (1:17, 1:56 y
1:59 aprox.); el recorrido es el mismo.

## ABISMO ORBIT V2 (sincronizado con la canción 80273 original)

- **Archivo para importar: `ABISMO_ORBIT_V2.gmd`**. Sale aparte en la lista, como "ABISMO ORBIT V2". La primera versión
  quedó en el historial del repo.
- **Música:** la 80273 tal como se descarga en el juego (190 BPM, primer golpe en el segundo 0.97). No hay que cambiar nada.
  Si reemplazaste ese archivo por "Close to Me", para este nivel hay que volver a poner el original.
- Dura 2:17, lo mismo que la canción.

**Qué cambió contra la primera versión:** unos 310 toques (antes unos 160), velocidades de hasta 4x, plataformas que llegan
de golpe y caen en los acentos, piso que se derrumba detrás de ti, el pulpo persiguiéndote en el ascenso, orillas que se
cierran antes de cada caída de la música, y colores y cámara que laten con la batería.

| Canción | Escena | Velocidad | Qué sigue |
|---|---|---|---|
| 0:00-0:12 riff | muelle | 1x, 2x | cada letra del título sale en una nota; los muelles se caen detrás de ti |
| 0:12-0:32 melodía | arrecife (cubo y nave) | 3x | escaleras de coral a contratiempo; puertas al ritmo |
| 0:32-0:52 riff con batería | barco hundido (robot) y bodega (bola) | 2x, 3x | un salto por golpe |
| 0:52-1:12 melodía | medusas (cubo) y pulpo (ovni) | 2x, 3x | un rebote por nota |
| 1:12-1:32 bajos fuertes | fosa (cubo mini y nave) y pez abisal (ola) | 2x, 3x | la pantalla late como corazón y el pez muerde con el bombo |
| 1:32-1:52 melodía | ballenas, el ojo, cristales (araña y swing) | 2x, 0.5x, 3x | todo se calla cuando se abre el ojo y luego arranca de golpe |
| 1:52-2:12 riff final | ascenso, superficie (nave), amanecer | 3x, 4x, 3x | el pulpo te persigue; la parte más rápida |
| 2:12-2:17 cierre | amanecer | 2x | la última letra del título sale en el último golpe |

`ab_song.py` guarda el mapa de las dos canciones, `ab_gameplay_orbit.py` el recorrido, `ab_sync.py` la capa que hace latir
todo con la canción (golpes, cámara, tensión, derrumbes, persecución) y `ab_level.py` elige cuál armar.

```
python3 abismo.py orbit                    # genera ABISMO_ORBIT_V2.gmd
ABISMO_SONG=orbit python3 ab_check.py      # juega el nivel completo y mide cada toque
```

`ab_shortcut.py` busca atajos: prueba miles de maneras de jugar y avisa qué tramos se pasan casi sin tocar. Con él se cerraron
el piso y el techo donde se podía correr por debajo de los muelles o pegado arriba (función `cerrar`). En las puntas de
varios muelles hay tablas rotas para que no te bajes caminando (`canto`), y cada portal tiene copias que no se ven, de piso a
techo, para que nadie lo esquive y se siga volando (`respaldos`). Los peligros quedan a la
vista por lo menos medio segundo antes de que llegues; los primeros cangrejos, 0.8 s.

**Techo y cámara:** el juego dibuja el piso y el techo fijos en la pantalla. Si la cámara se aleja, el nivel se encoge y los
picos del techo quedan colgando más abajo que la línea. Por eso en nave, bola, ovni, ola, araña y swing el zoom es siempre 1
(`TECHOS` en `ab_sync.py`) y `abismo.py` no guarda el nivel si eso no se cumple. La cámara solo se mueve en cubo y robot.

**Dificultad:** `land(..., canto=True)` pone un pico en la punta de la plataforma (hay que saltar, no dejarse caer) y llega montado
en el último pedazo. Las puertas de la nave, el ovni y la ola se cierran con el parámetro `gap` (los bloques van en pasos de 30).

**Monedas:** las 3 están a la vista, en lugares abiertos y al 150% de tamaño, con un medallón dorado que gira y late (`moneda` en
`ab_look.py`). 1) 0:08, no saltes en el último muelle antes del toldo y caes en ella; 2) 0:26, en la nave, baja antes de la isla;
3) 1:36, no toques la burbuja rosa que sigue a la ballena. Cada una lleva su número (propiedad 12) y el archivo dice que son 3 (`k64`).
`revisa_monedas` en `abismo.py` no guarda el nivel si alguna queda pegada a un bloque o a un pico.

**Estado de pruebas:** pasa completo en el simulador, con las 3 monedas; el toque más justo deja unos 0.12 s de margen. Todavía
no se ha probado dentro del juego.

## CLOSE TO ME (antes V3 ULTIMATE REMASTER)

- **Archivo para importar: `CLOSE_TO_ME.gmd`** (impórtalo directo, **no**
  dentro de un .zip). Sale como un nivel aparte; no reemplaza la V3.
- **Música:** está hecho para "Close to Me" (my!lane), pero trae la canción de
  Newgrounds 80273 (Animation Warrior Theme). Cámbiala con
  el mod **Jukebox** por el mismo MP3, desde el segundo 0 y sin offset.
- Dura 2:32 a velocidad 1x. Modos: cubo, nave, bola, ovni, robot, ola, araña y swing.
- Dificultad pensada como Normal/Difícil.
- Si tu celular se traba, activa **Low Detail Mode**.

Documentos:
- [`REMASTER_INFORME.md`](REMASTER_INFORME.md): qué cambió, informe técnico y estado de pruebas.
- [`SYNC_TABLE.md`](SYNC_TABLE.md): qué pasa en cada momento de la canción.

### Cómo se generó

```
python3 neon_overdrive_remaster.py    # genera el .gmd y SYNC_TABLE.md
python3 check_gmd.py CLOSE_TO_ME.gmd NEON_OVERDRIVE_V3.gmd
python3 sim_remaster.py               # confirma que todo se puede pasar y mide cada clic
```

- `close_to_me.py`: mapa de la canción (beats, frases, golpes).
- `gameplay_r.py`: bloques, picos, orbes y portales. `physics.py`: física de los 8 modos.
- `remaster_kit.py`: colores, capas, triggers y bucles.
- `remaster_pieces.py`, `remaster_focals.py`, `remaster_style.py`, `neon_font.py`: edificios, soles,
  NEON CORE, estilos de bloques y letra neón.
- `remaster_scenes.py`, `remaster_scenes_mid.py`, `remaster_scenes_end.py`: las 10 escenas.

---

# Versiones anteriores

- `NEON_OVERDRIVE_V3.gmd`: Electroman Adventures, 83 segundos. Modos: cubo → nave → cubo → bola →
  cubo → ola → nave → ovni → nave (túnel) → cubo (clímax) → bola → cubo final.
- El gameplay es el mismo en V2 y V3; solo cambia la decoración.

## Versión 3: decoración profesional

Hecha con técnicas de los niveles con deco avanzada (The Eschaton, Ultra Violence) y de videos
de creadores sobre cómo decorar:

- **Un escenario por sección**, cada uno con su paleta y su pieza central animada:
  centro de la ciudad con sol synthwave, autopista en el cielo con luna, azoteas al atardecer,
  fábrica con engranes gigantes, club con bola disco y bocinas, ciberespacio con núcleo de datos,
  alerta roja con radar, espacio con planeta con anillos e islas flotantes, hiperimpulso,
  clímax, eclipse y amanecer con fuegos artificiales.
- **Colores como en los niveles pro**: por sección solo cambian 4 colores base; los demás
  canales los **copian** con un ajuste HSV, así todo se recolorea junto y siempre combina.
- **Profundidad**: lo lejano es claro y apagado (como con niebla), lo cercano oscuro, y el
  gameplay es lo más brillante. Fondo en capas que se mueven a distinta velocidad: cielo, ciudad
  lejana (90%), estructuras medias (65%), piezas cercanas y primer plano (cables con focos).
- **Luz por capas**: tubos de neón (núcleo blanco + color + brillo), luz interior en los bloques,
  conos de luz, charcos de luz en el piso, destellos, bloom detrás de la ciudad y rayos de luz.
- **Animación**: ventanas y luces que parpadean, autos en la autopista, humo, chispas, lluvia de
  datos, reflectores, anillos que giran, piezas que flotan, bocinas que laten con el beat,
  ondas de choque en el clímax, ecualizador, y destello + temblor en cada cambio de sección.
- Las estrellas, ventanas, partículas y conos de luz se ocultan en el modo de bajo detalle (LDM).

### Arreglos respecto a la V2 (vistos en el video del juego)

- Las piezas **estiradas** que giran con triggers pierden su ángulo en el juego: por eso los aros
  de los portales salían como rayitas horizontales. Ahora todo lo que gira usa piezas de escala
  pareja, y el generador y `check_gmd.py` fallan si alguna no lo es.
- El piso tapa todo lo que está debajo de y=0, así que ya no se pone deco ahí.
- En modo cubo la cámara ve hasta y≈229: la deco se acomodó a esa altura.
- El fondo lejano se mueve tan lento que mezclaba temas de varias secciones; ahora cada sección
  tiene su propia ciudad y estructuras, que cambian de golpe junto con el destello.

## Arreglos de la versión 2

- Colores planos que tapaban media pantalla en la V1: cada objeto traía la llave `155`
  (`color_1_index` en 2.2). `gdlevel.py` ya no la escribe y los canales usan el formato del juego.
- Muertes y "bloques invisibles": varias piezas de deco (líneas `467/468/1202`, cuadros `211/917`)
  son sólidas en el juego. **Toda** la deco lleva **Passable** (`134`) y No Touch (`121`); solo
  bloques, picos, aros y portales tocan al jugador.

El gameplay nunca se mueve con triggers: si algún efecto no se viera, el nivel sigue siendo jugable.

## Cómo se generó (por si quieres cambiar algo)

Requiere Python 3.

```
python3 neon_overdrive_v3.py               # genera NEON_OVERDRIVE_V3.gmd
python3 check_gmd.py NEON_OVERDRIVE_V3.gmd # formato, colores, deco que choque, piezas que giran
python3 sim.py                             # simula la física y confirma que todo se puede pasar
```

- `gdlevel.py`: escribe el formato del juego (level string comprimido dentro del .gmd), con
  canales de color que copian a otro (y su ajuste HSV).
- `gameplay.py`: bloques, picos, orbes, pads y portales, sincronizados al beat de la canción.
- `neon_overdrive_v3.py`: decoración, colores, animaciones y efectos de la versión 3.
- `neon_overdrive_v2.py` y `neon_overdrive.py`: versiones anteriores.
- `sim.py`: física basada en OpenGD; comprueba el nivel completo y el margen de cada salto.
