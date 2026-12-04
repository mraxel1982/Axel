# Desastres Naturales: Tormenta Eléctrica (Minecraft Bedrock)

Add-on para Minecraft Bedrock que agrega una **tormenta eléctrica realista**: rayos en 3D con ramas
que parpadean, lluvia densa inclinada por el viento, neblina oscura, truenos que llegan con retraso
según la distancia, destellos y temblor de cámara, centellas (bolas de plasma) y un bloque 3D para
controlarla: el **Núcleo de Tormenta**.

Primera versión (v1.0.0). Es el primer desastre de la serie; los demás vendrán después.

## Instalar

1. Abre el archivo `Desastres Naturales - Tormenta Electrica v1.0.0.mcaddon` (en celular: "Abrir con Minecraft").
   Se importan dos paquetes: **Comportamiento** y **Recursos**.
2. En tu mundo: *Editar mundo → Paquetes de comportamiento* → activa
   **Desastres Naturales - Tormenta Eléctrica (Comportamiento)**. El de recursos se activa solo.
3. No necesita experimentos. Funciona desde Minecraft **1.21.90** en adelante (probado con 1.26.66).

Para actualizar a una versión nueva, abre el `.mcaddon` nuevo: Minecraft reemplaza la versión anterior.

## Cómo se usa

### En creativo: el Núcleo de Tormenta

- Búscalo en el inventario creativo (pestaña de objetos) como **Núcleo de Tormenta**. No tiene receta.
- **Al colocarlo:** se carga unos 3 segundos (chispas que se juntan y un zumbido que sube), le cae un
  rayo gigante y empieza una **tormenta Fuerte**.
- **Al tocarlo** (clic derecho / mantener presionado) se abre su menú:
  - Tormenta **Débil**, **Fuerte** o **Extrema** (si ya hay tormenta, cambia de fuerza).
  - **Detener tormenta**.
  - **Ajustes** (abajo).
- Mientras hay tormenta, el núcleo atrae rayos cada cierto tiempo.
- El menú solo se abre en modo creativo.

### En survival: tormentas naturales

Las tormentas llegan solas cada cierto número de días de juego (según la frecuencia elegida), con fuerza
al azar (la Débil es la más común) y **siempre con aviso**.

### Cómo es una tormenta

1. **Aviso (~30 s):** el cielo se nubla, empieza a llover, relámpagos lejanos y el título
   "Tormenta eléctrica". Tiempo para buscar refugio.
2. **Tormenta (2 a 4 min según la fuerza):** lluvia fuerte con viento, hojas y polvo volando, neblina,
   rayos alrededor de cada jugador, relámpagos entre las nubes y, a veces, una **centella** que flota,
   te sigue y explota si te toca.
3. **Se aleja (~30 s):** cada vez menos rayos, la neblina se va y el cielo se despeja.

Abajo de la pantalla se ve la fuerza, la fase y el tiempo que falta.

### Cómo protegerse

- **Bajo techo estás a salvo** de los rayos directos. A cielo abierto (en survival) un rayo te puede caer encima.
- Los rayos buscan **lo más alto**: árboles, torres, cerros.
- Un **pararrayos** (cualquier variante de cobre) desvía los rayos que caen a menos de 16 bloques.
- El fuego de los rayos solo prende en la naturaleza (pasto, hojas, tierra...). **Tus construcciones no se queman.**
- El **agua** se electrifica cuando le cae un rayo: no nades cerca.
- Bajo tierra no hay neblina ni lluvia; los truenos se oyen apagados.

## Ajustes (menú del núcleo → Ajustes)

| Ajuste | Qué hace | Por defecto |
|---|---|---|
| Tormentas naturales | Si llegan solas en survival | Sí |
| Frecuencia | Rara (cada 5-9 días), Normal (2.5-5), Frecuente (1-2.5) | Normal |
| Daño al terreno | Fuego en la naturaleza, pasto quemado, arena que se vuelve vidrio | Sí |
| Rayos directos a jugadores | Si un rayo le puede caer a un jugador a cielo abierto | Sí |
| Calidad de los efectos | Baja (para celular), Normal, Alta | Normal |

Los ajustes se guardan en el mundo.

## Comandos de prueba

Necesitan trucos activados (o permisos de operador):

```
/scriptevent desastres:tormenta debil
/scriptevent desastres:tormenta fuerte
/scriptevent desastres:tormenta extrema
/scriptevent desastres:tormenta saltar     (se salta el aviso)
/scriptevent desastres:tormenta detener
/scriptevent desastres:tormenta estado
/scriptevent desastres:rayo                (frente a ti; o con coordenadas: x y z)
/scriptevent desastres:centella
/scriptevent desastres:natural ahora       (la tormenta natural llega en menos de 10 s)
```

## Problemas comunes

- **No aparece el bloque o no pasa nada al colocarlo:** revisa que el paquete de **comportamiento** esté
  activado en el mundo (no basta con el de recursos).
- **Se ve "lagueado" en el celular:** pon *Calidad de los efectos* en **Baja**.
- **Se quedó la neblina** (no debería): `/fog @s remove desastres_tormenta`.
- **Para reportar una falla:** activa *Ajustes → Creador → Registro de contenido (Content Log)*; los
  mensajes del add-on empiezan con `[Desastres]`. Una captura de esos mensajes ayuda mucho.

## Para desarrolladores

Código en TypeScript (`src/`), lógica pura en `src/core` (con pruebas) y la parte de Minecraft en `src/mc`.
Texturas, sonidos, modelo y partículas se generan con los scripts de `tools/`.

```
npm install
npm test                 # pruebas de la lógica (node --test)
npm run check            # tipos + revisión de los paquetes
npm run package          # dist/*.mcaddon
python3 tools/bds_test.py /ruta/a/bedrock-server   # prueba en el servidor oficial
```

Regenerar recursos: `python3 tools/gen_textures.py`, `gen_sounds.py`, `gen_models.py`, `gen_particles.py`
(necesitan Pillow, numpy y ffmpeg). Antes de publicar una versión nueva, sube `version` en `package.json`.
