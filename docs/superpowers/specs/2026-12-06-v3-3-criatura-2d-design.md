# Desastres Naturales v3.3: la criatura en 2D y sonidos más parecidos (diseño)

Fecha: 2026-12-06 · Estado: aprobado por el usuario después de ver la vista previa ("Si me late hazlo").

## Intención

El usuario quería poner en el Apagón sus propios audios e imágenes de un personaje de otro juego. Le dije que
no puedo copiar el personaje, el arte ni los sonidos de otro juego. Aceptó la alternativa: "lo más parecido
al sonido y el monstruo sí 2d". Le mandé una vista previa de un monstruo original y la aprobó tal cual.

## Metas

1. **La criatura es una imagen plana (2D) que siempre te mira.** Gira solo de lado, alrededor del eje
   vertical, para quedar de frente a la cámara de cada jugador. Se ve como en la vista previa:
   - **Normal:** una sombra de humo negro de unos 5 bloques, alta y flaca, encorvada. Tiene brazos largos
     con cuatro garras por mano y una cola que se deshace en humo. Le salen hilos de humo de los hombros.
     Sus ojos son blancos y rasgados, con un halo azul pálido, y tiene un contorno azul tenue para que se
     vea en lo oscuro.
   - **Enojada:** la misma figura, 1.3 veces más grande. Tiene ojos rojos más inclinados, contorno rojo y
     una sonrisa de dientes que brilla tenue bajo los ojos.
   - **Susto:** se esconde el cuerpo y aparece pegada a la pantalla su cara de cerca: una cabeza negra
     alargada con grietas, ojos enormes y una sonrisa de dientes que brillan. Es del color de la criatura.
2. **Se mueve:**
   - el humo de las orillas "hierve" (4 cuadros a 8 por segundo);
   - flota y se balancea poquito;
   - los ojos parpadean cada 3.7 s, como antes;
   - tiembla un poco;
   - en el susto, la cara aparece de golpe.

   Siguen igual las partículas de humo, la estela, las chispas y los destellos de los ojos.
3. **Sonidos propios, más parecidos a las referencias del usuario en estilo.** No usan pedazos de sus
   audios, ni su melodía, voz o risa:
   - **corte:** un retumbo que crece hasta el clac del negro, un acorde tétrico con dos barridos que suben
     después del clac, y las chispas de los parpadeos;
   - **voz:** las mismas frases, más distorsionadas, como radio rota (banda angosta, ruido y crujidos);
   - **risa:** el mismo ritmo, pero cada «ja» resbala hacia abajo de tono;
   - **alarma:** la misma sirena, mucho más fuerte, áspera y llena (más armónicos, saturación y ruido);
   - **zumbido (normal):** bajito y constante, con un chillido agudo y fino encima del zumbido grave, más
     un siseo de respiración cada 4 s;
   - **rugido (enojada):** una pared de ruido saturada, muy fuerte y pareja, con garganta. Entra de golpe:
     sube en 0.04 s y la salida dura 0.5 s.
4. Versión 3.3.0 (manifiestos, package.json y README).

## No metas

- No cambia nada de la lógica del Apagón: cuándo pasa, la persecución, el daño, los finales y los tiempos
  de `INTRO`.
- El dron, el grito, el latido, los susurros, la estática, el desvanecer y la vuelta de la luz se quedan
  como están.
- La cara del susto no se inclina hacia arriba ni hacia abajo: el script ya limita la inclinación.

## Restricciones

- Dibujo y sonidos procedurales y originales: nada del personaje, el arte ni los audios del otro juego.
- Sincronía con `INTRO` (src/core/blackout.ts). En los sonidos no se mueve:
  - corte: FLICKERS 0/0.35/0.7 s y CLACK 1.3 s;
  - voz: VOICE_PART2 2.4 s;
  - risa: LAUGH_BEATS y sus «ja» fuertes;
  - alarma: 11 gritos de 0.55 s con su pico a los 0.42 s.
- El corte no puede durar más de 3.0 s: la voz entra a los 3 s.
- Bucles:
  - zumbido: 8.5 s cada 8 s (HUM_EVERY 160), con entrada y salida suaves de 0.5 s;
  - rugido: 6.5 s cada 6 s (ROAR_EVERY 120), con entrada de 0.04 s y salida de 0.5 s.
- Las medidas del modelo y las del script tienen que coincidir. `check_packs.py` lo revisa:
  - los ojos a 70/16 bloques (`EYES_HEIGHT`);
  - el centro de la cara del susto a 63/16 (`SCARE_FACE_HEIGHT`).

## Enfoques

- **Elegido: un plano en el modelo de la entidad que gira hacia la cámara.** La animación pone el hueso
  raíz en `rotation: [0, "q.rotation_to_camera(1) - q.body_y_rotation", 0]`. Se basa en dos cosas de la
  Bedrock Wiki:
  - `q.rotation_to_camera(1)` es el giro absoluto que mira a la cámara ("look at entity");
  - el giro de un hueso se suma al del cuerpo ("fake blocks" lo cancela con `-q.body_y_rotation`).

  Así se queda todo lo demás:
  - la entidad, su tamaño de enojada (`scale`) y su visibilidad hasta donde se ven las entidades;
  - las texturas por versión, los locators de los ojos y el susto del script.
- **Descartado: la figura como partícula pegada a la entidad.** Las partículas se dejan de ver lejos (ya lo
  vimos: a más de 46 bloques), no leen la propiedad `enojado` para crecer y el susto dependería de que la
  partícula se renueve sin parpadear.
- **Descartado: planos cruzados como ahora.** Se ve en 3D y de lado; no es lo que pidió.

## Cómo va

- **Atlas de 512×512.** Las tres texturas lo comparten:
  - cuadros del cuerpo: 4 de 128×256, en (128·k, 0);
  - cara del susto: 128×128, en (0, 256);
  - franja de ojos: 64×24, en (128, 256).
- **Texturas** (tools/tex_apagon.py):
  - `apagon_cuerpo` (mezcla alfa): el humo de los 4 cuadros y la cabeza negra del susto.
  - `apagon_brillo_normal` y `apagon_brillo_enojado` (aditivas):
    - el contorno de cada cuadro, y en la enojada su sonrisa tenue;
    - los ojos y la sonrisa del susto;
    - los ojos del cuerpo.
  - `apagon_cara` desaparece.
  - Las partículas `apagon_ojos` y `apagon_ojo` se quedan.
- **Escala.** Hay 40 px por bloque y el cuadro mide 3.2 × 6.4 bloques, con los pies abajo al centro.
  - Los ojos: a 4.375 bloques de altura, centrados a ±0.3 bloques.
  - La cara del susto: de 2.0 × 2.0 bloques, con su centro a 63/16 de alto sobre el eje.
- **Huesos** (tools/gen_entities.py). Todos son planos que miran al norte, como todo modelo de Bedrock.
  - `raiz`: gira hacia la cámara.
  - `figura` (hija de raiz): flota, se balancea y tiembla. Sus hijos van cada vez un poco más adelante:
    - `cuerpo`;
    - `halo` (0.3 unidades adelante);
    - `ojos` (0.4 adelante, con su pivote en los ojos para parpadear, y los locators `ojo_izq`/`ojo_der`
      2 unidades adelante).
  - `cara` y `cara_brillo` (hijas de raiz, sin flotar): llevan los locators `susto_ojo_izq`/`susto_ojo_der`.
- **Render controllers:**
  - `apagon_cuerpo` (alfa): cuerpo; cambia de cuadro con `uv_anim`;
  - `apagon_halo` (aditivo, sin luz): halo; cambia de cuadro igual, con la textura según `enojado`;
  - `apagon_cara` (alfa): la cara del susto;
  - `apagon_brillo` (aditivo, sin luz): los ojos (fuera del susto) y el brillo de la cara (en el susto).

  En el susto, cuerpo, halo y ojos se esconden.
- **Animaciones:**
  - `mirar` (nueva): el giro de raiz;
  - `flotar` y `retorcer`: en `figura`;
  - `temblor`: un temblor chico de `figura`;
  - `parpadeo`: en `ojos`, igual que antes (3.7 s);
  - `susto`: la cara aparece de 0.6 a 1.15 y se queda en 1.05.

  En el estado `susto` del controlador, los destellos de los ojos salen de los locators de la cara.
- **Script** (src/mc):
  - `EYES_FORWARD` = 2/16: los destellos van un poquito enfrente del plano, del lado de quien mira.
  - `SCARE_FACE_FORWARD` = 0: la cara está en el eje.
  - `EYES_HALF_WIDTH` = 0.6, para que los ojos lejanos midan lo mismo que los del dibujo.
  - `EYES_HEIGHT` y `SCARE_FACE_HEIGHT` no cambian.
- **Sonidos:** se cambian `power_cut`, `voice`, `laugh`, `alarm`, `hum` y `roar` en tools/snd_apagon.py.

## Riesgos

- Aquí no hay cliente de Minecraft: la prueba en el servidor no dibuja nada. Lo de las dos reglas de la
  Bedrock Wiki puede tener mal un signo. Si pasa, la imagen giraría al revés al darle la vuelta. Se arregla
  con un cambio de signo y se lo pido al usuario como prueba al entregar.
- Si `entity_alphablend` no tapa la cara de atrás, no importa: el plano solo tiene cara al norte.

## Verificación

- `npm test` y `npm run check` (incluye las medidas modelo/script).
- La prueba del servidor (`tools/bds_test.py`) sin errores nuevos.
- Una hoja PNG con las texturas finales, para comparar con la vista previa.
- Un MP3 con los sonidos nuevos para el usuario.

## Lo que queda a quien lo construya

- Los parámetros exactos del ruido y de los sonidos, siempre que se respeten los tiempos de arriba y el
  dibujo aprobado.
