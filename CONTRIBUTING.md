# Cómo contribuir: fork, rama y pull request paso a paso

Esta guía resume el flujo completo para añadir tu microservicio a
`ricardoinstructor/malla-microservicios` desde una **cuenta real de GitHub** y
desde tu máquina **`lab-contenedores`** (192.168.56.20).

## 0. Conceptos antes de empezar

- **Fork**: copia del repositorio del instructor en tu propia cuenta de GitHub.
  Puedes escribir en tu fork, no en el repositorio original.
- **Rama (*branch*)**: línea de desarrollo independiente. Crearás
  `servicio/<slug>` a partir de `main` para no mezclar tu trabajo con el de tus
  compañeros.
- **Remoto**: repositorio de Git que vive en otra máquina (aquí, GitHub).
  - `origin` → tu fork (aquí empujas con `git push`).
  - `upstream` → repositorio del instructor (solo para `git fetch` y
    actualizarte; no se hace `push` en él).
- **Pull Request (PR)**: solicitud para que el instructor fusione (*merge*) los
  commits de tu rama en `main` del repositorio original. Se abre desde la
  interfaz web de GitHub.
- **SSH**: forma de autenticarte ante GitHub sin contraseña, con una clave
  pública registrada en tu cuenta y la privada en tu máquina.
- **CI (integración continua)**: aquí, GitHub Actions ejecuta el check
  `validar-servicio` en cada PR.
- **Merge**: fusión de tu rama en `main`. A partir de ese momento tu
  microservicio forma parte de la aplicación y aparece en la central.

## 1. Cuenta de GitHub e identidad de Git

1. Si no tienes cuenta, créala en <https://github.com/signup> con un correo
   propio y verifica el correo. El **nombre de usuario** será público y es el
   que declararás en `servicio.json`.
2. Activa la autenticación en dos pasos (2FA) en **Settings → Password and
   authentication**.
3. En `lab-contenedores`, configura tu identidad. Usa el mismo correo con el
   que verificaste GitHub para que tus commits queden vinculados a tu cuenta:

```bash
git config --global user.name "Tu Nombre Real"
git config --global user.email "tu-correo@ejemplo.com"
git config --list --show-origin | grep user
```

Si no quieres publicar tu correo, GitHub permite usar un correo `noreply`;
sigue **Settings → Emails → Keep my email addresses private** y usa la
dirección que indique GitHub.

## 2. Clave SSH de tu `lab-contenedores`

Cada máquina tiene su propia clave. Genera una **dentro de tu `lab-contenedores`**:

```bash
ssh-keygen -t ed25519 -C "tu-correo@ejemplo.com"
# Acepta la ruta ~/.ssh/id_ed25519 y pon una frase de paso (recomendado)
eval "$(ssh-agent -s)"
ssh-add ~/.ssh/id_ed25519
cat ~/.ssh/id_ed25519.pub
```

Copia toda la línea que empieza por `ssh-ed25519 ...` (esa es la **clave
pública**; nunca copies `~/.ssh/id_ed25519`, la privada). En GitHub:

**Avatar → Settings → SSH and GPG keys → New SSH key**

- **Title**: un nombre que identifique la máquina, por ejemplo `portatil-elisabeth` o `vm-aula`.
- **Key type**: Authentication Key.
- **Key**: pega el contenido de `~/.ssh/id_ed25519.pub` y pulsa **Add SSH key**.

Comprueba la conexión:

```bash
ssh -T git@github.com
# Debe aparecer: Hi <tu-usuario>! You've successfully authenticated, but GitHub does not provide shell access.
```

Si la red del aula bloquea el puerto 22, crea `~/.ssh/config` con:

```sshconfig
Host github.com
  HostName ssh.github.com
  Port 443
  User git
```

y vuelve a probar `ssh -T git@github.com`.

> Una cuenta de GitHub admite varias claves (una por equipo). Si usas una VM
> temporal, borra su clave en **Settings → SSH and GPG keys** al terminar el
> curso. Nunca compartas ni subas tu clave privada al repositorio.

## 3. Fork desde la web

1. Entra en <https://github.com/ricardoinstructor/malla-microservicios> con tu
   cuenta.
2. Pulsa **Fork**.
3. Deja tu usuario como *Owner*, mantén el nombre `malla-microservicios` y
   pulsa **Create fork**.
4. Queda tu copia en `https://github.com/<tu-usuario>/malla-microservicios`
   («forked from ricardoinstructor/malla-microservicios»).

## 4. Clonar tu fork y configurar los remotos

En `lab-contenedores`, pulsa **Code → SSH** en tu fork para copiar su URL y
ejecuta:

```bash
git clone git@github.com:<tu-usuario>/malla-microservicios.git
cd malla-microservicios

# origin ya apunta a tu fork tras clonar
git remote -v

# Añade el repositorio del instructor como upstream
git remote add upstream git@github.com:ricardoinstructor/malla-microservicios.git
git remote -v
```

Debe quedar:

| Remoto | URL | Uso |
|---|---|---|
| `origin` | `git@github.com:<tu-usuario>/malla-microservicios.git` | Tu fork: `git push` |
| `upstream` | `git@github.com:ricardoinstructor/malla-microservicios.git` | Instructor: `git fetch` / sincronizar |

Si clonaste por HTTPS y quieres pasar a SSH, cambia la URL de `origin`:

```bash
git remote set-url origin git@github.com:<tu-usuario>/malla-microservicios.git
```

Sincroniza tu `main` con el del instructor y crea tu rama:

```bash
git fetch upstream
git switch main
git merge --ff-only upstream/main
git switch -c servicio/<tu-slug>
git branch --show-current       # debe mostrar servicio/<tu-slug>
```

Si ya tenías el fork desde hace días, en la web de tu fork también verás el
botón **Sync fork → Update branch**; úsalo antes de crear la rama si el fork
está desactualizado.

## 5. Crear tu microservicio

Sustituye `<tu-slug>` por el de la tabla del README (sin tildes ni mayúsculas)
y `<tu-usuario>` por tu login de GitHub:

```bash
python3 scripts/crear_servicio.py <tu-slug> --github <tu-usuario>
```

Esto crea `servicios/<tu-slug>/` con `app.py`, `servicio.json`,
`requirements.txt`, `Dockerfile`, `tests/test_servicio.py` y `README.md`.

Personaliza:

- `app.py`: cambia `MENSAJE` por un saludo propio y edita el diccionario
  `EXTRA` (ciudad, lenguaje favorito y lo que quieras añadir).
- `tests/test_servicio.py`: añade al menos una prueba propia (la plantilla ya
  incluye una que falla hasta que personalices).
- `README.md`: describe brevemente tu microservicio.

No toques `servicio.json` salvo que el instructor te lo indique: `alumno`,
`nombre`, `github`, `servicio` y `puerto` deben coincidir con tu identidad y
con el autor de tu PR. Tampoco toques ficheros fuera de tu carpeta.

Contrato completo: [`docs/CONTRATO.md`](docs/CONTRATO.md).

## 6. Probar en local

En `lab-contenedores` (Debian 13), si `python3 -m venv` falla por falta de `ensurepip`, instala el paquete del entorno virtual:

```bash
sudo apt-get update
sudo apt-get install -y python3.13-venv
```

```bash
sudo apt-get install -y tmux                                # si no lo tienes
python3 -m venv ~/venv-malla
source ~/venv-malla/bin/activate
pip install -r servicios/<tu-slug>/requirements.txt pytest

python3 scripts/validar.py <tu-slug>
python -m pytest servicios/<tu-slug>/tests -q
```

> Si falla `test_saludo_esta_personalizado` con `assert 41 > 41`, `MENSAJE` sigue siendo el de la plantilla o no has guardado `app.py`: cámbialo por un mensaje propio más largo y comprueba que `ciudad` ya no es `"Mi ciudad"`. La prueba está pensada para fallar hasta personalizar; no la borres ni la modifiques para saltarla.

### Probar la API en local con tmux o en segundo plano con `&`

**tmux** es un multiplexor de terminal: mantiene sesiones y divide la ventana en paneles para tener la aplicación en un panel y `curl` en otro. Se usa mucho en administración de sistemas y DevOps; aquí solo necesitas lo básico y no se profundiza.

```bash
tmux new -s malla-<tu-slug>       # crea una sesión con nombre
```

| Atajo | Qué hace |
|---|---|
| `Ctrl+B` | **Prefijo de tmux**: se pulsa y se suelta antes de la orden siguiente; por sí solo no ejecuta nada |
| `Ctrl+B` y luego `"` | **Divide** la ventana actual en dos paneles (arriba/abajo) |
| `Ctrl+B` y luego flecha ↓/↑ (o `o`) | Cambia el foco al otro panel |
| `Ctrl+B` y luego `D` | **Desacopla** (*detach*): los procesos siguen vivos en segundo plano; vuelve con `tmux attach -t malla-<tu-slug>` |
| `Ctrl+D` | **No es el atajo de tmux**: envía EOF a la shell y cierra el panel activo; para desacoplar sin matar la app usa `Ctrl+B` y luego `D` |

**Panel 1: activa el venv y arranca la aplicación** (el venv se usa en el panel donde ejecutas Python):

```bash
source ~/venv-malla/bin/activate
python3 servicios/<tu-slug>/app.py
```

Pulsa `Ctrl+B` y luego `"`; pasa al **panel 2** (`Ctrl+B` y ↓; `curl` no necesita venv) y comprueba:

```bash
curl -s http://127.0.0.1:8000/health
curl -s http://127.0.0.1:8000/saludo
```

Vuelve al panel 1 con `Ctrl+B` y ↑ y pulsa `Ctrl+C` para parar Flask. Para salir dejando la sesión viva: `Ctrl+B` y `D`; para retomarla: `tmux attach -t malla-<tu-slug>`. Al terminar: `exit` en los paneles o `tmux kill-session -t malla-<tu-slug>`.

**Alternativa sin tmux (una sola terminal):** activa el venv y ejecuta la aplicación en segundo plano con `&`, guarda su PID, comprueba con `curl` y para el proceso:

```bash
source ~/venv-malla/bin/activate
python3 servicios/<tu-slug>/app.py > /tmp/servicio-<tu-slug>.log 2>&1 &
PID=$!
curl -s http://127.0.0.1:8000/health
curl -s http://127.0.0.1:8000/saludo
kill "$PID"
```

También puedes probar el contenedor exactamente como lo hará CI:

```bash
docker build -t ms-<tu-slug> servicios/<tu-slug>
docker run --rm -d --name prueba-<tu-slug> -p 18000:8000 ms-<tu-slug>
python3 scripts/validar_http.py --slug <tu-slug> --url http://127.0.0.1:18000 --esperar 30
docker rm -f prueba-<tu-slug>
```

## 7. Revisar, commit y push

```bash
git status
git diff
# Solo deben aparecer ficheros dentro de servicios/<tu-slug>/

git add servicios/<tu-slug>
git commit -m "feat(<tu-slug>): añade microservicio de <Nombre>"
git log --oneline -1
git push -u origin servicio/<tu-slug>
```

## 8. Abrir el Pull Request desde la web

1. Entra en tu fork en GitHub. Tras el push aparecerá el aviso **Compare & pull
   request**; pulsa **Compare & pull request**. Si no aparece, ve al
   repositorio original → **Pull requests** → **New pull request** →
   **compare across forks**.
2. Comprueba estos cuatro campos:
   - **base repository**: `ricardoinstructor/malla-microservicios`
   - **base**: `main`
   - **head repository**: `<tu-usuario>/malla-microservicios`
   - **compare**: `servicio/<tu-slug>`
3. Escribe un título claro, por ejemplo `feat(<tu-slug>): microservicio de <Nombre>`,
   y completa la plantilla de descripción y el checklist.
4. Revisa **Files changed**: solo deben salir ficheros de `servicios/<tu-slug>/`.
5. Pulsa **Create pull request**.

## 9. Qué ocurre después

- GitHub lanza el check **`validar-servicio`** (pestaña **Checks**). Si es tu
  primer PR en este repositorio, el instructor puede tener que aprobar la
  ejecución del workflow; espera unos minutos.
- Si el check sale **rojo**, abre el resumen y los logs del paso que falla,
  corrige en tu rama y haz otro `push`:

```bash
git status
git add servicios/<tu-slug>
git commit -m "fix(<tu-slug>): corrige la validación del PR"
git push
```

No cierres el PR ni crees otro: se actualiza solo con tu rama.
- Si el instructor pide cambios en la conversación, responde, corrige y
  vuelve a empujar a la misma rama.
- Cuando el PR esté verde y revisado, el instructor hace **Merge**. Después
  puedes borrar la rama (**Delete branch**) y actualizar tu fork (**Sync fork**).

## 10. Ejecutar la aplicación completa

Con tu PR ya fusionado (y los de tus compañeros), en tu `lab-contenedores`:

```bash
cd ~
git clone git@github.com:ricardoinstructor/malla-microservicios.git malla-ejecucion
cd malla-ejecucion
bash scripts/preparar-lab-contenedores.sh
make up
```

Abre desde el navegador de Windows <http://192.168.56.20:8088> (desde la VM:
`http://localhost:8088`). Verás tu tarjeta entre las de tus compañeros. Para
parar: `make down`.

> **No hace falta un `make up` por cada alumno.** `make up` se ejecuta una vez en
> tu VM: un único `Makefile` genera `compose.generado.yaml` con la central y un
> contenedor `ms-<slug>` por cada carpeta `servicios/*/servicio.json` presente en
> `main` y los arranca todos. Cuando se fusione otro PR, en `~/malla-ejecucion`
> basta `git pull && make up` una vez; solo se construye el servicio nuevo y la
> central actualiza las tarjetas sin `make down`. Si tu tarjeta sigue gris,
> comprueba que el PR esté **Merged** en `main` (un PR abierto o cerrado sin
> fusionar no añade tu carpeta) y que hayas hecho `git pull` en el clon del
> repositorio original. Si está roja, la carpeta existe pero el contenedor no
> responde o no cumple el contrato (`make logs`).

> **Tu cuenta de GitHub:** el instructor no necesita conocer tu login antes de
> publicar el repositorio. Tú lo declaras en `servicio.json` con
> `crear_servicio.py <slug> --github <tu-usuario>` y abres el PR con esa misma
> cuenta; el check exige que coincidan. Si el instructor rellena además tu login
> en `alumnos.json`, la comprobación es más estricta.

## Errores frecuentes

| Síntoma | Causa probable | Solución |
|---|---|---|
| `Permission denied (publickey)` | Clave no registrada, agente sin clave o URL HTTPS | Prueba `ssh -T git@github.com`, añade la pública en GitHub, `ssh-add ~/.ssh/id_ed25519`, revisa que la URL sea `git@github.com:...` |
| `ssh: connect to host github.com port 22: Connection timed out` | Red que bloquea el 22 | Configura `ssh.github.com` puerto 443 en `~/.ssh/config` |
| `src refspec ... does not match any` | No hiciste commit o el nombre de rama no existe | `git status`, `git log --oneline`, comprueba con `git branch` |
| El PR muestra cambios de otros o `Files changed` raro | Rama creada desde un fork desactualizado o base/head mal elegidos | Cierra el PR, sincroniza `main` con `upstream` y repite la rama; en el PR comprueba los cuatro campos del paso 8 |
| Check rojo: «fichero fuera de `servicios/<slug>/`» | Toca ficheros prohibidos o de otra carpeta | `git status`, revierte lo ajeno y empuja solo tu carpeta |
| Check rojo: autoría | `github` en `servicio.json` no coincide con la cuenta del PR | Corrige `github` (sin `@`) y abre el PR con tu cuenta real |
| Check rojo: `pytest` | Prueba fallando o falta una prueba propia | Ejecuta `python -m pytest servicios/<slug>/tests -q` en local |
| Check rojo: smoke Docker | La imagen no arranca, no escucha en 8000 o `/saludo` no cumple | Prueba `docker build` y `docker run -p 18000:8000` y `validar_http.py` |
| `Cannot connect to the Docker daemon` | Tu usuario no tiene permiso o el servicio está parado | `sudo systemctl status docker`, `groups`, cierra y abre sesión o `newgrp docker` |
| `make: command not found` | Falta make | `sudo apt-get install -y make` o usa `./scripts/arrancar.sh up` |
| No se ve la web desde Windows | Abriste `localhost` en el host o falta red host-only | Usa `http://192.168.56.20:8088`; comprueba que `lab-contenedores` responde en 192.168.56.20 |
