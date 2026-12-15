from modulo_3.bloque_43.servicio.cadena import AVISO, NO_TENGO, ModeloSimulado, construir_prompt

modelo = ModeloSimulado()
PROMPT = construir_prompt("¿Qué hago?", [
    {"fuente": "a#1", "texto": "Revisa el estado del CA con show_ca."},
    {"fuente": "a#2", "texto": "Baja el CA con shut_ca."},
    {"fuente": "a#3", "texto": "Levántalo con start_ca."},
])


def test_responde_con_pasos_numerados_del_contexto():
    texto = modelo.generar(PROMPT)
    assert "1. Revisa el estado del CA con show_ca." in texto
    assert "3. Levántalo con start_ca." in texto


def test_avisa_al_supervisor_antes_del_primer_paso_de_riesgo():
    lineas = modelo.generar(PROMPT).splitlines()
    assert lineas.index(AVISO) == lineas.index("2. Baja el CA con shut_ca.") - 1
    assert lineas.count(AVISO) == 1


def test_sin_contexto_dice_que_no_tiene_el_procedimiento():
    assert modelo.generar(construir_prompt("x", [])).startswith(NO_TENGO)


def test_contrato_devuelve_un_texto():
    for prompt in (PROMPT, construir_prompt("x", [])):
        assert isinstance(modelo.generar(prompt), str)
