#!/usr/bin/env python3
"""Genera compose.generado.yaml con un servicio Docker por microservicio.

Lee las carpetas servicios/*/servicio.json presentes en el repositorio y
escribe las definiciones de ms-<slug> en compose.generado.yaml (ignorado por
Git). El compose base (compose.yaml) solo define la central y la red del aula.

Uso:  python3 scripts/generar_compose.py
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
SERVICIOS = RAIZ / "servicios"
SALIDA = RAIZ / "compose.generado.yaml"

RE_SLUG = re.compile(r"^[a-z0-9][a-z0-9-]*$")

CABECERA = """# FICHERO GENERADO por scripts/generar_compose.py
# No editar a mano ni versionar: se regenera con `make up` o `make generar`.
# Un servicio por cada carpeta servicios/<slug>/ con servicio.json.
"""


def bloques_servicios() -> tuple[list[str], list[str]]:
    bloques: list[str] = []
    nombres: list[str] = []
    if not SERVICIOS.is_dir():
        return bloques, nombres

    for carpeta in sorted(SERVICIOS.iterdir(), key=lambda p: p.name):
        if not carpeta.is_dir() or carpeta.name.startswith((".", "_")):
            continue
        fichero = carpeta / "servicio.json"
        if not fichero.is_file():
            print(
                f"AVISO: {carpeta.relative_to(RAIZ)} no tiene servicio.json; se ignora.",
                file=sys.stderr,
            )
            continue
        slug = carpeta.name
        try:
            meta = json.loads(fichero.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            print(f"ERROR: servicio.json inválido en {slug}: {exc}", file=sys.stderr)
            sys.exit(1)
        if not RE_SLUG.match(slug):
            print(
                f"ERROR: la carpeta '{slug}' no es un slug válido "
                "(solo minúsculas, números y guiones).",
                file=sys.stderr,
            )
            sys.exit(1)
        if not (carpeta / "Dockerfile").is_file():
            print(f"ERROR: falta servicios/{slug}/Dockerfile", file=sys.stderr)
            sys.exit(1)
        if not isinstance(meta, dict):
            print(f"ERROR: servicios/{slug}/servicio.json no es un objeto JSON", file=sys.stderr)
            sys.exit(1)

        servicio = f"ms-{slug}"
        nombres.append(servicio)
        bloques.append(
            f"""  {servicio}:
    build:
      context: ./servicios/{slug}
    container_name: {servicio}
    labels:
      aula.alumno: "{slug}"
    networks:
      - aula
    restart: "no"
    read_only: true
    tmpfs:
      - /tmp
    security_opt:
      - no-new-privileges:true
    mem_limit: 128m
"""
        )
    return bloques, nombres


def main() -> int:
    bloques, nombres = bloques_servicios()
    if bloques:
        contenido = CABECERA + "services:\n" + "".join(bloques)
    else:
        contenido = CABECERA + "services: {}\n"
    SALIDA.write_text(contenido, encoding="utf-8")
    if nombres:
        print(f"Generado {SALIDA.name} con {len(nombres)} microservicios: " + ", ".join(nombres))
    else:
        print(f"Generado {SALIDA.name} sin microservicios (solo se levantará la central).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
