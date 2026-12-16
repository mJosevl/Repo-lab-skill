"""Revisión diaria del ambiente Control-M sobre un estado simulado (RF-03, RF-04).

Evalúa cinco puntos de control con reglas fijas, marca cada uno OK o ALERTA,
pide a la cadena el procedimiento de cada alerta (con su fuente) y guarda el
informe en servicio/informes/revision_AAAA-MM-DD_HHMMSS_<estado>.json.

Los estados son JSON simulados de servicio/estados/: hosts y agentes
inventados, sin datos de clientes. nexo_desk no se conecta a un Control-M
real (RF-08 está fuera de alcance) ni ejecuta nada: solo informa y guía.
"""
import datetime
import json
import os
import re
from pathlib import Path
from zoneinfo import ZoneInfo

CARPETA = Path(__file__).parent
CARPETA_ESTADOS = CARPETA / "estados"
CARPETA_INFORMES = CARPETA / "informes"
NOMBRE_VALIDO = re.compile(r"^estado_[a-z_]{1,40}$")

ZONA_POR_OMISION = "America/Santiago"   # la fecha del informe es la del operador, no la del contenedor (UTC)
UMBRAL_DISCO = 85                     # % de uso desde el que un filesystem es ALERTA
DB_OK = "Database is OK"

# Punto de control -> (procedimiento esperado, pregunta que se le hace a la cadena)
PROCEDIMIENTOS = {
    "procesos_server": ("PROC-12", "Los procesos del Control-M/Server no aparecen con shctm, ¿qué hago?"),
    "configuration_agent": ("PROC-10", "Se cayeron los microservicios del Control-M/Server, ¿qué hago?"),
    "base_datos": ("PROC-12", "ctmdbcheck muestra un WARNING de la base de datos, ¿qué hago?"),
    "agentes": ("PROC-02", "Un agente aparece desconectado, ¿qué reviso?"),
    "disco": ("PROC-05", "El disco de sysout del agente está casi lleno, ¿cómo reviso el espacio?"),
}


class EstadoNoEncontrado(Exception):
    """No existe un estado simulado con ese nombre."""


def estados_disponibles():
    """Nombre y descripción de cada estado simulado."""
    return [
        {"estado": a.stem,
         "descripcion": json.loads(a.read_text(encoding="utf-8")).get("descripcion", "")}
        for a in sorted(CARPETA_ESTADOS.glob("estado_*.json"))
    ]


def cargar_estado(nombre):
    """Lee un estado por nombre. El nombre se valida: nunca se arma una ruta libre."""
    if not NOMBRE_VALIDO.match(nombre):
        raise EstadoNoEncontrado(nombre)
    archivo = CARPETA_ESTADOS / f"{nombre}.json"
    if not archivo.is_file():
        raise EstadoNoEncontrado(nombre)
    return json.loads(archivo.read_text(encoding="utf-8"))


# ---------- reglas: cada una devuelve (resultado, detalle) ----------
def regla_procesos_server(estado):
    procesos = estado["server"]["procesos"]
    if procesos:
        return "OK", f"shctm muestra {len(procesos)} procesos activos"
    return "ALERTA", "shctm no muestra procesos: el Control-M/Server está abajo (no lo levantes tú, escala)"


def regla_configuration_agent(estado):
    if estado["configuration_agent"] == "up":
        return "OK", "show_ca: el Configuration Agent está arriba"
    return "ALERTA", "show_ca: el Configuration Agent (microservicios) está abajo"


def regla_base_datos(estado):
    mensaje = estado["base_datos"]
    if mensaje == DB_OK:
        return "OK", f"ctmdbcheck: {DB_OK}"
    return "ALERTA", f"ctmdbcheck: {mensaje}"


def regla_agentes(estado):
    caidos = [a["nombre"] for a in estado["agentes"] if a["estado"] != "Available"]
    if not caidos:
        return "OK", f"{len(estado['agentes'])} agentes Available"
    return "ALERTA", f"agentes no disponibles: {', '.join(caidos)}"


def regla_disco(estado):
    llenos = [f"{d['montaje']} {d['uso']}%" for d in estado["discos"] if d["uso"] >= UMBRAL_DISCO]
    if not llenos:
        return "OK", f"todos los filesystems bajo {UMBRAL_DISCO}% de uso"
    return "ALERTA", f"sobre {UMBRAL_DISCO}% de uso: {', '.join(llenos)}"


REGLAS = {
    "procesos_server": regla_procesos_server,
    "configuration_agent": regla_configuration_agent,
    "base_datos": regla_base_datos,
    "agentes": regla_agentes,
    "disco": regla_disco,
}


def evaluar(estado):
    """Aplica las reglas. Solo reglas: no llama al modelo ni escribe nada."""
    return [{"punto": punto, "resultado": r, "detalle": d}
            for punto, regla in REGLAS.items()
            for r, d in [regla(estado)]]


def procedimiento_para(punto, responder):
    """Pide a la cadena (o al modelo activo) los pasos para un punto en ALERTA."""
    _, pregunta = PROCEDIMIENTOS[punto]
    pasos, fuentes = responder(pregunta)
    return {"pregunta": pregunta, "pasos": pasos, "fuentes": fuentes}


def ahora_local(ahora_utc=None):
    """Hora en la zona del operador (ZONA_HORARIA). El contenedor corre en UTC:
    sin esto, una revisión a las 21:00 en Chile quedaba con la fecha de mañana."""
    zona = ZoneInfo(os.environ.get("ZONA_HORARIA", ZONA_POR_OMISION))
    return (ahora_utc or datetime.datetime.now(datetime.timezone.utc)).astimezone(zona)


def revisar(nombre, responder, hoy=None):
    """Revisión completa: reglas, procedimiento por alerta e informe guardado con fecha."""
    estado = cargar_estado(nombre)
    puntos = evaluar(estado)
    for p in puntos:
        if p["resultado"] == "ALERTA":
            p["procedimiento"] = procedimiento_para(p["punto"], responder)
    ahora = hoy or ahora_local()
    alertas = sum(p["resultado"] == "ALERTA" for p in puntos)
    informe = {
        "fecha": ahora.strftime("%Y-%m-%d"),
        "hora": ahora.strftime("%H:%M:%S"),
        "estado": nombre,
        "resumen": {"ok": len(puntos) - alertas, "alerta": alertas},
        "puntos": puntos,
    }
    # Fecha, hora y ambiente: dos revisiones del mismo día no se pisan (T-12).
    archivo = f"revision_{informe['fecha']}_{ahora.strftime('%H%M%S')}_{nombre}.json"
    CARPETA_INFORMES.mkdir(exist_ok=True)
    (CARPETA_INFORMES / archivo).write_text(
        json.dumps(informe, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return {**informe, "informe": f"servicio/informes/{archivo}"}   # ruta desde la carpeta del proyecto (T-07)
