<!-- AUTO:INICIO -->
# Registro de la ejecución completa de nexo_desk

Zona generada por `python registrar_ejecucion.py`. No se edita a mano.

| Dato | Valor |
|---|---|
| Fecha | 2026-12-17 14:26 |
| Commit del código | 528f55a (con cambios sin confirmar) |
| Entorno | desarrollo |
| Clave de Gemini en la API | sin clave |
| Camino de los escenarios | interfaz (puerto 8080) -> API (8000) |

Cambios sin confirmar: odulo_3/gate_3/docs/gate3.md

## Componentes

| Componente | Modo | Detalle |
|---|---|---|
| Interfaz web | real | contenedor nexo-desk/interfaz:0.2 |
| API | real | contenedor nexo-desk/api:0.5 |
| Recuperación | local | búsqueda por palabras en el corpus (cadena.py), sin red |
| Corpus | simulado | 12 procedimientos genéricos, sin datos de clientes |
| Modelo | simulado | ModeloSimulado, sin red ni clave |

## Resultados

Pruebas automáticas: 244 pasan, 0 fallan (3 omitidas)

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

La primera consulta después de arrancar el servicio es la lenta: en Windows tardó 2,6 segundos, porque carga los doce procedimientos y arma el índice de palabras; las siguientes responden en milisegundos. Eso hizo fallar el tope de 2 segundos del PASO-2 de la demo, así que el ensayo ahora calienta el servicio con una consulta que no es de la demo, igual que en la defensa, donde el servicio ya está arriba. La composición queda sana cuando la API responde /salud, y la interfaz espera ese healthcheck antes de arrancar.

## Qué no se probó

El modelo real de Gemini: toda la ejecución corrió con ModeloSimulado, sin red ni clave, y con el modelo real la comprobación de fundamentación todavía no se aplica. Ningún Control-M real: la revisión diaria trabaja sobre seis estados simulados. La prueba de transferencia la hicieron agentes de IA sin contexto, no una persona. Tampoco se midió el servicio con varios operadores consultando a la vez.

## Siguiente paso

Repetir la prueba de transferencia con una persona que no conozca nexo_desk, siguiendo docs/guia_transferencia.md, y cargar lo observado en transferencia.py.
