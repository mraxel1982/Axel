# CLOSE TO ME (antes NEON OVERDRIVE V3 — ULTIMATE REMASTER): informe

Archivo: `CLOSE_TO_ME.gmd`

El nivel no lleva letreros ni textos: lo único escrito es el título CLOSE TO ME, al inicio y al
final.

| Dato | Valor |
|---|---|
| Duración | 2:32, velocidad 1x en todo el nivel |
| Canción para la que está hecho | "Close to Me" (my!lane), 126 BPM |
| Canción que trae el archivo | Newgrounds 80273, Animation Warrior Theme (se reemplaza por Close to Me) |
| Objetos | 24,637 |
| Triggers | 2,696 |
| Grupos / canales de color | 893 / 67 |
| Objetos que oculta el modo de bajo detalle | 5,493 |
| Dificultad pensada | Normal/Difícil |

## Cómo usarlo

1. Importa el `.gmd` con GDShare. Sale como un nivel aparte, **CLOSE TO ME**: tus otros niveles no
   se tocan.
2. Con **Jukebox**, cambia la canción por el mismo MP3 de "Close to Me" que mandaste,
   **desde el segundo 0, sin offset**. Con la canción 80273 no va a coincidir con la música.
3. Si tu celular se traba, activa **Low Detail Mode** en las opciones del nivel.

---

## 1. Informe de modificaciones

### Qué se reconstruyó

**El recorrido completo.** La V3 iba al ritmo de Electroman y duraba 1:23. Como pediste, se hizo
uno nuevo de 2:32 para "Close to Me", con los clics en los golpes de la canción:

| Tiempo | Escena | Modo |
|---|---|---|
| 0:00 – 0:23 | NEON CITY | Cubo |
| 0:23 – 0:31 | NEON CITY (drop) | Nave entre torres |
| 0:31 – 0:38 | MOON DISTRICT | Bola |
| 0:38 – 0:46 | MOON DISTRICT | Ovni |
| 0:46 – 1:01 | NEON ENTERTAINMENT | Robot |
| 1:01 – 1:16 | INDUSTRIAL CORE | Nave entre máquinas |
| 1:16 – 1:32 | OVERDRIVE WARNING | Ola |
| 1:32 – 1:47 | ORBITAL SYSTEM + NEON CORE | Ovni suave |
| 1:47 – 1:55 | DIMENSIONAL OVERDRIVE | Araña |
| 1:55 – 2:02 | DIMENSIONAL OVERDRIVE (invertido) | Swing |
| 2:02 – 2:10 | FINAL HYPERDRIVE (clímax) | Cubo |
| 2:10 – 2:17 | FINAL HYPERDRIVE | Nave |
| 2:17 – 2:32 | FINAL | Cubo tranquilo y título |

**La decoración completa.** Son 10 escenas distintas (Neon City tiene dos partes), cada una con su
paleta y su pieza central:

- **NEON CITY**: título que se enciende letra por letra, sol synthwave que sale detrás de la
  ciudad, edificios que suben por filas, autopista con autos de luz y faroles.
- **MOON DISTRICT**: luna gigante, base lunar, columnas, satélites y estrellas.
- **NEON ENTERTAINMENT**: bocina circular gigante con barras que saltan, pantallas con
  ecualizador, torres de bocinas y reflectores.
- **INDUSTRIAL CORE**: pistones, tuberías, turbinas y un reactor por estados: apagado, arranque,
  funcionamiento, sobrecarga (naranja), explosión y apagado. Un anillo mecánico gigante gira y
  se abre como un túnel.
- **OVERDRIVE WARNING**: señal de advertencia gigante con haces, rayos y brasas rojas.
- **ORBITAL SYSTEM**: nebulosa, planeta con anillos, asteroides, cubos gigantes, estaciones que
  giran y elevadores espaciales.
- **DIMENSIONAL OVERDRIVE**: túnel en 3D hacia un punto de fuga con cubos en perspectiva; luego
  el mundo se invierte en una rejilla con un portal de rombos.
- **FINAL HYPERDRIVE**: sol enorme con ondas, ciudad, autopista a toda velocidad y
  líneas de velocidad.
- **FINAL**: atardecer, la ciudad se apaga por partes y aparece el título CLOSE TO ME.

**El NEON CORE** (1:32 – 1:47), en tres fases:

| Fase | Tiempo | Qué pasa |
|---|---|---|
| ACTIVATION | 1:32 – 1:39 | Aparece pieza por pieza, una por compás; los anillos empiezan a girar |
| OVERLOAD | 1:39 – 1:44 | Los anillos se aceleran, chispas, late cada vez más rápido |
| COLLAPSE | 1:44 – 1:47 | Estalla con destello blanco; apagón, y solo queda una chispa que late hasta el drop |

**Una transición distinta en cada cambio:**

| Tiempo | Transición |
|---|---|
| 0:30 | Compuertas que chocan y se abren |
| 0:45 | Línea de energía que barre la pantalla y cambia azul por magenta |
| 1:01 | Persianas metálicas |
| 1:15 | El reactor explota en blanco, apagón y mundo rojo |
| 1:31 | El mundo rojo se hunde y se abre el espacio |
| 1:44 | Colapso del NEON CORE, silencio en negro y destello al drop |
| 2:01 | Anillo gigante que da una vuelta y se parte en dos |
| 2:17 | El atardecer entra poco a poco |

### Qué se conservó de la V3

- La identidad: sol synthwave, ciudad neón, luna, planetas, estrellas y título de neón.
- El sistema de colores que ya se probó en el juego: por escena cambian pocos colores base y los
  demás los copian, así todo combina.
- Las reglas que arreglaron los errores anteriores (colores que tapaban la pantalla y bloques
  invisibles).

### Animaciones y efectos nuevos

- Piezas que se arman, estallan y se desmontan (NEON CORE, reactor, anillo de la transición).
- Objetos en 3D: cubos y túneles con caras de distinta luz y perspectiva.
- Luces que recorren estructuras, autos, pistones, turbinas, puertas y persianas.
- Partículas según la zona: polvo de luz en la ciudad, chispas en la planta, brasas en la alerta,
  estrellas y cristales en el espacio.
- Golpes de la canción: ecualizadores, reflectores, bocinas y pulsos del cielo.

### Cámara

- 25 zooms, entre 0.75 (lejos, para presentar la ciudad final) y 1.06 (cerca, antes del drop).
- 12 temblores, solo en momentos fuertes: drops, compuertas, persianas, explosiones y cambios de
  mundo, más uno suave mientras el NEON CORE se sobrecarga.
- No se usa giro ni desplazamiento de cámara: no pude confirmar esos formatos.

### Optimización

- Cada escena espera abajo de la pantalla y solo se mueve mientras se ve.
- Los pulsos de color son 9 triggers compartidos (la V3 tenía 902) que se lanzan en cada golpe.
- Los bucles se detienen cuando termina su escena.
- El modo de bajo detalle solo oculta luces pequeñas, ventanas, partículas, estrellas y destellos;
  nunca un bloque, pico, orbe ni portal.
- El generador elimina solo los triggers que no hacen nada.

---

## 2. Informe técnico

### Triggers

| Tipo | Cantidad | Uso |
|---|---|---|
| Spawn | 1,242 | Bucles y golpes de la canción |
| Alpha | 663 | Encendidos, parpadeos, apagones |
| Move | 492 | Capas, parallax, puertas, piezas |
| Color | 133 | Paletas por escena y estados del reactor |
| Rotate | 77 | Anillos, turbinas, haces |
| Stop | 27 | Detener bucles al terminar una escena |
| Zoom | 25 | Cámara |
| Scale | 16 | Túnel que avanza, anillos del núcleo, chispa |
| Shake | 12 | Impactos |
| Pulse | 9 | Pulsos compartidos |

### Canales de color

| Canales | Para qué |
|---|---|
| Fondo + 1–4 | Colores base de cada escena: cielo, neón principal, acento, cálido y horizonte |
| 5–6 | Picos y texto (siempre blancos, para que se lean) |
| 10–49 | Copias de los base con ajuste HSV: niebla lejana, sombras, líneas, brillos |
| 50–56 | Fijos: estrellas, blanco, rojo, y las cortinas del apagón (55) y el destello (56) |
| 57–62 | Caras de los cubos 3D (arriba clara, lado media, frente oscuro) |
| 63–66 | Estados del reactor y del NEON CORE |

### Grupos

Se crean en orden, por escena. Hay de cinco tipos:

- **Capa**: mueve toda la escena para entrar, seguir al jugador con parallax (0.9 lejos, 0.65
  medio) y salir.
- **Bucle**: giros, flotación, autos, parpadeos.
- **Efecto**: se lanza con spawn en los golpes de la canción.
- **Evento**: cada pieza del NEON CORE, cada letra del título, cada grupo de
  ventanas del final.

### Revisiones automáticas

El generador se detiene si:
- alguna decoración puede chocar con el jugador (todo lleva Passable y No Touch);
- una pieza estirada está en un grupo que gira;
- un objeto está en dos grupos que cambian de opacidad.

`check_gmd.py` revisa además el formato, colores, posiciones y figuras grandes y brillantes.

La relación completa entre la canción y cada efecto está en `SYNC_TABLE.md`.

---

## 3. Estado de pruebas

### Probado aquí

- **Formato del archivo**: se descomprime y se lee bien; sin colores que tapen la pantalla, sin
  decoración sólida y sin piezas mal giradas.
- **Que se puede pasar**: un simulador con la física del juego (basado en OpenGD) completa el
  nivel. Son 77 clics de cubo, bola, robot y araña; el más justo permite 0.15 segundos de
  diferencia. Nave, ovni, ola y swing pasan con 6 unidades de margen.
- **Cómo se ve**: video de todo el nivel hecho con mi programa, con tu canción.

### Falta probar en el juego

No pude jugarlo en Geometry Dash. Esto es lo que conviene revisar:

| Qué | Si fallara |
|---|---|
| Rendimiento en tu celular. Las partes más cargadas: 0:16–0:30, 1:32–1:44 y 2:06–2:17 | Usa Low Detail Mode y dime dónde se traba |
| Trigger de escala (nuevo en este nivel): avance del túnel 3D y explosión del NEON CORE | El túnel se queda quieto; se sigue pudiendo jugar |
| Zoom de cámara | No se nota el acercamiento; se sigue pudiendo jugar |
| Física de robot, araña y swing (mi simulador la aproxima) | Si un salto se siente injusto, dime en qué segundo |
| Que termine junto con la canción (2:32) | Dime si termina antes o después |
| Bucles de luces en modo práctica | Es solo visual |

**No incluido:** efectos de sonido. No pude confirmar el formato de ese trigger de la 2.2, y un error
ahí podría dañar el nivel.

---

## 4. Vista previa

Te mandé el video por el chat. No está en el repo porque lleva tu canción.

Es aproximado: lo que se anima en bucle (anillos que giran, luces que corren, piezas que flotan)
aparece quieto, y el avance del túnel no se ve. En el juego sí deben moverse. (El video es de antes de quitar los
letreros y cambiar el título.)
