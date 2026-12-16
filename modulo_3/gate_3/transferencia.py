"""Registro de la prueba de transferencia con una persona que no conoce nexo_desk.

La persona lo pone en marcha usando solo README.md y docs/api.md, mientras quien
lo hizo la observa sin ayudarla. Aquí se anota lo que pasó, no lo que se quiso
decir. La guía de la sesión está en docs/guia_transferencia.md.

Se completa DESPUÉS de cada sesión real: no se inventan observaciones.

Formato de una pasada:
    {"numero": 1, "minutos": 34, "preguntas_al_autor": 2, "llego_a_respuesta": True}
Formato de una observación. Lo que se arregló ("resuelta") lleva "verificacion":
el archivo y la frase que prueban el arreglo; si es del producto, el archivo es
una prueba en tests/. Lo del producto que no se arregla queda "declarada" y lleva
"ref" con su limitación LIM-xx de docs/limitaciones.md:
    {"id": "T-01", "pasada": 1, "momento": "usar la API",
     "que_paso": "...", "pregunto": True, "causa": "documentacion",
     "arreglo": "...", "verificacion": ("docs/api.md", "frase que debe aparecer"),
     "estado": "resuelta"}
"""

LECTOR = ("agente de IA sin contexto del proyecto, no es una persona: una sesión nueva "
          "que solo leyó README.md y docs/api.md, en Linux sin Docker. La prueba con una "
          "persona sigue pendiente y se agrega como otra pasada")
META = {"minutos": 30, "preguntas": 0}
CAUSAS = ("documentacion", "entorno", "expectativa", "producto")
ESTADOS = ("resuelta", "declarada")

# minutos: el agente tardó 42 segundos; un agente lee mucho más rápido que una
# persona, así que el tiempo no se compara con la meta de una persona.
# preguntas_al_autor: el agente no podía preguntar; se cuenta cada vez que anotó
# "habría preguntado".
PASADAS = [
    {"numero": 1, "minutos": 1, "preguntas_al_autor": 2, "llego_a_respuesta": True},
    # Pasada 2: otro agente sin contexto, con los documentos corregidos tras la pasada 1.
    {"numero": 2, "minutos": 2, "preguntas_al_autor": 2, "llego_a_respuesta": True},
    # Pasada 3: un tercer agente sin contexto, con lo corregido tras la pasada 2.
    {"numero": 3, "minutos": 1, "preguntas_al_autor": 2, "llego_a_respuesta": True},
    # Pasada 4: un cuarto agente sin contexto. Llegó a todo sin preguntas.
    {"numero": 4, "minutos": 1, "preguntas_al_autor": 0, "llego_a_respuesta": True},
]

OBSERVACIONES = [
    {"id": "T-01", "pasada": 1, "momento": "Requisitos",
     "que_paso": "No tenía Docker. Requisitos lo pone como obligatorio y la vía sin Docker "
                 "aparece como 'Opcional' y recién se explica en 'Cómo arrancar'.",
     "pregunto": False, "causa": "documentacion",
     "arreglo": "Requisitos dice qué seguir si no tienes Docker.",
     "verificacion": ("README.md", "Si no tienes Docker"), "estado": "resuelta"},
    {"id": "T-02", "pasada": 1, "momento": "Configuración, sin Docker",
     "que_paso": "Copió .env.example a .env y arrancó con uvicorn sin saber si servía: el "
                 "README solo dice que Compose lo entrega al contenedor. Sin Docker, .env "
                 "no se lee.",
     "pregunto": True, "causa": "documentacion",
     "arreglo": "Configuración dice cómo se lee .env sin Docker. El primer arreglo decía que "
                "sin Docker no se leía y era falso (logica.py llama a load_dotenv, que lo busca "
                "subiendo carpetas); lo corrigió la revisión del Gate 3.",
     "verificacion": ("README.md", "Sin Docker, el servicio también lee `.env`"), "estado": "resuelta"},
    {"id": "T-03", "pasada": 1, "momento": "Cómo comprobar que funciona",
     "que_paso": "Los pasos 1, 3 y 5 necesitan Docker o la interfaz del puerto 8080, y el "
                 "ejemplo de la API está solo en PowerShell; dedujo la comprobación desde api.md.",
     "pregunto": False, "causa": "documentacion",
     "arreglo": "Pasos de comprobación sin Docker, con curl y con Python.",
     "verificacion": ("README.md", "### Sin Docker"), "estado": "resuelta"},
    {"id": "T-04", "pasada": 1, "momento": "ver un procedimiento",
     "que_paso": "GET /procedimientos/PROC-10 dio 200 con id, titulo y archivo, sin texto. El "
                 "README decía 'Devuelve un procedimiento completo' y api.md 'el título y el "
                 "archivo': se contradicen. Probó /openapi.json y ?texto=1 sin resultado.",
     "pregunto": True, "causa": "documentacion",
     "arreglo": "El README dice lo que de verdad devuelve y dónde está el texto completo.",
     "verificacion": ("README.md", "el texto completo está en"), "estado": "resuelta"},
    {"id": "T-05", "pasada": 1, "momento": "revisión diaria",
     "que_paso": "api.md dice que el informe queda 'dentro del contenedor'; sin Docker no "
                 "supo dónde quedaba.",
     "pregunto": False, "causa": "documentacion",
     "arreglo": "La descripción del campo informe dice dónde queda con y sin Docker. El primer "
                "arreglo decía 'la carpeta informes' y estaba mal: lo corrigió T-07.",
     "verificacion": ("docs/api.md", "sin Docker, en servicio/informes"), "estado": "resuelta"},
    {"id": "T-06", "pasada": 1, "momento": "pregunta propia",
     "que_paso": "Preguntó cómo dejar un job en Hold y recibió los pasos de PROC-01 para "
                 "cambiarlo a OK, que no hablan de Hold. Otra pregunta distinta (Force OK) "
                 "recibió exactamente la misma respuesta.",
     "pregunto": False, "causa": "producto",
     "arreglo": "Es LIM-01: la recuperación por palabras no distingue el tema. Se agrega "
                "como segundo origen de LIM-01 y de R-09.",
     "ref": "LIM-01", "estado": "declarada"},
    {"id": "T-07", "pasada": 2, "momento": "revisión diaria",
     "que_paso": "La respuesta decía informe 'informes/revision_...json' y los documentos 'la "
                 "carpeta informes del proyecto', pero el archivo estaba en servicio/informes. "
                 "Lo encontró con find.",
     "pregunto": True, "causa": "producto",
     "arreglo": "El campo informe da la ruta real desde la carpeta del proyecto; README y "
                "api.md dicen servicio/informes.",
     "verificacion": ("tests/parciales/test_revision.py", "servicio/informes/revision_2026-12-14_083000_estado_ok.json"),
     "estado": "resuelta"},
    {"id": "T-08", "pasada": 2, "momento": "pregunta propia",
     "que_paso": "Las respuestas de PROC-01 no terminaban con cuándo escalar, aunque el README "
                 "lo promete. Preguntó si era LIM-01 o un defecto. 9 de los 12 "
                 "procedimientos no traían ese cierre.",
     "pregunto": True, "causa": "producto",
     "arreglo": "La cadena agrega un cierre fijo de escalamiento a toda respuesta con pasos "
                "que no lo trae (D-03).",
     "verificacion": ("tests/parciales/test_cadena.py",
                      "def test_toda_respuesta_con_pasos_termina_con_cuando_escalar"),
     "estado": "resuelta"},
    {"id": "T-09", "pasada": 2, "momento": "Configuración, sin Docker",
     "que_paso": "El paso 1 pide copiar .env sin decir que solo sirve con Docker; la "
                 "aclaración venía después. Dudó y no lo copió.",
     "pregunto": False, "causa": "documentacion",
     "arreglo": "El paso 1 dice para qué vía vale. El primer arreglo decía 'solo con Docker' "
                "y era falso; lo corrigió la revisión del Gate 3.",
     "verificacion": ("README.md", "vale con Docker y sin Docker"),
     "estado": "resuelta"},
    {"id": "T-10", "pasada": 2, "momento": "detener sin Docker",
     "que_paso": "Cómo detener solo trae docker compose down; para detener uvicorn usó pkill.",
     "pregunto": False, "causa": "documentacion",
     "arreglo": "Cómo detener explica la vía sin Docker.",
     "verificacion": ("README.md", "Sin Docker: Ctrl+C"), "estado": "resuelta"},
    {"id": "T-11", "pasada": 2, "momento": "pregunta propia",
     "que_paso": "Preguntó cómo crear un calendario de días hábiles y recibió PROC-01 en vez de "
                 "'No tengo ese procedimiento'. LIM-01 solo mostraba una pregunta fuera de "
                 "Control-M (Oracle).",
     "pregunto": False, "causa": "producto",
     "arreglo": "Es LIM-01; su texto ahora dice que también pasa con preguntas de Control-M "
                "sin procedimiento.",
     "ref": "LIM-01", "estado": "declarada"},
    {"id": "T-12", "pasada": 3, "momento": "revisión diaria",
     "que_paso": "El informe se llamaba revision_AAAA-MM-DD.json. Preguntó si una segunda "
                 "revisión el mismo día borraba la primera: sí, la reemplazaba y se perdía "
                 "evidencia.",
     "pregunto": True, "causa": "producto",
     "arreglo": "El nombre lleva fecha, hora y ambiente; CA-04 de la ficha quedó actualizado.",
     "verificacion": ("tests/parciales/test_revision.py",
                      "def test_dos_revisiones_el_mismo_dia_no_se_pisan"),
     "estado": "resuelta"},
    {"id": "T-13", "pasada": 3, "momento": "revisión diaria",
     "que_paso": "El procedimiento de disco dice que borrar sysout requiere aprobación, pero no "
                 "traía el aviso de avisar al supervisor. Preguntó si borrar no contaba como "
                 "paso de riesgo.",
     "pregunto": True, "causa": "producto",
     "arreglo": "La cadena trata 'requiere aprobación' como paso de riesgo y pone el aviso antes.",
     "verificacion": ("tests/parciales/test_cadena.py", "def test_borrar_sysout_lleva_el_aviso_antes"),
     "estado": "resuelta"},
    {"id": "T-14", "pasada": 3, "momento": "ver un procedimiento",
     "que_paso": "La sección de api.md no decía dónde está el texto del procedimiento; lo "
                 "encontró en la tabla del README.",
     "pregunto": False, "causa": "documentacion",
     "arreglo": "La descripción del endpoint (y por lo tanto api.md) dice dónde está el texto.",
     "verificacion": ("docs/api.md", "El texto completo está en servicio/corpus/"),
     "estado": "resuelta"},
    {"id": "T-15", "pasada": 3, "momento": "arrancar sin Docker",
     "que_paso": "Esperó 8 segundos a ciegas: el README no decía cuándo el servicio está listo.",
     "pregunto": False, "causa": "documentacion",
     "arreglo": "Cómo arrancar dice qué línea indica que está listo.",
     "verificacion": ("README.md", "Está lista cuando la terminal muestra"), "estado": "resuelta"},
    {"id": "T-16", "pasada": 3, "momento": "revisión diaria",
     "que_paso": "El README habla de 'Qué hacer' y la API trae procedimiento.pasos; hizo la "
                 "correspondencia con la tabla de campos.",
     "pregunto": False, "causa": "documentacion",
     "arreglo": "La comprobación sin Docker dice en qué campo viene 'Qué hacer'.",
     "verificacion": ("README.md", "viene en la API en el campo `procedimiento`"),
     "estado": "resuelta"},
    {"id": "T-17", "pasada": 4, "momento": "detener sin Docker",
     "que_paso": "Cómo detener solo decía Ctrl+C; había lanzado uvicorn en segundo plano y usó pkill.",
     "pregunto": False, "causa": "documentacion",
     "arreglo": "Cómo detener dice qué hacer si uvicorn corre en segundo plano.",
     "verificacion": ("README.md", "Si lo lanzaste en segundo plano"), "estado": "resuelta"},
    {"id": "T-18", "pasada": 4, "momento": "revisión diaria",
     "que_paso": "En estado_server_abajo, procesos_server dice 'no lo levantes tú, escala' y "
                 "configuration_agent trae los pasos de PROC-10 para reiniciar con shut_ca y "
                 "start_ca. No supo cuál mandaba.",
     "pregunto": False, "causa": "producto",
     "arreglo": "Se declara LIM-05 y el README dice que procesos_server manda.",
     "ref": "LIM-05", "estado": "declarada"},
    {"id": "T-19", "pasada": 4, "momento": "provocar un error",
     "que_paso": "Mandó estado_CA_caido esperando 404 porque api.md decía 'cualquier otro "
                 "nombre con formato estado_... da 404'; recibió 422 por las mayúsculas.",
     "pregunto": False, "causa": "documentacion",
     "arreglo": "api.md dice que con mayúsculas o espacios la respuesta es 422.",
     "verificacion": ("docs/api.md", "con mayúsculas o espacios da 422"), "estado": "resuelta"},
]
