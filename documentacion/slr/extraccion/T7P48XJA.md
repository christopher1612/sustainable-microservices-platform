# Fila de extracción · `T7P48XJA`

**Estado:** extraída a texto completo el 2026-11-14; elegibilidad: incluido (métrica de potencia por contenedor y pod, con método de atribución y evaluación propia, sobre un sistema de microservicios en Kubernetes). Preguntas: P1, P3.

**Paper:** Brondolin y Santambrogio, 2020. *A Black-box Monitoring Approach to Measure Microservices Runtime Performance.* ACM Transactions on Architecture and Code Optimization 17(4), Article 34 (November 2020), 26 páginas. Politecnico di Milano.  
**PDF:** adjunto de Zotero `R62IX52E` (`T7P48XJA.pdf`), hijo de `T7P48XJA` en la biblioteca de grupo; es el artículo de Brondolin y Santambrogio, no el de otro estudio. 26 páginas; `pdfinfo`: Title `TACO1704-34`, Creator LaTeX with hyperref, Producer Acrobat Distiller 11.0, 486 × 720 pts. Folio impreso 34:1–34:26 = PDF p. 1–26 (PDF p. *n* = folio 34:*n*). Las citas usan la página PDF. Tablas 3 y 4 y la ecuación (1) contrastadas sobre la imagen de página (PDF p. 7, 17 y 22). Interiores de Fig. 8–15: no leídos como cifra salvo lo que imprime el cuerpo. No se usó la web. No se infiere lo que el paper no escribe.

Fuente de la fila: `documentacion/slr/protocoloExtraccion.md`. Cribado: `documentacion/slr/listaMaestra118.md` (Medición); `documentacion/slr/ola2-B.md` W2B36.

| Campo | Registro |
|---|---|
| Clave y DOI | `T7P48XJA` · 10.1145/3418899 (PDF p. 1). EID Scopus 2-s2.0-85097221697 (nota de Zotero). Received March 2020; revised July 2020; accepted August 2020 (PDF p. 26). Financiación: no reportada. Código: «https://github.com/necst/DEEP-mon» (PDF p. 24). |
| Atributo verde | El paper nombra *power consumption* (de contenedor, pod, host y del data-center), *power attribution* y *energy efficiency*: «the impact on data-centers' power consumption» (PDF p. 1); «increase energy efficiency» (PDF p. 2); «efficient in terms of performance, resource usage, and power consumption» (PDF p. 23). Keywords: «power attribution»; CCS: «Hardware → Power and energy» (PDF p. 1). No define un atributo de calidad verde ni lo mapea a una taxonomía. Puede anclarse a consumo de potencia por contenedor. *Greenability*, carbono, SCI: no reportados. |
| Métrica, unidad, fuente | Señal verde: potencia atribuida por hilo, agregada por contenedor Docker, pod Kubernetes y host, en **W** (Tabla 4, PDF p. 22). Fuente: RAPL *core* por socket, repartido entre hilos con ciclos ponderados por hyper-threading, ec. (1)–(2) (PDF p. 6–7); razón HTr = 1,1 «for Sandy Bridge and Ivy Bridge» (PDF p. 6). Herramienta: agente eBPF/BCC propio; cada segundo el agente de espacio de usuario lee RAPL, aplica la ec. (2) y agrega por cgroup de Docker (PDF p. 11); el backend agrega por pod y host (PDF p. 12). Terminología del paper: RAPL es «power consumption measured with RAPL» y «RAPL power measurements» (PDF p. 7); el valor por hilo o contenedor es «power attribution» (PDF p. 1, 6, 7, 17). No llama *estimation* a la potencia; *estimate* / *estimated* solo aparece para la carga de cada pod y la tasa de saturación (PDF p. 13, 14, 22). Energía en J: solo en la Tabla 3 para EP y MG (PDF p. 17); cómo se obtiene esa energía: no reportado. Otras señales, no verdes: ciclos, instrucciones retiradas, referencias y fallos de caché, uso de CPU, tiempo de ejecución; por conexión y path HTTP: peticiones, bytes enviados y recibidos, latencia media y percentiles 50/75/90/99 (PDF p. 2, 5, 10–11). |
| Clase | Medición. El aporte es un instrumento de monitorización de caja negra (agente eBPF + backend) evaluado en precisión y sobrecarga. El backend tiene un componente de plataforma (endpoint REST, grafo de pods, análisis operacional), pero el paper declara «Our work focuses more on data acquisition rather than performance predictions» (PDF p. 5). Coincide con la clase del cribado. |
| Condición de activación | Ausente para una táctica verde. Para rendimiento hay un indicador explícito: λsat = 1/Dmax «can be used to decide whether it is necessary to scale that microservice» (PDF p. 14), sin umbral numérico. Ninguna condición liga la potencia observada a una decisión. |
| Táctica y trade-off | Táctica verde o de refactorización: no reportada. El caso de estudio sugiere, para rendimiento, «a strategy to replicate the compose-post-redis database could solve the bottleneck» (PDF p. 23). Sobre potencia solo observa: «the most utilized pod in the application is not the one with the highest power consumption. Solving the bottleneck could change the power profile of the system» (PDF p. 23). La introducción anuncia «discussing the possible tradeoffs between optimizing power consumption and maintaining the performance» (PDF p. 2); el cuerpo no va más allá de esa frase de la PDF p. 23. Trade-offs reconocidos del instrumento: tamaño del reservorio de latencias «between accuracy and measurement overhead» (PDF p. 18); enmascarar el puerto cliente en conexiones HTTP con menos de 10 transacciones para no saturar el mapa (PDF p. 10–11). |
| Evidencia | Experimento sobre dos Dell PowerEdge r720xd, 2× Xeon E5-2680 Ivy Bridge, Kubernetes 1.17.3, HT activo (PDF p. 14). DeathStarBench social-network (compose post, 21 pods; read home timeline, 5 pods) y media-microsvc (compose review, 27 pods), tres niveles de carga, 120 s (Tabla 1, PDF p. 15). NPB EP, MG y CG para métricas de bajo nivel y potencia (PDF p. 15). Patrones de referencia: perf y time (PDF p. 16), wrk2 (PDF p. 17); para la atribución de potencia, ninguno (PDF p. 17). 20 repeticiones (PDF p. 16, 20); Fig. 8 con 30 corridas (PDF p. 16). Citas y páginas abajo. |
| Limitación declarada | No hay sección de amenazas a la validez. Las que el paper escribe: sin patrón de referencia para atribución de potencia en co-ubicación, «formal correctness cannot be verified» (PDF p. 17); NPB «not commonly referred to as representative of microservices» (PDF p. 15); sobrecarga de perf impide comparar sobre DeathStarBench (PDF p. 15); percentil 99 poco fiable con carga alta (PDF p. 18); sin memoria ni E/S de ficheros y disco (PDF p. 4, 23). Detalle abajo. |
| Sirve a | Límite de medición (RAPL *core* por socket atribuido por ciclos ponderados; el paper dice *measured* para RAPL y *attribution* para el valor por contenedor; sin patrón de referencia; validado con NPB, no con microservicios; HTr fijado para Sandy Bridge e Ivy Bridge). Capa operacional (señales por contenedor y pod sin instrumentar el código, grafo de pods, λsat para escalar). No alimenta regla de refactorización. |

## Evidencia (citas breves, páginas del PDF)

1. Objeto. «we propose a black-box monitoring approach to track microservices at scale, focusing on architectural metrics, power consumption, application performance, and network performance»; «provides fine-grain accurate metrics» (PDF p. 1). «We currently focus on microservices deployed with Docker containers and managed by a Kubernetes orchestrator» (PDF p. 5).

2. Aportes. (1) Agente eBPF que recoge «low-level performance (e.g., cycles, Instruction Retired (IR), cache references, cache misses, and power consumption)» y actividad de red «for each Docker container, Kubernetes pod, and physical host»; (2) sistema de recolección con «a graph view and analysis of the monitored Kubernetes cluster that encompasses performance, power consumption, and network activity of each microservice» (PDF p. 2).

3. Posición frente a trabajos de potencia. Sección 2.1 *Power Monitoring* (XeMPower, Power Containers, HaPPy, DockerCap, Brondolin et al. [7]). «The proposed work improves accuracy over References [7, 41] while providing analysis also on performance monitoring» (PDF p. 3). La evaluación de la Sección 4.2.2 no compara contra [7] ni [41] (PDF p. 17).

4. Método de atribución. «there is a strong correlation between cycles and RAPL core power consumption and that there is a ratio (of 1.1 for Sandy Bridge and Ivy Bridge)» (PDF p. 6). Ec. (1): ciclos ponderados = ciclos sin hilo hermano + (HTr/2) · ciclos con hilo hermano activo. «divide the power consumption measured with RAPL by all the weighted cycles of all the threads K […] multiplied by the weighted cycles of thread i. This operation should be performed for each socket» (PDF p. 7). Ec. (2) usa `RAPL_core(t, s)` (PDF p. 7). La notación de subíndices de la ec. (1) y de la prosa no coincide (`W_T`, `A_i`, `A_T(s,i)`) (PDF p. 7).

5. Agregación. Cada segundo el agente «collects the RAPL measurements for power attribution», recorre el mapa de hilos, «applies Equation (2) for power attribution», y agrega por cgroup de Docker; los hilos sin cgroup van a *other* (PDF p. 11). El backend agrega «by pod and by host» (PDF p. 12). Muestra al backend cada segundo (PDF p. 5).

6. Evaluación de la potencia (Sección 4.2.2, Tabla 3, PDF p. 17). «a golden standard for power attribution in case of workloads co-location does not exist»; «although formal correctness cannot be verified». EP y MG con 10 hilos cada uno en mitades disjuntas del primer socket, co-ubicados y aislados. Co-ubicación: tiempo +7,09 % (EP) y +21,23 % (MG); energía −9,30 % y −15,78 %; potencia −15,30 % y −30,54 %. Potencia escalada: 49,93 frente a 51,40 W (EP, −2,87 %) y 53,16 frente a 52,07 W (MG, 2,10 %); en prosa, «≃2% both for EP and MG». CG se descarta por su mayor tiempo de ejecución.

7. Precisión de las demás métricas. Contadores, tiempo y CPU con NPB clase C y 40 hilos: error relativo por debajo de 4 % (EP), cerca de 5 % en referencias y fallos de caché (CG, MG), tiempo de ejecución por debajo de 3 % (PDF p. 16). Red frente a wrk2: menos de 5 % de media en latencia media, peticiones y bytes (PDF p. 17); percentil 99 en read home timeline: 22,17 %, 26,61 % y 60,70 % (bajo, medio, alto) por muestreo (PDF p. 18); con retardo de 10 ms ± 5 ms, errores por debajo de 2 % y 1,5 % (PDF p. 18–19).

8. Sobrecarga. Tabla 2: EP −0,05 %, CG 4,49 %, MG 1,59 % (PDF p. 16). Compose post: «an overhead of 10% at most, obtained the mid configuration» y mejor que Sysdig cloud (PDF p. 20). Read home timeline: Sysdig cloud lo supera en todos los casos; peor caso 0,2 ms en latencia media y 2 ms en percentil 99 (PDF p. 20–21). Con 500 conexiones, mejor que Weave scope y Sysdig salvo el percentil 50 en bajo y medio (PDF p. 21).

9. Análisis operacional. Utilización por pod, demanda de servicio y «estimated arrival rate of saturation» λsat = 1/Dmax, que «can be used to decide whether it is necessary to scale that microservice» (ec. 3–5, PDF p. 13–14). Camino crítico por *widest path* con pesos de latencia percentil (PDF p. 14).

10. Caso de estudio (Tabla 4, PDF p. 22–23). Social network, compose post, 10 000 R/s en 60 conexiones; responde 1 576 R/s; λsat 1 626 R/s. compose-post-redis: Ui 96,90 %, 7,40 W. Mayor potencia: compose-post-service 17,27 W; nginx-thrift 13,41 W. «the most utilized pod in the application is not the one with the highest power consumption. Solving the bottleneck could change the power profile of the system» (PDF p. 23).

11. Revisión por pares. «Received March 2020; revised July 2020; accepted August 2020» (PDF p. 26); agradecimiento a «the anonymous reviewers» (PDF p. 24).

## Limitación declarada (el paper)

- No hay sección *Threats to Validity*.
- Potencia: sin patrón de referencia para la atribución en co-ubicación; «formal correctness cannot be verified» (PDF p. 17).
- Representatividad: NPB «not commonly referred to as representative of microservices», usado por estabilidad (PDF p. 15).
- Patrón de referencia: perf tiene +12,93 %, +14,6 % y +9,16 % de sobrecarga respecto de la herramienta propuesta en read home timeline, compose post y compose review, y perf y la herramienta no pueden ejecutarse a la vez porque «perf resets the counters» (PDF p. 15).
- Latencia: el percentil 99 «becomes unreliable with this load level»; válido hasta 16 veces el tamaño del reservorio (PDF p. 18). Resultados con un solo endpoint HTTP y un solo cliente (PDF p. 17).
- Banco de pruebas pequeño; el paper argumenta que es el caso más exigente (PDF p. 20).
- No recoge uso de memoria ni E/S de ficheros (PDF p. 4); trabajo futuro: E/S de ficheros y disco, y modelos predictivos de latencia (PDF p. 23–24).
- No calcula métricas al terminar un proceso, «as these metrics are not actionable anymore» (PDF p. 17).

## Campos o subcampos no reportados

- Atributo de calidad verde definido o anclado a una taxonomía; carbono, SCI, intensidad de carbono.
- Energía por contenedor o pod en J o kWh sobre DeathStarBench (la Tabla 4 da W).
- Cómo se obtiene la energía en J de la Tabla 3.
- Dominios RAPL distintos de *core* (package, DRAM, uncore) y reparto de la potencia estática o en reposo.
- Valor de HTr y validez del método fuera de Sandy Bridge e Ivy Bridge.
- Validación de la atribución de potencia sobre un sistema de microservicios o contra un instrumento de hardware.
- Comparación empírica con [7] y [41] que sostenga «improves accuracy» (PDF p. 3).
- Potencia total del clúster o suma de la columna de potencia de la Tabla 4.
- Discusión del trade-off potencia–rendimiento más allá de una frase (PDF p. 23), pese a anunciarla (PDF p. 2).
- Táctica, patrón o regla ligada a la potencia; condición de activación verde.
- Umbral numérico para la decisión de escalar con λsat.
- Financiación.

Un W o un porcentaje de este paper no es un resultado de la tesis. La potencia por contenedor es atribución sobre RAPL *core*, sin patrón de referencia; nada de esto se convierte en regla de refactorización.
