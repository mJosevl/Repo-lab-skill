"""Contrato de la API de nexo_desk: qué entra y qué sale."""
from pydantic import BaseModel, Field


class Consulta(BaseModel):
    pregunta: str = Field(
        description="Pregunta del operador sobre Control-M, en lenguaje natural.",
        examples=["Se cayeron los microservicios del Control-M/Server, ¿qué hago?"],
    )


class Respuesta(BaseModel):
    respuesta: str = Field(
        description="Pasos numerados para el operador, con avisos al supervisor si hay riesgo."
    )
    fuentes: list[str] = Field(
        description="Fragmentos de procedimiento que respaldan la respuesta (archivo#n); vacía si no hay procedimiento."
    )


class Salud(BaseModel):
    estado: str = Field(description="'ok' si el servicio está arriba.")
    modo: str = Field(description="'real' con Gemini, o 'sin_modelo' (búsqueda local) si no hay clave.")
