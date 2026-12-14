<!-- AUTO:INICIO -->
Zona automática: se llena con `python registrar_ejecucion.py`.
<!-- AUTO:FIN -->

## Qué se observó

Las 17 respuestas llegaron igual por la interfaz y por la API directa, y dos corridas seguidas dieron lo mismo. Sin PERMITIR_RESPALDO, el mismo arranque dejó la API no sana y solo cumplió 2 de 17 (los dos errores 422, que se rechazan antes de llegar al modelo): la falta de la pieza se ve. La recuperación sigue siendo frágil: depende de palabras exactas, y "reiniciar el servidor de base de datos Oracle" todavía cita PROC-12 en vez de decir que no tiene el procedimiento.

## Qué no se probó

El modelo real (Gemini). Esta ejecución corrió con el componente de respaldo del modelo (ModeloRespaldo), porque la clave no se pasa al contenedor a propósito; las 17 respuestas salen del respaldo y no demuestran cómo responde Gemini ni cómo funciona la recuperación con Chroma y embeddings. Las tres pruebas de contrato del modelo real quedaron omitidas. Tampoco se probó con datos reales de clientes (el corpus es genérico), con varios usuarios a la vez ni con la cuota de Gemini agotada.

## Siguiente paso

Pasar la clave al contenedor sin escribirla en el compose ni en la imagen, correr las tres pruebas de contrato del modelo real con PROBAR_MODELO_REAL=1 y repetir los escenarios con MODELO=real y sin PERMITIR_RESPALDO, varias veces cada uno, para retirar el respaldo.
