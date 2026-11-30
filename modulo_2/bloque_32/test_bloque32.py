"""Pruebas del Bloque 32: sin API."""
import pytest

from grafo_supervision import construir_app, resolver, solicitar
from matriz_riesgos import (
    categoria_riesgo,
    esta_en_el_limite,
    evaluar,
    mis_riesgos,
    puntaje_riesgo,
    sin_supervision,
)
from registro_prompts import NOMBRE, RegistroDePrompts, diff_prompts, registro_nexo_desk


@pytest.fixture
def registro(tmp_path):
    return registro_nexo_desk(tmp_path / "r.json")


# --- Paso 1 ---
def test_tres_versiones_con_huellas_distintas(registro):
    huellas = [v["huella"] for v in registro.versiones]
    assert len(huellas) == 3 and len(set(huellas)) == 3
    assert registro.ultima(NOMBRE)["huella"] == huellas[-1]


def test_registrar_dos_veces_no_duplica_y_persiste(tmp_path):
    archivo = tmp_path / "r.json"
    registro_nexo_desk(archivo)
    assert len(registro_nexo_desk(archivo).versiones) == 3


def test_buscar_por_huella(registro):
    v = registro.versiones[0]
    assert registro.buscar(v["huella"])["texto"] == v["texto"]


def test_diff_muestra_la_instruccion_agregada(registro):
    v2, v3 = registro.versiones[-2:]
    agregadas = " ".join(l[1:] for l in diff_prompts(v2["texto"], v3["texto"]) if l.startswith("+"))
    assert "aprobación" in agregadas and "reveles" in agregadas


# --- Paso 2 ---
@pytest.fixture
def pendiente(registro):
    app = construir_app()
    v2, v3 = registro.versiones[-2:]
    return app, solicitar(app, v2, v3), v2, v3


def test_queda_interrumpido_con_diff(pendiente):
    app, config, _, v3 = pendiente
    snap = app.get_state(config)
    assert snap.next == ("supervisar",)
    assert snap.interrupts[0].value["huella_propuesta"] == v3["huella"]
    assert snap.interrupts[0].value["diff"]


def test_aprobar_activa_la_nueva(pendiente):
    app, config, _, v3 = pendiente
    assert resolver(app, config, True, v3["huella"])["activa"] == v3["huella"]


def test_rechazar_mantiene_la_anterior(pendiente):
    app, config, v2, v3 = pendiente
    assert resolver(app, config, False, v3["huella"])["activa"] == v2["huella"]


def test_no_se_aprueba_dos_veces_ni_otra_version_ni_texto(pendiente):
    app, config, _, v3 = pendiente
    with pytest.raises(TypeError):
        resolver(app, config, "no", v3["huella"])
    with pytest.raises(ValueError, match="no es la que se revisó"):
        resolver(app, config, True, "otrahuella00")
    resolver(app, config, True, v3["huella"])
    with pytest.raises(ValueError, match="pendiente"):
        resolver(app, config, True, v3["huella"])


# --- Paso 3 ---
def test_funciones_de_la_leccion():
    assert categoria_riesgo(puntaje_riesgo(4, 4)) == "CRITICO"
    assert esta_en_el_limite(4, 4) and not esta_en_el_limite(1, 1)
    with pytest.raises(ValueError):
        puntaje_riesgo("4", 4)


def test_matriz_cumple_lo_que_pide_la_actividad():
    riesgos = evaluar([dict(r) for r in mis_riesgos])
    assert len(riesgos) >= 5
    assert any(r["categoria"] in ("ALTO", "CRITICO") for r in riesgos)
    assert len({r["categoria"] for r in riesgos}) >= 3          # no todo igual "por las dudas"
    assert sum("Bloque" in r["mitigacion"] for r in riesgos) >= 2
    assert sin_supervision(riesgos) == []