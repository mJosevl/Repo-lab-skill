"""La funcionalidad de nexo_desk, sin nada de HTTP.

Con GEMINI_API_KEY usa el RAG del Módulo 2 (Chroma + Gemini). Sin clave usa
la cadena por componentes con el modelo simulado (servicio/cadena.py). Lo pesado se construye la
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
    from servicio import config

    if os.getenv("NEXO_SIN_MODELO") == "1" or not config.modelo_configurado():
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
    """Devuelve el texto de la respuesta y la lista de fragmentos que la respaldan.

    Si Gemini o los embeddings fallan (después de los reintentos), lanza
    ModeloNoDisponible sin el mensaje original: la API lo traduce a un 503.
    """
    if modo() == "sin_modelo":
        from servicio import cadena

        return cadena.ejecutar(pregunta)
    from servicio.errores import ModeloNoDisponible
    from servicio.rag import responder as responder_rag

    try:
        store, modelo = _obtener_servicio()
        resultado = responder_rag(pregunta, store, modelo, k=K_SERVICIO)
    except Exception as error:
        raise ModeloNoDisponible(type(error).__name__) from None
    return resultado["respuesta"], resultado["fuentes"]


def procedimiento(proc_id: str) -> dict | None:
    """Título y archivo de un procedimiento del corpus, o None si no existe."""
    from servicio.indexacion import CARPETA_CORPUS

    # Comparación exacta del nombre: en Windows, glob no distingue mayúsculas
    # y "proc-10" encontraba PROC-10 (hallazgo del Bloque 39).
    candidatos = [a for a in CARPETA_CORPUS.glob("*.md") if a.name.startswith(f"{proc_id}_")]
    for archivo in sorted(candidatos):
        primera = archivo.read_text(encoding="utf-8").splitlines()[0]
        titulo = primera.lstrip("# ").split("·", 1)[-1].strip()
        return {"id": proc_id, "titulo": titulo, "archivo": archivo.name}
    return None
