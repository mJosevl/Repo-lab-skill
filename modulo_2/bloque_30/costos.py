"""Bloque 30 · Costo humano de etiquetar el dataset de nexo_desk.

El etiquetado no aparece en ninguna factura de la API, pero es trabajo real.
La tarifa por hora es un VALOR DE EJEMPLO (el mismo de la lección), no un sueldo real.
"""
TARIFA_EJEMPLO_POR_HORA = 20      # US$, valor de ejemplo del curso
MINUTOS_POR_TICKET = 4            # leer el ticket + decidir área, prioridad y aprobación
MINUTOS_REVISION = 2              # segunda revisión de una muestra
PORCENTAJE_REVISION = 0.20


def estimar_costo_de_etiquetar(num_ejemplos: float, minutos_por_ejemplo: float,
                               costo_por_hora: float) -> tuple[float, float]:
    horas = (num_ejemplos * minutos_por_ejemplo) / 60
    return horas, horas * costo_por_hora


def costo_total(num_ejemplos: int) -> dict:
    """Etiquetado base + segunda revisión del 20 %."""
    h_base, c_base = estimar_costo_de_etiquetar(num_ejemplos, MINUTOS_POR_TICKET, TARIFA_EJEMPLO_POR_HORA)
    h_rev, c_rev = estimar_costo_de_etiquetar(num_ejemplos * PORCENTAJE_REVISION, MINUTOS_REVISION,
                                              TARIFA_EJEMPLO_POR_HORA)
    horas = h_base + h_rev
    return {"ejemplos": num_ejemplos, "horas": round(horas, 2),
            "costo_usd": round(c_base + c_rev, 2), "jornadas_8h": round(horas / 8, 1)}


if __name__ == "__main__":
    print("Escenarios de etiquetado para el clasificador de tickets de nexo_desk:\n")
    for n, nombre in [(12, "hoy (Bloque 29)"), (60, "meta PEFT: 20 por área"),
                      (200, "mínimo del curso para fine-tuning completo")]:
        c = costo_total(n)
        print(f"{nombre:<45} {c['ejemplos']:>4} ej. | {c['horas']:>6} h | "
              f"US$ {c['costo_usd']:>7} | {c['jornadas_8h']} jornadas")
    faltan = costo_total(60 - 12)
    print(f"\nPara llegar a la meta PEFT faltan 48 ejemplos: {faltan['horas']} h "
          f"(US$ {faltan['costo_usd']} a tarifa de ejemplo)")