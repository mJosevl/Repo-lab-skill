# PROC-09 · Revisión diaria de salud del ambiente Control-M (healthcheck)

Contenido de ejemplo escrito para el curso a partir de la práctica de operación y de la documentación oficial de BMC (ver Fuentes). No contiene datos de clientes, servidores ni usuarios reales.

La revisión diaria se hace cada mañana, antes del inicio de la operación, y deja un registro con fecha de cada punto revisado: OK o ALERTA. Cada ALERTA se registra en un ticket con su evidencia y el procedimiento aplicado.

Conectividad: se confirma el acceso remoto al ambiente (VPN si aplica) y que la interfaz gráfica de Control-M abre sin errores en cada ambiente.

Componentes: en la Configuration Manager (CCM) se revisa que el Control-M/Server, el Control-M/EM y sus servicios estén arriba. Por línea de comandos, ccmcli con -cmd details muestra el detalle de cada componente.

Agentes y comunicaciones: en la CCM y en Tools, Communication Status, se revisa que todos los agentes estén Available. Desde la línea de comandos se usa ctm_agstat -LIST "*" (PROC-11). Un agente Unavailable se trata con PROC-02 y PROC-04.

Réplica y contingencia: si el ambiente tiene servidor de contingencia, se revisa en la CCM que la réplica esté sincronizada y que el servidor de contingencia responda.

Procesos del Control-M/Server: con el usuario dueño se ejecuta shctm, show_ca y ctmdbcheck, sin entrar a menús interactivos. El detalle está en PROC-12.

Espacio en disco: en cada servidor se revisa el porcentaje de uso de los filesystems de Control-M con df -h (df -g en AIX). Un filesystem sobre el umbral acordado se trata con PROC-05.

Jobs administrativos: se revisa que los jobs de mantención del día terminaran OK, por ejemplo respaldo de la base de datos, borrado de respaldos antiguos, limpieza de alertas, eliminación de condiciones y respaldo del log. Un job Not OK se trata con PROC-01.

Folders y accesos: se revisa en Planning que los folders en uso estén cargados y que las cuentas de operación del EM y del Server puedan ingresar.

La utilidad Health Check de BMC (ctma_data_collector) no es la revisión diaria: reúne logs y datos del host en un paquete para que Soporte de BMC diagnostique un problema. Se ejecuta solo cuando Soporte lo pide.

Fuentes oficiales de BMC: ccmcli https://documents.bmc.com/supportu/9.0.22/en-US/Documentation/Utilities/ccmcli.htm ; shctm https://documents.bmc.com/supportu/9.0.21/en-US/Documentation/Utilities/shctm.htm

Fuentes oficiales de BMC (continuación): Health Check https://documents.bmc.com/supportu/9.0.21/en-US/Documentation/HCU.htm
