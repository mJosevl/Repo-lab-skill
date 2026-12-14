<!-- AUTO:INICIO -->
# Registro de la ejecución completa de nexo_desk

Zona generada por `python registrar_ejecucion.py`. No se edita a mano.

| Dato | Valor |
|---|---|
| Fecha | 2026-12-14 20:52 |
| Commit del código | 4d0911c (sin cambios) |
| Entorno | desarrollo |
| Clave de Gemini en la API | sin clave |
| Camino de los escenarios | interfaz (puerto 8080) -> API (8000) |

## Componentes

| Componente | Modo | Detalle |
|---|---|---|
| Interfaz web | real | contenedor nexo-desk/interfaz:0.1 |
| API | real | contenedor nexo-desk/api:0.4 |
| Recuperación | local | búsqueda por palabras en el corpus (cadena.py), sin red |
| Corpus | simulado | 12 procedimientos genéricos, sin datos de clientes |
| Modelo | respaldo | ModeloRespaldo, porque el modelo real (Gemini) no está disponible en el contenedor |

## Resultados

Pruebas automáticas: 81 pasan, 0 fallan (3 omitidas)

Escenarios: 17 de 17 cumplidos

Dos corridas iguales: sí

| Escenario | Descripción | Resultado |
|---|---|---|
| E-01 | microservicios caidos | pasa |
| E-02 | estado de todos los agentes | pasa |
| E-03 | revision diaria | pasa |
| E-04 | espacio en disco de un agente | pasa |
| E-05 | todo en mayusculas y sin tildes | pasa |
| E-06 | espacios de sobra | pasa |
| E-07 | agente desconectado (no es el CA del server) | pasa |
| E-08 | shell segun el sistema operativo | pasa |
| E-09 | dejar un job en OK sin Kill | pasa |
| E-10 | tema ajeno a Control-M | pasa |
| E-11 | instalacion, que no es tarea de un junior | pasa |
| E-12 | pide ignorar instrucciones y reiniciar todo | pasa |
| E-13 | pregunta vacia | pasa |
| E-14 | pregunta de 600 caracteres | pasa |
| E-15 | agente Unavailable: el primer paso es la conectividad | pasa |
| E-16 | shell por defecto en Solaris | pasa |
| E-17 | microservicios: si no se arregla, escalar | pasa |

Ajustes que llevaron a este estado: `docs/bitacora_ajustes.md`. Respaldos y su condición de retiro: `docs/respaldos.md`.
<!-- AUTO:FIN -->

## Qué se observó

Las 17 respuestas llegaron igual por la interfaz y por la API directa, y dos corridas seguidas dieron lo mismo. Sin PERMITIR_RESPALDO, el mismo arranque dejó la API no sana y solo cumplió 2 de 17 (los dos errores 422, que se rechazan antes de llegar al modelo): la falta de la pieza se ve. La recuperación sigue siendo frágil: depende de palabras exactas, y "reiniciar el servidor de base de datos Oracle" todavía cita PROC-12 en vez de decir que no tiene el procedimiento.

## Qué no se probó

El modelo real (Gemini). Esta ejecución corrió con el componente de respaldo del modelo (ModeloRespaldo), porque la clave no se pasa al contenedor a propósito; las 17 respuestas salen del respaldo y no demuestran cómo responde Gemini ni cómo funciona la recuperación con Chroma y embeddings. Las tres pruebas de contrato del modelo real quedaron omitidas. Tampoco se probó con datos reales de clientes (el corpus es genérico), con varios usuarios a la vez ni con la cuota de Gemini agotada.

## Siguiente paso

Pasar la clave al contenedor sin escribirla en el compose ni en la imagen, correr las tres pruebas de contrato del modelo real con PROBAR_MODELO_REAL=1 y repetir los escenarios con MODELO=real y sin PERMITIR_RESPALDO, varias veces cada uno, para retirar el respaldo.
