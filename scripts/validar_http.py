#!/usr/bin/env python3
"""Comprueba por HTTP que un microservicio cumple el contrato.

Uso típico en local o en CI:
    python3 scripts/validar_http.py --slug elisabeth --url http://127.0.0.1:18000 --esperar 30

Lee los metadatos de servicios/<slug>/servicio.json para comprobar que
'nombre' y 'servicio' coinciden con los declarados. Verifica /health y /saludo.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
CAMPOS_SALUDO = ("alumno", "nombre", "servicio", "mensaje", "version")


def pedir_json(url: str, timeout: float = 3.0) -> tuple[int, object]:
    peticion = urllib.request.Request(
        url, headers={"Accept": "application/json", "User-Agent": "malla-validar-http/1.0"}
    )
    with urllib.request.urlopen(peticion, timeout=timeout) as respuesta:
        cuerpo = respuesta.read(65536).decode("utf-8", errors="replace")
        return respuesta.status, json.loads(cuerpo)


def esperar_health(url_base: str, segundos: float) -> tuple[int, object] | None:
    limite = time.monotonic() + segundos
    ultimo_error: Exception | None = None
    while True:
        try:
            codigo, datos = pedir_json(url_base + "/health")
            if codigo == 200 and isinstance(datos, dict) and datos.get("status") == "ok":
                return codigo, datos
            ultimo_error = RuntimeError(f"HTTP {codigo}: {datos!r}")
        except Exception as exc:  # noqa: BLE001 - se reintenta hasta el límite
            ultimo_error = exc
        if time.monotonic() >= limite:
            if ultimo_error is not None:
                print(f"ERROR: /health no responde tras esperar: {ultimo_error}", file=sys.stderr)
            return None
        time.sleep(0.5)


def main() -> int:
    parser = argparse.ArgumentParser(description="Valida /health y /saludo por HTTP.")
    parser.add_argument("--slug", required=True)
    parser.add_argument("--url", required=True, help="URL base, p. ej. http://127.0.0.1:18000")
    parser.add_argument("--esperar", type=float, default=0.0, help="segundos de espera máxima al arranque")
    parser.add_argument("--servicio-json", default=None, help="ruta a servicio.json (opcional)")
    args = parser.parse_args()

    raiz = Path(__file__).resolve().parents[1]
    fichero_meta = Path(args.servicio_json) if args.servicio_json else raiz / "servicios" / args.slug / "servicio.json"
    meta: dict = {}
    try:
        cargado = json.loads(fichero_meta.read_text(encoding="utf-8"))
        if isinstance(cargado, dict):
            meta = cargado
    except (OSError, json.JSONDecodeError):
        pass

    url_base = args.url.rstrip("/")
    resultado = esperar_health(url_base, args.esperar)
    if resultado is None:
        return 1
    _, salud = resultado
    if not isinstance(salud, dict) or salud.get("alumno") != args.slug:
        print(f"ERROR: /health debe devolver status 'ok' y alumno '{args.slug}': {salud!r}", file=sys.stderr)
        return 1

    try:
        codigo, saludo = pedir_json(url_base + "/saludo")
    except Exception as exc:  # noqa: BLE001
        print(f"ERROR: no se pudo consultar /saludo: {exc}", file=sys.stderr)
        return 1

    if codigo != 200:
        print(f"ERROR: /saludo devolvió HTTP {codigo} (se esperaba 200)", file=sys.stderr)
        return 1
    if not isinstance(saludo, dict):
        print("ERROR: /saludo no devuelve un objeto JSON", file=sys.stderr)
        return 1
    faltan = [campo for campo in CAMPOS_SALUDO if campo not in saludo]
    if faltan:
        print("ERROR: faltan campos en /saludo: " + ", ".join(faltan), file=sys.stderr)
        return 1
    for campo in CAMPOS_SALUDO:
        valor = saludo.get(campo)
        if not isinstance(valor, str) or not valor.strip():
            print(f"ERROR: el campo '{campo}' de /saludo debe ser texto no vacío", file=sys.stderr)
            return 1
    if saludo.get("alumno") != args.slug:
        print(
            f"ERROR: /saludo devuelve alumno '{saludo.get('alumno')}' y se esperaba '{args.slug}'",
            file=sys.stderr,
        )
        return 1
    if meta.get("servicio") and saludo.get("servicio") != meta["servicio"]:
        print(
            f"ERROR: /saludo devuelve servicio '{saludo.get('servicio')}' y servicio.json declara '{meta['servicio']}'",
            file=sys.stderr,
        )
        return 1
    if meta.get("nombre") and saludo.get("nombre") != meta["nombre"]:
        print(
            f"ERROR: /saludo devuelve nombre '{saludo.get('nombre')}' y servicio.json declara '{meta['nombre']}'",
            file=sys.stderr,
        )
        return 1

    print(f"OK /health: {json.dumps(salud, ensure_ascii=False)}")
    print(f"OK /saludo: {json.dumps(saludo, ensure_ascii=False)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
