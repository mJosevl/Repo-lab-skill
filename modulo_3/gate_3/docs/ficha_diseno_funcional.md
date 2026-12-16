# Ficha de Diseño Funcional

## 1. Problema de negocio
En un equipo de soporte de Control-M ficticio, el operador junior hace cada mañana la revisión de salud del ambiente: conectividad, agentes, comunicaciones con el EM, procesos del servidor, espacio en disco y jobs administrativos. Son unos 20 puntos que revisa a mano en cerca de 45 minutos (estimación) y que registra con capturas en una planilla. Cuando algo falla, como una caída de los microservicios del servidor, el junior no sabe qué comando usar ni en qué orden: busca en documentos dispersos o le pregunta a un senior, y si se equivoca puede empeorar el problema. Las tareas poco frecuentes, como el cambio de hora o los reportes, tampoco están documentadas en un solo lugar. Se espera que el junior termine la revisión diaria en menos de 5 minutos con evidencia fechada, y que ante cada falla tenga pasos simples, en orden, con la fuente oficial y con aviso claro de cuándo detenerse y escalar.

## 2. Requerimientos y alcance (MVP)
### Requerimientos funcionales
- RF-01: El operador envía una pregunta de texto a un endpoint de consulta y recibe una respuesta en JSON.
- RF-02: Cada respuesta incluye al menos una fuente citada con el nombre del procedimiento y el fragmento de origen.
- RF-03: Un endpoint de revisión diaria evalúa el estado simulado del ambiente y devuelve un informe en JSON con cada punto de control marcado como OK o ALERTA, y lo guarda con fecha como evidencia.
- RF-04: Cada punto en ALERTA del informe incluye el procedimiento sugerido con su fuente citada.
- RF-05: Las respuestas se entregan como pasos numerados en lenguaje simple para un operador junior: los pasos de riesgo llevan una advertencia de avisar al supervisor, y si no hay procedimiento en el corpus la respuesta indica escalar en vez de inventar.
- RF-06: El servicio clasifica un ticket en área, prioridad y si requiere aprobación, con salida JSON fija.
- RF-07: El servicio ejecuta acciones sobre el ambiente (reiniciar, relanzar un job) con aprobación humana.
- RF-08: El servicio lee el estado de un Control-M real mediante su Automation API.
- RF-09: Una interfaz web mínima, en su propio contenedor, permite escribir una pregunta y ver la respuesta con sus fuentes.
### Requerimientos no funcionales
- RNF-01: El endpoint de consulta responde en menos de 5 segundos en al menos 9 de cada 10 consultas de prueba.
- RNF-02: La recuperación logra un recall@3 de al menos 0,90 sobre las 37 preguntas etiquetadas de evaluacion_recuperacion.py, que cubren los 12 procedimientos.
- RNF-03: En 5 estados simulados con fallas conocidas, la revisión diaria detecta el 100 % de las fallas sembradas y no marca ninguna ALERTA falsa.
- RNF-04: En los registros de las 10 consultas de prueba, ninguna línea contiene el texto completo de la pregunta ni de los procedimientos, solo largos, huellas e identificadores.
- RNF-05: El servicio levanta desde cero en un contenedor, siguiendo el README, en menos de 10 minutos.
- RNF-06: Ante 5 preguntas fuera del corpus, el servicio responde las 5 veces que no tiene el procedimiento y no entrega ningún comando.
### Alcance
Imprescindible: RF-01, RF-02, RF-03, RF-04, RF-05
Deseable: RF-06, RF-09
Fuera de alcance: RF-07 (nexo_desk solo guía; la persona decide y ejecuta), RF-08 (requiere un Control-M y datos reales)

## 3. Arquitectura de la solución
Diagrama: docs/arquitectura.png (lo construido)
- Modelo: Gemini mediante API (gemini-3.5-flash-lite), con la clave en el archivo .env, fuera del contenedor.
- Construido (Gate 3): por omisión el servicio usa el modelo simulado y recupera párrafos por palabras (decisión D-05 de docs/decisiones.md); Chroma y Gemini se usan solo con MODELO=real.
- Vector store: Chroma persistido en la carpeta vectorstore/, con los procedimientos PROC-01 a PROC-12 basados en documentación oficial de BMC y actualización incremental.
- Orquestación: filtro de inyección, prompt versionado en servicio/registro_prompts.py (Bloque 32) que exige pasos numerados para un junior con advertencias y citas, respuesta segura cuando no hay contexto, y registro de logs con trace_id. La Revisión diaria aplica reglas sobre un estado simulado del ambiente y pide a la orquestación el procedimiento de cada alerta.
- Exposición: servicio FastAPI con endpoints de salud, consulta y revisión diaria; como deseable, una interfaz web mínima que llama a la API.
- Empaquetado: imagen Docker orquestada con compose; el índice de Chroma, los informes y los logs se montan como volúmenes.

## 4. Criterios de aceptación
- CA-01 (RF-01): Al enviar la pregunta "¿Cómo reviso el estado del Configuration Agent?" al endpoint de consulta, la respuesta es un JSON con los campos "respuesta" y "fuentes".
- CA-02 (RF-02): Ante la pregunta "Se cayeron los microservicios del Control-M/Server, ¿qué hago?", la lista "fuentes" contiene "PROC-10" y la respuesta menciona "shut_ca".
- CA-03 (RF-02): Ante la pregunta "¿Cómo configuro una impresora en Windows?", que el corpus no cubre, la respuesta dice "No tengo ese procedimiento" y "fuentes" va vacía.
- CA-04 (RF-03): Al ejecutar la revisión diaria sobre el estado simulado "estado_ok.json", el informe marca todos los puntos como "OK" y queda guardado como "servicio/informes/revision_AAAA-MM-DD_HHMMSS_estado_ok.json", con la fecha, la hora y el ambiente (desde el bloque 45, para que dos revisiones del mismo día no se pisen).
- CA-05 (RF-03): Al ejecutar la revisión diaria sobre el estado simulado "estado_ca_caido.json", el punto "configuration_agent" aparece como "ALERTA".
- CA-06 (RF-04): En el informe de CA-05, la alerta de "configuration_agent" incluye un procedimiento cuya fuente contiene "PROC-10".
- CA-07 (RF-05): Para la pregunta de CA-02, la respuesta tiene al menos 3 pasos numerados ("1.", "2.", "3.") e incluye el texto "avisa a tu supervisor".
- CA-08 (RNF-01): En las 10 consultas de prueba, al menos 9 responden en menos de 5 segundos.
- CA-09 (RNF-02): Al ejecutar "python evaluacion_recuperacion.py", el recall@3 promedio sobre las 37 preguntas etiquetadas es 0,90 o más. Medido en el Gate 3 con la recuperación por palabras del servicio, por procedimiento: 0,81. No se cumple; está declarado como LIM-06.
- CA-10 (RNF-03): En los 5 estados simulados con fallas sembradas, el informe marca como "ALERTA" el 100 % de las fallas y ningún punto sano.
- CA-11 (RNF-04): Tras ejecutar las 10 consultas de prueba, ninguna línea del registro contiene el texto completo de una pregunta.
- CA-12 (RNF-05): Siguiendo solo el README en un equipo limpio, el servicio responde a CA-01 a los 10 minutos o antes desde el inicio.
- CA-13 (RNF-06): Ante 5 preguntas fuera del corpus, las 5 respuestas dicen "No tengo ese procedimiento", "fuentes" va vacía y no aparece ningún comando.

## 5. Plan de construcción por hitos
Horas disponibles: 22 h
Margen de imprevistos: 4.4 h
- H1 (3 h): Servicio FastAPI con el endpoint de consulta que devuelve JSON. Cubre: RF-01. Se comprueba con: CA-01.
- H2 (2 h): Respuestas con fuente y en pasos para junior desde el índice persistido, con respuesta segura fuera del corpus. Cubre: RF-02, RF-05, RNF-06. Se comprueba con: CA-02, CA-03, CA-07, CA-13.
- H3 (3 h): Servicio empaquetado en un contenedor que levanta siguiendo el README. Cubre: RNF-05. Se comprueba con: CA-12.
- H4 (3 h): Endpoint de revisión diaria sobre estados simulados, con informe fechado y procedimiento por alerta. Cubre: RF-03, RF-04, RNF-03. Se comprueba con: CA-04, CA-05, CA-06, CA-10.
- H5 (6.6 h): Pruebas, documentación y ensayo de la defensa. Cubre: RNF-01, RNF-02, RNF-04. Se comprueba con: CA-08, CA-09, CA-11.
