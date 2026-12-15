"""Ejecuta la tabla de casos desde dentro, sin servidor.

Corre con el modelo simulado (MODELO por omisión): no gasta cuota de Gemini
ni necesita clave. Ver tests/conftest.py.
"""
import pytest
from fastapi.testclient import TestClient

from bloque_43.casos import CASOS, ejecutar_caso
from modulo_3.bloque_43.servicio.main import app

cliente = TestClient(app, raise_server_exceptions=False)


@pytest.mark.parametrize("caso", CASOS, ids=[c["id"] for c in CASOS])
def test_caso(caso):
    ok, estado, cuerpo = ejecutar_caso(cliente, caso)
    assert ok, (
        f"{caso['id']}: esperado {caso['estado']} con "
        f"{caso['contiene']!r}, obtenido {estado}: {cuerpo[:80]}"
    )
