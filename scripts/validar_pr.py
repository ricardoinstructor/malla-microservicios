#!/usr/bin/env python3
"""Valida un pull request: alcance, autoría, estructura y metadatos.

Se ejecuta en la raíz del repositorio, con la rama del PR ya situada en HEAD:

    python3 scripts/validar_pr.py --base origin/main --autor <login-del-pr>

Comprueba que el PR:
  - solo cambia ficheros dentro de servicios/<slug>/;
  - crea una única carpeta de alumno que no existía en la rama base;
  - declara en servicio.json un github que coincide con el autor del PR;
  - si alumnos.json tiene 'github' para ese slug, también coincide;
  - cumple la estructura y metadatos del contrato.

Si todo es correcto imprime solo el slug por stdout (para consumirlo en el
workflow) y sale con 0. Los avisos y errores van por stderr.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path, PurePosixPath

sys.path.insert(0, str(Path(__file__).resolve().parent))

from validar import RE_SLUG, cargar_alumnos, validar_servicio  # noqa: E402


def ejecutar_git(raiz: Path, argumentos: list[str]) -> str:
    proceso = subprocess.run(
        ["git", *argumentos],
        cwd=raiz,
        text=True,
        capture_output=True,
    )
    if proceso.returncode != 0:
        detalle = proceso.stderr.strip() or proceso.stdout.strip() or "error desconocido"
        raise RuntimeError(detalle)
    return proceso.stdout


def main() -> int:
    parser = argparse.ArgumentParser(description="Valida los cambios de un pull request.")
    parser.add_argument("--base", default="origin/main", help="referencia base (defecto: origin/main)")
    parser.add_argument("--autor", required=True, help="login de GitHub del autor del PR")
    parser.add_argument("--raiz", default=None, help="raíz del repositorio (opcional, para pruebas)")
    args = parser.parse_args()

    raiz = Path(args.raiz).resolve() if args.raiz else Path(__file__).resolve().parents[1]
    autor = args.autor.strip().lstrip("@")
    if not autor:
        print("ERROR: autor vacío", file=sys.stderr)
        return 1

    errores: list[str] = []
    try:
        ejecutar_git(raiz, ["rev-parse", "--verify", args.base])
        salida = ejecutar_git(
            raiz,
            ["diff", "--name-only", "--no-renames", f"{args.base}...HEAD"],
        )
    except RuntimeError as exc:
        print(f"ERROR: no se pudo calcular el diff contra {args.base}: {exc}", file=sys.stderr)
        return 1

    cambiados = [linea.strip() for linea in salida.splitlines() if linea.strip()]
    if not cambiados:
        print("ERROR: el pull request no cambia ningún fichero.", file=sys.stderr)
        return 1

    slugs: set[str] = set()
    for ruta in cambiados:
        partes = PurePosixPath(ruta).parts
        if len(partes) >= 3 and partes[0] == "servicios" and partes[1] not in (".", ".."):
            slugs.add(partes[1])
        else:
            errores.append(f"fichero fuera de servicios/<slug>/ no permitido: {ruta}")

    if len(slugs) != 1:
        if not slugs:
            errores.append("el PR no añade ficheros dentro de servicios/<slug>/")
        else:
            errores.append(
                "el PR debe afectar a una única carpeta de servicios/<slug>/; "
                "afecta a: " + ", ".join(sorted(slugs))
            )
        print("ERROR: " + "\nERROR: ".join(errores), file=sys.stderr)
        return 1

    slug = next(iter(slugs))
    if not RE_SLUG.match(slug):
        print(f"ERROR: el nombre de carpeta '{slug}' no es un slug válido.", file=sys.stderr)
        return 1

    try:
        existentes = ejecutar_git(
            raiz, ["ls-tree", "-r", "--name-only", args.base, "--", f"servicios/{slug}"]
        )
    except RuntimeError as exc:
        print(f"ERROR: no se pudo consultar la rama base: {exc}", file=sys.stderr)
        return 1
    if existentes.strip():
        errores.append(
            f"servicios/{slug}/ ya existe en {args.base}: un PR de alumno debe crear su "
            "carpeta nueva, no modificar una existente"
        )

    errores.extend(validar_servicio(slug, raiz))

    fichero_meta = raiz / "servicios" / slug / "servicio.json"
    try:
        meta = json.loads(fichero_meta.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        meta = {}
    if not isinstance(meta, dict):
        meta = {}

    github_meta = str(meta.get("github", "")).strip().lstrip("@")
    if github_meta and github_meta.lower() != autor.lower():
        errores.append(
            f"servicio.json declara github '{github_meta}', pero el autor del PR es "
            f"'{autor}'. El PR debe abrirse con la cuenta real del alumno."
        )

    alumnos = cargar_alumnos(raiz)
    alumno = next((a for a in alumnos if a.get("slug") == slug), None)
    if alumno is not None:
        github_alumnos = str(alumno.get("github", "")).strip().lstrip("@")
        if github_alumnos:
            if github_alumnos.lower() != autor.lower():
                errores.append(
                    f"alumnos.json asocia '{slug}' con la cuenta '{github_alumnos}' y el "
                    f"autor del PR es '{autor}'"
                )
        else:
            print(
                f"AVISO: alumnos.json no tiene 'github' para '{slug}'. "
                f"El instructor verificará manualmente que el autor '@{autor}' es el alumno.",
                file=sys.stderr,
            )

    if errores:
        print("ERROR: el pull request no cumple las reglas:", file=sys.stderr)
        for error in errores:
            print(f"  - {error}", file=sys.stderr)
        return 1

    print(slug)
    return 0


if __name__ == "__main__":
    sys.exit(main())
