# saltyboat.es

Landing de Salty Boat (excursiones en barco). Web estática en español (`/`) e inglés (`/en/`).

Se publica con GitHub Pages en https://www.saltyboat.es (el archivo `CNAME` fija el dominio).

## Cómo se cambia un texto

Los textos de los dos idiomas y el diseño están separados:

- `plantilla.html`: el diseño (igual para los dos idiomas).
- `build.py`: los textos en español e inglés.

Después de cambiar algo, ejecutar `python build.py`: regenera `index.html` y `en/index.html`.
No editar esos dos archivos a mano, porque se sobrescriben.

Pendiente: cambiar el correo de contacto (buscar `PENDIENTE` en `plantilla.html`).
