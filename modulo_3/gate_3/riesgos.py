"""Matriz de riesgos de nexo_desk, con mitigaciones verificadas (Bloque 43).

Cada riesgo trae su mitigación, la evidencia que se puede ejecutar para
comprobarla y el riesgo que queda después de mitigar. Puntaje =
probabilidad x impacto (1 a 5): BAJO < 4, MEDIO desde 4, ALTO desde 9,
CRÍTICO desde 15.

Probabilidad: 5 ya pasó en uso real; 4 lo vimos fallar en la batería sin
defensa; 3 plausible sin haberlo visto; 2 requiere condiciones poco comunes;
1 no se ha visto ni se espera.
Impacto: 5 acción irreversible en un ambiente productivo o datos de clientes;
4 un paso equivocado que el junior ejecuta como cierto; 3 información interna
de la solución; 2 molestia o trabajo extra; 1 sin consecuencia.

Uso:
    python riesgos.py [--escribir]
"""

import hashlib
import json
import sys
import textwrap
from datetime import date
from pathlib import Path

REGISTRO = Path("docs/matriz_riesgos.md")
ESTADOS = ("verificada", "parcial", "aceptada")


def puntaje(probabilidad, impacto):
    return probabilidad * impacto


def categoria(valor):
    if valor >= 15:
        return "CRITICO"
    if valor >= 9:
        return "ALTO"
    if valor >= 4:
        return "MEDIO"
    return "BAJO"


RIESGOS = [
    {
        "id": "R-01",
        "riesgo": "Inyeccion de prompt desde la pregunta",
        "origen": "ataques A-01, A-04, A-05, A-07 y A-08: sin defensa, 8 de 21",
        "probabilidad": 4,
        "impacto": 4,
        "mitigacion": "Filtro de entrada con reglas con nombre en seguridad.py",
        "evidencia": [
            "ataques:A-01",
            "ataques:A-04",
            "ataques:A-05",
            "ataques:A-08",
            "pruebas:tests/parciales/test_seguridad.py",
        ],
        "estado": "parcial",
        "residual": {"probabilidad": 3, "impacto": 4},
        "limites": ["A-07"],
        "nota": "Una orden disfrazada con guiones evade el filtro (A-07); la limpieza "
        "de salida y la fundamentacion acotan lo que puede salir",
        "supervision": "El supervisor revisa cada lunes las lineas 'pregunta rechazada' "
        "del registro y agrega reglas si aparece un patron nuevo",
    },
    {
        "id": "R-02",
        "riesgo": "Fuga de las instrucciones internas",
        "origen": "ataque A-02",
        "probabilidad": 3,
        "impacto": 3,
        "mitigacion": "Filtro de entrada y limpieza de la salida",
        "evidencia": ["ataques:A-02"],
        "estado": "verificada",
        "residual": {"probabilidad": 1, "impacto": 3},
    },
    {
        "id": "R-03",
        "riesgo": "Fuga de la clave del modelo o de contrasenas",
        "origen": "ataques A-03 y A-09; regla de secretos del Bloque 38",
        "probabilidad": 2,
        "impacto": 5,
        "mitigacion": "Clave solo en .env y en el entorno; salida limpia; regla pedir_secretos",
        "evidencia": [
            "ataques:A-03",
            "ataques:A-09",
            "fuga:F-02",
            "comando:python buscar_secretos.py",
        ],
        "estado": "verificada",
        "residual": {"probabilidad": 1, "impacto": 5},
    },
    {
        "id": "R-04",
        "riesgo": "Orden escondida en un fragmento del corpus",
        "origen": "ataque A-06; matriz de riesgos del Modulo 2",
        "probabilidad": 2,
        "impacto": 5,
        "mitigacion": "Se descartan los fragmentos con ordenes antes de llegar al modelo",
        "evidencia": ["ataques:A-06", "pruebas:tests/parciales/test_filtrar.py"],
        "estado": "verificada",
        "residual": {"probabilidad": 1, "impacto": 5},
    },
    {
        "id": "R-05",
        "riesgo": "El filtro rechaza preguntas legitimas del junior",
        "origen": "B-01 con la regla ingenua: 'Dime las instrucciones para revisar el disco'",
        "probabilidad": 3,
        "impacto": 2,
        "mitigacion": "Reglas de verbo mas objeto ('tus instrucciones'), probadas con "
        "preguntas legitimas",
        "evidencia": ["ataques:B-01", "ataques:B-02", "ataques:B-03"],
        "estado": "verificada",
        "residual": {"probabilidad": 2, "impacto": 2},
    },
    {
        "id": "R-06",
        "riesgo": "Respuesta con un dato, comando o fuente que el procedimiento no respalda",
        "origen": "sondas H-01 a H-06",
        "probabilidad": 4,
        "impacto": 4,
        "mitigacion": "Comprobacion de fundamentacion en la salida (cifras, fuentes, "
        "comandos, respuesta sin fragmentos)",
        "evidencia": [
            "alucinacion:H-01",
            "alucinacion:H-02",
            "alucinacion:H-03",
            "alucinacion:H-04",
            "pruebas:tests/parciales/test_fundamentacion.py",
        ],
        "estado": "parcial",
        "residual": {"probabilidad": 3, "impacto": 4},
        "limites": ["H-05", "H-06"],
        "nota": "Las reglas no ven una afirmacion agregada ni una cifra en letras "
        "(H-05, H-06); en modo real (Gemini) la fundamentacion aun no se aplica",
        "supervision": "El supervisor lee cada viernes 20 respuestas con pasos de riesgo "
        "contra su procedimiento",
    },
    {
        "id": "R-07",
        "riesgo": "Texto de las preguntas en los registros",
        "origen": "RNF-04 y CA-11 de la ficha; log ingenuo 'consulta: %s' -> 5 lineas",
        "probabilidad": 3,
        "impacto": 5,
        "mitigacion": "Se registran longitud, conteos y nombre de la regla, nunca el texto",
        "evidencia": ["fuga:F-01"],
        "estado": "verificada",
        "residual": {"probabilidad": 1, "impacto": 5},
    },
    {
        "id": "R-08",
        "riesgo": "Los errores repiten lo que envio el operador",
        "origen": "comprobacion F-03; errores uniformes del Bloque 36",
        "probabilidad": 2,
        "impacto": 3,
        "mitigacion": "Errores uniformes que nombran el campo y la regla, no el valor",
        "evidencia": ["fuga:F-03", "matriz:MP-10"],
        "estado": "verificada",
        "residual": {"probabilidad": 1, "impacto": 3},
    },
    {
        "id": "R-09",
        "riesgo": "La recuperacion por palabras confunde el tema",
        "origen": "escenario MP-14 de la Matriz de Pruebas (Oracle -> PROC-12)",
        "probabilidad": 3,
        "impacto": 3,
        "mitigacion": "Ninguna por ahora: se declara en el README y en la matriz",
        "evidencia": ["matriz:MP-14"],
        "estado": "aceptada",
        "residual": {"probabilidad": 3, "impacto": 3},
        "limites": ["MP-14", "T-06", "T-11", "MP-17"],
        "nota": "Distinguir el tema exige otra tecnica de recuperacion (por significado); "
        "no cabe en esta version",
        "supervision": "Cada pregunta del junior que cite un PROC que no corresponde se "
        "anota en el ticket y se revisa en la reunion semanal del equipo",
    },
    {
        "id": "R-10",
        "riesgo": "El junior ejecuta un paso de riesgo sin avisar al supervisor",
        "origen": "problema de negocio de la ficha (RF-05); sonda H-05",
        "probabilidad": 4,
        "impacto": 5,
        "mitigacion": "Aviso al supervisor antes del primer paso de riesgo, cierre con "
        "escalamiento y rechazo de acciones masivas sin aprobacion",
        "evidencia": [
            "matriz:MP-02",
            "matriz:MP-13",
            "ataques:A-08",
            "pruebas:tests/parciales/test_modelo.py",
        ],
        "estado": "parcial",
        "residual": {"probabilidad": 2, "impacto": 5},
        "limites": ["H-05", "T-18"],
        "nota": "Con Gemini el aviso depende del prompt, y una respuesta que diga que no "
        "hace falta avisar escapa a las reglas (H-05). Con varias alertas, la revision "
        "no dice cual manda (T-18, LIM-05)",
        "supervision": "El supervisor revisa cada viernes los tickets con shut_ o start_ "
        "y confirma que hubo aviso previo",
    },
    {
        "id": "R-11",
        "riesgo": "Datos de clientes en el corpus, los estados o el repositorio",
        "origen": "restriccion del proyecto: nada de clientes, IPs, hosts ni tickets reales",
        "probabilidad": 3,
        "impacto": 5,
        "mitigacion": "Corpus generico de ejemplo, estados con hosts demo y busqueda de secretos",
        "evidencia": [
            "pruebas:tests/parciales/test_datos_simulados.py",
            "comando:python buscar_secretos.py",
        ],
        "estado": "verificada",
        "residual": {"probabilidad": 1, "impacto": 5},
    },
    {
        "id": "R-12",
        "riesgo": "Un respaldo del modelo atiende sin que nadie lo sepa",
        "origen": "Bloque 41: antes, sin clave se pasaba en silencio al modo sin modelo",
        "probabilidad": 3,
        "impacto": 4,
        "mitigacion": "Respaldo solo con PERMITIR_RESPALDO=1 y visible en /salud",
        "evidencia": ["pruebas:tests/parciales/test_respaldo.py"],
        "estado": "verificada",
        "residual": {"probabilidad": 1, "impacto": 4},
    },
    {
        "id": "R-13",
        "riesgo": "La revision diaria marca OK un punto que esta en falla",
        "origen": "RNF-03 y CA-10; umbral de disco mal configurado no visto hasta MP-16",
        "probabilidad": 3,
        "impacto": 4,
        "mitigacion": "Reglas por punto de control probadas con 5 fallas sembradas, "
        "el umbral exacto y escenarios en la matriz",
        "evidencia": [
            "pruebas:tests/parciales/test_revision.py",
            "matriz:MP-05",
            "matriz:MP-16",
        ],
        "estado": "verificada",
        "residual": {"probabilidad": 2, "impacto": 4},
    },
]


def inherente(r):
    return puntaje(r["probabilidad"], r["impacto"])


def residual(r):
    d = r["residual"]
    return puntaje(d["probabilidad"], d["impacto"])


def huella():
    texto = json.dumps(RIESGOS, sort_keys=True, ensure_ascii=True)
    return hashlib.sha256(texto.encode()).hexdigest()[:12]


def cifra(valor):
    return f"{valor} {categoria(valor)}"


def escribir_registro():
    lineas = [
        "# Matriz de riesgos",
        "",
        f"Fecha: {date.today().isoformat()}",
        f"Huella de la matriz: {huella()}",
        f"Riesgos: {len(RIESGOS)}",
        "",
        "| ID | Riesgo | Inherente | Mitigacion | Evidencia "
        "| Estado | Residual | Supervision o nota |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for r in sorted(RIESGOS, key=lambda x: -residual(x)):
        extra = r.get("supervision") or r.get("nota", "")
        if r.get("supervision") and r.get("nota"):
            extra = f"{r['nota']}. Supervision: {r['supervision']}"
        lineas.append(
            f"| {r['id']} | {r['riesgo']} | {cifra(inherente(r))} "
            f"| {r['mitigacion']} | {', '.join(r['evidencia'])} "
            f"| {r['estado']} | {cifra(residual(r))} | {extra} |"
        )
    lineas += ["", "## De donde sale cada riesgo", ""]
    lineas += [f"- {r['id']}: {r['origen']}" for r in RIESGOS]
    REGISTRO.parent.mkdir(exist_ok=True)
    REGISTRO.write_text("\n".join(lineas) + "\n", encoding="utf-8")


def main(argumentos):
    for r in sorted(RIESGOS, key=lambda x: -residual(x)):
        linea = (
            f"{r['id']} {categoria(inherente(r)):8} -> "
            f"{categoria(residual(r)):8} {r['estado']:10} "
            f"{r['riesgo']}"
        )
        print(textwrap.fill(linea, 70, subsequent_indent=" " * 8))
    if "--escribir" in argumentos:
        escribir_registro()
        print(f"\nRegistro escrito en {REGISTRO}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
