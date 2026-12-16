"""Pruebas del verificador del Gate 3: funciones puras con resultados inventados."""
from pathlib import Path

import rubrica_gate3 as r
import verificar_gate3 as g


def perfectos():
    return {f: (5, 5) for f in g.FUENTES}


def test_los_pesos_suman_cien():
    assert sum(c["peso"] for c in r.CRITERIOS) == 100


def test_toda_fuente_de_la_rubrica_tiene_comando_y_viceversa():
    usadas = {f for c in r.CRITERIOS for f in c["fuentes"]}
    usadas |= {f for nc in r.NO_COMPENSABLES for f in nc["fuentes"]}
    assert usadas == set(g.FUENTES)


def test_cada_comando_apunta_a_un_archivo_que_existe():
    for orden, _ in g.FUENTES.values():
        archivos = [a for a in orden[1:] if a.endswith(".py")]
        for a in archivos:
            assert Path(a).is_file(), a


def test_todo_perfecto_sin_docker_es_provisional():
    resultados = {f: v for f, (v) in perfectos().items() if not g.FUENTES[f][1]}
    puntaje = sum(p for _, p, _ in g.puntuar(resultados))
    omitidas = [f for f in g.FUENTES if g.FUENTES[f][1]]
    assert puntaje == 100
    assert g.decidir(puntaje, g.no_compensables_que_fallan(resultados), omitidas)[0] == "PROVISIONAL"


def test_una_fuente_a_medias_resta_solo_su_parte():
    resultados = perfectos()
    resultados["readme"] = (4, 8)
    por_id = {c["id"]: p for c, p, _ in g.puntuar(resultados)}
    assert por_id["C7"] == 5 * (0.5 + 1) / 2
    assert por_id["C1"] == 10


def test_un_criterio_sin_evidencia_vale_cero():
    resultados = {f: v for f, v in perfectos().items() if f not in ("readme", "transferencia")}
    por_id = {c["id"]: p for c, p, _ in g.puntuar(resultados)}
    assert por_id["C7"] == 0


def test_un_secreto_expuesto_no_se_compensa_con_el_resto():
    resultados = perfectos()
    resultados["secretos"] = (4, 5)
    fallan = g.no_compensables_que_fallan(resultados)
    assert [nc["id"] for nc, _ in fallan] == ["NC-4"]
    assert g.decidir(95.0, fallan, [])[0] == "NO APRUEBA"


def test_sin_evidencia_de_un_no_compensable_tambien_falla():
    resultados = perfectos()
    del resultados["secretos"]
    fallan = g.no_compensables_que_fallan(resultados)
    assert "sin evidencia" in fallan[0][1]
    assert "NC-3" not in [nc["id"] for nc, _ in fallan]
    assert [i for i, _ in g.confirma_el_evaluador()] == ["NC-3", "NC-4"]


def test_llegar_al_umbral_no_basta_si_cae_un_no_compensable():
    resultados = perfectos()
    resultados["servicio"] = (14, 15)
    fallan = g.no_compensables_que_fallan(resultados)
    assert g.decidir(65.0, fallan, [])[0] == "NO APRUEBA"


def test_la_nota_sigue_la_escala_del_programa():
    assert g.nota(60) == 4.0 and g.nota(100) == 7.0 and g.nota(0) == 1.0
    assert round(g.nota(80), 1) == 5.5


def test_leer_cifras_de_cada_forma_de_salida():
    assert g.leer_cifras("x\n7 de 7 comprobaciones cumplidas\n", 0) == (7, 7)
    assert g.leer_cifras("7 de 7 comprobaciones cumplidas", 1) == (7, 8)
    assert g.leer_cifras("199 passed, 3 skipped", 0, es_pytest=True) == (199, 199)
    assert g.leer_cifras("2 failed, 197 passed", 1, es_pytest=True) == (197, 199)
    assert g.leer_cifras("al dia", 0) == (1, 1) and g.leer_cifras("viejo", 1) == (0, 1)


def test_la_primera_causa_junta_las_lineas_con_sangria():
    salida = "PASA  A -> x\nFALLA GUION-5 cifras -> dice 1 pruebas\n      y hay 2\n\n8 de 9"
    assert g.primera_causa(salida, 1) == "GUION-5 cifras -> dice 1 pruebas y hay 2"


def test_el_informe_dice_lo_que_no_demuestra():
    resultados = perfectos()
    filas = g.puntuar(resultados)
    texto = g.informe("con Docker", resultados, filas, 100.0, [], ("APRUEBA", ""))
    assert "## Lo que este informe no demuestra" in texto
    assert "agentes de IA" in texto
