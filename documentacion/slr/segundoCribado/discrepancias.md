# Discrepancias entre el primer y el segundo cribado

Generado por `kappa.py`. Una entrada por registro en que los dos cribados no coinciden en la variable principal (pasa o no pasa a texto completo). La resolución la toman los dos autores por consenso, con el resumen delante y, si hace falta, el texto completo (`protocolo.md`). Los campos de resolución se rellenan a mano; no vuelvas a generar este archivo después.

Discrepancias: 19.

Adjudicadas por los autores el 2026-11-18. De las 11 que pasa solo el segundo cribado, pasa 1 (`9H6NNB76`) y 10 no pasan; de las 8 que pasa solo el primero, no pasa ninguna. Criterios de los 18 que no pasan: no-CI4 7, CE4 5, no-CI3 5, CE3 1. El texto completo se consultó en 11 casos: 7 de los 8, que ya se habían leído en la elegibilidad, y 4 de los 11, en su versión abierta; en ninguno cambió la decisión que daba el resumen. `9H6NNB76` se leyó después, en la elegibilidad a texto completo (`elegibilidadAdjudicados.csv`). El efecto en las cajas PRISMA está en `../sintesis/contabilidadPrisma.md` §4.

## C09 · `9EPN65BA`

- **Título:** Efficient Microservice Deployment in the Edge-Cloud Networks with Policy-Gradient Reinforcement Learning
- **Paquete:** calibracion
- **Primer cribado:** pasa (incluir; clase operacional). Fuente: listaMaestra118.md:101
- **Evidencia del primer cribado:** no conservada (ver `../registro/README.md`).
- **Segundo cribado:** excluir; criterio: CE4; clase: —. Fuente: cribado2-muestraCalibracion30.md:14
- **Evidencia del segundo cribado:** "This paper addresses the challenge of microservice placement in Edge-Cloud environments by proposing a novel Reinforcement Learning algorithm"
- **Nota del segundo cribado:** Placement en el continuo edge-cloud; la energía es solo una métrica más de evaluación (2 %), no objetivo.
- **Resolución de los autores:** no pasa
- **Criterio aplicado en la resolución:** CE4
- **Motivo:** El resumen sitúa el aporte en la colocación de microservicios entre edge y nube («microservice placement in Edge-Cloud environments») y trata la energía como una de cuatro métricas de evaluación (2 %). El texto completo lo confirma: la pregunta de investigación persigue latencia y coste de recursos (PDF p. 2), y la energía no es objetivo ni restricción.
- **¿Se consultó el texto completo?:** Sí (versión del editor, IEEE Access, adjunto 44W3MRK6, PDF p. 1–2).

## C28 · `WI3GQKNF`

- **Título:** User-Centric IoT Service Placement in Shared Edge Computing Infrastructures
- **Paquete:** calibracion
- **Primer cribado:** pasa (incluir; clase operacional). Fuente: listaMaestra118.md:125
- **Evidencia del primer cribado:** no conservada (ver `../registro/README.md`).
- **Segundo cribado:** excluir; criterio: CE4; clase: —. Fuente: cribado2-muestraCalibracion30.md:33
- **Evidencia del segundo cribado:** "we propose a fuzzy logic-based placement solution that includes these two ideas (interdependence, priority)"
- **Nota del segundo cribado:** Placement en edge; la eficiencia energética es solo una dimensión de evaluación.
- **Resolución de los autores:** no pasa
- **Criterio aplicado en la resolución:** no-CI4
- **Motivo:** La colocación difusa entre servidores edge se decide por interdependencia y prioridad; la eficiencia energética solo aparece como dimensión de resultado («in terms of performance […], energy efficiency and scalability»). No se usa CE4 porque los servidores son de un mismo nivel (E4.3-bis), pero en el texto completo la energía no se mide ni se modela: se infiere del número de servidores usados (PDF p. 15).
- **¿Se consultó el texto completo?:** Sí (versión del editor depositada en HAL, adjunto WG9UX6XN, PDF p. 2 y 15).

## WA02 · `2ANRJGBX`

- **Título:** Microservice Enhancement Measures Using Abstract Syntax Tree and Dependency Graph
- **Paquete:** ola1-A
- **Primer cribado:** no pasa (criterio: no registrado). Fuente: ausente de listaMaestra118.md
- **Evidencia del primer cribado:** no conservada (ver `../registro/README.md`).
- **Segundo cribado:** frontera; criterio: CI1–CI5 / no-CI4; clase: diseño. Fuente: cribado2-ola1-A.md:7
- **Evidencia del segundo cribado:** "Many small but clumsy codes are the culprit since they contain waste cycles that consume high power"
- **Nota del segundo cribado:** Pautas de codificación para microservicios motivadas por el consumo; la evaluación (ocupación, distribución, esfuerzo) no mide energía.
- **Resolución de los autores:** no pasa
- **Criterio aplicado en la resolución:** no-CI4
- **Motivo:** La energía es la motivación («waste cycles that consume high power»), pero el aporte son pautas de codificación con árbol sintáctico y grafo de dependencias evaluadas por ocupación, distribución y esfuerzo; no hay métrica, táctica evaluada en energía ni herramienta. Es la mención de la energía como desafío (regla 2 de la calibración).
- **¿Se consultó el texto completo?:** No (sin PDF en Zotero ni versión abierta; el resumen basta).

## WA31 · `66LCBKFT`

- **Título:** Microservice Application Scheduling in Multi-Tiered Fog-Computing-Enabled IoT
- **Paquete:** ola1-A
- **Primer cribado:** pasa (incluir; clase operacional). Fuente: listaMaestra118.md:91
- **Evidencia del primer cribado:** no conservada (ver `../registro/README.md`).
- **Segundo cribado:** excluir; criterio: CE4; clase: —. Fuente: cribado2-ola1-A.md:36
- **Evidencia del segundo cribado:** "the proposed schedule tackles the latency requirements of applications by identifying suitable upward migration of microservices within a multi-tiered fog computing infrastructure"
- **Nota del segundo cribado:** Scheduling en fog multinivel orientado a latencia; la energía es una métrica más (4,16 %).
- **Resolución de los autores:** no pasa
- **Criterio aplicado en la resolución:** CE4
- **Motivo:** Migración ascendente de microservicios en un fog multinivel orientada a latencia («upward migration of microservices within a multi-tiered fog computing infrastructure»); la energía es un resultado de simulación (4,16 %). El texto completo confirma el reparto entre niveles edge, fog y nube (Algoritmos 1 y 2, PDF p. 8–9).
- **¿Se consultó el texto completo?:** Sí (versión del editor, MDPI Sensors, adjunto W34R7JKB, PDF p. 1 y 8–9).

## WB03 · `HAEV9RZI`

- **Título:** Resource Provisioning Using Meta-Heuristic Methods for IoT Microservices With Mobility Management
- **Paquete:** ola1-B
- **Primer cribado:** pasa (incluir; clase operacional). Fuente: listaMaestra118.md:96
- **Evidencia del primer cribado:** no conservada (ver `../registro/README.md`).
- **Segundo cribado:** excluir; criterio: CE4; clase: —. Fuente: cribado2-ola1-B.md:8
- **Evidencia del segundo cribado:** "This paper proposes a meta-heuristic-based micro-service resource provisioning model with mobility management for smart healthcare systems"
- **Nota del segundo cribado:** Aprovisionamiento en edge/fog/cloud; la energía es una métrica de resultado. Alternativa: CE3 (sanidad).
- **Resolución de los autores:** no pasa
- **Criterio aplicado en la resolución:** CE4
- **Motivo:** Aprovisionamiento con metaheurísticas sobre recursos edge, fog y nube («heterogeneity and dispersion of edge/fog/cloud resources»); la energía es una de cinco métricas de resultado. El texto completo lo confirma (PDF p. 2 y 14). No se usa CE3: la aplicación sanitaria es el caso de evaluación, no el objeto.
- **¿Se consultó el texto completo?:** Sí (versión del editor, IEEE Access, adjunto XW7C4CCA, PDF p. 2 y 14).

## WB05 · `HF85XRK8`

- **Título:** IFCNS: Intelligent Forwarding and Computation Node Selection in ICN Mobile Edge Computing
- **Paquete:** ola1-B
- **Primer cribado:** pasa (incluir; clase operacional). Fuente: listaMaestra118.md:114
- **Evidencia del primer cribado:** no conservada (ver `../registro/README.md`).
- **Segundo cribado:** excluir; criterio: CE4; clase: —. Fuente: cribado2-ola1-B.md:10
- **Evidencia del segundo cribado:** "Acting as a decision-maker, the intermediate forwarder makes intelligent offloading decisions to reduce waiting time"
- **Nota del segundo cribado:** Offloading en ICN-MEC orientado a tiempo de espera; la energía es una métrica de resultado.
- **Resolución de los autores:** no pasa
- **Criterio aplicado en la resolución:** CE4
- **Motivo:** Descarga de microservicios dependientes desde los dispositivos a servidores edge en ICN-MEC, decidida para reducir el tiempo de espera («makes intelligent offloading decisions to reduce waiting time»); la energía es una métrica de salida. Es un reparto entre niveles (dispositivo–edge) sin decisión sobre el diseño del microservicio.
- **¿Se consultó el texto completo?:** No (sin PDF en Zotero ni versión abierta; era no recuperado en la elegibilidad).

## WB11 · `IMJWUHIT`

- **Título:** A Cost and Energy Efficient Task Scheduling Technique to Offload Microservices Based Applications in Mobile Cloud Computing
- **Paquete:** ola1-B
- **Primer cribado:** no pasa (criterio: no-CI4). Fuente: ausente de listaMaestra118.md; criterio en cribadoOla1B.md:23
- **Evidencia del primer cribado:** no conservada (ver `../registro/README.md`).
- **Segundo cribado:** frontera; criterio: CI1–CI5 / no-CI4; clase: operacional. Fuente: cribado2-ola1-B.md:16
- **Evidencia del segundo cribado:** "proposing a Dynamic Decision-Based Task Scheduling Technique for Microservice-based Mobile Cloud Computing Applications (MSCMCC)"
- **Nota del segundo cribado:** El título declara la energía como objetivo; el resumen solo reporta costo, utilización y tiempo de arranque.
- **Resolución de los autores:** no pasa
- **Criterio aplicado en la resolución:** no-CI4
- **Motivo:** La energía solo está en el título; el resumen reporta costo, utilización, tiempo de arranque y tiempo de llegada de tareas. El texto completo lo confirma: la energía aparece en los trabajos relacionados (PDF p. 2–3) y como parámetro de simulación (PDF p. 13), sin objetivo ni resultado energético. Se mantiene el código de la verificación del lote 1-B.
- **¿Se consultó el texto completo?:** Sí (versión del editor, IEEE Access, acceso abierto CC BY; PDF p. 1–3 y 13).

## WB12 · `IZT7XDB9`

- **Título:** A Microservice-Based Architecture for Performance and Energy Benchmarking of Docker-Host Linux Distributions on Internet-of-Things Devices
- **Paquete:** ola1-B
- **Primer cribado:** pasa (incluir; clase medición). Fuente: listaMaestra118.md:54
- **Evidencia del primer cribado:** no conservada (ver `../registro/README.md`).
- **Segundo cribado:** excluir; criterio: no-CI3; clase: —. Fuente: cribado2-ola1-B.md:17
- **Evidencia del segundo cribado:** "We demonstrate by comparing four Linux distributions in this domain: BalenaOS, HypriotOS, RancherOS, and Raspbian Lite"
- **Nota del segundo cribado:** El objeto son distribuciones Linux anfitrionas de Docker; el microservicio es la herramienta de benchmarking.
- **Resolución de los autores:** no pasa
- **Criterio aplicado en la resolución:** no-CI3
- **Motivo:** El objeto son cuatro distribuciones Linux anfitrionas de Docker («comparing four Linux distributions»); los microservicios son la arquitectura del banco de pruebas. El texto completo lo confirma (PDF p. 1–2) y la energía es corriente por dispositivo, no por servicio o contenedor (PDF p. 4–6).
- **¿Se consultó el texto completo?:** Sí (versión publicada, adjunto M36G3E7W, PDF p. 1–2 y 4–6).

## WB14 · `JHZL6V2N`

- **Título:** ENeRgy SustaInability COding, a Practical Use Case
- **Paquete:** ola1-B
- **Primer cribado:** pasa (incluir; clase plataforma). Fuente: listaMaestra118.md:39. Corrección registrada: decisión: entregado: excluir no-CI4; corregido: incluir, plataforma
- **Evidencia del primer cribado:** no conservada (ver `../registro/README.md`).
- **Segundo cribado:** excluir; criterio: no-CI3; clase: —. Fuente: cribado2-ola1-B.md:19
- **Evidencia del segundo cribado:** "which aims to analyze and provide feedback on the development process by evaluating the energy consumption of each feature"
- **Nota del segundo cribado:** Herramienta de energía en CI/CD para aplicaciones en general; los microservicios son una recomendación posible.
- **Resolución de los autores:** no pasa
- **Criterio aplicado en la resolución:** no-CI3
- **Motivo:** El objeto es una plataforma de análisis energético en CI/CD para aplicaciones en general; los microservicios solo aparecen como una recomendación posible («Sometimes, changing the application architecture and transitioning from a monolith to microservices can reduce energy consumption»). El texto completo lo confirma: el caso de uso es una simulación de n cuerpos (PDF p. 6–8) y los microservicios son la arquitectura interna de la plataforma (PDF p. 4). Se deja sin efecto la corrección de la verificación del lote 1-B que la hizo pasar.
- **¿Se consultó el texto completo?:** Sí (preprint HAL hal-04925890v1, adjunto 2X7TH86E, PDF p. 2, 4 y 6–8).

## W2A12 · `8MQCJC8V`

- **Título:** Edge-to-Cloud Continuum Orchestrator Based on Heterogeneous Nodes for Urban Traffic Monitoring
- **Paquete:** ola2-A
- **Primer cribado:** pasa (incluir; clase operacional). Fuente: listaMaestra118.md:110
- **Evidencia del primer cribado:** no conservada (ver `../registro/README.md`).
- **Segundo cribado:** excluir; criterio: CE3; clase: —. Fuente: cribado2-ola2-A.md:17
- **Evidencia del segundo cribado:** A use case of vehicle traffic monitoring is considered in a mobility scenario involving computing nodes equipped with video acquisition systems
- **Nota del segundo cribado:** Domina el tráfico vehicular y la aceleración FPGA; la minimización de energía no se cuantifica.
- **Resolución de los autores:** no pasa
- **Criterio aplicado en la resolución:** CE3
- **Motivo:** El orquestador está hecho para la vigilancia del tráfico urbano con aceleración FPGA («specifically tailored for urban traffic monitoring», PDF p. 9); el dominio domina el objeto (regla 1 de la calibración) y el resumen no cuantifica la minimización de energía. El texto completo mide la potencia del dispositivo completo por tarea, no por servicio (PDF p. 19 y 23–24).
- **¿Se consultó el texto completo?:** Sí (versión del editor, MDPI Future Internet, adjunto 89F64X43, PDF p. 7, 9, 19 y 23–24).

## W2A17 · `9H6NNB76`

- **Título:** Modular middleware for IoT: scalability, interoperability and energy efficiency in smart campus
- **Paquete:** ola2-A
- **Primer cribado:** no pasa (criterio: no registrado). Fuente: ausente de listaMaestra118.md
- **Evidencia del primer cribado:** no conservada (ver `../registro/README.md`).
- **Segundo cribado:** frontera; criterio: CI1–CI5 / CE3; clase: diseño. Fuente: cribado2-ola2-A.md:22
- **Evidencia del segundo cribado:** The middleware incorporates optimization strategies, such as data compression and adaptive task prioritization, to improve energy efficiency and operational performance.
- **Nota del segundo cribado:** Middleware de microservicios para IoT en campus; el ahorro medido es de los nodos y el dominio IoT pesa.
- **Resolución de los autores:** pasa
- **Criterio aplicado en la resolución:** CI1–CI5 en título y resumen (frontera con CE3 y no-CI3, que se decide a texto completo)
- **Motivo:** El resumen no permite descartarlo: un middleware «modular, microservices-based» con estrategias de optimización energética y una reducción de potencia medida («a 26.7% reduction in power consumption for optimized nodes») no es una mención lateral, y el campus inteligente puede ser solo el escenario de validación. Si el objeto es el sistema de microservicios o el middleware IoT se decide con el texto completo (E1.4; resultado en `elegibilidadAdjudicados.csv`).
- **¿Se consultó el texto completo?:** No para la resolución; se leyó después en la elegibilidad a texto completo.

## W2A26 · `AHBMCXXX`

- **Título:** Analysis of Digital Carbon Footprint in PM2.5 and CO2Air Quality Computation on VPS and Cloud Computing Infrastructure
- **Paquete:** ola2-A
- **Primer cribado:** no pasa (criterio: no registrado). Fuente: ausente de listaMaestra118.md
- **Evidencia del primer cribado:** no conservada (ver `../registro/README.md`).
- **Segundo cribado:** frontera; criterio: CI1–CI5 / no-CI4; clase: medición. Fuente: cribado2-ola2-A.md:31
- **Evidencia del segundo cribado:** Docker containerization optimization reducing image size from 4.3 GB to 49.45 MB (98.85% reduction), directly contributing to a 60% emissions reduction
- **Nota del segundo cribado:** Cuantifica emisiones de una aplicación web y atribuye parte a microservicios y contenedores; el objeto principal es VPS frente a nube.
- **Resolución de los autores:** no pasa
- **Criterio aplicado en la resolución:** no-CI3
- **Motivo:** El objeto es la comparación de dos infraestructuras de alojamiento (VPS frente a nube) para una aplicación web de calidad del aire, con emisiones estimadas por visita de página con el Sustainable Web Design Model; la arquitectura de microservicios y el tamaño de la imagen Docker solo aparecen como dos de los tres factores que explican la diferencia. El sistema de microservicios no es el objeto de estudio.
- **¿Se consultó el texto completo?:** No (la versión abierta del editor rechazó la descarga automática el 2026-11-18 y no se eludió; el resumen basta).

## W2B38 · `TIE5YLIJ`

- **Título:** Reliability and performance of resource efficiency in dynamic optimization scheduling using multi-agent microservice cloud-fog on IoT applications
- **Paquete:** ola2-B
- **Primer cribado:** no pasa (criterio: no registrado). Fuente: ausente de listaMaestra118.md
- **Evidencia del primer cribado:** no conservada (ver `../registro/README.md`).
- **Segundo cribado:** incluir; criterio: CI1–CI5; clase: operacional. Fuente: cribado2-ola2-B.md:43
- **Evidencia del segundo cribado:** The paper introduces a novel Dynamic Mayfly optimization Scheduling (DMOS) algorithm based on and designed to minimize energy usage while meeting task deadlines
- **Nota del segundo cribado:** Scheduling de tareas en cloud-fog con microservicios multiagente; el vínculo con microservicios es poco preciso.
- **Resolución de los autores:** no pasa
- **Criterio aplicado en la resolución:** CE4
- **Motivo:** El aporte es un algoritmo de scheduling de tareas entre fog y nube para IoT («leveraging fog computing’s proximity to IoT devices […] and cloud computing’s extensive storage»), simulado en CloudSim, sin decisión sobre el diseño del microservicio. Que la energía sea objetivo no lo saca de CE4 cuando el reparto es entre niveles (E4.3-bis, punto 2), y el vínculo con microservicios es nominal («multi-agent microservice»).
- **¿Se consultó el texto completo?:** No (sin PDF en Zotero ni versión abierta).

## W3A07 · `CMF2FUCF`

- **Título:** CEMA: Cost Effective Multi-Layered Autoscaling for Microservice based Applications
- **Paquete:** ola3-A
- **Primer cribado:** no pasa (criterio: no-CI4). Fuente: ausente de listaMaestra118.md; criterio en cribadoOla3A.md:12. Corrección registrada: frontera resuelta: entregado: frontera no-CI4; corregido: excluir no-CI4
- **Evidencia del primer cribado:** no conservada (ver `../registro/README.md`).
- **Segundo cribado:** frontera; criterio: CI1–CI5 / no-CI4; clase: operacional. Fuente: cribado2-ola3-A.md:12
- **Evidencia del segundo cribado:** The strategy includes a service migration mechanism that moves containers from underutilized VMs to those with available capacity, enabling the shutdown of idle VMs and reducing energy consumption.
- **Nota del segundo cribado:** La táctica (consolidación y apagado de VM ociosas) se justifica por energía, pero los resultados del resumen solo reportan peticiones, SLO y costo.
- **Resolución de los autores:** no pasa
- **Criterio aplicado en la resolución:** no-CI4
- **Motivo:** El objetivo es el costo («cost-effective Multi-Layered Autoscaling»); el apagado de VM ociosas se presenta con un beneficio energético, pero los resultados del resumen son peticiones procesadas, violaciones de SLO y costo de infraestructura. Es un beneficio lateral (regla 2 de la calibración); se mantiene la corrección de la verificación del lote 3-A.
- **¿Se consultó el texto completo?:** No (sin PDF en Zotero ni versión abierta).

## W3A12 · `DFIU7C5L`

- **Título:** BMP: Toward a Broker-less and Microservice Platform for Internet of Thing
- **Paquete:** ola3-A
- **Primer cribado:** no pasa (criterio: no-CI4). Fuente: ausente de listaMaestra118.md; criterio en cribadoOla3A.md:13. Corrección registrada: frontera resuelta: entregado: frontera no-CI4; corregido: excluir no-CI4
- **Evidencia del primer cribado:** no conservada (ver `../registro/README.md`).
- **Segundo cribado:** frontera; criterio: CI1–CI5 / no-CI4; clase: diseño. Fuente: cribado2-ola3-A.md:17
- **Evidencia del segundo cribado:** we propose the IoT Platform,called BMP (Broker-less and Microservice Platform) designed according to microservice and broker-less architecture combined with gRPC protocol
- **Nota del segundo cribado:** Decisión arquitectónica de comunicación (sin broker, gRPC) que declara reducir energía; el resumen no dice si la evaluación mide energía.
- **Resolución de los autores:** no pasa
- **Criterio aplicado en la resolución:** no-CI4
- **Motivo:** Reducir la energía es uno de cinco requisitos de la plataforma («requirements, for example, security, high-speed transmission, low energy consumption»), sin métrica ni medición en el resumen. El texto completo lo confirma: el consumo se evalúa solo con el uso de CPU y RAM (PDF p. 5), sin energía medida ni estimada, de modo que tampoco aplica la excepción de CE5 sobre el costo energético de una decisión de comunicación.
- **¿Se consultó el texto completo?:** Sí (versión del editor, IJACSA, acceso abierto; PDF p. 1 y 5).

## W3A16 · `DZRLESWE`

- **Título:** Autonomous Resource Management in Microservice Systems via Reinforcement Learning
- **Paquete:** ola3-A
- **Primer cribado:** no pasa (criterio: no registrado). Fuente: ausente de listaMaestra118.md
- **Evidencia del primer cribado:** no conservada (ver `../registro/README.md`).
- **Segundo cribado:** incluir; criterio: CI1–CI5; clase: operacional. Fuente: cribado2-ola3-A.md:21
- **Evidencia del segundo cribado:** the reinforcement learning-based scheduling method significantly improves system response speed and throughput under low load and high concurrency conditions, while also optimizing resource utilization and reducing energy consumption
- **Nota del segundo cribado:** Scheduling de recursos de microservicios; la energía aparece en los resultados, aunque no entre las dimensiones de evaluación declaradas.
- **Resolución de los autores:** no pasa
- **Criterio aplicado en la resolución:** no-CI4
- **Motivo:** Las dimensiones de evaluación declaradas son tiempo de respuesta, rendimiento, utilización y eficiencia de costo; la energía aparece en una frase de resultados como beneficio añadido. El texto completo lo confirma: la recompensa pondera solo tiempo de respuesta y utilización (PDF p. 3) y la energía es un valor suelto de los resultados, sin fuente ni método (PDF p. 4).
- **¿Se consultó el texto completo?:** Sí (preprint arXiv 2507.12879; PDF p. 3–4).

## W3A18 · `EBL2KTZF`

- **Título:** Analysis of Service Based Architecture to seek Energy Savings in 5G and beyond Networks
- **Paquete:** ola3-A
- **Primer cribado:** no pasa (criterio: no registrado). Fuente: ausente de listaMaestra118.md
- **Evidencia del primer cribado:** no conservada (ver `../registro/README.md`).
- **Segundo cribado:** frontera; criterio: no-CI3 / CI1–CI5; clase: operacional. Fuente: cribado2-ola3-A.md:23
- **Evidencia del segundo cribado:** The aim of this paper is to analyze the SBA of the Core Network to increase the efficiency of the network by dynamically deactivating the services which are idle for a long duration.
- **Nota del segundo cribado:** Desactivar servicios ociosos (análogo a scale-to-zero) con ahorro medido, pero el resumen habla de Service-Based Architecture del núcleo 5G y no nombra microservicios.
- **Resolución de los autores:** no pasa
- **Criterio aplicado en la resolución:** no-CI3
- **Motivo:** El resumen trata de desactivar servicios ociosos de la Service-Based Architecture del núcleo 5G y no establece un sistema de microservicios como objeto: lo estudiado son las funciones de red del núcleo móvil. Fallar CI3 se codifica no-CI3 (regla 3 de la calibración) aunque la táctica se parezca a scale-to-zero.
- **¿Se consultó el texto completo?:** No (sin PDF en Zotero ni versión abierta).

## W3B10 · `ULDMQ8WY`

- **Título:** A Comprehensive Analysis of Process Energy Consumption on Multi-socket Systems with GPUs
- **Paquete:** ola3-B
- **Primer cribado:** no pasa (criterio: no-CI3). Fuente: ausente de listaMaestra118.md; criterio en cribadoOla3B.md:25. Corrección registrada: código: entregado: no-CI4; corregido: no-CI3
- **Evidencia del primer cribado:** no conservada (ver `../registro/README.md`).
- **Segundo cribado:** frontera; criterio: CI1–CI5 / no-CI3; clase: medición. Fuente: cribado2-ola3-B.md:15
- **Evidencia del segundo cribado:** We introduce two novel mathematical models to estimate a process’s energy consumption based on the total node energy, process usage, and a normalised vector of the probability distribution of instruction types for CPU and GPU processes.
- **Nota del segundo cribado:** Modelo de atribución de energía por proceso en nodos compartidos; los microservicios solo motivan (HPC compartido).
- **Resolución de los autores:** no pasa
- **Criterio aplicado en la resolución:** no-CI3
- **Motivo:** El objeto es un modelo de atribución de energía por proceso en nodos HPC con GPU; los microservicios solo motivan el problema («supercomputers integrating microservices»). El texto completo no los vuelve a tratar fuera de la motivación (PDF p. 1–2).
- **¿Se consultó el texto completo?:** Sí (preprint arXiv 2409.04941; PDF p. 1–2).

## W3B11 · `UVZA43LM`

- **Título:** Lightweight Boolean Heartbreak Signaling with SDT and Adaptive Gain Factors for 5G AI-Driven NWDAF Layers : Enabling Scalable AI Monitoring via Minimal-Bandwidth LHB Health Signaling
- **Paquete:** ola3-B
- **Primer cribado:** no pasa (criterio: no registrado). Fuente: ausente de listaMaestra118.md
- **Evidencia del primer cribado:** no conservada (ver `../registro/README.md`).
- **Segundo cribado:** frontera; criterio: CI1–CI5 / no-CI4; clase: diseño. Fuente: cribado2-ola3-B.md:16
- **Evidencia del segundo cribado:** By minimizing redundant data transfer, compute cycles, and cooling demands, LHB-X achieves measurable energy gains and supports dynamic, closed-loop optimization via NWDAF.
- **Nota del segundo cribado:** Reducción de telemetría en el núcleo 5G basado en microservicios; la evaluación declarada mide ancho de banda y CPU, la ganancia energética se afirma.
- **Resolución de los autores:** no pasa
- **Criterio aplicado en la resolución:** no-CI4
- **Motivo:** El aporte es un esquema de señalización de salud que reduce telemetría en el núcleo 5G; la evaluación declarada mide ancho de banda, CPU y tasa de verdaderos positivos, y las «measurable energy gains» se afirman como consecuencia, sin métrica energética. Es un beneficio lateral (regla 2 de la calibración).
- **¿Se consultó el texto completo?:** No (sin PDF en Zotero ni versión abierta).
