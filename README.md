# saltyboat.es

Web de Salty Boat (excursiones privadas en barco, Mallorca). Estática, en español (`/`) e inglés (`/en/`).

Se publica con GitHub Pages en https://www.saltyboat.es (el archivo `CNAME` fija el dominio).

## Cómo se cambia algo

- `plantilla.html`: el diseño (igual para los dos idiomas).
- `build.py`: los textos en español e inglés, las actividades, el WhatsApp, las fotos del barco y el punto de encuentro.

Después de cambiar algo, ejecutar `python build.py` (necesita Python con Pillow). Regenera:

- `index.html` y `en/index.html` (no editarlos a mano: se sobrescriben);
- `img/r/`: versiones ligeras de cada foto para móvil y ordenador;
- `sitemap.xml`, `robots.txt` y `404.html`.

## Dónde está cada dato (arriba de `build.py`)

- `WHATSAPP`: número al que van todos los botones de reservar.
- `TEMPORADA` y `MAX_PERSONAS`: lo que usa el calendario de reserva. Los precios y los horarios no se muestran (precio «a consultar»); los últimos que hubo están apuntados en un comentario de `build.py`.
- `ACTIVIDADES`: la foto de cada salida. Los textos y los días están en `ES` y `EN`.
- `DESTINOS`: las calas de la sección «Destinos», con su duración y sus fotos (con más de una foto salen flechas). Sus textos están en `destinos`, dentro de `ES` y `EN`.
- `BARCO`: fotos de la sección del barco. Para añadir una: guardar el `.jpg` en `img/` y añadir su línea.
- `LUGAR_LAT`, `LUGAR_LON` y `LUGAR_MAPS`: el punto del mapa de «Dónde encontrarnos» y el destino del botón «Cómo llegar».

## Pendiente

- Aviso legal y política de privacidad (hacen falta los datos del titular).
- Duración del sunset y días de mañana, tarde y sunset (ahora "según disponibilidad").
- Sustituir las fotos de Wikimedia Commons por fotos propias; entonces se quita el crédito del pie.
- Decidir si se borra `img/salty-boat.mp4` (no se usa en la web).
