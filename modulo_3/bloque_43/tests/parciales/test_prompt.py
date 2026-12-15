from modulo_3.bloque_43.servicio.cadena import NO_TENGO, construir_prompt

FRAGMENTOS = [
    {"fuente": "PROC-10#3", "texto": "Revisa el estado del CA con show_ca."},
    {"fuente": "PROC-10#4", "texto": "Baja el CA con shut_ca."},
]


def test_el_prompt_incluye_la_pregunta_y_el_contexto():
    prompt = construir_prompt("¿Qué hago?", FRAGMENTOS)
    assert "Pregunta: ¿Qué hago?" in prompt
    assert "Baja el CA con shut_ca." in prompt


def test_varios_fragmentos_van_uno_por_linea():
    prompt = construir_prompt("x", FRAGMENTOS)
    assert "- Revisa el estado del CA con show_ca.\n- Baja el CA con shut_ca." in prompt


def test_sin_fragmentos_el_contexto_queda_vacio_y_pide_decir_que_no_sabe():
    prompt = construir_prompt("x", [])
    assert "Contexto:\n\nPregunta: x" in prompt
    assert NO_TENGO in prompt


def test_contrato_el_prompt_es_un_texto():
    for fragmentos in (FRAGMENTOS, []):
        assert isinstance(construir_prompt("x", fragmentos), str)
