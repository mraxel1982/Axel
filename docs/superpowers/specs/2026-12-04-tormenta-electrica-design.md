# Desastres Naturales: Tormenta Eléctrica (diseño)

Fecha: 2026-12-04 · Estado: aprobado por el usuario ("como tú pienses que es mejor, ya puedes empezar")

## Intención

El usuario quiere un add-on para Minecraft Bedrock (.mcaddon) de desastres naturales. Empezamos solo
con la **tormenta eléctrica**. Pidió que se vea "lo más realista posible, con muchas animaciones,
texturas chidas, cosas 3D, muy profesional", y me dejó decidir los detalles. Va a probarlo en su juego
y reportar fallas para corregirlas por versiones.

## Metas

- Una tormenta que se sienta como desastre, no como la lluvia normal de Minecraft.
- Bloque **Núcleo de Tormenta**, solo en creativo (sin receta): ponerlo arranca la tormenta, tocarlo abre un menú.
- En survival la tormenta llega **sola**, al azar, con aviso previo.
- Que funcione sin activar experimentos.

## No-metas (por ahora)

- Otros desastres (tornados, terremotos, etc.): vendrán después, por eso el namespace es `desastres:`.
- Shaders o cambiar la textura del cielo: un add-on no puede.
- Soporte de consolas (allí no se instala un .mcaddon directo).

## Anti-metas (sería un fracaso aunque "funcione")

- Que se vea igual que la tormenta normal.
- Que tumbe el rendimiento en celular.
- Que destruya bases sin aviso ni forma de protegerse.
- Que el script truene y deje la tormenta "atorada" (niebla permanente, clima trabado).

## Cómo se vive la tormenta

1. **Aviso (~30 s):** neblina oscura que va subiendo por pasos, lluvia, truenos lejanos con retraso
   real (luz primero, sonido después), relámpagos en el horizonte. Título "⚠ Tormenta eléctrica".
2. **Tormenta (2–4 min según fuerza):** clima de tormenta, lluvia extra densa con viento (partículas que
   chocan con techos), ráfagas de hojas/polvo, rayos alrededor de cada jugador del Overworld.
   - Los rayos buscan lo más alto (se prueban varias columnas y gana la más alta).
   - Jugadores a cielo abierto pueden ser blanco directo (con enfriamiento por jugador). Bajo techo, a salvo.
   - Pararrayos (todas las variantes de cobre) cercanos desvían el rayo.
   - Rayo cercano: destello blanco (fade de cámara), temblor de cámara, trueno fuerte con chasquido.
   - Impacto: rayo vanilla (fuego, daño, creepers cargados) + rayo procedural en 3D con ramas hecho de
     partículas brillantes (cada rayo es distinto), chispas, humo, brasas, onda expansiva.
   - Terreno (desactivable): pasto quemado, arena → vidrio, agua electrificada (daña a quien nade cerca).
   - Relámpagos entre nubes (rayos de partículas horizontales en el cielo) con trueno retrasado.
   - Centella rara: bola de plasma que flota, chispea, persigue un poco y explota en chispas.
3. **Disipación (~30 s):** menos rayos, se quita la neblina por pasos, clima despejado. "La tormenta ha pasado".

Fuerzas: **Débil**, **Fuerte**, **Extrema** (frecuencia de rayos, duración, probabilidad de centellas).

## Bloque Núcleo de Tormenta (creativo)

- Modelo 3D: base de piedra oscura con detalles de cobre, bobina, cristal que brilla (textura animada).
- **Al ponerlo:** se carga ~3 s (chispas en aumento + zumbido), le cae un rayo enorme, arranca tormenta Fuerte.
- **Al tocarlo:** menú (iniciar Débil/Fuerte/Extrema, detener, ajustes).
- Mientras hay tormenta atrae rayos cada cierto tiempo (espectáculo para probar).
- Ajustes guardados en el mundo: tormentas naturales sí/no, frecuencia (rara/normal/frecuente),
  daño al terreno sí/no, rayos a jugadores sí/no, calidad de efectos (baja/normal/alta).

## Survival

- Programador natural basado en el tiempo absoluto del mundo: cada tormenta programa la siguiente
  dentro de un rango de días de juego según la frecuencia. Fuerza al azar (más probable Débil).
- Siempre con fase de aviso.

## Enfoque técnico (elegido)

Opciones consideradas:
1. **Solo comandos/efectos vanilla:** fácil, pero se ve como la lluvia normal. Descartado (va contra el porqué).
2. **Shaders / cielo personalizado:** imposible en add-ons. Descartado.
3. **Script API + paquete de recursos propio (elegido):** lógica en scripts; visuales con partículas
   propias, modelo 3D, texturas generadas, niebla, sonidos procedurales, cámara (fade/temblor).

Decisiones:
- Script API estable `@minecraft/server` 2.0.0 + `@minecraft/server-ui` 2.0.0 → funciona desde 1.21.90
  (junio 2025) hasta la actual 1.26.66. Sin experimentos.
- Componentes personalizados V2 para el bloque (`onPlayerInteract`, `onTick`), y
  `world.afterEvents.playerPlaceBlock` para saber quién lo puso.
- Rayos 3D como polilíneas de partículas aditivas (`particles_add`) orientadas por dirección: barato,
  brillante de noche, y procedural.
- La centella es un objeto del script (no entidad) que dibuja partículas cada tick: menos archivos y nada
  que se quede guardado en el mundo si se cierra.
- Niebla por pasos (`/fog push/remove`) con 3 niveles.
- Estado de la tormenta guardado en propiedades dinámicas del mundo para reanudar o limpiar al recargar.
- Todo lo que corre por tick va dentro de try/catch para que un error no detenga el sistema.
- Código en TypeScript (tipado contra las definiciones oficiales), lógica pura separada y con pruebas.
- Texturas y sonidos generados con scripts (Python) dentro del repo, reproducibles.

## Verificación

- Pruebas unitarias de la lógica pura (fases, intensidades, objetivo de rayos, programador natural).
- `tsc` estricto contra los tipos oficiales.
- Revisión de consistencia de los paquetes (JSON válido, texturas/geometrías/sonidos referenciados existen).
- Servidor oficial Bedrock 1.26.66 (Linux) cargando el BP: sin errores de contenido ni de script; probar
  tormenta, rayos e impactos con comandos de depuración (`/scriptevent desastres:debug ...`).
- Lo visual (partículas, modelo, niebla, sonidos) solo se puede confirmar en el juego del usuario.

## Lo que queda al constructor

Valores finos (tiempos, cantidades de partículas, colores) a criterio, ajustables tras la retroalimentación.
