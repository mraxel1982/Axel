# Desastres Naturales v2: Supercelda con tornados (diseño)

Fecha: 2026-12-04 · Estado: decisiones delegadas por el usuario ("has lo que pienses que más dramático
cinematográfico... los sonidos hazlos tú... agrega muchas animaciones para que se vea muy chido").

## Intención

La v1 (tormenta eléctrica) "quedó bien", pero el usuario quiere **mucho más realismo, drama y animación**.
Mandó referencias: un GIF y fotos de supercelda, una captura de Minecraft con nubes 3D enormes y dos
tornados con escombros, un paquete de sonidos (ImmersiveWeather) y mods de cámara (CineCam, Cinematic
Studio). Va a grabar videos con el add-on, en un celular Android.

La tormenta ahora es una **secuencia cinematográfica**:

1. **Nubes**: llegan nubes grises poco a poco desde el horizonte (de donde viene el viento); luego más y
   más oscuras, hasta tapar el cielo.
2. **Llovizna**: empieza a chispear, sube el viento y las hojas de los árboles vuelan mucho.
3. **Tormenta**: lluvia muy fuerte, nubes negras, **granizo**, truenos y rayos fuertes.
4. **Tornados**: en el punto más extremo bajan **varios remolinos** de las nubes al suelo en unos
   2 segundos, golpean el suelo y levantan escombros.
5. **Se aleja**: la tormenta se va y el cielo se despeja (agregado mío, aceptado).

## Metas

- Que se vea y se oiga como una supercelda de verdad, con animaciones por todos lados.
- Débil: nubes, llovizna, lluvia, pocos rayos. Fuerte: + granizo y 1-2 tornados. Extrema: todo al máximo
  y 3-5 tornados.
- Tornados que **destruyen todo** (menos bloques muy duros como obsidiana), con un ajuste para bajarlo.
- Sonidos hechos por mí (procedurales). No copiar los de ImmersiveWeather ni de nadie.
- Tomas de cine en creativo y opción para ocultar la barra de abajo (para grabar).
- Sigue sin experimentos, desde 1.21.90, y debe correr en celular.

## No-metas

- Mover los árboles de verdad o cambiar las nubes vanilla (un add-on no puede): se simula con partículas.
- Shaders, texturas de cielo, mods de cámara de terceros.
- Otros desastres (vendrán después).

## Anti-metas

- Que trabe el celular (el mundo de un jugador corre el servidor en el mismo teléfono).
- Que el jugador se quede con la cámara atorada, el HUD oculto o sin poder moverse.
- Que la tormenta se quede "pegada" (niebla, clima o tornados que no se van).
- Que los tornados borren cofres y su contenido, o que llenen el mundo de objetos tirados.
- Que en creativo los tornados avienten al jugador mientras graba.

## Enfoques considerados

1. **Partículas + entidades animadas (elegido).** Cielo de nubes con partículas por jugador; tornado como
   entidad con modelo de anillos de planos semitransparentes, animaciones y emisores pegados; escombros
   como proyectiles reales. Funciona sin experimentos; es lo más vistoso que permite Bedrock.
2. Solo partículas (también el tornado). Más simple, pero un embudo de partículas se ve "ralo", no puede
   girar como sólido ni bajar con forma, y pesa más en celular por la cantidad necesaria.
3. Bloques/estructuras falsas para nubes y embudo. Feo, lento y rompe el mundo. Descartado.

## Qué se construye

### Fases (por fuerza)

| Fase | Duración | Clima vanilla | Notas |
|---|---|---|---|
| nubes | 1800 ticks (1.5 min) | despejado | el frente de nubes avanza desde contra el viento |
| llovizna | 1200 (1 min) | despejado → lluvia a la mitad | gotas finas, viento y hojas |
| tormenta | 2400 / 3600 / 4800 | tormenta eléctrica | rayos, granizo y tornados |
| se aleja | 1200 (1 min) | lluvia → despejado al 60 % | el cielo se limpia desde contra el viento |

`PhaseInfo` trae, además de fase y avances: `strength` (actividad), `darkness`, `cover` (avance del
frente), `rain` y `wind`, todos 0..1, con curvas suaves (rampa del 15 % al iniciar la tormenta).
Rayos: ninguno en nubes (solo relámpagos lejanos en la segunda mitad), raros y lejanos (≥30 bloques)
en llovizna, completos en tormenta y cada vez menos al alejarse. Niebla en 6 niveles según la oscuridad,
y una niebla verdosa durante los avisos de tornado.

Plan de eventos (se sortea al iniciar y se guarda con la tormenta, en avance de la fase tormenta):

- Fuerte: granizo en 0.25-0.40 (30-45 s); una oleada de tornados en 0.45-0.75 con 1-2.
- Extrema: granizo en 0.18-0.32 y 0.55-0.70 (30-50 s); oleadas en 0.35-0.60 (2-3) y 0.62-0.85 (1-2).
- Débil: sin granizo ni tornados.

### Cielo (por jugador, `Player.spawnParticle`)

- Racimos de "bolas" de nube grandes (mitad de tamaño 7-14 bloques) y láminas planas de base
  (`emitter_transform_xz`), a ~46-60 bloques sobre el suelo del jugador, dentro de 46 bloques en
  horizontal (los emisores deben caer en chunks que se simulan).
- Viven 30-60 s y derivan con el viento; el color se fija al nacer según la oscuridad, así el cielo
  se oscurece poco a poco. Durante "nubes" solo aparecen donde ya llegó el frente; al alejarse, solo
  donde todavía no pasó el borde trasero.
- Cortinas de lluvia a lo lejos (planos `lookat_y`), y brillos aditivos en las nubes con cada relámpago.
- Al unirse o reanudar, el cielo se llena 5 veces más rápido unos segundos.

### Lluvia, viento, hojas y granizo

- Llovizna (gotas finas) y lluvia fuerte con salpicaduras al chocar (evento de colisión).
- Hojas: se revisan columnas cercanas; si arriba hay hojas, salen hojas volando con el color de ese árbol
  (roble, abedul, abeto, jungla, acacia, roble oscuro, mangle, cerezo, azalea, roble pálido) y briznas de
  pasto. Sonido de follaje cerca de árboles.
- Granizo: piedras que rebotan y se rompen en trocitos; sonido distinto en suelo y en techo; en survival,
  medio corazón de daño de vez en cuando a quien esté a cielo abierto (ajuste "El granizo lastima").
- Sonidos en bucle (lluvia afuera/en techo, llovizna, aullido del viento, granizo) que se repiten cada
  pocos segundos con fundido.

### Rayos

- **Líder escalonado**: el rayo baja dibujándose por partes (5 ticks, tenue y delgado) y luego cae la
  descarga brillante con parpadeo (lo de la v1).
- Truenos nuevos más largos: cercano (chasquido + retumbo de 7-9 s) y lejano (9-12 s), varias variantes.
- En Extrema, a veces 2-3 rayos casi al mismo tiempo.

### Tornado (`desastres:tornado`)

- Entidad sin física ni colisión, inmortal, no se puede golpear. Propiedades sincronizadas:
  `desastres:fase` (int 0 bajando / 1 activo / 2 subiendo), `desastres:escala` (0.5-2.0),
  `desastres:semilla` (0-999), `desastres:detalle` (0 bajo / 1 alto, según la calidad).
- Modelo generado: embudo de ~52 bloques de alto hecho de anillos de planos de grosor cero (se ven por
  los dos lados), radio de ~3.5 abajo a ~12 arriba, en una cadena de huesos que se balancea como cuerda;
  cada anillo gira a su velocidad (rápido abajo, lento arriba) con un anillo interior a contracorriente.
  Arriba, una "nube pared" (disco de planos horizontales) que gira lento. Versión de bajo detalle para
  calidad baja. Materiales vanilla (`entity_alphablend`); textura del embudo que se desplaza (`uv_anim`).
- Animaciones: `bajar` (el embudo crece hacia el suelo en 2 s, acelerando), `subir` (2.5 s), giro,
  balanceo, nube pared; controlador por la propiedad de fase. Emisores pegados: anillo de polvo en la
  base, escombros girando en espiral, hilos que suben.
- Servidor: lo mueve cada tick (rumbo que serpentea hacia puntos alrededor de un jugador "ancla", sin
  alejarse más de 56 bloques), lo pega al suelo ignorando hojas y troncos, suaviza la altura.
- Fuerzas: atrae, hace girar y levanta mobs (`applyImpulse`) y jugadores en survival/aventura
  (`applyKnockback`); en el núcleo hace daño. Los jugadores en creativo no se mueven.
- Destrucción por muestreo del cilindro del núcleo cada tick. Resistencias: hojas/plantas 1.0, vidrio
  0.9, lana 0.8, troncos y madera 0.55, arena 0.3, tierra 0.25, piedra 0.12, metal 0.06, otros 0.35.
  Nunca toca: aire, líquidos, contenedores (cualquier bloque con inventario y una lista por nombre),
  puertas, camas, bedrock, barrera, bloques de comandos/estructuras, portales, obsidiana (y llorona),
  deepslate reforzado, generadores, faro, conducto, el Núcleo, bloques de luz/borde/permitir/negar.
  El pasto que no se arranca puede quedar como tierra (rastro). Ajuste `destruccionTornado`:
  todo / naturaleza (hojas, plantas, troncos, tierra, arena, nieve) / nada.
- Escombros (`desastres:escombro`): proyectiles con textura según el tipo de bloque, girando; dañan al
  chocar con entidades; al caer, 40 % de los bloques simples se vuelven a colocar (campo de escombros) y
  el resto se rompe en partículas. Máximo 20/40/60 según calidad, viven 10 s (temporizador del BP como
  respaldo), los huérfanos se borran al cargar.
- Oleada: "calma tensa" de 6 s (niebla verdosa, sirena, título "¡TORNADO!", aullido de viento) y luego
  bajan los tornados uno tras otro (1-3 s entre cada uno), repartidos alrededor del ancla. Al tocar el
  suelo: estruendo, anillo de polvo, estallido de escombros y temblor de cámara según la distancia.
- Vida: 2 s bajando + 30-55 s activo + 2.5 s subiendo. Rugido por jugador cada 5 s con volumen por
  distancia. Si se recarga el mundo, los tornados se pierden (se borran) y la tormenta sigue.

### Cine (solo creativo, ajuste `tomasDeCine`)

- Al poner el Núcleo: la cámara sale de los ojos, gira alrededor del bloque durante la carga, aguanta el
  rayo gigante y regresa (≈5.5 s).
- Al bajar el primer tornado de cada oleada: toma abierta a ~30 bloques, mirando el embudo mientras baja,
  temblor al tocar suelo, regreso suave (≈6.5 s).
- Cámara libre con suavizado, sin control de cámara/movimiento y sin HUD durante la toma; siempre se
  restaura (también al entrar al mundo si quedó marcada).
- Aura del Núcleo (`desastres:aura`): anillos brillantes que giran durante los 3 s de carga.

### Menú, HUD y comandos

- Menú del Núcleo: + "Adelantar fase". Ajustes nuevos: destrucción de tornados, el granizo lastima, tomas
  de cine, mostrar la barra de abajo.
- Barra: fuerza, fase (Nubes / Llovizna / Tormenta / Se aleja), "¡Tornado!" o "Granizo" cuando toca, tiempo.
- Comandos: `desastres:tormenta adelantar`, `desastres:tornado [x y z]`, `desastres:granizo`, más los de la v1.

### Estado guardado

`StormState` v2: `{v: 2, intensity, elapsed, source, plan, wavesFired}`. Un estado v1 se migra (aviso →
nubes en su punto equivalente, tormenta → tormenta, disipación → se aleja) con plan nuevo.

## Lo que queda al constructor

Colores exactos, tamaños de partículas, curvas de volumen y la forma fina de las texturas; tasas de
muestreo dentro del presupuesto de rendimiento (calidad baja ≈ 40 % de normal, alta ≈ 160 %).

## Riesgos y cómo se cubren

- No puedo ver el cliente: verifico con pruebas de lógica, revisor estático de paquetes ampliado (entidades,
  geometría, animaciones, controladores, Molang básico), vista previa por software del modelo del tornado
  y prueba en el servidor oficial (BDS) con jugadores simulados.
- Partículas fuera de chunks simulados: emisores siempre a ≤46 bloques del jugador, con try/catch.
- Rendimiento en celular: topes por calidad, muestreos espaciados, modelo de bajo detalle.
