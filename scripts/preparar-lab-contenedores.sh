#!/usr/bin/env bash
# Comprueba y prepara lab-contenedores para el ejercicio de pull requests.
#
# Uso:
#   bash scripts/preparar-lab-contenedores.sh             # solo comprueba
#   bash scripts/preparar-lab-contenedores.sh --instalar  # instala lo que falte con apt
#   bash scripts/preparar-lab-contenedores.sh --no-pull   # no descarga python:3.12-slim
#
# Docker Engine y Compose deben estar ya instalados (ver doc 04 del curso).
set -euo pipefail

INSTALAR=0
HACER_PULL=1

for arg in "$@"; do
  case "$arg" in
    --instalar) INSTALAR=1 ;;
    --no-pull) HACER_PULL=0 ;;
    -h|--help)
      sed -n '2,12p' "$0" | sed 's/^# \{0,1\}//'
      exit 0
      ;;
    *)
      echo "Opción desconocida: $arg (usa --help)" >&2
      exit 2
      ;;
  esac
done

SUDO=""
if [[ "$(id -u)" -ne 0 ]]; then
  SUDO="sudo"
fi

echo "==> [1/5] Herramientas básicas"
FALTAN=()
for cmd in git make ssh curl tmux python3; do
  if command -v "$cmd" >/dev/null 2>&1; then
    echo "  OK  $cmd ($(command -v "$cmd"))"
  else
    echo "  --  falta $cmd"
    FALTAN+=("$cmd")
  fi
done

if ((${#FALTAN[@]} > 0)); then
  if [[ "$INSTALAR" -eq 1 ]]; then
    echo "  Instalando paquetes con apt: git make openssh-client curl tmux python3 python3-venv ca-certificates"
    $SUDO apt-get update -qq
    $SUDO apt-get install -y -qq git make openssh-client curl tmux python3 python3-venv ca-certificates
  else
    echo
    echo "Faltan herramientas: ${FALTAN[*]}" >&2
    echo "Instálalas con:" >&2
    echo "  sudo apt-get update && sudo apt-get install -y git make openssh-client curl tmux python3 python3-venv" >&2
    echo "O vuelve a ejecutar este script con --instalar." >&2
    exit 1
  fi
fi

echo "==> [2/5] Python: versión y módulo venv"
python3 --version
TMP_VENV="$(mktemp -d)"
trap 'rm -rf "$TMP_VENV"' EXIT
if ! python3 -m venv "$TMP_VENV/v" >/dev/null 2>&1; then
  if [[ "$INSTALAR" -eq 1 ]]; then
    echo "  Instalando python3-venv..."
    $SUDO apt-get update -qq
    $SUDO apt-get install -y -qq python3-venv
    rm -rf "$TMP_VENV"
    TMP_VENV="$(mktemp -d)"
    if ! python3 -m venv "$TMP_VENV/v" >/dev/null 2>&1; then
      echo "ERROR: python3 -m venv sigue fallando tras instalar python3-venv." >&2
      exit 1
    fi
  else
    echo "ERROR: python3 -m venv no funciona. Instala python3-venv o usa --instalar." >&2
    exit 1
  fi
fi
echo "  OK  python3 -m venv funciona"

echo "==> [3/5] Docker Engine y Compose"
if ! command -v docker >/dev/null 2>&1; then
  echo "ERROR: docker no está instalado. Sigue el doc 04 del curso (Docker Engine + Compose)." >&2
  exit 1
fi
if ! docker info >/dev/null 2>&1; then
  echo "ERROR: no se puede hablar con el daemon de Docker." >&2
  echo "  - ¿Está el servicio activo?  sudo systemctl status docker" >&2
  echo "  - ¿Está tu usuario en el grupo docker?  groups | grep docker" >&2
  echo "    Si lo acabas de añadir, cierra sesión y vuelve a entrar (o ejecuta: newgrp docker)." >&2
  exit 1
fi
docker version --format '  OK  Docker Engine {{.Server.Version}}'
if ! docker compose version >/dev/null 2>&1; then
  echo "ERROR: falta el plugin docker compose (paquete docker-compose-plugin)." >&2
  exit 1
fi
docker compose version

echo "==> [4/5] Identidad de Git (informativo)"
NOMBRE="$(git config --global --get user.name || true)"
CORREO="$(git config --global --get user.email || true)"
if [[ -z "$NOMBRE" || -z "$CORREO" ]]; then
  echo "  AVISO: aún no has configurado tu identidad de Git. Hazlo antes de commitear:"
  echo "    git config --global user.name \"Tu Nombre\""
  echo "    git config --global user.email \"tu-correo@ejemplo.com\""
else
  echo "  OK  $NOMBRE <$CORREO>"
fi

echo "==> [5/5] Imagen base de los microservicios"
if [[ "$HACER_PULL" -eq 1 ]]; then
  if docker pull python:3.12-slim >/dev/null 2>&1; then
    echo "  OK  python:3.12-slim descargada"
  else
    echo "  AVISO: no se pudo descargar python:3.12-slim (¿sin internet o Docker Hub limitado?)." >&2
    echo "         La primera vez que escales servicios hará falta esa imagen." >&2
  fi
else
  echo "  Omitido (--no-pull)"
fi

echo
echo "Entorno listo para el ejercicio. Siguiente paso: sigue la guía del alumno."
echo "Recuerda generar tu clave SSH en ESTA máquina y añadirla a GitHub."
