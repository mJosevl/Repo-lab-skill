# Verificación del README (Bloque 44)

## Punto de partida

`python verificar_readme.py` sobre el README que traía el proyecto del Bloque 43: **5 de 8**.

| Regla | Qué encontró |
|---|---|
| README-1 | Faltaban Instalación, Decisiones y Estructura. |
| README-2 | `GEMINI_MODEL` se lee en el código (con `os.getenv`) y no estaba en `.env.example`; `MODELO`, `PERMITIR_RESPALDO` y `ZONA_HORARIA` no estaban documentadas; `GEMINI_API_KEY` y `ENTORNO` no decían si eran secreto o configuración. |
| README-4 | Citaba `docs/registro_ejecucion.md`, que se quedó en el Bloque 41, y un informe de la revisión diaria que solo existe después de ejecutarla. |

Además, al reescribirlo aparecieron afirmaciones viejas que ninguna regla ve: decía que sin clave el servicio pasaba "a modo sin modelo" (desde el Bloque 41 lo decide `MODELO`), citaba la imagen `nexo-desk/api:0.3` (hoy 0.5) y "16 casos" (hoy son más).

Con el README del caso modelo (seis líneas): 1 de 8, solo pasa la regla de secretos.

## Correcciones

- `GEMINI_MODEL` agregada a `.env.example` y a `compose.yaml`. Antes, en Docker siempre se usaba el modelo por omisión aunque se definiera la variable.
- El verificador lee `os.environ.get` y `os.getenv`. El del curso solo miraba `environ.get` y no habría visto `GEMINI_MODEL`.
- README reescrito con las diez secciones del diario. Las notas de cada bloque pasaron a `docs/historial_bloques.md`.
- El verificador encontró dos errores en el README nuevo: rutas citadas sin carpeta en Estructura y un valor de configuración entre comillas invertidas que parecía una ruta.

## Resultado

- `python verificar_readme.py`: 8 de 8.
- `python contar_friccion.py --readme README.md`: 17 fricciones en 10 secciones, y el README tiene las 10.
- `python probar_en_frio.py` con el README nuevo **sin commit**: falla en FRIO-2 ("el README no trae comandos de instalacion"), porque el clon trae el README viejo.
- La misma prueba después del commit: 5 de 5 (clon, instalación, pruebas, arranque y consulta que cita PROC-10).

## Fallos provocados (sobre una copia)

| Cambio | Lo detecta |
|---|---|
| Variable nueva `REGION` leída en `servicio/config.py` | README-2: "REGION se lee en el codigo y no esta en .env.example" |
| Puerto de la interfaz cambiado a 9090 en `compose.yaml` | README-5: "el puerto 9090 de compose.yaml no esta; el README usa 8080" |
| `requirements-dev.txt` quitado de git (`git rm --cached`) | El verificador sigue en 8 de 8; solo la prueba en frío falla en FRIO-2 |
