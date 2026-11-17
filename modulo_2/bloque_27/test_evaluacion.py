"""Pruebas del Bloque 27: sin API (embeddings falsos)."""
import pytest
from langchain_core.embeddings import DeterministicFakeEmbedding

from evaluacion import (
    CASOS,
    barrido_k,
    evaluar_recuperacion,
    f1,
    precision_at_k,
    promediar,
    recall_at_k,
)
from indexacion import cargar_corpus, ids_de, indexar_corpus, partir


@pytest.fixture
def store(tmp_path):
    return indexar_corpus(cargar_corpus(), DeterministicFakeEmbedding(size=64),
                          directorio=str(tmp_path))


# --- Métricas, calculadas a mano ---
def test_precision_uno_de_tres():
    assert precision_at_k(["a", "b", "c"], {"b"}) == pytest.approx(1 / 3)


def test_recall_uno_de_dos():
    assert recall_at_k(["a", "x"], {"a", "b"}) == 0.5


def test_sin_recuperados_precision_cero():
    assert precision_at_k([], {"a"}) == 0.0


def test_sin_relevantes_recall_none():
    assert recall_at_k(["a"], set()) is None


def test_f1_y_promedio():
    assert f1(0, 0) == 0.0
    assert f1(0.5, 1.0) == pytest.approx(2 / 3)
    assert promediar([1.0, None, 0.0]) == 0.5


# --- El set de evaluación está bien etiquetado ---
def test_ids_etiquetados_existen_en_el_indice():
    existentes = set(ids_de(partir(cargar_corpus())))
    for caso in CASOS:
        assert caso["ids_relevantes"] <= existentes, caso["pregunta"]


# --- Evaluación contra Chroma (mecánica, no calidad) ---
def test_el_retriever_devuelve_ids_estables(store):
    r = evaluar_recuperacion(store, k=3)
    existentes = set(ids_de(partir(cargar_corpus())))
    for fila in r["resultados"]:
        assert len(fila["recuperados"]) == 3
        assert set(fila["recuperados"]) <= existentes


def test_resumen_tiene_las_tres_metricas(store):
    r = evaluar_recuperacion(store, k=2)
    assert r["k"] == 2
    assert {"precision_promedio", "recall_promedio", "f1"} <= set(r)


def test_barrido_recall_no_baja_al_subir_k(store):
    recalls = [b["recall_promedio"] for b in barrido_k(store, ks=(1, 3, 40))]
    assert recalls == sorted(recalls)
    assert recalls[-1] == 1.0   # con k = todos los chunks, siempre trae lo relevante