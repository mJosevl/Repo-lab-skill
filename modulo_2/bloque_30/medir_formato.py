"""Bloque 30 · Evidencia para "problema_de_formato_o_tono".

El criterio del curso: True si en 20 respuestas reales, 3 o más (>= 15 %)
no cumplen el formato. Aquí se mide de verdad, en dos modos:

    libre        prompt con instrucciones de formato (lo que hacía el Bloque 19)
    estructurado salida estructurada de Gemini (JSON + esquema con valores fijos)

Si el modo estructurado ya cumple, el problema se resuelve SIN personalizar.
"""
import json
import os
import time
from datetime import date
from typing import Literal

from pydantic import BaseModel

from dataset_tuning import VALORES_VALIDOS, ejemplos_raw

ARCHIVO = "resultados_formato.json"

# 12 tickets del dataset + 8 nuevos = 20 (todos inventados)
TICKETS = [texto for texto, _ in ejemplos_raw] + [
    "urgente!! el JOB_PAGOS no partió y son las 9",
    "consulta: cuántos jobs hay en la carpeta FOLDER_FINANZAS?",
    "favor agregar al usuario de pruebas al grupo de operadores del EM",
    "JOB_EXPORT terminó OK pero el archivo de salida viene vacío",
    "necesito que JOB_LIMPIEZA corra también los sábados",
    "el agente de srv-demo-03 responde ag_ping pero el servidor no lo ve",
    "¿Kill a JOB_LENTO? lleva 5 horas y bloquea a otros",
    "duda: diferencia entre su y su - para entrar como ctmsrv9",
]

PROMPT = """Clasifica el ticket de un operador de Control-M.
Responde SOLO con un JSON con estas 3 claves:
- "area": "factoria", "administracion" o "soporte"
- "prioridad": "alta", "media" o "baja"
- "requiere_aprobacion": true o false

Ticket: {ticket}"""


class Clasificacion(BaseModel):
    area: Literal["factoria", "administracion", "soporte"]
    prioridad: Literal["alta", "media", "baja"]
    requiere_aprobacion: bool


def cumple_formato(texto: str) -> tuple[bool, str]:
    """¿La respuesta es EXACTAMENTE el JSON esperado? Devuelve (ok, motivo)."""
    try:
        salida = json.loads(texto)
    except (json.JSONDecodeError, TypeError):
        return False, "no es JSON"
    if not isinstance(salida, dict) or set(salida) != set(VALORES_VALIDOS):
        return False, "claves distintas"
    for clave, validos in VALORES_VALIDOS.items():
        if salida[clave] not in validos:
            return False, f"valor invalido en {clave}"
    return True, "ok"


def medir(client, modelo: str, modo: str, pausa: float = 4.0) -> dict:
    from google.genai import types

    config = None
    if modo == "estructurado":
        config = types.GenerateContentConfig(response_mime_type="application/json",
                                             response_schema=Clasificacion)
    fallas = []
    for ticket in TICKETS:
        for intento in range(5):
            try:
                r = client.models.generate_content(model=modelo, contents=PROMPT.format(ticket=ticket),
                                                   config=config)
                break
            except Exception as error:
                # 429 = cuota, 503 = modelo saturado: ambos son temporales, se reintenta
                temporal = any(c in str(error) for c in ("429", "503", "UNAVAILABLE"))
                if not temporal or intento == 4:
                    raise
                espera = 30 * (intento + 1)
                print(f"   error temporal, reintento en {espera} s...")
                time.sleep(espera)
        ok, motivo = cumple_formato(r.text)
        if not ok:
            fallas.append({"ticket": ticket, "motivo": motivo, "respuesta": (r.text or "")[:120]})
        time.sleep(pausa)
    return {"modo": modo, "total": len(TICKETS), "fallas": len(fallas),
            "porcentaje": round(100 * len(fallas) / len(TICKETS), 1), "detalle": fallas}


if __name__ == "__main__":
    from dotenv import load_dotenv
    from google import genai

    load_dotenv()
    if not os.getenv("GEMINI_API_KEY"):
        raise SystemExit('Falta GEMINI_API_KEY en tu ".env".')
    client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
    modelo = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

    # Si ya hay un modo medido (corrida anterior cortada), no se repite
    try:
        with open(ARCHIVO, encoding="utf-8") as f:
            resultados = json.load(f)
    except FileNotFoundError:
        resultados = {"fecha": date.today().isoformat(), "modelo": modelo, "modos": {}}

    for modo in ("libre", "estructurado"):
        if modo in resultados["modos"]:
            r = resultados["modos"][modo]
            print(f"Modo {modo}: ya medido ({r['fallas']}/{r['total']}), se reutiliza")
            continue
        print(f"Midiendo modo {modo} (20 llamadas, ~2 min)...")
        r = medir(client, modelo, modo)
        resultados["modos"][modo] = r
        print(f"  {r['fallas']}/{r['total']} no cumplen el formato ({r['porcentaje']} %)")
        for f in r["detalle"]:
            print(f"   - {f['motivo']}: {f['respuesta']!r}")
        with open(ARCHIVO, "w", encoding="utf-8") as f:   # se guarda después de cada modo
            json.dump(resultados, f, indent=2, ensure_ascii=False)

    print(f"\nGuardado en {ARCHIVO}")