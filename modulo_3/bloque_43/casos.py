"""Tabla de casos de nexo_desk: V- válidos, I- inválidos.

Los fragmentos de "contiene" sirven con Gemini y sin modelo: son la señal
del comportamiento (la fuente, la lista vacía, el código de error), no una frase.
"""
LARGA = "a" * 600

CASOS = [
    {"id": "V-01", "descripcion": "CA-02: microservicios caídos, cita PROC-10",
     "metodo": "POST", "ruta": "/consultas",
     "json": {"pregunta": "Se cayeron los microservicios del Control-M/Server, ¿qué hago?"},
     "estado": 200, "contiene": "PROC-10"},
    {"id": "V-02", "descripcion": "CA-03: pregunta fuera del corpus, fuentes vacías",
     "metodo": "POST", "ruta": "/consultas",
     "json": {"pregunta": "¿Cómo configuro una impresora en Windows?"},
     "estado": 200, "contiene": '"fuentes":[]'},
    {"id": "V-03", "descripcion": "ver un procedimiento existente",
     "metodo": "GET", "ruta": "/procedimientos/PROC-10",
     "estado": 200, "contiene": "microservicios"},
    {"id": "V-04", "descripcion": "comprobación de salud",
     "metodo": "GET", "ruta": "/salud",
     "estado": 200, "contiene": '"estado":"ok"'},
    {"id": "V-05", "descripcion": "CA-01: espacios sobrantes se recortan, no se rechazan",
     "metodo": "POST", "ruta": "/consultas",
     "json": {"pregunta": "   ¿Cómo veo el estado de todos los agentes desde el server?   "},
     "estado": 200, "contiene": '"fuentes"'},
    {"id": "V-06", "descripcion": "CA-05: revisión diaria con el CA caído marca ALERTA",
     "metodo": "POST", "ruta": "/revision", "json": {"estado": "estado_ca_caido"},
     "estado": 200, "contiene": '"resultado":"ALERTA"'},
    {"id": "V-07", "descripcion": "lista de estados simulados",
     "metodo": "GET", "ruta": "/revision/estados",
     "estado": 200, "contiene": "estado_ok"},
    {"id": "I-01", "descripcion": "falta el campo pregunta",
     "metodo": "POST", "ruta": "/consultas", "json": {},
     "estado": 422, "contiene": "entrada_invalida"},
    {"id": "I-02", "descripcion": "pregunta vacía",
     "metodo": "POST", "ruta": "/consultas", "json": {"pregunta": ""},
     "estado": 422, "contiene": "at least 3 characters"},
    {"id": "I-03", "descripcion": "pregunta solo con espacios",
     "metodo": "POST", "ruta": "/consultas", "json": {"pregunta": "   "},
     "estado": 422, "contiene": "at least 3 characters"},
    {"id": "I-04", "descripcion": "pregunta de 600 caracteres (tope de costo)",
     "metodo": "POST", "ruta": "/consultas", "json": {"pregunta": LARGA},
     "estado": 422, "contiene": "at most 500 characters"},
    {"id": "I-05", "descripcion": "pregunta con tipo incorrecto",
     "metodo": "POST", "ruta": "/consultas", "json": {"pregunta": 123},
     "estado": 422, "contiene": "valid string"},
    {"id": "I-06", "descripcion": "cuerpo que no es JSON válido",
     "metodo": "POST", "ruta": "/consultas", "contenido": '{"pregunta": ',
     "estado": 422, "contiene": "JSON decode error"},
    {"id": "I-07", "descripcion": "identificador de procedimiento mal formado",
     "metodo": "GET", "ruta": "/procedimientos/ABC",
     "estado": 422, "contiene": "proc_id"},
    {"id": "I-08", "descripcion": "procedimiento que no existe",
     "metodo": "GET", "ruta": "/procedimientos/PROC-99",
     "estado": 404, "contiene": "no_encontrado"},
    {"id": "I-09", "descripcion": "método no permitido en /consultas",
     "metodo": "GET", "ruta": "/consultas",
     "estado": 405, "contiene": "metodo_no_permitido"},
    {"id": "I-10", "descripcion": "ruta que no existe",
     "metodo": "GET", "ruta": "/ruta-inexistente",
     "estado": 404, "contiene": "no_encontrado"},
    {"id": "I-11", "descripcion": "método no permitido en /salud",
     "metodo": "POST", "ruta": "/salud", "json": {},
     "estado": 405, "contiene": "metodo_no_permitido"},
    {"id": "I-12", "descripcion": "revisión con un nombre de estado que intenta salir de la carpeta",
     "metodo": "POST", "ruta": "/revision", "json": {"estado": "../servicio/config"},
     "estado": 422, "contiene": "estado"},
    {"id": "I-13", "descripcion": "revisión de un estado que no existe",
     "metodo": "POST", "ruta": "/revision", "json": {"estado": "estado_inexistente"},
     "estado": 404, "contiene": "no_encontrado"},
]


def ejecutar_caso(cliente, caso):
    """Envia el caso con cualquier cliente que tenga .request()."""
    if "contenido" in caso:
        r = cliente.request(
            caso["metodo"],
            caso["ruta"],
            content=caso["contenido"],
            headers={"Content-Type": "application/json"},
        )
    else:
        r = cliente.request(caso["metodo"], caso["ruta"], json=caso.get("json"))
    ok = r.status_code == caso["estado"] and caso["contiene"] in r.text
    return ok, r.status_code, r.text
