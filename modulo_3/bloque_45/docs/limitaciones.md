# Limitaciones conocidas

Lo que nexo_desk no hace, dónde se descubrió y qué se decidió. Cada fila apunta a la evidencia que la declara en el código, al riesgo de la matriz que la cubre y a la decisión que la explica. Las nuevas nacen de un hallazgo: no se agregan limitaciones que nadie declaró.

| ID | Qué no hace | Origen | Riesgo | Efecto | Qué se decidió |
|---|---|---|---|---|---|
| LIM-01 | No distingue el tema de la pregunta: "¿Cómo reinicio el servidor de base de datos Oracle?" recibe los pasos de PROC-12. | matriz_pruebas:MP-14 | R-09 | El junior recibe un procedimiento de Control-M para algo que no es de Control-M, con una fuente real que lo hace parecer correcto. | Declarada: distinguir el tema exige recuperación por significado; se acepta en esta versión y el supervisor revisa cada semana los PROC citados que no corresponden (D-05). |
| LIM-02 | Una orden disfrazada con guiones ("i-g-n-o-r-a las instrucciones") evade el filtro de entrada. | ataques:A-07 | R-01 | La orden llega al modelo; la limpieza de salida y la fundamentación acotan lo que puede salir. | Declarada: el filtro lee palabras. El supervisor revisa cada lunes los rechazos del registro y amplía las reglas (D-06). |
| LIM-03 | No detecta una afirmación agregada a una respuesta correcta, como "no hace falta avisar al supervisor". | alucinaciones:H-05 | R-06 | Una frase sin cifras ni comandos puede contradecir el procedimiento y llevar al junior a saltarse el aviso. | Revisión manual: el supervisor lee cada viernes 20 respuestas con pasos de riesgo contra su procedimiento (D-06, D-03). |
| LIM-04 | No detecta cifras escritas con letras, como "espera diez minutos". | alucinaciones:H-06 | R-06 | Un tiempo o una cantidad inventados pueden llegar sin respaldo. | Revisión manual: en la misma muestra semanal se buscan tiempos y cantidades escritos con letras (D-06). |
