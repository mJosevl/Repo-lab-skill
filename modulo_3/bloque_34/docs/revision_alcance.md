@'
# Revisión del alcance
Revisor: María José Villarroel (autorrevisión)
Fecha: 2026-12-10

- Hallazgo 1 (criterio 3): La sección 3 promete respuestas en pasos para un operador junior, pero no dice qué componente ya construido lo respalda.
  Decisión: aceptado. Cambio: la sección 3 indica que RF-05 se logra con el prompt versionado en registro_prompts.py del Bloque 32.

- Hallazgo 2 (criterio 5): La revisión diaria (H4) es la funcionalidad central y queda después del contenedor (H3).
  Decisión: rechazado. Motivo: el contenedor es la pieza que nunca he usado y conviene descubrir sus problemas temprano; la revisión diaria son reglas simples sobre un JSON y reutiliza el RAG de H2.

- Hallazgo 3 (criterio 2): RF-06 (clasificación de tickets) figura como deseable, pero el script de presupuesto lo deja fuera porque no cabe.
  Decisión: aplazado. Se vuelve a evaluar al terminar H4 con las horas que sobren.

Acierto: los criterios de los RNF reutilizan las cifras de la sección 2 (5 segundos, 0,90, 100 %, 10 minutos), así que no hay que reinterpretar nada.
'@ | Set-Content -Encoding utf8 docs\revision_alcance.md
python verificar_ficha_completa.py