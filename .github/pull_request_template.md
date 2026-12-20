## Qué añade este pull request

<!-- Resume en una o dos líneas tu microservicio y lo que has personalizado. -->

## Alumno

- **Nombre:** 
- **Slug (carpeta `servicios/<slug>/`):** 
- **Cuenta de GitHub (autor de este PR):** 

## Checklist

- [ ] He creado la rama `servicio/<slug>` desde `main` actualizado y este PR va de mi fork a `main` del repositorio del instructor.
- [ ] Solo modifico ficheros dentro de `servicios/<slug>/` (no toco `central/`, `compose.yaml`, `alumnos.json`, `scripts/`, `plantillas/` ni `.github/`).
- [ ] He personalizado `MENSAJE` y `EXTRA` en `app.py` y no queda el texto de la plantilla.
- [ ] `servicio.json` tiene mi `alumno`, `nombre`, `github` (sin `@`), `servicio` = `api-<slug>` y `puerto` 8000.
- [ ] He añadido al menos una prueba propia y `python -m pytest servicios/<slug>/tests -q` pasa en local.
- [ ] He probado la app o el contenedor: `/health` y `/saludo` responden y cumplen el contrato.
- [ ] He leído `docs/CONTRATO.md` y respeto el contrato.
- [ ] No incluyo secretos, datos personales ni ficheros generados (`.venv`, `__pycache__`, `compose.generado.yaml`).

## Evidencias

<!-- Pega la salida resumida de pytest y de curl /saludo -->

```text
$ python -m pytest servicios/<slug>/tests -q
...
$ curl -s http://127.0.0.1:8000/saludo
...
```
