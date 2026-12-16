# Prueba de transferencia

Fecha: 2026-12-15
Lector: agente de IA sin contexto del proyecto, no es una persona: una sesión nueva que solo leyó README.md y docs/api.md, en Linux sin Docker. La prueba con una persona sigue pendiente y se agrega como otra pasada
Meta: llegar a la primera respuesta en 30 minutos o menos y sin preguntas.
Huella del registro: 4b0174c69cc3

## Pasadas

| Pasada | Minutos | Preguntas al autor | Resultado |
|--------|---------|--------------------|-----------|
| 1 | 1 | 2 | no cumple |
| 2 | 2 | 2 | no cumple |
| 3 | 1 | 2 | no cumple |
| 4 | 1 | 0 | cumple |

## Observaciones

| ID | Pasada | Momento | Que paso | Causa | Arreglo | Estado |
|----|--------|---------|----------|-------|---------|--------|
| T-01 | 1 | Requisitos | No tenía Docker. Requisitos lo pone como obligatorio y la vía sin Docker aparece como 'Opcional' y recién se explica en 'Cómo arrancar'. | documentacion | Requisitos dice qué seguir si no tienes Docker. | resuelta |
| T-02 | 1 | Configuración, sin Docker | Copió .env.example a .env y arrancó con uvicorn sin saber si servía: el README solo dice que Compose lo entrega al contenedor. Sin Docker, .env no se lee. | documentacion | Configuración dice cómo se lee .env sin Docker. El primer arreglo decía que sin Docker no se leía y era falso (logica.py llama a load_dotenv, que lo busca subiendo carpetas); lo corrigió la revisión del Gate 3. | resuelta |
| T-03 | 1 | Cómo comprobar que funciona | Los pasos 1, 3 y 5 necesitan Docker o la interfaz del puerto 8080, y el ejemplo de la API está solo en PowerShell; dedujo la comprobación desde api.md. | documentacion | Pasos de comprobación sin Docker, con curl y con Python. | resuelta |
| T-04 | 1 | ver un procedimiento | GET /procedimientos/PROC-10 dio 200 con id, titulo y archivo, sin texto. El README decía 'Devuelve un procedimiento completo' y api.md 'el título y el archivo': se contradicen. Probó /openapi.json y ?texto=1 sin resultado. | documentacion | El README dice lo que de verdad devuelve y dónde está el texto completo. | resuelta |
| T-05 | 1 | revisión diaria | api.md dice que el informe queda 'dentro del contenedor'; sin Docker no supo dónde quedaba. | documentacion | La descripción del campo informe dice dónde queda con y sin Docker. El primer arreglo decía 'la carpeta informes' y estaba mal: lo corrigió T-07. | resuelta |
| T-06 | 1 | pregunta propia | Preguntó cómo dejar un job en Hold y recibió los pasos de PROC-01 para cambiarlo a OK, que no hablan de Hold. Otra pregunta distinta (Force OK) recibió exactamente la misma respuesta. | producto | Es LIM-01: la recuperación por palabras no distingue el tema. Se agrega como segundo origen de LIM-01 y de R-09. | declarada |
| T-07 | 2 | revisión diaria | La respuesta decía informe 'informes/revision_...json' y los documentos 'la carpeta informes del proyecto', pero el archivo estaba en servicio/informes. Lo encontró con find. | producto | El campo informe da la ruta real desde la carpeta del proyecto; README y api.md dicen servicio/informes. | resuelta |
| T-08 | 2 | pregunta propia | Las respuestas de PROC-01 no terminaban con cuándo escalar, aunque el README lo promete. Preguntó si era LIM-01 o un defecto. 9 de los 12 procedimientos no traían ese cierre. | producto | La cadena agrega un cierre fijo de escalamiento a toda respuesta con pasos que no lo trae (D-03). | resuelta |
| T-09 | 2 | Configuración, sin Docker | El paso 1 pide copiar .env sin decir que solo sirve con Docker; la aclaración venía después. Dudó y no lo copió. | documentacion | El paso 1 dice para qué vía vale. El primer arreglo decía 'solo con Docker' y era falso; lo corrigió la revisión del Gate 3. | resuelta |
| T-10 | 2 | detener sin Docker | Cómo detener solo trae docker compose down; para detener uvicorn usó pkill. | documentacion | Cómo detener explica la vía sin Docker. | resuelta |
| T-11 | 2 | pregunta propia | Preguntó cómo crear un calendario de días hábiles y recibió PROC-01 en vez de 'No tengo ese procedimiento'. LIM-01 solo mostraba una pregunta fuera de Control-M (Oracle). | producto | Es LIM-01; su texto ahora dice que también pasa con preguntas de Control-M sin procedimiento. | declarada |
| T-12 | 3 | revisión diaria | El informe se llamaba revision_AAAA-MM-DD.json. Preguntó si una segunda revisión el mismo día borraba la primera: sí, la reemplazaba y se perdía evidencia. | producto | El nombre lleva fecha, hora y ambiente; CA-04 de la ficha quedó actualizado. | resuelta |
| T-13 | 3 | revisión diaria | El procedimiento de disco dice que borrar sysout requiere aprobación, pero no traía el aviso de avisar al supervisor. Preguntó si borrar no contaba como paso de riesgo. | producto | La cadena trata 'requiere aprobación' como paso de riesgo y pone el aviso antes. | resuelta |
| T-14 | 3 | ver un procedimiento | La sección de api.md no decía dónde está el texto del procedimiento; lo encontró en la tabla del README. | documentacion | La descripción del endpoint (y por lo tanto api.md) dice dónde está el texto. | resuelta |
| T-15 | 3 | arrancar sin Docker | Esperó 8 segundos a ciegas: el README no decía cuándo el servicio está listo. | documentacion | Cómo arrancar dice qué línea indica que está listo. | resuelta |
| T-16 | 3 | revisión diaria | El README habla de 'Qué hacer' y la API trae procedimiento.pasos; hizo la correspondencia con la tabla de campos. | documentacion | La comprobación sin Docker dice en qué campo viene 'Qué hacer'. | resuelta |
| T-17 | 4 | detener sin Docker | Cómo detener solo decía Ctrl+C; había lanzado uvicorn en segundo plano y usó pkill. | documentacion | Cómo detener dice qué hacer si uvicorn corre en segundo plano. | resuelta |
| T-18 | 4 | revisión diaria | En estado_server_abajo, procesos_server dice 'no lo levantes tú, escala' y configuration_agent trae los pasos de PROC-10 para reiniciar con shut_ca y start_ca. No supo cuál mandaba. | producto | Se declara LIM-05 y el README dice que procesos_server manda. | declarada |
| T-19 | 4 | provocar un error | Mandó estado_CA_caido esperando 404 porque api.md decía 'cualquier otro nombre con formato estado_... da 404'; recibió 422 por las mayúsculas. | documentacion | api.md dice que con mayúsculas o espacios la respuesta es 422. | resuelta |
