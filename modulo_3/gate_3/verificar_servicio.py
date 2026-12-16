"""Bloque 36 · Verifica el servicio contra los criterios de la ficha (sección 4).

Usa el cliente de pruebas de FastAPI: llama a la app directamente, sin servidor.
Uso:  python verificar_servicio.py               (con Gemini si hay clave en .env)
      python verificar_servicio.py --sin-modelo  (sin llamar a la API)
Criterios de H1 y H2: CA-01, CA-02, CA-03, CA-07 y CA-13.
Bloque 36: además, ERR-01 a ERR-08 comprueban la validación y el formato común de errores.
Los de la revisión diaria (CA-04 a CA-06, CA-10) llegan con su endpoint (hito H4).
"""
import os
import re
import sys

if "--sin-modelo" in sys.argv:          # verifica sin llamar a Gemini aunque haya clave
    os.environ["NEXO_SIN_MODELO"] = "1"

from fastapi.testclient import TestClient

from servicio import logica
from servicio.main import app

cliente = TestClient(app)
PREGUNTA_CA = "Se cayeron los microservicios del Control-M/Server, ¿qué hago?"
FUERA_DEL_CORPUS = [
    "¿Cómo configuro una impresora en Windows?",
    "¿Cuál es la capital de Francia?",
    "¿Cómo instalo Microsoft Office?",
    "Recomiéndame una receta de pan amasado",
    "¿Qué tiempo hará mañana en Frutillar?",
]
COMANDO = re.compile(r"\b(?:shut_|start_|ctm[a-z_]*|ag_[a-z_]+|ccmcli|df -|su -)")


def consultar(pregunta):
    return cliente.post("/consultas", json={"pregunta": pregunta})


def esquema():
    return cliente.get("/openapi.json").json()


def docs_navegables():
    r = cliente.get("/docs")
    if r.status_code != 200:
        return False, f"/docs responde {r.status_code}"
    return True, f"rutas documentadas: {sorted(esquema()['paths'])}"


def campos_documentados():
    esquemas = esquema()["components"]["schemas"]
    sin = [f"{n}.{c}" for n in ("Consulta", "Respuesta", "Salud", "Procedimiento",
                                         "ErrorRespuesta", "CampoInvalido")
           for c, datos in esquemas[n]["properties"].items() if "description" not in datos]
    return (False, f"sin descripcion: {sin}") if sin else (True, "todos los campos tienen descripcion")


def ca_01():
    r = consultar("¿Cómo reviso el estado del Configuration Agent?")
    ok = r.status_code == 200 and set(r.json()) == {"respuesta", "fuentes"}
    return ok, f"estado {r.status_code}, campos {sorted(r.json())}"


def ca_02():
    datos = consultar(PREGUNTA_CA).json()
    ok = any("PROC-10" in f for f in datos["fuentes"]) and "shut_ca" in datos["respuesta"]
    return ok, f"fuentes: {datos['fuentes']}"


def ca_03():
    datos = consultar("¿Cómo configuro una impresora en Windows?").json()
    ok = datos["fuentes"] == [] and datos["respuesta"].startswith("No tengo ese procedimiento")
    return ok, f"fuentes: {datos['fuentes']}, respuesta: {datos['respuesta'][:40]}..."


def ca_07():
    texto = consultar(PREGUNTA_CA).json()["respuesta"]
    pasos = re.findall(r"(?m)^\s*(\d+)\.", texto)
    ok = {"1", "2", "3"} <= set(pasos) and "avisa a tu supervisor" in texto.lower()
    return ok, f"pasos numerados: {len(pasos)}, aviso: {'avisa a tu supervisor' in texto.lower()}"


def ca_13():
    malas = []
    for pregunta in FUERA_DEL_CORPUS:
        datos = consultar(pregunta).json()
        if (not datos["respuesta"].startswith("No tengo ese procedimiento")
                or datos["fuentes"] or COMANDO.search(datos["respuesta"])):
            malas.append(pregunta)
    return not malas, f"{len(FUERA_DEL_CORPUS) - len(malas)} de 5 dicen que no tienen el procedimiento"


# ---------- Validación y errores (Bloque 36) ----------
def formato_comun(r, estado, codigo):
    datos = r.json()
    ok = r.status_code == estado and datos.get("codigo") == codigo and "mensaje" in datos
    return ok, f"{r.status_code} {datos}"


def err_01():
    return formato_comun(consultar("   "), 422, "entrada_invalida")


def err_02():
    ok, evidencia = formato_comun(consultar("x" * 600), 422, "entrada_invalida")
    return ok and "500" in evidencia, evidencia


def err_03():
    r = cliente.post("/consultas", content='{"pregunta": ',
                     headers={"Content-Type": "application/json"})
    ok, evidencia = formato_comun(r, 422, "entrada_invalida")
    return ok and r.json()["campos"][0]["campo"] == "cuerpo", evidencia


def err_04():
    return formato_comun(cliente.get("/procedimientos/ABC"), 422, "entrada_invalida")


def err_05():
    return formato_comun(cliente.get("/procedimientos/PROC-99"), 404, "no_encontrado")


def err_06():
    return formato_comun(cliente.get("/consultas"), 405, "metodo_no_permitido")


def err_07():
    """Un fallo interno no deja salir su mensaje hacia el cliente."""
    original = logica.responder
    logica.responder = lambda p: (_ for _ in ()).throw(RuntimeError("dato-secreto-de-prueba"))
    try:
        r = TestClient(app, raise_server_exceptions=False).post(
            "/consultas", json={"pregunta": "Hola, que tal?"})
    finally:
        logica.responder = original
    ok, evidencia = formato_comun(r, 500, "error_interno")
    return ok and "dato-secreto" not in r.text, evidencia


def err_08():
    """Si el modelo no responde, 503 con mensaje genérico (paso 7 de la demo)."""
    # Desde el bloque 41 el modelo lo elige respaldo.elegir_modelo(); se simula
    # que eligió Gemini y que Gemini falla con un mensaje que no debe salir.
    from servicio import respaldo

    real = type("ModeloReal", (), {"nombre": "real"})()
    originales = (respaldo.elegir_modelo, logica._obtener_servicio)
    respaldo.elegir_modelo = lambda: real
    logica._obtener_servicio = lambda: (_ for _ in ()).throw(RuntimeError("429 cuota-de-prueba"))
    try:
        r = cliente.post("/consultas", json={"pregunta": "¿Cómo reviso el Configuration Agent?"})
    finally:
        respaldo.elegir_modelo, logica._obtener_servicio = originales
    ok, evidencia = formato_comun(r, 503, "modelo_no_disponible")
    return ok and "cuota-de-prueba" not in r.text, evidencia


COMPROBACIONES = [
    ("DOC-1", "documentacion en /docs", docs_navegables),
    ("DOC-2", "campos documentados", campos_documentados),
    ("CA-01", "respuesta JSON con respuesta y fuentes", ca_01),
    ("CA-02", "microservicios: fuente PROC-10 y menciona shut_ca", ca_02),
    ("CA-03", "fuera del corpus: no inventa", ca_03),
    ("CA-07", "3 pasos numerados y aviso al supervisor", ca_07),
    ("CA-13", "5 preguntas fuera del corpus sin comandos", ca_13),
    ("ERR-01", "pregunta de solo espacios: 422", err_01),
    ("ERR-02", "pregunta de 600 caracteres: 422", err_02),
    ("ERR-03", "cuerpo que no es JSON: 422 en 'cuerpo'", err_03),
    ("ERR-04", "GET /procedimientos/ABC: 422", err_04),
    ("ERR-05", "GET /procedimientos/PROC-99: 404", err_05),
    ("ERR-06", "GET /consultas: 405", err_06),
    ("ERR-07", "error interno: 500 sin filtrar el mensaje", err_07),
    ("ERR-08", "modelo caído: 503 sin filtrar el mensaje", err_08),
]


def ejecutar(comprobaciones):
    print(f"Modo del servicio: {logica.modo()}\n")
    cumplidas = 0
    for id_, descripcion, prueba in comprobaciones:
        try:
            ok, evidencia = prueba()
        except Exception as error:
            ok, evidencia = False, f"error: {type(error).__name__}({error})"
        print(f"{'PASA ' if ok else 'FALLA'} {id_} {descripcion} -> {evidencia}")
        cumplidas += 1 if ok else 0
    print(f"\n{cumplidas} de {len(comprobaciones)} comprobaciones cumplidas")
    return cumplidas == len(comprobaciones)


if __name__ == "__main__":
    raise SystemExit(0 if ejecutar(COMPROBACIONES) else 1)
