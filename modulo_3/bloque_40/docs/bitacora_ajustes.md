# Bitácora de ajustes

Ejecución de extremo a extremo de nexo_desk con datos simulados (corpus genérico, modelo simulado, `NEXO_SIN_MODELO=1`). Línea de base: 59 pruebas en verde, 11 de 14 escenarios, 0.6 s por corrida, dos corridas iguales.

| Iteración | Qué falló | Palanca | Cambio | Antes | Después | Decisión |
|---|---|---|---|---|---|---|
| 1 | E-08: "¿Qué shell uso en AIX?" citaba PROC-09; "uso" empataba con la revisión diaria | configuración (palabras vacías) | agregar "uso", "usar" y "usa" a VACIAS | 11 de 14 | 12 de 14 | conservar |
| 2 | E-07: "Un agente aparece desconectado" citaba PROC-10 (microservicios) y mostraba shut_ca | configuración (palabras vacías) | agregar "aparece" y "aparecen" a VACIAS | 12 de 14 | 13 de 14 | conservar |
| 3 | E-04: la respuesta de espacio en disco no traía df -h, el comando principal | configuración (límite de fragmentos) | subir de 3 a 6 los fragmentos de un procedimiento sin pasos numerados | 13 de 14 | 13 de 14 | descartar |
| 4 | E-04: la respuesta de espacio en disco no traía df -h | componente (recuperar) | entregar el procedimiento completo y en orden cuando no tiene pasos numerados, en vez de los 3 párrafos con más puntaje | 13 de 14 | 14 de 14 | conservar |
| 5 | E-15 (control, agregado tras la iteración 4): "El agente quedó Unavailable" citaba PROC-11 y no traía "conectividad"; el párrafo del primer paso se descartaba junto con el aviso de contenido de ejemplo | componente (recuperar) | quitar solo los párrafos de aviso (contenido de ejemplo, fuentes oficiales) en vez del fragmento completo | 15 de 16 | 16 de 16 | conservar |
| 6 | E-17 (agregado tras revisar respuestas a mano): la respuesta de microservicios no traía el cierre "escala con tu supervisor" que pide RF-05 | corpus (redacción) | numerar el cierre de escalamiento como último paso en PROC-10 y PROC-11 | 16 de 17 | 17 de 17 | conservar |

## Notas

- La iteración 3 se descartó: subir el límite no sirve si el párrafo clave tiene puntaje 0. Por eso la iteración 4 cambió el criterio (procedimiento completo) y no el número.
- E-15 y E-16 dejaron de ser controles en cuanto E-15 se usó para ajustar. La próxima ronda necesita controles nuevos.
- La iteración 6 cambia el corpus: en modo real (Gemini) hay que reindexar para que Chroma vea el "Paso 7".
- Pendiente fuera de esta ronda: "¿Cómo reinicio el servidor de base de datos Oracle?" cita PROC-12 en vez de decir "no tengo". Agregar palabras no escala; requiere otra técnica de recuperación (por ejemplo, exigir que calce el tema principal de la pregunta).
