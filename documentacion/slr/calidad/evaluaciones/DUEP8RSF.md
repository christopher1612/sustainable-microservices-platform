# Calidad · `DUEP8RSF` · primera evaluación

**Estudio:** Voreakou, Kousiouris y Nikolaidou, 2025. *Towards Sustainable Computing: Exploring Energy Consumption Efficiency of Alternative Configurations and Workloads in an Open Source Messaging System.*
**PDF leído:** adjunto `ABHDUEPB` (`DUEP8RSF.pdf`), PDF pp. 1–7, versión preprint (arXiv 2506.10693v1; Zotero registra IEEE SoSE 2025, DOI 10.1109/SoSE66311.2025.11083800, que el PDF no imprime)
**Tipo:** E, porque el aporte principal es comparar dos estrategias de intercambio de RabbitMQ (Direct y Fanout) con la misma carga y el mismo testbed en un diseño factorial (PDF pp. 2–4, Tabla I en PDF p. 6), sin proponer un artefacto propio: el testbed es el medio del experimento.
**Bloque M:** aplica: informa potencia propia en mW por escenario (Tabla I, PDF p. 6; Figs. 3–4, PDF p. 5).

| Ítem | Respuesta | Valor | Evidencia (PDF p. N) |
|---|---|---:|---|
| G1 | Sí | 1 | Objetivos explícitos y evaluables (PDF pp. 1–2): crear el testbed, «Map the different experimentation parameters on the energy needed…» y «Quantify the effect of choosing between two different strategies in order to distribute messages based on routing keys». |
| G2 | Sí | 1 | Sistema: aplicación Cloud/Fog con backend RabbitMQ y MongoDB (PDF p. 2). Entorno: «CPU Intel Core i7-4790K… 32 GB of DDR3… running in Ubuntu OS 24.04 LTS», dos nodos (PDF p. 3). Escala: 100 y 300 mensajes/s, 100–1000 colas, 3 a 1000 claves (PDF pp. 4–5; Tabla I, PDF p. 6). |
| G3 | Parcial | 0,5 | El diseño factorial (tasa × tipo de intercambio × colas × caso de uso, PDF pp. 3–4) puede responder los tres objetivos. No basta para repetirlo: no dice cuántas corridas hubo por escenario («All the experiments ran in discrete and separate 30-minutes slots», PDF p. 4), no da la versión de RabbitMQ y el ritmo de los consumidores es «a similar rate as in real life scenarios» (PDF p. 4), sin cifra. |
| G4 | Parcial | 0,5 | Los hallazgos remiten a la Tabla I (PDF p. 6), pero el texto no reconcilia sus cifras: en el caso Account dice «from 4,58% up to 20,28% lower» (PDF p. 4) y la tabla da un mínimo de 3,9 % (2255,48 frente a 2169,91 mW); en Data Distribution a 100 msg/s dice que Fanout consume más «from 2% up to 11,15%» (PDF p. 5) y en el escenario de 100 colas consume menos (15098,75 frente a 15691,76 mW); el 31,18 % de reducción (PDF p. 5) es (151291,26 − 115327,5)/115327,5, es decir, relativo a Fanout: la reducción respecto de Direct es 23,8 %. La «correlation between Energy Consumption and average Memory usage» (PDF p. 4) no se calcula. Ninguna de estas cifras cambia el sentido de la conclusión. |
| G5 | Parcial | 0,5 | No hay sección de amenazas (PDF pp. 1–6). Se reconoce de pasada un problema interno: con tasas altas «there were intermittent breaches of communication between RabbitMQ and Locust… lowering the rate of the latter. … We still consider them as valid cases» (PDF p. 5). Un solo tipo. |
| G6 | Sí | 1 | «up to 31% reduction in power consumption» (PDF p. 1) está impreso en el cuerpo como «from 5% up to 31,18%» (PDF p. 5); el conjunto de datos público está enlazado (PDF p. 4, ref. [7]). La base relativa del 31,18 % se juzga en G4 (contradicción del cuerpo con su tabla). |
| E1 | Sí | 1 | Factores y niveles: tasa (100, 300 msg/s), intercambio (Direct, Fanout), colas (100, 500, 1000), claves, caso de uso (PDF pp. 3–4; Tabla I, PDF p. 6). Dependientes: potencia media, disco y memoria (Tabla I, PDF p. 6). |
| E2 | Sí | 1 | Direct (topic con coincidencia completa) es la referencia declarada: «While the typical strategy within RabbitMQ is to use one topic-based exchange with full key matching or a direct exchange, an alternative design may be considered…» (PDF p. 2). |
| E3 | Parcial | 0,5 | Backend en un nodo distinto de productores y consumidores «in order to not interfere with the energy results» (PDF pp. 3–4); acceso solo por terminal y UIs abiertas solo al inicio y al final (PDF p. 4). Se cuentan como una medida (aislamiento); no se informa orden, calentamiento ni enfriamiento. |
| E4 | Parcial | 0,5 | RabbitMQ nombrado y justificado («one of the main open source messaging frameworks», PDF p. 1), sin versión (PDF pp. 2–4). |
| M1 | Parcial | 0,5 | Fuente: Scaphandre sobre RAPL, tratado como medición («power measurements», PDF p. 3; «it calculates micro-watts per process ID», PDF p. 3). No dice qué cubre la cifra de la Tabla I y las Figs. 3–4 (proceso de RabbitMQ, backend o máquina; PDF pp. 3–6). |
| M2 | No | 0 | «discrete and separate 30-minutes slots» (PDF p. 4): una franja por escenario; no se informan repeticiones ni dispersión (PDF pp. 4–6). |
| M3 | Sí | 1 | Locust con pika, «1 worker and 1 User per 1 Task» (PDF p. 4), tasas de 100 y 300 msg/s (PDF pp. 4–5) y 30 minutos por experimento (PDF p. 4). |
| M4 | Parcial | 0,5 | No mide el reposo (PDF pp. 3–6). Aislamiento: nodo separado para el backend y acceso solo por terminal (PDF pp. 3–4); se cuenta como una medida, como en E3. |
| M5 | Parcial | 0,5 | Potencia en mW (Tabla I, PDF p. 6; Figs. 3–4, PDF p. 5), unidad correcta para potencia media. La unidad funcional (franja de 30 min) solo se infiere del método; la energía «at a message level» que anuncia (PDF p. 4) no se informa. |
| M6 | No | 0 | Las diferencias del resumen y la conclusión (PDF pp. 1, 5) son porcentajes entre medias sin prueba; la conclusión habla de «significant difference» (PDF p. 5) sin análisis estadístico. |
| M7 | Sí | 1 | Conjunto de datos y guía en https://github.com/MariaVoreakou/Green-System-Design (PDF p. 4, ref. [7] en PDF p. 6). |

**Rigor (G + tipo):** 0,75 (7,5 / 10)
**Metrología (M):** 0,50 (3,5 / 7)
**Global:** 0,65 (11,0 / 17) → banda media

**Observaciones:**

Valores menores elegidos por duda (regla 3):

- E3 y M4: si el nodo separado («máquina dedicada») y el acceso solo por terminal («procesos ajenos») se contaran como dos medidas, E3 y M4 serían Sí: global 12,0/17 = 0,71, banda media.

Lecturas anotadas (no son dudas de valor):

- Tipo: sin repeticiones informadas no se cumple la definición operativa de control experimental (sección 4); se asigna E porque el tipo E nombra el «benchmark comparativo» y la comparación es entre configuraciones con la misma carga y el mismo entorno. La falta de repeticiones se puntúa en M2 y en G3 (regla 5: G3 la juzga como detalle para repetir el diseño; M2 como dispersión).
- G4: las cifras que el texto no reconcilia con la Tabla I no cambian el sentido de la conclusión (Fanout gasta menos en la mayoría de escenarios), por eso Parcial y no No.
- M5: los valores de hasta 177.771,49 mW (≈178 W) para el backend en un i7-4790K (Tabla I, PDF p. 6) son difíciles de conciliar con la potencia de paquete de esa CPU; el estudio no lo comenta. No se puntúa como unidad mal usada porque el PDF no permite comprobarlo (regla 2).
- Ninguna alternativa cambia la banda.

## Normalización del 2026-11-14

Sección añadida después de la evaluación, al normalizar la aplicación del instrumento entre lotes (`../reglasDeAplicacion.md`). La tabla de ítems de arriba y su puntuación son el resultado original y no se modifican; aquí se da el resultado normalizado. Se informan siempre los dos.

| Ítem | Original | Normalizado | Regla | Evidencia o motivo |
|---|---|---|---|---|
| TIPO | E | C | R6 | «All the experiments ran in discrete and separate 30-minutes slots» (PDF p. 4): una franja por escenario y ninguna repetición informada; sin repeticiones no hay control experimental (instrumento §4) y, sin artefacto propio, el tipo es C |
| E1 | Sí | NA | R6 | Bloque E sustituido por el bloque C |
| E2 | Sí | NA | R6 | Bloque E sustituido por el bloque C |
| E3 | Parcial | NA | R6 | Bloque E sustituido por el bloque C |
| E4 | Parcial | NA | R6 | Bloque E sustituido por el bloque C |
| C1 | — | Sí | R6 | RabbitMQ como «one of the main open source messaging frameworks» y los sistemas de mensajería como columna de las arquitecturas de microservicios e IoT (PDF pp. 1–2); los dos casos de uso se eligen por representar mensajería por cuenta y distribución de datos (PDF p. 4) |
| C2 | — | Sí | R6 | Fuentes e instrumentos: Scaphandre sobre RAPL con exportador de Prometheus y Grafana, métricas de RabbitMQ, Locust como generador (PDF pp. 3–4); período: franjas de 30 min por escenario (PDF p. 4) |
| C3 | — | Parcial | R6 | Las conclusiones por caso de uso remiten a la Tabla I y las Figs. 3–4 (PDF pp. 5–6), pero la conclusión de que a gran escala y largo plazo la diferencia «can have a significant energy impact» (PDF p. 5) no tiene datos |
| C4 | — | Parcial | R6 | Limita una conclusión a «our Testbed» (PDF p. 5) sin decir qué se traslada a otros sistemas, y a la vez extrapola a gran escala (PDF p. 5). Valor alternativo No si se pesa la extrapolación |

**Rigor normalizado:** 0,75 (7,5 / 10)
**Metrología normalizada:** 0,50 (3,5 / 7)
**Global normalizado:** 0,65 (11,0 / 17) → banda media (original: 0,65, banda media)
