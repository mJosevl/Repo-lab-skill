"""Genera docs/registro_ejecucion.md con los hechos de una ejecución completa.

Uso (con la composición arriba y el código confirmado en git):
    python registrar_ejecucion.py

Escribe la zona entre <!-- AUTO:INICIO --> y <!-- AUTO:FIN -->: commit,
modelo activo (se lo pregunta a la API), componentes, pruebas y escenarios.
Si el registro ya existe, conserva las secciones manuales de debajo.
Todo se mira solo dentro de la carpeta de este bloque: el repo tiene varios.
"""
import datetime
import re
import subprocess
import sys
from pathlib import Path

import httpx2

import ejecutar_escenarios as ee

REGISTRO = Path("docs/registro_ejecucion.md")
INICIO, FIN = "<!-- AUTO:INICIO -->", "<!-- AUTO:FIN -->"
MANUAL = """
## Qué se observó

[COMPLETAR] Qué viste que las cifras no dicen: qué fue frágil, lento o sorprendente.

## Qué no se probó

[COMPLETAR] Qué no demuestra esta ejecución. Nombra las piezas simuladas o de respaldo.

## Siguiente paso

[COMPLETAR] La única acción concreta para la próxima iteración.
"""

DETALLE_MODELO = {
    "simulado": "ModeloSimulado, sin red ni clave",
    "respaldo": "ModeloRespaldo, porque el modelo real (Gemini) no está disponible en el contenedor",
    "real": "modelo real de Gemini",
    "ninguno": "ningún modelo disponible",
}


def git(*args):
    r = subprocess.run(["git", *args], capture_output=True, text=True)
    return r.stdout.strip()


def estado_del_codigo():
    """Hash del commit y si hay cambios sin confirmar en el código de este bloque."""
    hash_ = git("rev-parse", "--short", "HEAD") or "sin-commit"
    prefijo = git("rev-parse", "--show-prefix")          # p. ej. modulo_3/bloque_41/
    cambios = []
    for linea in git("status", "--porcelain", "--untracked-files=all", "--", ".").splitlines():
        # split y no linea[3:]: git() quita los espacios del inicio de la salida, y en
        # " M ruta" la primera línea perdía la primera letra ("odulo_3/...").
        ruta = linea.split(None, 1)[1].strip('"').split(" -> ")[-1]
        ruta = ruta[len(prefijo):] if ruta.startswith(prefijo) else ruta
        if not ruta.startswith("docs/"):
            cambios.append(ruta)
    return hash_, ("sin cambios" if not cambios else "con cambios sin confirmar"), cambios


def salud_api():
    try:
        return httpx2.get(ee.DESTINOS["api"] + "/salud", timeout=5).json()
    except (httpx2.HTTPError, ValueError):
        return {}


def imagenes():
    texto = Path("compose.yaml").read_text(encoding="utf-8")
    return re.findall(r"image:\s*(\S+)", texto)


def pruebas():
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-rs"],
                       capture_output=True, text=True)
    ultima = r.stdout.strip().splitlines()[-1] if r.stdout.strip() else ""

    def cuenta(palabra):
        m = re.search(rf"(\d+) {palabra}", ultima)
        return int(m.group(1)) if m else 0

    return cuenta("passed"), cuenta("failed") + cuenta("error"), cuenta("skipped")


def componentes(activo):
    api, interfaz = (imagenes() + ["?", "?"])[:2]
    if activo == "real":
        recuperacion = ("real", "Chroma + embeddings de Gemini (rag.py)")
    else:
        recuperacion = ("local", "búsqueda por palabras en el corpus (cadena.py), sin red")
    return [
        ("Interfaz web", "real", f"contenedor {interfaz}"),
        ("API", "real", f"contenedor {api}"),
        ("Recuperación", *recuperacion),
        ("Corpus", "simulado", "12 procedimientos genéricos, sin datos de clientes"),
        ("Modelo", activo, DETALLE_MODELO.get(activo, "no se pudo consultar")),
    ]


def zona_automatica():
    hash_, estado, cambios = estado_del_codigo()
    salud = salud_api()
    activo = salud.get("modelo_activo", "desconocido")
    pasan, fallan, omitidas = pruebas()
    primera = ee.correr()
    segunda = ee.correr()
    cumplidos = sum(1 for r in primera if not r["motivos"])
    repetible = "sí" if ee.firma(primera) == ee.firma(segunda) else "NO"

    lineas = [
        INICIO,
        "# Registro de la ejecución completa de nexo_desk",
        "",
        "Zona generada por `python registrar_ejecucion.py`. No se edita a mano.",
        "",
        "| Dato | Valor |",
        "|---|---|",
        f"| Fecha | {datetime.datetime.now():%Y-%m-%d %H:%M} |",
        f"| Commit del código | {hash_} ({estado}) |",
        f"| Entorno | {salud.get('entorno', 'desconocido')} |",
        f"| Clave de Gemini en la API | {salud.get('modelo', 'desconocido')} |",
        "| Camino de los escenarios | interfaz (puerto 8080) -> API (8000) |",
        "",
    ]
    if cambios:
        lineas += [f"Cambios sin confirmar: {', '.join(cambios[:5])}", ""]
    lineas += [
        "## Componentes",
        "",
        "| Componente | Modo | Detalle |",
        "|---|---|---|",
    ]
    lineas += [f"| {c} | {m} | {d} |" for c, m, d in componentes(activo)]
    lineas += [
        "",
        "## Resultados",
        "",
        f"Pruebas automáticas: {pasan} pasan, {fallan} fallan ({omitidas} omitidas)",
        "",
        f"Escenarios: {cumplidos} de {len(primera)} cumplidos",
        "",
        f"Dos corridas iguales: {repetible}",
        "",
        "| Escenario | Descripción | Resultado |",
        "|---|---|---|",
    ]
    for r in primera:
        resultado = "falla" if r["motivos"] else "pasa"
        descripcion = r["descripcion"].replace("|", "/")
        lineas.append(f"| {r['id']} | {descripcion} | {resultado} |")
    lineas += [
        "",
        "Ajustes que llevaron a este estado: `docs/bitacora_ajustes.md`. "
        "Respaldos y su condición de retiro: `docs/respaldos.md`.",
        FIN,
    ]
    return "\n".join(lineas), estado, activo, cumplidos, len(primera)


def main():
    if not salud_api():
        print("La API no responde. Levanta la composición antes de registrar.")
        return 1
    auto, estado, activo, cumplidos, total = zona_automatica()
    if REGISTRO.exists() and INICIO in (texto := REGISTRO.read_text(encoding="utf-8")) \
            and FIN in texto:
        antes, _, resto = texto.partition(INICIO)
        _, _, despues = resto.partition(FIN)
        nuevo = antes + auto + despues
    else:
        nuevo = auto + "\n" + MANUAL
    REGISTRO.parent.mkdir(exist_ok=True)
    REGISTRO.write_text(nuevo, encoding="utf-8")
    print(f"Registro escrito en {REGISTRO}")
    print(f"Modelo activo: {activo} · escenarios: {cumplidos} de {total} · código: {estado}")
    if estado != "sin cambios":
        print("Aviso: hay cambios sin confirmar. Haz commit y vuelve a generar.")
    return 0


if __name__ == "__main__":
    sys.exit(main())