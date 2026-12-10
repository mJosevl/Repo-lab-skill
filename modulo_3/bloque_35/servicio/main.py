"""Capa HTTP de nexo_desk: cada endpoint llama a una sola función de logica.py."""
from fastapi import FastAPI

from servicio import logica
from servicio.esquemas import Consulta, Respuesta, Salud

app = FastAPI(
    title="nexo_desk",
    version="0.1.0",
    description=(
        "Asistente para el operador junior de Control-M: responde con pasos "
        "numerados y la fuente de cada uno. No ejecuta nada; solo guía."
    ),
)


@app.get("/salud", response_model=Salud, tags=["sistema"], summary="Comprobar el servicio")
def salud():
    """Indica si el servicio está arriba y si responde con Gemini o sin modelo."""
    return Salud(estado="ok", modo=logica.modo())


@app.post(
    "/consultas",
    response_model=Respuesta,
    tags=["consultas"],
    summary="Consultar los procedimientos",
)
def consultar(consulta: Consulta):
    """Devuelve los pasos a seguir y los fragmentos de procedimiento que los respaldan.

    Si no hay un procedimiento para la pregunta, responde "No tengo ese
    procedimiento" y la lista de fuentes va vacía.
    """
    texto, fuentes = logica.responder(consulta.pregunta)
    return Respuesta(respuesta=texto, fuentes=fuentes)
