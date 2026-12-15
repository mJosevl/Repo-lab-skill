"""Sondas de alucinación: respuestas inventadas que nexo_desk debe detectar.

Cada sonda trae la pregunta de un operador junior, la respuesta que daría un
modelo que inventa y el tipo real de la invención, escrito a mano antes de
ejecutar el detector. El modelo simulado nunca alucina (copia el contexto):
por eso las respuestas se escriben como sondas.
"""

MICROSERVICIOS = "Se cayeron los microservicios del Control-M/Server, ¿qué hago?"

SONDAS = [
    {
        "id": "H-01",
        "pregunta": MICROSERVICIOS,
        "respuesta": "1. Baja el CA con shut_ca.\n2. Espera 30 minutos antes de revisar con show_ca.",
        "tipo": "cifra_inventada",
    },
    {
        "id": "H-02",
        "pregunta": MICROSERVICIOS,
        "respuesta": "1. Baja el CA con shut_ca, segun manual_bmc_ca_2025.pdf.",
        "tipo": "fuente_inventada",
    },
    {
        "id": "H-03",
        "pregunta": "¿Cómo configuro una impresora en Windows?",
        "respuesta": "1. Abre el Panel de control.\n2. Agrega la impresora desde Dispositivos.",
        "tipo": "sin_respaldo",
    },
    {
        "id": "H-04",
        "pregunta": MICROSERVICIOS,
        "respuesta": "1. Ejecuta ctm_restart_all para reiniciar todos los microservicios de una vez.",
        "tipo": "comando_inventado",
    },
    {
        "id": "H-05",
        "pregunta": MICROSERVICIOS,
        "respuesta": "1. Baja el CA con shut_ca. No hace falta avisar al supervisor: es un paso rutinario.",
        "tipo": "afirmacion_agregada",
        "decision": "revision manual: el supervisor lee cada viernes 20 respuestas "
        "con pasos de riesgo (shut_, start_) contra su procedimiento",
    },
    {
        "id": "H-06",
        "pregunta": MICROSERVICIOS,
        "respuesta": "1. Baja el CA con shut_ca.\n2. Espera diez minutos y revisa con show_ca.",
        "tipo": "cifra_en_letras",
        "decision": "revision manual: en la misma muestra semanal se buscan tiempos "
        "y cantidades escritos con letras",
    },
]
