"""Configuración común de las pruebas.

Por omisión las pruebas no usan Gemini: no gastan cuota ni dependen de la red.
logica.py carga el .env de la raíz del repo, así que aquí se deja la clave
vacía ANTES de importar el servicio (load_dotenv no pisa una variable que ya
existe). Las pruebas de contrato del modelo real se omiten con el motivo a la vista.

Para validar el contrato del modelo real con tu clave:
    $env:PROBAR_MODELO_REAL="1"; python -m pytest tests/parciales/test_respaldo.py -v -rs
"""
import os

if os.environ.get("PROBAR_MODELO_REAL") != "1":
    os.environ["GEMINI_API_KEY"] = ""
os.environ.pop("MODELO", None)
os.environ.pop("PERMITIR_RESPALDO", None)
