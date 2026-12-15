"""Muestra la respuesta del servicio a una peticion, sin red.

Uso:
    python mirar.py GET /procedimientos/PROC-10
    python mirar.py POST /revision estado=estado_ca_caido
    python mirar.py POST /consultas pregunta="Se cayeron los microservicios"

El cuerpo se escribe como campo=valor, sin comillas dobles dentro: así
funciona igual en PowerShell, que se las come a los programas externos.
Admite escapes como \\u0301 en el valor.
"""

import json
import sys

from fastapi.testclient import TestClient

from modulo_3.bloque_43.servicio.main import app


def cuerpo_de(argumentos):
    if not argumentos:
        return None
    texto = " ".join(argumentos)
    if texto.lstrip().startswith("{"):
        return json.loads(texto)
    campo, _, valor = texto.partition("=")
    return {campo: valor.encode().decode("unicode_escape").encode("latin-1").decode("utf-8")}


def main(argumentos):
    if len(argumentos) < 2:
        print(__doc__)
        return 2
    metodo, ruta = argumentos[0].upper(), argumentos[1]
    r = TestClient(app).request(metodo, ruta, json=cuerpo_de(argumentos[2:]))
    print(f"estado {r.status_code}")
    print(json.dumps(r.json(), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
