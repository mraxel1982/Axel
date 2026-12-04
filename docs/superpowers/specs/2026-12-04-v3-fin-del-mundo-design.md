# Desastres Naturales v3: Fin del mundo (diseño)

Fecha: 2026-12-04 · Estado: aprobado por el usuario ("ya puedes hacer la versión 3 del mod. Ya puedes
empezar a hacerlo"), con la dificultad **mortal** elegida por él.

## Intención

El usuario probó la v2 en su celular (Red Magic 11S Pro). Le gustaron las tomas de cine y cómo llegan las
nubes poco a poco. Pide una v3 mucho más dramática, "tipo película del fin del mundo":

- **Calidad al máximo.** "El rendimiento no es problema". Hay que quitar los límites y poner todo al máximo.
- **El granizo suena mal** y no parece granizo. Además, a veces los sonidos "salen de un lado" y al
  voltear se oyen mal en 3D. La tormenta se debe oír en todas partes.
- **Lluvia de huracán.** Encima de la lluvia normal debe caer otra más furiosa.
- **Más animaciones en los rayos**, aunque los de la v2 le gustaron.
- **Brote de tornados.** En la toma de cine solo bajaba uno. Ahora deben caer muchos, rápido y en lugares
  distintos, y la cámara debe enseñar cómo caen.
- **Impacto al tocar el suelo.** Cada tornado que toca el suelo, con o sin toma de cine, hace vibrar un
  poco la pantalla. Además saca una animación de impacto "muy chida, muy profesional".
- **Tornados con más detalle** y más animaciones.
- **Falla: el tornado se moría como un mob.** Se ponía rojo, se caía, salía el polvo de muerte y desaparecía.
- **Dificultad mortal.** La v2 "fue lo más fácil". Afuera debe ser muy difícil sobrevivir.
- **"Muchas animaciones" en todo:** cielo, suelo, tornados, nubes, rayos, lluvia, viento, granizo y sonido.
  También temblores y lo que yo crea que se vea chido.

## Metas

- Arreglar la muerte del tornado y que nunca vuelva a pasar con ninguna entidad del add-on.
- Calidad **Máxima** por defecto, con más partículas, más detalle y más escombros.
- **Ambiente estéreo:** la lluvia, el granizo, el viento y el follaje se oyen alrededor, sin lado. Los
  sonidos con dirección (truenos, tornados, impactos, vidrios) siguen en 3D a propósito.
- Un granizo que suene a hielo pegando.
- **Débil:** sin tornados. **Fuerte:** 3 a 5 tornados. **Extrema:** 8 a 12 tornados en oleadas que caen
  rápido. Con la dificultad mortal, afuera casi no se sobrevive en la Extrema.
- Bajo tierra se sigue estando a salvo. Es la regla clara del juego.
- Se mantiene lo que le gustó: la llegada de las nubes, las fases y las tomas de cine.
- Sonidos y texturas hechos por mí (procedurales). No se copia nada de terceros.
- Sigue sin experimentos y desde 1.21.90.

## No-metas

- Cambiar el cielo vanilla con shaders. Las nubes vanilla se tapan con partículas, no se quitan.
- Otros desastres.
- Un ajuste de "dificultad" aparte. La dificultad mortal es la única (decisión mía). Los ajustes que ya
  existen sirven para bajarla: *El granizo lastima*, *Rayos directos a jugadores* y *Lo que destruyen
  los tornados*.

## Anti-metas

- Que una entidad del add-on muestre la animación de muerte de un mob.
- Que la cámara, el HUD o el control se queden atorados después de la toma del brote.
- Que en creativo o espectador algo empuje, lastime o persiga al jugador mientras graba.
- Que bajo tierra el jugador muera por la tormenta.
- Que los tornados borren cofres, que la tormenta se quede "pegada" o que se traben los scripts.
- Que los sonidos de ambiente se queden de un lado.

## Enfoques considerados

1. **Construir sobre la v2 (elegido).** Se usa la misma arquitectura: lógica pura probada en
   `src/core`, la parte de Minecraft en `src/mc` y los generadores de `tools/`. Se suben números, se
   agregan capas y se arreglan fallas. Lo que le gustó al usuario se queda tal cual.
2. **Rehacer desde cero.** Se pierde lo que ya funciona y le gustó. Descartado.
3. **Apoyarse en lo vanilla** (rayo vanilla, más lluvia vanilla). No da el look pedido, y el rayo vanilla
   lastima a nuestras entidades. Descartado.

## Qué se construye

### 1. El tornado ya no "se muere" (falla de la v2)

**Causa, comprobada en el servidor 1.26.66:**

- Las entidades del add-on tienen `format_version` 1.21.0. En ese formato, el sensor de daño
  `"deals_damage": "no"` no tiene efecto.
- El tornado tenía 20 de vida. Le pegaban el daño de los rayos y centellas del add-on y el de asfixia
  cuando su base quedaba dentro de bloques. Al llegar a 0 moría: se ponía rojo, se caía y salía el polvo
  de muerte.
- En la prueba, el sensor sí funciona con `format_version` 1.21.90 (o con `false` booleano).
- Poner vida mínima 1 no sirve: el evento de muerte se dispara igual.
- Los escombros también "morían" al chocar (causa `contact`), por el `remove_on_hit` del proyectil.

**Arreglo:**

- Las entidades pasan a `format_version` 1.21.90 y conservan `"deals_damage": "no"`.
- Rayos, centellas y agua electrificada ignoran la familia `desastres`.
- El escombro ya no se quita con `remove_on_hit` / `destroy_on_hit`. Lo quita el script con
  `remove()`, que no tiene animación.
- La prueba en el servidor falla si muere cualquier entidad `desastres:*`.

### 2. Calidad Máxima

- Nueva calidad `maxima`, que es la de por defecto. Multiplicadores de partículas:
  baja 0.4, normal 1, alta 1.6, **máxima 2.4**.
- Muestras de bloques por tick por tornado: 5/8/11/**16**. Escombros a la vez: 20/40/60/**90**.
- Con Máxima, el tornado usa su modelo más detallado (`desastres:detalle` = 2).
- **Migración:** si el ajuste guardado viene de la v1/v2 (sin campo de versión) y dice "normal", pasa a
  Máxima. Era el valor por defecto, así que nadie lo eligió. Baja y Alta se respetan. Los ajustes se
  guardan con `v: 3`.

### 3. Sonido

**Ambiente estéreo.** Estos sonidos se oyen igual en todas direcciones:

- llovizna, lluvia, lluvia en el techo;
- granizo, granizo en el techo;
- follaje, aullido del viento;
- y los nuevos: lluvia de huracán, viento de huracán, rugido cercano del tornado.

Para lograrlo se definen con `"is3D": false` y se generan como OGG **estéreo** (izquierda y derecha
distintas, para que se sienta amplio). Esto arregla el sonido "de un lado".

**Con dirección (3D):**

- truenos (con retraso por distancia, como en la v2);
- rugido del tornado;
- impacto del tornado;
- vidrio roto;
- crujido de madera;
- rayos y centellas.

**Granizo nuevo (de cero):**

- Cada piedra es un "tic" de hielo: ataque seco, un brillo agudo que suena muy corto y a veces 1-2
  rebotes más chicos.
- Se mezclan varias capas: piedras cercanas, distintas y repartidas a los lados, y un "lavado" lejano
  muy denso.
- Variante sobre el pasto y la tierra: más sorda. Variante del techo: golpeteo de madera o lámina con
  resonancia.

**Sonidos nuevos o rehechos:**

- **Trueno que rueda:** después del golpe, el retumbo se pasea de un lado al otro. Son 2 o 3 colas que
  suenan desde puntos que giran alrededor del jugador. Los archivos son más largos y tienen varios picos.
- **Tren de carga:** rugido grave y continuo del tornado, con pulso de "tren" y silbido cuando está cerca.
  Cerca de un tornado suena además una cama estéreo que envuelve.
- **Impacto del tornado:** golpe subgrave, estruendo de escombros y retumbo de cola.
- **Crujido de madera:** suena bajo techo con viento fuerte y cerca de tornados.
- **Vidrio roto:** cuando el granizo grande rompe vidrios.
- **Sirena:** sube y baja como una sirena real de alerta. Es estéreo.

### 4. Lluvia de huracán y ráfagas

- **Ráfagas.** Hay una "envolvente" de ráfagas para toda la tormenta: cada 6-14 s llega una ráfaga de
  2-4 s. Cada ráfaga sube la lluvia furiosa, el viento (sonido y partículas) y el empujón a los jugadores.
- **Lluvia furiosa.** Es una capa encima de la normal, en las fases de tormenta Fuerte y Extrema. No hay
  en la Débil.
  - Las gotas son largas, rápidas y muy inclinadas con el viento.
  - Pasan **cortinas** de lluvia (láminas grandes que cruzan con el viento: las "olas" del huracán).
  - Hay **rocío**: neblina baja que corre pegada al suelo.
  - Su sonido son camas estéreo de lluvia de huracán y viento de huracán.
- Bajo techo no cae adentro (sale arriba del techo, como la lluvia de la v2). Bajo tierra no hay.

### 5. Rayos

- **Parpadeo de re-descargas:** el canal principal se vuelve a encender 2-3 veces en ~0.4 s, cada vez
  con su destello.
- **Más gruesos y brillantes** en Máxima.
- **Destello en el cielo** para todo rayo a menos de ~150 bloques. Si está cerca, el destello es blanco.
  Si está lejos, es gris azulado tenue.
- **Rayos araña:** rayos horizontales larguísimos (60-140 bloques) que se van dibujando por partes bajo
  las nubes durante ~0.5-0.8 s.
  - Fuerte: cada 8-20 s. Extrema: cada 4-12 s.
  - También salen al final de la fase de nubes.
- **Impacto en el suelo:** quedan una marca quemada que dura unos segundos, terrones que saltan y vapor.
- **Rayo gigante** de vez en cuando: 3% de los rayos en la Fuerte y 6% en la Extrema.
- **Rayos junto a los tornados:** cada tornado atrae rayos a 12-40 bloques cada 4-10 s.

### 6. Cielo

- **Techo de nubes.** Es una capa de láminas oscuras arriba de nuestras nubes que tapa las nubes blancas
  vanilla.
  - Crece desde el lado del viento igual que las nubes de la v2: en la fase de nubes según la cobertura,
    completa en la tormenta, y se va en "se aleja".
  - Está a la altura de las nubes más 10-20 bloques, y siempre debajo de y=128.
- **Jirones (scud):** pedazos de nube bajos y oscuros que corren rápido con el viento.
- **Cielo verde antes de los tornados:**
  - La niebla verdosa de la v2 se queda.
  - El techo y los jirones se tiñen de verde durante la calma.
  - En la Extrema, el aviso dice **"¡BROTE DE TORNADOS!"**.

### 7. Suelo

- **Charcos:** manchas de agua con ondas sobre el suelo alrededor del jugador. Duran ~20-30 s y aparecen
  más conforme llueve más.
- **Salpicaduras** más visibles y **rocío** (sección 4).
- **Granizo en el suelo:** las piedras que caen se quedan 20-40 s donde caen (evento de la partícula,
  sin costo de script).
- **Vidrios rotos:** el granizo grande de la Extrema rompe a veces bloques y paneles de vidrio expuestos
  cerca de los jugadores. Solo pasa con *Daño al terreno* encendido.

### 8. Granizo

- En la Fuerte, normal. En la Extrema, **granizo grande**: piedras más grandes que rebotan más fuerte y
  se despedazan en esquirlas.
- El daño está en la tabla de dificultad mortal (sección 14).

### 9. Brote de tornados

| | Débil | Fuerte | Extrema |
|---|---|---|---|
| Oleadas | 0 | 2 | 3 |
| Tornados por oleada | 0 | 1-2 y 2-3 | 2-3, 3-4 y 3-5 |
| Total | 0 | 3-5 | 8-12 |
| Ventanas (avance de la fase tormenta) | | [0.35, 0.55], [0.6, 0.85] | [0.25, 0.4], [0.45, 0.6], [0.68, 0.85] |

- Dentro de una oleada caen **rápido**, con 0.6-1.8 s entre uno y otro.
- Bajan en ~1.5 s (antes en 2 s).
- Caen **en lugares distintos** alrededor del ancla, a 24-60 bloques, con preferencia del lado de donde
  viene el viento y al menos a 22 bloques entre sí.
- Máximo 12 tornados a la vez.
- Cada uno dura 35-70 s en el suelo.

### 10. Toma de cine del brote (creativo, ajuste *Tomas de cine*)

Al bajar una oleada, a quien está en creativo a menos de 100 bloques le toca una **secuencia con cortes**:

1. Por cada tornado (hasta 5), la cámara **corta** a un punto bajo, a 26-36 bloques del lugar donde va
   a tocar el suelo, del lado del jugador.
   - Mira hacia arriba el embudo que baja y se acerca despacio.
   - Al tocar el suelo, la pantalla vibra un poco y hay un destello de polvo.
   - Cada corte dura ~1.2-1.8 s. Si dos toques están a menos de 1.2 s, el segundo no tiene corte
     propio: se ve en la toma final.
2. **Toma aérea final** (~3 s): la cámara queda alta, detrás del jugador, y mira todos los tornados
   en el suelo.
3. La cámara regresa a los ojos del jugador. El control y el HUD regresan como en la v2, también si se
   sale a la mitad.

El orden y los tiempos de la oleada se calculan antes, en `src/core`. La toma se arma con ese plan.

### 11. Impacto al tocar el suelo (siempre, con o sin toma)

- **Onda expansiva:** dos anillos de polvo que se abren rápido a ras del suelo (uno veloz y otro más
  lento y alto).
- **Estallido de terrones**, pasto y astillas en arco, más los escombros reales del arranque inicial.
- **Grietas** en el suelo alrededor del punto de impacto. Son marcas planas que duran ~10 s.
- **Columna de polvo** que sube por el embudo y **destello** de polvo en la base.
- El embudo se **aplasta y ensancha de abajo** al pegar, y luego se acomoda (animación de ~0.6 s).
- **Golpe grave** que se oye hasta ~160 bloques. Es 3D y llega del lado del tornado.
- **Temblor de cámara** según la distancia: fuerte cerca (hasta 1.2) y nada desde 120 bloques. Bajo
  tierra se siente a la mitad.

### 12. Tornado con más detalle

- **Embudo:**
  - 16 tramos (antes 11);
  - dos capas que giran en sentidos contrarios: funda translúcida afuera y núcleo más denso adentro;
  - la textura se desliza (ya existe);
  - "respira": el ancho late poco a poco.
- **Visible de noche:**
  - colores más claros (gris y café claro);
  - una funda aditiva tenue que le da silueta en la oscuridad;
  - relámpagos dentro de la nube del tornado.
- **Nube del tornado (wall cloud)** más grande, con jirones que giran rápido alrededor.
- **Base:**
  - nube de polvo y escombros que gira y sube;
  - polvo que entra en espiral por el suelo hacia la base;
  - escombros visibles orbitando: más, más grandes y de varios tipos.
- **Mini vórtices:** 2-3 embudos delgados que orbitan cerca de la base. Salen en ~1 de cada 3 tornados
  (según su semilla) y solo en Máxima.
- **Final "en cuerda" (~4.5 s, antes 2.5 s):**
  1. el embudo adelgaza hasta ser una cuerda;
  2. se retuerce en forma de S;
  3. se recoge hacia la nube;
  4. el polvo de la base se apaga.

  Nada de animación de muerte.
- Las partículas pegadas al tornado escalan con su tamaño.

### 13. Temblores

- Cerca de un tornado activo el suelo tiembla de forma continua. Se renueva cada segundo:
  - a 15 bloques o menos, temblor 0.6;
  - baja hasta 0 a los 60 bloques;
  - bajo tierra, a la mitad.
- También tiemblan los toques (sección 11) y los rayos gigantes.

### 14. Dificultad mortal (solo survival y aventura; creativo y espectador nunca)

| | v2 | v3 mortal |
|---|---|---|
| Alcance del jalón del tornado | 4 × núcleo | 5 × núcleo |
| Jalón / giro (afuera del núcleo) | 0.05+0.10f / 0.16f | 0.08+0.17f / 0.24f |
| Subida en el núcleo | 0.12-0.18 | 0.18-0.28 |
| Altura máxima a la que sube a un jugador | 8 bloques | 30 bloques |
| **Aventón:** arriba de 18 bloques en el núcleo | no | lo avienta hacia afuera y la caída es casi siempre mortal |
| Daño del núcleo | 2 cada 1 s | 2 cada 0.5 s |
| Daño del escombro | 3 | 6 |
| Tornado que **persigue** | no | Fuerte 50%, Extrema 70% de los cambios de rumbo van hacia el jugador expuesto más cercano (≤ 64 bloques), adelantándose a su movimiento |
| Velocidad del tornado | 2-4 bloques/s | 2.4-5.6 bloques/s (correr apenas alcanza) |
| Ráfagas que empujan al jugador expuesto | no | durante cada ráfaga, empujón cada 0.5 s, proporcional al viento |
| Granizo (Fuerte) | 1 de daño cada 3 s | 1 cada 2 s |
| Granizo grande (Extrema) | 1 cada 3 s | 2 cada 1.5 s, con un empujoncito |
| Rayo directo a un jugador expuesto | 4% / 7% / 11% | 6% / 13% / 22% |
| Daño del rayo (radio 3) | 5 | 7, y además fuego |
| Rayos a tierra (Extrema) | cada 12-36 ticks, a 6-40 bloques | cada 10-30 ticks, a 4-36 bloques |

- **"Expuesto"** = a cielo abierto, sin techo. Bajo techo no hay granizo, ni rayo directo, ni ráfagas.
  El tornado sí entra a las casas: las desarma si *Lo que destruyen* = Todo.
- **Bajo tierra** no hay jalón, ráfagas, granizo, rayo ni aventón. Es el único lugar seguro.

### 15. Menú, HUD, comandos y versión

- **Ajustes → Calidad:** Baja, Normal, Alta, **Máxima**.
- **HUD:** igual que la v2. Avisos nuevos:
  - "¡BROTE DE TORNADOS!" en la Extrema;
  - "¡Granizo grande! Ponte a cubierto".
- **Comandos:** los mismos. `desastres:tormenta oleada` lanza la siguiente oleada con su tamaño real,
  con toma de cine.
- **Versión 3.0.0**, con el README actualizado y la prueba del servidor actualizada.

## Lo que queda al constructor

Esto lo decido yo al construir. No cambia lo de arriba:

- Las texturas, curvas de sonido y tiempos exactos de cada partícula.
- Los nombres de archivos y funciones nuevas.
- Cómo se reparte el trabajo de cada tick.
- La cantidad exacta de partículas por efecto, siempre que se respeten los multiplicadores de calidad.

## Riesgos y cómo se cubren

- **Demasiadas partículas en Máxima.** Todo pasa por el multiplicador de calidad, y Baja/Normal/Alta
  siguen existiendo.
- **Scripts lentos con 12 tornados.** El trabajo de cada tornado por tick ya está acotado (muestras y
  escombros). Los temblores y rayos cercanos van cada segundo, no cada tick.
- **`camerashake` / `camera.fade` durante la cámara libre** puede no verse igual en todos los
  dispositivos. Es un adorno: la toma funciona sin eso.
- **El techo de nubes no tapa del todo las nubes vanilla muy lejanas.** La niebla de la tormenta las
  esconde. Si no alcanza, es una limitación de Bedrock que se anota.
- **Partículas escaladas por el tamaño del tornado.** Si `pre_effect_script` no pasa la escala a la
  partícula, se usa un tamaño fijo calibrado, como en la v2.
- La apariencia y el sonido no se pueden juzgar en el servidor (no tiene pantalla ni bocinas). Se revisan
  con vistas previas generadas, se dejan anotados y el usuario los prueba en su celular.
