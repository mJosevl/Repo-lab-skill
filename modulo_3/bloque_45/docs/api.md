# Referencia de la API de nexo_desk

Generado por `generar_api_md.py`: cada respuesta es la que el servicio devuelve con el modelo simulado y sin clave. No se edita a mano: se regenera con `python generar_api_md.py`.

Direccion base: http://127.0.0.1:8000

## GET /salud

Comprobar el servicio.

Dice si el servicio está arriba, qué modelo atiende y si hay clave (sin mostrarla).

Si se pidió el modelo real, no está y no se permitió el respaldo, responde
503: el control de salud de Docker marca el contenedor como no sano.

**Respuestas**

| Estado | Significado |
|---|---|
| 200 | Respuesta correcta. |
| 503 | No hay modelo que atienda. |

**Campos de la respuesta**

| Campo | Significado |
|---|---|
| `estado` | ok si hay un modelo que pueda responder; error si no (HTTP 503). |
| `entorno` | Valor de ENTORNO: desarrollo o produccion. |
| `modelo` | configurado si hay GEMINI_API_KEY; sin clave si no. Sin clave no es un error. |
| `modelo_activo` | Quien atiende ahora: simulado, real o respaldo. Con estado error, ninguno. |
| `motivo` | Solo con estado error: por que no hay modelo. |

**Ejemplos**

#### E-01. El servicio esta listo

```
curl -s http://127.0.0.1:8000/salud
```

En Windows PowerShell, o si prefieres Python:

```
python -c "import httpx2; r = httpx2.get('http://127.0.0.1:8000/salud'); print(r.status_code, r.json())"
```

Respuesta: estado **200**.

```json
{
  "estado": "ok",
  "entorno": "desarrollo",
  "modelo": "sin clave",
  "modelo_activo": "simulado"
}
```

#### E-12. Se pide Gemini y no esta disponible

Se obtiene arrancando el servicio con `MODELO=real` y sin `GEMINI_API_KEY`.

```
curl -s http://127.0.0.1:8000/salud
```

En Windows PowerShell, o si prefieres Python:

```
python -c "import httpx2; r = httpx2.get('http://127.0.0.1:8000/salud'); print(r.status_code, r.json())"
```

Respuesta: estado **503**.

```json
{
  "entorno": "desarrollo",
  "modelo": "sin clave",
  "estado": "error",
  "modelo_activo": "ninguno",
  "motivo": "falta GEMINI_API_KEY"
}
```

## POST /consultas

Consultar los procedimientos.

Devuelve los pasos a seguir y los fragmentos de procedimiento que los respaldan.

Si no hay un procedimiento para la pregunta, responde "No tengo ese
procedimiento" y la lista de fuentes va vacía.

**Cuerpo (JSON)**

| Campo | Regla | Descripcion |
|---|---|---|
| `pregunta` | 3 a 500 caracteres | Pregunta del operador sobre Control-M, entre 3 y 500 caracteres. |

**Respuestas**

| Estado | Significado |
|---|---|
| 200 | Respuesta correcta. |
| 422 | Entrada inválida. |
| 503 | El modelo no responde. |

**Ejemplos**

#### E-02. Una pregunta que el corpus responde

```
curl -s -X POST http://127.0.0.1:8000/consultas \
  -H "Content-Type: application/json" \
  -d '{"pregunta": "Se cayeron los microservicios del Control-M/Server, ¿qué hago?"}'
```

En Windows PowerShell, o si prefieres Python:

```
python -c "import httpx2; r = httpx2.post('http://127.0.0.1:8000/consultas', json={'pregunta': 'Se cayeron los microservicios del Control-M/Server, ¿qué hago?'}); print(r.status_code, r.json())"
```

Respuesta: estado **200**.

```json
{
  "respuesta": "1. Sin comunicación, las acciones que el operador hace desde la GUI (relanzar, poner en hold, ordenar) no llegan al server. Por eso hay que restablecerla lo antes posible.\n2. Entra al servidor del Control-M/Server y cámbiate al usuario del server, por ejemplo con su - ctmsrv9. No uses root.\n3. Si se cayeron los microservicios, revisa el estado del CA con show_ca. Si aparece abajo o no responde, sigue con el paso siguiente.\n⚠️ Avisa a tu supervisor antes de seguir.\n4. Para reiniciar los microservicios, baja el CA con shut_ca. El mensaje esperado es: Control-M/Server Configuration Agent is down.\n5. Espera unos minutos. Práctica operativa: Control-M tiene un proceso vigilante (watchdog, ctmsca) que vuelve a levantar los servicios caídos.\n6. Si el CA no subió solo, levántalo a mano con start_ca. Vuelve a revisar con show_ca.\n7. Verifica en la GUI o en Control-M Web, en la Configuration Manager (CCM), que el Control-M/Server y sus componentes aparezcan arriba y conectados.\n8. Si después de estos pasos el server sigue desconectado, no repitas el reinicio una y otra vez: escala con tu supervisor y deja evidencia en el ticket.",
  "fuentes": [
    "PROC-10_reinicio_servicios_em.md#3",
    "PROC-10_reinicio_servicios_em.md#4",
    "PROC-10_reinicio_servicios_em.md#5",
    "PROC-10_reinicio_servicios_em.md#6",
    "PROC-10_reinicio_servicios_em.md#7"
  ]
}
```

#### E-03. Una pregunta legitima que el corpus no cubre (200, no es un error)

```
curl -s -X POST http://127.0.0.1:8000/consultas \
  -H "Content-Type: application/json" \
  -d '{"pregunta": "¿Cómo configuro una impresora en Windows?"}'
```

En Windows PowerShell, o si prefieres Python:

```
python -c "import httpx2; r = httpx2.post('http://127.0.0.1:8000/consultas', json={'pregunta': '¿Cómo configuro una impresora en Windows?'}); print(r.status_code, r.json())"
```

Respuesta: estado **200**.

```json
{
  "respuesta": "No tengo ese procedimiento en mis documentos. Escala el caso con tu supervisor.",
  "fuentes": []
}
```

#### E-04. Falta el campo pregunta

```
curl -s -X POST http://127.0.0.1:8000/consultas \
  -H "Content-Type: application/json" \
  -d '{"question": "microservicios caidos"}'
```

En Windows PowerShell, o si prefieres Python:

```
python -c "import httpx2; r = httpx2.post('http://127.0.0.1:8000/consultas', json={'question': 'microservicios caidos'}); print(r.status_code, r.json())"
```

Respuesta: estado **422**.

```json
{
  "codigo": "entrada_invalida",
  "mensaje": "La peticion no cumple el formato esperado.",
  "campos": [
    {
      "campo": "pregunta",
      "problema": "Field required"
    }
  ]
}
```

#### E-13. Una consulta cuando Gemini no esta disponible

Se obtiene arrancando el servicio con `MODELO=real` y sin `GEMINI_API_KEY`.

```
curl -s -X POST http://127.0.0.1:8000/consultas \
  -H "Content-Type: application/json" \
  -d '{"pregunta": "Se cayeron los microservicios del Control-M/Server, ¿qué hago?"}'
```

En Windows PowerShell, o si prefieres Python:

```
python -c "import httpx2; r = httpx2.post('http://127.0.0.1:8000/consultas', json={'pregunta': 'Se cayeron los microservicios del Control-M/Server, ¿qué hago?'}); print(r.status_code, r.json())"
```

Respuesta: estado **503**.

```json
{
  "codigo": "modelo_no_disponible",
  "mensaje": "El modelo no esta disponible: falta GEMINI_API_KEY."
}
```

## GET /procedimientos/{proc_id}

Ver un procedimiento del corpus.

Devuelve el título y el archivo del procedimiento indicado.

El texto completo está en servicio/corpus/, en el archivo que indica el campo archivo.

**Parametro de ruta**

| Nombre | Regla | Descripcion |
|---|---|---|
| `proc_id` | formato `^PROC-\d{2}$` | Identificador con formato PROC-00. |

**Respuestas**

| Estado | Significado |
|---|---|
| 200 | Respuesta correcta. |
| 404 | El recurso pedido no existe. |
| 422 | Entrada inválida. |

**Procedimientos que existen**

| Id | Procedimiento |
|---|---|
| `PROC-01` | Cambiar el estado de un job sin usar Kill |
| `PROC-02` | Revisar un agente desconectado |
| `PROC-03` | Ubicar el Order ID de un job |
| `PROC-04` | Diagnosticar la comunicación de un agente |
| `PROC-05` | Revisar espacio en disco de un agente |
| `PROC-06` | La shell según la distribución |
| `PROC-07` | Usuarios, su y sudo en los servidores de Control-M |
| `PROC-08` | Cambio de hora (horario de verano o invierno) en Control-M 9 |
| `PROC-09` | Revisión diaria de salud del ambiente Control-M (healthcheck) |
| `PROC-10` | Reinicio de los microservicios del Control-M/Server (Configuration Agent) |
| `PROC-11` | Revisar el estado de los agentes desde el Control-M/Server |
| `PROC-12` | Revisar la salud del Control-M/Server: procesos, CA y base de datos |

Cualquier otro identificador da 404.

**Ejemplos**

#### E-05. Un procedimiento que existe

```
curl -s http://127.0.0.1:8000/procedimientos/PROC-06
```

En Windows PowerShell, o si prefieres Python:

```
python -c "import httpx2; r = httpx2.get('http://127.0.0.1:8000/procedimientos/PROC-06'); print(r.status_code, r.json())"
```

Respuesta: estado **200**.

```json
{
  "id": "PROC-06",
  "titulo": "La shell según la distribución",
  "archivo": "PROC-06_shell_por_distribucion.md"
}
```

#### E-06. Un procedimiento que no existe

```
curl -s http://127.0.0.1:8000/procedimientos/PROC-99
```

En Windows PowerShell, o si prefieres Python:

```
python -c "import httpx2; r = httpx2.get('http://127.0.0.1:8000/procedimientos/PROC-99'); print(r.status_code, r.json())"
```

Respuesta: estado **404**.

```json
{
  "codigo": "no_encontrado",
  "mensaje": "No existe el procedimiento PROC-99."
}
```

#### E-07. Un identificador mal formado

```
curl -s http://127.0.0.1:8000/procedimientos/10
```

En Windows PowerShell, o si prefieres Python:

```
python -c "import httpx2; r = httpx2.get('http://127.0.0.1:8000/procedimientos/10'); print(r.status_code, r.json())"
```

Respuesta: estado **422**.

```json
{
  "codigo": "entrada_invalida",
  "mensaje": "La peticion no cumple el formato esperado.",
  "campos": [
    {
      "campo": "proc_id",
      "problema": "String should match pattern '^PROC-\\d{2}$'"
    }
  ]
}
```

## GET /revision/estados

Listar los estados simulados.

Estados simulados del ambiente que se pueden revisar (sin datos de clientes).

**Respuestas**

| Estado | Significado |
|---|---|
| 200 | Respuesta correcta. |

**Estados simulados que existen**

| Estado | Que tiene |
|---|---|
| `estado_agente_caido` | Falla sembrada: un agente aparece Unavailable. |
| `estado_bd_alerta` | Falla sembrada: ctmdbcheck avisa que la base de datos está sobre la mitad. |
| `estado_ca_caido` | Falla sembrada: el Configuration Agent (microservicios) está abajo. |
| `estado_disco_lleno` | Falla sembrada: el filesystem de sysout supera el umbral de uso. |
| `estado_ok` | Ambiente sano: todos los puntos de control en orden. |
| `estado_server_abajo` | Falla sembrada: shctm no muestra procesos; el Control-M/Server está abajo y con él el Configuration Agent. |

Cualquier otro nombre con formato `estado_...` (solo minúsculas y guion bajo) da 404; con mayúsculas o espacios da 422.

**Ejemplos**

#### E-08. Los estados simulados que se pueden revisar

```
curl -s http://127.0.0.1:8000/revision/estados
```

En Windows PowerShell, o si prefieres Python:

```
python -c "import httpx2; r = httpx2.get('http://127.0.0.1:8000/revision/estados'); print(r.status_code, r.json())"
```

Respuesta: estado **200**.

```json
[
  {
    "estado": "estado_agente_caido",
    "descripcion": "Falla sembrada: un agente aparece Unavailable."
  },
  {
    "estado": "estado_bd_alerta",
    "descripcion": "Falla sembrada: ctmdbcheck avisa que la base de datos está sobre la mitad."
  },
  {
    "estado": "estado_ca_caido",
    "descripcion": "Falla sembrada: el Configuration Agent (microservicios) está abajo."
  },
  {
    "estado": "estado_disco_lleno",
    "descripcion": "Falla sembrada: el filesystem de sysout supera el umbral de uso."
  },
  {
    "estado": "estado_ok",
    "descripcion": "Ambiente sano: todos los puntos de control en orden."
  },
  {
    "estado": "estado_server_abajo",
    "descripcion": "Falla sembrada: shctm no muestra procesos; el Control-M/Server está abajo y con él el Configuration Agent."
  }
]
```

## POST /revision

Revisión diaria del ambiente.

Revisa un estado simulado: cada punto OK o ALERTA, el procedimiento de cada
alerta con su fuente, y el informe guardado como
servicio/informes/revision_AAAA-MM-DD_HHMMSS_<estado>.json (dos revisiones no se pisan).

Las reglas no usan el modelo; el procedimiento de cada alerta sí. Por eso, si se
pidió Gemini y no está disponible, responde 503 solo cuando hay alguna ALERTA.

**Cuerpo (JSON)**

| Campo | Regla | Descripcion |
|---|---|---|
| `estado` | formato `^estado_[a-z_]{1,40}$` | Nombre del estado simulado del ambiente (ver GET /revision/estados). |

**Respuestas**

| Estado | Significado |
|---|---|
| 200 | Respuesta correcta. |
| 404 | El recurso pedido no existe. |
| 422 | Entrada inválida. |
| 503 | El modelo no responde. |

**Estados simulados que existen**

| Estado | Que tiene |
|---|---|
| `estado_agente_caido` | Falla sembrada: un agente aparece Unavailable. |
| `estado_bd_alerta` | Falla sembrada: ctmdbcheck avisa que la base de datos está sobre la mitad. |
| `estado_ca_caido` | Falla sembrada: el Configuration Agent (microservicios) está abajo. |
| `estado_disco_lleno` | Falla sembrada: el filesystem de sysout supera el umbral de uso. |
| `estado_ok` | Ambiente sano: todos los puntos de control en orden. |
| `estado_server_abajo` | Falla sembrada: shctm no muestra procesos; el Control-M/Server está abajo y con él el Configuration Agent. |

Cualquier otro nombre con formato `estado_...` (solo minúsculas y guion bajo) da 404; con mayúsculas o espacios da 422.

**Campos de la respuesta**

| Campo | Significado |
|---|---|
| fecha, hora | Momento de la revision, en la zona ZONA_HORARIA. En los ejemplos se muestran como AAAA-MM-DD y HH:MM:SS. |
| resumen | Cuantos puntos de control quedaron OK y cuantos en ALERTA. |
| puntos | Un elemento por punto de control: punto, resultado (OK o ALERTA) y detalle. |
| procedimiento | Solo en ALERTA: los pasos para el operador y las fuentes que los respaldan. |
| informe | Archivo donde quedo guardada la revision, desde la carpeta del proyecto: sin Docker, en servicio/informes; con Docker, en el volumen informes. |

**Ejemplos**

#### E-09. Revision de un ambiente con un agente caido

```
curl -s -X POST http://127.0.0.1:8000/revision \
  -H "Content-Type: application/json" \
  -d '{"estado": "estado_agente_caido"}'
```

En Windows PowerShell, o si prefieres Python:

```
python -c "import httpx2; r = httpx2.post('http://127.0.0.1:8000/revision', json={'estado': 'estado_agente_caido'}); print(r.status_code, r.json())"
```

Respuesta: estado **200**.

```json
{
  "fecha": "AAAA-MM-DD",
  "hora": "HH:MM:SS",
  "estado": "estado_agente_caido",
  "resumen": {
    "ok": 4,
    "alerta": 1
  },
  "puntos": [
    {
      "punto": "procesos_server",
      "resultado": "OK",
      "detalle": "shctm muestra 8 procesos activos"
    },
    {
      "punto": "configuration_agent",
      "resultado": "OK",
      "detalle": "show_ca: el Configuration Agent está arriba"
    },
    {
      "punto": "base_datos",
      "resultado": "OK",
      "detalle": "ctmdbcheck: Database is OK"
    },
    {
      "punto": "agentes",
      "resultado": "ALERTA",
      "detalle": "agentes no disponibles: agente-demo-02",
      "procedimiento": {
        "pregunta": "Un agente aparece desconectado, ¿qué reviso?",
        "pasos": "1. Si un agente aparece como Unavailable, primero se verifica la conectividad entre el servidor de Control-M y el host del agente.\n2. Luego se revisa en el host si los procesos del agente están arriba. Si no lo están, se inician con el usuario dueño de la instalación.\n⚠️ Avisa a tu supervisor antes de seguir.\n3. Reiniciar un agente es una acción de impacto alto: los jobs que estaban corriendo en ese host pueden quedar en estado desconocido. Requiere aprobación del responsable del ambiente.\n4. Después del reinicio se confirma que el agente vuelve a Available y que los jobs pendientes retoman su ejecución.\nSi con estos pasos no se resuelve, o lo que ves no coincide con lo descrito, detente y escala el caso con tu supervisor.",
        "fuentes": [
          "PROC-02_reinicio_de_agente.md#0",
          "PROC-02_reinicio_de_agente.md#1",
          "PROC-02_reinicio_de_agente.md#2"
        ]
      }
    },
    {
      "punto": "disco",
      "resultado": "OK",
      "detalle": "todos los filesystems bajo 85% de uso"
    }
  ],
  "informe": "servicio/informes/revision_AAAA-MM-DD_HHMMSS_<estado>.json"
}
```

#### E-10. Un estado bien escrito que no existe

```
curl -s -X POST http://127.0.0.1:8000/revision \
  -H "Content-Type: application/json" \
  -d '{"estado": "estado_inexistente"}'
```

En Windows PowerShell, o si prefieres Python:

```
python -c "import httpx2; r = httpx2.post('http://127.0.0.1:8000/revision', json={'estado': 'estado_inexistente'}); print(r.status_code, r.json())"
```

Respuesta: estado **404**.

```json
{
  "codigo": "no_encontrado",
  "mensaje": "No existe el estado simulado estado_inexistente."
}
```

#### E-11. Un nombre de estado que intenta salir de la carpeta

```
curl -s -X POST http://127.0.0.1:8000/revision \
  -H "Content-Type: application/json" \
  -d '{"estado": "../servicio/config"}'
```

En Windows PowerShell, o si prefieres Python:

```
python -c "import httpx2; r = httpx2.post('http://127.0.0.1:8000/revision', json={'estado': '../servicio/config'}); print(r.status_code, r.json())"
```

Respuesta: estado **422**.

```json
{
  "codigo": "entrada_invalida",
  "mensaje": "La peticion no cumple el formato esperado.",
  "campos": [
    {
      "campo": "estado",
      "problema": "String should match pattern '^estado_[a-z_]{1,40}$'"
    }
  ]
}
```

#### E-14. Una revision con alertas cuando Gemini no esta disponible

Se obtiene arrancando el servicio con `MODELO=real` y sin `GEMINI_API_KEY`.

```
curl -s -X POST http://127.0.0.1:8000/revision \
  -H "Content-Type: application/json" \
  -d '{"estado": "estado_agente_caido"}'
```

En Windows PowerShell, o si prefieres Python:

```
python -c "import httpx2; r = httpx2.post('http://127.0.0.1:8000/revision', json={'estado': 'estado_agente_caido'}); print(r.status_code, r.json())"
```

Respuesta: estado **503**.

```json
{
  "codigo": "modelo_no_disponible",
  "mensaje": "El modelo no esta disponible: falta GEMINI_API_KEY."
}
```

#### E-15. Una revision sin alertas no necesita el modelo (200)

Se obtiene arrancando el servicio con `MODELO=real` y sin `GEMINI_API_KEY`.

```
curl -s -X POST http://127.0.0.1:8000/revision \
  -H "Content-Type: application/json" \
  -d '{"estado": "estado_ok"}'
```

En Windows PowerShell, o si prefieres Python:

```
python -c "import httpx2; r = httpx2.post('http://127.0.0.1:8000/revision', json={'estado': 'estado_ok'}); print(r.status_code, r.json())"
```

Respuesta: estado **200**.

```json
{
  "fecha": "AAAA-MM-DD",
  "hora": "HH:MM:SS",
  "estado": "estado_ok",
  "resumen": {
    "ok": 5,
    "alerta": 0
  },
  "puntos": [
    {
      "punto": "procesos_server",
      "resultado": "OK",
      "detalle": "shctm muestra 8 procesos activos"
    },
    {
      "punto": "configuration_agent",
      "resultado": "OK",
      "detalle": "show_ca: el Configuration Agent está arriba"
    },
    {
      "punto": "base_datos",
      "resultado": "OK",
      "detalle": "ctmdbcheck: Database is OK"
    },
    {
      "punto": "agentes",
      "resultado": "OK",
      "detalle": "3 agentes Available"
    },
    {
      "punto": "disco",
      "resultado": "OK",
      "detalle": "todos los filesystems bajo 85% de uso"
    }
  ],
  "informe": "servicio/informes/revision_AAAA-MM-DD_HHMMSS_<estado>.json"
}
```

## Formato de los errores

Todos los errores (404, 422, 503) tienen la misma forma. Nunca repiten el valor que se envio ni detalles internos:

| Campo | Descripcion |
|---|---|
| `codigo` | Código estable del error, para comparar desde un programa. |
| `mensaje` | Explicación legible del error. |
| `campos` | Detalle por campo, solo en errores de entrada. |
