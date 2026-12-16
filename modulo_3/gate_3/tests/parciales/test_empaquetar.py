from servicio.cadena import CIERRE, NO_TENGO, SIN_CONTEXTO, empaquetar

FRAGMENTOS = [
    {"fuente": "PROC-10#3", "texto": "a"},
    {"fuente": "PROC-10#3", "texto": "b"},
    {"fuente": "PROC-10#4", "texto": "c"},
]


def test_devuelve_el_texto_y_las_fuentes():
    texto, fuentes = empaquetar("1. Paso", FRAGMENTOS)
    assert texto == f"1. Paso\n{CIERRE}"
    assert fuentes == ["PROC-10#3", "PROC-10#4"]


def test_no_repite_fuentes():
    _, fuentes = empaquetar("1. Paso", FRAGMENTOS)
    assert len(fuentes) == len(set(fuentes))


def test_sin_procedimiento_las_fuentes_van_vacias():
    assert empaquetar(f"{NO_TENGO}.", FRAGMENTOS) == (SIN_CONTEXTO, [])


def test_no_agrega_el_cierre_si_ya_dice_cuando_escalar():
    texto, _ = empaquetar("1. Paso\n2. Si no responde, escala a tu supervisor.", FRAGMENTOS)
    assert CIERRE not in texto


def test_sin_fragmentos_no_hay_fuentes():
    assert empaquetar("1. Paso", []) == ("1. Paso", [])


def test_contrato_las_fuentes_son_una_lista_de_textos():
    for texto in ("1. Paso", f"{NO_TENGO}."):
        salida_texto, fuentes = empaquetar(texto, FRAGMENTOS)
        assert isinstance(salida_texto, str)
        assert isinstance(fuentes, list) and all(isinstance(f, str) for f in fuentes)
