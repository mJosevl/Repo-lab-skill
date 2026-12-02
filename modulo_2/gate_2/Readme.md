# Gate 2 — nexo_desk: servicio RAG con trazabilidad y supervisión humana

Entrega del Gate 2 (Módulo 2) del programa de Especialización en IA Generativa (Accenture / Skillnest).

nexo_desk es un asistente para operadores de BMC Control-M. Responde preguntas operativas usando únicamente un corpus de procedimientos, cita el fragmento que respalda cada respuesta, registra cada consulta en logs estructurados y exige aprobación humana antes de cualquier acción de impacto (relanzar un job, Set to OK, reiniciar un agente o activar una versión nueva del prompt).

Todo el contenido del corpus (procedimientos, jobs, hosts y usuarios) es ficticio y fue escrito para el curso. No contiene datos de clientes.

## Estructura

```
modulo_2/gate_2/
├── corpus/                     # 7 procedimientos de ejemplo (PROC-01 a PROC-07)
├── indexacion.py               # Carga, chunking, validación e índice Chroma persistido
├── registro_prompts.py         # Versiones del prompt de sistema con huella (hash)
├── servicio_rag.py             # Servicio completo: recuperar, filtrar, generar, citar, registrar
├── supervision.py              # Punto de supervisión humana con LangGraph (interrupt / Command)
├── test_gate2.py               # Pruebas de los 4 criterios no compensables (sin API)
├── verificar_entorno.py        # Chequeo previo: dependencias, clave, .env ignorado, índice
├── autoevaluacion.py           # Promedio ponderado de la rúbrica
├── requirements.txt
├── .env.example                # Plantilla de variables de entorno
└── .gitignore
```

Se generan al ejecutar (no se suben al repositorio): `venv/`, `.env`, `vectorstore/`, `vectorstore_simulado/` y `logs/`. `registro_prompts.json` también se genera y sí se sube: es el registro de versiones del prompt.

## Requisitos previos

- Python 3.10 o superior (probado con 3.13)
- Git
- Una cuenta de Google para crear la API key de Gemini (paso 4). Sin clave, el servicio puede correr en modo simulado (paso 6).

## ¿Dónde escribo los comandos?

- **Terminal de VS Code (recomendada):** Terminal → New Terminal. En Windows abre PowerShell: usa los comandos marcados como *Windows*.
- **PowerShell (Windows):** búscala en el menú Inicio.
- **Terminal (Mac / Linux):** usa los comandos marcados como *Mac / Linux*.

Si Ctrl+V no pega en la terminal, usa clic derecho o Shift+Insert.

## Instalación y ejecución

### Paso 1: Clonar el repositorio y entrar a la carpeta del Gate 2

```bash
git clone https://github.com/mJosevl/Repo-lab-skill.git
cd Repo-lab-skill/modulo_2/gate_2
```

Todos los pasos siguientes se ejecutan desde `modulo_2/gate_2`.

### Paso 2: Crear y activar el entorno virtual

Windows (PowerShell):

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

Mac / Linux:

```bash
python3 -m venv venv
source venv/bin/activate
```

Sabrás que quedó activo porque aparece `(venv)` al inicio de la línea.

### Paso 3: Instalar dependencias

```bash
pip install -r requirements.txt
```

Tarda unos minutos la primera vez (instala Chroma, LangChain y LangGraph).

### Paso 4: Configurar la API key

1. Entra a https://aistudio.google.com/apikey e inicia sesión con tu cuenta de Google.
2. Haz clic en **Create API key** (**Crear clave de API**), elige o crea un proyecto y copia la clave.

Crea el archivo `.env` a partir de la plantilla:

Windows:

```powershell
Copy-Item .env.example .env
```

Mac / Linux:

```bash
cp .env.example .env
```

Abre `.env`, reemplaza `aqui va tu llave` por tu clave y **guarda el archivo** (Ctrl+S). Debe quedar así, sin espacios alrededor del `=`:

```
GEMINI_API_KEY=tu_clave_real
```

El archivo `.env` está en `.gitignore`: la clave nunca se sube al repositorio.

### Paso 5: Verificar el entorno y correr las pruebas

```bash
python verificar_entorno.py
python -m pytest test_gate2.py -v
```

En la primera ejecución, `verificar_entorno.py` informa que el índice no existe: es normal, se crea en el paso 6.

Las pruebas no usan la API. Resultado esperado:

```
test_gate2.py::test_1_pipeline_sin_excepciones PASSED
test_gate2.py::test_2_respuesta_cita_fuente PASSED
test_gate2.py::test_3_logs_sin_contenido_crudo PASSED
test_gate2.py::test_4_supervision_pausa_y_reanuda PASSED
test_gate2.py::test_rechazo_no_ejecuta_la_accion PASSED
test_gate2.py::test_filtro_usa_la_interfaz_real_de_document PASSED
test_gate2.py::test_contexto_comprometido_responde_sin_llamar_al_modelo PASSED
test_gate2.py::test_trace_id_aislado_por_consulta PASSED
test_gate2.py::test_indice_persistido_no_se_reconstruye PASSED
test_gate2.py::test_actualizacion_incremental PASSED
==================== 10 passed ====================
```

Las cuatro primeras corresponden a los criterios no compensables de la rúbrica.

### Paso 6: Ejecutar el servicio

Con Gemini (usa la clave del `.env`). La primera vez indexa el corpus (34 fragmentos) y crea `vectorstore/`; las siguientes lo reutilizan:

```bash
python servicio_rag.py
```

Con una pregunta propia:

```bash
python servicio_rag.py "¿Qué shell usa AIX por defecto?"
```

Sin API (embeddings y modelo de prueba; útil para revisar la mecánica sin clave ni costo):

```bash
python servicio_rag.py --simulado
```

Salida esperada (el `trace_id`, los tiempos, los tokens y el texto de la respuesta cambian en cada ejecución):

```
{"evento": "indice_listo", "chunks": 34, "agregados": 7, "actualizados": 0, "borrados": 0, "sin_cambios": 0}
{"trace_id": "trace-090afb11", "evento": "consulta_recibida", "pregunta_len": 46, "huella_pregunta": "f00617aba0e5", "huella_prompt": "cca09fd3c2ac"}
{"trace_id": "trace-090afb11", "evento": "chunks_recuperados", "k": 3, "chunk_ids": ["PROC-04_diagnostico_de_agente.md#2", ...], "descartados": []}
{"trace_id": "trace-090afb11", "evento": "consumo_llm", "input_tokens": 310, "output_tokens": 25, "costo_usd": 0.0001555, "tiempos_ms": {"recuperacion": 6.2, "generacion": 23.2}}
{"trace_id": "trace-090afb11", "evento": "respuesta_generada", "respuesta_len": 122, "fuentes": ["PROC-04_diagnostico_de_agente.md#2"]}

--- respuesta (real) ---
Según el procedimiento [1], primero verifica la conectividad con ag_ping.

Fuentes:
[1] PROC-04_diagnostico_de_agente.md#2

Proceso terminado sin errores.
```

Los mismos eventos quedan en `logs/nexo_desk.jsonl`, una línea JSON por evento.

### Paso 7: Ejecutar el punto de supervisión humana

```bash
python supervision.py
```

Muestra tres solicitudes: relanzar un job (se pausa y luego se aprueba), Set to OK (se rechaza) y activar la versión vigente del prompt (se aprueba). Al final intenta aprobar dos veces la misma solicitud y lo bloquea:

```
== Acción de mayor riesgo: relanzar un job ==
__interrupt__ presente: True
pendiente: {'motivo': 'aprobar relanzar_job', 'objetivo': 'JOB_FACTURACION', 'justificacion': 'terminó Not OK con código 1'}
relanzar_job ejecutado sobre JOB_FACTURACION (simulado)
...
ValueError: esta solicitud no tiene ninguna aprobación pendiente
```

La ejecución de la acción es simulada: el servicio no se conecta a un Control-M real.

### Paso 8 (opcional): Autoevaluación

```bash
python autoevaluacion.py
```

## Cómo funciona una consulta

| Etapa | Descripción | Bloque |
|---|---|---|
| Índice | Chroma persistido en `vectorstore/`. Al arrancar se compara con el corpus y solo se reindexa el procedimiento que cambió | 24-25 |
| Recuperación | 3 fragmentos más cercanos, cada uno con id estable (`fuente#n`) | 26-27 |
| Filtro de inyección | Se descartan fragmentos con patrones de inyección. Si no queda contexto confiable, se responde que no hay información, sin llamar al modelo | 31 |
| Prompt | Versión activa del registro de prompts, mensaje de sistema separado y contexto delimitado con `<contexto>` | 31-32 |
| Generación | Gemini, con reintentos ante errores 429 y 503 | 14, 30 |
| Citas | La respuesta termina con `Fuentes:` y el fragmento de cada `[n]` citado | 26 |
| Registro | Logs JSON con `trace_id`, latencia por etapa, tokens y costo. La pregunta se registra solo como largo y huella | 28, 31 |

## Criterios no compensables

| Criterio | Cómo se cumple | Prueba |
|---|---|---|
| El pipeline corre sin excepciones no capturadas | Errores temporales con reintento; cualquier otro error queda registrado como `consulta_fallida` | `test_1` |
| Cada respuesta cita su fuente | Sección `Fuentes:` con el id del fragmento | `test_2` |
| Sin contenido sensible en los logs | Solo largos, huellas e ids; nunca la pregunta ni el texto de los fragmentos | `test_3` |
| Supervisión humana funcionando | `interrupt()` antes de relanzar un job; solo `Command(resume=True)` la ejecuta | `test_4` |

## Evidencia de las demás dimensiones

| Dimensión | Archivo |
|---|---|
| Precisión y recall de la recuperación (24 casos) | `../bloque_27/resultados_recuperacion.json` |
| Corrida real de latencia y costo | `../bloque_28/registros_latencia_costo.jsonl` |
| Decisión de personalización | `../bloque_30/decision_personalizacion.md` |
| Matriz de riesgos | `../bloque_32/matriz_riesgos.py` |

## Solución de problemas

**"La ejecución de scripts está deshabilitada en este sistema" (Windows)**
Aparece al activar el entorno. Ejecuta una vez y vuelve a activar:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

**`GEMINI_API_KEY: FALTA` en `verificar_entorno.py`**
El `.env` no existe en `modulo_2/gate_2` o no se guardó. Revisa su contenido:

```powershell
Get-Content .env      # Mac/Linux: cat .env
```

**`429 RESOURCE_EXHAUSTED`**
Se superó la cuota por minuto del plan gratuito. El servicio reintenta solo; si persiste, espera un minuto y vuelve a ejecutar.

**`503 UNAVAILABLE`**
El modelo de Gemini está saturado. Es temporal: el servicio reintenta; si persiste, vuelve a intentar más tarde.

**`Collection expecting embedding with dimension of ...`**
Se abrió un índice creado con otros embeddings. El modo real usa `vectorstore/` y el simulado `vectorstore_simulado/`; si cambiaste el modelo de embeddings, borra la carpeta del índice y vuelve a ejecutar.

**`can't open file ... No such file or directory`**
No estás en `modulo_2/gate_2`. Entra a esa carpeta y repite el comando.

**`ModuleNotFoundError`**
El entorno virtual no está activo o faltan dependencias. Actívalo (paso 2) y ejecuta `pip install -r requirements.txt`.

**`Invalid requirement: '﻿...'` al instalar**
`requirements.txt` quedó guardado como UTF-8 con BOM. Ábrelo en VS Code y guárdalo como UTF-8.

## Limitaciones

- El filtro de inyección se basa en patrones: un ataque reescrito con sinónimos u otro idioma puede no detectarse. Es una capa de defensa, no la única.
- Los comandos de Control-M de PROC-04 a PROC-07 no están validados contra la documentación oficial de BMC.
- La supervisión usa `InMemorySaver`: una aprobación pendiente se pierde si el proceso se reinicia.

## Registro del ensayo de instalación limpia

| Fecha | Entorno | Resultado |
|---|---|---|
| 2026-12-01 | Entorno virtual nuevo, Python 3.13, solo `requirements.txt` | Instalación sin errores; 10 pruebas aprobadas; `servicio_rag.py --simulado` y `supervision.py` terminan sin errores |
|  Clonado desde GitHub, con API real | |
| 2026-12-01 | Windows, Python 3.13.5, Gemini real | Índice creado (34 fragmentos); respuestas con fuentes citadas; 324 tokens de entrada y 59 de salida, US$ 0,00024 |
| 2026-12-02 | Clon desde GitHub en GitHub Codespaces (Linux, Python 3.14.2), entorno nuevo, Gemini real | Instalación sin errores; 10 pruebas aprobadas; índice creado en la primera corrida; respuesta citada (324 + 33 tokens, US$ 0,00018); supervisión aprueba, rechaza y bloquea doble aprobación |