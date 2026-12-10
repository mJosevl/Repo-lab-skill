# PROC-10 · Reinicio de los microservicios del Control-M/Server (Configuration Agent)

Contenido de ejemplo escrito para el curso a partir de la práctica de operación y de la documentación oficial de BMC (ver Fuentes). No contiene datos de clientes, servidores ni usuarios reales.

Los microservicios del Control-M/Server incluyen el Configuration Agent (CA), que maneja la comunicación entre el Control-M/Server y el Control-M/EM.

Si no hay microservicios, el Control-M/Server sigue corriendo jobs, pero pierde la comunicación con el EM: en la GUI o en Control-M Web el server aparece desconectado y no se ve el estado real de los jobs.

Sin comunicación, las acciones que el operador hace desde la GUI (relanzar, poner en hold, ordenar) no llegan al server. Por eso hay que restablecerla lo antes posible.

Paso 1. Entra al servidor del Control-M/Server y cámbiate al usuario del server, por ejemplo con su - ctmsrv9. No uses root.

Paso 2. Si se cayeron los microservicios, revisa el estado del CA con show_ca. Si aparece abajo o no responde, sigue con el paso siguiente.

Paso 3. Para reiniciar los microservicios, baja el CA con shut_ca. El mensaje esperado es: Control-M/Server Configuration Agent is down.

Paso 4. Espera unos minutos. Práctica operativa: Control-M tiene un proceso vigilante (watchdog, ctmsca) que vuelve a levantar los servicios caídos.

Paso 5. Si el CA no subió solo, levántalo a mano con start_ca. Vuelve a revisar con show_ca.

Paso 6. Verifica en la GUI o en Control-M Web, en la Configuration Manager (CCM), que el Control-M/Server y sus componentes aparezcan arriba y conectados.

Si después de estos pasos el server sigue desconectado, no repitas el reinicio una y otra vez: escala con tu supervisor y deja evidencia en el ticket.

Fuentes oficiales de BMC: shut_ca https://documents.bmc.com/supportu/9.0.21/en-US/Documentation/Utilities/shut_ca.htm ; start_ca https://documents.bmc.com/supportu/9.0.21/en-US/Documentation/Utilities/start_ca.htm ; ctmsca https://documents.bmc.com/supportu/9.0.21/en-US/Documentation/Utilities/ctmsca_.htm ; utilidades del server https://documents.bmc.com/supportu/9.0.21/en-US/Documentation/Server_Utils.htm
Fuentes oficiales de BMC: shut_ca https://documents.bmc.com/supportu/9.0.21/en-US/Documentation/Utilities/shut_ca.htm ; start_ca https://documents.bmc.com/supportu/9.0.21/en-US/Documentation/Utilities/start_ca.htm ; ctmsca https://documents.bmc.com/supportu/9.0.21/en-US/Documentation/Utilities/ctmsca_.htm ; utilidades del server https://documents.bmc.com/supportu/9.0.21/en-US/Documentation/Server_Utils.htm
