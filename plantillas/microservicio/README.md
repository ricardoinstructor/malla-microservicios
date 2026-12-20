# Microservicio de __NOMBRE__ (`__SLUG__`)

API Flask de __NOMBRE__ (`@__GITHUB__`) para la malla de microservicios del aula.

| Endpoint | Método | Qué devuelve |
|---|---|---|
| `/health` | GET | Estado del servicio y alumno |
| `/saludo` | GET | Saludo personalizado que consume la central |

## Qué debes personalizar

1. En `app.py`, cambia `MENSAJE` por un saludo original y sustituye `EXTRA`
   (`ciudad`, `lenguaje_favorito`, ...) por tus datos. Puedes añadir más claves.
2. En `tests/test_servicio.py`, añade al menos una prueba propia para lo que
   hayas añadido (por ejemplo, que `ciudad` no sea la del ejemplo).
3. Actualiza este README con una línea sobre tu microservicio.

No modifiques `servicio.json` salvo que el instructor te lo indique: su
`alumno`, `nombre`, `github`, `servicio` y `puerto` deben coincidir con los
datos del alumno y con el autor del pull request.

## Probarlo en local

```bash
python3 -m venv ~/venv-malla
source ~/venv-malla/bin/activate
pip install -r requirements.txt pytest
python -m pytest tests -q
```

Para ejecutar la aplicación en un panel y comprobarla con `curl` en otro, usa **tmux** (multiplexor de terminal; aquí solo lo básico, no se profundiza):

```bash
tmux new -s malla-__SLUG__
# En el panel 1 (el venv se usa aquí):
source ~/venv-malla/bin/activate
python3 app.py
# Ctrl+B y luego " divide la ventana en dos paneles.
# Pasa al panel 2 con Ctrl+B y ↓ y ejecuta:
curl -s http://127.0.0.1:8000/health
curl -s http://127.0.0.1:8000/saludo
# Ctrl+B y D desacopla la sesión (sigue viva); Ctrl+D cierra el panel/shell (EOF).
# Para volver: tmux attach -t malla-__SLUG__ ; para parar la app: Ctrl+C en el panel 1.
```

Alternativa sin tmux (una sola terminal): ejecuta la app en segundo plano con `&`, guarda su PID y párala con `kill`:

```bash
source ~/venv-malla/bin/activate
python3 app.py > /tmp/servicio-__SLUG__.log 2>&1 &
PID=$!
curl -s http://127.0.0.1:8000/health
curl -s http://127.0.0.1:8000/saludo
kill "$PID"
```

## Construir la imagen

```bash
docker build -t ms-__SLUG__ .
docker run --rm -p 8000:8000 ms-__SLUG__
curl http://127.0.0.1:8000/saludo
```
