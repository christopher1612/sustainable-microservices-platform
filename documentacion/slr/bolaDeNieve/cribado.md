# Bola de nieve, nivel 1: cribado de título y resumen

**Etapa:** título y resumen. **Estado:** primer cribado, provisional hasta el segundo cribado independiente y la adjudicación.
**Criterios:** `documentacion/protocoloRevisionSistematica.md` §6–7 y reglas del 2026-10-18 (`documentacion/slr/ola1-A.md`).
La evidencia es una frase literal del resumen (o del título cuando no hay resumen); el guion `cr02_tabla.py` lo comprueba.

## Balance

| Resultado | Registros |
|---|---:|
| incluir | 9 |
| frontera | 12 |
| excluir | 120 |
| total | 141 |

| Criterio de exclusión | Registros |
|---|---:|
| no-CI3 | 53 |
| CE6 | 32 |
| no-CI4 | 10 |
| CE3 | 9 |
| CE4 | 7 |
| CE1 | 6 |
| CE7 | 3 |

| Clase (incluir y frontera) | Registros |
|---|---:|
| operacional | 9 |
| arquitectónica | 6 |
| medición | 3 |
| plataforma | 3 |

## Decisiones

| id | clave | decisión | criterio | clase | evidencia | nota |
|---|---|---|---|---|---|---|
| BN001 | `10.1007/978-3-030-59155-7_16` | excluir | CE6 | - | calculates 10 structural service-based metrics proposed in scientific literature | Mantenibilidad; «green» es un color de umbral. |
| BN002 | `10.1007/978-3-030-73203-5_3` | excluir | no-CI3 | - | Software Sustainability in the Age of Everything as a Service | Sin resumen; el título no establece microservicios. |
| BN003 | `10.1007/978-3-030-78142-2_17` | excluir | CE6 | - | Jolie and LEMMA: Model-Driven Engineering and Programming Languages Meet on Microservices | Sin resumen; decidido sobre el título. |
| BN004 | `10.1007/978-3-030-86653-2_47` | excluir | no-CI3 | - | Toward a Security IoT Platform with High Rate Transmission and Low Energy Consumption | Sin resumen; plataforma IoT de seguridad. |
| BN005 | `10.1007/978-3-030-96308-8_15` | excluir | CE6 | - | Performance Evaluation of Microservices Featuring Different Implementation Patterns | Sin resumen; decidido sobre el título. |
| BN006 | `10.1007/978-3-031-07472-1_6` | frontera | no-CI3/CI | arquitectónica | Towards Greener Applications: Enabling Sustainable-aware Cloud Native Applications Design | Sin resumen; diseño cloud-native verde, puede tratar microservicios. |
| BN007 | `10.1007/978-3-031-15074-6_14` | excluir | no-CI3 | - | The Impact of Dynamic Storage Allocation on CPython Execution Time | Sin resumen. |
| BN008 | `10.1007/978-3-031-16092-9_6` | excluir | CE6 | - | Failure Root Cause Analysis for Microservices, Explained | Sin resumen; decidido sobre el título. |
| BN009 | `10.1007/978-3-031-45645-9_25` | excluir | CE6 | - | An Ontology Population Framework for the Ontology of Microservices Architecture Concepts | Sin resumen; decidido sobre el título. |
| BN010 | `10.1007/978-3-031-48885-6_6` | excluir | CE6 | - | Kubernetes-in-the-Loop: Enriching Microservice Simulation Through Authentic Container Orchestration | Sin resumen; decidido sobre el título. |
| BN011 | `10.1007/978-3-031-70797-1_13` | excluir | CE6 | - | Performance Impact of Microservice Granularity Decisions | Sin resumen; granularidad sin energía en el título. |
| BN012 | `10.1007/978-3-031-70797-1_16` | excluir | no-CI3 | - | Software Architecture Assessment for Sustainability: A Case Study | Sin resumen. |
| BN013 | `10.1007/978-3-031-71769-7_8` | excluir | no-CI3 | - | Ten Years of Teaching Empirical Software Engineering in the Context of Energy-Efficient Software | Sin resumen. |
| BN014 | `10.1007/978-3-031-87647-9_39` | excluir | CE6 | - | Transforming E-commerce: A Microservices-Based Taxonomy for Cloud Applications | Sin resumen. |
| BN015 | `10.1007/978-3-032-04403-7_11` | excluir | CE6 | - | Autonomic Microservice Management via Agentic AI and MAPE-K Integration | Sin resumen. |
| BN016 | `10.1007/978-3-032-04403-7_16` | excluir | CE6 | - | Assessing the Impact of Asynchronous Communication on Resilience and Robustness | Sin resumen. |
| BN017 | `10.1007/978-3-032-04403-7_9` | excluir | CE6 | - | Temporal Network Analysis of Microservice Architectural Degradation | Sin resumen. |
| BN018 | `10.1007/978-3-032-16234-2_33` | excluir | CE6 | - | A Practitioners Exploratory Study of Microservices Operational Stability | Sin resumen. |
| BN019 | `10.1007/978-3-032-19157-1_3` | frontera | no-CI3/CI | arquitectónica | Green API Patterns | Sin resumen; patrones de API verdes, pertinentes a tácticas de comunicación; no consta que el objeto sean microservicios. |
| BN020 | `10.1007/978-3-032-20631-2_3` | excluir | no-CI3 | - | Towards an Architectural Perspective for Sustainability: Bundle the Needs from Industry | Sin resumen. |
| BN021 | `10.1007/978-3-032-22914-4_5` | excluir | no-CI3 | - | Energy-Efficient Cloud Computing for Carbon Footprint Reduction: A Scientometric Analysis | Sin resumen. |
| BN022 | `10.1007/978-3-032-24513-7_11` | excluir | CE6 | - | Schema Evolution and Isolation in Decentralized Microservice Datastores | Sin resumen. |
| BN023 | `10.1007/978-3-032-24513-7_12` | excluir | CE6 | - | CPU Consumption in Microservices-Based and Monolithic Applications | Sin resumen; consumo de CPU sin energía en el título. |
| BN024 | `10.1007/978-3-032-24513-7_13` | excluir | CE6 | - | Memory Consumption in Microservices Based and Monolithic Applications | Sin resumen. |
| BN025 | `10.1007/978-3-032-27705-3_8` | excluir | CE6 | - | Dynamic Workload Prediction for Containerized Micro Services | Sin resumen. |
| BN026 | `10.1007/978-3-032-36587-3_14` | excluir | no-CI3 | - | Green Software Engineering: A Systematic Mapping of Design Impacts on Energy Consumption | Sin resumen; mapeo general, no de microservicios. |
| BN027 | `10.1007/978-3-032-39143-8_5` | excluir | no-CI3 | - | Ensuring Safe and Repeatable Feature Activation for Energy Adaptation | Sin resumen. |
| BN028 | `10.1007/978-3-032-39236-7_24` | excluir | no-CI3 | - | Dynamic Software Product Line for Improving Energy Efficiency of Cloud Applications | Sin resumen. |
| BN029 | `10.1007/978-3-032-39236-7_37` | frontera | no-CI3/CI | arquitectónica | Evaluating Green API Patterns Impact Based on the Open Data Hub Request Logs | Sin resumen; evaluación de patrones de API verdes; no consta que el objeto sean microservicios. |
| BN030 | `10.1007/978-981-95-5012-8_31` | excluir | no-CI3 | - | A Non-Intrusive Framework for Deferred Integration of Cloud Patterns in Energy-Efficient Data-Sharing Pipelines | Sin resumen. |
| BN031 | `10.1007/978-981-97-0669-3_26` | excluir | CE3 | - | Blockchain and IoT for Enhanced Traceability in Waste Treatment Processes | Sin resumen; dominio. |
| BN032 | `10.1007/978-981-97-3242-5_28` | excluir | CE3 | - | Smart Farming Based on IoT-Edge Computing | Sin resumen; dominio. |
| BN033 | `10.1007/978-981-99-2322-9_18` | excluir | CE6 | - | Empirical Evaluation of Microservices Architecture | Sin resumen; decidido sobre el título. |
| BN034 | `10.1007/s00500-023-09159-9` | excluir | no-CI3 | - | Reinforcement learning-based multi-objective energy-efficient task scheduling in fog-cloud industrial IoT-based systems | Sin resumen. |
| BN035 | `10.1007/s00521-022-07596-5` | excluir | no-CI3 | - | Optimizing deadline violation time and energy consumption of IoT jobs in fog–cloud computing | Sin resumen. |
| BN036 | `10.1007/s00607-021-00930-0` | excluir | no-CI3 | - | Energy-makespan optimization of workflow scheduling in fog–cloud computing | Sin resumen. |
| BN037 | `10.1007/s00607-022-01108-y` | excluir | no-CI3 | - | Energy-efficient scheduling based on task prioritization in mobile fog computing | Sin resumen. |
| BN038 | `10.1007/s10586-021-03263-x` | excluir | no-CI3 | - | Energy-aware routing considering load balancing for SDN | Sin resumen. |
| BN039 | `10.1007/s10586-022-03661-9` | excluir | CE6 | - | Deep reinforcement learning-based microservice selection in mobile edge computing | Sin resumen. |
| BN040 | `10.1007/s10586-022-03751-8` | excluir | no-CI3 | - | An energy-aware service placement strategy using hybrid meta-heuristic algorithm in iot environments | Sin resumen. |
| BN041 | `10.1007/s10586-023-04192-7` | excluir | CE3 | - | Microservices enabled bidirectional fault-tolerance scheme for healthcare internet of things | Sin resumen; dominio. |
| BN042 | `10.1007/s10586-024-04710-1` | excluir | no-CI3 | - | Optimizing edge server placement and allocation for enhanced energy efficiency | Sin resumen. |
| BN043 | `10.1007/s10723-024-09788-w` | incluir | CI | operacional | Energy-aware Scheduling Algorithm for Microservices in Kubernetes Clouds | Sin resumen; scheduling energético de microservicios en clúster. |
| BN044 | `10.1007/s10723-024-09789-9` | incluir | CI | operacional | Analyzing Energy-Efficient and Kubernetes-Based Autoscaling of Microservices Using Probabilistic Model Checking | Sin resumen; autoescalado energético de microservicios. |
| BN045 | `10.1007/s11036-023-02269-6` | excluir | no-CI3 | - | Dynamic System Reconfiguration in Stable and Green Edge Service Provisioning | Sin resumen. |
| BN046 | `10.1007/s11227-020-03476-8` | excluir | no-CI3 | - | A latency-aware and energy-efficient computation offloading in mobile fog computing | Sin resumen. |
| BN047 | `10.1007/s11227-022-04967-6` | excluir | CE6 | - | A performance modeling framework for microservices-based cloud infrastructures | Sin resumen. |
| BN048 | `10.1007/s11227-024-06364-7` | excluir | no-CI3 | - | Sustainable edge computing with mobile crowd computing | Sin resumen. |
| BN049 | `10.1007/s11276-024-03820-3` | excluir | no-CI3 | - | an energy-efficient and QoS-guaranteed edge task scheduling approach based on deep reinforcement learning | Sin resumen. |
| BN050 | `10.1007/s11277-024-10883-0` | excluir | no-CI3 | - | Method for Dynamic Service Migration in Mobile Edge Computing Systems | Sin resumen. |
| BN051 | `10.1016/b978-0-443-34109-0.00011-5` | excluir | CE6 | - | Microsegmentation for containerized microservices in edge computing | Sin resumen; seguridad. |
| BN052 | `10.1016/j.comnet.2022.109127` | excluir | no-CI3 | - | Energy-efficient fuzzy data offloading for IoMT | Sin resumen. |
| BN053 | `10.1016/j.comnet.2023.109603` | excluir | no-CI3 | - | Delay and energy aware task scheduling mechanism for fog-enabled IoT applications | Sin resumen. |
| BN054 | `10.1016/j.compeleceng.2026.111212` | excluir | no-CI3 | - | A systematic literature review on energy efficiency in serverless environments | Sin resumen; serverless, no microservicios. |
| BN055 | `10.1016/j.energy.2022.123701` | excluir | no-CI3 | - | Understanding the energy consumption of information and communications equipment | Sin resumen. |
| BN056 | `10.1016/j.energy.2022.125495` | excluir | no-CI3 | - | Sustainability analysis of zero energy consumption data centers | Sin resumen. |
| BN057 | `10.1016/j.future.2022.03.027` | excluir | CE3 | - | Context-aware data generation and forwarding for edge-based microservices over shared IoT infrastructure | Sin resumen; hogar inteligente. |
| BN058 | `10.1016/j.future.2022.07.024` | excluir | no-CI3 | - | Deep Reinforcement Learning for energy-aware task offloading in join SDN-Blockchain 5G massive IoT edge network | Sin resumen. |
| BN059 | `10.1016/j.future.2024.03.010` | excluir | CE6 | - | Microservice instances selection and load balancing in fog computing using deep reinforcement learning approach | Sin resumen. |
| BN060 | `10.1016/j.infsof.2022.106996` | excluir | CE6 | - | Improving microservices extraction using evolutionary search | Sin resumen. |
| BN061 | `10.1016/j.infsof.2023.107316` | excluir | no-CI3 | - | Sustainable software engineering: Reflections on advances in research and practice | Sin resumen. |
| BN062 | `10.1016/j.iot.2023.100777` | excluir | CE6 | - | Cloud–edge microservices architecture and service orchestration | Sin resumen. |
| BN063 | `10.1016/j.iot.2026.102120` | excluir | CE3 | - | Cloud-edge collaborative microservices architecture for renewable energy monitoring | Sin resumen; plantas de energía. |
| BN064 | `10.1016/j.joule.2023.09.004` | excluir | no-CI3 | - | The growing energy footprint of artificial intelligence | Sin resumen. |
| BN065 | `10.1016/j.jss.2020.110798` | excluir | CE6 | - | A Systematic Mapping Study on Microservices Architecture in DevOps | Sin resumen. |
| BN066 | `10.1016/j.jss.2021.110924` | excluir | CE6 | - | A Kubernetes controller for managing the availability of elastic microservice based stateful applications | Sin resumen. |
| BN067 | `10.1016/j.jss.2022.111351` | excluir | CE4 | - | iFogSim2: An extended iFogSim simulator for mobility, clustering, and microservice management in edge and fog computing environments | Sin resumen; simulación del continuo edge-fog. |
| BN068 | `10.1016/j.jss.2022.111521` | excluir | CE6 | - | Revisiting the practices and pains of microservice architecture in reality | Sin resumen. |
| BN069 | `10.1016/j.jss.2024.112303` | excluir | no-CI3 | - | Impact on energy consumption of design patterns, code smells and refactoring techniques: A systematic mapping study | Sin resumen; mapeo general, no de microservicios. |
| BN070 | `10.1016/j.scs.2022.104322` | excluir | no-CI3 | - | Future data center energy-conservation and emission-reduction technologies | Sin resumen. |
| BN071 | `10.1016/j.suscom.2021.100603` | excluir | no-CI3 | - | Investigating the impact on execution time and energy consumption of developing with Spring | Sin resumen. |
| BN072 | `10.1051/itmconf/20268701017` | excluir | no-CI4 | - | These methods aim to improve quality of service (QoS), lower operational costs and energy use | Encuesta de gestión de recursos; energía como beneficio. |
| BN073 | `10.1109/access.2021.3075973` | excluir | CE4 | - | This paper presents a Dynamic Energy cost and Carbon emission-efficient Application placement method (DECA) for ECs. | Colocación en el continuo edge. |
| BN074 | `10.1109/access.2022.3214229` | excluir | CE3 | - | This paper presents a middleware for energy management systems, based on the concept of edge computing for smart homes. | Hogar. |
| BN075 | `10.1109/aiei69164.2026.11497468` | excluir | no-CI4 | - | Nevertheless, the current studies are mostly concerned with runtime performance, energy usage, and anomaly detection | Métricas de construcción; energía solo como contexto. |
| BN076 | `10.1109/apcit62007.2024.10673474` | excluir | CE4 | - | aiming to reduce power usage and data transfer costs | Colocación en fog. |
| BN077 | `10.1109/cac59555.2023.10451518` | excluir | CE3 | - | this paper proposes a cloud-native based task scheduling and resource allocation strategy | Internet de vehículos. |
| BN078 | `10.1109/ccgridw69005.2026.00036` | excluir | CE7 | - | This paper describes the implementation artifact of Spanergy | Apéndice de artefacto del estudio G8UK2MG7 (en los 41); se conserva el informe completo. |
| BN079 | `10.1109/comsnets56262.2023.10041344` | excluir | CE4 | - | allows the efficient allocation of resources within the continuum | Scheduling en el continuo. |
| BN080 | `10.1109/globecom54140.2023.10437798` | incluir | CI | operacional | we minimize the energy consumption of the active servers in the data center by optimally managing the various container states | Estados de contenedor (caliente o frío) de microservicios en edge genérico. |
| BN081 | `10.1109/icses66558.2026.11479071` | excluir | no-CI4 | - | resulting in inefficient uses of cost, latency, or energy | Resultados sin energía. |
| BN082 | `10.1109/jiot.2020.2964405` | excluir | no-CI4 | - | optimize for performance while reducing costs and energy usage is still a challenge | Energía como desafío. |
| BN083 | `10.1109/jiot.2021.3103053` | excluir | CE4 | - | The experimental results show that Con-Pi outperforms others in enhancing response time and managing energy usage and computing resources through its distributed offloading model. | Marco edge-fog de descarga. |
| BN084 | `10.1109/jsyst.2020.2981095` | excluir | CE3 | - | This article proposes a microservice-based architecture for an energy management system (MS-EMS) | Sistema de gestión energética. |
| BN085 | `10.1109/ms.2021.3115642` | excluir | CE1 | - | IEEE Transactions on Sustainable Computing | Sin resumen; anuncio de revista en IEEE Software. |
| BN086 | `10.1109/netsoft57336.2023.10175438` | excluir | no-CI4 | - | which is critical to reducing energy consumption and resource wastage | Energía como motivación; resultados sin energía. |
| BN087 | `10.1109/percomworkshops59983.2024.10502788` | incluir | CI | operacional | This paper proposes a framework LEASE that dynamically schedules resources in serverless functions catering to different microservices | Scheduling con energía en edge genérico; resultados centrados en tiempo; confirmar a texto completo. |
| BN088 | `10.1109/sc41405.2020.00082` | incluir | CI | operacional | It can proactively determine the power budget tailored to each individual microservice. | Gestión de potencia por microservicio. |
| BN089 | `10.1109/tcset49122.2020.235378` | excluir | no-CI4 | - | which provide higher performance and small latencies, as well as better scalability, energy-efficiency and autarky | Energía como beneficio. |
| BN090 | `10.1109/tsusc.2020.3014943` | incluir | CI | operacional | Taking advantage of microservices and renewable energy, we propose a self-adaptive approach for the resource management of interactive workloads and batch workloads. | Brownout de microservicios opcionales y energía renovable. |
| BN091 | `10.1145/3412841.3441888` | frontera | CI/no-CI4 | operacional | it is still a challenge to dynamically deploy them according to devices' heterogeneity and energy consumption concerns | Resumen truncado en la fuente; el título anuncia un enfoque de ahorro; misma línea que SGGNRE7P y 2ELB7TYN (en los 41). |
| BN092 | `10.1145/3539606` | excluir | no-CI4 | - | Scheduling approaches are designed based on different Quality of Service (QoS) parameters to provide limited response time, efficient energy consumption | Encuesta de scheduling de Kubernetes. |
| BN093 | `10.1177/14727978251337977` | excluir | CE3 | - | The functional modules of the platform also adopt microservice architecture design. | Ingeniería subterránea. |
| BN094 | `10.1186/s42162-024-00385-5` | excluir | no-CI3 | - | This study proposes a Systematic Literature Review (SLR) to examine technological enablers, design choices, management strategies and Computational Challenges of DTs in Smart Energy Systems | Gemelos digitales. |
| BN095 | `10.14569/ijacsa.2021.0120767` | frontera | CI/no-CI4 | arquitectónica | This design optimizes the transmission rate, power consumption and transmission bandwidth | Diseño brokerless con gRPC; la energía es un objetivo declarado del diseño; mismo grupo que A6UDCVFI (en los 41). |
| BN096 | `10.14569/ijacsa.2021.0120768` | excluir | no-CI4 | - | power redundancy and system expansion | Energía lateral. |
| BN097 | `10.14778/3476311.3476360` | excluir | no-CI4 | - | recent work in GNOSIS incorporates optimization techniques like adaptive scheduling, energy efficiency, and content-driven windows | Energía lateral. |
| BN098 | `10.23919/cnsm59352.2023.10327839` | excluir | CE4 | - | we propose a novel federate optimisation algorithm for multi-domain scheduling of fog-native microservice workflows | Scheduling en el continuo. |
| BN099 | `10.3389/fdgth.2025.1694839` | excluir | no-CI4 | - | However, gaps persist in cross-border care, sustainability, and artificial intelligence integration. | Revisión de sistemas de salud. |
| BN100 | `10.3390/app162110988` | frontera | CI/CE4 | medición | relates the manual interventions removed to deployment latency, CPU, memory and estimated power consumed by each of its functional roles | Atribución de potencia estimada por componente de orquestación sobre Kubernetes. |
| BN101 | `10.3390/s20061714` | excluir | CE4 | - | The goal of this work is to support the optimal allocation of microservices | Scheduling en cloud-fog-IoT. |
| BN102 | `10.3390/s21041378` | excluir | no-CI3 | - | two container orchestration tools (i.e., Docker Swarm and Kubernetes) are tested and compared on a baseline IoT gateways testbed | Contenedores en pasarelas IoT; no son sistemas de microservicios. |
| BN103 | `10.3390/su162411052` | frontera | CI/no-CI4 | arquitectónica | with the aim of diminishing obsolescence, we developed and customized one application that runs independently of systems and takes advantage of the existing computing structures | Atributo verde no energético (obsolescencia y residuos electrónicos); análogo a J2CF6BGT. |
| BN104 | `10.37256/cm.5120243085` | excluir | no-CI3 | - | Cloud services are increasingly available through containers due to their scalability, portability, and reliable deployment, particularly in microservices and smart vehicles. | Migración de contenedores en simulación. |
| BN105 | `10.4230/lipics.esem.2026.30` | incluir | CI | medición | This study empirically investigates whether ten widely recognized performance antipatterns, as defined by Smith and Williams, affect power consumption and energy-related behavior in containerized environments. | Versión arbitrada de arXiv:2602.12079. |
| BN106 | `10.5220/0013560100003964` | incluir | CI | plataforma | (ii) containerized microservices MVC applications written in different programming languages | Estimación de energía con PowerAPI en contenedores. |
| BN107 | `10.52783/jisem.v10i63s.13805` | frontera | CI/no-CI4 | arquitectónica | evaluating sustainability implications across operational, technical, and environmental dimensions | Migración a microservicios con evaluación ambiental declarada; confirmar si hay métrica. |
| BN108 | `10.58429/pgjsrt.v4n2a218` | excluir | no-CI3 | - | containerized microservices and federated learning approaches also enable seamless integration | Revisión de fog y cloud. |
| BN109 | `10.62660/bcstu/4.2025.155` | excluir | CE6 | - | The findings of this study can serve as an analytical basis for designing sustainable microservice architectures | «Sustainable» en sentido de continuidad. |
| BN110 | `10.71229/pt97m783` | excluir | no-CI3 | - | Today, cloud computing, edge intelligence, microservices, serverless computing, and federated artificial intelligence rely on distributed systems | Sistemas distribuidos en general. |
| BN111 | `10.7717/peerj-cs.695` | excluir | CE6 | - | Most proposed metrics were about the product | Granularidad sin energía. |
| BN112 | `s2:354fbfe113895000d944dbe388cd19b80a1f93ae` | excluir | CE6 | - | CRISP: Critical Path Analysis of Large-Scale Microservice Architectures | Sin resumen; rendimiento. |
| BN113 | `s2:787c9dac32e18c69bd408068e908f90636e9c9e7` | excluir | no-CI3 | - | Advancing Environmental Sustainability in Data Centers by Proposing Carbon Depreciation Models | Sin resumen. |
| BN114 | `s2:a147df8e35713f91c3861da80d96244ea9c17b21` | excluir | no-CI3 | - | Energy Eﬀicient Time Series Anomaly Detection | Sin resumen. |
| BN115 | `s2:b6a6687e7da3e0f7a845d4a5d4b358933b1b197b` | excluir | CE6 | - | MiSim - A Lightweight and Extensible Simulator for a Scenario-Based Resilience Evaluation of Microservice Architectures | Sin resumen. |
| BN116 | `s2:b700eee8c7fcaae6f5cec5f5afdabb316b13e7dd` | excluir | no-CI3 | - | Beyond Carbon: A Call for Research on the Impacts of Computing Systems on Human Health | Sin resumen. |
| BN117 | `s2:e70b87c77199b5889f165715473badfd3a6208e4` | frontera | no-CI3/CI | plataforma | Extending the OpenTelemetry Java Auto-Instrumentation Agent to Publish Green Software Metrics | Sin resumen; observabilidad con métricas verdes; no consta el objeto microservicio ni el arbitraje (boletín Softwaretechnik-Trends). |
| BN118 | `txt:aneggipptamenergyawareperformanceandqualityassessmentpipelin` | frontera | CI/CE7 | plataforma | Pptam η: Energy aware performance and quality assessment pipeline for container based api | Referencia sin DOI no resuelta; posible versión previa de DHXHSJRB (en los 41). |
| BN119 | `txt:davidpattersonjosephgonzalezquoclechenlianglluismiquelmungui` | excluir | no-CI3 | - | Carbon emissions an | Referencia sin DOI; aprendizaje automático. |
| BN120 | `txt:ghofranichallengesofmicroservicesarchitectureasurveyonthesta` | excluir | CE6 | - | Challenges of microservices architecture: A survey on the state of the practice | Referencia sin DOI. |
| BN121 | `txt:githubcoliniankingpowerstatpowerstatmeasuresthepowerconsumpt` | excluir | CE1 | - | GitHub—ColinIanKing/Powerstat | Herramienta en GitHub; no es un estudio. |
| BN122 | `txt:gottliebhowtoeffectivelyusecachingtoimprovemicroservicesperf` | excluir | CE6 | - | How to effectively use caching to improve microservices performance | Referencia sin DOI. |
| BN123 | `txt:isthereawaveofgreensoftwarelegislationandstandardscomingourw` | excluir | CE1 | - | Is there a wave of green software legislation and standards coming our way? Green Software Foundation | Entrada de blog. |
| BN124 | `txt:kerngreensoftwareandgreensoftwareengineeringdefinitionsmeasu` | excluir | no-CI3 | - | Green software and green software engineering - definitions, measurements, and quality aspects | Referencia sin DOI. |
| BN125 | `txt:lewismicroservices2026` | excluir | CE1 | - | Lewis  Microservices  2026 | Artículo divulgativo sin método. |
| BN126 | `txt:liue3energyefficientmicroservicesonsmartnicacceleratedserver` | frontera | CI/CE2 | operacional | E3: Energy-efficient microservices on SmartNIC-accelerated servers | Referencia sin DOI y sin año; ejecución de microservicios en SmartNIC; verificar año (CI5) y CE2. |
| BN127 | `txt:liumpeterskrishnamurthyaphothilimthanapme3energyefficientmic` | excluir | CE7 | - | E3: energy-efficient microservices on smartnic-accelerated servers | Misma obra que BN126. |
| BN128 | `txt:liuzerocarboncloudvisionandopportunitiesieeetranssustaincomp` | excluir | no-CI3 | - | Zero-carbon cloud: Vision and opportunities | Referencia sin DOI. |
| BN129 | `txt:mavromatiscomputingwithinlimitsanempiricalstudyofenergyconsu` | excluir | no-CI3 | - | Computing within limits: an empirical study of energy consumption in ml training and inference | Referencia sin DOI. |
| BN130 | `txt:meadowsfleetfinegrainedlightweightenergyestimatetracingformi` | incluir | CI | medición | FLEET: Fine-grained, Lightweight Energy Estimate Tracing for Microservice Architectures | Referencia sin DOI no resuelta; localizar la obra y su tipo (CI1). |
| BN131 | `txt:mohammadshahradanddavidwentzlaff2017towardsdeployingdecommis` | excluir | no-CI3 | - | Towards deploying decommissioned mobile devices as cheap energy-efficient compute nodes | Referencia sin DOI. |
| BN132 | `txt:newmanbuildingmicroservicesdesigningfinegrainedsystems2021` | excluir | CE1 | - | Building Microservices: Designing Fine-Grained Systems | Libro. |
| BN133 | `txt:pescecloudcomputingscomingenergycrisisthecloudselectricityne` | excluir | no-CI3 | - | Cloud Computing’s Coming Energy Crisis | Artículo divulgativo. |
| BN134 | `txt:peslalzexperimentalanalysisofoptimizationtechniquesforenergy` | excluir | no-CI3 | - | Experimental analysis of optimization techniques for energy efficiency in distributed systems | Referencia sin DOI. |
| BN135 | `txt:richardsonmicroservicespatternswithexamples2020` | excluir | CE1 | - | Microservices Patterns with Examples | Libro. |
| BN136 | `txt:sallouenergibridgeempoweringsoftwaresustainabilitythroughcro` | excluir | no-CI3 | - | Energibridge: empowering software sustainability through cross-platform energy measurement | Referencia sin DOI; preprint. |
| BN137 | `txt:singhgreeneredgewithaidrivenworkloadschedulingsustaincomputi` | excluir | no-CI3 | - | Greener edge with AI-driven workload scheduling | Referencia sin DOI. |
| BN138 | `txt:srikantaiahskansalaandzhaof2008january7energyawareconsolidat` | excluir | no-CI3 | - | Energy Aware Consolidation for Cloud Computing | Referencia sin DOI; 2008. |
| BN139 | `txt:uzochukwuawarenessandutilisationofgreensoftwareengineeringpr` | excluir | no-CI3 | - | Awareness and utilisation of green software engineering practices among computer education students | Referencia sin DOI. |
| BN140 | `txt:wangcarbonawarekubernetesforgreencloudnativeplatformsfutureg` | frontera | no-CI3/CI | operacional | Carbon-aware Kubernetes for green cloudnative platforms | Referencia sin DOI; plataforma cloud-native consciente del carbono; no consta el objeto microservicio. |
| BN141 | `txt:zhangcrispcriticalpathanalysisoflargescalemicroservicearchit` | excluir | CE7 | - | CRISP: Critical Path Analysis of Large-Scale Microservice Architectures | Misma obra que BN112. |
