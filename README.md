# Desastres Naturales: Tormenta Eléctrica (Minecraft Bedrock)

Add-on para Minecraft Bedrock que agrega una **supercelda de fin del mundo**: nubes que llegan poco a
poco y tapan el cielo, lluvia de huracán con ráfagas, **granizo** (grande en la Extrema), rayos en 3D que
parpadean, rayos araña bajo las nubes, truenos con retraso según la distancia, **brotes de tornados** que
bajan de las nubes uno tras otro, temblores, escombros volando, **tomas de cine** en creativo y un
bloque 3D para controlarla: el **Núcleo de Tormenta**.

Versión 3.1.0. Es el primer desastre de la serie; los demás vendrán después.

**Aviso:** en survival es **mortal**. Los tornados persiguen, levantan y avientan; el granizo y los rayos
lastiman de verdad. Bajo tierra es el único lugar seguro.

## Instalar

1. Abre el archivo `Desastres Naturales - Tormenta Electrica v3.1.0.mcaddon` (en celular: "Abrir con Minecraft").
   Se importan dos paquetes: **Comportamiento** y **Recursos**.
2. En tu mundo: *Editar mundo → Paquetes de comportamiento* → activa
   **Desastres Naturales - Tormenta Eléctrica (Comportamiento)**. El de recursos se activa solo.
3. No necesita experimentos. Funciona desde Minecraft **1.21.90** en adelante (probado con 1.26.66).

Para actualizar desde la v1 o la v2, abre el `.mcaddon` nuevo: Minecraft reemplaza la versión anterior y
tus ajustes se conservan. Si tenías la calidad en **Normal** (la de antes por defecto), pasa a **Máxima**.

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

1. **Se nubla (~1 min y medio):** llegan nubes grises poco a poco desde el lado del viento y un techo de
   nubes oscuras tapa el cielo. A lo lejos, bajo el frente de nubes, se ve venir una **pared de lluvia**
   oscura antes de que empiece a llover. Al final se ven los primeros relámpagos y rayos araña.
2. **Llovizna (~1 min):** empieza a chispear y el viento sube: hojas y pasto volando por todos lados.
3. **Tormenta (2, 3 o 4 min según la fuerza):** aguacero con nubes negras, neblina, truenos y rayos
   alrededor de cada jugador, y además:
   - **Lluvia de huracán** en la Fuerte y la Extrema: cada 6-14 s llega una **ráfaga** de 2-4 s con
     cortinas de lluvia, rocío pegado al suelo y un empujón a quien esté a cielo abierto.
   - **Rayos** que parpadean 2-3 veces, destellos en el cielo, **rayos araña** larguísimos bajo las
     nubes y, de vez en cuando, un **rayo gigante**. Donde cae un rayo queda una marca quemada.
   - **Charcos** con ondas que crecen conforme llueve.
   - **Granizo** en la Fuerte; **granizo grande** en la Extrema, que rebota fuerte, se queda un rato en
     el suelo y puede romper vidrios (con *Daño al terreno*).
   - **Brotes de tornados** en la Fuerte y la Extrema (abajo).
4. **Se aleja (~1 min):** la lluvia baja, los rayos se van y el cielo se despeja. La pared de lluvia se
   aleja del otro lado y, si es de día, sale un **arcoíris** (del lado contrario al sol, con un segundo
   arco tenue) y **haces de sol** que bajan entre las nubes.

Abajo de la pantalla se ve la fuerza, la fase, el tiempo que falta y si hay granizo o tornados
(se puede quitar en los ajustes).

| | Débil | Fuerte | Extrema |
|---|---|---|---|
| Nubes, llovizna, lluvia y rayos | Sí (pocos rayos) | Sí, con lluvia de huracán | Todo al máximo |
| Granizo | No | 1 vez | 2 veces, granizo grande |
| Tornados | No | 3 a 5, en 2 oleadas | 8 a 12, en 3 oleadas |
| Duración total | ~5 min y medio | ~6 min y medio | ~7 min y medio |

### Los tornados

- **Aviso:** unos 6 segundos antes suena una sirena, el cielo se pone verdoso y aparece
  **"¡TORNADO!"** (o **"¡BROTE DE TORNADOS!"** si vienen 3 o más). Es la señal para meterse bajo tierra.
- **Bajan de las nubes** en un segundo y medio, uno tras otro (0.6 a 1.8 s entre cada uno), en lugares
  distintos. Al tocar el suelo: onda de polvo, grietas, columna de tierra, un golpe que se oye lejos y
  temblor para todos los que estén cerca, haya toma de cine o no. Puede haber hasta 12 a la vez.
- Duran de 35 a 70 segundos en el suelo: rugen, arrancan bloques, los avientan por el aire y atraen
  rayos a su alrededor. **El suelo tiembla un poco** cerca de ellos.
- **No se enciman:** cada oleada baja lejos de los tornados que ya están abajo, cada uno escoge su
  camino lejos de los demás y, si dos se acercan, se esquivan.
- Los de Máxima tienen embudo de 16 tramos, banda de polvo en la base, escombros de 8 tipos, nube con
  relámpagos adentro y, a veces, mini vórtices.
- **Destellos de transformador:** cada 5 a 12 segundos revientan destellos azul-verde en la base, con
  chispas y un chasquido eléctrico que se oye lejos. Si el tornado arranca una casa, revientan antes.
- **Polvo que corre por el suelo** hacia la base desde unos 30 bloques, girando cada vez más rápido.
- **Neblina de polvo:** entre más cerca estás de un tornado, más café y cerrada se pone la neblina.
- Los escombros que salen volando dejan una **estela de polvo**.
- **Al terminar** el embudo adelgaza hasta ser una cuerda, se retuerce y se recoge hacia la nube.
- **Nunca tocan** cofres, barriles, hornos y demás bloques que guardan cosas, ni puertas, camas,
  obsidiana, bedrock, portales o bloques de comando. Con *Lo que destruyen los tornados* puedes
  limitarlos a la naturaleza o a nada.
- **Toma de cine del brote** (creativo, a menos de 100 bloques): cortes rápidos a cada tornado justo
  cuando toca el suelo, con sacudida, y al final una toma aérea. La cámara nunca se mete en cerros ni
  árboles, ni queda encima o detrás de otro tornado.

### Dificultad mortal (survival y aventura)

En creativo y espectador nada te empuja ni te lastima. En survival y aventura:

- **Los tornados te persiguen:** en la Fuerte la mitad de sus cambios de rumbo van hacia el jugador
  expuesto más cercano (a 64 bloques o menos), y en la Extrema 7 de cada 10, adelantándose a hacia
  donde corres. Van a 2.4-5.6 bloques por segundo: correr apenas alcanza.
- **Jalan desde lejos** (5 veces el ancho de su centro), te hacen girar y te suben **hasta 30 bloques**.
  Si pasas de 18 bloques dentro del tornado, **te avienta hacia afuera** y la caída casi siempre mata.
- El centro del tornado quita **un corazón cada medio segundo**. Los escombros quitan **3 corazones**.
- **Rayos:** a cielo abierto, un rayo te puede caer encima (6 %, 13 % o 22 % de los rayos cercanos, según
  la fuerza). Quita 3 corazones y medio a 3 bloques a la redonda y prende fuego.
- **Granizo:** medio corazón cada 2 s en la Fuerte; el granizo grande de la Extrema quita un corazón
  cada segundo y medio y te empuja un poco.
- **Ráfagas:** durante cada ráfaga el viento te empuja si estás a cielo abierto.

### Cómo protegerse

- **Bajo tierra** (un sótano o una cueva) es **el único lugar seguro**: ahí no te jalan los tornados ni
  te avientan, y no hay ráfagas, granizo, rayos, neblina ni lluvia; los truenos se oyen apagados.
- **Bajo techo** no te cae granizo ni un rayo directo y las ráfagas no te empujan, y un tornado no te
  persigue. Pero **el tornado sí entra a las casas**: las desarma si *Lo que destruyen* está en *Todo*.
- Los rayos buscan **lo más alto**: árboles, torres, cerros.
- Un **pararrayos** (cualquier variante de cobre) desvía los rayos que caen a menos de 16 bloques,
  también los que caen junto a los tornados.
- El fuego de los rayos solo prende en la naturaleza (pasto, hojas, tierra...). **Tus construcciones no
  se queman** (pero un tornado sí las puede desarmar, según el ajuste).
- El **agua** se electrifica cuando le cae un rayo: no nades cerca.

## Ajustes (menú del núcleo → Ajustes)

| Ajuste | Qué hace | Por defecto |
|---|---|---|
| Tormentas naturales | Si llegan solas en survival | Sí |
| Frecuencia | Rara (cada 5-9 días), Normal (2.5-5), Frecuente (1-2.5) | Normal |
| Daño al terreno | Fuego en la naturaleza, pasto quemado, arena que se vuelve vidrio, vidrios rotos por el granizo grande | Sí |
| Rayos directos a jugadores | Si un rayo le puede caer a un jugador a cielo abierto | Sí |
| Calidad de los efectos | Baja (para celular), Normal, Alta, Máxima (todo al máximo: más partículas, tornados con el modelo más detallado y más escombros) | Máxima |
| Lo que destruyen los tornados | Todo (también casas), Solo naturaleza (árboles, pasto y tierra), Nada (solo empujan) | Todo |
| El granizo lastima | Si el granizo quita vida a cielo abierto, en survival | Sí |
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
/scriptevent desastres:tormenta oleada      (aviso y la siguiente oleada de tornados ya)
/scriptevent desastres:tormenta detener
/scriptevent desastres:tormenta estado
/scriptevent desastres:tornado              (un tornado frente a ti; o con coordenadas: x y z)
/scriptevent desastres:granizo              (30 s de granizo, con tormenta)
/scriptevent desastres:rayo                 (frente a ti; o con coordenadas: x y z)
/scriptevent desastres:centella             (frente a ti; o con coordenadas: x y z)
/scriptevent desastres:natural ahora        (la tormenta natural llega en menos de 10 s)
/scriptevent desastres:efecto transformador (destellos en los tornados, o frente a ti si no hay)
/scriptevent desastres:efecto arcoiris      (el arcoíris y los haces de sol ya; solo de día)
/scriptevent desastres:efecto pared         (la pared de lluvia enfrente de ti)
```

## Problemas comunes

- **No aparece el bloque o no pasa nada al colocarlo:** revisa que el paquete de **comportamiento** esté
  activado en el mundo (no basta con el de recursos).
- **Se ve "lagueado":** baja *Calidad de los efectos* a **Alta**, **Normal** o **Baja** (menos partículas,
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
