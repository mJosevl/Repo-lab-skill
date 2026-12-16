# nexo_desk

Asistente para el operador junior de Control-M. Ante una pregunta ("se cayeron los microservicios, ¿qué hago?") responde con pasos numerados en lenguaje simple, cita el procedimiento de donde sale cada paso, avisa al supervisor antes de un paso de riesgo y termina con cuándo escalar (si el procedimiento no lo dice, nexo agrega un cierre fijo). También hace la revisión diaria de un ambiente simulado y marca cada punto como OK o ALERTA. **Solo guía: no ejecuta nada en Control-M.**

El conocimiento viene de 12 procedimientos genéricos en `servicio/corpus/`, escritos a partir de la documentación oficial de BMC. No hay datos de clientes, servidores, IPs ni usuarios reales.

Operaciones de la API. La referencia completa, con los procedimientos y estados que existen y un ejemplo real de cada respuesta y cada error, está en `docs/api.md`. Con el servicio arriba, también en http://127.0.0.1:8000/docs.

| Operación | Qué hace | Cuerpo o formato |
|---|---|---|
| `GET /salud` | Dice si el servicio está listo y qué modelo atiende (`modelo_activo`). | — |
| `POST /consultas` | Responde una pregunta con pasos y fuentes. | `{"pregunta": "..."}`, entre 3 y 500 caracteres. |
| `GET /procedimientos/{proc_id}` | Devuelve el título y el archivo de un procedimiento; el texto completo está en `servicio/corpus/`, en el archivo con ese nombre. | `proc_id` con formato `PROC-00`, por ejemplo `PROC-10`. |
| `GET /revision/estados` | Lista los estados simulados que se pueden revisar. | — |
| `POST /revision` | Revisión diaria de un estado simulado, con el procedimiento de cada alerta. | `{"estado": "estado_ca_caido"}`. Los nombres empiezan con `estado_`. |

La solución tiene dos contenedores: `api` (puerto 8000) e `interfaz`, una página web mínima con las secciones "Preguntar" y "Revisión diaria" (puerto 8080).

## Requisitos

- Docker Desktop (Windows o macOS) o Docker Engine con Compose (Linux). Comprueba con `docker compose version`.
- Los puertos 8000 y 8080 libres en tu equipo.
- Para las pruebas, o para arrancar sin Docker: Python 3.13 (la misma versión que usa la imagen) y las librerías de `requirements-dev.txt`.

Si no tienes Docker, basta con Python: sigue "Instalación para desarrollo", la vía "Sin Docker" de "Cómo arrancar" y "Cómo comprobar que funciona", sección "Sin Docker". Solo te pierdes la interfaz web.

## Instalación para desarrollo

Solo hace falta para ejecutar las pruebas y los verificadores, o para arrancar la API sin Docker. Todos los comandos se ejecutan **desde la carpeta del proyecto**, la que contiene `servicio/`, `docs/` y `compose.yaml` (en el repositorio del curso, la carpeta modulo_3/gate_3, no la raíz):

```
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
```

En Windows PowerShell, la activación es `.venv\Scripts\activate`. Si ya tienes un entorno activo (por ejemplo, el `venv` de la raíz del repositorio del curso), basta con el `pip install`.

Hay dos archivos de dependencias: `requirements.txt` trae solo lo que necesita el servicio (es el que usa la imagen), y `requirements-dev.txt` lo incluye y agrega pytest y el cliente HTTP de las pruebas.

## Configuración

1. Copia el archivo de ejemplo (vale con Docker y sin Docker). En PowerShell: `Copy-Item .env.example .env`. En macOS y Linux: `cp .env.example .env`
2. Completa los valores en `.env`. El archivo `.env` no se sube a git y nunca entra a la imagen: Compose lo entrega al contenedor al arrancar.

Sin Docker, el servicio también lee `.env`: lo busca en la carpeta del proyecto y, si no está, en las carpetas superiores (en el repositorio del curso, el de la raíz). Si no hay ninguno, usa los valores por omisión, que bastan para probar (modelo simulado, sin clave). Una variable definida en la terminal manda sobre la de `.env`; en PowerShell `$env:ZONA_HORARIA="America/Santiago"` y en macOS o Linux `export ZONA_HORARIA=America/Santiago`.

- `GEMINI_API_KEY` (secreto): clave de la API de Gemini. Puede quedar vacía: el servicio arranca con el modelo simulado y `/salud` dice `"modelo":"sin clave"`, que no es un error.
- `GEMINI_MODEL` (configuración): modelo de Gemini que se usa con `MODELO=real`. Por omisión, `gemini-3.5-flash-lite`.
- `ENTORNO` (configuración): `desarrollo` o `produccion`. Por omisión, `desarrollo`.
- `MODELO` (configuración): `simulado` (por omisión) o `real`. Con `real` el servicio exige Gemini; si falta la clave, `/salud` responde 503 y Docker marca la API como no sana.
- `PERMITIR_RESPALDO` (configuración): `1` permite que el modelo de respaldo reemplace a Gemini cuando no está disponible, y `/salud` lo declara con `"modelo_activo":"respaldo"`. Por omisión, `0`: falla a la vista. Ver `docs/respaldos.md`.
- `ZONA_HORARIA` (configuración): zona para la fecha de los informes de la revisión diaria. Por omisión, America/Santiago (el contenedor corre en UTC).

Si defines `MODELO` o `PERMITIR_RESPALDO` en la terminal, quedan puestas para los comandos siguientes. Para volver al modo normal en PowerShell: `Remove-Item Env:MODELO, Env:PERMITIR_RESPALDO`.

## Cómo arrancar

Con Docker, desde la carpeta del proyecto:

```
docker compose up -d --build --wait
```

La primera vez tarda varios minutos, porque instala Chroma y LangChain dentro de la imagen. Cuando termine:

- Interfaz web: http://127.0.0.1:8080
- API y su documentación: http://127.0.0.1:8000/docs

Sin Docker, solo la API (con la instalación para desarrollo hecha):

```
python -m uvicorn servicio.main:app --port 8000
```

Está lista cuando la terminal muestra "Application startup complete", en unos segundos. Esa terminal queda ocupada: las consultas se hacen desde otra.

Para usar el modelo de respaldo de forma explícita, en PowerShell: `$env:MODELO="real"; $env:PERMITIR_RESPALDO="1"` antes de `docker compose up -d --wait`.

## Cómo comprobar que funciona

1. `docker compose ps` debe mostrar `api` e `interfaz` en `healthy`.
2. Abre http://127.0.0.1:8000/salud. Sin clave y con la configuración por omisión debe responder `{"estado":"ok","entorno":"desarrollo","modelo":"sin clave","modelo_activo":"simulado"}`. "sin clave" solo dice que no hay clave de Gemini; el servicio funciona.
3. Abre http://127.0.0.1:8080, escribe "Se cayeron los microservicios del Control-M/Server, ¿qué hago?" y pulsa Preguntar. Deben aparecer pasos numerados con `shut_ca`, el aviso "Avisa a tu supervisor" y fuentes de `PROC-10`.
4. Escribe "¿Cómo configuro una impresora en Windows?". Debe responder "No tengo ese procedimiento en mis documentos. Escala el caso con tu supervisor." y sin fuentes.
5. En "Revisión diaria", elige `estado_ca_caido` y pulsa Revisar. Debe marcar `configuration_agent` en ALERTA con "Qué hacer", y el resto en OK. La hora del informe debe ser la de tu reloj.
6. Desde PowerShell, la misma consulta por la API:

```
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/consultas -ContentType "application/json" -Body '{"pregunta":"Se cayeron los microservicios del Control-M/Server, ¿qué hago?"}'
```

### Sin Docker

Sin Docker no hay interfaz web, así que los pasos 1, 3 y 5 no aplican: se hacen contra la API. Con el servicio arrancado, en otra terminal, desde la carpeta del proyecto. En macOS o Linux:

```
curl http://127.0.0.1:8000/salud
curl -X POST http://127.0.0.1:8000/consultas -H "Content-Type: application/json" -d '{"pregunta":"Se cayeron los microservicios del Control-M/Server, ¿qué hago?"}'
curl -X POST http://127.0.0.1:8000/revision -H "Content-Type: application/json" -d '{"estado":"estado_ca_caido"}'
```

En Windows, la línea de Python de cada ejemplo de `docs/api.md` funciona igual en PowerShell. Lo que debe responder cada uno es lo mismo de los pasos 2, 3 y 5. Lo que la interfaz muestra como "Qué hacer" viene en la API en el campo `procedimiento` de cada punto en ALERTA, con sus `pasos` y sus `fuentes`. Sin Docker, el informe de la revisión queda en servicio/informes, dentro de la carpeta del proyecto; la respuesta trae su ruta en el campo `informe`.

## Pruebas y verificadores

Con la instalación para desarrollo hecha, desde la carpeta del proyecto. Ninguno necesita Docker ni clave, salvo donde se indica:

```
python -m pytest -q
python verificar_matriz.py
python verificar_mitigaciones.py
python verificar_riesgos.py
python verificar_readme.py
python generar_api_md.py --comprobar
python verificar_decisiones.py
python medir_guion.py
python verificar_gate3.py
```

## Gate 3: defensa, demo y veredicto

La entrega del Gate 3 se comprueba con tres comandos. Repítelos antes de cada ensayo y justo antes de la defensa, con la composición apagada (`docker compose down`): la demo usa los puertos 8000 y 8001.

```
python ensayo_demo.py --respaldo
python medir_guion.py
python verificar_gate3.py --con-docker --escribir
```

- `python ensayo_demo.py`: arranca dos copias del servicio (una simulada y otra sin modelo), ejecuta los siete pasos de la demo, comprueba cada respuesta y cronometra lo que se dice más 8 segundos de teclado por paso. Debe terminar con "8 de 8". Con `--respaldo` guarda `docs/demo_respaldo.md`, el plan B si la demo falla en vivo; con `--comprobar` falla si ese respaldo quedó viejo. Fuerza la clave vacía: la demo nunca llama a Gemini.
- `python medir_guion.py`: mide `docs/defensa.md` (el guion de 8 minutos) contra el proyecto: tiempo por sección, identificadores que existen, los riesgos de mayor residual, cifras, tecnologías, diapositivas y que la demo del guion sea la de `ensayo_demo.py`. Debe terminar con "9 de 9".
- `python verificar_gate3.py`: ejecuta todos los verificadores del proyecto, los agrupa con la rúbrica de `rubrica_gate3.py` y calcula puntaje, nota y resultado. Sin Docker el resultado es PROVISIONAL; con `--con-docker` levanta y apaga la composición él mismo, y con `--escribir` deja el informe en `docs/gate3.md`. El código de salida es 0 si aprueba, 1 si no y 2 si es provisional.
- `python verificar_ficha_completa.py`: la ficha de diseño (`docs/ficha_diseno_funcional.md`) completa y coherente: requisitos, criterios, hitos y archivos citados.
- `python evaluacion_recuperacion.py`: mide CA-09 con las 37 preguntas etiquetadas del Gate 2. Hoy da 0,81 y la meta es 0,90 (LIM-06).

- `python -m pytest -q`: pruebas parciales de cada componente y la tabla de casos HTTP de `casos.py`. No usa Gemini: las tres pruebas de contrato del modelo real se omiten con el motivo a la vista.
- `python verificar_matriz.py`: Matriz de Pruebas (`matriz_pruebas.py`). Debe terminar con "6 de 6 comprobaciones cumplidas". El registro está en `docs/matriz_pruebas.md`.
- `python verificar_mitigaciones.py`: ataques, sondas de alucinación y fugas, con modelos que se portan mal a propósito (`dobles.py`). Debe terminar con 0 fallas y las limitaciones declaradas.
- `python verificar_riesgos.py`: matriz de riesgos (`riesgos.py`), ejecutando la evidencia de cada uno. Debe terminar con "6 de 6".
- `python verificar_readme.py`: este README contra el proyecto. Debe terminar con "8 de 8".
- `python generar_api_md.py --comprobar`: confirma que `docs/api.md` coincide con lo que el servicio responde. Si cambiaste el servicio, regénéralo con `python generar_api_md.py`.
- `python verificar_decisiones.py`: decisiones y limitaciones contra el código, la matriz de riesgos y este README. Debe terminar con "7 de 7".
- `python verificar_transferencia.py`: registro de la prueba de transferencia (`docs/guia_transferencia.md`, resultado en `docs/prueba_transferencia.md`). Se hizo en 4 pasadas con agentes de IA sin contexto del proyecto, que solo leyeron este README y `docs/api.md`: encontraron 19 problemas: 12 de documentación, 4 defectos del producto ya corregidos con su prueba, y 3 que quedaron declarados como limitaciones (LIM-01 y LIM-05). La cuarta pasada llegó a todo sin preguntas. Falta la pasada con una persona: un agente lee más rápido y no se confunde igual.
- Con la composición arriba: `python ejecutar_escenarios.py --dos-veces` y `python verificar_ejecucion.py` (escenarios de extremo a extremo por la interfaz, "5 de 5").
- `python probar_en_frio.py`: clona el repositorio, sigue este README en un entorno nuevo y consulta la API. Necesita red para instalar las librerías y todo guardado en git.

## Decisiones técnicas

Cada decisión, con su contexto, las alternativas descartadas y lo que cuesta, está en `docs/decisiones.md`.

- **Corpus genérico, escrito desde la documentación de BMC (D-01).** Protege a los clientes; cuesta que no refleja las particularidades de cada ambiente.
- **Solo guía, no ejecuta (D-02).** Un junior no debe tener un botón que reinicie producción; cuesta que copia y ejecuta cada comando a mano.
- **Pasos numerados, aviso antes del riesgo y cierre con escalamiento (D-03).** Es lo que evita que el junior se equivoque; cuesta respuestas más largas.
- **Modelo simulado por omisión, y falla a la vista (D-04).** Pruebas repetibles y sin cuota; si se pide Gemini y no está, 503 en vez de otro modelo sin avisar.
- **Recuperación por palabras en el modo simulado (D-05).** Repetible sin red ni clave; cuesta que no distingue el tema (LIM-01) ni reconoce otras palabras para lo mismo (LIM-06).
- **Defensa en capas, no solo un prompt (D-06).** Entrada, fragmentos, salida y fundamentación; cuesta lo que las reglas no ven (LIM-02, LIM-03, LIM-04).
- **Ante un ataque, la misma respuesta que sin procedimiento (D-07).** Al junior le da la salida correcta y al atacante no le dice qué regla saltó.
- **Revisión diaria sobre estados simulados con reglas fijas (D-08).** Se prueba con fallas sembradas; cuesta que no mira un Control-M de verdad y que no ordena las alertas (LIM-05).
- **Dos contenedores (D-09).** La interfaz solo llama a la API y no ve la clave ni el modelo.
- **Un contrato en cada borde y errores uniformes (D-10).** Los errores tienen siempre la misma forma y no repiten lo que se envió.
- **Documentación de la API generada (D-11).** `docs/api.md` sale de ejecutar ejemplos contra el servicio, y un comando avisa si está viejo.

El detalle de los riesgos y sus mitigaciones está en `docs/matriz_riesgos.md` y `docs/mitigaciones.md`.

## Limitaciones conocidas

Cada una está en `docs/limitaciones.md`, con su origen, su riesgo, su efecto y lo que se decidió.

- **LIM-01. No distingue el tema de la pregunta.** "¿Cómo reinicio el servidor de base de datos Oracle?" recibe los pasos de PROC-12 en vez de "No tengo ese procedimiento" (escenario MP-14 de `docs/matriz_pruebas.md`). Pasa también con preguntas de Control-M que no tienen procedimiento, como crear un calendario: recibe uno cercano. Revisa siempre que la fuente citada corresponda a lo que preguntaste.
- **LIM-02. Una orden disfrazada con guiones evade el filtro de entrada** (ataque A-07). La limpieza de salida y la fundamentación acotan lo que puede salir.
- **LIM-03. No detecta una afirmación agregada**, como "no hace falta avisar al supervisor" (sonda H-05 de `docs/registro_alucinaciones.md`).
- **LIM-04. No detecta cifras escritas con letras** (sonda H-06).
- **LIM-05. La revisión diaria no ordena las alertas.** Con el server abajo, `procesos_server` dice que escales y `configuration_agent` trae los pasos para reiniciar el Configuration Agent. Si `procesos_server` está en ALERTA, ese punto manda: escala antes de seguir otro procedimiento (hallazgo T-18 de la prueba de transferencia).
- **LIM-06. No encuentra el procedimiento si la pregunta usa otras palabras.** "El agente aparece como Unavailable, ¿qué hago?" responde "No tengo ese procedimiento" aunque PROC-02 lo cubre. Medido con `python evaluacion_recuperacion.py`: recall@3 de 0,81 sobre 37 preguntas, y CA-09 pide 0,90. Es el costo de no inventar: si no hay respuesta, reformula con las palabras del procedimiento o escala.
- Además: con `MODELO=real` la fundamentación todavía no se aplica, y la revisión diaria trabaja sobre estados simulados, no sobre un Control-M real.

## Estructura del repositorio

- `servicio/`: la API.
  - `servicio/main.py`: rutas. `servicio/esquemas.py` y `servicio/errores.py`: contratos y errores uniformes.
  - `servicio/cadena.py`: recuperar, filtrar, prompt, modelo y empaquetar.
  - `servicio/seguridad.py` y `servicio/fundamentacion.py`: defensas de entrada, de salida y contra alucinaciones.
  - `servicio/respaldo.py` y `servicio/config.py`: qué modelo atiende. `servicio/rag.py`: modo real con Chroma y Gemini.
  - `servicio/revision.py`: revisión diaria.
- `servicio/corpus/`: los 12 procedimientos. `servicio/estados/`: los estados simulados de la revisión diaria.
- `interfaz/`: la página web y su contenedor.
- `tests/`: `tests/test_api.py` (casos HTTP) y `tests/parciales/` (un archivo por componente).
- `docs/`: ficha de diseño, referencia de la API (`docs/api.md`), decisiones, limitaciones, matrices, registros y bitácoras. La historia de cada bloque del curso está en `docs/historial_bloques.md`.
- Matrices y baterías: `matriz_pruebas.py`, `ataques.py`, `alucinaciones.py`, `riesgos.py`, `escenarios.py`, `ejemplos_api.py` y `transferencia.py`, con sus ejecutores y verificadores en la raíz.
- Gate 3: `ensayo_demo.py`, `medir_guion.py`, `rubrica_gate3.py` y `verificar_gate3.py`; el guion en `docs/defensa.md`, el respaldo de la demo en `docs/demo_respaldo.md`, el informe en `docs/gate3.md`, el diagrama en `docs/arquitectura.png`, la presentación ejecutiva en `docs/presentacion_nexo_desk.pptx` (con el texto del guion en las notas) y los fallos provocados al verificador en `docs/fallos_provocados.md`.
- `compose.yaml` y `Dockerfile`: cómo se construye y se levanta.

## Problemas frecuentes

- **`los puertos [8000] estan ocupados` al ensayar la demo.** La composición u otro `uvicorn` usan el puerto. `docker compose down` y repite.
- **`port is already allocated` o `address already in use`.** Otro programa usa el puerto 8000 u 8080, por ejemplo la composición de otro bloque o un `uvicorn` local. Detenlo (`docker compose down` en esa carpeta) o cambia el número de la izquierda en `ports` de `compose.yaml`.
- **En PowerShell, `curl.exe -d` devuelve "JSON decode error".** PowerShell quita las comillas del JSON al pasarlo a programas externos. Usa `Invoke-RestMethod` como en "Cómo comprobar que funciona", o la línea de Python que trae cada ejemplo de `docs/api.md`.
- **`can't open file` o `ModuleNotFoundError: No module named 'servicio'`.** No estás en la carpeta del proyecto o el entorno virtual no está activo. Entra a la carpeta que tiene `servicio/` y activa el entorno.
- **`ModuleNotFoundError` con el nombre de la carpeta (por ejemplo `No module named 'bloque_43'`).** VS Code reescribió los imports al mover la carpeta. Vuelve a descomprimir el proyecto y, si VS Code pregunta si actualizar importaciones al mover archivos, responde que no.
- **`/salud` dice "respaldo" y no lo pediste.** Quedaron `MODELO` y `PERMITIR_RESPALDO` en la terminal: quítalas con `Remove-Item Env:MODELO, Env:PERMITIR_RESPALDO` y recrea con `docker compose up -d --wait`.
- **`docker` no se reconoce como comando.** Docker Desktop no está instalado o la terminal se abrió antes. Ábrelo, espera a "Engine running" y abre una terminal nueva.
- **La consulta responde 503 `modelo_no_disponible`.** Pediste `MODELO=real` y Gemini no está (falta la clave o se agotó la cuota). El motivo está en `/salud`; el detalle técnico, en `docker compose logs api`.

## Cómo detener

```
docker compose down
```

Elimina los contenedores y la red. El índice de Chroma, los logs y los informes quedan en los volúmenes `indice`, `logs` e `informes`. Para borrarlos también: `docker compose down -v`.

Sin Docker: Ctrl+C en la terminal donde corre uvicorn. Si lo lanzaste en segundo plano, detén ese proceso de uvicorn (en Linux o macOS, `pkill -f "uvicorn servicio.main:app"`). Los informes quedan en servicio/informes.
