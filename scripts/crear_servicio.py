#!/usr/bin/env python3
"""Crea la carpeta servicios/<slug>/ a partir de la plantilla del aula.

Uso (desde cualquier sitio dentro del repositorio):

    python3 scripts/crear_servicio.py <slug> --github <usuario-github>

Solo crea la carpeta en el árbol de trabajo; después el alumno personaliza,
prueba, hace commit y push a su rama.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
PLANTILLA = RAIZ / "plantillas" / "microservicio"
SERVICIOS = RAIZ / "servicios"
ALUMNOS_FILE = RAIZ / "alumnos.json"

RE_SLUG = re.compile(r"^[a-z0-9][a-z0-9-]*$")
RE_GITHUB = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,37}[A-Za-z0-9])?$")


def cargar_alumnos() -> list[dict]:
    try:
        datos = json.loads(ALUMNOS_FILE.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"ERROR: no se puede leer {ALUMNOS_FILE}: {exc}", file=sys.stderr)
        sys.exit(1)
    return datos.get("alumnos", [])


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Genera servicios/<slug>/ desde la plantilla del aula."
    )
    parser.add_argument("slug", help="identificador del alumno, en minúsculas y sin tildes")
    parser.add_argument(
        "--github",
        required=True,
        help="nombre de usuario real de GitHub del alumno (sin @)",
    )
    args = parser.parse_args()

    slug = args.slug.strip()
    github = args.github.strip().lstrip("@")
    if not RE_SLUG.match(slug):
        print(f"ERROR: slug no válido: {slug!r} (solo minúsculas, números y guiones)", file=sys.stderr)
        return 1
    if not RE_GITHUB.match(github):
        print(f"ERROR: usuario de GitHub no válido: {github!r}", file=sys.stderr)
        return 1

    alumnos = cargar_alumnos()
    alumno = next((a for a in alumnos if a.get("slug") == slug), None)
    if alumno is None:
        disponibles = ", ".join(a.get("slug", "?") for a in alumnos)
        print(f"ERROR: '{slug}' no está en alumnos.json. Slugs válidos: {disponibles}", file=sys.stderr)
        return 1

    nombre = alumno.get("nombre", slug)
    github_esperado = str(alumno.get("github", "")).strip().lstrip("@")
    if github_esperado and github_esperado.lower() != github.lower():
        print(
            f"ERROR: alumnos.json asocia '{slug}' con el usuario GitHub "
            f"'{github_esperado}', no con '{github}'. Avísale al instructor si cambió.",
            file=sys.stderr,
        )
        return 1
    if not github_esperado:
        print(
            "AVISO: alumnos.json aún no tiene 'github' para este alumno; "
            f"se usará '{github}' de servicio.json. El instructor puede completarlo.",
            file=sys.stderr,
        )

    destino = SERVICIOS / slug
    if destino.exists():
        print(f"ERROR: ya existe {destino.relative_to(RAIZ)}; no se sobrescribe.", file=sys.stderr)
        return 1
    if not PLANTILLA.is_dir():
        print(f"ERROR: no se encuentra la plantilla {PLANTILLA}", file=sys.stderr)
        return 1

    sustituciones = {
        "__SLUG__": slug,
        "__NOMBRE__": nombre,
        "__GITHUB__": github,
        "__SERVICIO__": f"api-{slug}",
    }

    for origen in sorted(PLANTILLA.rglob("*")):
        if origen.is_dir() or "__pycache__" in origen.parts:
            continue
        relativo = origen.relative_to(PLANTILLA)
        destino_fichero = destino / relativo
        destino_fichero.parent.mkdir(parents=True, exist_ok=True)
        try:
            texto = origen.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            shutil.copy2(origen, destino_fichero)
            continue
        for token, valor in sustituciones.items():
            texto = texto.replace(token, valor)
        destino_fichero.write_text(texto, encoding="utf-8")

    print(f"Creado servicios/{slug}/ para {nombre} (@{github}).")
    print()
    print("Siguientes pasos:")
    print("  1. Personaliza app.py (MENSAJE y EXTRA) y añade una prueba propia en tests/.")
    print("  2. Comprueba que solo tocas tu carpeta:  git status")
    print("  3. Prueba en local:")
    print("       python3 -m venv ~/venv-malla && source ~/venv-malla/bin/activate")
    print(f"       pip install -r servicios/{slug}/requirements.txt pytest")
    print(f"       python -m pytest servicios/{slug}/tests -q")
    print(f"       python3 scripts/validar.py {slug}")
    print("  4. Commit y push a tu rama servicio/" + slug)
    print("  5. Abre el pull request en GitHub.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
