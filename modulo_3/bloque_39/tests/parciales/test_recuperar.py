from servicio.cadena import recuperar

MICROSERVICIOS = "Se cayeron los microservicios del Control-M/Server, ¿qué hago?"


def test_microservicios_trae_el_procedimiento_del_ca():
    fragmentos = recuperar(MICROSERVICIOS)
    assert fragmentos
    assert all(f["fuente"].startswith("PROC-10") for f in fragmentos)
    assert any("shut_ca" in f["texto"] for f in fragmentos)


def test_base_de_datos_trae_la_salud_del_server():
    fragmentos = recuperar("¿Cómo reviso el estado de la base de datos del Control-M/Server?")
    assert any("ctmdbcheck" in f["texto"] for f in fragmentos)


def test_pregunta_fuera_del_corpus_no_trae_nada():
    assert recuperar("¿Cómo configuro una impresora en Windows?") == []


def test_no_distingue_mayusculas_ni_tildes():
    assert recuperar(MICROSERVICIOS.upper()) == recuperar(MICROSERVICIOS)


def test_contrato_cada_fragmento_tiene_fuente_y_texto():
    for pregunta in (MICROSERVICIOS, "¿Cómo veo el espacio en disco?", "receta de pan"):
        for fragmento in recuperar(pregunta):
            assert set(fragmento) == {"fuente", "texto"}
            assert all(isinstance(v, str) and v for v in fragmento.values())
