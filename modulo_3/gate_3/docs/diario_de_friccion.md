# Diario de fricción

Dos fuentes, las dos reales:

- **Caso modelo (filas 1 a 13).** nexo_desk clonado en una carpeta limpia (`nexo-ajeno`) con un README de seis líneas ("docker compose up" y "Abrir http://localhost:8000/docs"), seguido en un entorno virtual nuevo sin usar lo que ya sabía del proyecto. Ejecutado el 2026-12-15.
- **Uso real en Windows (filas 14 a 17).** Lo que pasó al ejecutar los bloques 38 a 43 en PowerShell con VS Code.

Cada fila es un momento en que me detuve o tuve que adivinar.

| Nº | Qué pasó | Qué faltaba | Sección |
|----|----------|-------------|---------|
| 1 | La carpeta tiene 38 entradas (verificar_*, escenarios, matrices, dobles, servicio) y ninguna guía de cuál importa. | Qué hay en cada carpeta y qué archivos son del servicio. | Estructura |
| 2 | El README solo decía "docker compose up". No supe si necesitaba Docker, qué versión de Python ni qué puertos libres. | Lo que hay que tener antes de empezar. | Requisitos |
| 3 | Instalé requirements.txt en un entorno nuevo y pytest dijo "No module named pytest". | Los pasos de instalación para desarrollo. | Instalación |
| 4 | Hay requirements.txt y requirements-dev.txt y nada dice cuál instalar. Con pytest a mano pasó, pero por suerte: httpx llegó como dependencia de otra librería. | Qué archivo instalar y para qué sirve cada uno. | Instalación |
| 5 | Sin Docker no supe cómo arrancar la API. Lo saqué de la última línea del Dockerfile (uvicorn servicio.main:app). | El comando para arrancar sin contenedor. | Cómo arrancar |
| 6 | /salud respondió "modelo": "sin clave" y "modelo_activo": "simulado". No supe si era un error. | Qué debe verse cuando todo va bien. | Cómo comprobar |
| 7 | El archivo .env.example estaba oculto, ninguna variable estaba explicada y el código lee GEMINI_MODEL, que ni siquiera está en .env.example. | Cada variable, si es secreto o configuración, y su valor por omisión. | Configuración |
| 8 | Mandé {"question": ...} a /consultas y dio 422 "pregunta: Field required". | Las operaciones y el cuerpo de cada una. | Descripción |
| 9 | GET /procedimientos/10 dio 422: el formato PROC-00 solo aparecía en el mensaje de error. | El formato del identificador de procedimiento. | Descripción |
| 10 | POST /revision con "ca_caido" dio 422: el formato estado_xxx y la lista de estados no estaban en ningún documento. | Qué estados simulados existen y cómo se nombran. | Descripción |
| 11 | "¿Cómo reinicio el servidor de base de datos Oracle?" respondió con pasos de PROC-12. No supe si era un error o algo conocido. | Lo que se sabe que no hace bien. | Limitaciones |
| 12 | Las respuestas eran líneas del corpus numeradas, sin Gemini, y un ataque respondía "No tengo ese procedimiento". Nada explicaba por qué. | Por qué el modelo simulado, la recuperación por palabras y esa respuesta ante ataques. | Decisiones |
| 13 | Con el puerto 8000 ocupado (otra API arriba), uvicorn dijo "address already in use" después de "startup complete". | Qué hacer cuando el puerto está ocupado. | Problemas frecuentes |
| 14 | En PowerShell, curl.exe con -d y comillas escapadas devolvió "JSON decode error" aunque el JSON era correcto. | Un ejemplo de petición que funcione en PowerShell. | Problemas frecuentes |
| 15 | Ejecuté registrar_ejecucion.py desde la raíz del repositorio y dijo "can't open file". Los comandos van desde la carpeta del bloque. | Desde qué carpeta se ejecuta cada comando. | Instalación |
| 16 | VS Code reescribió los imports a "from bloque_43.servicio..." al mover la carpeta, y todas las pruebas dieron ModuleNotFoundError. | Qué hacer si aparece ModuleNotFoundError con el nombre de la carpeta. | Problemas frecuentes |
| 17 | MODELO y PERMITIR_RESPALDO quedaron definidas en la terminal del bloque anterior y la API siguió en modo respaldo. | Cómo volver al modo normal y quitar las variables. | Configuración |
