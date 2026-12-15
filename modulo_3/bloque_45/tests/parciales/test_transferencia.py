"""Pruebas del registro y del verificador de la prueba de transferencia.

Usan datos construidos aquí (monkeypatch), no observaciones del registro real:
el registro solo se llena después de una sesión con una persona.
"""
import registrar_transferencia as reg
import transferencia as t
import verificar_transferencia as v

PASADAS = [
    {"numero": 1, "minutos": 34, "preguntas_al_autor": 1, "llego_a_respuesta": True},
    {"numero": 2, "minutos": 19, "preguntas_al_autor": 0, "llego_a_respuesta": True},
]
OBS = [
    {"id": "T-01", "pasada": 1, "momento": "usar la API", "que_paso": "x", "pregunto": True,
     "causa": "documentacion", "arreglo": "x",
     "verificacion": ("README.md", "nexo_desk"), "estado": "resuelta"},
    {"id": "T-02", "pasada": 1, "momento": "preguntar", "que_paso": "x", "pregunto": False,
     "causa": "producto", "arreglo": "x", "ref": "LIM-01", "estado": "declarada"},
]


def con_datos(monkeypatch, pasadas=PASADAS, obs=OBS):
    monkeypatch.setattr(t, "PASADAS", pasadas)
    monkeypatch.setattr(t, "OBSERVACIONES", obs)
    monkeypatch.setattr(t, "LECTOR", "persona de prueba")


def test_la_meta_exige_tiempo_y_cero_preguntas():
    buena = {"llego_a_respuesta": True, "minutos": 30, "preguntas_al_autor": 0}
    assert reg.cumple(buena)
    assert not reg.cumple({**buena, "minutos": 31})
    assert not reg.cumple({**buena, "preguntas_al_autor": 1})
    assert not reg.cumple({**buena, "llego_a_respuesta": False})


def test_sin_sesion_el_verificador_lo_dice(monkeypatch):
    con_datos(monkeypatch, [], [])
    assert v.meta_cumplida() == (False, "todavia no hay pasadas")
    assert not v.estructura()[0]


def test_datos_coherentes_pasan(monkeypatch):
    con_datos(monkeypatch)
    for regla in (v.estructura, v.meta_cumplida, v.preguntas_coherentes,
                  v.arreglos_aplicados, v.productos_declarados):
        ok, evidencia = regla()
        assert ok, evidencia


def test_una_pregunta_de_mas_se_detecta(monkeypatch):
    con_datos(monkeypatch, [dict(PASADAS[0], preguntas_al_autor=5), PASADAS[1]])
    ok, evidencia = v.preguntas_coherentes()
    assert not ok and "pasada 1" in evidencia


def test_un_arreglo_que_no_esta_en_el_documento_se_detecta(monkeypatch):
    con_datos(monkeypatch, obs=[dict(OBS[0], verificacion=("README.md", "frase que no esta"))])
    ok, evidencia = v.arreglos_aplicados()
    assert not ok and "T-01" in evidencia


def test_un_producto_sin_limitacion_no_pasa(monkeypatch):
    con_datos(monkeypatch, obs=[dict(OBS[1], ref="pendiente")])
    ok, evidencia = v.productos_declarados()
    assert not ok and "T-02" in evidencia


def test_la_huella_cambia_si_cambia_una_observacion(monkeypatch):
    con_datos(monkeypatch)
    antes = reg.huella()
    monkeypatch.setattr(t, "OBSERVACIONES", [dict(OBS[0], que_paso="otra cosa")])
    assert reg.huella() != antes


def test_un_defecto_corregido_necesita_una_prueba_en_tests(monkeypatch):
    corregido = {"id": "T-03", "pasada": 1, "momento": "x", "que_paso": "x", "pregunto": False,
                 "causa": "producto", "arreglo": "x", "estado": "resuelta",
                 "verificacion": ("README.md", "nexo_desk")}
    con_datos(monkeypatch, obs=[corregido])
    ok, evidencia = v.productos_declarados()
    assert not ok and "sin una prueba en tests/" in evidencia
    con_datos(monkeypatch, obs=[dict(corregido, verificacion=(
        "tests/parciales/test_cadena.py", "def test_toda_respuesta_con_pasos_termina_con_cuando_escalar"))])
    assert v.productos_declarados()[0] and v.arreglos_aplicados()[0]
