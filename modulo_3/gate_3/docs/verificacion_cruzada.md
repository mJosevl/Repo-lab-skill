# Verificación cruzada del despliegue
Revisor: agentes de IA sin contexto del proyecto (las 4 pasadas de la prueba de transferencia del bloque 45); no es una persona
Repositorio revisado: Repo-lab-skill, carpeta modulo_3/bloque_45 (rama main), clonado limpio en cada pasada
Fecha: 2026-12-15
Se siguió únicamente: README.md (y docs/api.md, que el README enlaza)

Los revisores no tenían Docker: siguieron la vía sin Docker del README. Lo que vive en los contenedores lo comprueba `verificar_gate3.py --con-docker` (fuentes stack, ejecucion y registro). El detalle de cada pasada está en `transferencia.py` y en `docs/prueba_transferencia.md`.

## Resultado por criterio
- VC-1 (clon limpio): PASA - las 4 pasadas partieron de un git clone nuevo y crearon su entorno con python -m venv y pip install -r requirements-dev.txt, sin errores.
- VC-2 (configuración documentada): PASA - la pasada 4 arrancó sin preguntas; las dudas sobre .env de las pasadas 1 y 2 (T-02, T-09) quedaron corregidas en el README.
- VC-3 (arranque con un comando): PASA - python -m uvicorn servicio.main:app --port 8000 mostró "Application startup complete" en las 4 pasadas.
- VC-4 (servicios sanos y alcanzables): FALLA - /salud respondió "estado":"ok" en la API, pero sin Docker no se levantó la interfaz del puerto 8080, así que no se comprobaron los dos servicios.
- VC-5 (comportamiento verificable): PASA - microservicios con pasos y fuente PROC-10, revisión diaria con la ALERTA y su procedimiento, y un 422 con la forma común de error.
- VC-6 (sin secretos y apagado limpio): PASA - ninguna pasada necesitó una clave; el servicio se detuvo y /salud dejó de responder (T-17 documentó cómo detenerlo en segundo plano).

## Hallazgos
- Hallazgo 1 (VC-4): sin Docker solo se comprueba la API; la interfaz y la composición quedan sin revisar por esta vía.
  Decisión: aplazado - lo cubre la fuente stack de verificar_gate3.py --con-docker, que levanta la composición, exige los dos servicios sanos y la apaga.
