"""Pruebas del verificador de decisiones y limitaciones."""
import verificar_decisiones as v


def test_las_decisiones_se_leen_con_sus_campos():
    decisiones = v.leer_decisiones()
    assert decisiones["D-05"]["Estado"] == "vigente"
    assert "LIM-01" in decisiones["D-05"]["Costo"]


def test_una_decision_sin_costo_no_pasa():
    decisiones = {
        f"D-0{i}": {"Estado": "vigente", "Contexto": "x", "Decisión": "x",
                    "Alternativas descartadas": "x"}
        for i in range(1, 6)
    }
    ok, evidencia = v.decisiones_completas(decisiones)
    assert not ok and "Costo" in evidencia


def test_las_limitaciones_se_leen_de_la_tabla():
    filas = v.leer_limitaciones()
    assert filas["LIM-01"]["riesgo"] == "R-09" and filas["LIM-05"]["riesgo"] == "R-10"
    assert filas["LIM-01"]["origen"] == "matriz_pruebas:MP-14, transferencia:T-06, transferencia:T-11"


def test_toda_limitacion_declarada_esta_registrada():
    ok, evidencia = v.limitaciones_completas(v.leer_limitaciones())
    assert ok, evidencia


def test_una_limitacion_declarada_y_no_registrada_se_nombra():
    filas = v.leer_limitaciones()
    filas.pop("LIM-02")
    ok, evidencia = v.limitaciones_completas(filas)
    assert not ok and "ataques:A-07" in evidencia


def test_un_id_dentro_de_otra_palabra_no_cuenta_como_decision():
    assert v.ID_D.findall("Procedimiento PROC-10, pedido PED-1001 y D-03.") == ["D-03"]


def test_el_riesgo_debe_listar_los_origenes_de_la_limitacion(monkeypatch):
    sin_limite = [dict(r, limites=[]) if r["id"] == "R-09" else r for r in v.riesgos.RIESGOS]
    monkeypatch.setattr(v.riesgos, "RIESGOS", sin_limite)
    ok, evidencia = v.limitaciones_utiles(v.leer_limitaciones())
    assert not ok and "R-09 no lista MP-14" in evidencia


def test_una_observacion_de_producto_sin_fila_se_nombra(monkeypatch):
    obs = {"id": "T-01", "pasada": 1, "causa": "producto", "ref": "LIM-09", "estado": "declarada"}
    monkeypatch.setattr(v.transferencia, "OBSERVACIONES", [obs])
    ok, evidencia = v.transferencia_registrada(v.leer_limitaciones())
    assert not ok and "LIM-09 no existe" in evidencia
