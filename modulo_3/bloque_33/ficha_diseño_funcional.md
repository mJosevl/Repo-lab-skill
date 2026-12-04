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
- RF-09: Una interfaz web muestra el historial de revisiones.
### Requerimientos no funcionales
- RNF-01: El endpoint de consulta responde en menos de 5 segundos en al menos 9 de cada 10 consultas de prueba.
- RNF-02: La recuperación logra un recall@3 de al menos 0,90 sobre las 37 preguntas etiquetadas de evaluacion_recuperacion.py, que cubren los 12 procedimientos.
- RNF-03: En 5 estados simulados con fallas conocidas, la revisión diaria detecta el 100 % de las fallas sembradas y no marca ninguna ALERTA falsa.
- RNF-04: En los registros de las 10 consultas de prueba, ninguna línea contiene el texto completo de la pregunta ni de los procedimientos, solo largos, huellas e identificadores.
- RNF-05: El servicio levanta desde cero en un contenedor, siguiendo el README, en menos de 10 minutos.
- RNF-06: Ante 5 preguntas fuera del corpus, el servicio responde las 5 veces que no tiene el procedimiento y no entrega ningún comando.
### Alcance
Imprescindible: RF-01, RF-02, RF-03, RF-04, RF-05
Deseable: RF-06
Fuera de alcance: RF-07 (nexo_desk solo guía; la persona decide y ejecuta), RF-08 (requiere un Control-M y datos reales), RF-09 (el programa no incluye una unidad de interfaz web)

## 3. Arquitectura de la solución
Diagrama: docs/diagrama_arquitectura.png
- Modelo: Gemini mediante API (gemini-3.5-flash-lite), con la clave en el archivo .env, fuera del contenedor.
- Vector store: Chroma persistido en la carpeta vectorstore/, con los procedimientos PROC-01 a PROC-12 basados en documentación oficial de BMC y actualización incremental.
- Orquestación: filtro de inyección, prompt que exige pasos numerados para un junior con advertencias y citas, respuesta segura cuando no hay contexto, y registro de logs con trace_id. La Revisión diaria aplica reglas sobre un estado simulado del ambiente y pide a la orquestación el procedimiento de cada alerta.
- Exposición: servicio FastAPI con endpoints de salud, consulta y revisión diaria.
- Empaquetado: imagen Docker; el índice de Chroma, los informes y los logs se montan como volúmenes.

## 4. Criterios de aceptación
[PENDIENTE: se completa en el Bloque 34]

## 5. Plan de construcción por hitos
[PENDIENTE: se completa en el Bloque 34]