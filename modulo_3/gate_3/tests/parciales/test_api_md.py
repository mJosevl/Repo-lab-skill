"""Pruebas del generador de docs/api.md."""
import generar_api_md as g


def test_curl_de_un_get():
    assert g.curl({"metodo": "GET", "ruta": "/salud"}) == "curl -s http://127.0.0.1:8000/salud"


def test_curl_de_un_post_lleva_cabecera_y_cuerpo():
    orden = g.curl({"metodo": "POST", "ruta": "/consultas", "json": {"a": "é"}})
    assert "Content-Type: application/json" in orden
    assert "'{\"a\": \"é\"}'" in orden


def test_la_linea_de_python_no_lleva_comillas_dobles_dentro():
    linea = g.python_de({"metodo": "POST", "ruta": "/consultas", "json": {"pregunta": "¿qué?"}})
    assert linea.startswith('python -c "') and linea.endswith('"')
    assert '"' not in linea[len('python -c "'):-1]


def test_regla_resume_longitud_y_formato():
    assert g.regla({"minLength": 3, "maxLength": 500}) == "3 a 500 caracteres"
    assert "PROC" in g.regla({"pattern": "^PROC-\\d{2}$"})
    assert g.regla({}) == "sin restriccion"


def test_los_procedimientos_se_documentan_bajo_su_plantilla():
    assert g.ruta_de("/procedimientos/PROC-06") == "/procedimientos/{proc_id}"
    assert g.ruta_de("/salud") == "/salud"


def test_fecha_hora_e_informe_se_normalizan():
    cuerpo = {"fecha": "2026-12-15", "hora": "21:06:00", "informe": "informes/x.json",
              "puntos": [{"fecha": "otra"}], "estado": "estado_ok"}
    assert g.normalizar(cuerpo) == {
        "fecha": "AAAA-MM-DD", "hora": "HH:MM:SS",
        "informe": "servicio/informes/revision_AAAA-MM-DD_HHMMSS_<estado>.json",
        "puntos": [{"fecha": "AAAA-MM-DD"}], "estado": "estado_ok",
    }


def test_comprobar_detecta_un_documento_viejo(tmp_path, monkeypatch):
    viejo = tmp_path / "api.md"
    viejo.write_text("# otra cosa", encoding="utf-8")
    monkeypatch.setattr(g, "SALIDA", viejo)
    assert g.main(["--comprobar"]) == 1


def test_comprobar_acepta_el_documento_nuevo(tmp_path, monkeypatch):
    monkeypatch.setattr(g, "SALIDA", tmp_path / "api.md")
    assert g.main([]) == 0
    assert g.main(["--comprobar"]) == 0


def test_el_documento_no_depende_de_la_clave_ni_del_modelo_de_la_terminal(monkeypatch):
    limpio = g.documento()
    monkeypatch.setenv("GEMINI_API_KEY", "clave-de-prueba")
    monkeypatch.setenv("MODELO", "real")
    monkeypatch.setenv("PERMITIR_RESPALDO", "1")
    assert g.documento() == limpio


def test_todas_las_operaciones_tienen_ejemplos():
    assert g.sin_ejemplos(g.app.openapi()) == []


def test_una_operacion_sin_ejemplos_se_nombra(monkeypatch):
    monkeypatch.setattr(g, "EJEMPLOS", g.EJEMPLOS[:1])
    assert "POST /consultas" in g.sin_ejemplos(g.app.openapi())
