#!/usr/bin/env bash
# Alternativa a `make` para arrancar la malla sin instalar make.
# Uso:  ./scripts/arrancar.sh [up|down|ps|logs|limpiar]
set -euo pipefail

RAIZ="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$RAIZ"

ACCION="${1:-up}"
PYTHON="${PYTHON:-python3}"
COMPOSE=(docker compose -f compose.yaml -f compose.generado.yaml)

generar() {
  "$PYTHON" scripts/generar_compose.py >/dev/null
}

case "$ACCION" in
  up)
    generar
    "${COMPOSE[@]}" up --build -d
    echo
    echo "Central arrancada. Abre en el navegador:"
    echo "  - Desde Windows (lab-contenedores): http://192.168.56.20:8088"
    echo "  - En esta máquina:                  http://localhost:8088"
    echo "  - API JSON:                         http://localhost:8088/api/estado"
    echo "  - Logs: $0 logs   ·   Parar: $0 down"
    ;;
  down)
    generar
    "${COMPOSE[@]}" down --remove-orphans
    ;;
  ps)
    generar
    "${COMPOSE[@]}" ps
    ;;
  logs)
    generar
    "${COMPOSE[@]}" logs -f --tail=100
    ;;
  limpiar)
    generar
    "${COMPOSE[@]}" down --remove-orphans --rmi local
    rm -f compose.generado.yaml
    echo "Contenedores, red e imágenes locales generadas eliminados."
    ;;
  *)
    echo "Uso: $0 [up|down|ps|logs|limpiar]" >&2
    exit 2
    ;;
esac
