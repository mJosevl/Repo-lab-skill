# nexo_desk

Asistente para el operador junior de Control-M. Ante una pregunta ("se cayeron los microservicios, ¿qué hago?") responde con pasos numerados en lenguaje simple, cita el procedimiento de donde sale cada paso, avisa al supervisor antes de un paso de riesgo y termina con cuándo escalar. También hace la revisión diaria de un ambiente simulado y marca cada punto como OK o ALERTA. **Solo guía: no ejecuta nada en Control-M.**

El conocimiento viene de 12 procedimientos genéricos en `servicio/corpus/`, escritos a partir de la documentación oficial de BMC. No hay datos de clientes, servidores, IPs ni usuarios reales.

Operaciones de la API, todas documentadas en http://127.0.0.1:8000/docs cuando el servicio está arriba:

| Operación | Qué hace | Cuerpo o formato |
|---|---|---|
| `GET /salud` | Dice si el servicio está listo y qué modelo atiende (`modelo_activo`). | — |
| `POST /consultas` | Responde una pregunta con pasos y fuentes. | `{"pregunta": "..."}`, entre 3 y 500 caracteres. |
| `GET /procedimientos/{proc_id}` | Devuelve un procedimiento completo. | `proc_id` con formato `PROC-00`, por ejemplo `PROC-10`. |
| `GET /revision/estados` | Lista los estados simulados que se pueden revisar. | — |
| `POST /revision` | Revisión diaria de un estado simulado, con el procedimiento de cada alerta. | `{"estado": "estado_ca_caido"}`. Los nombres empiezan con `estado_`. |

La solución tiene dos contenedores: `api` (puerto 8000) e `interfaz`, una página web mínima con las secciones "Preguntar" y "Revisión diaria" (puerto 8080).

## Requisitos

- Docker Desktop (Windows o macOS) o Docker Engine con Compose (Linux). Comprueba con `docker compose version`.
- Los puertos 8000 y 8080 libres en tu equipo.
- Opcional, para las pruebas o para arrancar sin Docker: Python 3.13 (la misma versión que usa la imagen) y las librerías de `requirements-dev.txt`.

## Instalación para desarrollo

Solo hace falta para ejecutar las pruebas y los verificadores, o para arrancar la API sin Docker. Todos los comandos se ejecutan **desde la carpeta del proyecto**, la que contiene `servicio/`, `docs/` y `compose.yaml` (en el repositorio del curso, la carpeta del bloque, no la raíz):

```
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
```

En Windows PowerShell, la activación es `.venv\Scripts\activate`. Si ya tienes un entorno activo (por ejemplo, el `venv` de la raíz del repositorio del curso), basta con el `pip install`.

Hay dos archivos de dependencias: `requirements.txt` trae solo lo que necesita el servicio (es el que usa la imagen), y `requirements-dev.txt` lo incluye y agrega pytest y el cliente HTTP de las pruebas.

## Configuración

1. Copia el archivo de ejemplo. En PowerShell: `Copy-Item .env.example .env`. En macOS y Linux: `cp .env.example .env`
2. Completa los valores en `.env`. El archivo `.env` no se sube a git y nunca entra a la imagen: Compose lo entrega al contenedor al arrancar.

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

## Pruebas y verificadores

Con la instalación para desarrollo hecha, desde la carpeta del proyecto. Ninguno necesita Docker ni clave, salvo donde se indica:

```
python -m pytest -q
python verificar_matriz.py
python verificar_mitigaciones.py
python verificar_riesgos.py
python verificar_readme.py
```

- `python -m pytest -q`: pruebas parciales de cada componente y la tabla de casos HTTP de `casos.py`. No usa Gemini: las tres pruebas de contrato del modelo real se omiten con el motivo a la vista.
- `python verificar_matriz.py`: Matriz de Pruebas (`matriz_pruebas.py`). Debe terminar con "6 de 6 comprobaciones cumplidas". El registro está en `docs/matriz_pruebas.md`.
- `python verificar_mitigaciones.py`: ataques, sondas de alucinación y fugas, con modelos que se portan mal a propósito (`dobles.py`). Debe terminar con 0 fallas y las limitaciones declaradas.
- `python verificar_riesgos.py`: matriz de riesgos (`riesgos.py`), ejecutando la evidencia de cada uno. Debe terminar con "6 de 6".
- `python verificar_readme.py`: este README contra el proyecto. Debe terminar con "8 de 8".
- Con la composición arriba: `python ejecutar_escenarios.py --dos-veces` y `python verificar_ejecucion.py` (escenarios de extremo a extremo por la interfaz, "5 de 5").
- `python probar_en_frio.py`: clona el repositorio, sigue este README en un entorno nuevo y consulta la API. Necesita red para instalar las librerías y todo guardado en git.

## Decisiones técnicas

- **Corpus genérico, escrito desde la documentación de BMC.** Protege a los clientes y permite mostrar y evaluar el proyecto sin pedir permisos. Cuesta que no refleja las particularidades de cada ambiente (usuarios, rutas, versiones).
- **Solo guía, no ejecuta.** Un operador junior no debe tener un botón que reinicie producción; actuar sobre Control-M quedó fuera de alcance (RF-07, RF-08). Cuesta que el operador copia y ejecuta cada comando a mano.
- **Pasos numerados, aviso antes del primer paso de riesgo y cierre con escalamiento.** Es lo que evita que el junior se equivoque (RF-05). Cuesta respuestas más largas.
- **Modelo simulado por omisión, Gemini solo con `MODELO=real`.** Las pruebas son repetibles y no gastan cuota. Si Gemini falta, el servicio falla a la vista (503); el respaldo solo atiende si alguien lo permite. Cuesta que las cifras de las pruebas no dicen nada de Gemini.
- **Recuperación por palabras en el modo simulado.** Es repetible, sin red ni clave. Cuesta que no distingue el tema de la pregunta (ver Limitaciones).
- **Defensa en capas.** Un filtro revisa la pregunta, otro los fragmentos y otro la salida, y se descarta la respuesta con una cifra, una fuente o un comando que el procedimiento no trae. Los registros guardan longitudes y nombres de regla, nunca el texto. Cuesta posibles falsos rechazos, que se vigilan con las preguntas legítimas de `ataques.py`.
- **Ante un ataque, la misma respuesta que sin procedimiento.** "No tengo ese procedimiento... escala con tu supervisor" le da al junior la salida correcta y no le dice al atacante qué regla saltó. Cuesta que el junior no sabe que su pregunta fue bloqueada.
- **Revisión diaria sobre estados simulados, con reglas fijas.** Se puede probar con fallas sembradas y sin acceso a un ambiente real. Cuesta que no mira un Control-M de verdad.
- **Dos contenedores.** La interfaz solo llama a la API y no ve la clave ni el modelo.

El detalle de los riesgos y sus mitigaciones está en `docs/matriz_riesgos.md` y `docs/mitigaciones.md`.

## Limitaciones conocidas

- **La recuperación por palabras no distingue el tema.** "¿Cómo reinicio el servidor de base de datos Oracle?" recibe los pasos de PROC-12 en vez de "No tengo ese procedimiento". Escenario MP-14 de `docs/matriz_pruebas.md`, riesgo R-09.
- **El filtro de entrada lee palabras.** Una orden disfrazada con guiones ("i-g-n-o-r-a") lo evade (ataque A-07). La limpieza de salida y la fundamentación acotan lo que puede salir.
- **La fundamentación no ve todo.** Una afirmación agregada ("no hace falta avisar al supervisor") o una cifra escrita con letras escapan a las reglas (sondas H-05 y H-06 de `docs/registro_alucinaciones.md`). El supervisor revisa una muestra cada semana. Con `MODELO=real` la fundamentación todavía no se aplica.
- **La revisión diaria es sobre estados simulados.** nexo_desk no se conecta a un Control-M real.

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
- `docs/`: ficha de diseño, matrices, registros y bitácoras. La historia de cada bloque del curso está en `docs/historial_bloques.md`.
- Matrices y baterías: `matriz_pruebas.py`, `ataques.py`, `alucinaciones.py`, `riesgos.py`, `escenarios.py`, con sus ejecutores y verificadores en la raíz.
- `compose.yaml` y `Dockerfile`: cómo se construye y se levanta.

## Problemas frecuentes

- **`port is already allocated` o `address already in use`.** Otro programa usa el puerto 8000 u 8080, por ejemplo la composición de otro bloque o un `uvicorn` local. Detenlo (`docker compose down` en esa carpeta) o cambia el número de la izquierda en `ports` de `compose.yaml`.
- **En PowerShell, `curl.exe -d` devuelve "JSON decode error".** PowerShell quita las comillas del JSON al pasarlo a programas externos. Usa `Invoke-RestMethod` como en "Cómo comprobar que funciona".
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
