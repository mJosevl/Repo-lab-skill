"""Gate 2 · Punto de supervisión humana sobre las acciones de mayor riesgo de nexo_desk.

Un mismo grafo (interrupt + Command) cubre dos acciones:
    relanzar_job     acción de MAYOR riesgo del sistema (matriz de riesgos, Bloque 32)
    activar_prompt   activar una nueva versión del prompt de sistema (Bloque 32)

La ejecución es SIMULADA: nexo_desk no se conecta a un Control-M real.
"""
import uuid
from typing import TypedDict

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt

ACCIONES = {"relanzar_job", "set_to_ok", "reiniciar_agente", "activar_prompt"}


class EstadoAccion(TypedDict):
    accion: str
    objetivo: str        # job, agente o huella de prompt
    motivo: str
    aprobado: bool
    resultado: str


def proponer(estado: EstadoAccion):
    if estado["accion"] not in ACCIONES:
        raise ValueError(f"acción desconocida: {estado['accion']}")
    print(f"propuesta: {estado['accion']} sobre {estado['objetivo']} ({estado['motivo']})")
    return {}


def supervisar(estado: EstadoAccion):
    decision = interrupt({"motivo": f"aprobar {estado['accion']}", "objetivo": estado["objetivo"],
                          "justificacion": estado["motivo"]})
    return {"aprobado": decision}


def ejecutar(estado: EstadoAccion):
    if estado["aprobado"]:
        resultado = f"{estado['accion']} ejecutado sobre {estado['objetivo']} (simulado)"
    else:
        resultado = f"{estado['accion']} RECHAZADO; {estado['objetivo']} sin cambios"
    print(resultado)
    return {"resultado": resultado}


def construir_app(checkpointer=None):
    grafo = StateGraph(EstadoAccion)
    grafo.add_node("proponer", proponer)
    grafo.add_node("supervisar", supervisar)
    grafo.add_node("ejecutar", ejecutar)
    grafo.add_edge(START, "proponer")
    grafo.add_edge("proponer", "supervisar")
    grafo.add_edge("supervisar", "ejecutar")
    grafo.add_edge("ejecutar", END)
    return grafo.compile(checkpointer=checkpointer or InMemorySaver())


def solicitar(app, accion: str, objetivo: str, motivo: str) -> tuple[dict, dict]:
    """Abre una solicitud con thread_id propio. Devuelve (config, resultado con __interrupt__)."""
    config = {"configurable": {"thread_id": f"{accion}-{uuid.uuid4().hex[:8]}"}}
    pausado = app.invoke({"accion": accion, "objetivo": objetivo, "motivo": motivo,
                          "aprobado": False, "resultado": "pendiente"}, config=config)
    return config, pausado


def resolver(app, config: dict, aprobar: bool, objetivo_revisado: str) -> dict:
    if not isinstance(aprobar, bool):
        raise TypeError("aprobar debe ser True o False")
    snapshot = app.get_state(config)
    if not snapshot.next:
        raise ValueError("esta solicitud no tiene ninguna aprobación pendiente")
    if snapshot.values["objetivo"] != objetivo_revisado:
        raise ValueError("lo pendiente no es lo que se revisó")
    return app.invoke(Command(resume=aprobar), config=config)


if __name__ == "__main__":
    app = construir_app()

    print("== Acción de mayor riesgo: relanzar un job ==")
    config, pausado = solicitar(app, "relanzar_job", "JOB_FACTURACION", "terminó Not OK con código 1")
    print("__interrupt__ presente:", "__interrupt__" in pausado)
    print("pendiente:", pausado["__interrupt__"][0].value)
    print("final:", resolver(app, config, True, "JOB_FACTURACION")["resultado"])

    print("\n== Rechazo (otra solicitud) ==")
    config2, _ = solicitar(app, "set_to_ok", "JOB_CARGA", "el proceso ya terminó en el servidor")
    print("final:", resolver(app, config2, False, "JOB_CARGA")["resultado"])

    print("\n== Activar versión de prompt ==")
    from registro_prompts import NOMBRE, registro_nexo_desk
    huella = registro_nexo_desk().ultima(NOMBRE)["huella"]
    config3, _ = solicitar(app, "activar_prompt", huella, "anti-inyección + aprobación (Bloque 31)")
    print("final:", resolver(app, config3, True, huella)["resultado"])

    print("\n== Aprobar dos veces la misma solicitud ==")
    try:
        resolver(app, config, True, "JOB_FACTURACION")
    except ValueError as e:
        print("ValueError:", e)