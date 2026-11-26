"""Pruebas del Bloque 30: sin API."""
import pytest

from costos import costo_total, estimar_costo_de_etiquetar
from decision import armar_respuestas, generar_documento, recomendar_estrategia, sensibilidad
from medir_formato import cumple_formato

BASE = {"informacion_cambia_seguido": False, "problema_de_formato_o_tono": True,
        "dataset_grande_y_de_calidad": True, "presupuesto_limitado_o_iterar_rapido": False,
        "necesita_multiples_variantes": False}


def medicion(libre, estructurado):
    return {"fecha": "2026-11-26", "modelo": "x",
            "modos": {"libre": {"fallas": libre}, "estructurado": {"fallas": estructurado}}}


def test_empate_se_reporta():
    puntos, ganadoras = recomendar_estrategia(BASE)
    assert ganadoras == ["Fine-tuning completo", "PEFT"]


def test_string_en_vez_de_bool_falla():
    with pytest.raises(TypeError):
        recomendar_estrategia(dict(BASE, informacion_cambia_seguido="si"))


def test_sensibilidad_del_caso_empatado_todo_cambia():
    assert all("CAMBIA" in linea for linea in sensibilidad(BASE))


def test_costos_de_la_leccion():
    assert estimar_costo_de_etiquetar(500, 4, 20) == pytest.approx((33.333, 666.667), rel=1e-3)
    assert costo_total(500)["horas"] == pytest.approx(36.67)


def test_nexo_desk_con_formato_malo_recomienda_peft():
    respuestas, _ = armar_respuestas(fallas=7)
    assert recomendar_estrategia(respuestas)[1] == ["PEFT"]


def test_nexo_desk_con_formato_bueno_recomienda_rag():
    respuestas, _ = armar_respuestas(fallas=0)
    assert recomendar_estrategia(respuestas)[1] == ["RAG"]


@pytest.mark.parametrize("libre, estr, frase", [
    (7, 5, "Elijo PEFT"), (7, 0, "No personalizo el modelo por ahora"), (1, 0, "nexo_desk sigue con RAG")])
def test_documento_tiene_4_secciones_y_decide_segun_evidencia(libre, estr, frase):
    doc = generar_documento(medicion(libre, estr))
    for n in range(1, 5):
        assert f"## {n}." in doc
    assert frase in doc
    assert "Faltan **48**" in doc


@pytest.mark.parametrize("texto, ok", [
    ('{"area": "soporte", "prioridad": "alta", "requiere_aprobacion": true}', True),
    ('```json\n{"area": "soporte"}\n```', False),
    ('{"area": "Soporte", "prioridad": "alta", "requiere_aprobacion": true}', False),
    ('{"area": "soporte", "prioridad": "alta"}', False),
])
def test_cumple_formato(texto, ok):
    assert cumple_formato(texto)[0] is ok