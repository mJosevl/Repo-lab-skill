"""Contrato de la API de nexo_desk: qué entra y qué sale, incluidos los errores."""
from pydantic import BaseModel, ConfigDict, Field


class Consulta(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    pregunta: str = Field(
        min_length=3,
        max_length=500,
        description="Pregunta del operador sobre Control-M, entre 3 y 500 caracteres.",
        examples=["Se cayeron los microservicios del Control-M/Server, ¿qué hago?"],
    )


class Respuesta(BaseModel):
    respuesta: str = Field(
        description="Pasos numerados para el operador, con avisos al supervisor si hay riesgo."
    )
    fuentes: list[str] = Field(
        description="Fragmentos de procedimiento que respaldan la respuesta (archivo#n); vacía si no hay procedimiento."
    )


class Procedimiento(BaseModel):
    id: str = Field(description="Identificador del procedimiento, por ejemplo PROC-10.")
    titulo: str = Field(description="Título del procedimiento.")
    archivo: str = Field(description="Archivo del corpus donde está el procedimiento.")


class Salud(BaseModel):
    estado: str = Field(description="'ok' si hay un modelo que atiende; 'error' si no (HTTP 503).")
    entorno: str = Field(description="Configuración ENTORNO: 'desarrollo' o 'produccion'.")
    modelo: str = Field(description="'configurado' si hay clave de Gemini, 'sin clave' si no. Nunca muestra la clave.")
    modelo_activo: str = Field(
        description="Quién atiende: 'simulado', 'respaldo' (reemplazo declarado del real), 'real' o 'ninguno'."
    )
    motivo: str | None = Field(default=None, description="Por qué no hay modelo, si estado es 'error'.")


class CampoInvalido(BaseModel):
    campo: str = Field(description="Campo que no cumple la regla.")
    problema: str = Field(description="Qué regla incumple.")


class ErrorRespuesta(BaseModel):
    codigo: str = Field(description="Código estable del error, para comparar desde un programa.")
    mensaje: str = Field(description="Explicación legible del error.")
    campos: list[CampoInvalido] | None = Field(
        default=None, description="Detalle por campo, solo en errores de entrada."
    )
