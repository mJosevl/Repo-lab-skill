"""Elección del modelo y su componente de respaldo (Bloque 41).

En nexo_desk la pieza real existe (Gemini, en rag.py), pero puede faltar:
sin clave en el contenedor, sin cuota o con el proveedor caído. Para ese
caso hay un respaldo que:

- cumple el mismo contrato: generar(prompt) devuelve un texto;
- se activa solo si alguien lo permite (PERMITIR_RESPALDO=1);
- siempre se ve en /salud (modelo_activo);
- tiene condición de retiro escrita en docs/respaldos.md.
"""
from bloque_43.servicio import config
from modulo_3.bloque_43.servicio.cadena import ModeloSimulado
from modulo_3.bloque_43.servicio.errores import ModeloNoDisponible

# El cliente de Gemini está integrado desde el Módulo 2 (rag.py).
# Se pone en False si el cliente se rompe y se está reparando.
CLIENTE_INTEGRADO = True


class ModeloNoListo(ModeloNoDisponible):
    """El modelo pedido no se puede usar, por un motivo que se puede mostrar."""

    def __init__(self, motivo):
        super().__init__(motivo)
        self.motivo = motivo


class ModeloReal:
    """La pieza real: Gemini, con el mismo contrato que el simulado."""

    nombre = "real"

    def __init__(self):
        self._cliente = None

    @staticmethod
    def motivo_no_disponible():
        """Devuelve por qué no se puede usar, o None si se puede. Nunca la clave."""
        if not config.modelo_configurado():
            return "falta GEMINI_API_KEY"
        if not CLIENTE_INTEGRADO:
            return "el cliente de Gemini no esta integrado"
        return None

    def generar(self, prompt):
        motivo = self.motivo_no_disponible()
        if motivo:
            raise ModeloNoListo(motivo)
        if self._cliente is None:
            import os

            from langchain_google_genai import ChatGoogleGenerativeAI

            self._cliente = ChatGoogleGenerativeAI(
                model=os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite"),
                google_api_key=config.clave_modelo(),
                temperature=0,
            )
        from modulo_3.bloque_43.servicio.rag import invocar_con_reintentos, texto_de

        return texto_de(invocar_con_reintentos(self._cliente, prompt))


class ModeloRespaldo(ModeloSimulado):
    """Reemplaza al modelo real mientras no está disponible. Solo cambia el nombre."""

    nombre = "respaldo"


def elegir_modelo():
    """Devuelve el modelo que atiende ahora, o falla a la vista."""
    if config.modelo_pedido() != "real":
        return ModeloSimulado()
    motivo = ModeloReal.motivo_no_disponible()
    if motivo is None:
        return ModeloReal()
    if config.respaldo_permitido():
        return ModeloRespaldo()
    raise ModeloNoListo(motivo)
