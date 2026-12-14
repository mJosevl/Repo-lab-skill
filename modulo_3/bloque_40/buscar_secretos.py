"""Bloque 38 · Busca secretos en el repositorio, en git y en la imagen.

Uso:  python buscar_secretos.py                    (archivos y git)
      python buscar_secretos.py nexo-desk/api:0.3  (además, la imagen)

Los hallazgos se imprimen con el valor parcialmente oculto.
"""
import re
import subprocess
import sys
from pathlib import Path

CLAVE_GOOGLE = re.compile(r"AIza[0-9A-Za-z_\-]{35}")
NOMBRE = r"(?<![A-Za-z0-9_])[A-Z][A-Z0-9_]*(?:KEY|TOKEN|SECRET|PASSWORD)[A-Z0-9_]*"
NOMBRE_SECRETO = re.compile(NOMBRE)
# Un valor: al menos 6 caracteres que no son una referencia (${...}, $VAR) ni un comentario.
ASIGNACION = re.compile(NOMBRE + r"\s*[=:]\s*['\"]?([^\s'\"$#{}][^\s'\"]{5,})")
# En Python solo cuenta un valor literal entre comillas: no una variable del programa.
ASIGNACION_PY = re.compile(NOMBRE + r"\s*=\s*['\"]([^'\"\s]{6,})['\"]")

# Variables públicas que traen las imágenes oficiales y no son secretos.
# GPG_KEY de python:*-slim es la huella pública de la llave que firma Python.
PUBLICAS = {"GPG_KEY"}

IGNORAR_CARPETAS = {".git", ".venv", "venv", "__pycache__", ".pytest_cache",
                    "vectorstore", "vectorstore_simulado", "logs", "node_modules"}
EXTENSIONES = {".py", ".md", ".txt", ".yaml", ".yml", ".json", ".toml", ".cfg", ".ini", ".example"}
SIN_EXTENSION = {"Dockerfile", ".dockerignore", ".gitignore"}


def ocultar(valor):
    return valor[:3] + "***"


def archivos():
    for ruta in sorted(Path(".").rglob("*")):
        if not ruta.is_file() or IGNORAR_CARPETAS & set(ruta.parts):
            continue
        if ruta.name == ".env":          # el lugar legítimo de los valores
            continue
        if ruta.suffix in EXTENSIONES or ruta.name in SIN_EXTENSION:
            yield ruta


def buscar_en_archivos():
    hallazgos = []
    for ruta in archivos():
        texto = ruta.read_text(encoding="utf-8", errors="ignore")
        for n, linea in enumerate(texto.splitlines(), start=1):
            for m in CLAVE_GOOGLE.finditer(linea):
                hallazgos.append(f"{ruta}:{n} {ocultar(m.group())}")
            regla = ASIGNACION_PY if ruta.suffix == ".py" else ASIGNACION
            for m in regla.finditer(linea):
                hallazgos.append(f"{ruta}:{n} valor {ocultar(m.group(1))}")
    return hallazgos


def git(*args):
    r = subprocess.run(["git", *args], capture_output=True, text=True)
    return r.returncode, r.stdout.strip()


def docker_salida(*args):
    r = subprocess.run(["docker", *args], capture_output=True, text=True)
    return r.returncode, r.stdout.strip()


def archivos_limpios():
    hallazgos = buscar_en_archivos()
    if hallazgos:
        return False, f"{len(hallazgos)} hallazgos: {hallazgos[:3]}"
    return True, "ningun valor con forma de secreto"


def env_ignorado():
    codigo, _ = git("check-ignore", "-q", ".env")
    return codigo == 0, ".env figura en .gitignore"


def env_no_versionado():
    _, listado = git("ls-files", ".env")
    return listado == "", "git no sigue el archivo .env"


def ejemplo_sin_valores():
    ruta = Path(".env.example")
    if not ruta.exists():
        return False, "no existe .env.example"
    con_valor = []
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        if linea.lstrip().startswith("#"):
            continue
        nombre, _, valor = linea.partition("=")
        if NOMBRE_SECRETO.search(nombre) and valor.strip():
            con_valor.append(nombre.strip())
    if con_valor:
        return False, f"secretos con valor: {con_valor}"
    return True, ".env.example existe y no trae secretos"


def imagen_limpia():
    if len(sys.argv) < 2:
        return True, "sin imagen indicada: no se reviso"
    imagen = sys.argv[1]
    codigo, entorno = docker_salida(
        "image", "inspect", "-f", "{{range .Config.Env}}{{println .}}{{end}}", imagen)
    if codigo != 0:
        return False, f"no existe la imagen {imagen}"
    _, historial = docker_salida("history", "--no-trunc", "--format", "{{.CreatedBy}}", imagen)
    sospechosos, publicas = [], set()
    for linea in (entorno + "\n" + historial).splitlines():
        for m in ASIGNACION.finditer(linea):
            nombre = re.split(r"\s*[=:]", m.group(0), maxsplit=1)[0]
            if nombre in PUBLICAS:
                publicas.add(nombre)
            else:
                sospechosos.append(f"{nombre}={ocultar(m.group(1))}")
    if sospechosos:
        return False, f"{imagen} guarda {len(sospechosos)} valores: {sospechosos[:3]}"
    nota = f" (se omiten variables publicas: {sorted(publicas)})" if publicas else ""
    return True, f"{imagen} no guarda valores de secretos{nota}"


COMPROBACIONES = [
    ("SEC-1", "archivos sin secretos", archivos_limpios),
    ("SEC-2", ".env ignorado por git", env_ignorado),
    ("SEC-3", ".env fuera del repositorio", env_no_versionado),
    ("SEC-4", ".env.example sin secretos", ejemplo_sin_valores),
    ("SEC-5", "imagen sin secretos", imagen_limpia),
]


def ejecutar():
    cumplidas = 0
    for id_, descripcion, prueba in COMPROBACIONES:
        ok, evidencia = prueba()
        print(f"{'PASA ' if ok else 'FALLA'} {id_} {descripcion} -> {evidencia}")
        cumplidas += 1 if ok else 0
    total = len(COMPROBACIONES)
    print(f"\n{cumplidas} de {total} comprobaciones cumplidas")
    return cumplidas == total


if __name__ == "__main__":
    sys.exit(0 if ejecutar() else 1)
