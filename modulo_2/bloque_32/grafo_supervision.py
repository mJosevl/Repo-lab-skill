"""Bloque 32 · Paso 2: punto de supervisión humana para activar una versión de prompt.

proponer -> supervisar (interrupt: muestra huella + diff) -> aplicar (activa o rechaza)

Mejoras sobre el ejemplo de la clase:
  - el interrupt muestra el DIFF, así quien aprueba no relee el prompt entero
  - thread_id único por solicitud (uuid)
  - resolver() verifica que haya algo pendiente Y que la huella sea la que la persona vio
  - solo acepta True/False (resume="no" activaría la versión)
"""
import uuid
from typing import TypedDict

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt

from registro_prompts import NOMBRE, diff_prompts, registro_nexo_desk


class EstadoDespliegue(TypedDict):
    huella_actual: str
    huella_nueva: str
    diff: list[str]
    aprobado: bool
    activa: str


def proponer(estado: EstadoDespliegue):
    print(f"nodo proponer: {estado['huella_actual']} -> {estado['huella_nueva']}")
    return {}


def supervisar(estado: EstadoDespliegue):
    decision = interrupt({
        "motivo": "aprobar nueva versión del prompt de sistema de nexo_desk",
        "huella_actual": estado["huella_actual"],
        "huella_propuesta": estado["huella_nueva"],
        "diff": estado["diff"],
    })
    return {"aprobado": decision}


def aplicar(estado: EstadoDespliegue):
    if estado["aprobado"]:
        print(f"nodo aplicar: versión {estado['huella_nueva']} ACTIVADA")
        return {"activa": estado["huella_nueva"]}
    print(f"nodo aplicar: versión {estado['huella_nueva']} RECHAZADA, sigue {estado['huella_actual']}")
    return {"activa": estado["huella_actual"]}


def construir_app(checkpointer=None):
    grafo = StateGraph(EstadoDespliegue)
    grafo.add_node("proponer", proponer)
    grafo.add_node("supervisar", supervisar)
    grafo.add_node("aplicar", aplicar)
    grafo.add_edge(START, "proponer")
    grafo.add_edge("proponer", "supervisar")
    grafo.add_edge("supervisar", "aplicar")
    grafo.add_edge("aplicar", END)
    return grafo.compile(checkpointer=checkpointer or InMemorySaver())


def nuevo_thread_id(prefijo: str = "prompt") -> str:
    return f"{prefijo}-{uuid.uuid4().hex[:8]}"


def solicitar(app, anterior: dict, nueva: dict) -> dict:
    """Abre una solicitud de aprobación; devuelve su config (con thread_id propio)."""
    config = {"configurable": {"thread_id": nuevo_thread_id()}}
    app.invoke({"huella_actual": anterior["huella"], "huella_nueva": nueva["huella"],
                "diff": diff_prompts(anterior["texto"], nueva["texto"]),
                "aprobado": False, "activa": anterior["huella"]}, config=config)
    return config


def resolver(app, config: dict, aprobar: bool, huella_revisada: str) -> dict:
    if not isinstance(aprobar, bool):
        raise TypeError("aprobar debe ser True o False")
    snapshot = app.get_state(config)
    if not snapshot.next:
        raise ValueError("este thread_id no tiene ninguna aprobación pendiente")
    if snapshot.values["huella_nueva"] != huella_revisada:
        raise ValueError("la versión pendiente no es la que se revisó")
    return app.invoke(Command(resume=aprobar), config=config)


if __name__ == "__main__":
    registro = registro_nexo_desk()
    v2, v3 = registro.versiones[-2:]
    app = construir_app()

    print("== Solicitud 1: queda pendiente ==")
    config1 = solicitar(app, v2, v3)
    pendiente = app.get_state(config1)
    print("tiene __interrupt__:", bool(pendiente.interrupts))
    valor = pendiente.interrupts[0].value
    print("pendiente:", valor["motivo"], "|", valor["huella_actual"], "->", valor["huella_propuesta"])
    print("diff que ve quien aprueba:", " ".join(l for l in valor["diff"] if l.startswith("+") and l != "+++ version_nueva"))

    print("\n== Aprobación ==")
    final = resolver(app, config1, True, huella_revisada=v3["huella"])
    print("activa:", final["activa"])

    print("\n== Solicitud 2 (otro thread_id): rechazo ==")
    config2 = solicitar(app, v2, v3)
    final = resolver(app, config2, False, huella_revisada=v3["huella"])
    print("activa:", final["activa"])

    print("\n== Intento de aprobar otra vez la solicitud 1 ==")
    try:
        resolver(app, config1, True, huella_revisada=v3["huella"])
    except ValueError as e:
        print("ValueError:", e)