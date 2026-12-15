# nexo_desk: asistente para el operador junior de Control-M
# Misma versión de Python que el entorno local (3.13).
FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Usuario sin privilegios. Se crea antes de copiar el código para que la
# carpeta servicio/ le pertenezca: el servicio escribe ahí el índice de
# Chroma, los logs, el registro de prompts y los informes de la revisión diaria.
RUN useradd --create-home --uid 10001 app

COPY --chown=app:app servicio/ servicio/

USER app

# Carpetas que se montan como volúmenes en compose.yaml: creadas por "app"
# para que el volumen nuevo herede ese dueño y el servicio pueda escribir.
RUN mkdir -p servicio/vectorstore servicio/logs servicio/informes

EXPOSE 8000

HEALTHCHECK --interval=5s --timeout=3s --retries=3 \
  CMD python -c "import urllib.request as u; \
u.urlopen('http://127.0.0.1:8000/salud')"

CMD ["uvicorn", "servicio.main:app", "--host", "0.0.0.0", "--port", "8000"]
