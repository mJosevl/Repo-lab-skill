# PROC-04 · Diagnosticar la comunicación de un agente

Contenido de ejemplo, escrito para el curso. No corresponde a ningún cliente. Hosts y usuarios son inventados.

Desde el host del agente, con el usuario dueño de la instalación, se ejecuta ag_ping. Si responde "Server is alive", el agente llega al servidor de Control-M. Si falla, el problema está en la red, el firewall o el puerto.

Para un diagnóstico completo se ejecuta ag_diag_comm. Muestra el servidor configurado, los puertos de comunicación (server-to-agent y agent-to-server), el estado de los procesos y si el agente está detenido.

Para ver los procesos del agente se ejecuta shagent. En Linux y UNIX deben aparecer p_ctmag (listener), p_ctmat (tracker) y p_ctmar (router). Si falta alguno, el agente no está completo.

Desde el servidor se prueba el sentido inverso con ctmping -HOSTID <agente>, como usuario del Control-M/Server. Si responde "is alive", el server llega al agente. Si el ping desde el agente funciona pero desde el servidor no, revisar el puerto server-to-agent (ver PROC-11).

Ejecutar ag_ping, ag_diag_comm, shagent o ctmping es una consulta sin impacto: un operador junior los puede usar con tranquilidad.
