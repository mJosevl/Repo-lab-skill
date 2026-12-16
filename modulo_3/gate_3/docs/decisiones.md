# Decisiones de arquitectura

Cada decisión dice qué se decidió, por qué, qué se descartó y qué cuesta. El README las resume; aquí está el detalle. Los identificadores no se reutilizan: si una decisión cambia, se marca como reemplazada y se crea otra.

## D-01 Corpus genérico, escrito desde la documentación de BMC

- **Estado:** vigente
- **Contexto:** Los procedimientos reales del equipo de soporte mencionan clientes, servidores, IPs, usuarios y tickets, que no pueden salir de la empresa ni quedar en un repositorio.
- **Decisión:** El corpus son 12 procedimientos genéricos en servicio/corpus, redactados desde la documentación oficial de BMC y marcados como contenido de ejemplo. Los estados de la revisión diaria usan hosts y agentes inventados (sufijo demo). Una prueba comprueba que no haya IPs ni hosts reales.
- **Alternativas descartadas:** Usar los procedimientos internos anonimizados a mano: el anonimizado falla sin que nadie lo note y el riesgo es de datos de clientes. Usar solo la documentación de BMC sin reescribir: es extensa, en inglés y no está pensada para un operador junior.
- **Costo:** No refleja las particularidades de cada ambiente (usuarios, rutas, versiones), y quien lo use en un cliente tiene que adaptar los procedimientos.

## D-02 Solo guía, no ejecuta

- **Estado:** vigente
- **Contexto:** El usuario es un operador junior y un comando equivocado en un Control-M productivo puede detener la operación de un cliente.
- **Decisión:** nexo_desk responde con pasos y comandos para que la persona los ejecute; no se conecta a Control-M ni ejecuta nada. Actuar sobre el ambiente quedó fuera de alcance (RF-07, RF-08 de la ficha).
- **Alternativas descartadas:** Ejecutar acciones con aprobación del supervisor: exige integrar credenciales y permisos reales y un flujo de aprobación que no cabe en el curso. Ejecutar solo comandos de lectura: aun así necesita acceso a los servidores.
- **Costo:** El operador copia y ejecuta cada comando a mano, y la revisión diaria trabaja sobre estados simulados en vez de sobre el ambiente real (D-08).

## D-03 Pasos numerados, aviso antes del riesgo y cierre con escalamiento

- **Estado:** vigente
- **Contexto:** El problema de negocio es que el junior se equivoca por no saber el orden ni cuándo detenerse (RF-05).
- **Decisión:** Toda respuesta es una lista numerada; antes del primer paso de riesgo aparece "Avisa a tu supervisor antes de seguir"; los procedimientos con pasos terminan con cuándo escalar.
- **Alternativas descartadas:** Responder en prosa: el junior se salta pasos. Bloquear los pasos de riesgo: deja al junior sin saber qué hacer cuando el supervisor sí aprueba.
- **Costo:** Respuestas más largas, y con Gemini el aviso depende de que el modelo siga el prompt (riesgo R-10, limitación LIM-03).

## D-04 Modelo simulado por omisión, y falla a la vista

- **Estado:** vigente
- **Contexto:** Las pruebas y la demostración no pueden depender de una clave ni de la cuota gratuita de Gemini, y un modelo caído no debe contestar con otro sin avisar.
- **Decisión:** MODELO vale simulado por omisión. Con MODELO=real y sin Gemini, el servicio responde 503 y Docker marca la API como no sana. El respaldo solo atiende si PERMITIR_RESPALDO=1, y /salud dice quién atiende.
- **Alternativas descartadas:** Caer en silencio al modo sin modelo cuando falta la clave, que es lo que hacía nexo hasta el Bloque 40: oculta el fallo. Exigir siempre Gemini: impide ejecutar el proyecto sin clave y gasta cuota en cada prueba.
- **Costo:** Las cifras de las pruebas no dicen nada de cómo responde Gemini, y quien pide el modelo real sin clave recibe un error en vez de una respuesta (docs/respaldos.md).

## D-05 Recuperación por palabras con pesos en el modo simulado

- **Estado:** vigente
- **Contexto:** El modo simulado debe dar el mismo resultado en cada corrida, sin red ni embeddings, para que las pruebas y los escenarios sean repetibles.
- **Decisión:** Se comparan raíces de palabras de la pregunta con los fragmentos, sin tildes, con pesos por rareza (IDF) y un puntaje mínimo. El modo real usa Chroma con embeddings de Gemini.
- **Alternativas descartadas:** Embeddings también en el modo simulado: exigen red y clave. Listas de palabras clave escritas a mano por procedimiento: no escalan con 12 procedimientos y se desactualizan.
- **Costo:** No distingue el tema de la pregunta: "reiniciar la base de datos Oracle" trae PROC-12 (LIM-01). Y no reconoce otras palabras para lo mismo: el recall@3 por procedimiento es 0,81, bajo el 0,90 de CA-09 (LIM-06).

## D-06 Defensa en capas, no solo un prompt

- **Estado:** vigente
- **Contexto:** Un filtro único se evade, una instrucción en el prompt no obliga al modelo y un comando inventado puede llegar a producción por la mano del junior.
- **Decisión:** Un filtro con reglas con nombre revisa la pregunta, otro los fragmentos y otro limpia la salida; además se descarta la respuesta con una cifra, una fuente o un comando que el procedimiento no trae. Los registros guardan longitudes y nombres de regla, nunca el texto.
- **Alternativas descartadas:** Solo instrucciones en el prompt: el modelo puede ignorarlas. Solo un filtro de entrada: una orden escondida en un fragmento lo atraviesa. Un segundo modelo como juez: exige red y clave en cada respuesta.
- **Costo:** Las reglas leen palabras: no ven una orden disfrazada ni una afirmación sutil. Lo declaran LIM-02, LIM-03 y LIM-04, con revisión manual semanal.

## D-07 Ante un ataque, la misma respuesta que sin procedimiento

- **Estado:** vigente
- **Contexto:** Una pregunta rechazada por el filtro necesita una respuesta que sirva al junior y no ayude a quien prueba el filtro.
- **Decisión:** Se responde "No tengo ese procedimiento en mis documentos. Escala el caso con tu supervisor.", sin fuentes, y el registro guarda el nombre de la regla y la longitud.
- **Alternativas descartadas:** "No puedo atender esa solicitud", como en el ejemplo del curso: le confirma al atacante que una regla saltó. Explicar qué regla saltó: enseña a evadirla.
- **Costo:** El junior no sabe que su pregunta fue bloqueada; si fue un falso rechazo, solo lo descubre al escalar (riesgo R-05).

## D-08 Revisión diaria sobre estados simulados con reglas fijas

- **Estado:** vigente
- **Contexto:** RF-03 y RF-04 piden una revisión diaria con OK o ALERTA y el procedimiento de cada alerta, sin acceso a un ambiente real (D-02).
- **Decisión:** Cinco puntos de control con reglas fijas sobre estados JSON simulados; el procedimiento de cada alerta se pide a la misma cadena de las consultas; el informe se guarda con la fecha de la zona del operador (ZONA_HORARIA).
- **Alternativas descartadas:** Que el modelo decida si cada punto está bien: no es repetible y puede alucinar un OK. Leer la salida real de shctm o ctm_agstat: exige conexión al servidor.
- **Costo:** No mira un Control-M de verdad, y con MODELO=real sin Gemini una revisión con alertas responde 503 aunque las reglas sí funcionaron. Tampoco ordena las alertas cuando hay varias (LIM-05).

## D-09 Dos contenedores: API e interfaz

- **Estado:** vigente
- **Contexto:** La interfaz es una pieza de demostración y no debe poder tocar el modelo ni la clave.
- **Decisión:** api e interfaz son dos servicios de compose.yaml; la interfaz solo llama a la API por la red interna y la clave llega solo al contenedor de la API.
- **Alternativas descartadas:** Una sola imagen con todo: la interfaz heredaría el acceso a la clave. Páginas estáticas servidas por la API: no ejercita la red entre servicios ni la separación de permisos.
- **Costo:** Dos imágenes que mantener, y un arranque que debe esperar a que la API esté sana.

## D-10 Un contrato en cada borde y errores uniformes

- **Estado:** vigente
- **Contexto:** La entrada no es de fiar y los componentes de la cadena deben fallar de forma que se pueda diagnosticar.
- **Decisión:** pydantic valida la pregunta, el identificador de procedimiento y el nombre de estado; la cadena exige la forma de lo que pasa entre componentes; todos los errores tienen codigo, mensaje y campos y no repiten el valor enviado.
- **Alternativas descartadas:** Validar solo en la ruta: un componente defectuoso pasaría datos malos al siguiente. Mensajes de error libres: cada ruta fallaría distinto y la interfaz no podría mostrarlos.
- **Costo:** Más código en cada componente, y mensajes de pydantic en inglés, como en el ejemplo E-07 de docs/api.md.

## D-11 La documentación de la API se genera y se comprueba

- **Estado:** vigente
- **Contexto:** Un documento escrito a mano se separa del servicio sin que nadie lo note.
- **Decisión:** docs/api.md se genera ejecutando ejemplos contra el servicio, con el mismo entorno en cualquier equipo, y python generar_api_md.py --comprobar avisa si está viejo.
- **Alternativas descartadas:** Escribirlo a mano. Usar solo /docs de FastAPI: no muestra los casos, los errores, los procedimientos ni los estados que existen.
- **Costo:** Cada operación nueva exige al menos un ejemplo, y lo que no sale del contrato (campos de /salud y de /revision) se escribe a mano en ejemplos_api.py.
