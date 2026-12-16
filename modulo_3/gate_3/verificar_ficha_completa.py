"""Gate 3 · Verifica que la ficha de diseño funcional esté completa y coherente.

Uso:
    python verificar_ficha_completa.py
Se ejecuta desde la carpeta del proyecto.
"""
import re
import sys
import textwrap
from pathlib import Path

FICHA = Path("docs/ficha_diseno_funcional.md")
SECCIONES = ("1. Problema de negocio", "2. Requerimientos y alcance",
             "3. Arquitectura de la solución", "4. Criterios de aceptación",
             "5. Plan de construcción por hitos")
REQUISITO = re.compile(r"^- (RN?F-\d{2}): .+$", re.M)
CRITERIO = re.compile(r"^- (CA-\d{2}) \((RN?F-\d{2})\): (.+)$", re.M)
HITO = re.compile(r"^- (H\d) \(([\d.]+) h\): .+Cubre: ([^.]+)\. Se comprueba con: ([^.]+)\.$", re.M)
ARCHIVO = re.compile(r"\b((?:docs|servicio)/[\w./-]+\.(?:png|md|py|json)|[\w-]+\.py)\b")


def secciones(texto):
    faltan = [s for s in SECCIONES if f"## {s}" not in texto]
    if faltan:
        return False, "faltan: " + ", ".join(faltan)
    return True, f"las {len(SECCIONES)} secciones"


def imprescindibles_con_criterio(texto):
    m = re.search(r"^Imprescindible: (.+)$", texto, re.M)
    if not m:
        return False, "no se declara lo imprescindible"
    imprescindibles = re.findall(r"RN?F-\d{2}", m.group(1))
    con_ca = {rf for _, rf, _ in CRITERIO.findall(texto)}
    sin = [r for r in imprescindibles if r not in con_ca]
    if sin:
        return False, "sin criterio de aceptacion: " + ", ".join(sin)
    return True, f"{len(imprescindibles)} imprescindibles, cada uno con su criterio"


def criterios_apuntan_a_requisitos(texto):
    requisitos = set(REQUISITO.findall(texto))
    malos = [f"{ca} cita {rf}" for ca, rf, _ in CRITERIO.findall(texto) if rf not in requisitos]
    if malos:
        return False, "; ".join(malos)
    return True, f"{len(CRITERIO.findall(texto))} criterios, todos sobre requisitos que existen"


def hitos_coherentes(texto):
    criterios = {ca for ca, _, _ in CRITERIO.findall(texto)}
    requisitos = set(REQUISITO.findall(texto))
    hitos = HITO.findall(texto)
    if not hitos:
        return False, "no hay hitos"
    malos = []
    for h, _, cubre, prueba in hitos:
        for r in re.findall(r"RN?F-\d{2}", cubre):
            if r not in requisitos:
                malos.append(f"{h} cubre {r}, que no existe")
        for c in re.findall(r"CA-\d{2}", prueba):
            if c not in criterios:
                malos.append(f"{h} prueba {c}, que no existe")
    horas = sum(float(x) for _, x, _, _ in hitos)
    disponibles = float(re.search(r"Horas disponibles: ([\d.]+)", texto).group(1))
    margen = float(re.search(r"Margen de imprevistos: ([\d.]+)", texto).group(1))
    if horas + margen > disponibles + 0.01:
        malos.append(f"{horas} h de hitos + {margen} h de margen superan {disponibles} h")
    sin_hito = sorted(criterios - {c for _, _, _, p in hitos for c in re.findall(r"CA-\d{2}", p)})
    if sin_hito:
        malos.append("criterios sin hito: " + ", ".join(sin_hito))
    if malos:
        return False, "; ".join(malos)
    return True, f"{len(hitos)} hitos, {horas:g} h + {margen:g} h de margen"


def archivos_citados(texto):
    # Las plantillas (revision_AAAA-MM-DD...) nombran archivos que se crean al usarlo.
    citados = sorted(a for a in set(ARCHIVO.findall(texto)) if "AAAA" not in a)
    faltan = [a for a in citados if not Path(a).is_file()]
    if faltan:
        return False, "no existen: " + ", ".join(faltan)
    return True, f"{len(citados)} archivos citados, todos existen"


def main():
    texto = FICHA.read_text(encoding="utf-8")
    comprobaciones = [
        ("FICHA-1", "secciones", secciones(texto)),
        ("FICHA-2", "imprescindibles", imprescindibles_con_criterio(texto)),
        ("FICHA-3", "criterios", criterios_apuntan_a_requisitos(texto)),
        ("FICHA-4", "hitos", hitos_coherentes(texto)),
        ("FICHA-5", "archivos citados", archivos_citados(texto)),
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
