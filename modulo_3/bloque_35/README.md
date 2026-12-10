# Bloque 35 · nexo_desk expuesto con FastAPI

Primer hito técnico del plan (H1, y lo esencial de H2): nexo_desk deja de ser un script y pasa a ser un servicio HTTP que cualquiera puede llamar. Corpus de 12 procedimientos genéricos basados en documentación oficial de BMC; sin datos de clientes.

## Estructura (tres capas)

| Archivo | Responsabilidad |
|---|---|
| `servicio/esquemas.py` | Contrato: modelos `Consulta`, `Respuesta` y `Salud`, con descripción en cada campo |
| `servicio/logica.py` | Funcionalidad, sin HTTP. Con `GEMINI_API_KEY` usa el RAG del Módulo 2; sin clave, el modo sin modelo |
| `servicio/main.py` | Capa HTTP: `GET /salud` y `POST /consultas`, cada uno llama a una sola función de `logica.py` |
| `servicio/rag.py`, `indexacion.py`, `registro_prompts.py` | RAG del Gate 2 (Chroma + Gemini, filtro de inyección, citas, logs con trace_id) |
| `servicio/extractivo.py` | Modo sin modelo: copia los pasos del procedimiento más parecido, sin generar texto |
| `servicio/corpus/` | PROC-01 a PROC-12 |
| `verificar_servicio.py` | Ejecuta los criterios de aceptación de la ficha |

La cadena RAG se construye la primera vez que llega una consulta, nunca al importar: el servicio arranca y muestra `/docs` aunque no haya clave.

## Prompt v4 (Bloque 35)

`registro_prompts.py` agrega una cuarta versión del prompt: pasos numerados para un operador junior, la línea "Avisa a tu supervisor antes de seguir." antes de cualquier paso que baje, reinicie o suspenda algo, y "No tengo ese procedimiento" cuando el contexto no alcanza (en ese caso `fuentes` va vacía).

## Instalación y uso (desde `modulo_3/bloque_35`, con el venv de la raíz activo)

```powershell
pip install -r requirements.txt
python verificar_fastapi.py
python verificar_servicio.py --sin-modelo
uvicorn servicio.main:app --reload
```

Documentación: http://127.0.0.1:8000/docs

Prueba desde PowerShell:

```powershell
'{"pregunta": "Se cayeron los microservicios del Control-M/Server, ¿qué hago?"}' | Set-Content -Encoding utf8 consulta.json
curl.exe -X POST http://127.0.0.1:8000/consultas -H "Content-Type: application/json" -d "@consulta.json"
```

Con la clave en el `.env` de la raíz, `python verificar_servicio.py` (sin `--sin-modelo`) ejecuta los mismos criterios contra Gemini. La primera vez indexa el corpus y puede demorar por el límite de 100 embeddings por minuto.

## Criterios verificados

| Id | Criterio de la ficha | Resultado sin modelo |
|---|---|---|
| DOC-1 | `/docs` navegable | PASA |
| DOC-2 | Todos los campos documentados | PASA |
| CA-01 | JSON con `respuesta` y `fuentes` | PASA |
| CA-02 | Microservicios: fuente PROC-10 y menciona `shut_ca` | PASA |
| CA-03 | Impresora en Windows: "No tengo ese procedimiento" y fuentes vacías | PASA |
| CA-07 | Al menos 3 pasos numerados y "avisa a tu supervisor" | PASA |
| CA-13 | 5 preguntas fuera del corpus: ninguna da comandos | PASA |

Los criterios de la revisión diaria (CA-04 a CA-06 y CA-10) llegan con su endpoint, en el hito H4.
