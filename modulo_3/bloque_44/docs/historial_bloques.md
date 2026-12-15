# Historial por bloque

Notas de cada bloque del curso, tal como se escribieron al construirlo. El README de la raíz es la guía vigente; esto es el registro de cómo se llegó.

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

