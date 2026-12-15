"""Pruebas de la revisión diaria (RF-03, RF-04; CA-04, CA-05, CA-06, CA-10).

Las reglas se prueban sin modelo. El procedimiento de cada alerta se pide a la
cadena con el modelo simulado. Los informes se escriben en una carpeta temporal.
"""
import datetime
import json

import pytest

from servicio import cadena, revision

# Estado simulado -> puntos que DEBEN quedar en ALERTA (las fallas sembradas).
SEMBRADAS = {
    "estado_ok": set(),
    "estado_ca_caido": {"configuration_agent"},
    "estado_agente_caido": {"agentes"},
    "estado_disco_lleno": {"disco"},
    "estado_bd_alerta": {"base_datos"},
    "estado_server_abajo": {"procesos_server", "configuration_agent"},
}
HOY = datetime.datetime(2026, 12, 14, 8, 30)


@pytest.fixture(autouse=True)
def informes_temporales(tmp_path, monkeypatch):
    monkeypatch.setattr(revision, "CARPETA_INFORMES", tmp_path)
    return tmp_path


def alertas(nombre):
    puntos = revision.evaluar(revision.cargar_estado(nombre))
    return {p["punto"] for p in puntos if p["resultado"] == "ALERTA"}


# ---- reglas ----

@pytest.mark.parametrize("nombre", sorted(SEMBRADAS))
def test_cada_falla_sembrada_se_detecta_y_no_hay_alertas_falsas(nombre):
    assert alertas(nombre) == SEMBRADAS[nombre]


def test_ca10_cinco_estados_con_fallas_todas_detectadas():
    con_fallas = [n for n, f in SEMBRADAS.items() if f]
    assert len(con_fallas) >= 5
    assert all(alertas(n) == SEMBRADAS[n] for n in con_fallas)


def test_todos_los_estados_simulados_tienen_su_expectativa():
    assert {e["estado"] for e in revision.estados_disponibles()} == set(SEMBRADAS)


def test_disco_en_el_umbral_exacto_es_alerta():
    estado = revision.cargar_estado("estado_ok")
    estado["discos"][0]["uso"] = revision.UMBRAL_DISCO
    assert revision.regla_disco(estado)[0] == "ALERTA"
    estado["discos"][0]["uso"] = revision.UMBRAL_DISCO - 1
    assert revision.regla_disco(estado)[0] == "OK"


@pytest.mark.parametrize("nombre", ["../estados/estado_ok", "estado_ok.json", "ESTADO_OK", "estado_no_existe"])
def test_nombres_invalidos_o_inexistentes_no_se_leen(nombre):
    with pytest.raises(revision.EstadoNoEncontrado):
        revision.cargar_estado(nombre)


# ---- procedimiento por alerta (RF-04) ----

@pytest.mark.parametrize("punto", sorted(revision.PROCEDIMIENTOS))
def test_cada_punto_lleva_al_procedimiento_que_corresponde(punto):
    esperado, _ = revision.PROCEDIMIENTOS[punto]
    procedimiento = revision.procedimiento_para(punto, cadena.ejecutar)
    assert procedimiento["fuentes"]
    assert all(f.startswith(esperado) for f in procedimiento["fuentes"])
    assert procedimiento["pasos"].startswith("1.")


# ---- informe completo (CA-04, CA-05, CA-06) ----

def test_ca04_estado_ok_todo_ok_e_informe_guardado_con_fecha(informes_temporales):
    informe = revision.revisar("estado_ok", cadena.ejecutar, hoy=HOY)
    assert {p["resultado"] for p in informe["puntos"]} == {"OK"}
    assert informe["informe"] == "servicio/informes/revision_2026-12-14_083000_estado_ok.json"   # T-07, T-12
    guardado = json.loads((informes_temporales / "revision_2026-12-14_083000_estado_ok.json").read_text(encoding="utf-8"))
    assert guardado["estado"] == "estado_ok" and guardado["resumen"] == {"ok": 5, "alerta": 0}


def test_ca05_ca06_ca_caido_es_alerta_con_proc10():
    informe = revision.revisar("estado_ca_caido", cadena.ejecutar, hoy=HOY)
    ca = next(p for p in informe["puntos"] if p["punto"] == "configuration_agent")
    assert ca["resultado"] == "ALERTA"
    assert any("PROC-10" in f for f in ca["procedimiento"]["fuentes"])
    assert "shut_ca" in ca["procedimiento"]["pasos"]


def test_los_puntos_ok_no_llevan_procedimiento():
    informe = revision.revisar("estado_ca_caido", cadena.ejecutar, hoy=HOY)
    assert all("procedimiento" not in p for p in informe["puntos"] if p["resultado"] == "OK")


# ---- hallazgo en Docker: el contenedor usa UTC y la fecha del informe se corría ----
def test_la_fecha_del_informe_es_la_de_chile_aunque_el_reloj_este_en_utc():
    # 00:06 UTC del 15 = 21:06 del 14 en Santiago (UTC-3 en verano)
    utc = datetime.datetime(2026, 12, 15, 0, 6, tzinfo=datetime.timezone.utc)
    assert revision.ahora_local(utc).strftime("%Y-%m-%d %H:%M") == "2026-12-14 21:06"


def test_la_zona_horaria_se_puede_cambiar(monkeypatch):
    monkeypatch.setenv("ZONA_HORARIA", "UTC")
    utc = datetime.datetime(2026, 12, 15, 0, 6, tzinfo=datetime.timezone.utc)
    assert revision.ahora_local(utc).strftime("%Y-%m-%d") == "2026-12-15"


# ---- Bloque 45: hallazgo T-12 de la prueba de transferencia ----
def test_dos_revisiones_el_mismo_dia_no_se_pisan(informes_temporales):
    primera = revision.revisar("estado_ok", cadena.ejecutar, hoy=HOY)
    segunda = revision.revisar("estado_disco_lleno", cadena.ejecutar, hoy=HOY)
    otra_hora = revision.revisar("estado_ok", cadena.ejecutar, hoy=HOY.replace(hour=15))
    nombres = {primera["informe"], segunda["informe"], otra_hora["informe"]}
    assert len(nombres) == 3
    assert len(list(informes_temporales.glob("revision_*.json"))) == 3
