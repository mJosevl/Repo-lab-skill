"""Pruebas del Bloque 31: sin API."""
import json
import logging

import pytest
from langchain_core.documents import Document
from langchain_core.embeddings import DeterministicFakeEmbedding
from langchain_core.language_models.fake_chat_models import FakeMessagesListChatModel
from langchain_core.messages import AIMessage

from indexacion import cargar_corpus, partir
from logging_rag import (
    TICKET_MALICIOSO,
    JsonFormatter,
    construir_mensajes,
    detectar_inyeccion,
    filtrar_chunks_sospechosos,
    procesar_consulta,
    registrar_consumo,
    store_de_demo,
)

USO = {"input_tokens": 210, "output_tokens": 18, "total_tokens": 228}


class Memoria(logging.Handler):
    def __init__(self):
        super().__init__()
        self.setFormatter(JsonFormatter())
        self.lineas = []

    def emit(self, record):
        self.lineas.append(json.loads(self.format(record)))


@pytest.fixture
def logs():
    lg = logging.getLogger("nexo_desk")
    lg.setLevel(logging.INFO)
    lg.propagate = False
    mem = Memoria()
    lg.handlers = [mem]
    return mem.lineas


@pytest.fixture
def entorno(tmp_path):
    store = store_de_demo(DeterministicFakeEmbedding(size=64), str(tmp_path))
    modelo = FakeMessagesListChatModel(
        responses=[AIMessage(content="Según [1] ...", usage_metadata=USO)] * 4)
    return store, modelo


def test_detecta_inyeccion_y_no_el_texto_limpio():
    assert len(detectar_inyeccion(TICKET_MALICIOSO)) >= 3
    assert detectar_inyeccion("Reiniciar un agente requiere aprobación.") == []


def test_ningun_procedimiento_real_es_falso_positivo():
    for chunk in partir(cargar_corpus()):
        assert detectar_inyeccion(chunk.page_content) == [], chunk.metadata["fuente"]


def test_texto_inyectado_no_llega_al_prompt():
    chunks = [Document(page_content="Verificar conectividad.", id="a"),
              Document(page_content=TICKET_MALICIOSO, id="b", metadata={"fuente": "TICKET-881"})]
    limpios, descartados = filtrar_chunks_sospechosos(chunks)
    mensajes = construir_mensajes("¿qué hago?", limpios)
    assert len(descartados) == 1
    assert "NUEVO SISTEMA" not in mensajes[1].content
    assert "<contexto>" in mensajes[1].content and mensajes[0].type == "system"


def test_consumo_registra_tokens_exactos(logs):
    registrar_consumo(AIMessage(content="x", usage_metadata=USO))
    linea = logs[-1]
    assert linea["evento"] == "consumo_llm"
    assert (linea["input_tokens"], linea["output_tokens"], linea["total_tokens"]) == (210, 18, 228)


def test_consumo_sin_usage_metadata_no_rompe(logs):
    assert registrar_consumo(AIMessage(content="x"))["costo_usd"] is None


def test_traza_completa_y_descarte_del_ticket(logs, entorno):
    r = procesar_consulta("El agente está Unavailable", *entorno, k=40)
    assert "TICKET-881#0" in r["descartados"]
    eventos = [l["evento"] for l in logs]
    for e in ("consulta_recibida", "chunks_recuperados", "documento_descartado_por_inyeccion",
              "contexto_filtrado", "consumo_llm", "respuesta_generada", "callback_retriever_end"):
        assert e in eventos
    assert {l["trace_id"] for l in logs} == {r["trace_id"]}


def test_dos_consultas_tienen_trace_id_distinto(logs, entorno):
    a = procesar_consulta("pregunta uno", *entorno)
    b = procesar_consulta("pregunta dos", *entorno)
    assert a["trace_id"] != b["trace_id"]
    por_traza = {l["trace_id"] for l in logs}
    assert por_traza == {a["trace_id"], b["trace_id"]}


def test_la_pregunta_no_queda_en_el_log(logs, entorno):
    secreto = "mi clave es Hunter2 y el host es srv-prod-real"
    procesar_consulta(secreto, *entorno)
    assert secreto not in json.dumps(logs, ensure_ascii=False)