"""Pruebas unitarias de la central (sin red ni contenedores)."""

import json
import urllib.error
from pathlib import Path
from urllib.parse import urlparse

import pytest

from central.app import calcular_estado, create_app


def escribir_json(ruta: Path, datos: dict) -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(json.dumps(datos), encoding="utf-8")


@pytest.fixture()
def entorno(tmp_path):
    alumnos = tmp_path / "alumnos.json"
    escribir_json(alumnos, {
        "alumnos": [
            {"slug": "elisabeth", "nombre": "Elisabeth", "github": "eli-dev"},
            {"slug": "javier", "nombre": "Javier", "github": ""},
            {"slug": "javi", "nombre": "Javi", "github": ""},
        ]
    })
    servicios = tmp_path / "servicios"
    escribir_json(servicios / "ejemplo" / "servicio.json", {
        "alumno": "ejemplo",
        "nombre": "Servicio de ejemplo",
        "github": "ricardoinstructor",
        "servicio": "api-ejemplo",
        "version": "1.0",
        "puerto": 8000,
    })
    escribir_json(servicios / "elisabeth" / "servicio.json", {
        "alumno": "elisabeth",
        "nombre": "Elisabeth",
        "github": "eli-dev",
        "servicio": "api-elisabeth",
        "version": "1.0",
        "puerto": 8000,
    })
    return {"alumnos": alumnos, "servicios": servicios}


def saludo(slug: str, nombre: str) -> dict:
    return {
        "alumno": slug,
        "nombre": nombre,
        "servicio": f"api-{slug}",
        "mensaje": f"Hola desde {nombre}",
        "version": "1.0",
        "ciudad": "Valencia",
    }


def test_estado_con_conectado_pendiente_y_error(entorno):
    def fake_http(url, timeout):
        host = urlparse(url).hostname
        if host == "ms-ejemplo":
            return 200, saludo("ejemplo", "Servicio de ejemplo")
        if host == "ms-elisabeth":
            return 200, saludo("elisabeth", "Elisabeth")
        raise urllib.error.URLError(ConnectionRefusedError("refused"))

    estado = calcular_estado(
        alumnos_file=entorno["alumnos"],
        servicios_dir=entorno["servicios"],
        url_pattern="http://ms-{slug}:{puerto}",
        timeout=0.01,
        http_get=fake_http,
    )

    por_slug = {s["slug"]: s for s in estado["servicios"]}
    assert [s["slug"] for s in estado["servicios"]] == [
        "ejemplo", "elisabeth", "javier", "javi"
    ]
    assert estado["resumen"] == {
        "conectados": 2, "sin_conexion": 0, "pendientes": 2, "total": 4
    }
    assert por_slug["ejemplo"]["estado"] == "conectado"
    assert por_slug["ejemplo"]["ejemplo"] is True
    assert por_slug["elisabeth"]["estado"] == "conectado"
    assert por_slug["elisabeth"]["mensaje"] == "Hola desde Elisabeth"
    assert por_slug["elisabeth"]["latencia_ms"] is not None
    assert por_slug["javier"]["estado"] == "pendiente"
    assert por_slug["javier"]["fusionado"] is False


def test_servicio_caido_o_fuera_de_contrato(entorno):
    def fake_http(url, timeout):
        host = urlparse(url).hostname
        if host == "ms-ejemplo":
            raise urllib.error.URLError(ConnectionRefusedError("refused"))
        return 200, {
            "alumno": "otro",
            "nombre": "Elisabeth",
            "servicio": "api-elisabeth",
            "mensaje": "hola",
            "version": "1.0",
        }

    estado = calcular_estado(
        alumnos_file=entorno["alumnos"],
        servicios_dir=entorno["servicios"],
        url_pattern="http://ms-{slug}:{puerto}",
        timeout=0.01,
        http_get=fake_http,
    )
    por_slug = {s["slug"]: s for s in estado["servicios"]}
    assert por_slug["ejemplo"]["estado"] == "sin_conexion"
    assert "conexión rechazada" in por_slug["ejemplo"]["error"]
    assert por_slug["elisabeth"]["estado"] == "sin_conexion"
    assert "alumno" in por_slug["elisabeth"]["error"]
    assert estado["resumen"]["sin_conexion"] == 2


def test_metadatos_invalidos_y_servicio_extra(entorno):
    servicios = entorno["servicios"]
    escribir_json(servicios / "dani" / "servicio.json", {
        "alumno": "otro", "nombre": "Dani", "servicio": "api-dani",
        "version": "1.0", "puerto": 8000,
    })
    (servicios / "roto").mkdir()
    (servicios / "roto" / "servicio.json").write_text("{no es json", encoding="utf-8")

    estado = calcular_estado(
        alumnos_file=entorno["alumnos"],
        servicios_dir=servicios,
        url_pattern="http://ms-{slug}:{puerto}",
        timeout=0.01,
        http_get=lambda url, timeout: (200, saludo("ejemplo", "Servicio de ejemplo")),
    )
    por_slug = {s["slug"]: s for s in estado["servicios"]}
    assert "dani" in por_slug and por_slug["dani"]["extra"] is True
    assert "servicio.json declara alumno" in por_slug["dani"]["error"]
    assert "roto" in por_slug
    assert "servicio.json no válido" in por_slug["roto"]["error"]


def test_api_y_health(entorno):
    app = create_app(
        alumnos_file=entorno["alumnos"],
        servicios_dir=entorno["servicios"],
        url_pattern="http://ms-{slug}:{puerto}",
        timeout=0.01,
        http_get=lambda url, timeout: (200, saludo("ejemplo", "Servicio de ejemplo")),
    )
    cliente = app.test_client()

    assert cliente.get("/health").get_json() == {"status": "ok", "servicio": "central"}
    portada = cliente.get("/")
    assert portada.status_code == 200
    assert b"Malla de microservicios" in portada.data

    respuesta = cliente.get("/api/estado")
    assert respuesta.status_code == 200
    datos = respuesta.get_json()
    assert datos["resumen"]["total"] == 4

    una = cliente.get("/api/estado/elisabeth")
    assert una.status_code == 200
    assert una.get_json()["slug"] == "elisabeth"

    assert cliente.get("/api/estado/inexistente").status_code == 404
