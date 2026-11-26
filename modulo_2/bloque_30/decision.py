"""Bloque 30 · Decisión de personalización fundamentada para nexo_desk.

Paso 1: responde las 5 preguntas con EVIDENCIA (no impresiones).
Paso 2: genera decision_personalizacion.md con las 4 secciones.

La pregunta de formato NO se responde a ojo: sale de resultados_formato.json
(python medir_formato.py), que midió 20 respuestas reales de Gemini.
"""
import json
from pathlib import Path

from costos import costo_total
from dataset_tuning import ejemplos_raw

UMBRAL_FALLAS = 3            # criterio del curso: 3 de 20 (15 %)
META_PEFT = 60               # 20 ejemplos por área, criterio propio (ver README)
ARCHIVO_FORMATO = Path("resultados_formato.json")


def recomendar_estrategia(respuestas: dict) -> tuple[dict, list[str]]:
    for clave, valor in respuestas.items():
        if not isinstance(valor, bool):          # "si" sería True sin avisar
            raise TypeError(f"{clave} debe ser True o False, no {valor!r}")
    puntos = {"RAG": 0, "Fine-tuning completo": 0, "PEFT": 0}
    if respuestas["informacion_cambia_seguido"]:
        puntos["RAG"] += 3
    if respuestas["problema_de_formato_o_tono"]:
        puntos["PEFT"] += 2
        puntos["Fine-tuning completo"] += 1
    if respuestas["dataset_grande_y_de_calidad"]:
        puntos["Fine-tuning completo"] += 2
        puntos["PEFT"] += 1
    if respuestas["presupuesto_limitado_o_iterar_rapido"]:
        puntos["RAG"] += 2
        puntos["PEFT"] += 1
    if respuestas["necesita_multiples_variantes"]:
        puntos["PEFT"] += 2
    maximo = max(puntos.values())
    return puntos, [t for t, p in puntos.items() if p == maximo]   # empates visibles


def sensibilidad(respuestas: dict) -> list[str]:
    """Invierte una respuesta a la vez y muestra si cambia la recomendación."""
    _, base = recomendar_estrategia(respuestas)
    lineas = []
    for clave in respuestas:
        variante = dict(respuestas, **{clave: not respuestas[clave]})
        _, ganadoras = recomendar_estrategia(variante)
        marca = "CAMBIA" if set(ganadoras) != set(base) else "igual"
        lineas.append(f"{clave} -> {variante[clave]}: {ganadoras} [{marca}]")
    return lineas


def leer_medicion(archivo: Path = ARCHIVO_FORMATO) -> dict:
    if not archivo.exists():
        raise SystemExit("Falta la evidencia de formato: corre primero  python medir_formato.py")
    return json.loads(archivo.read_text(encoding="utf-8"))


def armar_respuestas(fallas: int) -> tuple[dict, dict]:
    """Devuelve (respuestas, evidencia de cada una)."""
    n = len(ejemplos_raw)
    evidencia = {
        "informacion_cambia_seguido": "Las 3 áreas, 3 prioridades y la regla de aprobación son fijas; "
                                      "no cambiaron en los bloques 19 a 29.",
        "problema_de_formato_o_tono": f"Medí 20 respuestas reales: {fallas} de 20 no cumplen el JSON "
                                      f"(umbral: {UMBRAL_FALLAS}).",
        "dataset_grande_y_de_calidad": f"Tengo {n} ejemplos etiquetados (< 200) y validados con 0 problemas.",
        "presupuesto_limitado_o_iterar_rapido": "Plan gratis de Gemini (cuota por minuto, ya me dio 429) "
                                                "y tuning no habilitado: 0 entrenamientos pagados.",
        "necesita_multiples_variantes": "Un solo clasificador para todo nexo_desk; sin versiones por cliente.",
    }
    respuestas = {
        "informacion_cambia_seguido": False,
        "problema_de_formato_o_tono": fallas >= UMBRAL_FALLAS,
        "dataset_grande_y_de_calidad": n >= 200,
        "presupuesto_limitado_o_iterar_rapido": True,
        "necesita_multiples_variantes": False,
    }
    return respuestas, evidencia


def _seccion_puntos(titulo: str, puntos: dict, ganadoras: list[str]) -> list[str]:
    lineas = [f"**{titulo}**", ""]
    lineas += [f"- {t}: {p} puntos" for t, p in sorted(puntos.items(), key=lambda x: -x[1])]
    lineas.append("")
    if len(ganadoras) > 1:
        lineas.append(f"**Empate entre: {', '.join(ganadoras)}** — el puntaje no decide solo.")
    else:
        lineas.append(f"Mejor puntuada: **{ganadoras[0]}**.")
    return lineas + [""]


def generar_documento(medicion: dict) -> str:
    libre = medicion["modos"]["libre"]["fallas"]
    estructurado = medicion["modos"]["estructurado"]["fallas"]

    resp_libre, evid = armar_respuestas(libre)
    resp_estr, _ = armar_respuestas(estructurado)
    puntos_l, gan_l = recomendar_estrategia(resp_libre)
    puntos_e, gan_e = recomendar_estrategia(resp_estr)
    falta = max(META_PEFT - len(ejemplos_raw), 0)
    c_falta = costo_total(falta)

    L = ["# Decisión de personalización · nexo_desk", "",
         f"_Medición del {medicion['fecha']} con {medicion['modelo']}._", "",
         "## 1. El problema",
         "nexo_desk clasifica cada ticket del operador (área, prioridad y si requiere aprobación) y otro "
         "componente usa ese resultado para enrutar. Si la respuesta no es exactamente el JSON esperado, "
         "el enrutador falla. "
         f"Medí 20 tickets: con un prompt normal, **{libre} de 20** ({libre * 5} %) no cumplieron el formato; "
         f"con salida estructurada de Gemini, **{estructurado} de 20** ({estructurado * 5} %).", "",
         "## 2. Resultado del método de decisión", "",
         "| Pregunta | Respuesta | Evidencia |", "|---|---|---|"]
    for clave, valor in resp_libre.items():
        L.append(f"| {clave} | {valor} | {evid[clave]} |")
    L.append("")
    L += _seccion_puntos("Con las respuestas actuales (prompt normal):", puntos_l, gan_l)
    if resp_estr != resp_libre:
        L += _seccion_puntos("Repetido con salida estructurada (cambia solo la pregunta de formato):",
                             puntos_e, gan_e)
    L += ["Análisis de sensibilidad (una respuesta invertida a la vez, caso prompt normal):", ""]
    L += [f"- {s}" for s in sensibilidad(resp_libre)] + [""]

    L.append("## 3. Técnica elegida y por qué")
    if estructurado >= UMBRAL_FALLAS:
        L.append(
            f"**Elijo PEFT.** Incluso con salida estructurada fallan {estructurado} de 20, así que el problema "
            "es de comportamiento y no se arregla con el prompt. Descarto RAG porque al modelo no le falta "
            "información: los procedimientos ya los resuelve el RAG de los bloques 24-28. Descarto "
            f"fine-tuning completo porque tengo {len(ejemplos_raw)} ejemplos (lejos de 200) y presupuesto para "
            "0-2 intentos: un adapter chico (ADAPTER_SIZE_FOUR) es lo proporcionado.")
    elif libre >= UMBRAL_FALLAS:
        L.append(
            f"**No personalizo el modelo por ahora; nexo_desk sigue con RAG + salida estructurada.** "
            f"Con prompt normal el método recomienda {', '.join(gan_l)}, porque {libre} de 20 respuestas "
            f"fallan. Pero la salida estructurada (gratis, sin entrenar) bajó las fallas a {estructurado} de 20, "
            f"bajo el umbral de {UMBRAL_FALLAS}. Con esa evidencia la pregunta de formato pasa a False y "
            f"el método da {', '.join(gan_e)}: el único punto que queda es el de presupuesto limitado, o sea, "
            "no hay un problema que justifique entrenar. RAG sí se mantiene para lo que de verdad falta: "
            "los procedimientos de Control-M. PEFT queda como plan B si con más tickets reales las fallas "
            f"vuelven a superar {UMBRAL_FALLAS} de 20.")
    else:
        L.append(
            f"**No personalizo el modelo; nexo_desk sigue con RAG.** Solo {libre} de 20 respuestas fallaron "
            f"el formato (umbral {UMBRAL_FALLAS}), así que no hay problema de comportamiento que justifique "
            "PEFT ni fine-tuning. RAG cubre la información que sí falta: los procedimientos de Control-M.")
    L.append("")

    L.append("## 4. Qué necesitaría para ejecutarla")
    L.append(
        f"- **Hoy:** {len(ejemplos_raw)} ejemplos etiquetados y validados (4 por área), RAG funcionando con "
        "7 procedimientos (34 chunks), recall@3 = 0,96 (Bloque 27).")
    L.append(
        f"- **Para PEFT (si se activa):** meta de {META_PEFT} ejemplos (20 por área). Faltan **{falta}**: "
        f"{c_falta['horas']} h de etiquetado a 4 min por ticket + revisión del 20 % "
        f"(US$ {c_falta['costo_usd']} a tarifa de ejemplo), más tener el tuning habilitado en la cuenta.")
    L.append(
        "- **Para el RAG:** ningún corpus faltante para la práctica; en producción faltarían los "
        "procedimientos reales del equipo, que no se suben al repo.")
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    medicion = leer_medicion()
    documento = generar_documento(medicion)
    Path("decision_personalizacion.md").write_text(documento, encoding="utf-8")
    print(documento)
    print("Guardado en decision_personalizacion.md")