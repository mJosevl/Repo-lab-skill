# Bloque 36 · nexo_desk: validación de entradas y errores bajo control

Continúa el servicio del Bloque 35. Ahora nada entra mal: las entradas se validan con reglas, cada error devuelve el código HTTP correcto y todos los errores tienen la misma forma.

## Qué cambió respecto al Bloque 35

| Archivo | Cambio |
|---|---|
| `servicio/esquemas.py` | `Consulta` recorta espacios y exige entre 3 y 500 caracteres. Nuevos modelos `Procedimiento`, `ErrorRespuesta` y `CampoInvalido` |
| `servicio/errores.py` | **Nuevo.** Formato único `{codigo, mensaje, campos}` para 422, 404, 405, 503 y 500 |
| `servicio/logica.py` | `procedimiento(id)` devuelve `None` si no existe. Si Gemini falla, lanza `ModeloNoDisponible` sin el mensaje original |
| `servicio/main.py` | Nuevo `GET /procedimientos/{proc_id}` (formato `PROC-00`), errores documentados con `responses` |
| `verificar_servicio.py` | Agrega ERR-01 a ERR-08 |

El límite de 500 caracteres controla el costo: cada consulta termina en una llamada a Gemini.

## Endpoints

| Método | Ruta | Respuestas |
|---|---|---|
| GET | `/salud` | 200 |
| POST | `/consultas` | 200, 422, 503 |
| GET | `/procedimientos/{proc_id}` | 200, 404, 422 |

## Formato de error

```json
{"codigo": "entrada_invalida", "mensaje": "La peticion no cumple el formato esperado.",
 "campos": [{"campo": "pregunta", "problema": "String should have at least 3 characters"}]}
```

| Situación | Estado | `codigo` |
|---|---|---|
| Pregunta vacía, de solo espacios o de más de 500 caracteres | 422 | `entrada_invalida` |
| Cuerpo que no es JSON | 422 | `entrada_invalida` (campo `cuerpo`) |
| `GET /procedimientos/ABC` (formato incorrecto) | 422 | `entrada_invalida` |
| `GET /procedimientos/PROC-99` (formato correcto, no existe) | 404 | `no_encontrado` |
| `GET /consultas` | 405 | `metodo_no_permitido` |
| Gemini no responde (cuota, red) | 503 | `modelo_no_disponible` |
| Cualquier otro fallo | 500 | `error_interno` |

Privacidad: los errores 422 informan el campo y la regla, nunca el valor recibido. Los 500 y 503 responden un mensaje genérico; al log va solo el método, la ruta y el tipo de excepción. Ninguna excepción del código lleva secretos ni datos en su texto.

## Pruebas con casos válidos e inválidos (actividad del bloque)

| Archivo | Qué hace |
|---|---|
| `casos.py` | Tabla de 16 casos: 5 válidos (V-) y 11 inválidos (I-) que cubren 404, 405 y 422 |
| `tests/test_api.py` | Ejecuta la tabla desde dentro con pytest, siempre sin modelo (sin clave ni cuota) |
| `cliente_externo.py` | Ejecuta la tabla contra el servicio en marcha, por HTTP real |
| `registrar_pruebas.py` | Revisa la cobertura, ejecuta la tabla y escribe `docs/registro_pruebas.md` |

Los fragmentos de `contiene` sirven con Gemini y sin modelo (la fuente `PROC-10`, la lista vacía, el código de error), así que la misma tabla vale en los dos modos.

```powershell
python -m pytest -q
```

Terminal 1 (servicio sin gastar cuota):

```powershell
$env:NEXO_SIN_MODELO="1"; uvicorn servicio.main:app
```

Terminal 2:

```powershell
python cliente_externo.py
python registrar_pruebas.py
```

Resultado: 16 de 16 en pytest, en el cliente externo y en el registro.

## Uso (desde `modulo_3/bloque_36`, con el venv de la raíz activo)

```powershell
python verificar_servicio.py --sin-modelo
python verificar_servicio.py
uvicorn servicio.main:app --reload
```

Prueba de errores desde PowerShell:

```powershell
'{"pregunta": ""}' | Set-Content -Encoding ascii cuerpo.json
curl.exe -s -X POST http://127.0.0.1:8000/consultas -H "Content-Type: application/json" -d "@cuerpo.json"
curl.exe -s http://127.0.0.1:8000/procedimientos/PROC-99
curl.exe -i -s http://127.0.0.1:8000/consultas
```

Resultado sin modelo: 15 de 15 comprobaciones (DOC-1, DOC-2, CA-01, 02, 03, 07, 13 y ERR-01 a ERR-08).
