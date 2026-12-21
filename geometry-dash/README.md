# NEON OVERDRIVE (nivel de Geometry Dash)

Nivel nuevo hecho desde cero para importarlo con **Geode + GDShare**.

## Versión actual: V3 ULTIMATE REMASTER

- **Archivo para importar: `NEON_OVERDRIVE_V3_ULTIMATE_REMASTER.gmd`** (impórtalo directo, **no**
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
python3 check_gmd.py NEON_OVERDRIVE_V3_ULTIMATE_REMASTER.gmd NEON_OVERDRIVE_V3.gmd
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
