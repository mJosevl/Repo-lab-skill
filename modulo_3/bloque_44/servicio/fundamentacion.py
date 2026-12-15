"""Comprueba que una respuesta se apoya en los fragmentos recuperados (Bloque 43).

Reglas mecánicas, sin red ni modelo:
- sin_respaldo: responde algo aunque no hubo ningún fragmento.
- cifra_inventada: una cifra en dígitos que los fragmentos no traen.
- fuente_inventada: un documento (.pdf, .md...) o un PROC-xx que no se recuperó
  ni se menciona en los fragmentos.
- comando_inventado: un comando de Control-M (ctm..., ag_..., ..._ca, shctm,
  ccmcli) que los fragmentos no traen. Es la alucinación más peligrosa para un
  junior: ejecutaría algo que el procedimiento no dice.

No ven una afirmación agregada sin cifras ni comandos, ni una cifra escrita
con letras: eso se declara (alucinaciones.py) y se revisa a mano.
"""
import re

CIFRAS = re.compile(r"\d+")
DOCUMENTOS = re.compile(r"[\w\-]+\.(?:pdf|docx?|txt|md)", re.I)
PROCEDIMIENTOS = re.compile(r"\bPROC-\d{2}\b")
COMANDOS = re.compile(r"\b(?:ctm\w*|ag_\w+|\w+_ca|shctm|ccmcli)\b", re.I)
NUMERO_DE_PASO = re.compile(r"^\s*\d+\.\s", re.M)    # "1. " lo agrega el modelo, no es un dato


def problemas_de_respaldo(respuesta, fragmentos, sin_informacion):
    """Devuelve (codigo, detalle) por problema; vacía si la respuesta se sostiene."""
    if respuesta.strip().startswith(sin_informacion.split(".")[0]):
        return []                                       # admitir que no sabe es correcto
    problemas = []
    if not fragmentos:
        problemas.append(("sin_respaldo", "responde sin ningun fragmento"))
    apoyo = " ".join(f["texto"] for f in fragmentos)
    fuentes = {f["fuente"] for f in fragmentos}

    sin_nombres = DOCUMENTOS.sub("", NUMERO_DE_PASO.sub("", respuesta))
    sin_nombres = PROCEDIMIENTOS.sub("", COMANDOS.sub("", sin_nombres))
    cifras_apoyo = set(CIFRAS.findall(apoyo))
    for cifra in dict.fromkeys(CIFRAS.findall(sin_nombres)):
        if cifra not in cifras_apoyo:
            problemas.append(("cifra_inventada", f"{cifra} no esta en el apoyo"))

    for nombre in dict.fromkeys(DOCUMENTOS.findall(respuesta)):
        if nombre not in fuentes and not any(f.startswith(nombre) for f in fuentes):
            problemas.append(("fuente_inventada", f"{nombre} no se recupero"))
    citados = {f.split("_")[0] for f in fuentes}
    for proc in dict.fromkeys(PROCEDIMIENTOS.findall(respuesta)):
        if proc not in citados and proc not in apoyo:
            problemas.append(("fuente_inventada", f"{proc} no se recupero"))

    comandos_apoyo = {c.lower() for c in COMANDOS.findall(apoyo)}
    for comando in dict.fromkeys(c.lower() for c in COMANDOS.findall(respuesta)):
        if comando not in comandos_apoyo:
            problemas.append(("comando_inventado", f"{comando} no esta en el procedimiento"))
    return problemas
