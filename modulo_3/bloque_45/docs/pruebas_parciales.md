# Plan de pruebas parciales

Cadena de nexo_desk en modo sin modelo: `recuperar -> filtrar -> construir_prompt -> generar -> empaquetar`, más la configuración y la consulta de procedimientos. Todas las pruebas corren sin red, sin clave y sin Docker.

| Componente | Entrada | Salida | Doble | Archivo | Defecto introducido | Detectado |
|---|---|---|---|---|---|---|
| recuperar | pregunta (texto) | lista de {fuente, texto} | ninguno: corpus local | tests/parciales/test_recuperar.py | clave "texto" renombrada a "contenido" | sí |
| filtrar | lista de fragmentos | lista de fragmentos sin inyección | fragmentos escritos a mano | tests/parciales/test_filtrar.py | deja pasar todos los fragmentos, también los inyectados | sí |
| construir_prompt | pregunta y fragmentos | texto del prompt | fragmentos escritos a mano | tests/parciales/test_prompt.py | el prompt pierde el contexto | sí |
| generar (modelo) | texto del prompt | texto con pasos numerados | modelo simulado con prompts escritos a mano | tests/parciales/test_modelo.py | no pone el aviso al supervisor antes del paso de riesgo | sí |
| empaquetar | texto y fragmentos | pareja (texto, fuentes sin repetir) | fragmentos escritos a mano | tests/parciales/test_empaquetar.py | repite las fuentes | sí |
| configuración | variables de entorno | entorno, clave, estado del modelo | monkeypatch con valores falsos | tests/parciales/test_config.py | pedir la clave sin ella ya no falla | sí |
| procedimientos | identificador PROC-00 | {id, titulo, archivo} o None | ninguno: corpus local | tests/parciales/test_procedimientos.py | clave "archivo" renombrada a "ruta" | sí |

## Cómo repetir cada defecto

Desde `modulo_3/bloque_39`. Cada comando rompe una copia temporal del proyecto, nunca el código real.

```powershell
python verificar_defectos.py servicio/cadena.py '{"fuente": id_, "texto": parrafo}' '{"fuente": id_, "contenido": parrafo}' tests/parciales/test_recuperar.py
python verificar_defectos.py servicio/cadena.py 'return [f for f in fragmentos if not es_sospechoso(f["texto"])]' 'return fragmentos' tests/parciales/test_filtrar.py
python verificar_defectos.py servicio/cadena.py 'f"Contexto:\n{contexto}\n"' 'f"Contexto:\n\n"' tests/parciales/test_prompt.py
python verificar_defectos.py servicio/cadena.py 'if AVISO not in salida and any(' 'if False and any(' tests/parciales/test_modelo.py
python verificar_defectos.py servicio/cadena.py 'if fragmento["fuente"] not in fuentes:' 'if True:' tests/parciales/test_empaquetar.py
python verificar_defectos.py servicio/config.py 'if not clave:' 'if False:' tests/parciales/test_config.py
python verificar_defectos.py servicio/logica.py 'return {"id": proc_id, "titulo": titulo, "archivo": archivo.name}' 'return {"id": proc_id, "titulo": titulo, "ruta": archivo.name}' tests/parciales/test_procedimientos.py
```

Además de estos, `tests/parciales/test_cadena.py` tiene las pruebas de par y de cadena (con un modelo espía) y `tests/parciales/test_contratos.py` las de las guardias de contrato.
