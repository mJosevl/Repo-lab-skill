"""Configuración leída del entorno. Nada se lee al importar.

- GEMINI_API_KEY es un secreto: sin valor por omisión, nunca se escribe ni se registra.
- ENTORNO es configuración: tiene valor por omisión y se puede mostrar.
"""
import os


class ConfiguracionIncompleta(Exception):
    """Falta una variable de entorno obligatoria."""


def entorno():
    """Dato de configuracion: no es secreto, tiene valor por omision."""
    return os.environ.get("ENTORNO", "desarrollo")


def modelo_configurado():
    """Dice si hay clave, nunca cuál es."""
    return bool(os.environ.get("GEMINI_API_KEY"))


def clave_modelo():
    """Devuelve la clave solo cuando se necesita, nunca al importar."""
    clave = os.environ.get("GEMINI_API_KEY")
    if not clave:
        raise ConfiguracionIncompleta("Falta la variable de entorno GEMINI_API_KEY.")
    return clave


def modelo_pedido():
    """Qué modelo se quiere usar: "simulado" (por omisión) o "real" (Gemini)."""
    return os.environ.get("MODELO", "simulado")


def respaldo_permitido():
    """El respaldo solo se activa si alguien lo permite a propósito."""
    return os.environ.get("PERMITIR_RESPALDO", "0") == "1"
