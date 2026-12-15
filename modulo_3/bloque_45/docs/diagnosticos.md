# Diagnósticos de integración

## Fallo 1: 500 al consultar por los microservicios (reproducido a propósito)

- Sintoma: la API responde 500 `error_interno` a "Se cayeron los microservicios del Control-M/Server".
- Donde se rompio: `diagnostico.py` mostró `ok recuperar -> claves ['contenido', 'fuente']` y `FALLA filtrar -> KeyError: 'texto'`. El primero que falló fue `filtrar`, pero el que se desvió fue `recuperar`.
- Causa: renombre del campo "texto" a "contenido" en `recuperar`, sin actualizar el contrato.
- Arreglo: `recuperar` vuelve a devolver "texto" (se arregla al que se desvió del contrato).
- Que lo evita: `exigir()` en la frontera de `recuperar` y `generar` (`servicio/contratos.py`) y `tests/parciales/test_contratos.py`. Con la guardia activa, el log de la API dice en una línea: `error interno en POST /consultas: recuperar no cumple su contrato: 0.texto: Field required; 0.contenido: Extra inputs are not permitted`.

## Fallo 2: procedimiento("proc-10") devolvía PROC-10 en Windows (encontrado por las pruebas)

- Sintoma: en Windows, `test_no_corrige_identificadores_mal_escritos` falló: `procedimiento("proc-10")` devolvió el PROC-10 en vez de `None`. En Linux (dentro del contenedor) la misma prueba pasaba.
- Donde se rompio: `procedimiento` en `servicio/logica.py`, que buscaba el archivo con `glob(f"{proc_id}_*.md")`.
- Causa: el sistema de archivos de Windows no distingue mayúsculas, así que el patrón "proc-10_*" encontraba "PROC-10_...". La API no estaba expuesta porque `/procedimientos/{proc_id}` ya exige el patrón `^PROC-\d{2}$`, pero la función sola sí aceptaba el identificador mal escrito.
- Arreglo: `procedimiento` compara el nombre del archivo con `startswith`, que sí distingue mayúsculas en todos los sistemas.
- Que lo evita: `tests/parciales/test_procedimientos.py::test_no_corrige_identificadores_mal_escritos`, corriendo en Windows y en Linux.
