"""Modo sin modelo: responde con los pasos tal como están en el corpus.

Se usa cuando no hay GEMINI_API_KEY. No genera texto nuevo: busca el
procedimiento con más palabras en común con la pregunta y copia sus pasos.
Así el servicio arranca, se documenta y se prueba sin clave ni red.
"""
import math
import re
import unicodedata

from servicio.indexacion import cargar_corpus, ids_de, partir
from servicio.rag import SIN_CONTEXTO

MINIMO_PUNTAJE = 4.0         # bajo esto, la pregunta no calza con ningún procedimiento
MINIMO_PALABRAS = 2          # y deben coincidir al menos 2 palabras distintas
MAX_PASOS = 8
RIESGO = ("shut_", "start_", "ctmsuspend", "kill", "set to ok", "-update")
AVISO = "⚠️ Avisa a tu supervisor antes de seguir."
VACIAS = {"como", "que", "para", "con", "del", "los", "las", "una", "uno", "por", "hago",
          "esta", "este", "desde", "cual", "puedo", "tengo", "si", "el", "la", "de", "en", "es",
          "un", "se", "lo", "mi", "me", "al", "y", "o", "a", "su", "sus", "le", "no", "ya", "hay"}


def _normal(texto: str) -> str:
    sin_tildes = unicodedata.normalize("NFD", texto.lower())
    return "".join(c for c in sin_tildes if unicodedata.category(c) != "Mn")


def _palabras(texto: str) -> set[str]:
    """Raíces de 5 letras: 'reviso' y 'revisa' cuentan como la misma palabra."""
    return {p[:5] for p in re.findall(r"[a-z0-9_/-]{2,}", _normal(texto)) if p not in VACIAS}


_CHUNKS = None
_PESO: dict[str, float] = {}


def _chunks():
    """Fragmentos del corpus y el peso de cada palabra: las raras pesan más que 'jobs' o 'estado'."""
    global _CHUNKS
    if _CHUNKS is None:
        partes = partir(cargar_corpus())
        _CHUNKS = [(i, c.page_content) for i, c in zip(ids_de(partes), partes)
                   if "Fuentes oficiales" not in c.page_content
                   and "Contenido de ejemplo" not in c.page_content]
        frecuencia: dict[str, int] = {}
        for _, texto in _CHUNKS:
            for palabra in _palabras(texto):
                frecuencia[palabra] = frecuencia.get(palabra, 0) + 1
        _PESO.update({p: math.log(len(_CHUNKS) / f) for p, f in frecuencia.items()})
    return _CHUNKS


def _puntaje(buscadas: set[str], texto: str) -> float:
    return sum(_PESO.get(p, 0.0) for p in buscadas & _palabras(texto))


def responder(pregunta: str) -> tuple[str, list[str]]:
    buscadas = _palabras(pregunta)
    puntajes = [(_puntaje(buscadas, texto), id_, texto) for id_, texto in _chunks()]
    if not any(p >= MINIMO_PUNTAJE and len(buscadas & _palabras(t)) >= MINIMO_PALABRAS
               for p, _, t in puntajes):
        return SIN_CONTEXTO, []

    # El procedimiento elegido es el que suma más coincidencias en sus 2 mejores fragmentos
    por_documento: dict[str, list[float]] = {}
    for p, id_, _ in puntajes:
        por_documento.setdefault(id_.split("#")[0], []).append(p)
    documento, valores = max(por_documento.items(), key=lambda d: sum(sorted(d[1])[-2:]))
    del_documento = [(p, i, t) for p, i, t in puntajes if i.startswith(documento + "#")]
    con_pasos = [(p, i, t) for p, i, t in del_documento if "Paso " in t]
    if con_pasos:                                    # procedimiento paso a paso: se copia completo
        elegidos = con_pasos
    else:                                            # si no, los 3 fragmentos más parecidos
        mejores = sorted((d for d in del_documento if d[0] > 0), key=lambda d: -d[0])[:3]
        elegidos = [d for d in del_documento if d in mejores]

    pasos, fuentes = [], []
    for _, id_, texto in elegidos:                   # en el orden del procedimiento
        for parrafo in texto.split("\n\n"):
            parrafo = re.sub(r"^Paso \d+\.\s*", "", parrafo.strip())
            if parrafo and not parrafo.startswith("#"):
                pasos.append(parrafo)
        fuentes.append(id_)

    lineas = []
    for paso in pasos[:MAX_PASOS]:
        if any(r in paso.lower() for r in RIESGO) and AVISO not in lineas:
            lineas.append(AVISO)
        lineas.append(paso)
    numeradas = [l if l == AVISO else f"{n}. {l}" for n, l in zip(_numeros(lineas), lineas)]
    return "\n".join(numeradas), fuentes


def _numeros(lineas):
    n = 0
    for linea in lineas:
        if linea != AVISO:
            n += 1
        yield n
