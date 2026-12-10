"""La funcionalidad de nexo_desk, sin nada de HTTP.

Con GEMINI_API_KEY usa el RAG del Módulo 2 (Chroma + Gemini). Sin clave usa
el modo sin modelo (servicio/extractivo.py). Lo pesado se construye la
primera vez que se pide una respuesta, nunca al importar: así el servicio
arranca y muestra /docs aunque no haya clave.
"""
import os

from dotenv import load_dotenv

load_dotenv()                     # busca el .env subiendo carpetas (está en la raíz del repo)

_servicio = None                  # (store, modelo) del RAG real, cuando se necesite
K_SERVICIO = 4                    # fragmentos por consulta: con 3 a veces quedaba fuera el paso clave


def modo() -> str:
    """'real' si hay clave; 'sin_modelo' si no la hay o si NEXO_SIN_MODELO=1 (pruebas rápidas)."""
    if os.getenv("NEXO_SIN_MODELO") == "1" or not os.getenv("GEMINI_API_KEY"):
        return "sin_modelo"
    return "real"


def _obtener_servicio():
    global _servicio
    if _servicio is None:
        from servicio.rag import configurar_logger, crear_servicio

        configurar_logger(a_consola=False)       # logs en servicio/logs/nexo_desk.jsonl
        store, modelo, _ = crear_servicio(simulado=False)
        _servicio = (store, modelo)
    return _servicio


def responder(pregunta: str) -> tuple[str, list[str]]:
    """Devuelve el texto de la respuesta y la lista de fragmentos que la respaldan."""
    if modo() == "sin_modelo":
        from servicio import extractivo

        return extractivo.responder(pregunta)
    from servicio.rag import responder as responder_rag

    store, modelo = _obtener_servicio()
    resultado = responder_rag(pregunta, store, modelo, k=K_SERVICIO)
    return resultado["respuesta"], resultado["fuentes"]
