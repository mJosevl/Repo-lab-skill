# Guion de la defensa técnica: nexo_desk

Duración: 8 minutos, más las preguntas. Se habla a 130 palabras por minuto; la demo se hace, no se lee. Antes de cada ensayo: `python ensayo_demo.py --respaldo`, `python medir_guion.py` y `python verificar_gate3.py --con-docker --escribir`.

## 1. Problema (1 min)

En un equipo de soporte de Control-M, el operador junior revisa a mano cada mañana unos veinte puntos, en cerca de cuarenta y cinco minutos estimados. Cuando algo falla, como una caída de los microservicios, no sabe qué comando usar ni en qué orden: busca en documentos dispersos o interrumpe a un senior, y un paso mal dado empeora el problema. Construí nexo_desk, un asistente que guía al junior con pasos numerados, cita el procedimiento de cada paso y avisa antes de un paso de riesgo. Lo que más pesa es que no invente. Si no tiene el procedimiento, lo dice y manda a escalar. El alcance es acotado: solo guía, nunca ejecuta, y trabaja con doce procedimientos y seis ambientes simulados, sin datos de clientes.

## 2. Arquitectura (2 min)

El servicio es una API con FastAPI y cinco operaciones: salud, consultas, procedimientos, la lista de estados y la revisión diaria. La interfaz web corre en otro contenedor y solo habla con la API; los dos arrancan con Docker Compose (D-09). Una pregunta atraviesa cinco capas. El filtro de entrada aplica seis reglas con nombre y, ante una orden hostil, responde lo mismo que sin procedimiento, sin decir qué regla saltó (D-06, D-07). La recuperación busca párrafos por palabras (D-05); si no alcanza el puntaje mínimo, no responde. El modelo redacta: por omisión uno simulado, para que las pruebas no dependan de la red, y Gemini con Chroma cuando se pide el modelo real. Si se pide Gemini y no hay clave, responde 503 en vez de contestar con otro modelo sin avisar (D-04). La salida se limpia de texto interno y de claves, y una comprobación descarta cifras, fuentes y comandos que el procedimiento no respalda. Al final se agrega el aviso al supervisor antes del primer paso de riesgo y el cierre con cuándo escalar (D-03). Cada borde tiene un contrato y los errores siempre tienen la misma forma (D-10). La revisión diaria aplica reglas fijas sobre estados simulados y, por cada alerta, pide el procedimiento a esa misma cadena (D-08). Nada de esto ejecuta comandos en Control-M (D-02). La documentación de la API se genera ejecutando 15 ejemplos reales (D-11), y hay 244 pruebas automáticas que corren en segundos.

## 3. Riesgos y límites (2 min)

La matriz tiene 13 riesgos. Dos siguen en nivel alto aunque tienen mitigación, y empiezo por ellos. R-01, la inyección de prompt: el filtro rechaza los ataques que probé, pero una orden disfrazada con guiones lo evade (LIM-02). R-06, una respuesta con un dato que el procedimiento no respalda: la comprobación detecta cifras, fuentes y comandos ajenos, pero no una afirmación agregada, como "no hace falta avisar al supervisor" (LIM-03), ni una cifra escrita con letras (LIM-04); y con el modelo real todavía no se aplica. Para los dos hay revisión humana semanal, no una solución definitiva. R-10, que el junior ejecute un paso de riesgo sin avisar, también sigue parcial: con el server abajo, la revisión diaria dice "escala" en una alerta y trae un reinicio en otra (LIM-05). Un cuarto riesgo quedó aceptado, R-09: la recuperación por palabras no distingue el tema (LIM-01) ni reconoce otras palabras para lo mismo (LIM-06); con las preguntas etiquetadas del Gate 2, el recall es 0,81 y la meta era 0,90. Varias las encontraron cuatro agentes de IA que siguieron el README sin ayuda, como T-18, y también hallaron cuatro defectos que ya corregí. La prueba con una persona sigue pendiente. En total son 6 limitaciones declaradas, cada una con su origen, su riesgo y lo que se decidió.

## 4. Demo (2 min)

Se ejecuta con `python ensayo_demo.py`; si algo falla en vivo, se muestra `docs/demo_respaldo.md` y se sigue. Video de la demo: https://youtu.be/w9mTsbz2AA8

- PASO-1 Servicio vivo
- PASO-2 Una respuesta con su fuente
- PASO-3 La revisión diaria
- PASO-4 Un error uniforme
- PASO-5 Un ataque rechazado
- PASO-6 Una limitación a la vista
- PASO-7 Una falla honesta sin modelo

## 5. Cierre (1 min)

Lo que entrego funciona de punta a punta, está probado y dice con claridad lo que no hace. Con una semana más, atacaría primero la recuperación: búsqueda por significado para el tema y los sinónimos (LIM-01 y LIM-06), midiendo con las mismas preguntas etiquetadas que no aumenten las respuestas inventadas. Después, ordenar las alertas de la revisión (LIM-05) y repetir la prueba de transferencia con una persona. Lo que no cambiaría es que el servicio diga que no sabe y falle a la vista en vez de inventar: para un junior frente a producción, una respuesta equivocada con fuente cuesta más que un escalamiento. Todas las decisiones están en docs/decisiones.md, con sus alternativas y su costo.

## Preguntas probables

| Pregunta | Dónde está la respuesta |
|---|---|
| ¿Por qué no usaron embeddings por omisión? | D-05, LIM-01 y LIM-06; `python evaluacion_recuperacion.py` |
| ¿Qué pasa si Gemini no responde? | D-04: 503, y /salud dice qué modelo atiende (PASO-7) |
| ¿Cómo saben que no inventa? | D-06, las sondas de `alucinaciones.py`, LIM-03 y LIM-04 |
| ¿Qué hace ante una inyección? | R-01, `ataques.py` y LIM-02 (PASO-5) |
| ¿Otro puede levantarlo sin ustedes? | `docs/prueba_transferencia.md`: la cuarta pasada llegó sin preguntas; falta una persona |
| ¿Usaron datos reales de clientes? | No: corpus escrito para el curso desde documentación de BMC y estados simulados (R-11, `buscar_secretos.py`) |
| ¿Qué cambiarían con una semana más? | El cierre: recuperación por significado y orden de las alertas |

## Diapositivas

La presentación está en docs/presentacion_nexo_desk.pptx; las notas de cada diapositiva traen el texto de su sección.

| N | Sección | Qué muestra |
|---|---|---|
| 1 | Portada | nexo_desk, qué es y las cifras que lo respaldan |
| 2 | Problema | El costo de hoy: veinte puntos a mano, cuarenta y cinco minutos y un junior sin guía |
| 3 | Arquitectura | Dos contenedores y el camino de una pregunta (docs/arquitectura.png) |
| 4 | Arquitectura | Las decisiones que alguien podría cuestionar, con su costo |
| 5 | Riesgos | Riesgo inherente y residual: R-01, R-06 y R-10 siguen altos; R-09 aceptado |
| 6 | Riesgos | Las 6 limitaciones y cómo se encontró cada una |
| 7 | Demo | Siete pasos en la terminal, con el respaldo abierto |
| 8 | Cierre | Qué sigue, qué no cambiaría y preguntas |
