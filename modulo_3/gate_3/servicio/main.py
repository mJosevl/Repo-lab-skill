"""Capa HTTP de nexo_desk: cada endpoint llama a una sola función de logica.py."""
from typing import Annotated

from fastapi import FastAPI, HTTPException, Path
from fastapi.responses import JSONResponse

from servicio import config, logica, respaldo, revision
from servicio.errores import registrar
from servicio.esquemas import (
    Consulta,
    ErrorRespuesta,
    EstadoSimulado,
    InformeRevision,
    Procedimiento,
    Respuesta,
    Salud,
    SolicitudRevision,
)

app = FastAPI(
    title="nexo_desk",
    version="0.4.0",
    description=(
        "Asistente para el operador junior de Control-M: responde con pasos "
        "numerados y la fuente de cada uno, y hace la revisión diaria sobre "
        "estados simulados. No ejecuta nada; solo guía. "
        "Todos los errores usan el formato {codigo, mensaje, campos}."
    ),
)
registrar(app)

ERROR_404 = {404: {"model": ErrorRespuesta, "description": "El recurso pedido no existe."}}
ERROR_422 = {422: {"model": ErrorRespuesta, "description": "Entrada inválida."}}
ERROR_503 = {503: {"model": ErrorRespuesta, "description": "El modelo no responde."}}


@app.get(
    "/salud",
    response_model=Salud,
    response_model_exclude_none=True,
    tags=["sistema"],
    summary="Comprobar el servicio",
    responses={503: {"model": Salud, "description": "No hay modelo que atienda."}},
)
def salud():
    """Dice si el servicio está arriba, qué modelo atiende y si hay clave (sin mostrarla).

    Si se pidió el modelo real, no está y no se permitió el respaldo, responde
    503: el control de salud de Docker marca el contenedor como no sano.
    """
    datos = {
        "entorno": config.entorno(),
        "modelo": "configurado" if config.modelo_configurado() else "sin clave",
    }
    try:
        activo = respaldo.elegir_modelo().nombre
    except respaldo.ModeloNoListo as error:
        datos |= {"estado": "error", "modelo_activo": "ninguno", "motivo": error.motivo}
        return JSONResponse(datos, status_code=503)
    return Salud(estado="ok", modelo_activo=activo, **datos)


@app.post(
    "/consultas",
    response_model=Respuesta,
    tags=["consultas"],
    summary="Consultar los procedimientos",
    responses={**ERROR_422, **ERROR_503},
)
def consultar(consulta: Consulta):
    """Devuelve los pasos a seguir y los fragmentos de procedimiento que los respaldan.

    Si no hay un procedimiento para la pregunta, responde "No tengo ese
    procedimiento" y la lista de fuentes va vacía.
    """
    texto, fuentes = logica.responder(consulta.pregunta)
    return Respuesta(respuesta=texto, fuentes=fuentes)


@app.get(
    "/procedimientos/{proc_id}",
    response_model=Procedimiento,
    tags=["procedimientos"],
    summary="Ver un procedimiento del corpus",
    responses={**ERROR_404, **ERROR_422},
)
def ver_procedimiento(
    proc_id: Annotated[
        str,
        Path(pattern=r"^PROC-\d{2}$", description="Identificador con formato PROC-00.",
             examples=["PROC-10"]),
    ],
):
    """Devuelve el título y el archivo del procedimiento indicado.

    El texto completo está en servicio/corpus/, en el archivo que indica el campo archivo.
    """
    datos = logica.procedimiento(proc_id)
    if datos is None:
        raise HTTPException(404, f"No existe el procedimiento {proc_id}.")
    return Procedimiento(**datos)


@app.get(
    "/revision/estados",
    response_model=list[EstadoSimulado],
    tags=["revision diaria"],
    summary="Listar los estados simulados",
)
def listar_estados():
    """Estados simulados del ambiente que se pueden revisar (sin datos de clientes)."""
    return revision.estados_disponibles()


@app.post(
    "/revision",
    response_model=InformeRevision,
    response_model_exclude_none=True,
    tags=["revision diaria"],
    summary="Revisión diaria del ambiente",
    responses={**ERROR_404, **ERROR_422, **ERROR_503},
)
def revisar(solicitud: SolicitudRevision):
    """Revisa un estado simulado: cada punto OK o ALERTA, el procedimiento de cada
    alerta con su fuente, y el informe guardado como
    servicio/informes/revision_AAAA-MM-DD_HHMMSS_<estado>.json (dos revisiones no se pisan).

    Las reglas no usan el modelo; el procedimiento de cada alerta sí. Por eso, si se
    pidió Gemini y no está disponible, responde 503 solo cuando hay alguna ALERTA.
    """
    try:
        return revision.revisar(solicitud.estado, logica.responder)
    except revision.EstadoNoEncontrado:
        raise HTTPException(404, f"No existe el estado simulado {solicitud.estado}.") from None
