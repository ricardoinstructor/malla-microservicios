#!/usr/bin/env python3
"""Valida la estructura, metadatos y autoría de servicios/<slug>/.

No ejecuta pytest ni Docker: eso lo hace CI y lo puedes hacer tú en local.
Uso:
    python3 scripts/validar.py elisabeth
    python3 scripts/validar.py --todos
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]

RE_SLUG = re.compile(r"^[a-z0-9][a-z0-9-]*$")
RE_GITHUB = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,37}[A-Za-z0-9])?$")
CAMPOS_META = ("alumno", "nombre", "github", "servicio", "version", "puerto")
FICHEROS_REQUERIDOS = ("app.py", "servicio.json", "requirements.txt", "Dockerfile")


def cargar_alumnos(raiz: Path = RAIZ) -> list[dict]:
    try:
        datos = json.loads((raiz / "alumnos.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return []
    alumnos = datos.get("alumnos", []) if isinstance(datos, dict) else []
    return [a for a in alumnos if isinstance(a, dict) and a.get("slug")]


def validar_servicio(slug: str, raiz: Path = RAIZ, alumnos: list[dict] | None = None) -> list[str]:
    """Devuelve la lista de errores encontrados en servicios/<slug>/."""
    errores: list[str] = []
    if not RE_SLUG.match(slug):
        return [f"slug no válido: {slug!r} (solo minúsculas, números y guiones)"]

    carpeta = raiz / "servicios" / slug
    if not carpeta.is_dir():
        return [f"no existe la carpeta servicios/{slug}/"]

    for nombre in FICHEROS_REQUERIDOS:
        if not (carpeta / nombre).is_file():
            errores.append(f"falta servicios/{slug}/{nombre}")

    fichero_json = carpeta / "servicio.json"
    meta: dict = {}
    if fichero_json.is_file():
        try:
            cargado = json.loads(fichero_json.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            errores.append(f"servicio.json no es JSON válido: {exc}")
            cargado = {}
        if isinstance(cargado, dict):
            meta = cargado
        elif fichero_json.is_file():
            errores.append("servicio.json debe ser un objeto JSON")

    tests = carpeta / "tests"
    if not tests.is_dir() or not any(tests.glob("test_*.py")):
        errores.append(f"falta al menos una prueba en servicios/{slug}/tests/test_*.py")

    if meta:
        faltan = [c for c in CAMPOS_META if c not in meta]
        if faltan:
            errores.append("faltan campos en servicio.json: " + ", ".join(faltan))
        for campo in ("alumno", "nombre", "github", "servicio", "version"):
            if campo in meta and (not isinstance(meta[campo], str) or not meta[campo].strip()):
                errores.append(f"el campo '{campo}' de servicio.json debe ser texto no vacío")

        if isinstance(meta.get("alumno"), str) and meta["alumno"] != slug:
            errores.append(
                f"servicio.json declara alumno '{meta['alumno']}' y la carpeta es '{slug}'"
            )
        if isinstance(meta.get("servicio"), str) and meta["servicio"] != f"api-{slug}":
            errores.append(
                f"servicio.json debe declarar servicio 'api-{slug}' (tiene '{meta['servicio']}')"
            )
        github = meta.get("github")
        if isinstance(github, str) and github.strip():
            if github.startswith("@"):
                errores.append("el campo 'github' de servicio.json va sin @")
            elif not RE_GITHUB.match(github.strip()):
                errores.append(f"el campo 'github' no es un usuario válido: {github!r}")
        puerto = meta.get("puerto")
        if not isinstance(puerto, int) or isinstance(puerto, bool) or puerto != 8000:
            errores.append("el campo 'puerto' de servicio.json debe ser el entero 8000")

        if alumnos is None:
            alumnos = cargar_alumnos(raiz)
        if slug != "ejemplo":
            alumno = next((a for a in alumnos if a.get("slug") == slug), None)
            if alumno is None:
                errores.append(f"'{slug}' no está en alumnos.json")
            else:
                esperado = str(alumno.get("github", "")).strip().lstrip("@")
                if esperado and isinstance(github, str) and esperado.lower() != github.strip().lower():
                    errores.append(
                        f"alumnos.json asocia '{slug}' con GitHub '{esperado}' "
                        f"y servicio.json declara '{github}'"
                    )

    return errores


def main() -> int:
    parser = argparse.ArgumentParser(description="Valida microservicios del aula.")
    parser.add_argument("slug", nargs="?", help="slug del alumno (p. ej. elisabeth)")
    parser.add_argument("--todos", action="store_true", help="valida todas las carpetas de servicios/")
    args = parser.parse_args()

    if not args.todos and not args.slug:
        parser.error("indica un slug o usa --todos")

    slugs: list[str]
    if args.todos:
        directorio = RAIZ / "servicios"
        slugs = sorted(
            p.name for p in directorio.iterdir()
            if p.is_dir() and not p.name.startswith((".", "_"))
        ) if directorio.is_dir() else []
    else:
        slugs = [args.slug]

    alumnos = cargar_alumnos()
    fallos = 0
    for slug in slugs:
        errores = validar_servicio(slug, RAIZ, alumnos)
        if errores:
            fallos += 1
            print(f"✗ servicios/{slug}:")
            for error in errores:
                print(f"   - {error}")
        else:
            print(f"✓ servicios/{slug}: metadatos y estructura correctos")

    if fallos:
        print(f"\n{fallos} servicio(s) con errores.", file=sys.stderr)
        return 1
    print(f"\nTodo correcto ({len(slugs)} servicio(s)).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
