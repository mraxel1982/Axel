# Desastres Naturales v3.2: El Apagón (diseño)

Fecha: 2026-12-05 · Estado: aprobado por el usuario en el chat ("si me late todo empieza a hacerlo").
Le propuse todo lo de abajo en un mensaje; lo que no estaba en ese mensaje está marcado como **decisión mía**.

## Intención

El usuario quiere que al terminar la tormenta empiece un evento de terror: se va la luz, una voz habla y
se ríe, suena una alarma, y una criatura negra con ojos lo persigue destruyendo todo. Se inspiró en
Munci (Evade, Roblox) y mandó dos audios y dos imágenes. Munci y esos audios son de otro juego: **no se
usan**. Se hace una criatura propia con la misma idea, y sonidos propios con la misma forma que sus audios:
- voz, risa y alarma de sirena al inicio;
- un zumbido bajito para la normal;
- un rugido distorsionado fuertísimo para la enojada.

También pidió dos arreglos de la v3.1:
1. Quitar la cinemática de cuando caen los tornados ("a veces me llega a dar errores"; no tiene captura).
2. El audio de los tornados: a veces no se oyen al caer, y luego suenan todos los mismos audios a la vez.

Juega en un celular potente ("el rendimiento no es problema"), le encantó el temblor al caer los tornados
y quiere el mod "mortal".

## Metas

### A. Arreglos

1. **Sin cinemática de tornados.** Ni la toma de un tornado bajando ni la del brote. Se quedan:
   - el temblor al caer;
   - la toma del Núcleo (el usuario pidió quitar "nomás eso").
2. **Audio de tornados.**
   - Causa probable de que no se oigan: en la cinemática la cámara está lejos y los sonidos se ponen
     junto al jugador. Se va con la cinemática.
   - Causa segura de que se encimen: todos los tornados repiten los mismos 3 rugidos cada 100 ticks
     exactos, y el toque tiene un solo archivo.
   - Arreglo:
     - cada tornado ruge cada 90–150 ticks al azar;
     - entre dos rugidos que oye un mismo jugador pasan al menos 30 ticks;
     - cada jugador solo oye rugir a los 3 tornados más cercanos;
     - 6 variantes de rugido y 3 de toque.

### B. El Apagón

Pasa cuando una tormenta termina sola (el temporizador llega a 0, o "Adelantar fase" hasta el fin):
- solo si el ajuste está prendido;
- solo si hay alguien en el mundo normal;
- nunca si ya hay un apagón en curso.

La versión **enojada** sale 1 de cada 10 veces.

**Línea de tiempo** (ticks desde el inicio; 20 ticks = 1 s). Los números exactos los fija el plan con las
duraciones de los sonidos.

| Momento | Qué pasa |
|---|---|
| 0 | Sonido de corte de luz (zumbido eléctrico que se muere). Tres parpadeos negros de la pantalla. |
| ~1.3 s | Clac del interruptor: pantalla negra de golpe. Tapado por el negro: se hace de noche, niebla negra casi total, efecto de oscuridad. |
| ~2.5 s | El negro se levanta, pero no se ve nada: solo oscuridad. |
| ~3 s | Una voz grave y distorsionada dice «La tormenta se fue...». Mientras habla, **se abren dos ojos** frente al jugador. |
| ~5.4 s | «...pero yo no.» Los ojos se entrecierran y brillan más. |
| ~6.2 s | **Risa**. Con cada «ja» los ojos destellan, la pantalla tiembla y en los golpes fuertes hay un destello rojo oscuro. |
| ~9.4 s | Los ojos se cierran. Negro. |
| ~9.7 s | **Alarma** (sirena rápida). Destellos rojos al ritmo de la sirena. Título «EL APAGÓN», subtítulo «Corre.». |
| ~11.6 s | Empieza la **persecución**. |

**Persecución: 2 minutos.**
- La criatura aparece a unos 55 bloques frente al jugador y va directo hacia él.
- Vuela en línea recta y rompe todo en su camino: hace túneles en cerros y casas, y los bloques salen volando.
- Velocidad:
  - normal: un poco más lenta que correr;
  - enojada: un poco más rápida que correr;
  - las dos dan arranques de golpe cada pocos segundos.
- Si el jugador se aleja más de 90 bloques, la criatura **desaparece y reaparece** a ~50 bloques (detrás o
  enfrente), con estática.
- Ambiente:
  - noche, niebla negra (roja muy oscura la enojada) y oscuridad que late;
  - la alarma sigue sonando;
  - el zumbido (normal) o el rugido (enojada) suena desde donde está la criatura;
  - latidos más rápidos y fuertes entre más cerca está;
  - susurros alrededor;
  - relámpagos secos cerca de la criatura;
  - parpadeos negros de la pantalla cuando está cerca;
  - temblor moderado (el usuario pidió "no tanto");
  - ceniza oscura flotando;
  - de vez en cuando, **ojos falsos** que se abren en otra dirección y desaparecen.
- La barra de abajo cuenta «Sobrevive 1:47». Cuando la criatura está cerca, el texto se ve como una falla.

**Final.**
- **Aguantó los 2 minutos.** La criatura grita y se deshace en humo. La alarma se calla. Vuelve la luz con
  un zumbido que sube y parpadeos. Vuelve la hora que era y se quitan la niebla y la oscuridad. Título
  «Sobreviviste al Apagón», subtítulo «...por ahora».
- **Lo atrapó.** Susto: la criatura aparece pegada a su cara, con los ojos y una sonrisa dentada brillando,
  y grita fuertísimo. Luego todo se pone negro.
  - En survival o aventura se muere.
  - En creativo solo es el susto, con el título «Te atrapó».
  - El evento termina para todos.
- **Se detiene** con el comando, con una tormenta nueva o si no queda nadie a quien perseguir durante
  10 s: se limpia todo sin títulos.

### C. Ajustes, comandos y textos

- Ajuste nuevo «El Apagón al terminar la tormenta», prendido por defecto.
- El ajuste de destrucción de los tornados vale también para el Apagón. Su texto pasa a ser «Lo que
  destruyen los tornados y el Apagón». **Decisión mía**: quien protegió sus casas no espera que el
  Apagón se las tumbe.
- Comandos de prueba: `/scriptevent desastres:apagon [normal|enojado|parar|estado]`.
- La versión sube a 3.2.0.

## No-metas

- Usar a Munci, su nombre, su imagen o los audios del usuario.
- Cinemáticas con cámara durante el Apagón. La cámara no se mueve y no se bloquean los controles: las
  cinemáticas dieron errores y un control bloqueado que no se devuelve es lo peor que puede pasar.
- Imágenes en pantalla con JSON UI. No se pueden probar en el servidor y un error rompe la interfaz.

## Anti-metas (sería un fracaso aunque funcione)

- Que la pantalla quede negra, la niebla puesta o la noche para siempre: por un error, por cerrar el
  mundo a la mitad o por entrar después.
- Que el Apagón pase en medio de una tormenta, o que dos se encimen.
- Destellos blancos o azules que llenen la pantalla (la falla de la v3.0.0). Solo se usan:
  - negro (cortes y parpadeos);
  - rojo oscuro (destellos con la risa y la alarma).
- Vibración exagerada: la criatura cerca tiembla poco; el susto tiembla fuerte pero menos de 1 s.

## Restricciones

- @minecraft/server 2.0.0, como el resto. `camera.fade` admite hasta 10 s por tramo: los negros largos
  se encadenan.
- Las partículas lejanas usan el truco de siempre (emisor a 46 bloques o menos y la partícula se corre).
  La niebla negra tapa lo lejano, así que **los ojos lejanos son una partícula cerca del jugador**, en la
  dirección de la criatura y del tamaño que tendrían a esa distancia. Mientras no se mueva, no se nota la
  diferencia; se actualiza cada 2 ticks.
- Texturas y sonidos generados por código. La voz y los susurros salen de espeak-ng (síntesis de voz
  libre, en español), muy procesados. La risa, la alarma y lo demás son síntesis propia.
- Lo de Minecraft no se puede ver desde aquí. El servidor solo prueba que todo carga y corre sin errores;
  el usuario juzga cómo se ve y suena.

## Enfoques

**Pantalla negra.**

| Opción | Resultado |
|---|---|
| `camera.fade` negro todo el intro | Descartada: con el negro encima no se puede mostrar nada en el mundo; solo cambiar el color. |
| **Fade para los cortes + mundo casi negro** (noche, niebla negra a pocos bloques, efecto de oscuridad) | **Elegida.** Los ojos y el humo se ven en la oscuridad, y los cortes negros y rojos marcan el ritmo. |
| Imagen con JSON UI | Descartada (ver No-metas). |

**La criatura.**

| Opción | Resultado |
|---|---|
| **Entidad propia `desastres:apagon`** | **Elegida.** Planos de humo cruzados que giran, cara oscura, ojos y sonrisa aditivos que brillan sin luz (como el brillo del tornado), y mucho humo, chispas y estela en partículas. El script la mueve, como al tornado. |
| Solo partículas | Descartada: en el susto de cerca se vería hueca. |
| Un mob de vanilla con otra textura | Descartada: su IA y sus choques no se controlan. |

**Noche.**

| Opción | Resultado |
|---|---|
| **Cambiar la hora a medianoche y devolverla al final** | **Elegida.** Hora guardada + lo que duró, si el ciclo de día está prendido. Es lo único que garantiza un cielo negro. Se guarda en el mundo para devolverla aunque se cierre a la mitad. |
| Solo niebla | Descartada: de día el cielo de arriba puede seguir claro. |

**Destrucción.**

| Opción | Resultado |
|---|---|
| **Reusar las reglas del tornado** | **Elegida.** `classifyBlock`: nunca contenedores, bedrock, portales, etc. Escombros con `launchDebris`. Pero la criatura sí rompe piedra y metal en su camino: probabilidad alta pareja según qué tan cerca del centro. |

## Lo que decidí yo (el usuario puede corregir)

- Nombre «El Apagón»: lo aprobó.
- Frase: «La tormenta se fue... pero yo no.»: lo aprobó.
- Aspecto: columna de humo negro de unos 5 bloques, con dos ojos que brillan.
  - Normal: ojos blanco-azulados.
  - Enojada: ojos rojos, 30 % más grande, niebla roja muy oscura y chispas rojas.
  - En el susto le aparece una sonrisa dentada que brilla.
  - Es distinto de Munci a propósito: no es una bola ni tiene ojos con pupila.
- Velocidades en bloques/s (correr = 5.6):

  | | Normal | Enojada |
  |---|---|---|
  | Base | 4.9 | 6.3 |
  | Arranques | 8.5 | 10.5 |
  | Si está a más de 40 bloques | 9 | 12 |
  | Primeros 3 s | mitad | mitad |

- Para atraparte basta con estar a 1.8 bloques (normal) o 2.4 (enojada).
- Persigue al jugador más cercano del mundo normal que no sea espectador. Solo cambia de víctima si otro
  está 15 bloques más cerca.
- Los jugadores en creativo también son perseguidos (el usuario prueba en creativo), pero no mueren.
- El evento es uno para todo el mundo, con una sola criatura. El ambiente es por jugador: niebla,
  oscuridad, latidos, susurros, parpadeos y barra, solo en el mundo normal.
  - Quien entra o reaparece durante el Apagón recibe el ambiente.
  - Quien está en otra dimensión solo recibe el final: la hora, y se le quitan niebla y oscuridad.
- Los relámpagos secos son solo de vista y sonido: no queman ni rompen nada.
- La hora: medianoche (18000).
- Una tormenta nueva (menú, comando o natural) detiene el Apagón. Las naturales no empiezan durante uno.

## Lo que queda al constructor

- Colores exactos, tamaños y formas de partículas y texturas, y la forma de cada sonido: se ajustan a ojo
  con vistas previas y espectrogramas.
- Cuántas muestras de destrucción por tick según la calidad.
- Los ticks exactos de la línea de tiempo, según las duraciones finales de los sonidos.
