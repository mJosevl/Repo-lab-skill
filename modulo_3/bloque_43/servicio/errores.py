"""Un único formato de error para toda la API: {"codigo", "mensaje", "campos"?}.

- 422: entrada inválida. Se informa el campo y la regla, nunca el valor recibido.
- 404 / 405: errores de ruta o de recurso.
- 503: el modelo no está disponible. Si es por configuración (falta la clave),
  se dice el motivo; si Gemini falla, mensaje genérico y el detalle al log.
- 500: cualquier otra cosa. Mensaje genérico; al log va solo método, ruta y tipo de excepción.
"""
import logging

from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

logger = logging.getLogger("servicio")
CODIGOS = {404: "no_encontrado", 405: "metodo_no_permitido"}


class ModeloNoDisponible(Exception):
    """El modelo o los embeddings no respondieron (cuota, red o caída del proveedor)."""


def error(estado, codigo, mensaje, **extra):
    contenido = {"codigo": codigo, "mensaje": mensaje, **extra}
    return JSONResponse(status_code=estado, content=contenido)


async def entrada_invalida(request, exc):
    campos = []
    for e in exc.errors():
        partes = [p for p in e["loc"][1:] if isinstance(p, str)]
        campos.append({"campo": ".".join(partes) or "cuerpo", "problema": e["msg"]})
    return error(422, "entrada_invalida", "La peticion no cumple el formato esperado.",
                 campos=campos)


async def error_http(request, exc):
    codigo = CODIGOS.get(exc.status_code, f"http_{exc.status_code}")
    return error(exc.status_code, codigo, str(exc.detail))


async def modelo_no_disponible(request, exc):
    logger.error("modelo no disponible en %s %s", request.method, request.url.path)
    motivo = getattr(exc, "motivo", None)       # solo ModeloNoListo: motivo de configuración
    if motivo:
        return error(503, "modelo_no_disponible", f"El modelo no esta disponible: {motivo}.")
    return error(503, "modelo_no_disponible",
                 "El modelo no responde en este momento. Intenta de nuevo en unos minutos.")


async def error_interno(request, exc):
    from bloque_43.servicio.contratos import ContratoIncumplido

    # Un incumplimiento de contrato se registra completo: su mensaje nunca trae valores.
    detalle = str(exc) if isinstance(exc, ContratoIncumplido) else type(exc).__name__
    logger.error("error interno en %s %s: %s", request.method, request.url.path, detalle)
    return error(500, "error_interno", "Ocurrio un error inesperado.")


def registrar(app):
    app.add_exception_handler(RequestValidationError, entrada_invalida)
    app.add_exception_handler(StarletteHTTPException, error_http)
    app.add_exception_handler(ModeloNoDisponible, modelo_no_disponible)
    app.add_exception_handler(Exception, error_interno)
