# PROC-12 · Revisar la salud del Control-M/Server: procesos, CA y base de datos

Contenido de ejemplo escrito para el curso a partir de la documentación oficial de BMC (ver Fuentes). No contiene datos de clientes, servidores ni usuarios reales.

Todos los comandos de este procedimiento son de consulta: no cambian nada en el ambiente. Reemplazan la opción Check All de ctm_menu, para que un operador junior no tenga que entrar a menús interactivos.

Paso 1. Entra al servidor del Control-M/Server y cámbiate al usuario del server, por ejemplo con su - ctmsrv9. No uses root.

Paso 2. Revisa los procesos del server con shctm. Muestra el PID y el nombre de cada proceso activo. Si la lista sale vacía, el Control-M/Server está abajo: no lo levantes tú, escala.

Paso 3. Revisa el Configuration Agent con show_ca. Si aparece abajo, sigue PROC-10 (reinicio de los microservicios con shut_ca y start_ca).

Paso 4. Revisa la base de datos con ctmdbcheck. Si el mensaje final es "Database is OK", el punto queda OK.

Paso 5. Si ctmdbcheck muestra "WARNING: Database is more than half full" u otro aviso, marca el punto como ALERTA y deja la salida en el ticket.

BMC recomienda correr ctmdbcheck fuera de las horas de mayor carga, porque consulta toda la base de datos.

⚠️ Avisa a tu supervisor ante cualquier ALERTA de este procedimiento. No borres datos ni ejecutes utilidades de mantención de la base de datos por tu cuenta.

Fuentes oficiales de BMC: shctm https://documents.bmc.com/supportu/9.0.21/en-US/Documentation/Utilities/shctm.htm ; show_ca y utilidades del server https://documents.bmc.com/supportu/9.0.21/en-US/Documentation/Server_Utils.htm

Fuentes oficiales de BMC (continuación): ctmdbcheck https://documents.bmc.com/supportu/9.0.21/en-US/Documentation/Utilities/ctmdbcheck.htm
