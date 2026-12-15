# PROC-11 · Revisar el estado de los agentes desde el Control-M/Server

Contenido de ejemplo escrito para el curso a partir de la documentación oficial de BMC (ver Fuentes). No contiene datos de clientes, servidores ni usuarios reales. Agentes y hosts son inventados.

Todos los comandos de este procedimiento son de consulta: no cambian nada en el ambiente. Un operador junior los puede usar sin entrar a la consola, a ctm_menu ni a root_menu.

Paso 1. Entra al servidor del Control-M/Server y cámbiate al usuario del server, por ejemplo con su - ctmsrv9. No uses root.

Paso 2. Lista el estado de todos los agentes: ctm_agstat -LIST "*". Cada agente aparece como Available, Unavailable o Disabled.

Paso 3. Si un agente aparece Unavailable, prueba la comunicación: ctmping -HOSTID <agente>. Si responde "Agent: <agente> is alive", el server llega al agente.

Paso 4. Si ctmping falla, genera el reporte de conexión: ctm_diag_comm <agente>. Guarda la salida en el ticket como evidencia.

Paso 5. Con el reporte en el ticket, sigue PROC-04 desde el lado del agente (ag_ping, ag_diag_comm) y PROC-02 si hay que reiniciarlo.

⚠️ Avisa a tu supervisor. ctm_agstat también tiene la opción -UPDATE, que cambia el estado de un agente (por ejemplo a DISABLED). No la uses: un agente Disabled deja de recibir jobs.

Paso 6. Si después de estos pasos el agente sigue Unavailable, no repitas las pruebas una y otra vez: escala con tu supervisor y deja la evidencia en el ticket.

Fuentes oficiales de BMC: ctm_agstat https://documents.bmc.com/supportu/9.0.21/en-US/Documentation/Utilities/ctm_agstat.htm ; ctmping https://documents.bmc.com/supportu/9.0.21/en-US/Documentation/Utilities/ctmping.htm

Fuentes oficiales de BMC (continuación): ctm_diag_comm https://documents.bmc.com/supportu/9.0.21/en-US/Documentation/Utilities/ctm_diag_comm.htm
