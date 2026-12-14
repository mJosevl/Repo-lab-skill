# PROC-06 · La shell según la distribución

Contenido de ejemplo, escrito para el curso. No corresponde a ningún cliente.

Un job que funciona en un host puede fallar en otro solo porque la shell es distinta. Las sintaxis de bash (arreglos, [[ ]], source) no existen en todas las shells.

En Red Hat, Rocky Linux y SUSE, /bin/sh apunta a bash. Los scripts escritos para bash suelen funcionar aunque no tengan shebang.

En Ubuntu y Debian, /bin/sh apunta a dash, una shell mínima. Un script sin shebang que usa [[ ]] o arreglos falla con errores como "[[: not found".

En AIX la shell por defecto es ksh, y en Solaris también es ksh (en Solaris 11, /bin/sh es ksh93). Bash puede no estar instalado o estar en otra ruta, como /usr/bin/bash.

Para saber qué shell se está usando: echo $SHELL muestra la shell del usuario, ps -p $$ muestra la shell de la sesión actual y readlink -f /bin/sh muestra a qué apunta /bin/sh en Linux.

La regla para evitar fallas: todo script de un job debe empezar con su shebang (#!/bin/bash o #!/bin/ksh), así no depende de la shell por defecto de cada distribución.
