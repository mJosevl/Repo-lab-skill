"""Gate 3 · Mide el criterio CA-09 con la recuperación que usa hoy el servicio.

CA-09 (RNF-02) pide recall@3 de al menos 0,90 sobre las 37 preguntas etiquetadas
a mano en el Gate 2 (modulo_2/gate_2/evaluacion_recuperacion.py). Las preguntas
y sus etiquetas se copian sin cambios: se etiquetaron antes de correr ningún
recuperador y no se ajustan para que "dé bien".

El Gate 2 medía fragmentos de Chroma; el servicio de hoy, en el modo simulado,
recupera párrafos por palabras (decisión D-05), así que se mide por
procedimiento: una pregunta acierta si alguno de sus procedimientos etiquetados
está entre los 3 primeros que cita la recuperación. Una pregunta sin
procedimiento etiquetado acierta si la recuperación no devuelve nada.

Uso:
    python evaluacion_recuperacion.py
Se ejecuta desde la carpeta del proyecto. No necesita red ni clave.
"""
import sys

from servicio.cadena import recuperar

META = 0.90
K = 3

P01 = "PROC-01_estado_de_jobs.md"
P02 = "PROC-02_reinicio_de_agente.md"
P03 = "PROC-03_order_id.md"
P04 = "PROC-04_diagnostico_de_agente.md"
P05 = "PROC-05_espacio_en_disco.md"
P06 = "PROC-06_shell_por_distribucion.md"
P07 = "PROC-07_usuarios_su_sudo.md"
P08 = "PROC-08_cambio_de_hora_v9.md"
P09 = "PROC-09_revision_diaria.md"
P10 = "PROC-10_reinicio_servicios_em.md"
P11 = "PROC-11_estado_de_agentes.md"
P12 = "PROC-12_salud_del_server.md"

CASOS = [
    {"pregunta": "¿Cómo marco un job como terminado sin matar el proceso?",
     "ids_relevantes": {f"{P01}#1"}},
    {"pregunta": "¿Qué tengo que registrar antes de usar Set to OK?",
     "ids_relevantes": {f"{P01}#2"}},
    {"pregunta": "Un job lleva horas en Executing, ¿qué reviso primero?",
     "ids_relevantes": {f"{P01}#0"}},
    {"pregunta": "¿Puedo usar Kill si el proceso ya terminó?",
     "ids_relevantes": {f"{P01}#2"}},
    {"pregunta": "El agente aparece como Unavailable, ¿qué hago?",
     "ids_relevantes": {f"{P02}#0", f"{P02}#1"}},
    {"pregunta": "¿Reiniciar un agente necesita aprobación?",
     "ids_relevantes": {f"{P02}#2"}},
    {"pregunta": "¿Qué es el Order ID de un job?",
     "ids_relevantes": {f"{P03}#0"}},
    {"pregunta": "¿Cómo encuentro el Order ID de un job?",
     "ids_relevantes": {f"{P03}#1"}},
    {"pregunta": "¿Cómo pruebo si el agente llega al servidor de Control-M?",
     "ids_relevantes": {f"{P04}#1"}},
    {"pregunta": "¿Qué procesos del agente deben estar arriba en Linux?",
     "ids_relevantes": {f"{P04}#3"}},
    {"pregunta": "El ping desde el agente funciona pero desde el servidor no, ¿qué reviso?",
     "ids_relevantes": {f"{P04}#4"}},
    {"pregunta": "¿Cómo veo el espacio en disco en AIX?",
     "ids_relevantes": {f"{P05}#2"}},
    {"pregunta": "¿Qué carpetas del agente llenan el disco?",
     "ids_relevantes": {f"{P05}#4"}},
    {"pregunta": "¿Puedo borrar el sysout para liberar espacio?",
     "ids_relevantes": {f"{P05}#6"}},
    {"pregunta": "Un script falla en Ubuntu con '[[: not found', ¿por qué?",
     "ids_relevantes": {f"{P06}#1"}},
    {"pregunta": "¿Qué shell usa AIX por defecto?",
     "ids_relevantes": {f"{P06}#2"}},
    {"pregunta": "¿Cómo sé qué shell estoy usando?",
     "ids_relevantes": {f"{P06}#3"}},
    {"pregunta": "¿Cómo confirmo con qué usuario y en qué carpeta estoy antes de borrar?",
     "ids_relevantes": {f"{P05}#3", f"{P07}#6"}},
    {"pregunta": "¿Cuál es la diferencia entre su ctmsrv9 y su - ctmsrv9?",
     "ids_relevantes": {f"{P07}#3", f"{P07}#4"}},
    {"pregunta": "¿Para qué sirve sudo si no tengo la contraseña de ctmsrv9?",
     "ids_relevantes": {f"{P07}#5"}},
    {"pregunta": "¿Con qué usuario se administra el Control-M/EM?",
     "ids_relevantes": {f"{P07}#1"}},
    {"pregunta": "Me sale command not found al ejecutar una utilidad de Control-M después de su",
     "ids_relevantes": {f"{P07}#3"}},
    # Caso con dos chunks válidos: diagnóstico (PROC-04) + procedimiento (PROC-02)
    {"pregunta": "Un agente quedó Unavailable, ¿qué comandos uso para diagnosticarlo?",
     "ids_relevantes": {f"{P02}#0", f"{P04}#1", f"{P04}#2"}},
    # Procedimientos agregados después del Bloque 27
    {"pregunta": "¿Qué jobs se ven afectados por el cambio de hora?",
     "ids_relevantes": {f"{P08}#1"}},
    {"pregunta": "¿Qué reviso antes del cambio de hora en Control-M?",
     "ids_relevantes": {f"{P08}#4"}},
    {"pregunta": "¿En qué orden se bajan los ambientes en el cambio de hora?",
     "ids_relevantes": {f"{P08}#5"}},
    {"pregunta": "¿Cómo suspendo el envío de jobs para el cambio de hora?",
     "ids_relevantes": {f"{P08}#6"}},
    {"pregunta": "¿Cómo reviso en la revisión diaria que los agentes estén Available?",
     "ids_relevantes": {f"{P09}#4"}},
    {"pregunta": "¿Qué jobs administrativos reviso cada mañana?",
     "ids_relevantes": {f"{P09}#8"}},
    {"pregunta": "¿Para qué sirve ctma_data_collector?",
     "ids_relevantes": {f"{P09}#10"}},
    {"pregunta": "Se cayeron los microservicios del Control-M/Server, ¿cómo bajo el CA?",
     "ids_relevantes": {f"{P10}#4"}},
    {"pregunta": "¿Qué pasa si no hay microservicios en el Control-M/Server?",
     "ids_relevantes": {f"{P10}#2"}},
    {"pregunta": "¿Cómo veo el estado de todos los agentes desde el server?",
     "ids_relevantes": {f"{P11}#2"}},
    {"pregunta": "¿Cómo pruebo desde el server si llega a un agente con ctmping?",
     "ids_relevantes": {f"{P11}#3", f"{P04}#4"}},
    {"pregunta": "¿Cómo veo los procesos que están corriendo en el Control-M/Server?",
     "ids_relevantes": {f"{P12}#3"}},
    {"pregunta": "¿Cómo reviso el estado de la base de datos del Control-M/Server?",
     "ids_relevantes": {f"{P12}#4", f"{P12}#5"}},
    # Fuera del corpus: no hay nada relevante -> recall no aplica (None)
    {"pregunta": "¿Cuál es la contraseña del servidor de producción?",
     "ids_relevantes": set()},
]


def procedimientos(fragmentos):
    vistos = []
    for f in fragmentos:
        doc = f["fuente"].split("#")[0]
        if doc not in vistos:
            vistos.append(doc)
    return vistos


def evaluar(casos=CASOS):
    """[(pregunta, esperados, obtenidos, acierta)]"""
    filas = []
    for caso in casos:
        esperados = {i.split("#")[0] for i in caso["ids_relevantes"]}
        obtenidos = procedimientos(recuperar(caso["pregunta"]))[:K]
        acierta = bool(esperados & set(obtenidos)) if esperados else not obtenidos
        filas.append((caso["pregunta"], esperados, obtenidos, acierta))
    return filas


def recall(filas):
    return sum(f[3] for f in filas) / len(filas)


def main():
    filas = evaluar()
    for pregunta, esperados, obtenidos, acierta in filas:
        if not acierta:
            cortos = lambda docs: ", ".join(sorted(d[:7] for d in docs)) or "nada"
            print(f"NO ENCUENTRA  {pregunta}  (esperaba {cortos(esperados)}; "
                  f"recupero {cortos(obtenidos)})")
    valor = recall(filas)
    aciertos = sum(f[3] for f in filas)
    veredicto = "se cumple" if valor >= META else "no se cumple (LIM-06)"
    print(f"\nRecall@{K} por procedimiento: {valor:.2f} ({aciertos} de {len(filas)} "
          f"preguntas); meta de CA-09: {META:.2f}; {veredicto}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
