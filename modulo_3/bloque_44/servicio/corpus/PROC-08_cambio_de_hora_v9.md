# PROC-08 · Cambio de hora (horario de verano o invierno) en Control-M 9

Contenido de ejemplo escrito para el curso a partir de la práctica de operación y de la documentación oficial de BMC (ver Fuentes). No contiene datos de clientes, servidores ni jobs reales.

El cambio de hora ocurre dos veces al año. Si no se controla, los jobs con ventana From/To dentro de la hora afectada pueden no ejecutarse, los jobs cíclicos se desplazan una hora, puede correr un segundo New Day y los shouts de esa hora pueden repetirse.

La hora afectada depende del país. La documentación de BMC usa como ejemplo la ventana de 01:00 a 03:00 de la madrugada; en Chile el cambio ocurre a medianoche. Antes de planificar se confirma la fecha y la hora oficial del cambio.

Días antes: si hay jobs o carpetas con zona horaria propia, se revisa el archivo TimeZone.dat, porque BMC indica que las fechas del horario de verano cambian cada año. También se listan los jobs y el New Day que caen en la hora afectada.

Antes del cambio se deja evidencia del estado de los jobs y se revisa que la base de datos, el Control-M/Server y los agentes estén arriba, con shctm, show_ca, ctmdbcheck y ctm_agstat -LIST "*" (PROC-11 y PROC-12). También se revisa el estado del Control-M/EM.

Orden de ambientes: primero desarrollo y QA, al final producción y contingencia. La subida se hace en orden inverso: producción primero, después QA y desarrollo.

Suspender el procesamiento: con el usuario dueño del Control-M/Server se ejecuta ctmsuspend -s. Detiene el envío y el post-proceso de jobs, pero mantiene la comunicación con el Control-M/EM.

Bajada de servicios: se detienen el Control-M/EM, el Control-M/Server (shut_ctm) y el Configuration Agent (shut_ca), incluida la contingencia. En cada servidor se registra la hora del sistema antes del cambio con el comando date.

Se aplica el cambio de hora en el sistema operativo de cada servidor, normalmente a cargo del equipo de infraestructura, y se valida con date que todos los servidores tomaron la nueva hora.

Subida de servicios: se inician el Control-M/Server (start_ctm), el Configuration Agent (start_ca) y el Control-M/EM. Se valida con Check All que todos los componentes quedaron arriba.

Antes de reanudar se deja evidencia del estado de los jobs. Luego se ejecuta ctmsuspend -r, empezando por producción y siguiendo con QA y desarrollo.

Después del cambio se revisan los jobs de la hora afectada: ventanas From/To que no corrieron, cíclicos desplazados y un posible segundo New Day, que requiere intervención manual. El log puede mostrar horas fuera de orden.

Suspender, bajar servicios y relanzar jobs son acciones de impacto: requieren aprobación del responsable del ambiente, una ventana de mantención comunicada y registro de cada evidencia en el ticket.

Fuentes oficiales de BMC (Control-M 9.0.21 y 9.0.22): Time Zones https://documents.bmc.com/supportu/9.0.21.200/en-US/Documentation/Time_Zone.htm ; ctmsuspend https://documents.bmc.com/supportu/9.0.21/en-US/Documentation/Utilities/ctmsuspend.htm

Fuentes oficiales de BMC (continuación): shut_ctm https://documents.bmc.com/supportu/9.0.22/en-US/Documentation/Utilities/shut_ctm.htm ; shut_ca https://documents.bmc.com/supportu/9.0.21/en-US/Documentation/Utilities/shut_ca.htm

Fuentes oficiales de BMC (continuación): start_ca https://documents.bmc.com/supportu/9.0.21/en-US/Documentation/Utilities/start_ca.htm ; shctm https://documents.bmc.com/supportu/9.0.21/en-US/Documentation/Utilities/shctm.htm
