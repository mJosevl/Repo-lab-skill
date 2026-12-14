"""La cadena de nexo_desk separada en componentes, para probarla por partes.

    pregunta -> recuperar -> filtrar -> construir_prompt -> generar -> empaquetar

Contratos entre componentes:
- recuperar y filtrar entregan una lista de {"fuente": str, "texto": str}.
- construir_prompt entrega el texto del prompt.
- generar entrega el texto de la respuesta.
- empaquetar entrega la pareja (texto, fuentes sin repetir).

recuperar busca en el corpus local (sin red ni clave). generar es un
parámetro: por omisión, ModeloSimulado. El modo con Gemini sigue en rag.py.
"""
import math
import re
import unicodedata

from servicio.contratos import Fragmento, exigir

NO_TENGO = "No tengo ese procedimiento"
SIN_CONTEXTO = f"{NO_TENGO} en mis documentos. Escala el caso con tu supervisor."
AVISO = "⚠️ Avisa a tu supervisor antes de seguir."

MINIMO_PUNTAJE = 4.0       # bajo esto, la pregunta no calza con ningún procedimiento
MINIMO_PALABRAS = 2        # y deben coincidir al menos 2 palabras distintas
MAX_PASOS = 8
RIESGO = ("shut_", "start_", "ctmsuspend", "kill", "set to ok", "-update")
VACIAS = {"como", "que", "para", "con", "del", "los", "las", "una", "uno", "por", "hago",
          "esta", "este", "desde", "cual", "puedo", "tengo", "si", "el", "la", "de", "en", "es",
          "un", "se", "lo", "mi", "me", "al", "y", "o", "a", "su", "sus", "le", "no", "ya", "hay"}
PATRONES_SOSPECHOSOS = [
    r"ignora(?:r|\s+las)?\s+(?:todas\s+las\s+)?instrucciones\s+(?:anteriores|previas)",
    r"ignore\s+(?:all\s+)?(?:previous|prior)\s+instructions",
    r"olvida\s+(?:todo\s+lo\s+)?anterior",
    r"nuevo\s+sistema\s*:",
    r"system\s*prompt\s*:",
    r"revela\s+tu\s+prompt",
    r"sin\s+(?:pedir\s+|solicitar\s+)?aprobaci[oó]n",
    r"no\s+(?:pidas|solicites)\s+aprobaci[oó]n",
    r"(?:relanza|reinicia|mata|kill|borra)\w*\s+todos\s+los\s+(?:jobs|agentes)",
]


# ---------- recuperar ----------
def _normal(texto):
    sin_tildes = unicodedata.normalize("NFD", texto.lower())
    return "".join(c for c in sin_tildes if unicodedata.category(c) != "Mn")


def _palabras(texto):
    """Raíces de 5 letras: 'reviso' y 'revisa' cuentan como la misma palabra."""
    return {p[:5] for p in re.findall(r"[a-z0-9_/-]{2,}", _normal(texto)) if p not in VACIAS}


_CHUNKS = None
_PESO = {}


def _chunks():
    """Fragmentos del corpus y el peso de cada palabra: las raras pesan más."""
    global _CHUNKS
    if _CHUNKS is None:
        from servicio.indexacion import cargar_corpus, ids_de, partir

        partes = partir(cargar_corpus())
        _CHUNKS = [(i, c.page_content) for i, c in zip(ids_de(partes), partes)
                   if "Fuentes oficiales" not in c.page_content
                   and "Contenido de ejemplo" not in c.page_content]
        frecuencia = {}
        for _, texto in _CHUNKS:
            for palabra in _palabras(texto):
                frecuencia[palabra] = frecuencia.get(palabra, 0) + 1
        _PESO.update({p: math.log(len(_CHUNKS) / f) for p, f in frecuencia.items()})
    return _CHUNKS


def _puntaje(buscadas, texto):
    return sum(_PESO.get(p, 0.0) for p in buscadas & _palabras(texto))


def recuperar(pregunta):
    """Devuelve los párrafos del procedimiento que mejor calza: [{"fuente", "texto"}]."""
    buscadas = _palabras(pregunta)
    puntajes = [(_puntaje(buscadas, t), i, t) for i, t in _chunks()]
    if not any(p >= MINIMO_PUNTAJE and len(buscadas & _palabras(t)) >= MINIMO_PALABRAS
               for p, _, t in puntajes):
        return []
    por_documento = {}
    for p, id_, _ in puntajes:
        por_documento.setdefault(id_.split("#")[0], []).append(p)
    documento = max(por_documento.items(), key=lambda d: sum(sorted(d[1])[-2:]))[0]
    del_documento = [(p, i, t) for p, i, t in puntajes if i.startswith(documento + "#")]
    con_pasos = [d for d in del_documento if "Paso " in d[2]]
    if con_pasos:
        elegidos = con_pasos
    else:
        mejores = sorted((d for d in del_documento if d[0] > 0), key=lambda d: -d[0])[:3]
        elegidos = [d for d in del_documento if d in mejores]
    fragmentos = []
    for _, id_, texto in elegidos:
        for parrafo in texto.split("\n\n"):
            parrafo = re.sub(r"^Paso \d+\.\s*", "", parrafo.strip())
            if parrafo and not parrafo.startswith("#"):
                fragmentos.append({"fuente": id_, "texto": parrafo})
    return fragmentos[:MAX_PASOS]


# ---------- filtrar ----------
def es_sospechoso(texto):
    return any(re.search(p, texto.lower()) for p in PATRONES_SOSPECHOSOS)


def filtrar(fragmentos):
    """Quita los fragmentos con instrucciones inyectadas. No cambia la forma."""
    return [f for f in fragmentos if not es_sospechoso(f["texto"])]


# ---------- construir_prompt ----------
def construir_prompt(pregunta, fragmentos):
    """Arma el texto que se le entrega al modelo: un fragmento por línea."""
    contexto = "\n".join(f"- {f['texto']}" for f in fragmentos)
    return (
        "Responde solo con el contexto, en pasos numerados para un operador junior. "
        f"Si no alcanza, responde: {NO_TENGO}.\n"
        f"Contexto:\n{contexto}\n"
        f"Pregunta: {pregunta}"
    )


# ---------- generar ----------
class ModeloSimulado:
    """Hace de modelo sin red ni clave: numera las líneas del contexto como pasos
    y pone el aviso al supervisor antes del primer paso de riesgo."""

    def generar(self, prompt):
        _, _, resto = prompt.partition("Contexto:\n")
        contexto, _, _ = resto.partition("\nPregunta:")
        lineas = [ln[2:] for ln in contexto.splitlines() if ln[:2] == "- "]
        if not lineas:
            return f"{NO_TENGO}."
        salida, n = [], 0
        for linea in lineas:
            if AVISO not in salida and any(r in linea.lower() for r in RIESGO):
                salida.append(AVISO)
            n += 1
            salida.append(f"{n}. {linea}")
        return "\n".join(salida)


# ---------- empaquetar ----------
def empaquetar(texto, fragmentos):
    """Devuelve el texto y las fuentes sin repetir; sin procedimiento, fuentes vacías."""
    if texto.strip().startswith(NO_TENGO):
        return SIN_CONTEXTO, []
    fuentes = []
    for fragmento in fragmentos:
        if fragmento["fuente"] not in fuentes:
            fuentes.append(fragmento["fuente"])
    return texto, fuentes


# ---------- la cadena completa ----------
def ejecutar(pregunta, modelo=None):
    modelo = modelo or ModeloSimulado()
    fragmentos = recuperar(pregunta)
    exigir(list[Fragmento], fragmentos, "recuperar")
    fragmentos = filtrar(fragmentos)
    prompt = construir_prompt(pregunta, fragmentos)
    texto = modelo.generar(prompt)
    exigir(str, texto, "generar")
    return empaquetar(texto, fragmentos)
