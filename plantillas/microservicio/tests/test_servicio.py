"""Pruebas del microservicio de __NOMBRE__ (__SLUG__)."""

import sys
from pathlib import Path

import pytest

BASE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE_DIR))

from app import METADATA, app  # noqa: E402


@pytest.fixture()
def cliente():
    app.config.update(TESTING=True)
    return app.test_client()


def test_metadatos():
    assert METADATA["alumno"] == "__SLUG__"
    assert METADATA["nombre"] == "__NOMBRE__"
    assert METADATA["servicio"] == "__SERVICIO__"
    assert METADATA["puerto"] == 8000


def test_health(cliente):
    respuesta = cliente.get("/health")
    assert respuesta.status_code == 200
    datos = respuesta.get_json()
    assert datos["status"] == "ok"
    assert datos["alumno"] == "__SLUG__"
    assert datos["servicio"] == "__SERVICIO__"


def test_saludo_cumple_contrato(cliente):
    respuesta = cliente.get("/saludo")
    assert respuesta.status_code == 200
    datos = respuesta.get_json()
    assert datos["alumno"] == "__SLUG__"
    assert datos["nombre"] == "__NOMBRE__"
    assert datos["servicio"] == "__SERVICIO__"
    assert isinstance(datos["mensaje"], str) and datos["mensaje"].strip()
    assert isinstance(datos["version"], str) and datos["version"].strip()


def test_saludo_esta_personalizado(cliente):
    datos = cliente.get("/saludo").get_json()
    assert "Mi ciudad" not in datos.get("ciudad", "")
    assert len(datos["mensaje"]) > len("Hola desde el microservicio de __NOMBRE__")
