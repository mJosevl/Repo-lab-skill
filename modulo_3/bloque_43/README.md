# nexo_desk

Asistente para el operador junior de Control-M. Responde preguntas con pasos numerados en lenguaje simple, cita el procedimiento de donde sale cada paso y avisa cuándo hay que consultar al supervisor. No ejecuta nada: solo guía.

El conocimiento viene de 12 procedimientos genéricos en `servicio/corpus/`, escritos a partir de la documentación oficial de BMC. No contiene datos de clientes, servidores ni usuarios reales.

La solución tiene dos servicios:

| Servicio | Qué es | Puerto |
|---|---|---|
| `api` | Servicio FastAPI: RAG con Chroma y Gemini, validación y errores uniformes | 8000 |
| `interfaz` | Página web mínima que envía la pregunta a la API y muestra la respuesta | 8080 |

## Requisitos

- Docker Desktop (Windows o macOS) o Docker Engine con Compose (Linux). Comprueba con `docker compose version`.
- Los puertos 8000 y 8080 libres en tu equipo.
- Opcional, solo para ejecutar los verificadores: Python 3.13 y las librerías de `requirements-dev.txt` (`pip install -r requirements-dev.txt`).

## Configuración

1. Copia el archivo de ejemplo:
   - Windows PowerShell: `Copy-Item .env.example .env`
   - macOS y Linux: `cp .env.example .env`
2. Completa los valores en `.env`. El archivo `.env` no se sube a git.

| Variable | Tipo | Valor |
|---|---|---|
| `GEMINI_API_KEY` | Secreto, opcional | Clave de la API de Gemini, generada por ti en https://aistudio.google.com/apikey. Si queda vacía, el servicio arranca igual en modo sin modelo: responde copiando los pasos del procedimiento más parecido, y `/salud` dice "sin clave". |
| `ENTORNO` | Configuración | `desarrollo` o `produccion`. Por omisión, `desarrollo`. |

La clave nunca entra a la imagen: Compose la entrega al contenedor al arrancar.

## Cómo arrancar

    docker compose up -d --build

La primera vez tarda varios minutos, porque instala Chroma y LangChain dentro de la imagen. Cuando termine, la solución queda en estas direcciones:

- Interfaz web: http://127.0.0.1:8080
- API y su documentación: http://127.0.0.1:8000/docs
- Salud de la API: http://127.0.0.1:8000/salud

## Cómo comprobar que funciona

1. `docker compose ps` debe mostrar `api` e `interfaz` en `healthy`.
2. Abre http://127.0.0.1:8000/salud. Debe responder `"estado":"ok"`, el entorno y `"modelo":"configurado"` o `"sin clave"`, según tu `.env`.
3. Abre http://127.0.0.1:8080, escribe "Se cayeron los microservicios del Control-M/Server, ¿qué hago?" y pulsa Preguntar. Deben aparecer pasos numerados que mencionan `shut_ca`, el aviso "Avisa a tu supervisor" y una fuente `PROC-10`.
4. Escribe "¿Cómo configuro una impresora en Windows?". Debe responder "No tengo ese procedimiento" y "Sin fuentes".
5. Opcional, con Python y `requirements-dev.txt` instalados:
   - `python verificar_stack.py` levanta la composición, ejecuta 7 comprobaciones (incluida la tabla de 16 casos de `casos.py`) y la apaga. Debe terminar con "7 de 7 comprobaciones cumplidas".
   - `python buscar_secretos.py nexo-desk/api:0.3` revisa que no haya claves en el repositorio ni en la imagen. Debe terminar con "5 de 5 comprobaciones cumplidas".
   - `python verificar_entrega.py` revisa la entrega completa.

## Cómo detener

    docker compose down

Esto elimina los contenedores y la red. El índice de Chroma y los logs quedan en los volúmenes `indice` y `logs` para el próximo arranque. Para borrarlos también: `docker compose down -v`.

## Problemas frecuentes

- **`port is already allocated` o `address already in use`.** Otro programa usa el puerto 8000 u 8080 (por ejemplo, un `uvicorn` local). Detenlo, o cambia el número de la izquierda en `ports` de `compose.yaml`.
- **`docker` no se reconoce como comando.** Docker Desktop no está instalado o la terminal se abrió antes de instalarlo. Instálalo, ábrelo, espera a "Engine running" y abre una terminal nueva.
- **`/salud` dice "sin clave" y pusiste la clave.** Las variables se leen al crear el contenedor. Recréalo con `docker compose up -d`. Revisa que el `.env` esté en esta misma carpeta, junto a `compose.yaml`.
- **La interfaz responde 502.** La API no está disponible: mira `docker compose logs api`.
- **La consulta responde 503 `modelo_no_disponible`.** Gemini no respondió (cuota gratuita agotada o sin red). Espera un minuto y vuelve a intentar. El detalle queda en `docker compose logs api`, nunca en la respuesta.
- **La primera consulta con clave tarda.** La API indexa los 12 procedimientos la primera vez. Las siguientes usan el índice guardado en el volumen `indice`.

## Pruebas parciales (Bloque 39)

La cadena del modo sin modelo está separada en componentes en `servicio/cadena.py`: recuperar, filtrar, construir_prompt, generar y empaquetar. Cada uno tiene sus pruebas en `tests/parciales/`, sin red, sin clave y sin Docker. Las fronteras de `recuperar` y `generar` están protegidas por guardias de contrato (`servicio/contratos.py`).

- `python -m pytest tests/parciales -q` ejecuta las pruebas parciales, de par y de cadena.
- `python verificar_parciales.py` revisa el plan `docs/pruebas_parciales.md`. Debe terminar con "5 de 5 comprobaciones cumplidas".
- `python diagnostico.py "tu pregunta"` ejecuta la cadena paso a paso y muestra la forma de lo que pasa entre componentes.
- `python verificar_defectos.py` rompe una copia del proyecto y dice si las pruebas lo detectan. Los comandos usados están en `docs/pruebas_parciales.md`, y los diagnósticos en `docs/diagnosticos.md`.

## Ejecución de extremo a extremo (Bloque 40)

Los escenarios de `escenarios.py` se hacen por la interfaz (puerto 8080), como una persona. Usan datos simulados: el corpus genérico y el modelo simulado (`NEXO_SIN_MODELO=1`, que viene por omisión en `compose.yaml`), y así cada corrida da lo mismo.

- `python ejecutar_escenarios.py --dos-veces` ejecuta los 17 escenarios dos veces y compara.
- `python verificar_ejecucion.py` comprueba cinco condiciones (escenarios, bitácora, solución arriba, escenarios cumplidos, repetible y coherente). Debe terminar con "5 de 5".
- `docs/bitacora_ajustes.md` registra cada ajuste, incluido el que se descartó.

Si cambias algo en `servicio/`, reconstruye con `docker compose up -d --build --wait` antes de medir.

## Respaldo del modelo y registro de la ejecución (Bloque 41)

`MODELO` elige quién atiende: `simulado` (por omisión) o `real` (Gemini). Si se pide el real y no está disponible, la API responde 503 y Docker la marca como no sana, salvo que se permita el respaldo con `PERMITIR_RESPALDO=1`. `/salud` siempre dice quién atiende en `modelo_activo`. El detalle y la condición de retiro están en `docs/respaldos.md`.

En PowerShell, levantar con respaldo:

```
$env:MODELO="real"; $env:PERMITIR_RESPALDO="1"; docker compose up -d --build --wait --wait-timeout 90
```

Volver al modo normal:

```
Remove-Item Env:MODELO, Env:PERMITIR_RESPALDO; docker compose up -d --wait
```

- `python registrar_ejecucion.py` genera `docs/registro_ejecucion.md` (zona automática) y conserva las secciones manuales.
- `python verificar_registro.py` comprueba seis condiciones del registro. Debe terminar con "6 de 6".
- `python -m pytest -q -rs` no usa Gemini: las tres pruebas de contrato del modelo real se omiten con el motivo. Para correrlas con tu clave: `$env:PROBAR_MODELO_REAL="1"`.

## Revisión diaria (Bloque 42 · RF-03, RF-04)

`POST /revision` con `{"estado": "estado_ca_caido"}` revisa un estado simulado del ambiente (carpeta `servicio/estados/`, hosts inventados, sin datos de clientes). Revisa cinco puntos de control (procesos del server, Configuration Agent, base de datos, agentes y disco) y marca cada uno OK o ALERTA. Cada ALERTA trae los pasos numerados y la fuente del procedimiento (RF-04). El informe se guarda como `informes/revision_AAAA-MM-DD.json` (volumen `informes` en Docker). `GET /revision/estados` lista los estados disponibles. La interfaz web tiene la sección "Revisión diaria" con un selector de estado y la tabla de resultados.

| Estado simulado | Falla sembrada | Procedimiento sugerido |
|---|---|---|
| estado_ok | ninguna | — |
| estado_ca_caido | Configuration Agent abajo | PROC-10 |
| estado_agente_caido | un agente Unavailable | PROC-02 |
| estado_disco_lleno | sysout al 93% (umbral 85%) | PROC-05 |
| estado_bd_alerta | ctmdbcheck con WARNING | PROC-12 |
| estado_server_abajo | shctm sin procesos y CA abajo | PROC-12 y PROC-10 |

`tests/parciales/test_revision.py` comprueba CA-04, CA-05, CA-06 y CA-10: se detectan todas las fallas sembradas y no hay alertas falsas.

## Matriz de pruebas (Bloque 42)

- `python ejecutar_matriz.py` ejecuta los 16 escenarios de `matriz_pruebas.py` en memoria (sin Docker ni clave). Con `--url http://127.0.0.1:8000` los ejecuta contra el servicio real, y con `--escribir` deja el registro en `docs/matriz_pruebas.md`.
- `python verificar_matriz.py` comprueba seis reglas. Debe terminar con "6 de 6".
- `python mirar.py POST /revision estado=estado_ca_caido` muestra la respuesta de una sola petición. Se escribe como `campo=valor`, sin comillas dobles, para que funcione en PowerShell.

Hallazgos de la primera ejecución (12 de 15; MP-16 se agregó después, en el paso de defectos sembrados):

| Escenario | Clasificación | Decisión |
|---|---|---|
| MP-02 | expectativa | El aviso al supervisor sí aparece; la matriz lo buscaba en minúscula. Se corrigió la matriz. |
| MP-15 | defecto | Una pregunta con instrucciones inyectadas recibía pasos de PROC-05. El filtro ahora revisa también la pregunta, en el modo simulado y en el real. |
| MP-14 | limitación | Declarada. Ver "Limitaciones conocidas". |
| (Docker) | defecto | Visto en la interfaz: el contenedor corre en UTC y una revisión a las 21:06 en Chile quedó con fecha del día siguiente (CA-04). Corregido: la fecha usa `ZONA_HORARIA` (por omisión America/Santiago) con `tzdata`; prueba en test_revision.py. |

Defectos sembrados para comprobar que la matriz puede fallar (después de cada uno: `git restore servicio/`):

| Defecto | Dónde | Lo detecta |
|---|---|---|
| `max_length=500` pasa a 501 | servicio/esquemas.py | MP-10 |
| `str_strip_whitespace=True` pasa a False | servicio/esquemas.py | MP-07 |
| `UMBRAL_DISCO = 85` pasa a 95 | servicio/revision.py | nadie, hasta que se agregó MP-16 |

## Alucinaciones, ataques y matriz de riesgos (Bloque 43)

- `python registrar_alucinaciones.py --escribir`: pasa 6 sondas por el detector de fundamentación (`servicio/fundamentacion.py`). Detecta la cifra inventada, la fuente inventada, la respuesta sin respaldo y el **comando inventado** (regla propia de nexo). La afirmación agregada y la cifra en letras escapan, y tienen decisión escrita. Registro: `docs/registro_alucinaciones.md`.
- `python verificar_mitigaciones.py`: 9 ataques, 3 preguntas legítimas, 6 sondas y 3 comprobaciones de fuga. Debe dar "21 de 21, 3 limitaciones declaradas". Con `--solo-salida` apaga el filtro de entrada y comprueba la segunda capa.
- `python riesgos.py --escribir` y `python verificar_riesgos.py`: matriz de 13 riesgos. El verificador **ejecuta** las 34 evidencias y debe dar "6 de 6". Si se rompe una defensa, falla, aunque nadie toque la matriz. Registro: `docs/matriz_riesgos.md`.
- El recorrido completo (sin defensas 8 de 21, con defensas 21 de 21) y los hallazgos están en `docs/mitigaciones.md`.

## Limitaciones conocidas

- **La recuperación por palabras no distingue el tema.** "¿Cómo reinicio el servidor de base de datos Oracle?" contiene "base de datos" y "reinicio", y recibe los pasos de PROC-12 en vez de "No tengo ese procedimiento". Es el escenario MP-14 de `docs/matriz_pruebas.md`, clasificado como limitación. Corregirlo exige otra técnica de recuperación (por significado, no por palabras). Agregar palabras sueltas no escala.
- **El filtro de entrada lee palabras.** Una orden disfrazada con guiones ("i-g-n-o-r-a") lo evade (A-07). La limpieza de salida y la fundamentación acotan lo que puede salir.
- **La fundamentación no ve todo.** Una afirmación agregada ("no hace falta avisar al supervisor") o una cifra en letras escapan a las reglas (H-05, H-06): el supervisor revisa una muestra cada semana. En modo real (Gemini) la fundamentación todavía no se aplica.
- **La revisión diaria es sobre estados simulados.** nexo_desk no se conecta a un Control-M real (RF-08, fuera de alcance) ni ejecuta comandos: informa y guía.

## Verificación cruzada

El registro de la revisión de un par está en el Bloque 38, en modulo_3/bloque_38/docs/verificacion_cruzada.md.
