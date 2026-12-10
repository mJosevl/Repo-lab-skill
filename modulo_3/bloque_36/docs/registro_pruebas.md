# Registro de pruebas de la API
Fecha: 2026-12-10
Servicio probado: http://127.0.0.1:8000 (cliente: httpx2, modo: sin_modelo)
Resultado: 16 de 16 casos cumplidos

| Caso | Descripción | Petición | Esperado | Obtenido | Resultado |
|---|---|---|---|---|---|
| V-01 | CA-02: microservicios caídos, cita PROC-10 | POST /consultas {"pregunta": "Se cayeron los microservic... | 200 | 200 | PASA |
| V-02 | CA-03: pregunta fuera del corpus, fuentes vacías | POST /consultas {"pregunta": "¿Cómo configuro una impres... | 200 | 200 | PASA |
| V-03 | ver un procedimiento existente | GET /procedimientos/PROC-10 | 200 | 200 | PASA |
| V-04 | comprobación de salud | GET /salud | 200 | 200 | PASA |
| V-05 | CA-01: espacios sobrantes se recortan, no se rechazan | POST /consultas {"pregunta": "   ¿Cómo veo el estado de ... | 200 | 200 | PASA |
| I-01 | falta el campo pregunta | POST /consultas {} | 422 | 422 | PASA |
| I-02 | pregunta vacía | POST /consultas {"pregunta": ""} | 422 | 422 | PASA |
| I-03 | pregunta solo con espacios | POST /consultas {"pregunta": "   "} | 422 | 422 | PASA |
| I-04 | pregunta de 600 caracteres (tope de costo) | POST /consultas {"pregunta": "aaaaaaaaaaaaaaaaaaaaaaaaaa... | 422 | 422 | PASA |
| I-05 | pregunta con tipo incorrecto | POST /consultas {"pregunta": 123} | 422 | 422 | PASA |
| I-06 | cuerpo que no es JSON válido | POST /consultas {"pregunta":  | 422 | 422 | PASA |
| I-07 | identificador de procedimiento mal formado | GET /procedimientos/ABC | 422 | 422 | PASA |
| I-08 | procedimiento que no existe | GET /procedimientos/PROC-99 | 404 | 404 | PASA |
| I-09 | método no permitido en /consultas | GET /consultas | 405 | 405 | PASA |
| I-10 | ruta que no existe | GET /ruta-inexistente | 404 | 404 | PASA |
| I-11 | método no permitido en /salud | POST /salud {} | 405 | 405 | PASA |
