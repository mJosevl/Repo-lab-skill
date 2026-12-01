"""Gate 2 · Chequeo previo a la corrida final (nunca imprime la clave)."""
import os
import subprocess
import sys
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

PAQUETES = ["langchain-core", "langchain-chroma", "langchain-google-genai", "langchain-text-splitters",
            "langgraph", "python-dotenv", "pytest"]
CARPETA = Path(__file__).parent
INDICE = CARPETA / "vectorstore"

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

problemas = []
print("Python:", sys.version.split()[0])
if sys.version_info < (3, 10):
    problemas.append("usar Python 3.10 o superior")
for p in PAQUETES:
    try:
        print(f"{p}: {version(p)}")
    except PackageNotFoundError:
        print(f"{p}: NO instalado")
        problemas.append(f"instalar {p}")

print("GEMINI_API_KEY:", "definida" if os.getenv("GEMINI_API_KEY") else "FALTA")
if not os.getenv("GEMINI_API_KEY"):
    problemas.append("definir GEMINI_API_KEY en .env")

ignorado = subprocess.run(["git", "check-ignore", "-q", ".env"], capture_output=True).returncode == 0
print(".env ignorado por git:", "sí" if ignorado else "NO")
if not ignorado:
    problemas.append("agregar .env a .gitignore")

if INDICE.is_dir() and any(INDICE.iterdir()):
    print("índice en vectorstore/: ok")
else:
    print("índice en vectorstore/: NO existe o está vacío (se crea con python servicio_rag.py)")
    problemas.append("indexar el corpus")

print()
if problemas:
    print("Pendiente: " + "; ".join(problemas))
    sys.exit(1)
print("Entorno listo para la corrida final")