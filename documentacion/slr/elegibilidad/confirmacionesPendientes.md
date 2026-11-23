# Confirmaciones de la elegibilidad a texto completo

Confirmadas por los autores el 2026-11-18 (enmienda E2.3: toda exclusión a texto completo la confirman los
dos autores). El archivo conserva su nombre porque otros documentos lo enlazan, pero ya no queda nada
pendiente. Contiene las 34 exclusiones y el duplicado propuestos al consolidar la lectura por lotes del
2026-11-14 (los 10 que afectaban a estudios incluidos hasta entonces y los 25 del lote 3 y de los no
recuperados previos) y, en §4, las decisiones dudosas que no eran exclusiones. Se ordena primero lo que
afectaba a estudios que el manuscrito citaba el 2026-11-14 (búsqueda en `tesis/capitulos/*.tex` y
`tesis/citas.bib` por DOI); las líneas de cita son de esa fecha.

Resultado: las 34 exclusiones y el duplicado se confirman tal como se propusieron, y en §4 se confirman
las siete decisiones dudosas. Al confirmar las inclusiones se cambió `DUEP8RSF`, que pasa a excluido por
CI3. Con la adjudicación del segundo cribado, que devuelve a la exclusión en título y resumen siete de
estas exclusiones y un no recuperado y añade `9H6NNB76`, el conjunto incluido queda en 48 estudios y las
exclusiones a texto completo en 29 (`README.md` §4).

Cada entrada da el criterio, la página y la frase del PDF, la copia leída, el argumento contrario si lo
había y la confirmación con su motivo. El razonamiento completo está en la columna `motivo` de
`registro.csv`; la confirmación de cada uno de los 111 registros que estaban propuestos, en
`confirmaciones.csv` (de ahí salen las columnas `estado_confirmacion` y `motivo_confirmacion` del
registro), y los dos cambios, en `armonizacion.csv`.

Una exclusión confirmada no impide citar el trabajo en el manuscrito, pero ya no como estudio incluido
de la revisión: la síntesis tiene que identificarlo como literatura no incluida (E6.4).

## 1. Exclusiones y duplicado de estudios citados en el manuscrito (6)

#### `2ELB7TYN` · PISCO: A smart simulator to deploy energy saving methods in microservices based networks (2022)

- **Propuesta:** duplicado (CE7). **Criterio:** CE7, duplicado de `SGGNRE7P` (se conserva este).
- **Página y frase:** PDF p. 5: «The prototype interprets this deployment as an ideal one, because it obtains highest QoS (i.e. 100 %) and lowest possible consumption (i.e. 97,8 watts).»
- **Copia leída:** preprint (copia HAL hal-03778726v1; la portada cita el DOI de la sede).
- **Citado en el manuscrito** como `humberto_alvarez_valera_pisco_2022`: `02-estado-del-arte.tex:203`, junto con DRACeo (`valera_draceo_2020`), sobre los simuladores de Alvarez Valera et al.
- **Argumento contrario:** La ficha de extracción decía «no se fusionan». PISCO solo añade el enlace al vídeo de demostración. En PRISMA 2020 un duplicado así figura como informe de un estudio incluido, no como estudio excluido; la cita conjunta con DRACeo puede quedarse.
- **Razonamiento completo:** columna `motivo` de `registro.csv`.
- **Confirmación de los autores:** Confirmada (2026-11-18). Mismos cinco autores, mismo escenario y mismas cifras que SGGNRE7P (97,8 W, 43,8 s, 148 movimientos, 0,0036 kWh; PDF p. 5 de ambos); DRACeo es el informe más completo y PISCO solo añade el enlace al vídeo. En PRISMA 2020 figura como informe adicional del estudio incluido SGGNRE7P, no como estudio excluido.

#### `87P7XUS6` · Towards smarter IoT through taxonomy and prospective directions for microservices placement in fog computing paradigms (2026)

- **Propuesta:** excluido a texto completo. **Criterio:** CE4.
- **Página y frase:** PDF p. 2: «This study specifically focuses on the placement and orchestration of microservices in fog computing environments»
- **Copia leída:** publicada.
- **Citado en el manuscrito** como `dalal_towards_2026`: `01-introduccion.tex:15` (sola: la literatura confunde decisiones de operación con transformaciones de estructura); `02-estado-del-arte.tex:205` (taxonomías de emplazamiento en niebla y borde); `04-propuesta.tex:198`, junto con `vali_energy-efficient_2026` (etiqueta operacional del motor).
- **Argumento contrario:** Es una revisión, no una decisión de colocación; la energía figura como dimensión de su taxonomía inicial (PDF pp. 4–5). Si no se confirma, su ficha de calidad (tipo R, banda baja) ya existe.
- **Razonamiento completo:** columna `motivo` de `registro.csv`.
- **Confirmación de los autores:** Confirmada (2026-11-18). Revisión de dónde ejecutar los microservicios en el continuo fog–nube (PDF p. 2); la energía es una dimensión de la taxonomía inicial que desaparece de la final y de las tablas comparativas (PDF pp. 20, 24–27). No aporta métrica, táctica ni herramienta.

#### `A6UDCVFI` · BMDD: A novel approach for IoT platform (broker-less and microservice architecture, decentralized identity, and dynamic transmission messages) (2022)

- **Propuesta:** excluido a texto completo. **Criterio:** no-CI4.
- **Página y frase:** PDF p. 35: «Our purpose is to prove BMDD can be implemented, microservices can communicate with each other, and test performance.»
- **Copia leída:** publicada.
- **Citado en el manuscrito** como `nguyen_bmdd_2022`: `01-introduccion.tex:23`, junto con `kim_green_2026` y `xiao_effectiveness_2025` (nivel prescriptivo del problema); `02-estado-del-arte.tex:176` (fila propia de la tabla comparativa); `02-estado-del-arte.tex:199` (párrafo sobre la primera línea temática); `04-propuesta.tex:133` (sola: ahorros por cambio de protocolo sin medición, en la regla R4).
- **Argumento contrario:** El resumen nombra el bajo consumo (por eso no se usa CE6). Su papel en el manuscrito es precisamente el de ejemplo de afirmación sin medición, que puede mantenerse citándolo como literatura no incluida (E6.4).
- **Razonamiento completo:** columna `motivo` de `registro.csv`.
- **Confirmación de los autores:** Confirmada (2026-11-18). La energía es un beneficio lateral de elegir gRPC con Kafka, argumentado con literatura ajena (PDF pp. 1, 3, 12, 46); ningún escenario mide potencia ni energía (PDF pp. 35–45). A diferencia de 4ILWDXXW, reducir la energía no es el objetivo de la táctica.

#### `J2CF6BGT` · Junkyard Computing: Repurposing Discarded Smartphones to Minimize Carbon (2023)

- **Propuesta:** excluido a texto completo. **Criterio:** no-CI3.
- **Página y frase:** PDF p. 1: «This project studies the ability to reuse smartphones as "junkyard computers."»
- **Copia leída:** preprint (arXiv 2110.06870v2).
- **Citado en el manuscrito** como `switzer_junkyard_2023`: `02-estado-del-arte.tex:38`, junto con `courageux-sudan_studying_2024` (variación de la intensidad de carbono); `02-estado-del-arte.tex:205` (políticas conscientes de carbono); `04-propuesta.tex:14` (sola: eficiencia energética frente a intensidad de carbono); `04-propuesta.tex:41`, junto con `courageux-sudan_studying_2024`; `04-propuesta.tex:43`, junto con `iso_iec_21031_2024` (eficiencia de hardware y carbono incorporado); `04-propuesta.tex:116`, junto con `courageux-sudan_studying_2024` y `tartari_predicting_2026` (decisiones operacionales que alteran las lecturas).
- **Argumento contrario:** Su §6 despliega aplicaciones completas de DeathStarBench y da CO₂ por petición (Fig. 9, PDF p. 11), que puede leerse como métrica de carbono para microservicios. También encaja en CE2. El lote lo marca como dudoso.
- **Razonamiento completo:** columna `motivo` de `registro.csv`.
- **Confirmación de los autores:** Confirmada (2026-11-18). El objeto es reutilizar teléfonos desechados como servidores; DeathStarBench es la carga de prueba (PDF pp. 1, 10) y la métrica de carbono es por dispositivo o por clúster (PDF pp. 4–5). El CO₂ por petición de la Fig. 9 (PDF p. 11) compara hardware, no una decisión sobre el sistema de microservicios.

#### `JHZL6V2N` · ENeRgy SustaInability COding, a Practical Use Case (2024)

- **Propuesta:** excluido a texto completo. **Criterio:** no-CI3.
- **Página y frase:** PDF p. 2: «This paper introduces the architecture of the ENRICO platform, how this platform is integrated into a Gitlab project, and a practical use case of the platform applied to a standard algorithm.»
- **Copia leída:** preprint (HAL hal-04925890v1).
- **Citado en el manuscrito** como `lange_energy_2024`: `02-estado-del-arte.tex:60` (sola: RAPL como base de la cuantificación por contenedor); `02-estado-del-arte.tex:69` (contraste vatímetro frente a RAPL); `02-estado-del-arte.tex:203` (instrumentación sobre hardware real, junto con `aneggi_pptam_2026`); `04-propuesta.tex:114`, junto con `berry_is_2024` (resolución insuficiente para una arista).
- **Argumento contrario:** Ninguno anotado por el lote; contraste con `DHXHSJRB`, incluido porque allí el sistema bajo prueba sí es una API contenedorizada desplegada como microservicio. El segundo cribado también lo excluyó por no-CI3 (WB14).
- **Razonamiento completo:** columna `motivo` de `registro.csv`.
- **Confirmación de los autores:** Confirmada (2026-11-18). Plataforma de medición en CI/CD evaluada con una simulación de n cuerpos (PDF pp. 6–8); los microservicios solo son la arquitectura interna de la plataforma (PDF p. 4).

#### `WAFLHJ86` · Energy-Efficient Resource Management in Microservices-Based Fog and Edge Computing: State-of-the-Art and Future Directions (2026)

- **Propuesta:** excluido a texto completo. **Criterio:** CE4.
- **Página y frase:** PDF p. 1: «We systematically review and classify over 136 studies (2020–2024) into five key subdomains: service placement, resource provisioning, task scheduling and offloading, resource allocation, and instance selection.»
- **Copia leída:** preprint (arXiv 2512.04093v1).
- **Citado en el manuscrito** como `vali_energy-efficient_2026`: `02-estado-del-arte.tex:205` (taxonomías de gestión de recursos en niebla y borde); `04-propuesta.tex:198`, junto con `dalal_towards_2026`.
- **Argumento contrario:** El quinto subdominio de la revisión, aprovisionamiento o autoscaling (PDF p. 17), es la salvedad de CE4; la revisión lo trata como una técnica de optimización más.
- **Razonamiento completo:** columna `motivo` de `registro.csv`.
- **Confirmación de los autores:** Confirmada (2026-11-18). Taxonomía de la gestión de recursos en el continuo fog–edge (PDF pp. 1, 10); el autoscaling es uno de cinco subdominios que la revisión cataloga sin evaluar (PDF p. 17) y no aporta métrica, así que E4.3(c) no aplica.

## 2. Exclusiones de otros estudios incluidos hasta ahora (4)

#### `AXWA9GHB` · A Sustainable Future in Digital Health: Leveraging Environmentally Friendly Architectural Tactics for Sustainable Data Processing (2025)

- **Propuesta:** excluido a texto completo. **Criterio:** CE1 (resumen extendido sin método: sin instrumento, montaje ni línea base).
- **Página y frase:** PDF p. 4; 5: «High-level performance testing demonstrated that the dynamic scaling mechanism managed energy consumption effectively, particularly during the scaling-in process, while CPU utilisation and memory usage consistently stayed within baseline performance metrics.»
- **Copia leída:** publicada (IOS Press, SHTI 327, CC BY-NC), adjunto 4U3BI6WF, 5 p.
- **Armonización:** CE1 (póster o resumen extendido sin método) (antes: incluidos-loteA.csv: incluido; después: excluido).
- **Argumento contrario:** No es un póster sino un artículo de congreso de cinco páginas con revisión; si los autores restringen CE1 al formato, entra como propuesta de táctica operacional (evidencia «propuesta», §10) con calidad baja. Si entran él y `73BZVFIY`, decidir si son dos informes del mismo piloto (CE7).
- **Razonamiento completo:** columna `motivo` de `registro.csv`.
- **Confirmación de los autores:** Confirmada (2026-11-18). Lo único propio es un párrafo de piloto sin instrumento, montaje, umbral, cifras ni línea base (PDF p. 4); el resto resume tácticas ajenas (PDF pp. 2–4). Cinco páginas no bastan para salir de CE1 si el texto no describe ni el método ni la táctica; misma vara que 73BZVFIY.

#### `IDP3X2UU` · Breaking Down Barriers: Building Sustainable Microservices Architectures with Model-Driven Engineering (2024)

- **Propuesta:** excluido a texto completo. **Criterio:** no-CI4.
- **Página y frase:** PDF p. 1: «In this paper, we initiate an open discussion on the root causes of these challenges, relating them to the foundational microservices tenets of independence and autonomy. We also propose directions for researchers and practitioners»
- **Copia leída:** publicada.
- **Argumento contrario:** Única vía para mantenerlo: aceptar «circularity» como atributo verde aportado, aunque el paper no lo define. La ficha consta como «admitida por la dirección», así que la exclusión debe confirmarse expresamente.
- **Razonamiento completo:** columna `motivo` de `registro.csv`.
- **Confirmación de los autores:** Confirmada (2026-11-18). Artículo de posición sin métrica (solo como trabajo futuro, PDF p. 5), táctica ni herramienta; la circularidad no se define como atributo verde. Queda revocada la admisión anterior de la ficha.

#### `IZT7XDB9` · A Microservice-Based Architecture for Performance and Energy Benchmarking of Docker-Host Linux Distributions on Internet-of-Things Devices (2021)

- **Propuesta:** excluido a texto completo. **Criterio:** no-CI3.
- **Página y frase:** PDF p. 1: «In this paper, we present a microservice-based architecture for performance analysis and energy consumption of Internet-of-Things "Docker host" Linux distributions.»
- **Copia leída:** publicada.
- **Argumento contrario:** Ninguno anotado por el lote. El segundo cribado también lo excluyó por no-CI3 (discrepancia WB12).
- **Razonamiento completo:** columna `motivo` de `registro.csv`.
- **Confirmación de los autores:** Confirmada (2026-11-18). Compara cuatro distribuciones Linux en Raspberry Pi con benchmarks que no son microservicios (PDF p. 1); los microservicios solo forman el banco de pruebas (PDF p. 2) y la energía es por dispositivo.

#### `RPULKEBA` · Evaluating Performance and Resource Consumption of REST Frameworks and Execution Environments: Insights and Guidelines for Developers and Companies (2024)

- **Propuesta:** excluido a texto completo. **Criterio:** CI3.
- **Página y frase:** PDF p. 4: «The API used in the experiment is a prototype originally developed by one of our industrial partners, intended as an information system designed to manage sports clubs and sports field bookings.»
- **Copia leída:** publicada (IEEE Access 12, 2024).
- **Argumento contrario:** Ninguno fuerte: la API es un único servicio con su base de datos. Su ficha de calidad se conserva por si no se confirma.
- **Razonamiento completo:** columna `motivo` de `registro.csv`.
- **Confirmación de los autores:** Confirmada (2026-11-18). El sistema bajo prueba es una única API REST con su base de datos (PDF pp. 4–6); los microservicios solo aparecen como ejemplo de lo que permite REST (PDF p. 1).

## 3. Exclusiones del lote 3 y de los no recuperados previos (25)

Ordenadas por criterio. Ninguno de estos estudios se cita en el manuscrito.

#### `73BZVFIY` · A Sustainable Approach to Processing Big Healthcare Data (BHD) Workloads (2025)

- **Propuesta:** excluido a texto completo. **Criterio:** CE1 (póster sin método: sin instrumento, montaje ni línea base).
- **Página y frase:** PDF p. 1; 2: «For example, energy consumption decreased by 28.34% after processing 15 concurrent requests of a 20,000-record dataset.»
- **Copia leída:** Versión del editor (IOS Press, SHTI, CC BY-NC), adjunto XESKE4Q8, 2 p.
- **Armonización:** CE1 (póster o resumen extendido sin método) (antes: lote3-A.csv: excluido; después: excluido).
- **Argumento contrario:** La condición de activación es explícita (1 % de la capacidad del clúster, PDF p. 1); si CE1 se lee solo para resúmenes sin contenido, entraría como táctica operacional con calidad mínima.
- **Razonamiento completo:** columna `motivo` de `registro.csv`.
- **Confirmación de los autores:** Confirmada (2026-11-18). Póster de dos páginas sin instrumento, montaje ni línea base (PDF pp. 1–2); la condición de activación explícita no sustituye al método.

#### `8MQCJC8V` · Edge-to-Cloud Continuum Orchestrator Based on Heterogeneous Nodes for Urban Traffic Monitoring (2025)

- **Propuesta:** excluido a texto completo. **Criterio:** CE3.
- **Página y frase:** PDF p. 7; 9: «our contribution stands out through the development of a dedicated edge-to-cloud orchestrator specifically tailored for urban traffic monitoring»
- **Copia leída:** Versión del editor (MDPI Future Internet, CC BY), adjunto 89F64X43, 30 p.
- **Argumento contrario:** Se consideró E4.3(c) y se descartó: la potencia medida con un enchufe Shelly es del dispositivo completo por tarea, no por servicio o contenedor (PDF p. 19, 23–24). También lo excluyó el segundo cribado (CE3).
- **Razonamiento completo:** columna `motivo` de `registro.csv`.
- **Confirmación de los autores:** Confirmada (2026-11-18). El objeto es la monitorización del tráfico urbano (PDF p. 9); la potencia se mide por dispositivo completo con un enchufe Shelly (PDF pp. 19, 23–24), no por servicio o contenedor, así que E4.3(c) no aplica.

#### `66LCBKFT` · Microservice Application Scheduling in Multi-Tiered Fog-Computing-Enabled IoT (2023)

- **Propuesta:** excluido a texto completo. **Criterio:** CE4.
- **Página y frase:** PDF p. 1: «the proposed schedule tackles the latency requirements of applications by identifying suitable upward migration of microservices within a multi-tiered fog computing infrastructure»
- **Copia leída:** Versión del editor (MDPI Sensors, CC BY), adjunto W34R7JKB, 15 p.
- **Argumento contrario:** Ninguno anotado: colocación ascendente entre edge, fog y nube. También lo excluyó el segundo cribado (CE4).
- **Razonamiento completo:** columna `motivo` de `registro.csv`.
- **Confirmación de los autores:** Confirmada (2026-11-18). Colocación ascendente entre edge, fog y nube (PDF pp. 8–9) con energía de iFogSim2; sin medición ni decisión de diseño.

#### `8CFAWE9Z` · Smart Resource Allocation in Mobile Cloud Next-Generation Network (NGN) Orchestration with Context-Aware Data and Machine Learning for the Cost Optimization of Microservice Applications (2024)

- **Propuesta:** excluido a texto completo. **Criterio:** CE4.
- **Página y frase:** PDF p. 2: «It facilitates the organization of task offloading in mobile cloud computing and the determination of whether tasks should be processed on the mobile device or via mobile cloud orchestration»
- **Copia leída:** Versión del editor (MDPI Sensors, CC BY), adjunto E74PXQKV, 27 p.
- **Argumento contrario:** Ninguno: offloading entre dispositivo móvil y nube, sin cifras de energía.
- **Razonamiento completo:** columna `motivo` de `registro.csv`.
- **Confirmación de los autores:** Confirmada (2026-11-18). Offloading entre el dispositivo móvil y la nube (PDF pp. 1–3); además, los resultados no dan ninguna cifra de energía.

#### `HAEV9RZI` · Resource Provisioning Using Meta-Heuristic Methods for IoT Microservices With Mobility Management (2023)

- **Propuesta:** excluido a texto completo. **Criterio:** CE4.
- **Página y frase:** PDF p. 2; 14: «Depending on the placement policy, time-critical microservices for preprocessing and decision-making can be deployed in fog or in the cloud.»
- **Copia leída:** Versión del editor (IEEE Access, CC BY), adjunto XW7C4CCA, 24 p.
- **Argumento contrario:** Ninguno: aprovisionamiento entre edge, fog y nube. También lo excluyó el segundo cribado (CE4).
- **Razonamiento completo:** columna `motivo` de `registro.csv`.
- **Confirmación de los autores:** Confirmada (2026-11-18). Aprovisionamiento entre edge, fog y nube simulado en iFogSim2 (PDF pp. 2, 6, 14); sin medición ni decisión de diseño.

#### `QWHKM7JW` · Order, Unite, and Conquer: A Group Formulation for Multi-Armed Bandits in Microservice Provisioning (2025)

- **Propuesta:** excluido a texto completo. **Criterio:** CE4.
- **Página y frase:** PDF p. 1: «The order in which microservices are provisioned in the Edge-to-Cloud Continuum can significantly impact outcomes when distributing tasks to agents.»
- **Copia leída:** Versión del editor (IEEE Xplore, PDP 2025, pp. 58–61), adjunto XT8F77NR, 4 p.
- **Argumento contrario:** Ninguno: orden de aprovisionamiento en el continuo edge–nube.
- **Razonamiento completo:** columna `motivo` de `registro.csv`.
- **Confirmación de los autores:** Confirmada (2026-11-18). Orden de aprovisionamiento en el continuo edge–nube por simulación (PDF pp. 1–3); sin medición ni decisión de diseño.

#### `9EPN65BA` · Efficient Microservice Deployment in the Edge-Cloud Networks with Policy-Gradient Reinforcement Learning (2024)

- **Propuesta:** excluido a texto completo. **Criterio:** CE4 (E4.3 a leída con E4.3-bis: reparto edge–nube; energía como métrica de resultado).
- **Página y frase:** PDF p. 1; 2: «How can RL be implemented to enhance QoS by minimizing latency and resource cost for microservices placement in the Edge-Cloud?»
- **Copia leída:** Versión del editor (IEEE Access, CC BY-NC-ND), adjunto 44W3MRK6, 15 p.
- **Armonización:** E4.3-bis (antes: lote3-A.csv: excluido; después: excluido).
- **Argumento contrario:** Ninguno tras E4.3-bis: reparto edge–nube y energía como métrica de resultado. También lo excluyó el segundo cribado (CE4).
- **Razonamiento completo:** columna `motivo` de `registro.csv`.
- **Confirmación de los autores:** Confirmada (2026-11-18). Colocación entre edge y nube con la energía como métrica de resultado, no como objetivo ni restricción (PDF pp. 1–2): E4.3-bis (2).

#### `9TQAQMH2` · Dyme: Dynamic Microservice Scheduling in Edge Computing Enabled IoT (2020)

- **Propuesta:** excluido a texto completo. **Criterio:** CE4 (E4.3 a leída con E4.3-bis: energía solo del dispositivo del usuario; offloading dispositivo–edge).
- **Página y frase:** PDF p. 3; 5: «The IoT devices equipped with end-user has restrained power to offload/upload the available tasks at edge servers, hence it is one of the basic requirement of edge platform to optimize the energy-efficiency of IoT devices.»
- **Copia leída:** Manuscrito aceptado en edición anticipada (IEEE IoT J., «not fully edited»), adjunto T5U9W5LY, 11 p.; no es la versión final.
- **Armonización:** E4.3-bis (antes: lote3-A.csv: excluido; después: excluido).
- **Argumento contrario:** Ninguno tras E4.3-bis: la energía es solo la del dispositivo IoT.
- **Razonamiento completo:** columna `motivo` de `registro.csv`.
- **Confirmación de los autores:** Confirmada (2026-11-18). Offloading dispositivo–edge y la única energía modelada es la del dispositivo IoT (PDF pp. 3, 5): E4.3-bis (2).

#### `CENJINRU` · Optimization of Cloud-Native Application Execution over the Edge-Cloud Continuum Enabled by DVFS (2025)

- **Propuesta:** excluido a texto completo. **Criterio:** CE4 (E4.3 a leída con E4.3-bis: asignación de servicios a nodos y dispositivos del continuo edge–nube).
- **Página y frase:** PDF p. 2; 3: «The aim of this work is to optimize microservice-based applications on the edge-cloud continuum by assigning microservices to infrastructure nodes and processing devices.»
- **Copia leída:** Versión del editor (SCITEPRESS, CLOSER 2025, CC BY-NC-ND), adjunto 289PK7TM, 12 p.
- **Armonización:** E4.3-bis (antes: lote3-A.csv: incluido; después: excluido).
- **Argumento contrario:** La novedad declarada es combinar DVFS con el DAG de la aplicación (PDF p. 3), y DVFS como política figura en E4.3(b); si la frecuencia por servicio se juzga el aporte principal, se mantiene incluido. Antes de E4.3-bis el lote 3-A lo incluía.
- **Razonamiento completo:** columna `motivo` de `registro.csv`.
- **Confirmación de los autores:** Confirmada (2026-11-18). La decisión asigna cada microservicio a un nodo y dispositivo del continuo edge–nube (PDF p. 2), y el texto se distingue de los trabajos limitados a un clúster (PDF p. 3); la frecuencia acompaña a una colocación entre niveles y no es una decisión sobre el diseño del microservicio.

#### `EFV85Q5F` · Scheduling Latency-Sensitive Tasks in the Cloud Continuum with Hierarchical Reinforcement Learning (2025)

- **Propuesta:** excluido a texto completo. **Criterio:** CE4 (E4.3 a leída con E4.3-bis: reparto en el continuo nube–edge).
- **Página y frase:** PDF p. 3; 4: «In this paper, we specifically consider physically distributed machines both in the cloud and closer to users, i.e., at the edge.»
- **Copia leída:** Versión del editor (IEEE Xplore, NOMS 2025), adjunto 9TINR36P, 9 p.
- **Armonización:** E4.3-bis (antes: lote3-A.csv: excluido; después: excluido).
- **Argumento contrario:** Ninguno tras E4.3-bis: selección de clúster en el continuo nube–edge; la energía solo como número de nodos activos.
- **Razonamiento completo:** columna `motivo` de `registro.csv`.
- **Confirmación de los autores:** Confirmada (2026-11-18). La decisión principal elige el clúster del continuo nube–edge (PDF pp. 3–4); la energía solo entra en el modelo interior como número de nodos activos.

#### `NBVND9N9` · Energy- and Resource-Aware Graph-Based Microservices Placement in the Cloud-Fog-Edge Continuum (2024)

- **Propuesta:** excluido a texto completo. **Criterio:** CE4 (E4.3 a).
- **Página y frase:** PDF p. 1: «we propose a new model and heuristic for the placement of microservices in the Cloud-Fog-Edge continuum»
- **Copia leída:** versión aceptada de congreso, «ICCS Camera Ready Version 2024» (iccs-meeting.org, archivo 148320249.pdf, md5 fbec9547…), guardada en material-local/slr-abiertos/NBVND9N9/; no es la versión publicada (DOI 10.1007/978-3-031-63749-0_17); HAL hal-04937654 no respondió (tiempo agotado, dos intentos).
- **Argumento contrario:** Ninguno: colocación en el continuo nube–fog–edge. Leído sobre la versión aceptada de congreso.
- **Razonamiento completo:** columna `motivo` de `registro.csv`.
- **Confirmación de los autores:** Confirmada (2026-11-18). Colocación en el continuo nube–fog–edge (PDF p. 1) con energía simulada; leído sobre la versión aceptada del congreso.

#### `SH73UQ4Z` · Intent-based Decentralized Orchestration for Green Energy-Aware Provisioning of Fog-native Workflows (2022)

- **Propuesta:** excluido a texto completo. **Criterio:** CE4 (E4.3 a).
- **Página y frase:** PDF p. 1: «This work proposes a novel algorithm based on Alternating Direction Method of Multipliers for intent-based workflow mapping and admission, iADMM.»
- **Copia leída:** versión con formato de las actas (CNSM 2022, © IFIP), adjunto de Zotero XSCN88KI.
- **Argumento contrario:** Ninguno: mapeo de flujos de trabajo entre niveles; la energía es precio por mCPU y fracción verde, sin modelo de consumo.
- **Razonamiento completo:** columna `motivo` de `registro.csv`.
- **Confirmación de los autores:** Confirmada (2026-11-18). Mapeo de flujos de trabajo entre niveles fog (PDF pp. 1, 5); la energía es un precio por mCPU y una fracción verde, sin modelo de consumo (PDF p. 2).

#### `TTWQS6RY` · Sustainable, QoS, and cost-aware placement of microservices on the continuum: a use case on the Internet of Medical Things (2026)

- **Propuesta:** excluido a texto completo. **Criterio:** CE4 (E4.3 a).
- **Página y frase:** PDF p. 2: «Formalization of the microservice replication and placement problem in the Computing Continuum.»
- **Copia leída:** versión del editor, adjunto de Zotero 247GKEHV (Elsevier, CC BY).
- **Argumento contrario:** Ofrece al desarrollador frentes de Pareto de colocación en los que entra el carbono (según la nota del lote); no es una decisión sobre el diseño del microservicio. Reparte en el continuo, así que E4.3-bis (a) lo mantiene en CE4.
- **Razonamiento completo:** columna `motivo` de `registro.csv`.
- **Confirmación de los autores:** Confirmada (2026-11-18). Replicación y colocación de microservicios en el continuo (PDF p. 2): aunque el carbono es objetivo, la decisión reparte entre niveles (E4.3-bis 2) y los frentes de Pareto no son una decisión sobre el diseño del microservicio.

#### `DE3C9Y5F` · Holochain-Based Secure and Energy Efficient IoT Network (2024)

- **Propuesta:** excluido a texto completo. **Criterio:** CE5.
- **Página y frase:** PDF p. 2: «A new Holochain architecture for IoT security is proposed in this paper.»
- **Copia leída:** manuscrito aceptado (AAM) del repositorio de Kingston (eprint 55097); el servidor eprints.kingston.ac.uk no resolvía por DNS el 2026-11-14 y se leyó la copia del mismo archivo en el Internet Archive (web.archive.org/web/2025id_/…/Kple-AM-55097-AAM.pdf, md5 4d53464e…), guardada en material-local/slr-abiertos/DE3C9Y5F/; PDF p. 1 es la nota de copyright de IEEE; no es la versión publicada.
- **Argumento contrario:** La excepción de CE5 no aplica: compara registros distribuidos, no una decisión de comunicación entre microservicios. Frontera también con CI3 (red IoT). Leído sobre el manuscrito aceptado, no la versión publicada.
- **Razonamiento completo:** columna `motivo` de `registro.csv`.
- **Confirmación de los autores:** Confirmada (2026-11-18). El aporte es una arquitectura Holochain para la seguridad de IoT (PDF p. 2), con energía de la máquina completa (PDF p. 7); compara registros distribuidos, no una decisión de comunicación entre microservicios, así que la excepción de CE5 no aplica. Leído sobre el manuscrito aceptado.

#### `X93P82UG` · Federated Intelligent Service Function Chain Orchestration in Future 6G Networks (2025)

- **Propuesta:** excluido a texto completo. **Criterio:** CI3 (el objeto son cadenas de funciones de red contenedorizadas, no un sistema de microservicios).
- **Página y frase:** PDF p. 1: «the performance of Containerised Network Functions (CNFs), (Virtual) Network Services (VNSs), and their chains»
- **Copia leída:** versión del editor, adjunto de Zotero CVQC6M4I (IEEE Xplore).
- **Argumento contrario:** También caería en CE4 (colocación de cadenas de funciones de red entre edge y nube).
- **Razonamiento completo:** columna `motivo` de `registro.csv`.
- **Confirmación de los autores:** Confirmada (2026-11-18). El objeto son cadenas de funciones de red (SNORT y un vFW, PDF p. 8) y «microservices» aparece una sola vez (PDF p. 1); también caería en CE4.

#### `9CR54DF7` · SmartNICs at edge for transient compute elasticity (2022)

- **Propuesta:** excluido a texto completo. **Criterio:** CI3 (no se cumple).
- **Página y frase:** PDF p. 4: «We evaluated it on three popular serverless workloads, (i) CPU-intensive Fibonacci function, (ii) latency-sensitive key-value store, and (iii) a sentiment analysis function that uses machine learning to perform natural language processing.»
- **Copia leída:** Versión del editor (ACM, DistributedML '22), adjunto JPRZQJPB, 7 p.
- **Argumento contrario:** Alternativa anotada: CE2 (la ganancia se atribuye al hardware SmartNIC).
- **Razonamiento completo:** columna `motivo` de `registro.csv`.
- **Confirmación de los autores:** Confirmada (2026-11-18). Tres funciones serverless independientes descargadas a una SmartNIC (PDF pp. 1, 4), no un sistema de microservicios; la ganancia se atribuye al hardware (PDF p. 5).

#### `BA5RFBFW` · PoMic: Dynamic Power Management of VM-Microservices in Overcommitted Cloud (2023)

- **Propuesta:** excluido a texto completo. **Criterio:** CI3 (no se cumple).
- **Página y frase:** PDF p. 8: «Our evaluations were based on the dataset of the CoMon project [21]. The CoMon project is a PlanetLab infrastructure monitoring project. VM resource usage data is collected from more than 500 locations around the world every 5 min.»
- **Copia leída:** Versión del editor (Springer, J. Grid Computing), adjunto P2B8FVMQ, 12 p.
- **Argumento contrario:** Si los autores no aplican CI3 (los microservicios solo descomponen nominalmente la utilización de la VM), entraría como consolidación con energía simulada (tabla SPECpower, PDF p. 8).
- **Razonamiento completo:** columna `motivo` de `registro.csv`.
- **Confirmación de los autores:** Confirmada (2026-11-18). Consolidación de VM en CloudSim Plus con trazas de PlanetLab (PDF p. 8); los microservicios solo son una descomposición nominal de la utilización de la VM (PDF p. 5).

#### `GBVDB7HR` · Automatic Migration-Enabled Dynamic Resource Management for Containerized Workload (2023)

- **Propuesta:** excluido a texto completo. **Criterio:** CI3 (no se cumple).
- **Página y frase:** PDF p. 7: «The ML jobs, including Classification, Regression, and Clustering, are used as our benchmark application implemented in python.»
- **Copia leída:** Versión del editor en acceso anticipado (IEEE Systems Journal, paginación no final), adjunto J9WNZ8WN, 12 p.
- **Argumento contrario:** Si se aceptara CI3 (lotes de trabajos de ML en contenedores), sería consolidación por migración con energía supuesta de 100 W por máquina.
- **Razonamiento completo:** columna `motivo` de `registro.csv`.
- **Confirmación de los autores:** Confirmada (2026-11-18). Lotes de trabajos de ML en contenedores (PDF p. 7); los microservicios solo aparecen como motivación (PDF p. 1).

#### `JH3V7N2T` · X-MAN: A Non-Intrusive Power Manager for Energy-Adaptive Cloud-Native Network Functions (2022)

- **Propuesta:** excluido a texto completo. **Criterio:** CI3 (no se cumple).
- **Página y frase:** PDF p. 1; 10: «In both scenarios, the forwarding (L2FWD) sample application of DPDK is used as an elementary function of each CNF.»
- **Copia leída:** Versión del editor (IEEE TNSM 19(2):1017 y ss.), adjunto AMHENEGJ, 19 p.
- **Argumento contrario:** Si se acepta una función de red en contenedor (CNF) como microservicio, entraría como DVFS por núcleo según el tráfico, con potencia medida por Turbostat (PDF p. 9, 11, 16).
- **Razonamiento completo:** columna `motivo` de `registro.csv`.
- **Confirmación de los autores:** Confirmada (2026-11-18). Se evalúan una o dos funciones de reenvío L2FWD de DPDK por núcleo (PDF pp. 9–10); llamar microservicio a una CNF no la convierte en un sistema de microservicios. Contraste con CMBRXCGG, donde un controlador SDN sí se descompone en microservicios.

#### `LXVJNI96` · Improved QoS at the Edge Using Serverless Computing to Deploy Virtual Network Functions (2020)

- **Propuesta:** excluido a texto completo. **Criterio:** CI3 (no se cumple).
- **Página y frase:** PDF p. 2; 6: «An experimental evaluation, where a VNF is deployed in a Kubernetes cluster and some of the MEC nodes are equipped with networked FPGAs.»
- **Copia leída:** Manuscrito aceptado en edición anticipada (IEEE IoT J., «not fully edited», DOI 10.1109/JIOT.2020.3011057), adjunto ERLMFYLK, 11 p.; no es la versión final.
- **Argumento contrario:** Alternativas anotadas: CE2 y CE4. Una sola función de red de cifrado; el ahorro principal se atribuye a la NetFPGA.
- **Razonamiento completo:** columna `motivo` de `registro.csv`.
- **Confirmación de los autores:** Confirmada (2026-11-18). Una única función de red de cifrado en nube, MEC, serverless y FPGA (PDF pp. 2, 6); el ahorro principal se atribuye a la NetFPGA (PDF p. 8).

#### `PUTTD53V` · Improving scalability, energy efficiency, and cost-effectiveness in Kubernetes clusters using a nonlinear regression-based predictive replica model and ORLE algorithm (2025)

- **Propuesta:** excluido a texto completo. **Criterio:** CI3 (no se cumple).
- **Página y frase:** PDF p. 1; 2; 7: «Within this cluster, multiple stateful applications were deployed.»
- **Copia leída:** Versión del editor (Egyptian Informatics Journal 31 (2025) 100732, CC BY-NC-ND), adjunto US3GCX2Q, 9 p.
- **Argumento contrario:** Si se aceptara CI3, sería autoscaling de réplicas; la energía se da en julios sin instrumento ni modelo declarados.
- **Razonamiento completo:** columna `motivo` de `registro.csv`.
- **Confirmación de los autores:** Confirmada (2026-11-18). Réplicas y elección de líder de aplicaciones con estado sin identificar ningún sistema de microservicios (PDF p. 7); la palabra solo aparece en el resumen y la introducción (PDF pp. 1–2).

#### `Q5DFVCR5` · Sparse Matrix Factorization for Scalable Machine Learning in Cloud Environments (2025)

- **Propuesta:** excluido a texto completo. **Criterio:** CI3 (no se cumple).
- **Página y frase:** PDF p. 3; 4: «We propose a scalable framework for sparse matrix factorization (SMF) in distributed clouds.»
- **Copia leída:** Versión del editor (IEEE Xplore, IC2NC 2025, pp. 333–338), adjunto 3T79ATJ5, 6 p.
- **Argumento contrario:** Problema de integridad del propio artículo (título y sección III sobre factorización de matrices; resumen y resultados sobre un orquestador). Si los autores leen el orquestador como objeto, faltaría aún la fuente de la energía.
- **Razonamiento completo:** columna `motivo` de `registro.csv`.
- **Confirmación de los autores:** Confirmada (2026-11-18). Cargas genéricas («a mixture of web services, databases, and batch analytics», PDF p. 4) sin un sistema de microservicios y energía sin fuente declarada; además, título y cuerpo son incoherentes (PDF pp. 1, 3–5).

#### `XSG6X6PF` · Container Scheduling with Dynamic Computing Resource for Microservice Deployment in Edge Computing (2024)

- **Propuesta:** excluido a texto completo. **Criterio:** CI3 (no se cumple): CE4 deja de aplicar con E4.3-bis.
- **Página y frase:** PDF p. 3; 4: «Generally, once a microservice is finished, the memory and CPU frequency it occupies will be released.»
- **Copia leída:** Versión del editor (IEEE Xplore, MSN 2024), adjunto KRHESAB2, 8 p.
- **Armonización:** E4.3-bis (antes: lote3-C.csv: excluido; después: excluido).
- **Argumento contrario:** El título y el despliegue en contenedores con imagen hablan de microservicios; si los autores aceptan CI3, entra como táctica operacional (b): tras E4.3-bis ya no es CE4.
- **Razonamiento completo:** columna `motivo` de `registro.csv`.
- **Confirmación de los autores:** Confirmada (2026-11-18). Cada «microservicio» es una petición de cómputo independiente que se ejecuta y libera sus recursos (PDF pp. 3–4), sin dependencias ni comunicación entre servicios; CE4 deja de aplicar con E4.3-bis, pero CI3 no se cumple.

#### `WI3GQKNF` · User-Centric IoT Service Placement in Shared Edge Computing Infrastructures (2025)

- **Propuesta:** excluido a texto completo. **Criterio:** CI4 (energía no estudiada).
- **Página y frase:** PDF p. 15: «This is an important issue, particularly in terms of energy efficiency.»
- **Copia leída:** versión del editor (Springer) depositada en HAL hal-05381313v1 con portada de HAL, adjunto de Zotero WG9UX6XN; folio = PDF p. − 1.
- **Argumento contrario:** La eficiencia energética se infiere del número de servidores; coincide con el candidato del informe 03. El segundo cribado lo excluyó por CE4.
- **Razonamiento completo:** columna `motivo` de `registro.csv`.
- **Confirmación de los autores:** Confirmada (2026-11-18). La energía solo aparece en el resumen y la conclusión, inferida del número de servidores (PDF pp. 2, 15), sin medida ni modelo.

#### `W9XHA8RD` · Multi-Criteria Deep Reinforcement Learning Energy-Aware and QoS-Driven Scheduling for Containerized Microservices in Docker Swarm Clusters (2026)

- **Propuesta:** excluido a texto completo. **Criterio:** CI4 (no aporta métrica, táctica ni herramienta ligada a un atributo verde).
- **Página y frase:** PDF p. 13: «Form a 5-parameter feature matrix: {CPU%, Memory%, Containers, Avg.Startup, Avg.Response}»
- **Copia leída:** versión del editor, adjunto de Zotero MMKEUT47 (Bilijipub, CC BY).
- **Argumento contrario:** La PDF p. 10 menciona una potencia estimada sin fórmula; no se usó CE6 porque nombra la energía sin estudiarla.
- **Razonamiento completo:** columna `motivo` de `registro.csv`.
- **Confirmación de los autores:** Confirmada (2026-11-18). La recompensa usa el tiempo de arranque y de respuesta (PDF p. 13), la potencia estimada no tiene fórmula ni entra en la matriz de estado y los resultados no informan energía (PDF pp. 14–20): la energía no es objetivo ni restricción de la decisión (E4.3-bis 1).

## 4. Otras decisiones que se miraron al confirmar

No son exclusiones, pero dependen de las mismas lecturas:

- **`RLKRDDYE`**: registrado como no recuperado (sin texto). Un lote lo marcó duplicado de `LMZZLYG5`
  (versión de congreso del mismo estudio DOMS, por método, nombre y autores) y otro no recuperado. Si los
  autores aceptan la identidad sin el texto, se registra como CE7 y en PRISMA figura como informe de un
  estudio incluido. **Confirmación de los autores:** Confirmada como no recuperado (2026-11-18). CE7
  conserva el informe más completo, y eso exige comparar los dos textos, que aquí no se tienen. La
  identidad con `LMZZLYG5` queda anotada como probable; si se obtiene el texto, se registra como duplicado
  de `LMZZLYG5` y pasa a informe adicional de un estudio incluido.
- **`44ZIKGIP`**: pasa de excluido (CE4) a incluido por E4.3-bis. Argumento contrario: la migración la
  dispara la movilidad del usuario y el modelo procede del offloading MEC. **Confirmación de los
  autores:** Confirmada (2026-11-18). Migra microservicios entre cinco servidores edge de un mismo nivel y
  excluye expresamente el traslado desde la nube central (PDF pp. 3, 6); la energía de los servidores edge
  y de la migración es objetivo de la decisión (ec. 15 y recompensa, PDF pp. 4–5). La movilidad es la
  condición que dispara la migración, no un reparto entre niveles. Aclaración: `lote3-A.csv` conserva la
  decisión original del lote (excluido por CE4); la fila de `armonizacion.csv` la cambia a incluido, y
  ese es el destino de `registro.csv` (columna `fuente_decision`: `lote3-A.csv; armonizacion.csv`).
- **`ELY9YAAQ`** (citado el 2026-11-14 como `courageux-sudan_studying_2024` en `02-estado-del-arte.tex:38`,
  `:203` y `:205`, `03-metodologia.tex:140` y `04-propuesta.tex:41` y `:116`; el 2026-11-18, en
  `04-propuesta.tex:45` y en la tabla del anexo, `anexo-revision.tex:108`): se mantenía incluido por
  E4.3(c). Argumento contrario: la energía se estima por componente de infraestructura (Tabla VI, PDF
  p. 7), no por servicio o contenedor; con una lectura estricta de E4.3(c) caería en CE4 (a).
  **Confirmación de los autores:** Confirmada (2026-11-18): incluido por E4.3(c). CE4 (E4.3 a) exige que el
  aporte principal sea decidir dónde se ejecutan los servicios, sin aporte de medición; aquí el aporte
  principal es un método de estimación de la energía y las emisiones de aplicaciones de microservicios en
  fog, que compara cuatro simuladores con mediciones reales y ensambla modelos validados (PDF pp. 2–5), y
  la comparación nube frente a fog es su caso de uso (PDF p. 6). La frontera (energía por componente de
  infraestructura, no por servicio) pesa en la calidad y en la síntesis, no en la elegibilidad.
- **`ETCED4GD`, `LMZZLYG5`, `NWDYEGS9`, `R3BKH983`**: se mantienen incluidos; E4.3-bis resuelve la
  frontera que el lote 3-B anotó en cada uno (redes de un solo nivel con la energía como objetivo o
  restricción). **Confirmación de los autores:** Confirmada (2026-11-18) en los cuatro, comprobado en el
  PDF que ninguno tiene nube ni otro nivel en el escenario: `ETCED4GD`, federación fog de dos centros de
  datos con la energía de los nodos como objetivo (PDF pp. 2, 10); `LMZZLYG5`, red edge de un nivel con la
  energía como restricción (ec. 23, PDF p. 7); `NWDYEGS9`, red MEC de diez nodos con la energía como
  objetivo conjunto (PDF pp. 1, 10); `R3BKH983`, red edge de 4 a 20 nodos con la energía del sistema como
  objetivo (PDF pp. 3, 12).
- **`ZI97FKET`** (frontera que E4.3-bis deja abierta, protocolo §15): desplaza réplicas entre instancias
  locales y de nube dentro de un clúster híbrido; si lo local y la nube son niveles distintos, le
  corresponde (a). **Confirmación de los autores:** Confirmada la inclusión (2026-11-18). La parte local
  (centro de datos de la universidad) y la de AWS son dos centros de datos unidos en un mismo clúster (PDF
  p. 3), no niveles del continuo edge–fog–nube: es desplazamiento entre centros de datos por energía
  renovable, que E4.3-bis (1) mantiene en (b). Frontera CI3: la plataforma está hecha para servicios
  cloud-native en contenedores y la decisión es por réplica de servicio (PDF pp. 1–3, 5); que el caso de
  prueba tenga un solo servicio (PDF p. 7) es un límite de calidad, no de objeto, a diferencia de
  `RPULKEBA`.

### Cambio al confirmar las inclusiones

- **`DUEP8RSF`** (incluido por el lote B con la frontera CI3 anotada para los autores). **Confirmación de
  los autores:** Cambiada (2026-11-18): excluido por CI3 (no se cumple). El sistema probado es una
  aplicación de sensores productores, un backend de RabbitMQ con MongoDB y consumidores (PDF p. 2), y el
  objeto es la configuración del broker; el texto nunca lo presenta como un sistema de microservicios y la
  palabra solo aparece como contexto (PDF p. 1). Mencionar la palabra no basta; es la misma vara que
  excluye `RPULKEBA`. Cambio en `armonizacion.csv`.

Las 48 inclusiones que quedan (las siete de arriba y otras 41) se comprobaron una por una contra la ficha
y la fila de cada estudio (CI1 y CI2 con el tipo de documento y la lengua de Zotero, CI5 con el año); el
motivo de cada una está en `confirmaciones.csv`. Las fronteras que los lotes anotaron (`EK2P5EXC`, solo su §3.8; `57AIHYEQ`,
`9NQPJE64`, `QTP7YREF` y `Y2HZD6TC` con CI3; `4ILWDXXW`, `6N7IZBJ6` y `LDK3MY44`, tácticas sin
evaluación propia) se resolvieron a favor de la inclusión: CI4 admite una táctica propuesta y la falta
de evaluación es un asunto de calidad (E3.3), no de elegibilidad.
