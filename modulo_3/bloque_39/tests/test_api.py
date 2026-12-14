"""Ejecuta la tabla de casos desde dentro, sin servidor.

Corre siempre en modo sin modelo: no gasta cuota de Gemini ni necesita clave.
"""
import os

os.environ["NEXO_SIN_MODELO"] = "1"

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from casos import CASOS, ejecutar_caso  # noqa: E402
from servicio.main import app  # noqa: E402

cliente = TestClient(app, raise_server_exceptions=False)


@pytest.mark.parametrize("caso", CASOS, ids=[c["id"] for c in CASOS])
def test_caso(caso):
    ok, estado, cuerpo = ejecutar_caso(cliente, caso)
    assert ok, (
        f"{caso['id']}: esperado {caso['estado']} con "
        f"{caso['contiene']!r}, obtenido {estado}: {cuerpo[:80]}"
    )
