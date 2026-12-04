"""Bloque 33 · Presupuesto de alcance de nexo_desk (método de la lección)."""
FACTOR_NOVEDAD = 1.5
HORAS_DISPONIBLES = 22          # AJUSTA: horas reales que te quedan en el módulo
RESERVA_PRUEBAS_DOCS = 0.30
MARGEN_IMPREVISTOS = 0.20
CAPAS_OBLIGATORIAS = {"api", "rag", "contenedor"}

# Las horas descuentan lo ya construido en el Módulo 2 (gate_2): RAG con citas.
# nexo_desk solo guía al operador junior; no ejecuta acciones.
funcionalidades = [
    {"id": "RF-01", "horas": 2, "capa": "api",
     "nombre": "Endpoint de consulta en FastAPI con respuesta JSON",
     "tipo": "imprescindible", "novedad": True, "sistema_real": False},
    {"id": "RF-02", "horas": 1, "capa": "rag",
     "nombre": "Respuesta con fuente citada (reutiliza servicio_rag.py)",
     "tipo": "imprescindible", "novedad": False, "sistema_real": False},
    {"id": "RF-03", "horas": 2, "capa": "otra",
     "nombre": "Revisión diaria: reglas sobre estado simulado + informe con fecha",
     "tipo": "imprescindible", "novedad": False, "sistema_real": False},
    {"id": "RF-04", "horas": 1, "capa": "otra",
     "nombre": "Procedimiento con fuente para cada alerta (reutiliza el RAG)",
     "tipo": "imprescindible", "novedad": False, "sistema_real": False},
    {"id": "RNF-05", "horas": 2, "capa": "contenedor",
     "nombre": "Contenedor Docker que levanta el servicio",
     "tipo": "imprescindible", "novedad": True, "sistema_real": False},
    {"id": "RF-05", "horas": 1, "capa": "rag",
     "nombre": "Pasos numerados para junior, advertencias y escalar si no sabe",
     "tipo": "imprescindible", "novedad": False, "sistema_real": False},
    {"id": "RF-06", "horas": 2, "capa": "otra",
     "nombre": "Clasificación de ticket con salida JSON fija",
     "tipo": "deseable", "novedad": False, "sistema_real": False},
    {"id": "RF-07", "horas": 4, "capa": "otra",
     "nombre": "Ejecutar acciones con aprobación humana",
     "tipo": "deseable", "novedad": False, "sistema_real": True},
    {"id": "RF-08", "horas": 10, "capa": "otra",
     "nombre": "Leer un Control-M real con Automation API",
     "tipo": "deseable", "novedad": True, "sistema_real": True},
    {"id": "RF-09", "horas": 2, "capa": "otra",
     "nombre": "Interfaz web mínima que llama a la API (Bloque 38)",
     "tipo": "deseable", "novedad": True, "sistema_real": False},
]


def horas_reales(f):
    return f["horas"] * (FACTOR_NOVEDAD if f["novedad"] else 1)


def presupuesto():
    neto = 1 - RESERVA_PRUEBAS_DOCS - MARGEN_IMPREVISTOS
    return round(HORAS_DISPONIBLES * neto, 2)


def recortar(lista):
    limite = presupuesto()
    usado = 0.0
    dentro, fuera = [], []
    orden = sorted(lista, key=lambda f: (f["tipo"] != "imprescindible", horas_reales(f)))
    for f in orden:
        h = horas_reales(f)
        if f["sistema_real"]:
            fuera.append((f, "requiere datos o sistemas reales"))
        elif usado + h <= limite:
            dentro.append(f)
            usado += h
        else:
            fuera.append((f, "no cabe en el presupuesto"))
    return dentro, fuera, usado


def informe(lista):
    pedido = sum(horas_reales(f) for f in lista)
    dentro, fuera, usado = recortar(lista)
    print(f"Pedido: {pedido:.1f} h | Presupuesto: {presupuesto():.1f} h "
          f"({pedido / presupuesto():.1f} veces lo disponible)")
    print(f"\nDENTRO DEL MVP ({usado:.1f} h):")
    for f in dentro:
        print(f"  {f['id']} {f['nombre']} [{f['capa']}, {horas_reales(f):.1f} h]")
    print("\nFUERA DE ALCANCE:")
    for f, motivo in fuera:
        print(f"  {f['id']} {f['nombre']} -> {motivo}")
    faltantes = CAPAS_OBLIGATORIAS - {f["capa"] for f in dentro}
    if faltantes:
        print("\nATENCION: capas obligatorias sin cubrir:", ", ".join(sorted(faltantes)))
    else:
        print("\nLas tres capas obligatorias estan cubiertas.")


if __name__ == "__main__":
    informe(funcionalidades)