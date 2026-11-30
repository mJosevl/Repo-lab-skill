"""Bloque 32 · Paso 3: matriz de riesgos de nexo_desk.

Cada riesgo sale de algo que pasó o se construyó en este programa.
Todo ALTO o CRITICO tiene un punto de supervisión humana concreto.
"""


def puntaje_riesgo(probabilidad: int, impacto: int) -> int:
    for v in (probabilidad, impacto):
        if not isinstance(v, int) or not 1 <= v <= 5:
            raise ValueError(f"probabilidad e impacto van de 1 a 5 (enteros), no {v!r}")
    return probabilidad * impacto


def categoria_riesgo(puntaje: int) -> str:
    if puntaje >= 15:
        return "CRITICO"
    if puntaje >= 9:
        return "ALTO"
    if puntaje >= 4:
        return "MEDIO"
    return "BAJO"


def esta_en_el_limite(probabilidad: int, impacto: int) -> bool:
    actual = categoria_riesgo(puntaje_riesgo(probabilidad, impacto))
    for p2, i2 in [(probabilidad + 1, impacto), (probabilidad - 1, impacto),
                   (probabilidad, impacto + 1), (probabilidad, impacto - 1)]:
        if 1 <= p2 <= 5 and 1 <= i2 <= 5 and categoria_riesgo(p2 * i2) != actual:
            return True
    return False


mis_riesgos = [
    {"riesgo": "Ticket o documento indexado con inyección que pide relanzar jobs sin aprobación",
     "probabilidad": 3,   # el corpus es nuestro, pero los tickets los escribe cualquiera
     "impacto": 5,        # jobs productivos relanzados sin control
     "mitigacion": "Filtro de patrones propios + contexto delimitado + roles separados (Bloque 31)",
     "supervision": "Si el filtro descarta un chunk, la respuesta se marca para revisión de un operador antes de usarla"},
    {"riesgo": "Datos reales de clientes (hosts, jobs, usuarios) en el repo, el prompt o los logs",
     "probabilidad": 3,   # trabajo con clientes reales todos los días
     "impacto": 5,        # incumplimiento de confidencialidad
     "mitigacion": "Corpus inventado, .env/vectorstore/notas en .gitignore, pregunta solo como huella en logs (Bloque 31)",
     "supervision": "Revisar git status antes de cada push; acceso a logs solo para el responsable del ambiente"},
    {"riesgo": "Procedimiento del corpus con un comando de Control-M incorrecto (escrito sin validar con BMC)",
     "probabilidad": 3,   # PROC-04 a 07 se escribieron sin revisar la documentación oficial
     "impacto": 4,        # un operador ejecuta un comando equivocado en producción
     "mitigacion": "Cada procedimiento marcado 'contenido de ejemplo'; respuestas siempre citadas [n] (Bloque 26)",
     "supervision": "Un especialista valida cada procedimiento antes de indexarlo en un ambiente real"},
    {"riesgo": "El agente ejecuta una acción de impacto (relanzar, Set to OK, reiniciar) por error",
     "probabilidad": 2,   # ya existe aprobación y límite de iteraciones
     "impacto": 5,
     "mitigacion": "Aprobación humana obligatoria en relanzar_job y max_iterations=5 (Bloque 23)",
     "supervision": "Operador confirma con 's' antes de cada acción de impacto (Bloque 23)"},
    {"riesgo": "Respuesta con el procedimiento equivocado por recuperar chunks irrelevantes",
     "probabilidad": 3,   # recall@3 0,96, pero el chunk #0 (título) se cuela
     "impacto": 3,
     "mitigacion": "Evaluación precision/recall con 24 casos (Bloque 27) y citas obligatorias (Bloque 26)",
     "supervision": "El operador revisa la cita [n] antes de ejecutar cualquier comando sugerido"},
    {"riesgo": "Error 429/503 de Gemini deja al operador sin respuesta en un incidente",
     "probabilidad": 4,   # pasó en los bloques 27, 28 y 30
     "impacto": 2,        # el operador sigue con el procedimiento manual
     "mitigacion": "Reintentos con backoff (Bloques 14 y 30) y cache de embeddings (Bloque 27)"},
    {"riesgo": "JSON de clasificación inválido rompe el enrutamiento de tickets",
     "probabilidad": 1,   # con salida estructurada: 0 de 20 fallas (Bloque 30)
     "impacto": 3,
     "mitigacion": "Salida estructurada con esquema (Bloque 30) + respuesta genérica de respaldo (Bloque 20)"},
    {"riesgo": "Cambio del prompt de sistema sin registro rompe las citas o la regla de aprobación",
     "probabilidad": 2,
     "impacto": 3,
     "mitigacion": "Registro de versiones con huella + aprobación antes de activar (Bloque 32)"},
]


def evaluar(riesgos: list[dict]) -> list[dict]:
    for r in riesgos:
        r["puntaje"] = puntaje_riesgo(r["probabilidad"], r["impacto"])
        r["categoria"] = categoria_riesgo(r["puntaje"])
        r["al_limite"] = esta_en_el_limite(r["probabilidad"], r["impacto"])
    return sorted(riesgos, key=lambda x: -x["puntaje"])


def sin_supervision(riesgos: list[dict]) -> list[str]:
    """ALTO o CRITICO sin punto de supervisión = matriz incompleta."""
    return [r["riesgo"] for r in riesgos
            if r["categoria"] in ("ALTO", "CRITICO") and not r.get("supervision")]


if __name__ == "__main__":
    ordenados = evaluar(mis_riesgos)
    for r in ordenados:
        marca = " [AL LIMITE]" if r["al_limite"] else ""
        print(f"{r['categoria']:8} ({r['puntaje']:2}) - {r['riesgo']}{marca}")
        print(f"{'':13}mitigación: {r['mitigacion']}")
        if r.get("supervision"):
            print(f"{'':13}supervisión: {r['supervision']}")

    print()
    for r in ordenados:
        if r["al_limite"]:
            print("revisar con otra persona:", r["riesgo"])
    faltan = sin_supervision(ordenados)
    print("\nALTO/CRITICO sin supervisión:", faltan or "ninguno")