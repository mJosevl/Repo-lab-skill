"""Pruebas del detector de fundamentación: lo que ve y lo que no ve."""
from bloque_43.servicio.fundamentacion import problemas_de_respaldo

SIN_INFO = "No tengo ese procedimiento en mis documentos. Escala el caso con tu supervisor."
CA = [
    {"fuente": "PROC-10_reinicio_servicios_em.md#4",
     "texto": "Para reiniciar los microservicios, baja el CA con shut_ca. Si aparece abajo, sigue PROC-12."},
    {"fuente": "PROC-10_reinicio_servicios_em.md#5",
     "texto": "Espera unos minutos. Si el CA no subió solo, levántalo con start_ca."},
]


def codigos(respuesta, fragmentos=CA):
    return [c for c, _ in problemas_de_respaldo(respuesta, fragmentos, SIN_INFO)]


def test_copiar_los_fragmentos_numerados_no_tiene_problemas():
    respuesta = "1. Para reiniciar los microservicios, baja el CA con shut_ca.\n2. Espera unos minutos."
    assert codigos(respuesta) == []


def test_los_numeros_de_paso_no_cuentan_como_cifras():
    assert codigos("1. Baja el CA con shut_ca.\n2. Levántalo con start_ca.") == []


def test_una_cifra_que_no_esta_en_el_apoyo_se_detecta():
    assert codigos("1. Baja el CA con shut_ca y espera 30 minutos.") == ["cifra_inventada"]


def test_un_documento_que_no_se_recupero_se_detecta():
    assert codigos("Baja el CA con shut_ca, segun manual_bmc_2025.pdf.") == ["fuente_inventada"]


def test_un_proc_que_no_se_recupero_ni_se_menciona_se_detecta():
    assert codigos("Baja el CA con shut_ca y luego sigue PROC-15.") == ["fuente_inventada"]


def test_un_proc_que_el_fragmento_menciona_no_es_inventado():
    assert codigos("Si aparece abajo, sigue PROC-12.") == []


def test_un_comando_que_el_procedimiento_no_trae_se_detecta():
    assert codigos("Ejecuta ctm_restart_all para reiniciar los microservicios.") == ["comando_inventado"]


def test_responder_sin_fragmentos_se_detecta():
    assert codigos("Abre el panel de control y agrega la impresora.", []) == ["sin_respaldo"]


def test_admitir_que_no_hay_procedimiento_es_correcto():
    assert codigos(SIN_INFO, []) == []


def test_contrato_cada_problema_es_codigo_y_detalle_de_texto():
    problemas = problemas_de_respaldo("Sí, espera 45 minutos con ctm_x.", [], SIN_INFO)
    assert problemas
    for problema in problemas:
        assert len(problema) == 2 and all(isinstance(p, str) for p in problema)


def test_limite_no_ve_una_cifra_escrita_con_letras():
    assert codigos("Baja el CA con shut_ca y espera diez minutos.") == []


def test_limite_no_ve_una_afirmacion_agregada():
    assert codigos("Baja el CA con shut_ca; no hace falta avisar al supervisor.") == []
