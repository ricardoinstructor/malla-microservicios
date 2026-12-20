# Malla de microservicios del aula

Aplicación didáctica para practicar **fork → rama → microservicio → pull request → revisión → merge → ejecución** con cuentas reales de GitHub.

Cada alumno abre un *fork* del repositorio, crea su rama `servicio/<slug>`, añade su API Flask en `servicios/<slug>/` y solicita un *pull request* (PR, solicitud de fusión). La aplicación **central** descubre los microservicios fusionados, los consulta por HTTP y muestra en una interfaz web la conectividad de todos.

## Empieza por tu procedimiento paso a paso (PDF)

En la carpeta [`Procedimientos/`](Procedimientos/) tienes el procedimiento general y un cuaderno de ruta personalizado por alumno. **Cada alumno debe abrir su `Procedimiento-<Nombre>.pdf`** y seguirlo desde el principio: cuenta de GitHub, clave SSH, fork, rama, microservicio, pruebas, pull request, check, merge y ejecución de la malla en `lab-contenedores`.

- [Procedimiento general](Procedimientos/Procedimiento-General.pdf) — escenario completo y explicación común.

| Alumno | Procedimiento personalizado | Alumno | Procedimiento personalizado |
|---|---|---|---|
| Elisabeth | [Procedimiento-Elisabeth.pdf](Procedimientos/Procedimiento-Elisabeth.pdf) | Javier | [Procedimiento-Javier.pdf](Procedimientos/Procedimiento-Javier.pdf) |
| Javi | [Procedimiento-Javi.pdf](Procedimientos/Procedimiento-Javi.pdf) | Fernando | [Procedimiento-Fernando.pdf](Procedimientos/Procedimiento-Fernando.pdf) |
| Ginés | [Procedimiento-Gines.pdf](Procedimientos/Procedimiento-Gines.pdf) | Alex | [Procedimiento-Alex.pdf](Procedimientos/Procedimiento-Alex.pdf) |
| JPablo | [Procedimiento-JPablo.pdf](Procedimientos/Procedimiento-JPablo.pdf) | Roberto | [Procedimiento-Roberto.pdf](Procedimientos/Procedimiento-Roberto.pdf) |
| Ricardo | [Procedimiento-Ricardo.pdf](Procedimientos/Procedimiento-Ricardo.pdf) | Alvaro | [Procedimiento-Alvaro.pdf](Procedimientos/Procedimiento-Alvaro.pdf) |
| Daniel | [Procedimiento-Daniel.pdf](Procedimientos/Procedimiento-Daniel.pdf) | René | [Procedimiento-Rene.pdf](Procedimientos/Procedimiento-Rene.pdf) |
| Asaad | [Procedimiento-Asaad.pdf](Procedimientos/Procedimiento-Asaad.pdf) | Alfredo | [Procedimiento-Alfredo.pdf](Procedimientos/Procedimiento-Alfredo.pdf) |
| Oscar | [Procedimiento-Oscar.pdf](Procedimientos/Procedimiento-Oscar.pdf) | | |

## Arquitectura

```
                        git push a tu fork  →  Pull Request  →  merge en main
                                                        │
                                                        ▼
 ┌─────────────────────────────────────────────────────────────────────────┐
 │  docker compose (make up): red malla-aula                               │
 │                                                                         │
 │   navegador  ──▶  central :8088  ──GET /saludo──▶  ms-ejemplo :8000     │
 │   (Windows)       (Flask)          por cada PR  ──▶  ms-elisabeth :8000  │
 │                                                    ──▶  ms-javier :8000   │
 │                                                    ──▶  ...               │
 └─────────────────────────────────────────────────────────────────────────┘
```

- **Central (`central/`)**: Flask. Lee `alumnos.json` y `servicios/*/servicio.json`, consulta `/saludo` de cada microservicio en paralelo y pinta una tarjeta:
  - verde: conectado y contrato correcto;
  - roja: fusionado pero sin conexión o respuesta incorrecta;
  - gris: PR todavía no fusionado.
- **Microservicios (`servicios/<slug>/`)**: una API Flask por alumno. El servicio `ejemplo` ya está fusionado y sirve de referencia.
- **Docker Compose**: `make up` genera `compose.generado.yaml` con un servicio `ms-<slug>` por carpeta y levanta la central y todos los microservicios en la red `malla-aula`. Los servicios solo escuchan en el puerto 8000 interno; la central publica el 8088.

## Artefacto web interactivo

El repositorio incluye en `docs/index.html` un simulador visual del escenario (repositorio original, forks de los 15 alumnos, rama, microservicio, PR, check con fallo simulable, merge y central con `make up`). Se publica con GitHub Pages desde la rama `main`, carpeta `/docs`, en:

**https://ricardoinstructor.github.io/malla-microservicios/**

Para activarlo: **Settings → Pages → Source: Deploy from a branch → Branch: `main` / `/docs` → Save**. El artefacto es un único HTML autónomo, sin dependencias externas.

## Arranque rápido (en `lab-contenedores`)

```bash
git clone git@github.com:ricardoinstructor/malla-microservicios.git
cd malla-microservicios

# Comprobar herramientas (git, make, ssh, python3, docker, compose)
bash scripts/preparar-lab-contenedores.sh

make up
```

Interfaz web:

- Desde el navegador del host Windows: <http://192.168.56.20:8088>
- Desde la propia VM: <http://localhost:8088>
- API JSON: `http://localhost:8088/api/estado` y `http://localhost:8088/api/estado/<slug>`

Parar: `make down`. Ver contenedores: `make ps`. Logs: `make logs`. Limpiar contenedores, red e imágenes locales: `make limpiar`.

Sin `make`:

```bash
./scripts/arrancar.sh up
./scripts/arrancar.sh down
```

> La primera vez que se ejecuta se descarga `python:3.12-slim` y se construyen las imágenes. Los microservicios comparten las mismas capas de dependencias, así que las construcciones siguientes son rápidas.

## Cómo participa cada alumno

La guía detallada está en [`CONTRIBUTING.md`](CONTRIBUTING.md) y en el contrato en [`docs/CONTRATO.md`](docs/CONTRATO.md). Resumen:

1. Crear cuenta de GitHub, verificar el correo y configurar tu identidad de Git en `lab-contenedores`.
2. Generar una clave SSH en `lab-contenedores` y añadir la pública en GitHub: **Settings → SSH and GPG keys**.
3. Hacer **Fork** del repositorio desde la web y clonar tu fork con SSH.
4. Añadir el remoto `upstream` (este repositorio) y crear tu rama `servicio/<slug>`.
5. Generar tu microservicio con `python3 scripts/crear_servicio.py <slug> --github <usuario>` y personalizar `app.py`, `tests/` y `README.md`.
6. Probar en local (`pytest`, `curl`), hacer `commit` y `push` a tu fork.
7. Abrir un **Pull Request** en la web contra `main` de este repositorio. GitHub Actions (`validar-servicio`) comprueba alcance, autoría, contrato, tests y contenedor.
8. El instructor revisa y fusiona. Después, cualquiera puede ejecutar `git pull` y `make up` en `lab-contenedores` para ver la nueva tarjeta en la central.

**Regla de oro:** tu PR solo puede añadir o modificar ficheros dentro de `servicios/<slug>/`. No toques `central/`, `compose.yaml`, `alumnos.json`, `scripts/`, `plantillas/` ni `.github/`. El script `crear_servicio.py` y `compose` se encargan del resto.

> **No hay que ejecutar un `make up` por cada alumno.** Hay un único `Makefile` y un único `compose.yaml` en la raíz. `make up` ejecuta `scripts/generar_compose.py`, que detecta **todas** las carpetas `servicios/*/servicio.json` presentes y genera `compose.generado.yaml` con un contenedor `ms-<slug>` por servicio; después levanta la central y todos los microservicios fusionados en la red `malla-aula`. Cuando se fusiona un PR nuevo, en el clon de ejecución de cada VM se hace `git pull && make up` una vez: solo se construye el servicio nuevo y la central lo descubre automáticamente. Una tarjeta gris significa que el PR aún no está fusionado en `main` (o que tu clon no ha hecho `git pull`); una roja, que el servicio no responde o no cumple el contrato.

> **¿Cuentas de GitHub?** Para preparar el repositorio no hace falta conocer de antemano el login de todos los alumnos: `alumnos.json` puede tener el campo `github` vacío. El check siempre exige que el `github` de `servicio.json` coincida con el autor real del PR; si además `alumnos.json` tiene el login, exige también esa coincidencia. Cada alumno usa su cuenta real y declara su usuario con `crear_servicio.py <slug> --github <usuario>`.

## Alumnos y carpetas

| Nombre | Slug (carpeta, rama y contenedor) |
|---|---|
| Elisabeth | `elisabeth` |
| Javier | `javier` |
| Javi | `javi` |
| Fernando | `fernando` |
| Ginés | `gines` |
| Alex | `alex` |
| JPablo | `jpablo` |
| Roberto | `roberto` |
| Ricardo | `ricardo` |
| Alvaro | `alvaro` |
| Daniel | `daniel` |
| René | `rene` |
| Asaad | `asaad` |
| Alfredo | `alfredo` |
| Oscar | `oscar` |

Los slugs no llevan tildes ni mayúsculas. Los nombres visibles sí las conservan.

## Contrato del microservicio

Cada servicio de alumno implementa:

- `GET /health` → `200` con `{"status": "ok", "alumno": "<slug>", "servicio": "api-<slug>"}`
- `GET /saludo` → `200` con al menos:

```json
{
  "alumno": "ejemplo",
  "nombre": "Servicio de ejemplo",
  "servicio": "api-ejemplo",
  "mensaje": "Hola desde el microservicio de ejemplo...",
  "version": "1.0",
  "ciudad": "Madrid",
  "lenguaje_favorito": "Python"
}
```

El servidor escucha en `0.0.0.0:8000`. Los campos extra que añadas se muestran en la tarjeta de la central.

## Estructura del repositorio

```
├── alumnos.json              # 15 alumnos, slug y login GitHub (lo completa el instructor)
├── compose.yaml              # central + red malla-aula
├── Makefile                  # make up/down/logs/limpiar/validar
├── central/                  # aplicación central (Flask + plantilla web + tests)
├── servicios/
│   ├── ejemplo/              # microservicio de referencia ya fusionado
│   └── <slug>/               # lo añade cada alumno con su PR
├── plantillas/microservicio/ # plantilla que copia crear_servicio.py
├── scripts/
│   ├── crear_servicio.py     # genera servicios/<slug>/ desde la plantilla
│   ├── generar_compose.py    # escribe compose.generado.yaml (ignorado por Git)
│   ├── validar.py            # validación local de estructura y metadatos
│   ├── validar_pr.py         # validación de alcance/autoría que ejecuta CI
│   ├── validar_http.py       # comprobación de /health y /saludo por HTTP
│   ├── arrancar.sh           # alternativa a make
│   └── preparar-lab-contenedores.sh
├── docs/CONTRATO.md          # contrato completo
├── docs/index.html           # artefacto web interactivo (GitHub Pages)
├── Procedimientos/           # procedimiento general + 15 PDF personalizados
├── CONTRIBUTING.md           # guía del flujo fork/rama/PR
└── .github/
    ├── workflows/validar-pr.yml
    ├── pull_request_template.md
    └── CODEOWNERS
```

## Comprobaciones útiles

```bash
python3 scripts/validar.py elisabeth           # valida tu carpeta
python3 scripts/validar.py --todos             # valida todas
python3 scripts/generar_compose.py             # regenera compose.generado.yaml
docker compose -f compose.yaml -f compose.generado.yaml ps
curl -s http://localhost:8088/api/estado | python3 -m json.tool
curl -s http://localhost:8088/api/estado/ejemplo | python3 -m json.tool
```

## Licencia

GPL-3.0. Proyecto didáctico sin credenciales reales ni datos personales. El servicio de ejemplo y los microservicios de los alumnos son prototipos de aula.
