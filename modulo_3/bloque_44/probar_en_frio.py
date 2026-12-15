"""Sigue el README al pie de la letra sobre un clon limpio.

Uso:
    python probar_en_frio.py
Se ejecuta desde la carpeta del proyecto, con todo guardado en git: solo lo
que está en un commit llega al clon.

Ajuste para el repositorio del curso: el proyecto vive en una subcarpeta
(modulo_3/bloque_NN). Se clona la raíz del repositorio y se sigue el README
de esa misma subcarpeta dentro del clon. Instala las librerías en un entorno
nuevo: necesita red y puede tardar unos minutos la primera vez.
"""

import json
import os
import socket
import subprocess
import sys
import tempfile
import textwrap
import time
import urllib.request
from pathlib import Path

from verificar_readme import README, cuerpo_de

WINDOWS = os.name == "nt"
PUERTO = 8000
PREGUNTA = "Se cayeron los microservicios del Control-M/Server, ¿qué hago?"
PROCEDIMIENTO = "PROC-10"


def git(*args, carpeta=None):
    r = subprocess.run(["git", *args], cwd=carpeta, capture_output=True,
                       text=True, encoding="utf-8", errors="replace")
    return r.returncode, r.stdout.strip()


def lineas_de_codigo(texto, clave, contiene=None):
    """Líneas del primer bloque de la sección `clave` (que contenga `contiene`)."""
    cuerpo = cuerpo_de(texto, clave)
    for bloque in cuerpo.split("```")[1::2]:
        lineas = [l.strip() for l in bloque.splitlines()[1:]]
        lineas = [l for l in lineas if l and not l.startswith("#")]
        if contiene is None or any(contiene in l for l in lineas):
            return [l for l in lineas if contiene is None or contiene in l] or lineas
    return []


def ejecutar(orden, carpeta, entorno):
    r = subprocess.run(
        orden, shell=True, cwd=carpeta, env=entorno, capture_output=True,
        text=True, encoding="utf-8", errors="replace",
    )
    salida = [l for l in (r.stdout + r.stderr).splitlines() if l.strip()]
    return r.returncode, (salida[-1][:110] if salida else "")


def carpeta_scripts(venv):
    """Dónde deja el entorno virtual pip y uvicorn."""
    return venv / ("Scripts" if WINDOWS else "bin")


def detener(proceso):
    """Cierra el servicio y todo lo que arrancó."""
    if WINDOWS:
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(proceso.pid)], capture_output=True)
    else:
        proceso.terminate()
    proceso.wait()


def puerto_libre():
    with socket.socket() as s:
        return s.connect_ex(("127.0.0.1", PUERTO)) != 0


def pedir(ruta, cuerpo=None):
    datos = json.dumps(cuerpo).encode() if cuerpo else None
    peticion = urllib.request.Request(
        f"http://127.0.0.1:{PUERTO}{ruta}", data=datos,
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(peticion, timeout=10) as r:
        return json.load(r)


def esperar_salud():
    for _ in range(60):
        try:
            return pedir("/salud")
        except OSError:
            time.sleep(0.5)
    return None


def paso(resultados, id_, nombre, ok, evidencia):
    resultados.append((id_, nombre, ok, evidencia))
    marca = "PASA " if ok else "FALLA"
    print(textwrap.fill(f"{marca} {id_} {nombre} -> {evidencia}", 70, subsequent_indent="      "))
    return ok


def recorrido(resultados):
    _, raiz = git("rev-parse", "--show-toplevel")
    _, prefijo = git("rev-parse", "--show-prefix")      # p. ej. modulo_3/bloque_44/
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        clon = Path(tmp) / "repositorio"
        codigo, _ = git("clone", "--quiet", raiz, str(clon))
        proyecto = clon / prefijo
        _, archivos = git("ls-files", carpeta=proyecto) if proyecto.exists() else (1, "")
        archivos = archivos.split()
        if not paso(resultados, "FRIO-1", "clon limpio",
                    codigo == 0 and bool(archivos),
                    f"{len(archivos)} archivos de {prefijo or '.'} llegan desde git"):
            return
        texto = (proyecto / README).read_text(encoding="utf-8")
        entorno = dict(os.environ)
        entorno["PATH"] = f"{carpeta_scripts(proyecto / '.venv')}{os.pathsep}" + entorno["PATH"]
        for variable in ("PYTHONPATH", "VIRTUAL_ENV", "MODELO", "PERMITIR_RESPALDO"):
            entorno.pop(variable, None)
        entorno["PYTHONUTF8"] = "1"
        pasos = [l for l in lineas_de_codigo(texto, "instalacion")
                 if not l.startswith(("source", ".venv\\"))]
        if not pasos:
            paso(resultados, "FRIO-2", "instalacion", False,
                 "el README no trae comandos de instalacion")
            return
        for orden in pasos:
            codigo, ultima = ejecutar(orden, proyecto, entorno)
            if codigo != 0:
                paso(resultados, "FRIO-2", "instalacion", False,
                     f"{orden!r} termina con {codigo}: {ultima}")
                return
        paso(resultados, "FRIO-2", "instalacion", True,
             f"{len(pasos)} comandos del README terminaron bien")

        codigo, ultima = ejecutar("python -m pytest -q -p no:cacheprovider", proyecto, entorno)
        paso(resultados, "FRIO-3", "pruebas", codigo == 0, ultima)

        arranque = lineas_de_codigo(texto, "arrancar", "uvicorn")
        if not arranque:
            paso(resultados, "FRIO-4", "arranque", False,
                 "el README no dice como arrancar sin Docker")
            return
        if not puerto_libre():
            paso(resultados, "FRIO-4", "arranque", False,
                 f"el puerto {PUERTO} esta ocupado; deten lo que lo usa (docker compose down)")
            return
        orden = arranque[0] if WINDOWS else "exec " + arranque[0]
        servidor = subprocess.Popen(orden, shell=True, cwd=proyecto, env=entorno,
                                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            salud = esperar_salud()
            paso(resultados, "FRIO-4", "arranque", salud is not None,
                 f"/salud responde {salud}" if salud else "el servicio no respondio en 30 segundos")
            if salud:
                r = pedir("/consultas", {"pregunta": PREGUNTA})
                citados = sorted({f.split("_")[0] for f in r.get("fuentes", [])})
                paso(resultados, "FRIO-5", "consulta", citados == [PROCEDIMIENTO],
                     f"cita {citados}")
        finally:
            detener(servidor)


def main():
    resultados = []
    recorrido(resultados)
    cumplidas = sum(ok for _, _, ok, _ in resultados)
    print(f"\n{cumplidas} de {len(resultados)} pasos cumplidos")
    return 0 if resultados and all(ok for _, _, ok, _ in resultados) else 1


if __name__ == "__main__":
    sys.exit(main())
