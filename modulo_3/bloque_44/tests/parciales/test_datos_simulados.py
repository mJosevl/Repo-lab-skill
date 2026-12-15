"""El corpus y los estados simulados no traen datos reales (riesgo R-11).

nexo_desk trabaja con contenido genérico: sin clientes, IPs ni hosts reales.
"""
import json
import re
from pathlib import Path

SERVICIO = Path(__file__).resolve().parents[2] / "servicio"
IPV4 = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")
# Las versiones de BMC (9.0.21.200) tienen la misma forma: se reconocen por su
# primer número (9 = Control-M 9) y por ir en una ruta de documentación.
VERSION_BMC = re.compile(r"(?:/|version |v)9\.0\.\d+\.\d+")


def textos():
    for carpeta in ("corpus", "estados"):
        for archivo in sorted((SERVICIO / carpeta).glob("*.*")):
            yield archivo, archivo.read_text(encoding="utf-8")


def test_ningun_archivo_trae_direcciones_ip():
    con_ip = [a.name for a, t in textos() if IPV4.search(VERSION_BMC.sub("", t))]
    assert con_ip == []


def test_los_procedimientos_se_declaran_de_ejemplo():
    for archivo in (SERVICIO / "corpus").glob("PROC-*.md"):
        texto = archivo.read_text(encoding="utf-8")
        assert "ejemplo" in texto.lower(), archivo.name


def test_los_estados_solo_usan_hosts_y_agentes_de_demo():
    for archivo in (SERVICIO / "estados").glob("estado_*.json"):
        estado = json.loads(archivo.read_text(encoding="utf-8"))
        nombres = [estado["server"]["nombre"], *(a["nombre"] for a in estado["agentes"])]
        assert all("demo" in n for n in nombres), archivo.name


def test_una_ip_de_verdad_si_se_detectaria():
    assert IPV4.search(VERSION_BMC.sub("", "servidor en 10.20.30.40"))
    assert not IPV4.search(VERSION_BMC.sub("", "ver /9.0.21.200/Documentation"))
