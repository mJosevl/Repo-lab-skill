# PROC-05 · Revisar espacio en disco de un agente

Contenido de ejemplo, escrito para el curso. No corresponde a ningún cliente. Rutas y hosts son inventados.

Un disco lleno hace que los jobs terminen en Not OK sin un error claro, o que el agente no pueda escribir sus logs (sysout). Por eso el espacio se revisa apenas varios jobs del mismo host fallan juntos.

En Linux, Ubuntu y Solaris se usa df -h, que muestra el uso en GB legibles. En AIX se usa df -g, porque df -h no existe en versiones antiguas. La columna a mirar es el porcentaje de uso (Use% o %Used).

Antes de revisar carpetas se confirma con whoami qué usuario está conectado y con pwd en qué directorio se está parado. Así se evita revisar o borrar en la ruta equivocada.

Para saber qué carpeta ocupa el espacio se usa du -sh * dentro del directorio del agente. Las carpetas que más crecen son sysout (salidas de los jobs) y proclog (logs internos del agente).

En Windows el espacio se revisa con PowerShell: Get-PSDrive -PSProvider FileSystem. Muestra el espacio usado y libre de cada unidad.

Revisar el espacio es una consulta sin impacto. Borrar sysout o logs sí tiene impacto: se pierde evidencia de ejecuciones anteriores y requiere aprobación del responsable del ambiente.
