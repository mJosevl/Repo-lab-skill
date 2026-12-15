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


# ---- Bloque 40, iteración 1: "uso" no debe decidir el procedimiento ----
def test_shell_en_aix_trae_el_procedimiento_de_shell():
    fragmentos = recuperar("¿Qué shell uso en AIX?")
    assert fragmentos
    assert all(f["fuente"].startswith("PROC-06") for f in fragmentos)


# ---- Bloque 40, iteración 2: agente desconectado no es el CA del server ----
def test_agente_desconectado_trae_el_procedimiento_del_agente():
    fragmentos = recuperar("Un agente aparece desconectado, ¿qué reviso?")
    assert fragmentos
    assert all(f["fuente"].startswith("PROC-02") for f in fragmentos)


# ---- Bloque 40, iteración 3: sin pasos numerados, no saltarse el comando clave ----
def test_espacio_en_disco_incluye_el_comando_df():
    fragmentos = recuperar("¿Cómo reviso el espacio en disco de un agente?")
    assert any("df -h" in f["texto"] for f in fragmentos)


# ---- Bloque 40, iteración 5: el aviso de contenido de ejemplo no borra el primer paso ----
def test_agente_unavailable_incluye_el_primer_paso():
    fragmentos = recuperar("El agente quedó Unavailable, ¿qué reviso primero?")
    assert all(f["fuente"].startswith("PROC-02") for f in fragmentos)
    assert "conectividad" in fragmentos[0]["texto"]
    assert not any("Contenido de ejemplo" in f["texto"] for f in fragmentos)


# ---- Bloque 40, iteración 6: el cierre de escalamiento llega en la respuesta ----
def test_microservicios_termina_con_escalar():
    fragmentos = recuperar(MICROSERVICIOS)
    assert "escala con tu supervisor" in fragmentos[-1]["texto"]


def test_estado_de_agentes_termina_con_escalar():
    fragmentos = recuperar("¿Cómo veo el estado de todos los agentes desde el server?")
    assert "escala con tu supervisor" in fragmentos[-1]["texto"]


# ---- Bloque 45: fija lo que hoy hace la limitación LIM-01 (docs/limitaciones.md) ----
def test_limitacion_lim_01_no_distingue_el_tema():
    """Si alguien mejora la recuperación, esta prueba falla y obliga a
    actualizar LIM-01, R-09 y el escenario MP-14."""
    fragmentos = recuperar("¿Cómo reinicio el servidor de base de datos Oracle?")
    assert fragmentos and all(f["fuente"].startswith("PROC-12") for f in fragmentos)
