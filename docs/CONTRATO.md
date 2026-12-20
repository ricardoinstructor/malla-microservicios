# Contrato de los microservicios del aula

Este documento define qué debe aportar cada alumno en su pull request para que
su microservicio sea válido, pase la validación automática y aparezca conectado
en la central.

## 1. Alcance del pull request

- El PR debe añadir **solo** ficheros dentro de `servicios/<slug>/`.
- `<slug>` es el identificador asignado al alumno (minúsculas, sin tildes; ver
  tabla del `README.md`). Ejemplos: `elisabeth`, `gines`, `rene`, `javi`.
- La carpeta `servicios/<slug>/` **no puede existir** en la rama `main`: cada PR
  crea la suya. No se admite modificar `servicios/ejemplo/` ni la carpeta de un
  compañero.
- No se pueden tocar `central/`, `compose.yaml`, `makefile`, `alumnos.json`,
  `plantillas/`, `scripts/`, `.github/` ni la raíz. El workflow de validación
  rechaza el PR si el diff sale de `servicios/<slug>/`.

## 2. Estructura mínima de la carpeta

```
servicios/<slug>/
├── app.py                  # aplicación Flask con /health y /saludo
├── servicio.json           # metadatos del alumno y del servicio
├── requirements.txt        # dependencias pip (la plantilla usa Flask==3.1.0)
├── Dockerfile              # imagen que escucha en el puerto 8000
├── README.md               # descripción breve (recomendado)
└── tests/
    └── test_servicio.py    # al menos una prueba test_*.py que pase con pytest
```

El script `scripts/crear_servicio.py <slug> --github <usuario>` copia la
plantilla `plantillas/microservicio/` y rellena todos estos ficheros. A partir de
ahí, el alumno personaliza la respuesta, añade su propia prueba y actualiza su
README.

## 3. Metadatos: `servicio.json`

Debe ser un objeto JSON con estos campos:

| Campo | Tipo | Regla |
|---|---|---|
| `alumno` | texto | Debe ser exactamente el `<slug>` de la carpeta |
| `nombre` | texto | Nombre visible del alumno (puede llevar tildes) |
| `github` | texto | Login real de GitHub del alumno **sin `@`**; debe coincidir con el autor del PR |
| `servicio` | texto | Debe ser exactamente `api-<slug>` |
| `version` | texto | Versión del microservicio; la plantilla usa `1.0` |
| `puerto` | entero | Debe ser `8000` |

Ejemplo para Elisabeth:

```json
{
  "alumno": "elisabeth",
  "nombre": "Elisabeth",
  "github": "eli-dev",
  "servicio": "api-elisabeth",
  "version": "1.0",
  "puerto": 8000
}
```

El login `eli-dev` es orientativo: cada alumno pone el suyo real. El autor del
pull request debe ser esa misma cuenta de GitHub. El campo `nombre` de
`servicio.json` y el que devuelve `/saludo` deben coincidir.

## 4. Endpoints HTTP

La aplicación debe escuchar en `0.0.0.0`, puerto `8000`, y responder JSON UTF-8
en:

### `GET /health`

Código `200` con:

```json
{
  "status": "ok",
  "alumno": "<slug>",
  "servicio": "api-<slug>"
}
```

### `GET /saludo`

Código `200` con un objeto JSON que incluya obligatoriamente estos campos de
texto no vacío:

| Campo | Regla |
|---|---|
| `alumno` | Igual a `<slug>` |
| `nombre` | Igual al `nombre` de `servicio.json` |
| `servicio` | Igual a `api-<slug>` (y al `servicio` de `servicio.json`) |
| `mensaje` | Saludo **personalizado y distinto del texto de la plantilla** |
| `version` | Igual a la `version` de `servicio.json` |

La plantilla responde además `ciudad`, `lenguaje_favorito` y cualquier otra
clave que el alumno añada en el diccionario `EXTRA` de `app.py`. Esos campos
extra se muestran como etiquetas en la tarjeta de la central y son la parte
personal del ejercicio.

Ejemplo de respuesta válida para Elisabeth:

```json
{
  "alumno": "elisabeth",
  "nombre": "Elisabeth",
  "servicio": "api-elisabeth",
  "mensaje": "¡Hola desde el microservicio de Elisabeth en Valencia!",
  "version": "1.0",
  "ciudad": "Valencia",
  "lenguaje_favorito": "Python",
  "hobby": "fotografía"
}
```

El alumno puede añadir endpoints propios adicionales (por ejemplo
`GET /curiosidad`) si los documenta y los prueba, pero la central y la
validación solo usan `/health` y `/saludo`.

## 5. Personalización obligatoria

Un microservicio que solo copia la plantilla no se considera terminado:

1. Cambiar `MENSAJE` en `app.py` por uno propio y más largo que el de la
   plantilla.
2. Cambiar los valores de `EXTRA` (por ejemplo `ciudad` y
   `lenguaje_favorito`) y añadir al menos una clave nueva si se desea.
3. Añadir al menos una prueba propia en `tests/test_servicio.py` que compruebe
   esa personalización (la plantilla incluye
   `test_saludo_esta_personalizado`, que falla hasta que personalizas).
4. Actualizar el `README.md` de la carpeta con una línea descriptiva.

## 6. Comportamiento y buenas prácticas

- **Sin estado ni datos personales reales**: no hace falta base de datos; la
  respuesta se construye en memoria. No incluyas contraseñas, tokens, correos
  privados ni información sensible.
- **Dependencias**: declara en `requirements.txt` solo lo que uses. La plantilla
  usa `Flask==3.1.0`. El build de Docker se ejecuta en CI con acceso a PyPI.
- **Dockerfile**: construye desde `python:3.12-slim`, instala las dependencias,
  copia el código y ejecuta la app en primer plano escuchando en el 8000. La
  plantilla ya lo hace, crea un usuario sin privilegios y expone el puerto.
- **Sin llamadas salientes** a servicios de terceros durante una petición: la
  central solo espera 2,5 s; si tu endpoint se bloquea o tarda, la tarjeta
  saldrá roja.
- **Respuestas pequeñas** (unos pocos KB) y siempre `application/json`.
- No uses bases de datos, ficheros persistentes, cron ni dependencias de red en
  tiempo de ejecución: los servicios se levantan con el sistema de ficheros de
  solo lectura y `/tmp` temporal.
- El contenedor se ejecuta como usuario no root y con `no-new-privileges`.

## 7. Qué comprueba GitHub Actions

El workflow `.github/workflows/validar-pr.yml` se dispara con cada PR contra
`main` y ejecuta el check **`validar-servicio`**:

1. **Alcance**: el diff solo contiene ficheros bajo `servicios/<slug>/` y una
   única carpeta nueva que no existe en `main`.
2. **Autoría**: el campo `github` de `servicio.json` coincide con el autor del
   PR; si `alumnos.json` tiene login para ese slug, también debe coincidir.
3. **Metadatos y estructura**: `validar.py` comprueba `servicio.json`, ficheros
   mínimos y presencia de tests.
4. **Pruebas unitarias**: `pip install -r servicios/<slug>/requirements.txt` y
   `pytest servicios/<slug>/tests -q`.
5. **Contenedor**: `docker build` de la imagen del servicio, arranque del
   contenedor publicando el 8000 en el puerto 18000 del runner, espera a
   `/health`, y comprobación de `/health` y `/saludo` con
   `scripts/validar_http.py`.
6. **Resumen**: publica el resultado en el *job summary* del PR.

Si falla, corrige en tu rama y haz un nuevo `push`: el PR se actualiza y el
check se vuelve a ejecutar automáticamente. No hace falta cerrar el PR ni crear
otro.

Antes de abrir el PR puedes reproducir casi todo en local:

```bash
python3 scripts/validar.py <slug>
python3 -m pytest servicios/<slug>/tests -q
docker build -t ms-<slug> servicios/<slug>
docker run --rm -d --name prueba-<slug> -p 18000:8000 ms-<slug>
python3 scripts/validar_http.py --slug <slug> --url http://127.0.0.1:18000 --esperar 30
docker rm -f prueba-<slug>
```

## 8. Cómo llega tu servicio a la central

En `main`, tras el merge, `make up` ejecuta `scripts/generar_compose.py`, que
crea un contenedor `ms-<slug>` por cada carpeta con `servicio.json`. Todos se
unen a la red Docker `malla-aula`; la central resuelve cada servicio por su
nombre (`http://ms-<slug>:8000`) y llama a `/saludo`. No tienes que registrar
puertos, DNS ni URLs: basta con cumplir este contrato.
