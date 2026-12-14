# PROC-07 · Usuarios, su y sudo en los servidores de Control-M

Contenido de ejemplo, escrito para el curso. No corresponde a ningún cliente. Los usuarios ctmsrv9 y ctmem9 son ejemplos.

Cada componente de Control-M se instala con su propio usuario dueño. Por ejemplo, ctmsrv9 para el Control-M/Server y ctmem9 para el Control-M/EM. Las utilidades de cada componente solo funcionan con ese usuario.

Un usuario normal es la cuenta personal con la que se entra al servidor. Sirve para consultar, pero no tiene las variables ni los permisos para ejecutar utilidades de Control-M.

su ctmsrv9 cambia de usuario, pero mantiene el ambiente de la sesión anterior: el mismo directorio y el mismo PATH. Por eso las utilidades de Control-M pueden dar "command not found".

su - ctmsrv9 (con guion) abre una sesión completa del usuario: carga su perfil (.profile o .bash_profile), sus variables y lo deja en su directorio home. Es la forma correcta para trabajar con Control-M.

sudo ejecuta un comando como otro usuario (root por defecto) usando la contraseña propia, solo si las reglas de sudoers lo permiten. Es común entrar con sudo su - ctmsrv9 cuando no se tiene la contraseña del usuario dueño.

Después de cambiar de usuario se confirma con whoami. Para volver al usuario anterior se usa exit.
