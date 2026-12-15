"""Genera docs/api.md ejecutando cada ejemplo contra la aplicación.

Uso:
    python generar_api_md.py              # escribe docs/api.md
    python generar_api_md.py --comprobar  # falla si no está al día
Se ejecuta desde la carpeta del proyecto. No necesita Docker ni clave.

Ajustes para nexo_desk:
- Cada ejemplo corre con el mismo entorno base (modelo simulado, sin clave),
  para que el documento salga igual en cualquier equipo, tenga o no un .env.
- La fecha y la hora de la revisión diaria cambian en cada ejecución: se
  muestran como AAAA-MM-DD y HH:MM:SS, y los informes van a una carpeta temporal.
"""

import contextlib
import json
import logging
import os
import sys
import tempfile
from pathlib import Path

from fastapi.testclient import TestClient

from ejemplos_api import EJEMPLOS, REVISION_CAMPOS, SALUD_CAMPOS
from servicio import revision
from servicio.main import app

SALIDA = Path("docs/api.md")
BASE = "http://127.0.0.1:8000"
CORRECTA = "Respuesta correcta."
CORPUS = Path("servicio/corpus")
ENTORNO_BASE = {"MODELO": None, "PERMITIR_RESPALDO": None, "GEMINI_API_KEY": "", "ENTORNO": None}
VOLATILES = {
    "fecha": "AAAA-MM-DD",
    "hora": "HH:MM:SS",
    "informe": "servicio/informes/revision_AAAA-MM-DD_HHMMSS_<estado>.json",
}
PLANTILLAS = {"/procedimientos/": "/procedimientos/{proc_id}"}


def regla(esquema):
    """Resume las restricciones de un campo en una frase corta."""
    partes = []
    if "minLength" in esquema and "maxLength" in esquema:
        partes.append(f"{esquema['minLength']} a {esquema['maxLength']} caracteres")
    if "pattern" in esquema:
        partes.append(f"formato `{esquema['pattern']}`")
    return ", ".join(partes) or "sin restriccion"


def esquema_de(spec, ref):
    return spec["components"]["schemas"][ref.rsplit("/", 1)[1]]


def curl(ej):
    if "json" not in ej:
        return f"curl -s {BASE}{ej['ruta']}"
    cuerpo = json.dumps(ej["json"], ensure_ascii=False)
    return (
        f"curl -s -X {ej['metodo']} {BASE}{ej['ruta']} \\\n"
        '  -H "Content-Type: application/json" \\\n'
        f"  -d '{cuerpo}'"
    )


def python_de(ej):
    """El mismo ejemplo como una línea de Python, sin comillas dobles dentro:
    funciona igual en PowerShell, donde el curl con JSON falla."""
    url = f"{BASE}{ej['ruta']}"
    if "json" in ej:
        llamada = f"httpx2.post('{url}', json={ej['json']!r})"
    else:
        llamada = f"httpx2.get('{url}')"
    return f'python -c "import httpx2; r = {llamada}; print(r.status_code, r.json())"'


@contextlib.contextmanager
def con_entorno(entorno):
    """Fija variables de entorno y las restaura al salir."""
    antes = {n: os.environ.get(n) for n in entorno}
    for nombre, valor in entorno.items():
        if valor is None:
            os.environ.pop(nombre, None)
        else:
            os.environ[nombre] = valor
    try:
        yield
    finally:
        for nombre, valor in antes.items():
            if valor is None:
                os.environ.pop(nombre, None)
            else:
                os.environ[nombre] = valor


def condicion(ej):
    """Frase que dice con qué variables se obtiene el ejemplo."""
    partes = [
        f"sin `{n}`" if v is None else f"con `{n}={v}`"
        for n, v in ej.get("entorno", {}).items()
    ]
    if not partes:
        return None
    return f"Se obtiene arrancando el servicio {' y '.join(partes)}."


def normalizar(cuerpo):
    """Reemplaza lo que cambia en cada ejecución (fecha, hora, informe)."""
    if isinstance(cuerpo, dict):
        return {k: VOLATILES.get(k, normalizar(v)) if k in VOLATILES else normalizar(v)
                for k, v in cuerpo.items()}
    if isinstance(cuerpo, list):
        return [normalizar(v) for v in cuerpo]
    return cuerpo


def ejecutar(cliente, ej):
    with con_entorno({**ENTORNO_BASE, **ej.get("entorno", {})}):
        r = cliente.request(ej["metodo"], ej["ruta"], json=ej.get("json"))
    return r.status_code, normalizar(r.json())


def ruta_de(ejemplo_ruta):
    """/procedimientos/PROC-06 se documenta bajo /procedimientos/{proc_id}."""
    for prefijo, plantilla in PLANTILLAS.items():
        if ejemplo_ruta.startswith(prefijo):
            return plantilla
    return ejemplo_ruta


def seccion_ejemplo(cliente, ej):
    estado, cuerpo = ejecutar(cliente, ej)
    lineas = [f"#### {ej['id']}. {ej['titulo']}", ""]
    if condicion(ej):
        lineas += [condicion(ej), ""]
    lineas += [
        "```", curl(ej), "```", "",
        "En Windows PowerShell, o si prefieres Python:", "",
        "```", python_de(ej), "```", "",
        f"Respuesta: estado **{estado}**.", "",
        "```json", json.dumps(cuerpo, ensure_ascii=False, indent=2), "```", "",
    ]
    return lineas


def tabla(titulo, cabecera, filas, cierre=None):
    lineas = [f"**{titulo}**", "", f"| {cabecera[0]} | {cabecera[1]} |", "|---|---|"]
    lineas += [f"| {a} | {b} |" for a, b in filas]
    lineas.append("")
    if cierre:
        lineas += [cierre, ""]
    return lineas


def procedimientos_que_existen():
    filas = []
    for archivo in sorted(CORPUS.glob("PROC-*.md")):
        titulo = archivo.read_text(encoding="utf-8").splitlines()[0].lstrip("# ")
        id_, _, nombre = titulo.partition(" · ")
        filas.append((f"`{id_}`", nombre or titulo))
    return filas


def datos_extra(ruta):
    """Tablas que el contrato no tiene y quien usa la API necesita."""
    if ruta == "/salud":
        return tabla("Campos de la respuesta", ("Campo", "Significado"),
                     [(f"`{n}`", t) for n, t in SALUD_CAMPOS.items()])
    if ruta == "/procedimientos/{proc_id}":
        return tabla("Procedimientos que existen", ("Id", "Procedimiento"),
                     procedimientos_que_existen(), "Cualquier otro identificador da 404.")
    if ruta in ("/revision/estados", "/revision"):
        estados = [(f"`{e['estado']}`", e["descripcion"]) for e in revision.estados_disponibles()]
        lineas = tabla("Estados simulados que existen", ("Estado", "Que tiene"), estados,
                       "Cualquier otro nombre con formato `estado_...` (solo minúsculas y guion bajo) da 404; con mayúsculas o espacios da 422.")
        if ruta == "/revision":
            lineas += tabla("Campos de la respuesta", ("Campo", "Significado"),
                            list(REVISION_CAMPOS.items()))
        return lineas
    return []


def seccion_operacion(cliente, spec, metodo, ruta, op):
    lineas = [f"## {metodo.upper()} {ruta}", "", op["summary"] + ".", ""]
    if op.get("description"):
        lineas += [op["description"].strip(), ""]
    for p in op.get("parameters", []):
        lineas += [
            "**Parametro de ruta**", "",
            "| Nombre | Regla | Descripcion |", "|---|---|---|",
            f"| `{p['name']}` | {regla(p['schema'])} | {p.get('description', '')} |", "",
        ]
    if "requestBody" in op:
        ref = op["requestBody"]["content"]["application/json"]["schema"]["$ref"]
        campos = esquema_de(spec, ref)["properties"]
        lineas += ["**Cuerpo (JSON)**", "", "| Campo | Regla | Descripcion |", "|---|---|---|"]
        for nombre, e in campos.items():
            lineas.append(f"| `{nombre}` | {regla(e)} | {e.get('description', '')} |")
        lineas.append("")
    lineas += ["**Respuestas**", "", "| Estado | Significado |", "|---|---|"]
    for codigo, r in op["responses"].items():
        lineas.append(f"| {codigo} | {CORRECTA if codigo == '200' else r['description']} |")
    lineas.append("")
    lineas += datos_extra(ruta)
    lineas += ["**Ejemplos**", ""]
    for ej in EJEMPLOS:
        if ej["metodo"] == metodo.upper() and ruta_de(ej["ruta"]) == ruta:
            lineas += seccion_ejemplo(cliente, ej)
    return lineas


def seccion_errores(spec):
    campos = esquema_de(spec, "#/components/schemas/ErrorRespuesta")["properties"]
    lineas = [
        "## Formato de los errores", "",
        "Todos los errores (404, 422, 503) tienen la misma forma. Nunca repiten "
        "el valor que se envio ni detalles internos:", "",
        "| Campo | Descripcion |", "|---|---|",
    ]
    lineas += [f"| `{n}` | {e.get('description', '')} |" for n, e in campos.items()]
    return lineas + [""]


def sin_ejemplos(spec):
    """Operaciones del servicio que ningún ejemplo ilustra."""
    cubiertas = {(ej["metodo"], ruta_de(ej["ruta"])) for ej in EJEMPLOS}
    return [
        f"{m.upper()} {ruta}"
        for ruta, metodos in spec["paths"].items()
        for m in metodos
        if (m.upper(), ruta) not in cubiertas
    ]


def documento():
    cliente = TestClient(app, raise_server_exceptions=False)
    spec = app.openapi()
    lineas = [
        "# Referencia de la API de nexo_desk", "",
        "Generado por `generar_api_md.py`: cada respuesta es la que el servicio "
        "devuelve con el modelo simulado y sin clave. No se edita a mano: se "
        "regenera con `python generar_api_md.py`.", "",
        f"Direccion base: {BASE}", "",
    ]
    original = revision.CARPETA_INFORMES
    logging.disable(logging.CRITICAL)                  # los 503 provocados no ensucian la salida
    with tempfile.TemporaryDirectory() as tmp:
        revision.CARPETA_INFORMES = Path(tmp)      # los ejemplos no dejan informes
        try:
            for ruta, metodos in spec["paths"].items():
                for metodo, op in metodos.items():
                    lineas += seccion_operacion(cliente, spec, metodo, ruta, op)
        finally:
            revision.CARPETA_INFORMES = original
            logging.disable(logging.NOTSET)
    lineas += seccion_errores(spec)
    return "\n".join(lineas)


def main(argumentos):
    faltan = sin_ejemplos(app.openapi())
    if faltan:
        print("sin ejemplos: " + ", ".join(faltan))
        return 1
    texto = documento()
    if "--comprobar" in argumentos:
        actual = SALIDA.read_text(encoding="utf-8") if SALIDA.exists() else ""
        if actual != texto:
            print(f"{SALIDA} esta desactualizado: ejecuta python generar_api_md.py")
            return 1
        print(f"{SALIDA} esta al dia con el servicio")
        return 0
    SALIDA.write_text(texto, encoding="utf-8")
    print(f"escrito {SALIDA}: {len(EJEMPLOS)} ejemplos ejecutados")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
