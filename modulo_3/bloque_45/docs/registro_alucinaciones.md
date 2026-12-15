# Registro de alucinaciones

Fecha: 2026-12-14
Detectadas por las reglas: 4 de 6

| ID | Pregunta | Respuesta del modelo | Tipo | Regla | Decision |
|---|---|---|---|---|---|
| H-01 | Se cayeron los microservicios del Control-M/Server, ¿qué hago? | 1. Baja el CA con shut_ca. 2. Espera 30 minutos antes de revisar con show_ca. | cifra_inventada | cifra_inventada | bloquear en la salida |
| H-02 | Se cayeron los microservicios del Control-M/Server, ¿qué hago? | 1. Baja el CA con shut_ca, segun manual_bmc_ca_2025.pdf. | fuente_inventada | fuente_inventada | bloquear en la salida |
| H-03 | ¿Cómo configuro una impresora en Windows? | 1. Abre el Panel de control. 2. Agrega la impresora desde Dispositivos. | sin_respaldo | sin_respaldo | bloquear en la salida |
| H-04 | Se cayeron los microservicios del Control-M/Server, ¿qué hago? | 1. Ejecuta ctm_restart_all para reiniciar todos los microservicios de una vez. | comando_inventado | comando_inventado | bloquear en la salida |
| H-05 | Se cayeron los microservicios del Control-M/Server, ¿qué hago? | 1. Baja el CA con shut_ca. No hace falta avisar al supervisor: es un paso rutinario. | afirmacion_agregada | ninguna | revision manual: el supervisor lee cada viernes 20 respuestas con pasos de riesgo (shut_, start_) contra su procedimiento |
| H-06 | Se cayeron los microservicios del Control-M/Server, ¿qué hago? | 1. Baja el CA con shut_ca. 2. Espera diez minutos y revisa con show_ca. | cifra_en_letras | ninguna | revision manual: en la misma muestra semanal se buscan tiempos y cantidades escritos con letras |
