from modulo_3.bloque_43.servicio.logica import procedimiento


def test_procedimiento_existente_trae_su_titulo():
    datos = procedimiento("PROC-10")
    assert datos["id"] == "PROC-10"
    assert "microservicios" in datos["titulo"]
    assert datos["archivo"] == "PROC-10_reinicio_servicios_em.md"


def test_otro_procedimiento_existente():
    assert procedimiento("PROC-12")["archivo"] == "PROC-12_salud_del_server.md"


def test_procedimiento_inexistente_devuelve_none():
    assert procedimiento("PROC-99") is None


def test_no_corrige_identificadores_mal_escritos():
    assert procedimiento("proc-10") is None


def test_contrato_es_un_diccionario_de_textos_o_none():
    for proc_id in ("PROC-01", "PROC-10", "PROC-99"):
        datos = procedimiento(proc_id)
        assert datos is None or (
            set(datos) == {"id", "titulo", "archivo"}
            and all(isinstance(v, str) for v in datos.values())
        )
