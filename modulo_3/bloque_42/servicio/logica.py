"""La funcionalidad de nexo_desk, sin nada de HTTP.

El modelo lo elige servicio/respaldo.py según MODELO y PERMITIR_RESPALDO:
- simulado (por omisión) o respaldo: la cadena por componentes (servicio/cadena.py);
- real: el RAG del Módulo 2 (Chroma + Gemini).
Si se pide el real y no está, y no se permitió el respaldo, falla a la vista (503).
Lo pesado se construye la primera vez que se pide una respuesta, nunca al
importar: así el servicio arranca y muestra /docs aunque no haya clave.
"""
from dotenv import load_dotenv

load_dotenv()                     # busca el .env subiendo carpetas (está en la raíz del repo)

_servicio = None                  # (store, modelo) del RAG real, cuando se necesite
K_SERVICIO = 4                    # fragmentos por consulta: con 3 a veces quedaba fuera el paso clave


def modo() -> str:
    """Nombre del modelo que atiende: 'simulado', 'respaldo', 'real' o 'ninguno'."""
    from servicio import respaldo

    try:
        return respaldo.elegir_modelo().nombre
    except respaldo.ModeloNoListo:
        return "ninguno"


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
    from servicio import cadena, respaldo

    modelo = respaldo.elegir_modelo()          # sin modelo ni permiso: ModeloNoListo -> 503
    if modelo.nombre != "real":
        return cadena.ejecutar(pregunta, modelo)
    if cadena.es_sospechoso(pregunta):           # mismo filtro en el modo real (MP-15)
        return cadena.SIN_CONTEXTO, []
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
