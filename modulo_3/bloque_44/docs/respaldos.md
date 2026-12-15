# Componentes de respaldo

## Inventario de piezas

| Pieza | Estado | Respaldo |
|---|---|---|
| Interfaz web y API | real | no necesita |
| Recuperación por palabras (cadena.py) | real, local y sin red | no necesita |
| Corpus de procedimientos | simulado a propósito: genérico, sin datos de clientes | no necesita |
| Modelo real (Gemini, rag.py) | integrado, pero puede faltar: sin clave en el contenedor, sin cuota (429) o con el proveedor caído | ModeloRespaldo |

## Respaldo del modelo

| Pieza incompleta | Respaldo | Mismo contrato | Cómo se activa | Cómo se ve | Condición de retiro |
|---|---|---|---|---|---|
| Modelo real (Gemini) | ModeloRespaldo en servicio/respaldo.py | generar(prompt) devuelve un texto; sin contexto responde "No tengo ese procedimiento" | MODELO=real y PERMITIR_RESPALDO=1 | /salud muestra modelo_activo: respaldo | la clave llega al contenedor sin escribirla en el compose ni en la imagen, y los tres tests de contrato del modelo real pasan sin omitirse (PROBAR_MODELO_REAL=1) |

Reglas de este proyecto:

- El respaldo nunca se activa solo: sin PERMITIR_RESPALDO=1, un modelo real no disponible produce un error 503 a la vista, y Docker marca la API como no sana.
- Antes del Bloque 41, sin clave el servicio pasaba en silencio al modo sin modelo. Eso se eliminó: ahora el modelo se pide con MODELO y el reemplazo se permite a propósito.
- Toda ejecución que use el respaldo lo declara en su registro (docs/registro_ejecucion.md).
- El respaldo se retira cuando se cumple la condición de la tabla; si se conserva, es solo para pruebas.
- Una falla de Gemini durante una consulta (cuota o red) sigue respondiendo 503: el respaldo no la tapa.
