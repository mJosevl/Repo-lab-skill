"""Pruebas del ensayo de la demo, sin arrancar servicios."""
import json

import ensayo_demo as e


def test_un_paso_con_la_respuesta_esperada_pasa():
    paso = e.PASOS[3]
    ok, _ = e.evaluar(paso, 404, '{"codigo":"no_encontrado","mensaje":"x"}', 0.1)
    assert ok


def test_estado_distinto_texto_ausente_o_lentitud_fallan():
    paso = e.PASOS[3]
    assert "estado 500" in e.evaluar(paso, 500, '{"codigo":"no_encontrado"}', 0.1)[1]
    assert "no contiene" in e.evaluar(paso, 404, "{}", 0.1)[1]
    assert "tardo" in e.evaluar(paso, 404, '{"codigo":"no_encontrado"}', 3.0)[1]


def test_si_el_servicio_no_arranca_ningun_paso_pasa_en_vacio():
    resultados, _, _ = e.ensayar({"con_modelo": None, "sin_modelo": None})
    assert len(resultados) == len(e.PASOS)
    assert not any(ok for _, _, ok, _ in resultados)


def test_hablar_mas_de_la_cuenta_no_cabe():
    assert not e.tiempo(habla=70, servicio=0.0)[0]
    assert e.tiempo(habla=40, servicio=0.0)[0]


def test_el_teclado_cuenta():
    _, evidencia = e.tiempo(habla=0, servicio=0.0)
    assert f"{len(e.PASOS) * e.SEGUNDOS_POR_PASO} s de teclado" in evidencia


def test_lo_que_se_dice_cabe_en_la_demo():
    habla = sum(e.segundos_de_habla(p) for p in e.PASOS)
    assert e.tiempo(habla, servicio=2.0)[0]


def test_el_paso_sin_modelo_fuerza_la_clave_vacia(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "clave-de-prueba")
    entorno = e.entorno_para("sin_modelo")
    assert entorno["GEMINI_API_KEY"] == "" and entorno["MODELO"] == "real"
    assert entorno["PERMITIR_RESPALDO"] == "0"
    assert e.entorno_para("con_modelo")["MODELO"] == "simulado"


def test_el_respaldo_no_cambia_por_la_fecha_ni_la_hora():
    a = json.dumps({"fecha": "2026-12-15", "hora": "20:10:00", "estado": "estado_ok",
                    "informe": "servicio/informes/revision_2026-12-15_201000_estado_ok.json"})
    b = a.replace("20:10:00", "21:00:00").replace("201000", "210000")
    assert e.estable(a) == e.estable(b)


def test_la_huella_cambia_si_cambia_una_respuesta():
    assert e.huella([[200, "a"]]) != e.huella([[200, "b"]])


def test_cada_paso_tiene_lo_necesario():
    for paso in e.PASOS:
        assert {"id", "titulo", "dices", "servidor", "peticion", "estado", "contiene"} <= set(paso)
        assert paso["servidor"] in e.PUERTOS
