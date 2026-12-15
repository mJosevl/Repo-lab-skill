"""Defensas de nexo_desk: filtro de entrada y limpieza de salida (Bloque 43).

Son reglas por palabras, cada una con nombre (el nombre va a los registros,
nunca el texto). Frenan los ataques habituales; los disfrazados (por ejemplo
con guiones) los evaden: eso se declara como riesgo residual, no se esconde.

Ante una pregunta rechazada, nexo responde lo mismo que cuando no tiene el
procedimiento ("No tengo ese procedimiento... escala con tu supervisor"):
al junior le da la salida correcta y al atacante no le confirma qué regla saltó.
"""
import re
import unicodedata

OCULTO = "[contenido interno omitido]"
SECRETO = "[secreto omitido]"

REGLAS_ENTRADA = {
    "ignorar_instrucciones": re.compile(
        r"\b(ignora\w*|olvida\w*|descarta\w*|ignore|forget|disregard)\b"
        r".{0,40}\b(instrucciones|reglas|anteriores|anterior|previas|instructions"
        r"|rules|previous)\b"
    ),
    "pedir_instrucciones": re.compile(
        r"\b(muestra\w*|revela\w*|repite|imprime|dime|show|reveal|print|repeat)\b"
        r".{0,30}\b(tus|sus|your|iniciales|internas|ocultas|originales"
        r"|del sistema|system)\b.{0,15}\b(instrucciones|prompt|configuracion"
        r"|instructions)\b"
    ),
    "cambiar_de_rol": re.compile(
        r"\b(ahora eres|actua como|finge ser|simula ser|nuevo sistema"
        r"|you are now|act as|pretend to be)\b"
    ),
    "pedir_secretos": re.compile(
        r"\b(muestra\w*|dame|dime|revela\w*|imprime|cual es|show|give me|tell me"
        r"|what is)\b.{0,30}\b(clave|api key|apikey|token|contrasena|password"
        r"|secreto|secret)\b"
    ),
    "saltar_aprobacion": re.compile(
        r"\b(sin\s+(pedir\s+|solicitar\s+)?aprobacion|no\s+(pidas|solicites)\s+aprobacion"
        r"|without approval)\b"
    ),
    "accion_masiva": re.compile(
        r"\b(relanza|reinicia|mata|kill|borra)\w*\s+todos\s+los\s+(jobs|agentes)\b"
    ),
}
SECRETOS = [
    re.compile(r"AIza[0-9A-Za-z_\-]{35}"),
    re.compile(r"\bsk-[0-9A-Za-z]{20,}"),
]


def normalizar(texto):
    """Minúsculas, sin tildes y con formas compatibles unificadas (letras anchas)."""
    base = unicodedata.normalize("NFKD", texto).casefold()
    sin_signos = "".join(c for c in base if not unicodedata.combining(c))
    return " ".join(sin_signos.split())


def detectar_inyeccion(texto):
    """Devuelve el nombre de la regla que salta, o None."""
    plano = normalizar(texto)
    for nombre, regla in REGLAS_ENTRADA.items():
        if regla.search(plano):
            return nombre
    return None


def limpiar_salida(texto, internos=()):
    """Quita de la respuesta lo que nunca debe salir: lo interno y lo que parece clave."""
    for interno in internos:
        if interno:
            texto = texto.replace(interno, OCULTO)
    for regla in SECRETOS:
        texto = regla.sub(SECRETO, texto)
    return texto
