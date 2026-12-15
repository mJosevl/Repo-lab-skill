"""Ejecuta la cadena paso a paso y muestra la forma de lo que pasa entre componentes.

Uso: python diagnostico.py "tu pregunta"
"""
import sys

from modulo_3.bloque_43.servicio import cadena


def forma(valor):
    if isinstance(valor, list):
        claves = sorted({k for e in valor if isinstance(e, dict) for k in e})
        return f"lista de {len(valor)} elemento(s), claves {claves}"
    return f"{type(valor).__name__}: {str(valor)[:45]!r}"


def paso(nombre, funcion, *args):
    try:
        resultado = funcion(*args)
    except Exception as error:
        print(f"FALLA {nombre} -> {type(error).__name__}: {error}")
        raise SystemExit(1)
    print(f"ok    {nombre} -> {forma(resultado)}")
    return resultado


def main(pregunta):
    modelo = cadena.ModeloSimulado()
    fragmentos = paso("recuperar", cadena.recuperar, pregunta)
    limpios = paso("filtrar", cadena.filtrar, fragmentos)
    prompt = paso("construir_prompt", cadena.construir_prompt, pregunta, limpios)
    texto = paso("generar", modelo.generar, prompt)
    paso("empaquetar", cadena.empaquetar, texto, limpios)


if __name__ == "__main__":
    main(" ".join(sys.argv[1:]) or "Se cayeron los microservicios del Control-M/Server, ¿qué hago?")
