"""Pruebas del verificador de la ficha y de la medición de CA-09."""
import evaluacion_recuperacion as ev
import verificar_ficha_completa as vf

TEXTO = vf.FICHA.read_text(encoding="utf-8")


def test_la_ficha_del_proyecto_esta_completa():
    for regla in (vf.secciones, vf.imprescindibles_con_criterio,
                  vf.criterios_apuntan_a_requisitos, vf.hitos_coherentes, vf.archivos_citados):
        ok, evidencia = regla(TEXTO)
        assert ok, evidencia


def test_un_criterio_sobre_un_requisito_inexistente_falla():
    ok, evidencia = vf.criterios_apuntan_a_requisitos(TEXTO.replace("- CA-01 (RF-01)", "- CA-01 (RF-99)"))
    assert not ok and "RF-99" in evidencia


def test_un_archivo_citado_que_no_existe_falla():
    ok, evidencia = vf.archivos_citados(TEXTO + "\nVer docs/no_existe.md")
    assert not ok and "docs/no_existe.md" in evidencia


def test_las_preguntas_de_ca09_son_las_del_gate_2():
    assert len(ev.CASOS) == 37


def test_limitacion_lim_06_fija_el_recall_de_hoy():
    """Si la recuperación cambia, esta prueba falla y obliga a actualizar LIM-06,
    la ficha (CA-09), el guion y el README con la cifra nueva."""
    filas = ev.evaluar()
    assert sum(f[3] for f in filas) == 30
    assert round(ev.recall(filas), 2) == 0.81
    fallidas = {f[0] for f in filas if not f[3]}
    assert "El agente aparece como Unavailable, ¿qué hago?" in fallidas


def test_una_pregunta_sin_procedimiento_acierta_si_no_recupera_nada():
    caso = {"pregunta": "¿Cuál es la contraseña del servidor de producción?", "ids_relevantes": set()}
    assert ev.evaluar([caso])[0][3]
