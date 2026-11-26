"""Pruebas del Bloque 29: sin API."""
from google.genai import types

from dataset_tuning import (
    armar_config,
    chequear_balance,
    construir_examples,
    ejemplos_raw,
    validar_dataset,
)


def test_al_menos_10_ejemplos_y_mas_de_una_categoria():
    assert len(ejemplos_raw) >= 10
    assert len(chequear_balance(ejemplos_raw, "area")) > 1


def test_dataset_valido():
    assert validar_dataset(construir_examples(ejemplos_raw)) == []


def test_balance_por_area_sin_dominancia():
    balance = chequear_balance(ejemplos_raw, "area")
    assert max(balance.values()) / min(balance.values()) <= 2


def test_detecta_clave_faltante_y_duplicado():
    examples = construir_examples(ejemplos_raw)
    rotos = examples + [
        types.TuningExample(text_input=ejemplos_raw[0][0], output='{"area": "soporte"}'),
    ]
    problemas = validar_dataset(rotos)
    assert any("duplicado" in p for p in problemas)
    assert any('"prioridad"' in p for p in problemas)


def test_detecta_json_invalido_y_comillas_simples():
    rotos = [types.TuningExample(text_input="x", output="{'area': 'soporte'}")]
    assert validar_dataset(rotos) == ["ejemplo 0: output no es JSON valido"]


def test_detecta_valor_fuera_de_catalogo():
    rotos = [types.TuningExample(
        text_input="x",
        output='{"area": "Soporte", "prioridad": "alta", "requiere_aprobacion": false}')]
    assert validar_dataset(rotos) == ["ejemplo 0: valor invalido en \"area\": 'Soporte'"]


def test_config_es_peft():
    assert armar_config().tuning_mode == types.TuningMode.TUNING_MODE_PEFT_ADAPTER