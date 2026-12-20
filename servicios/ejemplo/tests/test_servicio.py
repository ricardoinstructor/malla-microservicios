"""Pruebas del microservicio de ejemplo."""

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
    assert METADATA["alumno"] == "ejemplo"
    assert METADATA["servicio"] == "api-ejemplo"
    assert METADATA["puerto"] == 8000


def test_health(cliente):
    respuesta = cliente.get("/health")
    assert respuesta.status_code == 200
    datos = respuesta.get_json()
    assert datos["status"] == "ok"
    assert datos["alumno"] == "ejemplo"
    assert datos["servicio"] == "api-ejemplo"


def test_saludo_cumple_contrato(cliente):
    respuesta = cliente.get("/saludo")
    assert respuesta.status_code == 200
    datos = respuesta.get_json()
    assert datos["alumno"] == "ejemplo"
    assert datos["nombre"] == "Servicio de ejemplo"
    assert datos["servicio"] == "api-ejemplo"
    assert isinstance(datos["mensaje"], str) and datos["mensaje"].strip()
    assert isinstance(datos["version"], str) and datos["version"].strip()
    assert datos["ciudad"] == "Madrid"
