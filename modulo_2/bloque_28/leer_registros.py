
"""Resume el historial de registros_latencia_costo.jsonl."""
import json
 
with open("registros_latencia_costo.jsonl", encoding="utf-8") as f:
    for linea in f:
        r = json.loads(linea)
        entrada = r["tokens"]["input_tokens"] if r["tokens"] else None
        lenta = max(r["tiempos_ms"], key=r["tiempos_ms"].get)
        print(f"k={r['k']}  entrada={entrada}  total={r['tiempo_total_ms']} ms  "
              f"más lenta={lenta}  US$ {r['costo_usd']}  {r['pregunta'][:35]}")
 