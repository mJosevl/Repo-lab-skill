# PROC-11 · Reportes de Control-M (Reporting)

Contenido de ejemplo escrito para el curso a partir de la práctica de operación y de la documentación oficial de BMC (ver Fuentes). No contiene datos de clientes ni reportes reales.

En Control-M 9.0.21 los reportes definidos en Control-M Reports se generan desde la línea de comandos de la Automation API, con ctm reporting report::get. La Automation API debe estar instalada.

Sintaxis: ctm reporting report::get <nombre del reporte> [pdf|excel|csv] [-o <archivo de salida>] [-f <archivo de configuración>]. El formato por defecto es CSV. Para un reporte compartido el nombre se escribe como shared:<nombre>.

Ejemplo: ctm reporting report::get shared:Alertas pdf -o /tmp/alertas.pdf genera el reporte compartido Alertas en PDF. Si el archivo de salida ya existe, se sobrescribe.

Para generarlo de forma periódica se define un job de tipo OS que ejecuta ese comando. El comando es sincrónico; el Reporting Service de la Automation API ofrece una forma asincrónica.

Los jobs antiguos de Reporting Facility que ejecutan EMReportcli.exe, o los job type Control-M Report anteriores, ya no se pueden ejecutar en Control-M 9.0.21: se pueden ver, pero hay que migrarlos a ctm reporting report::get.

Fuentes oficiales de BMC: Reports Job Definition https://documents.bmc.com/supportu/9.0.21/en-US/Documentation/Control-M_Reports_Job_Definition.htm

Fuentes oficiales de BMC (continuación): Reporting Service https://documents.bmc.com/supportu/API/9.0.22/9.0.22.000/en-US/Documentation/API_Services_ReportingService.htm
