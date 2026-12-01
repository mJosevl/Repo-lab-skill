"""Gate 2 · Autoevaluación con la rúbrica (estimación propia: ajústala con honestidad)."""
PESOS = {"pipeline_funcional": 0.25, "recuperacion_citacion": 0.15, "costo_latencia": 0.10,
         "personalizacion": 0.15, "observabilidad": 0.15, "seguridad_gobernanza": 0.20}

mi_puntaje = {
    "pipeline_funcional": 90,       # servicio real + simulado, índice persistido e incremental
    "recuperacion_citacion": 85,    # recall@3 0,96 con 24 casos; citas [n] + Fuentes
    "costo_latencia": 85,           # corrida real B28 (4 consultas) + tiempos por etapa en el servicio
    "personalizacion": 90,          # decisión medida: 9/20 vs 0/20 fallas de formato (B30)
    "observabilidad": 90,           # JSON + trace_id + consumo + huella del prompt por consulta
    "seguridad_gobernanza": 85,     # filtro + falso positivo corregido, versionado, 2 supervisiones, matriz
}
no_compensables = {   # verificados con: python -m pytest test_gate2.py -v
    "pipeline_corre_de_punta_a_punta": True,
    "respuestas_citan_fuente": True,
    "logs_sin_contenido_crudo": True,
    "supervision_humana_funciona": True,
}

promedio = sum(mi_puntaje[d] * PESOS[d] for d in PESOS)
ok = all(no_compensables.values())
print(f"promedio ponderado: {promedio:.1f} | no compensables OK: {ok} | aprueba: {promedio >= 80 and ok}")