# Decisión de personalización · nexo_desk

_Medición del 2026-11-26 con gemini-3.5-flash-lite._

## 1. El problema
nexo_desk clasifica cada ticket del operador (área, prioridad y si requiere aprobación) y otro componente usa ese resultado para enrutar. Si la respuesta no es exactamente el JSON esperado, el enrutador falla. Medí 20 tickets: con un prompt normal, **9 de 20** (45 %) no cumplieron el formato; con salida estructurada de Gemini, **0 de 20** (0 %).

## 2. Resultado del método de decisión

| Pregunta | Respuesta | Evidencia |
|---|---|---|
| informacion_cambia_seguido | False | Las 3 áreas, 3 prioridades y la regla de aprobación son fijas; no cambiaron en los bloques 19 a 29. |
| problema_de_formato_o_tono | True | Medí 20 respuestas reales: 9 de 20 no cumplen el JSON (umbral: 3). |
| dataset_grande_y_de_calidad | False | Tengo 12 ejemplos etiquetados (< 200) y validados con 0 problemas. |
| presupuesto_limitado_o_iterar_rapido | True | Plan gratis de Gemini (cuota por minuto, ya me dio 429) y tuning no habilitado: 0 entrenamientos pagados. |
| necesita_multiples_variantes | False | Un solo clasificador para todo nexo_desk; sin versiones por cliente. |

**Con las respuestas actuales (prompt normal):**

- PEFT: 3 puntos
- RAG: 2 puntos
- Fine-tuning completo: 1 puntos

Mejor puntuada: **PEFT**.

**Repetido con salida estructurada (cambia solo la pregunta de formato):**

- RAG: 2 puntos
- PEFT: 1 puntos
- Fine-tuning completo: 0 puntos

Mejor puntuada: **RAG**.

Análisis de sensibilidad (una respuesta invertida a la vez, caso prompt normal):

- informacion_cambia_seguido -> True: ['RAG'] [CAMBIA]
- problema_de_formato_o_tono -> False: ['RAG'] [CAMBIA]
- dataset_grande_y_de_calidad -> True: ['PEFT'] [igual]
- presupuesto_limitado_o_iterar_rapido -> False: ['PEFT'] [igual]
- necesita_multiples_variantes -> True: ['PEFT'] [igual]

## 3. Técnica elegida y por qué
**No personalizo el modelo por ahora; nexo_desk sigue con RAG + salida estructurada.** Con prompt normal el método recomienda PEFT, porque 9 de 20 respuestas fallan. Pero la salida estructurada (gratis, sin entrenar) bajó las fallas a 0 de 20, bajo el umbral de 3. Con esa evidencia la pregunta de formato pasa a False y el método da RAG: el único punto que queda es el de presupuesto limitado, o sea, no hay un problema que justifique entrenar. RAG sí se mantiene para lo que de verdad falta: los procedimientos de Control-M. PEFT queda como plan B si con más tickets reales las fallas vuelven a superar 3 de 20.

## 4. Qué necesitaría para ejecutarla
- **Hoy:** 12 ejemplos etiquetados y validados (4 por área), RAG funcionando con 7 procedimientos (34 chunks), recall@3 = 0,96 (Bloque 27).
- **Para PEFT (si se activa):** meta de 60 ejemplos (20 por área). Faltan **48**: 3.52 h de etiquetado a 4 min por ticket + revisión del 20 % (US$ 70.4 a tarifa de ejemplo), más tener el tuning habilitado en la cuenta.
- **Para el RAG:** ningún corpus faltante para la práctica; en producción faltarían los procedimientos reales del equipo, que no se suben al repo.
