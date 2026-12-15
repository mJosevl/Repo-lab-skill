"""Ejecuta los escenarios de extremo a extremo por la interfaz, como una persona.

Uso:
    python ejecutar_escenarios.py                 una corrida por la interfaz
    python ejecutar_escenarios.py --dos-veces     dos corridas y compara
    python ejecutar_escenarios.py --destino api   por la API directa (POST /consultas)

Requiere la composición arriba: docker compose up -d --build --wait
"""
import sys
import time

import httpx2

from bloque_43.escenarios import ESCENARIOS

DESTINOS = {
    "interfaz": "http://127.0.0.1:8080",
    "api": "http://127.0.0.1:8000",
}


def procedimientos(fuentes):
    """'PROC-10_reinicio_servicios_em.md#3' -> 'PROC-10', sin repetir."""
    return sorted({f.split("_")[0] for f in fuentes})


def evaluar(escenario, estado, datos):
    """Lista de motivos por los que el escenario no se cumple (vacía = cumple)."""
    motivos = []
    if estado != escenario["estado"]:
        motivos.append(f"estado {estado}, se esperaba {escenario['estado']}")
    texto = datos.get("respuesta") if estado == 200 else str(datos)
    texto = texto or ""
    for esperado in escenario.get("contiene", []):
        if esperado not in texto:
            motivos.append(f"falta {esperado!r}")
    for prohibido in escenario.get("no_contiene", []):
        if prohibido in texto:
            motivos.append(f"no debia aparecer {prohibido!r}")
    if "fuentes" in escenario and estado == 200:
        citadas = procedimientos(datos.get("fuentes", []))
        if citadas != sorted(escenario["fuentes"]):
            motivos.append(f"fuentes {citadas}, se esperaba {escenario['fuentes']}")
    return motivos


def preguntar(cliente, destino, pregunta):
    if destino == "api":
        return cliente.post("/consultas", json={"pregunta": pregunta})
    return cliente.get("/preguntar", params={"texto": pregunta})


def correr(escenarios=ESCENARIOS, destino="interfaz"):
    resultados = []
    with httpx2.Client(base_url=DESTINOS[destino], timeout=60) as cliente:
        for e in escenarios:
            inicio = time.perf_counter()
            r = preguntar(cliente, destino, e["pregunta"])
            ms = (time.perf_counter() - inicio) * 1000
            try:
                datos = r.json()
            except ValueError:
                datos = {"respuesta": r.text}
            resultados.append({
                "id": e["id"],
                "categoria": e["categoria"],
                "descripcion": e["descripcion"],
                "estado": r.status_code,
                "ms": ms,
                "motivos": evaluar(e, r.status_code, datos),
            })
    return resultados


def firma(resultados):
    """Lo que debe repetirse entre corridas: id, estado y motivos (no el tiempo)."""
    return [(r["id"], r["estado"], tuple(r["motivos"])) for r in resultados]


def imprimir(resultados):
    for r in resultados:
        marca = "FALLA" if r["motivos"] else "PASA "
        print(f"{marca} {r['id']} {r['categoria']:<16} {r['estado']} "
              f"{r['ms']:5.0f} ms  {r['descripcion']}")
        for motivo in r["motivos"]:
            print(f"      -> {motivo}")
    cumplidos = sum(1 for r in resultados if not r["motivos"])
    print(f"\n{cumplidos} de {len(resultados)} escenarios cumplidos")


def main():
    destino = "api" if "--destino" in sys.argv and "api" in sys.argv else "interfaz"
    try:
        salud = httpx2.get(DESTINOS["api"] + "/salud", timeout=5).json()
    except (httpx2.HTTPError, ValueError):
        print("La API no responde. Levanta la composición: docker compose up -d --build --wait")
        return 1
    activo = salud.get("modelo_activo", "desconocido")
    print(f"Destino: {destino} · modelo activo: {activo}")
    if activo == "real":
        print("Aviso: con Gemini las respuestas varían y las corridas pueden no repetirse.")
    if activo == "respaldo":
        print("Aviso: atiende el RESPALDO; estas cifras no dicen nada de Gemini.")
    print()
    inicio = time.perf_counter()
    primera = correr(destino=destino)
    imprimir(primera)
    print(f"Duración de la corrida: {time.perf_counter() - inicio:.1f} s")
    if "--dos-veces" in sys.argv:
        segunda = correr(destino=destino)
        if firma(primera) == firma(segunda):
            print("\nSegunda corrida: mismos resultados")
        else:
            print("\nSegunda corrida: RESULTADOS DISTINTOS")
            for a, b in zip(firma(primera), firma(segunda)):
                if a != b:
                    print(f"  {a[0]}: {a[1:]} != {b[1:]}")
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
