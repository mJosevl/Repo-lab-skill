"""Bloque 28 · nexo_desk: latencia y costo del flujo RAG completo.

Una consulta RAG son 3 etapas, y cada una se mide por separado:
    1. embed_query          (red)   pregunta -> vector
    2. busqueda_vectorial   (local) Chroma busca los k chunks más cercanos
    3. generacion           (red)   Gemini responde con el contexto y cita

Cada consulta queda como una línea en registros_latencia_costo.jsonl.
"""
import json
import os
import time
from contextlib import contextmanager
from datetime import datetime, timezone

ARCHIVO_REGISTROS = "registros_latencia_costo.jsonl"

# Tarifas de gemini-3.5-flash-lite (US$ por 1M tokens), nivel de pago Standard,
# tomadas de Gemini Developer API pricing el 20-10-2026 (ver decision-arquitectura.md).
# Confirmar en la documentación oficial antes de usarlas en otro momento.
TARIFA_ENTRADA_X1M = 0.30
TARIFA_SALIDA_X1M = 2.50

# 3 preguntas del set de evaluación del Bloque 27, de distinto largo
PREGUNTAS = [
    "¿Qué es el Order ID de un job?",
    "¿Cuál es la diferencia entre su ctmsrv9 y su - ctmsrv9?",
    "Un agente quedó Unavailable, ¿qué comandos uso para diagnosticarlo?",
]

PROMPT_TEMPLATE = """Eres nexo_desk, asistente de operadores de Control-M.
Responde la pregunta usando SOLO el contexto de abajo. Cita la fuente de cada
afirmación con su número entre corchetes, como [1]. Si el contexto no alcanza
para responder, dilo explícitamente en vez de inventar.

Contexto:
{contexto}

Pregunta: {pregunta}

Respuesta:"""


@contextmanager
def medir(tiempos: dict, etapa: str):
    """Guarda en tiempos[etapa] los segundos que tarda el bloque 'with'."""
    inicio = time.perf_counter()
    yield
    tiempos[etapa] = time.perf_counter() - inicio


def formatear_contexto(chunks) -> str:
    return "\n\n".join(f"[{i}] {doc.page_content}" for i, doc in enumerate(chunks, start=1))


def texto_de(respuesta) -> str:
    """Gemini a veces devuelve una lista de bloques en vez de un string."""
    contenido = respuesta.content
    if isinstance(contenido, list):
        return "".join(b.get("text", "") if isinstance(b, dict) else str(b) for b in contenido)
    return contenido


def calcular_costo(tokens: dict | None) -> float | None:
    """Costo real en US$ con los tokens que reporta la API (no aproximados)."""
    if not tokens:
        return None
    return (tokens["input_tokens"] / 1_000_000 * TARIFA_ENTRADA_X1M
            + tokens["output_tokens"] / 1_000_000 * TARIFA_SALIDA_X1M)


def registrar_consulta(pregunta: str, vector_store, embeddings, chat_model, k: int = 3) -> dict:
    """Corre una consulta RAG midiendo cada etapa y los tokens reales."""
    tiempos = {}

    with medir(tiempos, "embed_query"):
        vector = embeddings.embed_query(pregunta)

    with medir(tiempos, "busqueda_vectorial"):
        chunks = vector_store.similarity_search_by_vector(vector, k=k)

    prompt = PROMPT_TEMPLATE.format(contexto=formatear_contexto(chunks), pregunta=pregunta)

    with medir(tiempos, "generacion"):
        respuesta = chat_model.invoke(prompt)

    tokens = dict(respuesta.usage_metadata) if respuesta.usage_metadata else None
    costo = calcular_costo(tokens)
    return {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "pregunta": pregunta,
        "k": k,
        "chunks": [c.id for c in chunks],
        "prompt_caracteres": len(prompt),
        "tiempos_ms": {etapa: round(s * 1000, 2) for etapa, s in tiempos.items()},
        "tiempo_total_ms": round(sum(tiempos.values()) * 1000, 2),
        "tokens": tokens,
        "costo_usd": None if costo is None else round(costo, 8),
        "respuesta": texto_de(respuesta)[:200],
    }


def guardar(registro: dict, archivo: str = ARCHIVO_REGISTROS) -> None:
    """Agrega el registro como una línea JSON (formato JSON Lines)."""
    with open(archivo, "a", encoding="utf-8") as f:
        f.write(json.dumps(registro, ensure_ascii=False) + "\n")


def imprimir(r: dict) -> None:
    t = r["tiempos_ms"]
    entrada = r["tokens"]["input_tokens"] if r["tokens"] else "-"
    print(f"k={r['k']} | embed {t['embed_query']:>7.1f} ms | búsqueda {t['busqueda_vectorial']:>6.1f} ms"
          f" | generación {t['generacion']:>7.1f} ms | entrada {entrada} tok"
          f" | US$ {r['costo_usd']} | {r['pregunta'][:40]}")


if __name__ == "__main__":
    from dotenv import load_dotenv
    from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings

    from indexacion import abrir, cargar_corpus, indexar_corpus

    load_dotenv()
    clave = os.getenv("GEMINI_API_KEY")
    if not clave:
        raise SystemExit('Falta GEMINI_API_KEY en tu ".env".')

    embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001",
                                              google_api_key=clave)
    chat_model = ChatGoogleGenerativeAI(
        model=os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite"), google_api_key=clave)

    store = abrir(embeddings)
    if store._collection.count() == 0:
        print("Índice vacío: indexando el corpus...")
        store = indexar_corpus(cargar_corpus(), embeddings)

    # Prueba 1: 3 preguntas con k=3 | Prueba 2: la misma pregunta con k=6
    corridas = [(p, 3) for p in PREGUNTAS] + [(PREGUNTAS[0], 6)]
    for pregunta, k in corridas:
        registro = registrar_consulta(pregunta, store, embeddings, chat_model, k=k)
        guardar(registro)
        imprimir(registro)

    print(f"\nGuardado en {ARCHIVO_REGISTROS}")