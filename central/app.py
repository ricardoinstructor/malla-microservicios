#!/usr/bin/env python3
"""Central de la malla de microservicios del aula.

Descubre los microservicios presentes en ``servicios/*/servicio.json``, consulta
``/saludo`` en cada uno y devuelve el resultado en JSON. La interfaz web de
``/`` muestra una tarjeta por alumno.
"""

from __future__ import annotations

import json
import os
import socket
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

from flask import Flask, jsonify, render_template

RAIZ = Path(__file__).resolve().parent
SERVICIOS_POR_DEFECTO = Path(os.environ.get("SERVICIOS_DIR", RAIZ.parent / "servicios"))
ALUMNOS_POR_DEFECTO = Path(os.environ.get("ALUMNOS_FILE", RAIZ.parent / "alumnos.json"))
URL_PATTERN_POR_DEFECTO = os.environ.get("URL_PATTERN", "http://ms-{slug}:{puerto}")
TIMEOUT_POR_DEFECTO = float(os.environ.get("TIMEOUT_SEGUNDOS", "2.5"))
MAX_WORKERS = int(os.environ.get("MAX_WORKERS", "8"))

CAMPOS_SALUDO = ("alumno", "nombre", "servicio", "mensaje", "version")


def cargar_alumnos(ruta: Path) -> list[dict]:
    """Lee la lista de alumnos del aula desde ``alumnos.json``."""
    try:
        datos = json.loads(Path(ruta).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return []
    alumnos = datos.get("alumnos", []) if isinstance(datos, dict) else []
    return [
        a for a in alumnos
        if isinstance(a, dict) and isinstance(a.get("slug"), str) and a["slug"]
    ]


def descubrir_servicios(directorio: Path) -> dict[str, dict]:
    """Devuelve ``{slug: metadatos}`` para cada carpeta con ``servicio.json``."""
    encontrados: dict[str, dict] = {}
    if not directorio.is_dir():
        return encontrados
    for carpeta in sorted(directorio.iterdir(), key=lambda p: p.name):
        if not carpeta.is_dir() or carpeta.name.startswith((".", "_")):
            continue
        fichero = carpeta / "servicio.json"
        if not fichero.is_file():
            continue
        try:
            meta = json.loads(fichero.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            meta = {"error_metadatos": str(exc)}
        if not isinstance(meta, dict):
            meta = {"error_metadatos": "servicio.json no es un objeto JSON"}
        meta.setdefault("alumno", carpeta.name)
        encontrados[carpeta.name] = meta
    return encontrados


def construir_objetivos(alumnos: list[dict], descubiertos: dict[str, dict]) -> list[dict]:
    """Lista ordenada de tarjetas: ejemplo, alumnos del aula y extras."""
    objetivos: list[dict] = []
    slugs_alumnos = [a["slug"] for a in alumnos]

    if "ejemplo" in descubiertos and "ejemplo" not in slugs_alumnos:
        objetivos.append({
            "slug": "ejemplo",
            "nombre": descubiertos["ejemplo"].get("nombre", "Servicio de ejemplo"),
            "github": descubiertos["ejemplo"].get("github", ""),
            "ejemplo": True,
        })

    for alumno in alumnos:
        objetivos.append({
            "slug": alumno["slug"],
            "nombre": alumno.get("nombre", alumno["slug"]),
            "github": alumno.get("github", ""),
            "ejemplo": False,
        })

    ya_conocidos = {o["slug"] for o in objetivos}
    for slug in sorted(descubiertos):
        if slug not in ya_conocidos:
            objetivos.append({
                "slug": slug,
                "nombre": descubiertos[slug].get("nombre", slug),
                "github": descubiertos[slug].get("github", ""),
                "ejemplo": False,
                "extra": True,
            })
    return objetivos


def http_get_json(url: str, timeout: float) -> tuple[int, dict]:
    """GET a ``url`` y devuelve ``(estado_http, json)``."""
    peticion = urllib.request.Request(
        url,
        headers={"Accept": "application/json", "User-Agent": "malla-central/1.0"},
    )
    with urllib.request.urlopen(peticion, timeout=timeout) as respuesta:
        cuerpo = respuesta.read(65536).decode("utf-8", errors="replace")
        return respuesta.status, json.loads(cuerpo)


def describir_error(exc: Exception) -> str:
    """Traduce excepciones de red/JSON a mensajes breves en castellano."""
    if isinstance(exc, urllib.error.HTTPError):
        return f"HTTP {exc.code}"
    if isinstance(exc, urllib.error.URLError):
        motivo = exc.reason
        if isinstance(motivo, ConnectionRefusedError):
            return "conexión rechazada (el contenedor no está escuchando)"
        if isinstance(motivo, (TimeoutError, socket.timeout)):
            return "tiempo de espera agotado"
        if isinstance(motivo, socket.gaierror):
            return "no se resuelve el nombre del servicio (¿está arrancado?)"
        return f"error de red: {motivo}"
    if isinstance(exc, json.JSONDecodeError):
        return "la respuesta no es JSON válido"
    if isinstance(exc, (TimeoutError, socket.timeout)):
        return "tiempo de espera agotado"
    return f"error: {exc}"


def validar_saludo(slug: str, http: int, datos: object, meta: dict) -> str | None:
    """Devuelve un texto de error si la respuesta no cumple el contrato."""
    if http != 200:
        return f"HTTP {http} (se esperaba 200)"
    if not isinstance(datos, dict):
        return "la respuesta no es un objeto JSON"
    faltan = [campo for campo in CAMPOS_SALUDO if campo not in datos]
    if faltan:
        return "faltan campos obligatorios: " + ", ".join(faltan)
    for campo in CAMPOS_SALUDO:
        valor = datos.get(campo)
        if not isinstance(valor, str) or not valor.strip():
            return f"el campo '{campo}' debe ser un texto no vacío"
    if datos.get("alumno") != slug:
        return f"el campo 'alumno' es '{datos.get('alumno')}' y debería ser '{slug}'"
    servicio_meta = meta.get("servicio")
    if isinstance(servicio_meta, str) and servicio_meta and datos.get("servicio") != servicio_meta:
        return f"el campo 'servicio' es '{datos.get('servicio')}' y debería ser '{servicio_meta}'"
    return None


def comprobar_servicio(
    objetivo: dict,
    descubiertos: dict[str, dict],
    url_pattern: str,
    timeout: float,
    http_get,
) -> dict:
    """Comprueba un objetivo y devuelve su tarjeta de estado."""
    slug = objetivo["slug"]
    tarjeta = {
        "slug": slug,
        "nombre": objetivo.get("nombre", slug),
        "github": objetivo.get("github", ""),
        "ejemplo": bool(objetivo.get("ejemplo")),
        "extra": bool(objetivo.get("extra")),
        "fusionado": False,
        "estado": "pendiente",
        "http": None,
        "latencia_ms": None,
        "url": None,
        "mensaje": None,
        "datos": None,
        "error": None,
    }

    if slug not in descubiertos:
        return tarjeta

    meta = descubiertos[slug]
    tarjeta["fusionado"] = True
    tarjeta["nombre"] = meta.get("nombre", tarjeta["nombre"])
    tarjeta["github"] = meta.get("github", tarjeta["github"])

    if "error_metadatos" in meta:
        tarjeta["estado"] = "sin_conexion"
        tarjeta["error"] = f"servicio.json no válido: {meta['error_metadatos']}"
        return tarjeta

    if meta.get("alumno") != slug:
        tarjeta["estado"] = "sin_conexion"
        tarjeta["error"] = (
            f"servicio.json declara alumno '{meta.get('alumno')}' y la carpeta es '{slug}'"
        )
        return tarjeta

    puerto = meta.get("puerto", 8000)
    if not isinstance(puerto, int) or isinstance(puerto, bool) or not (1 <= puerto <= 65535):
        tarjeta["estado"] = "sin_conexion"
        tarjeta["error"] = f"puerto no válido en servicio.json: {puerto!r}"
        return tarjeta

    url = url_pattern.format(slug=slug, puerto=puerto) + "/saludo"
    tarjeta["url"] = url

    inicio = time.perf_counter()
    try:
        http, datos = http_get(url, timeout)
    except Exception as exc:  # noqa: BLE001 - se informa en la tarjeta
        tarjeta["estado"] = "sin_conexion"
        tarjeta["latencia_ms"] = round((time.perf_counter() - inicio) * 1000, 1)
        tarjeta["error"] = describir_error(exc)
        return tarjeta

    tarjeta["latencia_ms"] = round((time.perf_counter() - inicio) * 1000, 1)
    tarjeta["http"] = http
    tarjeta["datos"] = datos

    problema = validar_saludo(slug, http, datos, meta)
    if problema:
        tarjeta["estado"] = "sin_conexion"
        tarjeta["error"] = problema
        return tarjeta

    tarjeta["estado"] = "conectado"
    tarjeta["mensaje"] = datos.get("mensaje")
    return tarjeta


def calcular_estado(
    alumnos_file: Path | str | None = None,
    servicios_dir: Path | str | None = None,
    url_pattern: str | None = None,
    timeout: float | None = None,
    http_get=None,
) -> dict:
    """Calcula el estado completo consultando todos los servicios en paralelo."""
    ruta_alumnos = Path(alumnos_file) if alumnos_file else ALUMNOS_POR_DEFECTO
    directorio = Path(servicios_dir) if servicios_dir else SERVICIOS_POR_DEFECTO
    patron = url_pattern or URL_PATTERN_POR_DEFECTO
    segundos = TIMEOUT_POR_DEFECTO if timeout is None else timeout
    cliente = http_get or http_get_json

    alumnos = cargar_alumnos(ruta_alumnos)
    descubiertos = descubrir_servicios(directorio)
    objetivos = construir_objetivos(alumnos, descubiertos)

    def comprobar(objetivo: dict) -> dict:
        return comprobar_servicio(objetivo, descubiertos, patron, segundos, cliente)

    if objetivos:
        trabajadores = max(1, min(MAX_WORKERS, len(objetivos)))
        with ThreadPoolExecutor(max_workers=trabajadores) as pool:
            servicios = list(pool.map(comprobar, objetivos))
    else:
        servicios = []

    resumen = {
        "conectados": sum(1 for s in servicios if s["estado"] == "conectado"),
        "sin_conexion": sum(1 for s in servicios if s["estado"] == "sin_conexion"),
        "pendientes": sum(1 for s in servicios if s["estado"] == "pendiente"),
        "total": len(servicios),
    }
    return {
        "generado": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "resumen": resumen,
        "servicios": servicios,
    }


def create_app(
    alumnos_file: Path | str | None = None,
    servicios_dir: Path | str | None = None,
    url_pattern: str | None = None,
    timeout: float | None = None,
    http_get=None,
) -> Flask:
    """Crea la aplicación Flask (parámetros opcionales para pruebas)."""
    app = Flask(__name__)
    config = {
        "alumnos_file": alumnos_file,
        "servicios_dir": servicios_dir,
        "url_pattern": url_pattern,
        "timeout": timeout,
        "http_get": http_get,
    }

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.get("/health")
    def health():
        return jsonify({"status": "ok", "servicio": "central"})

    @app.get("/api/estado")
    def api_estado():
        return jsonify(calcular_estado(**config))

    @app.get("/api/estado/<slug>")
    def api_estado_slug(slug: str):
        estado = calcular_estado(**config)
        for servicio in estado["servicios"]:
            if servicio["slug"] == slug:
                return jsonify(servicio)
        return jsonify({"error": f"servicio '{slug}' no encontrado"}), 404

    return app


app = create_app()


if __name__ == "__main__":
    puerto = int(os.environ.get("PORT", "8000"))
    app.run(host="0.0.0.0", port=puerto, threaded=True)
