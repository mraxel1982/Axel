# Desastres Naturales: Tormenta Eléctrica (Minecraft Bedrock)

Add-on para Minecraft Bedrock que agrega una **supercelda realista**: nubes grises que llegan poco a
poco, llovizna con viento y hojas volando, aguacero con nubes negras, **granizo**, rayos en 3D con
ramas, truenos que llegan con retraso según la distancia, **tornados que bajan de las nubes**,
escombros volando, **tomas de cine** en creativo y un bloque 3D para controlarla: el **Núcleo de Tormenta**.

Versión 2.0.0. Es el primer desastre de la serie; los demás vendrán después.

## Instalar

1. Abre el archivo `Desastres Naturales - Tormenta Electrica v2.0.0.mcaddon` (en celular: "Abrir con Minecraft").
   Se importan dos paquetes: **Comportamiento** y **Recursos**.
2. En tu mundo: *Editar mundo → Paquetes de comportamiento* → activa
   **Desastres Naturales - Tormenta Eléctrica (Comportamiento)**. El de recursos se activa solo.
3. No necesita experimentos. Funciona desde Minecraft **1.21.90** en adelante (probado con 1.26.66).

Para actualizar desde la v1, abre el `.mcaddon` nuevo: Minecraft reemplaza la versión anterior y tus
ajustes se conservan.

## Cómo se usa

### En creativo: el Núcleo de Tormenta

- Búscalo en el inventario creativo (pestaña de objetos) como **Núcleo de Tormenta**. No tiene receta.
- **Al colocarlo:** se carga unos 3 segundos (un aura de energía, chispas que se juntan y un zumbido
  que sube), le cae un rayo gigante y empieza una **tormenta Fuerte**. Si estás cerca, la cámara hace
  una toma de cine del momento.
- **Al tocarlo** (clic derecho / mantener presionado) se abre su menú:
  - Tormenta **Débil**, **Fuerte** o **Extrema** (si ya hay tormenta, cambia de fuerza sin empezar de nuevo).
  - **Adelantar fase** (solo con tormenta): pasa a lo que sigue, para no esperar.
  - **Detener tormenta**.
  - **Ajustes** (abajo).
- Mientras hay tormenta, el núcleo atrae rayos cada cierto tiempo.
- El menú solo se abre en modo creativo.

### En survival: tormentas naturales

Las tormentas llegan solas cada cierto número de días de juego (según la frecuencia elegida), con fuerza
al azar (la Débil es la más común). Siempre empiezan con las nubes, así que hay tiempo de prepararse.

### Cómo es una tormenta

1. **Se nubla (~1 min y medio):** llegan nubes grises poco a poco, el cielo se oscurece y empieza el
   viento. Al final se ven los primeros relámpagos entre las nubes.
2. **Llovizna (~1 min):** empieza a chispear y el viento sube: hojas y pasto volando por todos lados.
3. **Tormenta (2, 3 o 4 min según la fuerza):** aguacero con nubes negras, neblina, truenos y rayos
   alrededor de cada jugador (a veces varios casi juntos), relámpagos entre las nubes, centellas y:
   - **Granizo** en la Fuerte y la Extrema: piedritas que rebotan en el suelo.
   - **Tornados** en la Fuerte (1 o 2) y la Extrema (3 a 5, en dos oleadas).
4. **Se aleja (~1 min):** la lluvia baja, los rayos se van y el cielo se despeja.

Abajo de la pantalla se ve la fuerza, la fase, el tiempo que falta y si hay granizo o tornados
(se puede quitar en los ajustes).

| | Débil | Fuerte | Extrema |
|---|---|---|---|
| Nubes, llovizna, lluvia y rayos | Sí (pocos rayos) | Sí | Todo al máximo |
| Granizo | No | 1 vez | 2 veces |
| Tornados | No | 1 o 2 | 3 a 5 |
| Duración total | ~5 min y medio | ~6 min y medio | ~7 min y medio |

### Los tornados

- **Aviso:** unos 6 segundos antes suena una sirena, el cielo se pone verdoso y aparece
  **"¡TORNADO!"**. Es la señal para meterse bajo tierra.
- **Bajan de las nubes** en unos 2 segundos y pegan contra el suelo: estallido de polvo, golpe y
  temblor de cámara. En la Extrema caen varios, uno tras otro.
- Serpentean unos 30 a 55 segundos rugiendo, arrancan bloques y los avientan por el aire.
  Los **escombros** golpean (un poco más de un corazón) y al caer se despedazan o se quedan como bloque.
- **Jalan** a los jugadores y animales cercanos y los hacen girar. A un jugador lo suben como máximo
  unos 8 bloques, para que la caída no sea mortal; en el centro del tornado sí lastima.
- Al terminar, **suben de regreso a las nubes**.
- **Nunca tocan** cofres, barriles, hornos y demás bloques que guardan cosas, ni puertas, camas,
  obsidiana, bedrock, portales o bloques de comando. Con *Lo que destruyen los tornados* puedes
  limitarlos a la naturaleza o a nada.
- En creativo y espectador no te empujan ni te lastiman. Si estás a menos de 100 bloques cuando baja
  el primero, la cámara hace una toma de cine.

### Cómo protegerse

- **Bajo tierra** (un sótano o una cueva) es lo más seguro: los tornados no te jalan y no hay granizo,
  neblina ni lluvia; los truenos se oyen apagados.
- **Bajo techo estás a salvo** de los rayos directos y del granizo. A cielo abierto (en survival) un rayo
  te puede caer encima y el granizo quita medio corazón de vez en cuando.
- Los rayos buscan **lo más alto**: árboles, torres, cerros.
- Un **pararrayos** (cualquier variante de cobre) desvía los rayos que caen a menos de 16 bloques.
- El fuego de los rayos solo prende en la naturaleza (pasto, hojas, tierra...). **Tus construcciones no
  se queman** (pero un tornado sí las puede desarmar, según el ajuste).
- El **agua** se electrifica cuando le cae un rayo: no nades cerca.

## Ajustes (menú del núcleo → Ajustes)

| Ajuste | Qué hace | Por defecto |
|---|---|---|
| Tormentas naturales | Si llegan solas en survival | Sí |
| Frecuencia | Rara (cada 5-9 días), Normal (2.5-5), Frecuente (1-2.5) | Normal |
| Daño al terreno | Fuego en la naturaleza, pasto quemado, arena que se vuelve vidrio | Sí |
| Rayos directos a jugadores | Si un rayo le puede caer a un jugador a cielo abierto | Sí |
| Calidad de los efectos | Baja (para celular), Normal, Alta | Normal |
| Lo que destruyen los tornados | Todo (también casas), Solo naturaleza (árboles, pasto y tierra), Nada (solo empujan) | Todo |
| El granizo lastima | Medio corazón de vez en cuando a cielo abierto, en survival | Sí |
| Tomas de cine | Movimientos de cámara en creativo al colocar el Núcleo y cuando bajan los tornados | Sí |
| Mostrar la barra de la tormenta | La línea de abajo con la fuerza, la fase y el tiempo | Sí |

Los ajustes se guardan en el mundo.

## Comandos de prueba

Necesitan trucos activados (o permisos de operador):

```
/scriptevent desastres:tormenta debil
/scriptevent desastres:tormenta fuerte
/scriptevent desastres:tormenta extrema
/scriptevent desastres:tormenta adelantar   (pasa a la siguiente fase)
/scriptevent desastres:tormenta saltar      (salta directo a la tormenta)
/scriptevent desastres:tormenta oleada      (aviso y oleada de tornados ya)
/scriptevent desastres:tormenta detener
/scriptevent desastres:tormenta estado
/scriptevent desastres:tornado              (un tornado frente a ti; o con coordenadas: x y z)
/scriptevent desastres:granizo              (30 s de granizo, con tormenta)
/scriptevent desastres:rayo                 (frente a ti; o con coordenadas: x y z)
/scriptevent desastres:centella             (frente a ti; o con coordenadas: x y z)
/scriptevent desastres:natural ahora        (la tormenta natural llega en menos de 10 s)
```

## Problemas comunes

- **No aparece el bloque o no pasa nada al colocarlo:** revisa que el paquete de **comportamiento** esté
  activado en el mundo (no basta con el de recursos).
- **Se ve "lagueado" en el celular:** pon *Calidad de los efectos* en **Baja** (menos partículas,
  tornados con menos detalle y menos escombros).
- **Se quedó la neblina** (no debería): `/fog @s remove desastres_tormenta`.
- **La cámara no regresó después de una toma** (no debería): sal y vuelve a entrar al mundo; se arregla sola.
- **Para reportar una falla:** activa *Ajustes → Creador → Registro de contenido (Content Log)*; los
  mensajes del add-on empiezan con `[Desastres]`. Una captura de esos mensajes ayuda mucho.

## Para desarrolladores

Código en TypeScript (`src/`), lógica pura en `src/core` (con pruebas) y la parte de Minecraft en `src/mc`.
Texturas, sonidos, modelos, animaciones y partículas se generan con los scripts de `tools/`.

```
npm install
npm test                 # pruebas de la lógica (node --test)
npm run check            # tipos + revisión de los paquetes
npm run package          # dist/*.mcaddon
python3 tools/bds_test.py /ruta/a/bedrock-server   # prueba en el servidor oficial
```

Regenerar recursos: `python3 tools/gen_textures.py`, `gen_sounds.py`, `gen_models.py`, `gen_particles.py`
(necesitan Pillow, numpy y ffmpeg). Antes de publicar una versión nueva, sube `version` en `package.json`.
