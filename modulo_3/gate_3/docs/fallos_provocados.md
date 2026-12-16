# Fallos provocados en el verificador del Gate 3

Un verificador que nunca ha fallado no se ha probado. Cada caso se hizo en una copia del repositorio, con el cambio guardado en un commit de la copia (la prueba en frío clona y solo ve lo guardado), y se ejecutó `python verificar_gate3.py` sin Docker. Fecha: 2026-12-15.

| Qué se rompió en la copia | Puntaje | Resultado | Qué nombró el verificador |
|---|---|---|---|
| Se borró README.md | no hay puntaje | no evalúa | FALTA README tecnico -> README.md; 1 de 5 entregables incompletos |
| Una clave de ejemplo en un archivo de docs/ | 97.6 | NO APRUEBA | secretos 4 de 5; NC-4 falla aunque el puntaje es alto |
| Una respuesta cambiada en docs/demo_respaldo.md | 99.6 | PROVISIONAL | solo la fuente respaldo: "docs/demo_respaldo.md esta desactualizado" |
| La ruta /consultas renombrada en servicio/main.py | 63.7 | NO APRUEBA | frio, demo, servicio, api_md, pytest, mitigaciones y el guion (dice 244 pruebas y hay 230); caen NC-1 y NC-2 |

Lo que enseñan:

- La clave expuesta saca 97.6 y no aprueba: ninguna cantidad de pruebas verdes compensa un secreto en el repositorio.
- La ruta renombrada supera el umbral de 60 y tampoco aprueba: por eso los criterios no compensables se miran antes que el puntaje.
- Un respaldo viejo resta poco, pero en la defensa mostraría una respuesta que el servicio ya no da.
