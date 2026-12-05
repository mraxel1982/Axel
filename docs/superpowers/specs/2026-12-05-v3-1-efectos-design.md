# Desastres Naturales v3.1: efectos visuales (diseño)

Fecha: 2026-12-05 · Estado: el usuario dejó la elección a mí ("Agrégale más efectos visuales para que se
vean más pros por favor los que tú pienses que es increíble"). Le avisé la lista antes de empezar y le
dije que la puede cambiar.

## Intención

La v3 le encantó ("estuvo de locos"). La v3.0.2 arregló los tornados encimados, la cámara de cine
flotando y la vibración. Ahora quiere más efectos que se vean "pro". Juega en un celular potente y
dice que "el rendimiento no es problema".

## Metas

1. **Destellos de transformador.** Ráfagas azul-verde en la base de los tornados, como cuando revientan
   transformadores en un tornado de verdad. Cada tornado en el suelo da una ráfaga de 1 a 3 destellos
   cada 5 a 12 s. Si arranca un bloque de construcción (madera, metal, vidrio o lana), la siguiente
   ráfaga se adelanta. Cada destello tiene:
   - un resplandor grande que parpadea;
   - una luz sobre el suelo;
   - chispas;
   - un chasquido eléctrico con zumbido y golpe, procedural.

   Se ven hasta 160 bloques.
2. **Polvo que corre hacia el tornado.** Una capa nueva de polvo pegada al tornado. Entra en espiral
   desde 22-34 bloques, gira cada vez más rápido y llega a la base. Solo sale con detalle Normal o
   más.
3. **Neblina de polvo cerca de un tornado.** Tres densidades según qué tan cerca está el tornado
   (menos de 52, 37 y 22 bloques). Para cada nivel de oscuridad de la tormenta hay una versión
   café, así que la neblina nunca aclara la vista. Bajo tierra no hay.
4. **Estelas de polvo** detrás de los escombros que salen volando: un emisor pegado a la entidad.
5. **Pared de lluvia.** Mientras llegan las nubes, cortinas oscuras de lluvia bajo el frente, del lado
   de donde viene la tormenta: se ve venir antes de que llueva. Mientras se aleja, lo mismo del otro
   lado. Las cortinas lejanas que ya había se quedan como están.
6. **Arcoíris y rayos de sol** cuando la tormenta se va: en la segunda mitad de "Se aleja", solo de
   día y a cielo abierto.
   - El arcoíris sale del lado contrario al sol: al oeste en la mañana y al este en la tarde.
     Entre más alto está el sol, más bajo sale.
   - Los rayos de sol son haces que bajan de las nubes del lado del sol.

## Restricciones

- Nada de `camera.fade` para los destellos: pinta toda la pantalla (fue la falla de la v3.0.0).
- Las partículas lejanas usan el truco de siempre: el emisor queda a 46 bloques o menos del jugador
  y el efecto se recorre con ox/oy/oz.
- Texturas y sonidos generados por código, sin copiar nada.
- El tornado no puede verse peor ni más lento en calidad Baja: las capas nuevas pegadas al tornado
  solo salen con detalle Normal o más.
- La versión sube a 3.1.0 para que Minecraft reemplace el paquete.

## Enfoques

- **Elegido:** lógica pura en `src/core/visuals.ts` (cuándo y dónde), con pruebas, y lo de Minecraft en
  `src/mc` (sky.ts para el cielo, tornado.ts para los destellos, fog.ts para la neblina). Es el mismo
  patrón que el resto del mod.
- **Descartado: luz de verdad con bloques de luz temporales** para los destellos. Si se recargan los
  scripts a la mitad, el bloque de luz se queda puesto en el mundo.
- **Descartado: niebla de polvo única.** En la tormenta más oscura aclararía la vista. Por eso hay una
  versión por nivel de oscuridad.

## Lo que queda al constructor

Colores exactos, tamaños de las partículas y la forma del sonido se ajustan a ojo con las vistas
previas.
