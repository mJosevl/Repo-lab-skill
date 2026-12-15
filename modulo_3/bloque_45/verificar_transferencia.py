"""Verifica el registro de la prueba de transferencia.

Uso:
    python verificar_transferencia.py
Se ejecuta desde la carpeta del proyecto. Mientras no se haga la sesión,
TRA-1 y TRA-2 fallan a propósito: dicen que falta la prueba con una persona.
"""

import re
import sys
import textwrap
from pathlib import Path

import registrar_transferencia as reg
import transferencia as t

CAMPOS = ("id", "pasada", "momento", "que_paso", "pregunto", "causa", "arreglo", "estado")
HUELLA = re.compile(r"Huella del registro: ([0-9a-f]{12})")


def estructura():
    problemas, vistos = [], set()
    numeros = {p["numero"] for p in t.PASADAS}
    for o in t.OBSERVACIONES:
        falta = [c for c in CAMPOS if c not in o]
        if falta:
            problemas.append(f"{o.get('id', '?')}: faltan {falta}")
            continue
        if o["id"] in vistos:
            problemas.append(f"{o['id']} repetido")
        vistos.add(o["id"])
        if o["causa"] not in t.CAUSAS:
            problemas.append(f"{o['id']}: causa {o['causa']!r}")
        if o["estado"] not in t.ESTADOS:
            problemas.append(f"{o['id']}: estado {o['estado']!r}")
        if o["pasada"] not in numeros:
            problemas.append(f"{o['id']}: la pasada {o['pasada']} no existe")
    if not t.OBSERVACIONES:
        problemas.append("no hay observaciones: falta hacer la sesion con una persona")
    if t.LECTOR.startswith("pendiente"):
        problemas.append("falta indicar quien hizo la prueba (LECTOR)")
    if problemas:
        return False, "; ".join(problemas)
    return True, f"{len(t.OBSERVACIONES)} observaciones completas"


def meta_cumplida():
    if not t.PASADAS:
        return False, "todavia no hay pasadas"
    ultima = t.PASADAS[-1]
    if reg.cumple(ultima):
        return True, (f"la pasada {ultima['numero']} llego en {ultima['minutos']} min "
                      "y sin preguntas")
    return False, (f"la ultima pasada tardo {ultima['minutos']} min con "
                   f"{ultima['preguntas_al_autor']} preguntas")


def preguntas_coherentes():
    malos = []
    for p in t.PASADAS:
        contadas = sum(o["pregunto"] for o in t.OBSERVACIONES if o["pasada"] == p["numero"])
        if contadas != p["preguntas_al_autor"]:
            malos.append(f"pasada {p['numero']}: dice {p['preguntas_al_autor']} y las "
                         f"observaciones suman {contadas}")
    if malos:
        return False, "; ".join(malos)
    return True, "las preguntas de cada pasada coinciden"


def arreglos_aplicados():
    malos, vistos = [], 0
    for o in t.OBSERVACIONES:
        if o["causa"] == "producto" and o["estado"] == "declarada":
            continue                     # no se arregló: se declara como limitación
        archivo, clave = o.get("verificacion", (None, None))
        if not archivo:
            malos.append(f"{o['id']}: sin verificacion")
            continue
        vistos += 1
        ruta = Path(archivo)
        if not ruta.is_file():
            malos.append(f"{o['id']}: no existe {archivo}")
        elif clave not in ruta.read_text(encoding="utf-8"):
            malos.append(f"{o['id']}: {archivo} no dice {clave!r}")
    if malos:
        return False, "; ".join(malos)
    return True, f"{vistos} arreglos aparecen donde se dijo"


def productos_declarados():
    """Lo del producto se corrige con una prueba que lo fija, o se declara como limitación."""
    malos = []
    for o in t.OBSERVACIONES:
        if o["causa"] != "producto":
            continue
        if o["estado"] == "declarada":
            if not re.fullmatch(r"LIM-\d{2}", o.get("ref", "")):
                malos.append(f"{o['id']}: sin limitacion LIM-xx")
        elif not str(o.get("verificacion", ("",))[0]).startswith("tests/"):
            malos.append(f"{o['id']}: corregido sin una prueba en tests/")
    if malos:
        return False, "; ".join(malos)
    return True, "lo del producto quedo corregido con prueba o declarado como limitacion"


def registro_vigente():
    try:
        texto = reg.REGISTRO.read_text(encoding="utf-8")
    except OSError:
        return False, f"no existe {reg.REGISTRO}"
    m = HUELLA.search(texto)
    if not m:
        return False, "el registro no trae huella"
    if m.group(1) != reg.huella():
        return False, f"huella {m.group(1)}, el registro es {reg.huella()}"
    return True, f"registro {m.group(1)}"


def main():
    comprobaciones = [
        ("TRA-1", "estructura", estructura()),
        ("TRA-2", "meta cumplida", meta_cumplida()),
        ("TRA-3", "preguntas", preguntas_coherentes()),
        ("TRA-4", "arreglos aplicados", arreglos_aplicados()),
        ("TRA-5", "producto declarado", productos_declarados()),
        ("TRA-6", "registro vigente", registro_vigente()),
    ]
    cumplidas = 0
    for id_, nombre, (ok, evidencia) in comprobaciones:
        cumplidas += ok
        marca = "PASA " if ok else "FALLA"
        print(textwrap.fill(f"{marca} {id_} {nombre} -> {evidencia}", 70, subsequent_indent="      "))
    print(f"\n{cumplidas} de {len(comprobaciones)} comprobaciones cumplidas")
    return 0 if cumplidas == len(comprobaciones) else 1


if __name__ == "__main__":
    sys.exit(main())
