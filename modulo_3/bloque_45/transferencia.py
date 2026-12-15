"""Registro de la prueba de transferencia con una persona que no conoce nexo_desk.

La persona lo pone en marcha usando solo README.md y docs/api.md, mientras quien
lo hizo la observa sin ayudarla. Aquí se anota lo que pasó, no lo que se quiso
decir. La guía de la sesión está en docs/guia_transferencia.md.

Se completa DESPUÉS de cada sesión real: no se inventan observaciones.

Formato de una pasada:
    {"numero": 1, "minutos": 34, "preguntas_al_autor": 2, "llego_a_respuesta": True}
Formato de una observación (documentacion o entorno lleva "verificacion";
producto lleva "ref" con su limitación LIM-xx de docs/limitaciones.md):
    {"id": "T-01", "pasada": 1, "momento": "usar la API",
     "que_paso": "...", "pregunto": True, "causa": "documentacion",
     "arreglo": "...", "verificacion": ("docs/api.md", "frase que debe aparecer"),
     "estado": "resuelta"}
"""

LECTOR = "pendiente: nombre o rol de quien hace la prueba, y su sistema operativo"
META = {"minutos": 30, "preguntas": 0}
CAUSAS = ("documentacion", "entorno", "expectativa", "producto")
ESTADOS = ("resuelta", "declarada")

PASADAS = []

OBSERVACIONES = []
