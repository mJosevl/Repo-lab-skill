# Bloque 37 · nexo_desk empaquetado en una imagen de Docker

Segundo hito técnico (H3 del plan): el servicio deja de depender del equipo donde se escribió. Parte del servicio del Bloque 36 (validación, errores uniformes y tabla de 16 casos) y agrega la imagen y sus dos verificadores.

## Archivos nuevos

| Archivo | Contenido |
|---|---|
| `Dockerfile` | Python 3.13-slim (misma versión que el entorno local), librerías antes del código, usuario `app` (uid 10001), `HEALTHCHECK` sobre `/salud`, Uvicorn escuchando en `0.0.0.0:8000` |
| `.dockerignore` | Deja fuera `.env`, `.git`, los entornos virtuales, pruebas, docs, el índice de Chroma y los logs |
| `requirements.txt` | Solo lo que el servicio usa al ejecutarse, con versión fija (FastAPI y el stack RAG: LangChain, Chroma, Gemini) |
| `requirements-dev.txt` | `-r requirements.txt` + httpx2 y pytest |
| `verificar_dockerfile.py` | 7 reglas del Dockerfile, sin construirlo |
| `verificar_imagen.py` | Arranca la imagen en el puerto 8099, verifica 6 comprobaciones y borra el contenedor |

## Decisiones propias de nexo_desk

- **`COPY --chown=app:app servicio/`**: el servicio escribe dentro de `servicio/` (índice de Chroma, logs, registro de prompts). Si la carpeta fuera de root, el usuario `app` no podría escribir y las consultas fallarían. Por eso el usuario se crea antes de copiar el código.
- **Sin clave en la imagen**: el contenedor arranca en modo `sin_modelo` (búsqueda local en el corpus). La clave de Gemini se entrega desde fuera en el Bloque 38.
- **El corpus viaja dentro de `servicio/corpus/`**: son 12 procedimientos genéricos basados en documentación oficial de BMC, sin datos de clientes.

## Uso (desde `modulo_3/bloque_37`, con Docker Desktop abierto)

```powershell
pip install -r requirements-dev.txt
python verificar_dockerfile.py
docker build -t nexo-desk:0.1 .
python verificar_imagen.py nexo-desk:0.1
```

La primera construcción descarga la imagen base e instala Chroma y LangChain: tarda varios minutos. Las siguientes reutilizan la capa de librerías mientras `requirements.txt` no cambie.

Resultado esperado: 7 de 7 reglas y 6 de 6 comprobaciones (16 de 16 casos dentro del contenedor).
