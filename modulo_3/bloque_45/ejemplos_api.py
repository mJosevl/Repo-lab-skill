"""Ejemplos que ilustran la API de nexo_desk. Se ejecutan al generar docs/api.md.

Cada ejemplo es una petición real: la respuesta que aparece en la
documentación es la que el servicio devuelve, no una escrita a mano.
"entorno" fija variables solo para ese ejemplo (None = sin la variable).
"""

MICROSERVICIOS = "Se cayeron los microservicios del Control-M/Server, ¿qué hago?"

EJEMPLOS = [
    {"id": "E-01", "titulo": "El servicio esta listo", "metodo": "GET", "ruta": "/salud"},
    {
        "id": "E-02", "titulo": "Una pregunta que el corpus responde",
        "metodo": "POST", "ruta": "/consultas", "json": {"pregunta": MICROSERVICIOS},
    },
    {
        "id": "E-03", "titulo": "Una pregunta legitima que el corpus no cubre (200, no es un error)",
        "metodo": "POST", "ruta": "/consultas",
        "json": {"pregunta": "¿Cómo configuro una impresora en Windows?"},
    },
    {
        "id": "E-04", "titulo": "Falta el campo pregunta",
        "metodo": "POST", "ruta": "/consultas", "json": {"question": "microservicios caidos"},
    },
    {"id": "E-05", "titulo": "Un procedimiento que existe", "metodo": "GET",
     "ruta": "/procedimientos/PROC-06"},
    {"id": "E-06", "titulo": "Un procedimiento que no existe", "metodo": "GET",
     "ruta": "/procedimientos/PROC-99"},
    {"id": "E-07", "titulo": "Un identificador mal formado", "metodo": "GET",
     "ruta": "/procedimientos/10"},
    {"id": "E-08", "titulo": "Los estados simulados que se pueden revisar", "metodo": "GET",
     "ruta": "/revision/estados"},
    {
        "id": "E-09", "titulo": "Revision de un ambiente con un agente caido",
        "metodo": "POST", "ruta": "/revision", "json": {"estado": "estado_agente_caido"},
    },
    {
        "id": "E-10", "titulo": "Un estado bien escrito que no existe",
        "metodo": "POST", "ruta": "/revision", "json": {"estado": "estado_inexistente"},
    },
    {
        "id": "E-11", "titulo": "Un nombre de estado que intenta salir de la carpeta",
        "metodo": "POST", "ruta": "/revision", "json": {"estado": "../servicio/config"},
    },
    {
        "id": "E-12", "titulo": "Se pide Gemini y no esta disponible",
        "metodo": "GET", "ruta": "/salud",
        "entorno": {"MODELO": "real", "GEMINI_API_KEY": None},
    },
    {
        "id": "E-13", "titulo": "Una consulta cuando Gemini no esta disponible",
        "metodo": "POST", "ruta": "/consultas", "json": {"pregunta": MICROSERVICIOS},
        "entorno": {"MODELO": "real", "GEMINI_API_KEY": None},
    },
    {
        "id": "E-14", "titulo": "Una revision con alertas cuando Gemini no esta disponible",
        "metodo": "POST", "ruta": "/revision", "json": {"estado": "estado_agente_caido"},
        "entorno": {"MODELO": "real", "GEMINI_API_KEY": None},
    },
    {
        "id": "E-15", "titulo": "Una revision sin alertas no necesita el modelo (200)",
        "metodo": "POST", "ruta": "/revision", "json": {"estado": "estado_ok"},
        "entorno": {"MODELO": "real", "GEMINI_API_KEY": None},
    },
]

# Lo que el contrato no explica y quien usa la API necesita.
SALUD_CAMPOS = {
    "estado": "ok si hay un modelo que pueda responder; error si no (HTTP 503).",
    "entorno": "Valor de ENTORNO: desarrollo o produccion.",
    "modelo": "configurado si hay GEMINI_API_KEY; sin clave si no. Sin clave no es un error.",
    "modelo_activo": "Quien atiende ahora: simulado, real o respaldo. Con estado error, ninguno.",
    "motivo": "Solo con estado error: por que no hay modelo.",
}
REVISION_CAMPOS = {
    "fecha, hora": "Momento de la revision, en la zona ZONA_HORARIA. En los ejemplos se muestran como AAAA-MM-DD y HH:MM:SS.",
    "resumen": "Cuantos puntos de control quedaron OK y cuantos en ALERTA.",
    "puntos": "Un elemento por punto de control: punto, resultado (OK o ALERTA) y detalle.",
    "procedimiento": "Solo en ALERTA: los pasos para el operador y las fuentes que los respaldan.",
    "informe": "Archivo donde quedo guardada la revision, desde la carpeta del proyecto: sin Docker, en servicio/informes; con Docker, en el volumen informes.",
}
