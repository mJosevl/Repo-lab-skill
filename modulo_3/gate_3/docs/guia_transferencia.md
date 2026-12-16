# Guía de la prueba de transferencia

Una persona que no conoce nexo_desk lo pone en marcha usando solo README.md y docs/api.md. Quien lo hizo la observa en silencio y anota cada vez que se detiene. Las observaciones se registran en transferencia.py, y python verificar_transferencia.py comprueba el registro.

## Antes de la sesión

Desde la carpeta del proyecto, con todo guardado en git:

```
git status --short
python generar_api_md.py --comprobar
python probar_en_frio.py
```

git status no debe mostrar nada, la referencia debe estar al día y la prueba en frío en 5 de 5. Así, si la persona se detiene, no es porque el proyecto esté roto.

La persona necesita un computador con Git y Python 3.13 (Docker es opcional) y unos 45 minutos. Debe ser alguien que no haya visto nexo_desk ni ayudado a escribir sus documentos: un compañero del curso o de trabajo. Le das el enlace del repositorio y le dices que el proyecto está en la carpeta modulo_3/bloque_45.

## Reglas, que se leen en voz alta antes de empezar

1. Usa solo README.md y docs/api.md. No busca en el código ni pregunta.
2. Quien observa no habla, no señala la pantalla ni adelanta lo que sigue.
3. Si pasan dos minutos sin avance, se anota el momento y se le dice que puede preguntar. Esa pregunta se cuenta.
4. Meta: llegar a la primera respuesta del servicio en 30 minutos o menos y sin preguntas.
5. Se anota lo que pasa (qué hizo, qué obtuvo), no lo que el documento quiso decir.

## Tareas, en este orden, con el cronómetro desde que clona

| # | Tarea | Cómo sabe que terminó |
|---|---|---|
| 1 | Poner el servicio en marcha, con Docker o sin él | /salud responde "estado": "ok" |
| 2 | Preguntar qué hacer si se cayeron los microservicios | La respuesta trae pasos numerados y una fuente PROC-10 |
| 3 | Ver un procedimiento a su elección y leer su texto | Obtiene un 200 con su título y su archivo, y abre ese archivo |
| 4 | Hacer la revisión diaria de un ambiente con una falla | Ve qué punto quedó en ALERTA y qué hacer |
| 5 | Provocar un error y hacer dos preguntas propias | Sabe si lo que recibió es un error suyo, algo esperado o una limitación |

## Cuaderno de observación

Por cada vez que la persona se detiene, duda o abre algo que el documento no mencionó, una línea:

| Minuto | Tarea | Qué hizo | Qué obtuvo | ¿Preguntó? |
|---|---|---|---|---|
| | | | | |

## Después de la sesión

1. Clasifica cada observación con la primera pregunta que responda que sí:
   - ¿Falta algo en el documento o dice algo equivocado? → documentacion
   - ¿Depende del equipo de la persona y era previsible? → entorno
   - ¿Esperaba algo que el proyecto nunca prometió? → expectativa
   - ¿El producto no hace lo que una persona razonable esperaría? → producto
2. Escribe la pasada y las observaciones en transferencia.py, con el formato de su docstring. Las de producto llevan "ref" con una limitación nueva en docs/limitaciones.md, y su riesgo en riesgos.py debe listar la observación en "limites".
3. Corrige lo que es del documento. docs/api.md no se edita a mano: los cambios van en ejemplos_api.py o generar_api_md.py, y se regenera.
4. Regenera y verifica:

```
python generar_api_md.py
python registrar_transferencia.py --escribir
python verificar_transferencia.py
python verificar_decisiones.py
```

5. Si la meta no se cumplió, una segunda pasada con los documentos corregidos, de preferencia con otra persona. La meta manda, no el número de pasadas.
