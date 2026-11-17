"""Bloque 27 · nexo_desk: evaluación de la recuperación (precisión y recall @k).

¿El RAG trae los chunks correctos? Se compara lo que trae el retriever
contra un set de preguntas etiquetadas a mano con sus chunks relevantes.

    precision@k -> de los k chunks que trajo, ¿cuántos servían?
    recall@k    -> de los chunks que servían, ¿cuántos trajo?
"""
import json
from datetime import date

from indexacion import abrir, cargar_corpus, ids_de, indexar_corpus, partir

P01 = "PROC-01_estado_de_jobs.md"
P02 = "PROC-02_reinicio_de_agente.md"
P03 = "PROC-03_order_id.md"
P04 = "PROC-04_diagnostico_de_agente.md"
P05 = "PROC-05_espacio_en_disco.md"
P06 = "PROC-06_shell_por_distribucion.md"
P07 = "PROC-07_usuarios_su_sudo.md"

# Set de evaluación: cada pregunta con los ids de chunk que DEBERÍAN salir.
# Etiquetado a mano leyendo cada chunk (ver README).
CASOS = [
    {"pregunta": "¿Cómo marco un job como terminado sin matar el proceso?",
     "ids_relevantes": {f"{P01}#1"}},
    {"pregunta": "¿Qué tengo que registrar antes de usar Set to OK?",
     "ids_relevantes": {f"{P01}#2"}},
    {"pregunta": "Un job lleva horas en Executing, ¿qué reviso primero?",
     "ids_relevantes": {f"{P01}#0"}},
    {"pregunta": "¿Puedo usar Kill si el proceso ya terminó?",
     "ids_relevantes": {f"{P01}#2"}},
    {"pregunta": "El agente aparece como Unavailable, ¿qué hago?",
     "ids_relevantes": {f"{P02}#0", f"{P02}#1"}},
    {"pregunta": "¿Reiniciar un agente necesita aprobación?",
     "ids_relevantes": {f"{P02}#2"}},
    {"pregunta": "¿Qué es el Order ID de un job?",
     "ids_relevantes": {f"{P03}#0"}},
    {"pregunta": "¿Cómo encuentro el Order ID de un job?",
     "ids_relevantes": {f"{P03}#1"}},
    {"pregunta": "¿Cómo pruebo si el agente llega al servidor de Control-M?",
     "ids_relevantes": {f"{P04}#1"}},
    {"pregunta": "¿Qué procesos del agente deben estar arriba en Linux?",
     "ids_relevantes": {f"{P04}#3"}},
    {"pregunta": "El ping desde el agente funciona pero desde el servidor no, ¿qué reviso?",
     "ids_relevantes": {f"{P04}#4"}},
    {"pregunta": "¿Cómo veo el espacio en disco en AIX?",
     "ids_relevantes": {f"{P05}#2"}},
    {"pregunta": "¿Qué carpetas del agente llenan el disco?",
     "ids_relevantes": {f"{P05}#4"}},
    {"pregunta": "¿Puedo borrar el sysout para liberar espacio?",
     "ids_relevantes": {f"{P05}#6"}},
    {"pregunta": "Un script falla en Ubuntu con '[[: not found', ¿por qué?",
     "ids_relevantes": {f"{P06}#1"}},
    {"pregunta": "¿Qué shell usa AIX por defecto?",
     "ids_relevantes": {f"{P06}#2"}},
    {"pregunta": "¿Cómo sé qué shell estoy usando?",
     "ids_relevantes": {f"{P06}#3"}},
    {"pregunta": "¿Cómo confirmo con qué usuario y en qué carpeta estoy antes de borrar?",
     "ids_relevantes": {f"{P05}#3", f"{P07}#6"}},
    {"pregunta": "¿Cuál es la diferencia entre su ctmsrv9 y su - ctmsrv9?",
     "ids_relevantes": {f"{P07}#3", f"{P07}#4"}},
    {"pregunta": "¿Para qué sirve sudo si no tengo la contraseña de ctmsrv9?",
     "ids_relevantes": {f"{P07}#5"}},
    {"pregunta": "¿Con qué usuario se administra el Control-M/EM?",
     "ids_relevantes": {f"{P07}#1"}},
    {"pregunta": "Me sale command not found al ejecutar una utilidad de Control-M después de su",
     "ids_relevantes": {f"{P07}#3"}},
    # Caso con dos chunks válidos: diagnóstico (PROC-04) + procedimiento (PROC-02)
    {"pregunta": "Un agente quedó Unavailable, ¿qué comandos uso para diagnosticarlo?",
     "ids_relevantes": {f"{P02}#0", f"{P04}#1", f"{P04}#2"}},
    # Fuera del corpus: no hay nada relevante -> recall no aplica (None)
    {"pregunta": "¿Cuál es la contraseña del servidor de producción?",
     "ids_relevantes": set()},
]


# ---------- Métricas ----------
def precision_at_k(ids_recuperados: list[str], ids_relevantes: set[str]) -> float:
    """De lo recuperado, qué fracción era relevante. 0.0 si no trajo nada."""
    if not ids_recuperados:
        return 0.0
    acertados = [i for i in ids_recuperados if i in ids_relevantes]
    return len(acertados) / len(ids_recuperados)


def recall_at_k(ids_recuperados: list[str], ids_relevantes: set[str]) -> float | None:
    """De lo relevante, qué fracción se recuperó. None si no había nada relevante."""
    if not ids_relevantes:
        return None
    acertados = [i for i in ids_recuperados if i in ids_relevantes]
    return len(acertados) / len(ids_relevantes)


def f1(precision: float, recall: float) -> float:
    if precision + recall == 0:
        return 0.0
    return 2 * precision * recall / (precision + recall)


def promediar(valores) -> float:
    """Promedio que ignora los None y no divide por cero."""
    validos = [v for v in valores if v is not None]
    return sum(validos) / len(validos) if validos else 0.0


# ---------- Cache de embeddings ----------
class EmbeddingsConCache:
    """Envuelve los embeddings reales: cada pregunta se envía a Gemini UNA vez.

    El barrido de k repite las mismas preguntas; sin cache serían
    24 preguntas x 5 corridas = 120 llamadas y el plan gratis permite 100/min (429).
    """

    def __init__(self, embeddings):
        self.embeddings = embeddings
        self.cache: dict[str, list[float]] = {}

    def embed_documents(self, textos):
        return self.embeddings.embed_documents(textos)

    def embed_query(self, texto):
        if texto not in self.cache:
            self.cache[texto] = self.embeddings.embed_query(texto)
        return self.cache[texto]


# ---------- Evaluación ----------
def evaluar_recuperacion(vector_store, casos=CASOS, k: int = 3) -> dict:
    """Corre cada pregunta contra el retriever y calcula las métricas."""
    retriever = vector_store.as_retriever(search_kwargs={"k": k})
    resultados = []
    for caso in casos:
        chunks = retriever.invoke(caso["pregunta"])
        ids = [c.id for c in chunks][:k]
        p = precision_at_k(ids, caso["ids_relevantes"])
        r = recall_at_k(ids, caso["ids_relevantes"])
        resultados.append({
            "pregunta": caso["pregunta"],
            "relevantes": sorted(caso["ids_relevantes"]),
            "recuperados": ids,
            "precision": round(p, 3),
            "recall": None if r is None else round(r, 3),
            # acerto_primero: ¿el chunk n.º 1 era relevante?
            "acerto_primero": bool(ids) and ids[0] in caso["ids_relevantes"],
        })
    p_prom = promediar(r["precision"] for r in resultados if r["recall"] is not None)
    r_prom = promediar(r["recall"] for r in resultados)
    return {
        "k": k,
        "precision_promedio": round(p_prom, 3),
        "recall_promedio": round(r_prom, 3),
        "f1": round(f1(p_prom, r_prom), 3),
        "resultados": resultados,
    }


def barrido_k(vector_store, casos=CASOS, ks=(1, 2, 3, 5)) -> list[dict]:
    """Mismas preguntas con distintos k: más k sube el recall y baja la precisión."""
    return [{key: v for key, v in evaluar_recuperacion(vector_store, casos, k).items()
             if key != "resultados"} for k in ks]


if __name__ == "__main__":
    import os

    from dotenv import load_dotenv
    from langchain_google_genai import GoogleGenerativeAIEmbeddings

    load_dotenv()
    clave = os.getenv("GEMINI_API_KEY")
    if not clave:
        raise SystemExit('Falta GEMINI_API_KEY en tu ".env".')
    embeddings = EmbeddingsConCache(GoogleGenerativeAIEmbeddings(
        model="models/gemini-embedding-001", google_api_key=clave))

    # Solo reindexa si el corpus cambió (ahorra cuota de la API)
    documentos = cargar_corpus()
    store = abrir(embeddings)
    if set(store.get()["ids"]) != set(ids_de(partir(documentos))):
        store = indexar_corpus(documentos, embeddings)
    print(f"Chunks en el índice: {store._collection.count()}\n")

    reporte = evaluar_recuperacion(store, k=3)
    print(f"{'Pregunta':<58} {'P@3':>5} {'R@3':>5}  1.º")
    for r in reporte["resultados"]:
        rec = "  -  " if r["recall"] is None else f"{r['recall']:>5.2f}"
        print(f"{r['pregunta'][:56]:<58} {r['precision']:>5.2f} {rec}  "
              f"{'✓' if r['acerto_primero'] else '✗'}")
    print(f"\nPromedio k=3 -> precisión {reporte['precision_promedio']} | "
          f"recall {reporte['recall_promedio']} | F1 {reporte['f1']}")

    print("\nBarrido de k:")
    barrido = barrido_k(store)
    for b in barrido:
        print(f"  k={b['k']}: precisión {b['precision_promedio']} | "
              f"recall {b['recall_promedio']} | F1 {b['f1']}")

    print("\nCasos con fallas (recall < 1):")
    for r in reporte["resultados"]:
        if r["recall"] is not None and r["recall"] < 1:
            print(f"  {r['pregunta']}\n    esperaba {r['relevantes']}\n    trajo    {r['recuperados']}")

    reporte["fecha"] = date.today().isoformat()
    reporte["barrido"] = barrido
    with open("resultados_recuperacion.json", "w", encoding="utf-8") as f:
        json.dump(reporte, f, indent=2, ensure_ascii=False)
    print("\nGuardado en resultados_recuperacion.json")