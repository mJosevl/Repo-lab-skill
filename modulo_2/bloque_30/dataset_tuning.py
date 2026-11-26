"""Bloque 29 · nexo_desk: dataset para personalizar el modelo con PEFT.

¿Por qué PEFT y no RAG?
    RAG (bloques 24-28) resuelve "al modelo le falta información".
    Aquí el modelo YA entiende el ticket; lo que falla es que responda
    SIEMPRE con el mismo formato. Eso es comportamiento, no información.

Tarea: ticket del operador (texto libre) -> JSON fijo con 3 campos:
    area                 factoria | administracion | soporte  (las rutas del Bloque 19)
    prioridad            alta | media | baja
    requiere_aprobacion  true si la acción tiene impacto (relanzar, reiniciar, borrar, Set to OK)

Todos los tickets son inventados: jobs, hosts y usuarios no son de ningún cliente.
"""
import json
import time
from collections import Counter

from google.genai import types

CLAVES = ("area", "prioridad", "requiere_aprobacion")
VALORES_VALIDOS = {
    "area": {"factoria", "administracion", "soporte"},
    "prioridad": {"alta", "media", "baja"},
    "requiere_aprobacion": {True, False},
}

# ---------- Paso 1: el dataset (12 ejemplos, 4 por área) ----------
ejemplos_raw: list[tuple[str, dict]] = [
    # factoria: crear o modificar definiciones de jobs
    ("Necesito crear un job nuevo que copie el archivo de ventas todos los días a las 06:00.",
     {"area": "factoria", "prioridad": "media", "requiere_aprobacion": False}),
    ("Cambiar el horario del job JOB_CIERRE_DIA de las 23:00 a las 22:30 desde mañana.",
     {"area": "factoria", "prioridad": "media", "requiere_aprobacion": True}),
    ("¿Se puede agregar una condición para que JOB_REPORTE espere a JOB_CARGA?",
     {"area": "factoria", "prioridad": "baja", "requiere_aprobacion": False}),
    ("Hay que dar de baja la carpeta FOLDER_PRUEBAS_2024, ya nadie la usa.",
     {"area": "factoria", "prioridad": "baja", "requiere_aprobacion": True}),

    # administracion: plataforma, agentes, usuarios, licencias, espacio
    ("El agente del host srv-demo-01 aparece Unavailable desde hace 20 minutos.",
     {"area": "administracion", "prioridad": "alta", "requiere_aprobacion": False}),
    ("Hay que reiniciar el agente de srv-demo-02 porque no levantó p_ctmat.",
     {"area": "administracion", "prioridad": "alta", "requiere_aprobacion": True}),
    ("Crear un usuario de solo lectura en el EM para el nuevo operador del turno noche.",
     {"area": "administracion", "prioridad": "baja", "requiere_aprobacion": False}),
    ("El filesystem del agente está al 95 %, ¿borro el sysout de la semana pasada?",
     {"area": "administracion", "prioridad": "alta", "requiere_aprobacion": True}),

    # soporte: incidentes de ejecución de jobs
    ("JOB_FACTURACION terminó en Not OK con código 1, ¿lo relanzo?",
     {"area": "soporte", "prioridad": "alta", "requiere_aprobacion": True}),
    ("JOB_RESPALDO lleva 3 horas en Executing y normalmente dura 20 minutos.",
     {"area": "soporte", "prioridad": "alta", "requiere_aprobacion": False}),
    ("¿Dónde veo el log de la última ejecución de JOB_INVENTARIO?",
     {"area": "soporte", "prioridad": "baja", "requiere_aprobacion": False}),
    ("El proceso de JOB_CARGA ya terminó en el servidor, hay que marcarlo Set to OK.",
     {"area": "soporte", "prioridad": "media", "requiere_aprobacion": True}),
]


def construir_examples(raw: list[tuple[str, dict]]) -> list[types.TuningExample]:
    """Cada ejemplo = entrada + salida EXACTA que el modelo debe aprender."""
    return [types.TuningExample(text_input=texto, output=json.dumps(salida, ensure_ascii=False))
            for texto, salida in raw]


# ---------- Paso 2: balance ----------
def chequear_balance(raw: list[tuple[str, dict]], clave: str) -> Counter:
    """Cuántos ejemplos hay por valor de una clave. Un desbalance sesga el modelo."""
    return Counter(salida[clave] for _, salida in raw)


# ---------- Paso 3: validación ----------
def validar_dataset(examples: list[types.TuningExample],
                    claves_esperadas: tuple[str, ...] = CLAVES) -> list[str]:
    """Devuelve TODOS los problemas encontrados (lista vacía = listo para entrenar)."""
    problemas = []
    vistos = set()
    for i, ej in enumerate(examples):
        if not ej.text_input or not ej.text_input.strip():
            problemas.append(f"ejemplo {i}: text_input vacio")
        if not ej.output or not ej.output.strip():
            problemas.append(f"ejemplo {i}: output vacio")
            continue
        if ej.text_input in vistos:
            problemas.append(f"ejemplo {i}: text_input duplicado")
        vistos.add(ej.text_input)
        try:
            salida = json.loads(ej.output)
        except json.JSONDecodeError:
            problemas.append(f"ejemplo {i}: output no es JSON valido")
            continue
        for clave in claves_esperadas:
            if clave not in salida:
                problemas.append(f'ejemplo {i}: output no tiene la clave "{clave}"')
            elif clave in VALORES_VALIDOS and salida[clave] not in VALORES_VALIDOS[clave]:
                # Extra de nexo_desk: un valor fuera de catálogo ("Soporte", "urgente")
                problemas.append(f'ejemplo {i}: valor invalido en "{clave}": {salida[clave]!r}')
    return problemas


# ---------- Paso 4: enviar y seguir el trabajo (solo si hay tuning habilitado) ----------
def armar_config() -> types.CreateTuningJobConfig:
    return types.CreateTuningJobConfig(
        tuning_mode=types.TuningMode.TUNING_MODE_PEFT_ADAPTER,
        adapter_size=types.AdapterSize.ADAPTER_SIZE_FOUR,  # chico: 12 ejemplos no dan para más
        epoch_count=5,
        tuned_model_display_name="nexo-desk-clasificador-tickets",
    )


def esperar_a_que_termine(client, nombre_trabajo: str,
                          intervalo_segundos: int = 30) -> types.TuningJob:
    """Consulta con tunings.get (NO tune otra vez: eso crearía otro trabajo)."""
    estados_finales = {
        types.JobState.JOB_STATE_SUCCEEDED,
        types.JobState.JOB_STATE_FAILED,
        types.JobState.JOB_STATE_CANCELLED,
        types.JobState.JOB_STATE_PARTIALLY_SUCCEEDED,
    }
    while True:
        trabajo = client.tunings.get(name=nombre_trabajo)
        print(f"estado actual: {trabajo.state}")
        if trabajo.state in estados_finales:
            return trabajo
        time.sleep(intervalo_segundos)


if __name__ == "__main__":
    import sys

    examples = construir_examples(ejemplos_raw)
    print(len(examples), "ejemplos construidos")
    print(examples[0], "\n")

    for clave in ("area", "prioridad", "requiere_aprobacion"):
        balance = chequear_balance(ejemplos_raw, clave)
        razon = max(balance.values()) / min(balance.values())
        print(f"Balance por {clave}: {dict(balance)}  (razón max/min {razon:.1f}x)")

    problemas = validar_dataset(examples)
    print(f"\n{len(examples)} ejemplos, {len(problemas)} problemas encontrados")
    for p in problemas:
        print(" -", p)

    # Prueba del validador: dataset roto a propósito
    rotos = examples + [
        types.TuningExample(text_input="", output='{"area": "soporte"}'),
        types.TuningExample(text_input=ejemplos_raw[0][0], output="no es json"),
        types.TuningExample(text_input="El job X falló",
                            output='{"area": "Soporte", "prioridad": "urgente", "requiere_aprobacion": true}'),
    ]
    problemas_rotos = validar_dataset(rotos)
    print(f"\nDataset roto: {len(rotos)} ejemplos, {len(problemas_rotos)} problemas encontrados")
    for p in problemas_rotos:
        print(" -", p)

    # Envío real: solo con  python dataset_tuning.py --enviar  (puede generar costo)
    if "--enviar" in sys.argv:
        if problemas:
            raise SystemExit("No se envía: el dataset tiene problemas.")
        from dotenv import load_dotenv
        from google import genai

        load_dotenv()
        client = genai.Client()
        try:
            trabajo = client.tunings.tune(
                base_model="models/gemini-2.0-flash",
                training_dataset=types.TuningDataset(examples=examples),
                config=armar_config(),
            )
            print("\nTrabajo creado:", trabajo.name)
            esperar_a_que_termine(client, trabajo.name)
        except Exception as error:
            print("\nNo se pudo crear el trabajo de tuning:", error)