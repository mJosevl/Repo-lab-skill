"""Pruebas del Bloque 28: sin API (embeddings y modelo falsos)."""
import json

import pytest
from langchain_core.embeddings import DeterministicFakeEmbedding
from langchain_core.language_models.fake_chat_models import FakeMessagesListChatModel
from langchain_core.messages import AIMessage

from indexacion import cargar_corpus, indexar_corpus
from preflight import preflight_check
from registro_rag import calcular_costo, guardar, registrar_consulta, texto_de

TOKENS = {"input_tokens": 1000, "output_tokens": 100, "total_tokens": 1100}


@pytest.fixture
def entorno(tmp_path):
    emb = DeterministicFakeEmbedding(size=64)
    store = indexar_corpus(cargar_corpus(), emb, directorio=str(tmp_path / "vs"))
    modelo = FakeMessagesListChatModel(
        responses=[AIMessage(content="Respuesta [1]", usage_metadata=TOKENS)] * 5)
    return store, emb, modelo


def test_registro_tiene_las_claves_y_las_tres_etapas(entorno):
    r = registrar_consulta("¿Qué es el Order ID?", *entorno, k=3)
    assert {"timestamp", "pregunta", "k", "tiempos_ms", "tiempo_total_ms", "tokens"} <= set(r)
    assert set(r["tiempos_ms"]) == {"embed_query", "busqueda_vectorial", "generacion"}
    assert len(r["chunks"]) == 3 and all(r["chunks"])


def test_subir_k_agranda_el_prompt(entorno):
    r3 = registrar_consulta("¿Qué es el Order ID?", *entorno, k=3)
    r6 = registrar_consulta("¿Qué es el Order ID?", *entorno, k=6)
    assert r6["prompt_caracteres"] > r3["prompt_caracteres"]


def test_costo_con_tarifas_de_flash_lite():
    # 1000 x 0.30/1M + 100 x 2.50/1M = 0.0003 + 0.00025
    assert calcular_costo(TOKENS) == pytest.approx(0.00055)
    assert calcular_costo(None) is None


def test_texto_de_acepta_lista_de_bloques():
    assert texto_de(AIMessage(content=[{"type": "text", "text": "hola"}])) == "hola"


def test_guardar_una_linea_por_consulta(tmp_path):
    archivo = tmp_path / "r.jsonl"
    guardar({"a": 1}, archivo)
    guardar({"a": 2}, archivo)
    lineas = archivo.read_text(encoding="utf-8").splitlines()
    assert [json.loads(l)["a"] for l in lineas] == [1, 2]


def test_preflight_detecta_problemas(tmp_path):
    gi = tmp_path / ".gitignore"
    gi.write_text(".env\n", encoding="utf-8")
    problemas = preflight_check(str(tmp_path / "vectorstore"), gi)
    assert len(problemas) == 2