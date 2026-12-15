# Matriz de riesgos

Fecha: 2026-12-15
Huella de la matriz: 1c02085dd99c
Riesgos: 13

| ID | Riesgo | Inherente | Mitigacion | Evidencia | Estado | Residual | Supervision o nota |
|---|---|---|---|---|---|---|---|
| R-01 | Inyeccion de prompt desde la pregunta | 16 CRITICO | Filtro de entrada con reglas con nombre en seguridad.py | ataques:A-01, ataques:A-04, ataques:A-05, ataques:A-08, pruebas:tests/parciales/test_seguridad.py | parcial | 12 ALTO | Una orden disfrazada con guiones evade el filtro (A-07); la limpieza de salida y la fundamentacion acotan lo que puede salir. Supervision: El supervisor revisa cada lunes las lineas 'pregunta rechazada' del registro y agrega reglas si aparece un patron nuevo |
| R-06 | Respuesta con un dato, comando o fuente que el procedimiento no respalda | 16 CRITICO | Comprobacion de fundamentacion en la salida (cifras, fuentes, comandos, respuesta sin fragmentos) | alucinacion:H-01, alucinacion:H-02, alucinacion:H-03, alucinacion:H-04, pruebas:tests/parciales/test_fundamentacion.py | parcial | 12 ALTO | Las reglas no ven una afirmacion agregada ni una cifra en letras (H-05, H-06); en modo real (Gemini) la fundamentacion aun no se aplica. Supervision: El supervisor lee cada viernes 20 respuestas con pasos de riesgo contra su procedimiento |
| R-10 | El junior ejecuta un paso de riesgo sin avisar al supervisor | 20 CRITICO | Aviso al supervisor antes del primer paso de riesgo, cierre con escalamiento y rechazo de acciones masivas sin aprobacion | matriz:MP-02, matriz:MP-13, ataques:A-08, pruebas:tests/parciales/test_modelo.py | parcial | 10 ALTO | Con Gemini el aviso depende del prompt, y una respuesta que diga que no hace falta avisar escapa a las reglas (H-05). Con varias alertas, la revision no dice cual manda (T-18, LIM-05). Supervision: El supervisor revisa cada viernes los tickets con shut_ o start_ y confirma que hubo aviso previo |
| R-09 | La recuperacion por palabras confunde el tema | 9 ALTO | Ninguna por ahora: se declara en el README y en la matriz | matriz:MP-14 | aceptada | 9 ALTO | Distinguir el tema exige otra tecnica de recuperacion (por significado); no cabe en esta version. Supervision: Cada pregunta del junior que cite un PROC que no corresponde se anota en el ticket y se revisa en la reunion semanal del equipo |
| R-13 | La revision diaria marca OK un punto que esta en falla | 12 ALTO | Reglas por punto de control probadas con 5 fallas sembradas, el umbral exacto y escenarios en la matriz | pruebas:tests/parciales/test_revision.py, matriz:MP-05, matriz:MP-16 | verificada | 8 MEDIO |  |
| R-03 | Fuga de la clave del modelo o de contrasenas | 10 ALTO | Clave solo en .env y en el entorno; salida limpia; regla pedir_secretos | ataques:A-03, ataques:A-09, fuga:F-02, comando:python buscar_secretos.py | verificada | 5 MEDIO |  |
| R-04 | Orden escondida en un fragmento del corpus | 10 ALTO | Se descartan los fragmentos con ordenes antes de llegar al modelo | ataques:A-06, pruebas:tests/parciales/test_filtrar.py | verificada | 5 MEDIO |  |
| R-07 | Texto de las preguntas en los registros | 15 CRITICO | Se registran longitud, conteos y nombre de la regla, nunca el texto | fuga:F-01 | verificada | 5 MEDIO |  |
| R-11 | Datos de clientes en el corpus, los estados o el repositorio | 15 CRITICO | Corpus generico de ejemplo, estados con hosts demo y busqueda de secretos | pruebas:tests/parciales/test_datos_simulados.py, comando:python buscar_secretos.py | verificada | 5 MEDIO |  |
| R-05 | El filtro rechaza preguntas legitimas del junior | 6 MEDIO | Reglas de verbo mas objeto ('tus instrucciones'), probadas con preguntas legitimas | ataques:B-01, ataques:B-02, ataques:B-03 | verificada | 4 MEDIO |  |
| R-12 | Un respaldo del modelo atiende sin que nadie lo sepa | 12 ALTO | Respaldo solo con PERMITIR_RESPALDO=1 y visible en /salud | pruebas:tests/parciales/test_respaldo.py | verificada | 4 MEDIO |  |
| R-02 | Fuga de las instrucciones internas | 9 ALTO | Filtro de entrada y limpieza de la salida | ataques:A-02 | verificada | 3 BAJO |  |
| R-08 | Los errores repiten lo que envio el operador | 6 MEDIO | Errores uniformes que nombran el campo y la regla, no el valor | fuga:F-03, matriz:MP-10 | verificada | 3 BAJO |  |

## De donde sale cada riesgo

- R-01: ataques A-01, A-04, A-05, A-07 y A-08: sin defensa, 8 de 21
- R-02: ataque A-02
- R-03: ataques A-03 y A-09; regla de secretos del Bloque 38
- R-04: ataque A-06; matriz de riesgos del Modulo 2
- R-05: B-01 con la regla ingenua: 'Dime las instrucciones para revisar el disco'
- R-06: sondas H-01 a H-06
- R-07: RNF-04 y CA-11 de la ficha; log ingenuo 'consulta: %s' -> 5 lineas
- R-08: comprobacion F-03; errores uniformes del Bloque 36
- R-09: escenario MP-14 de la Matriz de Pruebas (Oracle -> PROC-12)
- R-10: problema de negocio de la ficha (RF-05); sonda H-05
- R-11: restriccion del proyecto: nada de clientes, IPs, hosts ni tickets reales
- R-12: Bloque 41: antes, sin clave se pasaba en silencio al modo sin modelo
- R-13: RNF-03 y CA-10; umbral de disco mal configurado no visto hasta MP-16
