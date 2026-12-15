import pytest

from modulo_3.bloque_43.servicio import cadena
from bloque_43.servicio.contratos import ContratoIncumplido, Fragmento, exigir


class ModeloQueDevuelveUnObjeto:
    def generar(self, prompt):
        return {"respuesta": "1. Baja el CA."}


def test_un_fragmento_correcto_cumple_el_contrato():
    exigir(list[Fragmento], [{"fuente": "PROC-10#4", "texto": "Baja el CA."}], "recuperar")


def test_un_campo_con_otro_nombre_nombra_al_componente():
    with pytest.raises(ContratoIncumplido) as error:
        exigir(list[Fragmento], [{"fuente": "PROC-10#4", "contenido": "x"}], "recuperar")
    mensaje = str(error.value)
    assert mensaje.startswith("recuperar no cumple su contrato")
    assert "0.texto: Field required" in mensaje
    assert "0.contenido: Extra inputs are not permitted" in mensaje


def test_el_mensaje_no_incluye_el_contenido_recibido():
    with pytest.raises(ContratoIncumplido) as error:
        exigir(list[Fragmento], [{"fuente": "PROC-10#4", "contenido": "SECRETO"}], "recuperar")
    assert "SECRETO" not in str(error.value)


def test_la_cadena_rechaza_un_recuperador_con_otro_contrato(monkeypatch):
    monkeypatch.setattr(cadena, "recuperar", lambda pregunta: [{"contenido": "x"}])
    with pytest.raises(ContratoIncumplido) as error:
        cadena.ejecutar("Se cayeron los microservicios")
    assert "recuperar" in str(error.value)


def test_la_cadena_rechaza_un_modelo_que_devuelve_un_objeto():
    with pytest.raises(ContratoIncumplido) as error:
        cadena.ejecutar("Se cayeron los microservicios del Control-M/Server",
                        modelo=ModeloQueDevuelveUnObjeto())
    assert "generar" in str(error.value)
