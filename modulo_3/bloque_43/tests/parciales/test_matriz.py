"""Pruebas del propio ejecutor de la matriz: sin red ni servicio."""
from types import SimpleNamespace

from modulo_3.bloque_43.ejecutar_matriz import huella, motivos_de_falla


def respuesta(estado, texto, datos=None):
    def json():
        if datos is None:
            raise ValueError("no es JSON")
        return datos

    return SimpleNamespace(status_code=estado, text=texto, json=json)


def test_cumple_cuando_estado_y_contenido_coinciden():
    esperado = {"estado": 200, "contiene": ["shut_ca"]}
    assert motivos_de_falla(esperado, respuesta(200, "shut_ca")) == []


def test_avisa_del_estado_distinto():
    esperado = {"estado": 422, "contiene": ["estado"]}
    r = respuesta(200, "estado")
    assert motivos_de_falla(esperado, r) == [
        "estado 200, se esperaba 422"
    ]


def test_avisa_de_lo_que_falta_y_de_lo_que_sobra():
    esperado = {"estado": 200, "contiene": ["a"],
                "no_contiene": ["b"]}
    motivos = motivos_de_falla(esperado, respuesta(200, "b"))
    assert motivos == ["falta 'a'", "no debia aparecer 'b'"]


def test_compara_las_fuentes_cuando_se_piden():
    esperado = {"estado": 200, "fuentes": []}
    datos = {"fuentes": ["PROC-10_reinicio_servicios_em.md#3"]}
    r = respuesta(200, "", datos)
    assert motivos_de_falla(esperado, r) == [
        "fuentes ['PROC-10_reinicio_servicios_em.md#3'], se esperaba []"
    ]


def test_compara_procedimientos_por_prefijo():
    esperado = {"estado": 200, "procedimientos": ["PROC-10"]}
    bien = {"fuentes": ["PROC-10_a.md#3", "PROC-10_a.md#4"]}
    mal = {"fuentes": ["PROC-12_b.md#2"]}
    assert motivos_de_falla(esperado, respuesta(200, "", bien)) == []
    assert motivos_de_falla(esperado, respuesta(200, "", mal)) == [
        "procedimientos ['PROC-12'], se esperaba ['PROC-10']"
    ]


def test_contrato_los_motivos_son_una_lista_de_textos():
    esperado = {"estado": 200, "contiene": ["x"], "fuentes": []}
    sin_fuentes = {"fuentes": []}
    for r in (respuesta(500, ""), respuesta(200, "x", sin_fuentes)):
        motivos = motivos_de_falla(esperado, r)
        assert isinstance(motivos, list)
        assert all(isinstance(m, str) for m in motivos)


def test_la_huella_cambia_si_cambia_un_escenario():
    uno = [{"id": "MP-01", "esperado": {"estado": 200}}]
    otro = [{"id": "MP-01", "esperado": {"estado": 201}}]
    assert huella(uno) == huella(list(uno))
    assert huella(uno) != huella(otro)
