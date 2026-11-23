# Búsqueda suplementaria en fuentes abiertas: cribado de título y resumen

**Etapa:** título y resumen. **Estado:** primer cribado, provisional hasta el segundo cribado independiente y la adjudicación.
**Criterios:** `documentacion/protocoloRevisionSistematica.md` §6–7 y reglas del 2026-10-18 (`documentacion/slr/ola1-A.md`).
La evidencia es una frase literal del resumen (o del título cuando no hay resumen); el guion `cr02_tabla.py` lo comprueba.

## Balance

| Resultado | Registros |
|---|---:|
| incluir | 25 |
| frontera | 16 |
| excluir | 278 |
| total | 319 |

| Criterio de exclusión | Registros |
|---|---:|
| no-CI3 | 78 |
| CE3 | 68 |
| CE6 | 52 |
| no-CI4 | 31 |
| CE4 | 29 |
| CE1 | 12 |
| CE2 | 3 |
| CE5 | 3 |
| CE7 | 2 |

| Clase (incluir y frontera) | Registros |
|---|---:|
| operacional | 27 |
| medición | 5 |
| arquitectónica | 4 |
| mixta | 4 |
| plataforma | 1 |

## Decisiones

| id | clave | decisión | criterio | clase | evidencia | nota |
|---|---|---|---|---|---|---|
| BS001 | `10.1002/9781394474264.ch6` | excluir | CE6 | - | create zero-downtime deployments in an enterprise setting | Despliegue sin energía. |
| BS002 | `10.1002/cpe.8035` | excluir | no-CI3 | - | In a containerized cloud, traditional resource management strategies are typically used to allocate and migrate virtual machines. | Gestión de contenedores y VM; microservicios solo como motivación. |
| BS003 | `10.1002/dac.5296` | excluir | no-CI3 | - | a comprehensive survey on SDN for various smart applications is presented | Encuesta de SDN. |
| BS004 | `10.1002/itl2.70203` | excluir | no-CI4 | - | Although quantifiable gains like latency and energy savings are reserved for future evaluation | Energía sin evaluar. |
| BS005 | `10.1002/smr.70098` | excluir | CE1 | - | This special issue comprises a selected set of high-quality and extended articles | Editorial de número especial. |
| BS006 | `10.1002/spe.3012` | excluir | CE1 | - | We are pleased to present a special issue | Editorial de número especial. |
| BS007 | `10.1007/978-3-030-41705-5_14` | excluir | CE6 | - | TeaStore: A Micro-Service Reference Application for Research Use | Sin resumen; aplicación de referencia, decidido sobre el título. |
| BS008 | `10.1007/978-3-031-06156-1_47` | excluir | CE6 | - | Collaborative, Distributed, Scalable and Low-Cost Platform Based on Microservices | Sin resumen; decidido sobre el título. |
| BS009 | `10.1007/978-3-031-50583-6_3` | excluir | CE6 | - | Scheduling of Containerized Resources for Microservices in Cloud | Sin resumen; decidido sobre el título. |
| BS010 | `10.1007/978-3-031-90065-5_26` | excluir | no-CI3 | - | A Communication-Aware and Energy-Efficient Genetic Programming Based Method for Dynamic Resource Allocation in Clouds | Sin resumen; el título no establece microservicios. |
| BS011 | `10.1007/978-3-031-92184-1_10` | excluir | no-CI3 | - | Engineering of Sustainability with Existing Levers in Cloud Services | Sin resumen. |
| BS012 | `10.1007/978-3-032-03859-3_50` | excluir | CE4 | - | Optimizing Fog Resource Allocation with Dynamic Microservices Placement | Sin resumen; colocación en fog. |
| BS013 | `10.1007/978-3-032-14518-5_28` | excluir | no-CI3 | - | This study investigates the practical adoption of green coding practices in organizations in Finland and globally | Prácticas de green coding; microservicios solo como una práctica. |
| BS014 | `10.1007/978-3-032-19239-4_5` | frontera | CI/no-CI4 | plataforma | Optimizing CI/CD Pipelines for Microservices in High-Availability Azure Environments with Sustainable Development Principles | Sin resumen; no consta si «sustainable» es ambiental. |
| BS015 | `10.1007/978-3-032-28293-4_32` | excluir | no-CI3 | - | GreenKube: Carbon-Aware Scheduling of AI Workloads in Kubernetes | Sin resumen; cargas de aprendizaje automático, no microservicios. |
| BS016 | `10.1007/978-981-15-9343-7_17` | excluir | CE4 | - | An Efficient Micro-Service Placement Scheme Based on Fuzzy System for Edge-Enabled Digital Signage Service | Sin resumen; colocación en edge. |
| BS017 | `10.1007/978-981-95-5015-9_11` | excluir | CE4 | - | The system demonstrates dynamic, policy-driven microservice placement | Colocación en el continuo; energía solo como objetivo posible. |
| BS018 | `10.1007/978-981-96-0348-0_7` | excluir | CE6 | - | Leveraging LLM in Genetic Programming Hyper-heuristics for Dynamic Microservice Deployment | Sin resumen; decidido sobre el título. |
| BS019 | `10.1007/979-8-8688-1573-7_4` | excluir | CE6 | - | we now venture into more advanced patterns and gateway control mechanisms in Istio | Capítulo técnico sin energía. |
| BS020 | `10.1007/979-8-8688-2776-1_20` | excluir | CE1 | - | 12 services collapsed into one modular monolith | Capítulo divulgativo sin método. |
| BS021 | `10.1007/979-8-8688-2776-1_9` | excluir | CE1 | - | Twelve microservices. A message queue connecting everything. | Capítulo divulgativo sin método. |
| BS022 | `10.1007/s10586-025-05471-1` | excluir | CE6 | - | A novel approach for enhancing reliability of microservices applications under dynamic workloads | Sin resumen. |
| BS023 | `10.1007/s10586-026-06520-z` | frontera | CE4/CI | operacional | The FREEDA toolchain continuously adapts deployment configurations to changing operational conditions, resource availability, and sustainability constraints | Despliegue consciente del carbono en el continuo; incluye selección de «flavours» (variantes del servicio). |
| BS024 | `10.1007/s10723-025-09812-7` | excluir | no-CI3 | - | The framework is implemented as containerized microservices on an OpenStack Yoga private cloud | Planificación de tareas; microservicios como implementación. |
| BS025 | `10.1007/s11227-020-03439-z` | excluir | no-CI3 | - | Interval graph multi-coloring-based resource reservation for energy-efficient containerized cloud data centers | Sin resumen. |
| BS026 | `10.1007/s11761-020-00306-w` | excluir | CE3 | - | We perform our experimental study on the use case of building energy consumption prediction. | Edificios. |
| BS027 | `10.1016/j.apenergy.2023.122192` | excluir | CE3 | - | A waste heat recovery use case in steel production is used as the evaluation scenario. | Industria siderúrgica. |
| BS028 | `10.1016/j.comnet.2026.112213` | excluir | CE4 | - | determining optimal micro-service placement within an edge infrastructure is a complex problem | Colocación en edge. |
| BS029 | `10.1016/j.iot.2024.101463` | excluir | CE3 | - | Microservices migration: A pathway to improved energy efficiency in UAV networks | Sin resumen; UAV. |
| BS030 | `10.1016/j.iot.2026.101880` | excluir | CE3 | - | while also minimizing the energy consumption of UAV swarms | UAV. |
| BS031 | `10.1016/j.jnca.2025.104218` | incluir | CI | operacional | Energy-aware elastic scaling algorithm for microservices in Kubernetes clouds | Sin resumen; escalado energético de microservicios en clúster. |
| BS032 | `10.1016/j.jpdc.2023.02.011` | frontera | CI/no-CI4 | operacional | the number of compute nodes required by them can be minimized to reduce carbon footprint and lower operational costs | Aprovisionamiento de aplicaciones de larga duración (microservicios) en clúster; el carbono es el objetivo, la métrica son nodos. |
| BS033 | `10.1016/j.procs.2021.01.210` | excluir | no-CI4 | - | The reuse capability of SOA provides a common pool of information technology (IT) resources and qualifies as a green IT approach that impacts environmental protection. | Artículo reflexivo; sin aporte de métrica, táctica ni herramienta. |
| BS034 | `10.1016/j.procs.2026.03.214` | excluir | CE3 | - | This paper proposes a new smart city management design scheme with a deep fusion of big data in urban management. | Ciudad inteligente. |
| BS035 | `10.1016/j.suscom.2025.101088` | incluir | CI | medición | this work presents the Microservice Energy consumption and Workload Forecaster (MEWF), a prediction system that leverages artificial intelligence techniques to precisely predict CPU usage and energy consumption in varying circumstances. | Predicción de energía por microservicio; contexto del continuo. |
| BS036 | `10.1016/j.sysarc.2025.103663` | excluir | CE4 | - | Dependency-aware microservices offloading in ICN-based edge computing testbed | Sin resumen; descarga en edge. |
| BS037 | `10.1049/icp.2026.0196` | excluir | CE3 | - | this study proposes an intelligent monitoring and vocational skills training system for construction site based on computer vision | Obra de construcción. |
| BS038 | `10.1088/1742-6596/2665/1/012001` | excluir | CE3 | - | We explore and build a power grid system operation oriented big data platform | Red eléctrica. |
| BS039 | `10.1088/1742-6596/2846/1/012040` | excluir | CE3 | - | the article proposes a comprehensive monitoring and energy management system tailored specifically for energy storage on the generation side | Almacenamiento de energía. |
| BS040 | `10.1109/access.2020.3024675` | excluir | CE2 | - | We quantitatively examine the hardware acceleration of container image compression and decompression on a client device. | Aceleración por hardware. |
| BS041 | `10.1109/access.2022.3197151` | excluir | no-CI3 | - | In this paper, we explore various container technologies that support ARM architecture | Contenedores en ARM. |
| BS042 | `10.1109/access.2024.3416087` | excluir | CE6 | - | This paper provides a qualitative assessment of the following code deployment techniques | Despliegue canario sin energía. |
| BS043 | `10.1109/acpee53904.2022.9783853` | excluir | CE3 | - | This paper first puts forward the construction requirements and ideas of the green power trading system | Mercado eléctrico. |
| BS044 | `10.1109/acsos49614.2020.00021` | incluir | CI | operacional | PRESTO defines an Observe Decide Act (ODA) loop to manage power consumption and average latency of microservice-based workloads | Limitación de potencia consciente de la latencia. |
| BS045 | `10.1109/aecspe66597.2025.00037` | excluir | CE3 | - | a DT-based data model construction and simulation optimization method for energy system is proposed | Sistema energético. |
| BS046 | `10.1109/aidml70736.2026.11748987` | excluir | no-CI4 | - | the paper offers a practical solution by scaling up and energy-efficiently managing | Energía lateral. |
| BS047 | `10.1109/aieee54188.2021.9670226` | excluir | CE3 | - | This article discusses a case of multisensor patient health data collection network working with Fog Computing devices and the Cloud. | Salud. |
| BS048 | `10.1109/balkancom65827.2025.11186027` | excluir | CE4 | - | The proposed framework orchestrates microservice-based applications across diverse layers of the computing continuum | Orquestación en el continuo. |
| BS049 | `10.1109/cbase64041.2024.10824589` | excluir | CE4 | - | this paper proposes a research on a multi-objective cloud-edge cooperative task scheduling method for edge networks | Scheduling cloud-edge. |
| BS050 | `10.1109/ccci49893.2020.9256550` | excluir | CE1 | - | This keynote will briefly introduce the building blocks | Mensaje de presidentes y resúmenes de conferencias. |
| BS051 | `10.1109/ccci55352.2022.9926480` | excluir | CE1 | - | This keynote will briefly introduce the building blocks required | Tutoriales y conferencias. |
| BS052 | `10.1109/ccgrid49817.2020.00-65` | incluir | CI | operacional | this work proposes a multi-objective NSGA-II to optimize the availability of applications and the energy consumption requirement of container-based clouds | Asignación de microservicios en nube de contenedores. |
| BS053 | `10.1109/ccgrid68966.2026.00080` | excluir | no-CI3 | - | we propose InverseTune, a framework for inverse synthetic fine-tuning | Modelos de lenguaje pequeños. |
| BS054 | `10.1109/cec69861.2026.11727408` | incluir | CI | operacional | which must simultaneously consider conflicting objectives, including inter-service communication overhead and energy consumption of physical machines | Asignación dinámica en nube de contenedores; incluye corte mínimo del grafo de dependencias. |
| BS055 | `10.1109/cloud60044.2023.00067` | incluir | CI | operacional | the proposed method is capable of reducing the energy consumption associated with microservice-based SaaS deployment by 37.55% | Despliegue en centro de datos con energía de servidor y red. |
| BS056 | `10.1109/cloudnet62863.2024.10815840` | excluir | CE4 | - | we introduce a novel Multi-Armed Bandit (MAB) algorithm that optimizes microservice provisioning in the Edge-to-Cloud Continuum | Aprovisionamiento en el continuo. |
| BS057 | `10.1109/cloudsummit68932.2026.00015` | incluir | CI | operacional | This paper introduces COSMOS-R2, a risk-calibrated multi-objective control framework that fuses finite-sample uncertainty bounds with constrained policy optimization to control for tail latency and carbon risks. | Autoescalado consciente del carbono. |
| BS058 | `10.1109/compsac61105.2024.00077` | incluir | CI | operacional | This paper introduces a new indicator to represent the Relative fluctuation of response Time and Energy consumption (RTE). | Coubicación con DVFS; propone un indicador. |
| BS059 | `10.1109/csci51800.2020.00238` | frontera | CI/no-CI3 | operacional | we introduce a Kubernetes based power consumption centric workload allocation optimizer (WAO), including scheduler and load balancer | Aplicaciones contenerizadas en edge; el microservicio solo aparece al final. |
| BS060 | `10.1109/eespe68405.2026.11649398` | excluir | CE6 | - | measured indicators such as the number of transactions per second, response time, and error rate | «Green» es el producto agrícola. |
| BS061 | `10.1109/elnano50318.2020.9088866` | excluir | CE3 | - | The results of each individual's training are accumulated, displayed and analyzed on the microservices of the developed hardware and software complex | Rehabilitación médica. |
| BS062 | `10.1109/fnwf63303.2024.11028853` | excluir | CE4 | - | This paper introduces Edge-Mi, a microservice-based task migration framework tailored for mobility-aware edge computing | Migración en edge móvil. |
| BS063 | `10.1109/gccit63234.2024.10862474` | excluir | no-CI4 | - | The expansion of Taiwan micro service task helps to promote the high-quality development of green economy | Energía ausente; verde como economía. |
| BS064 | `10.1109/hpcc67675.2025.00097` | excluir | CE3 | - | In this paper, we propose a Microservice Deployment Framework for Satellite Edge Computing (SEC-MDF). | Satélite. |
| BS065 | `10.1109/i-smac49090.2020.9243497` | excluir | no-CI4 | - | better resource management with energy savings | Energía como beneficio. |
| BS066 | `10.1109/ic2e59103.2023.00015` | frontera | CI/no-CI3 | operacional | Our serverless load distribution approach using aggregated resources reduced the carbon intensity of a globally distributed serverless application by up to 99.8% | Desplazamiento de carga por carbono en serverless; no consta que el objeto sean microservicios. |
| BS067 | `10.1109/ic2e65552.2025.00018` | excluir | CE4 | - | investigate an Energy-aware Prediction-based scheduling of dataflow processing on the cloud, fog, and edge method | Scheduling en el continuo. |
| BS068 | `10.1109/ic3ecsbhi67834.2026.11469126` | excluir | no-CI4 | - | The DQN optimizes the performance and enhances energy-efficient processes and performance. | Energía lateral. |
| BS069 | `10.1109/icaiic68212.2026.11454206` | excluir | CE3 | - | It further proposes a standardized reference model for a Building Energy Integrated Management Platform | Edificios. |
| BS070 | `10.1109/iccc57788.2023.10233573` | excluir | CE4 | - | This paper focuses on minimizing energy consumption by addressing the joint microservice (MS) placement and computing resource allocation problem | Colocación en estaciones base. |
| BS071 | `10.1109/iccike67021.2025.11318214` | excluir | CE4 | - | The paper presents an edge computing framework of dynamic microservice location using swarm intelligence | Colocación en edge. |
| BS072 | `10.1109/iccit70127.2026.11749152` | excluir | CE3 | - | This study evaluates a cloud-native Digital Twin learning factory framework | Educación. |
| BS073 | `10.1109/icdcsw63273.2025.00080` | excluir | CE1 | - | This tutorial first provides an overview of serverless computing | Tutorial. |
| BS074 | `10.1109/icecet65726.2026.11633068` | frontera | CI/no-CI4 | medición | While power consumption and infrastructure costs are comparable in some configurations, performance-normalised analysis indicates superior efficiency on EKS. | Benchmark de microservicios con potencia reportada; confirmar si se mide. |
| BS075 | `10.1109/icnpcv69434.2026.11708766` | incluir | CI | operacional | By deploying Google's Online Boutique microservices on the Google Cloud Platform (GCP) and utilizing Kepler for node-level energy estimation, we executed a controlled experiment to measure the net energy difference. | Scale-to-zero con KEDA y kube-green. |
| BS076 | `10.1109/icnsc48988.2020.9238096` | excluir | no-CI3 | - | the architecture of an IoT edge computing system is constructed to suit better an IoT scene | Arquitectura IoT; microservicios como una técnica. |
| BS077 | `10.1109/icoeca66273.2025.00151` | incluir | CI | operacional | reduces energy consumption by 15%, promoting sustainability in cloud environments | Autoescalado predictivo de microservicios. |
| BS078 | `10.1109/icoin48656.2020.9016441` | excluir | no-CI4 | - | applications scaled to the requirements of energy-efficient devices | Energía lateral. |
| BS079 | `10.1109/icrest63960.2025.10914444` | excluir | no-CI3 | - | A conceptual and practical framework for a low-cost greenhouse farm monitoring system has been proposed in this paper | Invernadero. |
| BS080 | `10.1109/ics51289.2020.00107` | excluir | CE6 | - | we propose a microservice migration approach based on the Strangler Fig pattern and Domain-Driven Design (DDD) | «Green Button» es el nombre del proyecto. |
| BS081 | `10.1109/icsd60021.2024.10751375` | excluir | CE3 | - | This research looks into the feasibility of using MIST (Microservices, Internet of Things, Serverless, and Edge Computing) computing to create an inexpensive framework for smart agriculture. | Agricultura. |
| BS082 | `10.1109/ictaacs69003.2025.11399335` | excluir | no-CI4 | - | it highlights open challenges such as energy-awareness | Energía como desafío. |
| BS083 | `10.1109/idap71869.2026.11728056` | excluir | CE3 | - | This study proposes a scalable and intelligent smart home automation platform based on a microservice architecture | Hogar. |
| BS084 | `10.1109/ieeecloudsummit52029.2021.00015` | excluir | CE6 | - | This supports canary deployments, green/blue deployments and roll-back. | Sin energía. |
| BS085 | `10.1109/iisa59645.2023.10345945` | excluir | CE3 | - | In this paper we present a novel library of AI-based data-driven services for the built environment | Edificios. |
| BS086 | `10.1109/infocom52122.2024.10621159` | excluir | CE3 | - | we propose ScalO-RAN, a control framework rooted in optimization and designed as an O-RAN rApp | Red de acceso radio. |
| BS087 | `10.1109/infocomwkshps61880.2024.10620732` | excluir | CE3 | - | while minimizing the energy consumption of the swarm of UAV s | UAV. |
| BS088 | `10.1109/ipdpsw66978.2025.00162` | frontera | CI/CE4 | operacional | we introduce Docker rEgistry-Based Edge dataflow Processing (DEEP) to optimize the energy consumption of microservice-based application deployments | Origen de imágenes (registro regional) en edge; energía medida. |
| BS089 | `10.1109/isca59077.2024.00040` | excluir | CE2 | - | we propose SmartOClock, the first distributed overclocking management platform specifically designed for cloud environments | Sobrerreloj de servidores; los microservicios son la carga de evaluación. |
| BS090 | `10.1109/iscc61673.2024.10733667` | excluir | CE3 | - | while minimizing the energy consumption of the swarm of UAVs | UAV. |
| BS091 | `10.1109/iscc70364.2026.11739933` | excluir | CE3 | - | proposes a Deep Reinforcement Learning (DRL)-based framework for intelligent cross-layer microservice placement | Redes no terrestres. |
| BS092 | `10.1109/iscc70364.2026.11739990` | excluir | CE4 | - | This paper introduces Pareto Q-Learning Global Welfare (PQLGW), a multi-objective multi-agent algorithm extending Pareto Q-Learning (PQL). | Aprovisionamiento en el continuo. |
| BS093 | `10.1109/isie51358.2023.10228045` | excluir | CE3 | - | This paper proposes a concept of a blockchain-based micro-service control strategy for a domestic water heater. | Calentador doméstico. |
| BS094 | `10.1109/itms67030.2025.11236546` | excluir | CE3 | - | This paper presents the conceptual foundations and system architecture of IRoM | Mantenimiento vial. |
| BS095 | `10.1109/itnec56291.2023.10082047` | excluir | CE3 | - | In this paper, NPPlanner, a tool for national park planning at scale is proposed and implemented. | Parques nacionales. |
| BS096 | `10.1109/jiot.2024.3498905` | excluir | CE4 | - | aiming to minimize the total energy consumption | Caché y asignación en estaciones base. |
| BS097 | `10.1109/jlt.2021.3063325` | frontera | CE2/CI | arquitectónica | Our results show that increasing the modularity of workloads improves the energy efficiency in traditional DCs | Infraestructura de centro de datos; incluye un estudio del efecto de la modularidad de microservicios en la energía. |
| BS098 | `10.1109/jsac.2023.3334610` | excluir | no-CI3 | - | This promises to make 6G networks more agile, cost-effective, energy-efficient, and resilient. | Open RAN. |
| BS099 | `10.1109/lcn65610.2025.11146333` | excluir | CE3 | - | we present a Kubernetes-based implementation of the Human-Enhanced Robot Orchestration (HERO) framework | Robots logísticos. |
| BS100 | `10.1109/migars72065.2026.11688789` | excluir | CE3 | - | The system uses modular microservices architecture to connect Flask-based APIs with Rasa NLP engine | Planificación urbana. |
| BS101 | `10.1109/nca61908.2024.00031` | excluir | CE4 | - | We propose a mechanism to solve the placement problem based on genetic algorithms to solve the micro-service placement problem | Colocación en edge. |
| BS102 | `10.1109/peds57185.2023.10246687` | excluir | CE3 | - | The proposed system develops a peer-to-peer (P2P) energy trading-based Local Energy Market (LEM) solution | Mercado energético. |
| BS103 | `10.1109/picst51311.2020.9467890` | excluir | no-CI4 | - | which are energy-efficient and cryptographically secured | Energía lateral. |
| BS104 | `10.1109/smartcomp-companion70724.2026.00055` | excluir | CE3 | - | this work presents WISDOM an energy-aware Unmanned Aerial Vehicles (UAV)-assisted irrigation framework | Riego con UAV. |
| BS105 | `10.1109/tcc.2026.3668867` | excluir | CE4 | - | we propose a bilateral consensus service placement (BCSP) algorithm | Colocación en edge. |
| BS106 | `10.1109/tcc.2026.3675747` | excluir | CE6 | - | we proposed a robust defense system against DDoS attacks | Seguridad sin energía; «green» es una categoría. |
| BS107 | `10.1109/tits.2021.3100103` | excluir | CE3 | - | this paper proposes a blockchain-based proxy vote and revocation scheme for decision feedback in Internet of Vehicles | Vehículos. |
| BS108 | `10.1109/tmc.2025.3582579` | excluir | CE4 | - | we propose two novel end-edge collaborative microservice caching algorithms in D2D-assisted networks | Caché en edge con D2D. |
| BS109 | `10.1109/tmc.2025.3641936` | incluir | CI | operacional | We first formulate a delay-and-energy-aware scheduling problem | Scheduling de microservicios en nodos edge genéricos. |
| BS110 | `10.1109/tnet.2024.3400953` | excluir | no-CI4 | - | This can result in a waste of resources and a noticeable increase in power consumption in large-scale cloud deployments. | Energía como motivación; resultados en núcleos. |
| BS111 | `10.1109/tnsm.2023.3264005` | excluir | no-CI3 | - | The primary purpose of this study is to provide a taxonomy of optimization techniques used to tackle the VNF placement problems. | Funciones de red. |
| BS112 | `10.1109/tnsm.2024.3497155` | incluir | CI | operacional | formulate an optimization problem that minimizes the energy consumption of the active servers while reducing SLA violations | Estados de contenedor de microservicios serverless en edge. |
| BS113 | `10.1109/tsc.2020.2976012` | excluir | no-CI3 | - | we survey recent frameworks for offering FPGA hardware acceleration as a cloud service | FPGA. |
| BS114 | `10.1109/twc.2026.3740879` | excluir | CE4 | - | we propose a robust microservice orchestration and radio resource allocation framework for edge CoT reasoning | Inferencia en edge inalámbrico. |
| BS115 | `10.1115/pvp2023-106217` | excluir | CE3 | - | it is proposed to develop an integrated cloud service platform in China for risk-based pressure vessel design, manufacturing and maintenance around 2025 | Recipientes a presión. |
| BS116 | `10.1117/12.3111015` | excluir | CE3 | - | This paper presents a real-time software architecture for traffic forecasting and adaptive signal control built as a set of loosely coupled microservices. | Tráfico. |
| BS117 | `10.1117/12.3121038` | excluir | CE3 | - | this study constructs a set of building energy-saving simulation and intelligent teaching system | Edificios. |
| BS118 | `10.1142/s012915642540470x` | excluir | CE3 | - | this paper proposes an electricity transaction settlement model based on blockchain under the intelligent Internet of Things | Mercado eléctrico. |
| BS119 | `10.1145/3528535.3565242` | excluir | no-CI3 | - | in the paper we design Femto-Containers, a new middleware runtime which can be embedded on heterogeneous low-power IoT devices | Microcontroladores IoT. |
| BS120 | `10.1145/3703790.3703831` | excluir | CE4 | - | deploying them in an energy-aware manner to optimal computing nodes in the edge-cloud continuum by applying resource and network slicing methods | Colocación en el continuo. |
| BS121 | `10.1145/3715700` | excluir | CE4 | - | the usage of heterogenous resources provided by edge nodes should be co-optimized through re-scheduling microservices | Reprogramación en edge para vehículos conectados. |
| BS122 | `10.1145/3757892.3757902` | incluir | CI | operacional | we present PAX, a performance and energy aware Kubernetes scheduler that leverages machine learning techniques | Scheduling consciente del carbono operacional y embebido. |
| BS123 | `10.1145/3773274.3774698` | incluir | CI | operacional | extend the default Kubernetes scheduler with power-profile awareness | Scheduling por perfil de potencia con benchmark de microservicios. |
| BS124 | `10.1145/3786148.3788624` | incluir | CI | operacional | introduces a Proximal Policy Optimization (PPO) agent that learns adaptive allocation and power-management policies to balance performance, utilization, and energy efficiency | Asignación de contenedores de microservicios. |
| BS125 | `10.11648/j.ajcst.20260901.14` | excluir | CE6 | - | This study reports a multivocal literature review that synthesizes evidence from peer-reviewed research and high-relevance practitioner sources | Migración sin energía. |
| BS126 | `10.1201/9781003272960-7` | excluir | CE6 | - | This chapter discusses the taste of how to implement intelligence services. | Capítulo sin energía. |
| BS127 | `10.1201/9781003790730-57` | excluir | no-CI3 | - | This is a review paper on recent QoS methods and systems | Redes B5G. |
| BS128 | `10.12732/ijam.v38i3s.178` | frontera | CI/no-CI3 | operacional | The proposed system enables dynamic scheduling of Spark and Hadoop workloads based on execution time, energy consumption, and monetary cost | Cargas de big data sobre microservicios contenerizados; no consta que el objeto sea el sistema de microservicios. |
| BS129 | `10.12732/ijam.v38i6s.394` | excluir | no-CI4 | - | a 35% enhancement in energy efficiency compared to Apache Spark, Flink, and other commercial benchmarks | Canal de datos para LLM; energía como resultado lateral. |
| BS130 | `10.13052/jwe1540-9589.2474` | excluir | CE3 | - | This paper introduces a novel RL-driven monitoring framework, embedded in a modular, standards-compliant Web architecture | Facturación eléctrica. |
| BS131 | `10.13272/j.issn.1671-251x.17808` | excluir | CE3 | - | The study analyzes the idea of building an intelligent integrated control platform based on micro-service architecture. | Minería. |
| BS132 | `10.15407/emodel.47.04.057` | excluir | CE6 | - | Various risk minimization strategies are evaluated | Versionado de API sin energía. |
| BS133 | `10.15407/pp2025.04.023` | excluir | no-CI4 | - | the need to ensure low response time, autonomous operation, and energy efficiency on resource-constrained devices | Energía del móvil sin medir. |
| BS134 | `10.15662/ijeetr.2023.0505006` | excluir | CE6 | - | service mesh technologies are outlined with reference to strategies of implementation | Sin energía. |
| BS135 | `10.15662/ijfist.2022.0503002` | excluir | CE6 | - | This work presents a idea of a Continuous Deployment (CD) architecture especially designed for Kubernetes.NET microservices | Sin energía. |
| BS136 | `10.15662/ijrai.2026.0902016` | excluir | CE6 | - | In this study, we propose a principled architecture for the definition of service boundaries and the pattern of interaction | «Sustainable» en sentido de mantenibilidad. |
| BS137 | `10.15662/ijrpetm.2023.0604015` | excluir | CE6 | - | This paper compares blue-green, canary, and shadow (mirrored traffic) delivery for containerised inference services on Kubernetes and OpenShift | Sin energía. |
| BS138 | `10.15680/ijirset.2025.1401097` | excluir | no-CI4 | - | Through containerization, microservices, and cloud computing technologies, healthcare organizations can create scalable systems that reduce idle resources, which leads to less energy waste. | Discurso sin método; salud. |
| BS139 | `10.17762/ijisae.v14i1s.8318` | excluir | no-CI4 | - | It further examines the sustainability dimensions of cloud-native inclusion platforms, both environmental, in terms of energy efficiency | Discusión sin aporte. |
| BS140 | `10.17762/ijritcc.v11i2s.6027` | frontera | CE2/CI | arquitectónica | typical DCs become more energy efficient when workload modularity increases | Texto casi idéntico a BS097 (Ajibola et al. 2021) con otros autores; revisar posible duplicado o plagio (CE7). |
| BS141 | `10.18178/ijfcc.2026.15.1.628` | excluir | CE3 | - | This paper presents a microservice-based system architecture for collecting, processing, and analyzing agrotelemetry data in real-time to support precision agriculture. | Agricultura. |
| BS142 | `10.20944/preprints202512.0134.v1` | excluir | CE1 | - | This paper proposes a production-development framework | Preprint; además sin energía. |
| BS143 | `10.21275/sr25527075206` | excluir | no-CI3 | - | The investigation in this research is about innovative ways of allocating resources dynamically via machine learning algorithms deployed in the cloud environments. | Entrenamiento de modelos de aprendizaje automático. |
| BS144 | `10.21590/ijtmh.11.04.26` | excluir | no-CI3 | - | This paper presents CloudRL, a deep reinforcement learning framework for intelligent cloud resource allocation | Asignación de VM; microservicios como una carga. |
| BS145 | `10.21608/eijest.2024.333907.1302` | excluir | no-CI4 | - | underscoring the need for intelligent, energy-efficient infrastructure | Núcleo 5G; energía como necesidad. |
| BS146 | `10.22270/jmpas.v10i5.1594` | excluir | CE3 | - | The remote rehabilitation training data are transmitted via a wireless channel | Rehabilitación médica. |
| BS147 | `10.22399/ijcesen.4460` | excluir | no-CI3 | - | This article presents a comprehensive framework for running isolated, CPU-pinned, NUMA-aligned workloads alongside unpinned, flexible workloads on shared hypervisor infrastructure | Hipervisor. |
| BS148 | `10.22399/ijcesen.4537` | excluir | CE6 | - | This article presents a transformative disaster recovery paradigm leveraging microservice state snapshots | Sin energía. |
| BS149 | `10.23919/aciecps00006.2026.00020` | excluir | no-CI4 | - | the implementation of a web application using microservices architecture was aligned with green education policies | Sostenibilidad declarativa. |
| BS150 | `10.23919/ituk53220.2021.9662104` | excluir | no-CI3 | - | 6G network architecture is expected to enable scalable distribution of computing and intelligence workloads | 6G. |
| BS151 | `10.23919/jcn.2025.000051` | excluir | CE3 | - | This paper addresses this digital divide by proposing an innovative strategy using unmanned aerial vehicles (UAVs) | UAV. |
| BS152 | `10.23919/softcom66362.2025.11197363` | excluir | CE4 | - | We propose an optimization model based on dynamic programming | Colocación en edge. |
| BS153 | `10.23919/softcom70073.2026.11761162` | incluir | CI | operacional | jointly optimizes resource allocation and power consumption across software-hardware boundaries for multiple media microservices | Co-optimización de recursos y potencia. |
| BS154 | `10.24143/2072-9502-2024-2-68-76` | excluir | CE3 | - | The aim of the work is to develop methods to improve the characteristics of existing heating systems | Calefacción. |
| BS155 | `10.24193/ubbi.2026.05` | incluir | CI | mixta | Kubernetes microservices are controlled by an energy-aware scheduler | Planificador energético y filtrado en el borde; evita escalar consumidores que sondean. |
| BS156 | `10.2478/qic-2026-0021` | excluir | CE6 | - | This paper carries out the research on the application of microservice architecture in the informatization of green food management | «Green» es el alimento. |
| BS157 | `10.25073/2588-1086/vnucsce.267` | excluir | no-CI3 | - | by proposing a flexible MQTT framework | Brokers MQTT. |
| BS158 | `10.26565/2304-6201-2025-67-05` | excluir | no-CI4 | - | multi-criteria optimization (performance/reliability/cost/energy efficiency) | Energía como trabajo futuro. |
| BS159 | `10.26689/jwa.v9i6.13335` | excluir | CE3 | - | This paper focuses on the architecture design of industrial Internet platforms for thermal power plants | Central térmica. |
| BS160 | `10.28925/2663-4023.2026.34.1328` | excluir | CE3 | - | The article is dedicated to the development and study of a microservices-based cloud platform architecture built on Microsoft Azure for managing computer-integrated robotic systems (CIRS). | Robótica industrial. |
| BS161 | `10.29304/jqcsm.2025.17.11963` | excluir | no-CI3 | - | This paper reviews the developments of recent distributed scheduling algorithms across cloud computing, energy systems, manufacturing, and quantum computing areas | Revisión de algoritmos de scheduling; los microservicios son el vehículo de la arquitectura propuesta. |
| BS162 | `10.2991/978-94-6239-616-6_93` | excluir | CE5 | - | This work proposes a lightweight, high-security encryption method for Fog-IoPM microservices using the NISTrecommended Ascon algorithm. | Cifrado ligero; la energía es efecto secundario; dominio agrícola. |
| BS163 | `10.30525/978-9934-26-499-3-8` | excluir | no-CI3 | - | The section presents modern models and software tools for analysis, forecasting and management of financial risks. | Riesgo financiero. |
| BS164 | `10.30534/ijatcse/2020/111942020` | excluir | no-CI3 | - | In this paper we are going to explore the evolution towards on-premises Modern Data Centre (DC) | Centro de datos. |
| BS165 | `10.30574/ijsra.2025.14.1.2372` | excluir | no-CI3 | - | Our study demonstrates how sustainability practices join with DevOps techniques to lower the ecological impact of banking data centers | Prácticas DevOps en centros de datos bancarios. |
| BS166 | `10.30574/wjarr.2026.30.1.0932` | excluir | CE6 | - | Cloud-native enterprise architecture has emerged as the defining paradigm for large-scale digital transformation | Migración sin energía. |
| BS167 | `10.30996/jitcs.10479` | excluir | CE6 | - | This research aims to overcome these problems by proposing an application called | El resumen no nombra energía; «green» solo en el título. |
| BS168 | `10.31449/inf.v49i15.10814` | excluir | CE3 | - | this study proposes a microservice-based architecture optimization and a multi-layer security model | Minería; «green» es el tipo de mina. |
| BS169 | `10.31499/2616-5236.2(31).2025.330816` | excluir | no-CI3 | - | The research focuses on the integration of machine learning algorithms into CRM systems | CRM. |
| BS170 | `10.31673/2409-7292.2026.034410` | excluir | CE3 | - | The aim of this study is to develop amethod for constructing a social engineer profile | El resumen de la fuente es de otro trabajo (phishing); decidido con el título: previsión energética de edificios, el dominio domina. |
| BS171 | `10.31673/2409-7292.2026.034904` | excluir | no-CI3 | - | The article discusses modern approaches to the use of artificial intelligence for analyzing user behavior in officespace management systems. | Gestión de oficinas. |
| BS172 | `10.31854/1813-324x-2024-10-3-24-34` | excluir | no-CI3 | - | This article covers current issues in the infrastructure direction of IMT-2030 networks - dynamic fog computing. | Fog dinámico. |
| BS173 | `10.31854/1813-324x-2024-10-4-27-37` | excluir | no-CI3 | - | Fog computing as the next stage of decomposition of the architecture of multi access edge cloud computing | Enrutamiento en fog. |
| BS174 | `10.32347/st.2024.2.1901` | excluir | no-CI3 | - | The work considers modern approaches to the implementation of IoT technologies for effective management of urban infrastructure. | IoT urbano. |
| BS175 | `10.32520/stmsi.v13i1.3565` | frontera | CI/no-CI4 | medición | Power consumption increases according to the number of accesses to the system with the average value in each scenario being 4.24, 4.54, 4.7 watts. | Backend de microservicios en Raspberry Pi con potencia medida por escenario; aporte energético débil. |
| BS176 | `10.32782/2663-5941/2025.6.2/47` | excluir | CE6 | - | The purpose of the article is to substantiate the methodological foundations for evaluating the performance and reliability of BGD in stateful microservices | «Green» de blue-green. |
| BS177 | `10.32996/jcsts.2025.7.3.98` | excluir | no-CI3 | - | AI-driven autonomous archiving emerges as a transformative solution | Archivado de bases de datos. |
| BS178 | `10.32996/jcsts.2025.7.8.135` | excluir | CE6 | - | This paper presents a unified Agentic AI framework that autonomously coordinates the co-evolution of micro-frontend UIs | «Green» de blue-green. |
| BS179 | `10.32996/jcsts.2026.8.7.1` | excluir | CE6 | - | This paper presents a practical, proven framework that enables IT leaders to modernize these systems into cloud-native microservices | «Green» de blue-green. |
| BS180 | `10.33140/jmtcm.03.01.05` | excluir | CE4 | - | A crucial component in fog computing is placement algorithms that assign microservices to fog nodes | Colocación en fog. |
| BS181 | `10.3390/app122211650` | excluir | CE3 | - | an advanced sensor-agnostic plug-n-play prescriptive edge-to-edge IoT network management with micro-services is proposed | Hogar inteligente. |
| BS182 | `10.3390/app13084914` | excluir | CE5 | - | we harness the full potential of state-of-the-art Green Artificial Intelligence techniques to optimize the size and complexity of Machine-Learning models in order to reduce their energy usage | Detección de ciberataques; energía de los modelos de seguridad. |
| BS183 | `10.3390/electronics10121460` | excluir | CE3 | - | we propose a rule-based optimization mechanism on an embedded edge platform to provide dynamic home appli | Hogar. |
| BS184 | `10.3390/electronics15010246` | excluir | no-CI4 | - | targeting demonstrable gains in end-to-end latency, throughput, operational agility, and energy efficiency for emerging 6G services | Energía como objetivo enunciado. |
| BS185 | `10.3390/engproc2026163077` | excluir | CE3 | - | this paper proposes a lightweight edge computing architecture based on embedded microservices for fast, reliable, and automated control | Agricultura. |
| BS186 | `10.3390/fi16050162` | excluir | CE3 | - | we propose and develop a novel unified blockchain-based peer-to-peer energy trading framework, called BPET | Mercado de energía. |
| BS187 | `10.3390/fi16080296` | excluir | CE3 | - | this paper advocates a fog-based smart agriculture infrastructure integrating edge computing and LoRa communication | Agricultura. |
| BS188 | `10.3390/jsan10010021` | excluir | CE3 | - | The proposed framework is an edge micro-service that suggests one-time configurations to user equipment communicating with a base station. | Equipos NB-IoT; el microservicio es el vehículo. |
| BS189 | `10.3390/sym15081566` | excluir | CE3 | - | In this paper, we present an innovative control system architecture that allows the incorporation of artificial intelligence (AI)/machine learning (ML) applications. | Ferrocarril. |
| BS190 | `10.34218/gjit_02_01_002` | frontera | no-CI3/CI | operacional | By employing a serverless, microservices-based execution model, EcoCloud minimizes idle resource consumption and improves energy proportionality. | Scheduling de entrenamiento de modelos consciente del carbono; no consta si el objeto son los microservicios. |
| BS191 | `10.34218/ijcet_16_02_035` | excluir | CE2 | - | This work provides an in-depth performance comparison between x86-based Azure VM instances and the new Cobalt 100 VMs. | Hardware (instancias ARM frente a x86). |
| BS192 | `10.34219/2078-8320-2026-16-1-118-125` | excluir | CE6 | - | The aim of this article is to analyze and create templates for core strategies of deploying new service versions on Kubernetes/Openshift platforms using Istio Service Mesh. | Despliegue sin energía. |
| BS193 | `10.34257/gjcsthvol23is2pg77` | excluir | CE6 | - | This study leverages previous research outcomes and tackles the evolution predicament | Evolución sin energía. |
| BS194 | `10.34293/kiph.9789347451232.ch008` | excluir | no-CI3 | - | Edge AI and cloud-oriented hybrid architectures emerge as a transformative solution | inferencia en el borde. |
| BS195 | `10.35090/gatech/7980` | excluir | no-CI3 | - | The URBANE project introduces an Innovation Transferability Platform with Digital Twinning capabilities | Logística. |
| BS196 | `10.35940/ijitee.h6428.069820` | excluir | CE3 | - | This paper proposes a methodology using modified ANN scheduler using task characteristics and optimal cloud containers. | Simulación de yacimientos. |
| BS197 | `10.36348/gajeb.2026.v08i04.046` | excluir | no-CI4 | - | energy-aware scheduling | Sin energía; energía solo mencionada. |
| BS198 | `10.36948/ijfmr.2021.v03i06.77664` | excluir | CE6 | - | Kubernetes provides useful mechanisms such as rolling updates, service discovery, self-healing, scaling, and workload scheduling | Fiabilidad. |
| BS199 | `10.36948/ijfmr.2025.v07i03.49852` | excluir | no-CI3 | - | This comprehensive review explores the dynamic evolution of modern software engineering | Ingeniería de software en general. |
| BS200 | `10.36948/ijfmr.2026.v08i01.60765` | excluir | no-CI3 | - | This study examines customer experience to analyze how negative interactions with intelligent customer service affect platform sustainability. | Comercio electrónico turístico. |
| BS201 | `10.37284/eajit.9.3.6101` | excluir | CE6 | - | This article develops a sequencing framework for incremental, event-driven modernisation | «Green-field». |
| BS202 | `10.37547/ijasr-06-09-01` | excluir | no-CI3 | - | This research proposes a context-aware framework for secure JWT authentication | Seguridad JWT. |
| BS203 | `10.37547/tajet/volume07issue10-12` | excluir | no-CI4 | - | classical ideas such as service modularity alongside hybrid autoscalers, energy-aware verification, probabilistic checks | Revisión de escalado; energía lateral. |
| BS204 | `10.37547/tajet/volume08issue01-17` | excluir | CE3 | - | Sustainable Omni-Channel Order Management Framework has five interrelated levels | Comercio minorista. |
| BS205 | `10.37868/sei.v8i1.id541` | excluir | CE5 | - | This paper proposes a novel approach for maintaining a security framework for Microservice-based Mobile Cloud Computing (MSCMCC) | Seguridad; la energía es efecto secundario. |
| BS206 | `10.38007/ijmc.2026.070204` | excluir | no-CI3 | - | This strategy jointly uses CPU, memory, network, queues and energy consumption as the state | Balanceo en plataformas Docker. |
| BS207 | `10.3991/ijim.v18i10.45929` | excluir | CE6 | - | such as blue-green, rolling, and canary releases | «Green» de blue-green. |
| BS208 | `10.47363/jaicc/2023(2)e264` | excluir | CE6 | - | This research focuses on options for enabling scalability and, at the same time, solving the financial issues that come with microservices. | Coste. |
| BS209 | `10.48175/ijarsct-23735` | excluir | no-CI3 | - | This paper analyzes blockchain architecture, applications, challenges, and performance. | Blockchain. |
| BS210 | `10.48550/arxiv.2204.00178` | excluir | no-CI3 | - | The primary purpose of this study is to provide a taxonomy of optimization techniques used to tackle the VNF placement problems. | VNF. |
| BS211 | `10.5120/ijca2025925975` | incluir | CI | mixta | Results demonstrate that combining asynchronous communication, autoscaling, and ARM-based instances can reduce total energy consumption by up to 60 % without compromising latency or compliance. | Comunicación asíncrona, autoescalado e instancias ARM; dominio financiero como contexto. |
| BS212 | `10.5120/ijca2025926171` | incluir | CI | mixta | This paper unifies and extends these contributions by introducing an AI-assisted optimization framework that jointly minimizes energy usage and enforces Zero-Trust guarantees. | Modo de autenticación, plataforma y umbrales de autoescalado con energía como objetivo. |
| BS213 | `10.5120/ijca2025926173` | frontera | CI/no-CI3 | arquitectónica | this paper proposes an adaptive client-server optimization model that dynamically adjusts request patterns, caching strategies, and synchronization frequency based on user context, system load, and backend energy profiles | Colapso de peticiones y caché frente a backends de microservicios; el objeto es la aplicación web. |
| BS214 | `10.51483/ijaiml.6.6s.2026.378-386` | excluir | CE6 | - | Green Anaconda optimized Deep Gated Recurrent Unit | «Green» es el nombre del optimizador. |
| BS215 | `10.52088/ijesty.v6i1.1833` | excluir | no-CI3 | - | This article examines the architectural and operational foundations of compliant distributed AI deployment in modern financial ecosystems. | aprendizaje automático distribuido en finanzas. |
| BS216 | `10.5220/0014196800004932` | incluir | CI | operacional | This work presents TEOSM (TimeEnergy Optimized Scheduling Mechanism), a new framework based on time-aware workload prediction and placement-adaptive service that can optimize energy in a real-time fog-based microservice. | Scheduling energético en un clúster fog genérico; comparable a LEASE. |
| BS217 | `10.52783/dxjb.v38.333` | excluir | no-CI3 | - | This paper presents an AI-based enterprise cloud architecture for the next generation | Nube empresarial. |
| BS218 | `10.52783/jes.3257` | excluir | CE3 | - | improves data processing efficiency through containerization and microservice architecture | Monitoreo energético urbano. |
| BS219 | `10.52783/jisem.v10i60s.13172` | excluir | CE6 | - | Blue-green and canary deployments via ArgoCD ensured zero-downtime updates | Comercio minorista. |
| BS220 | `10.52783/jisem.v10i62s.13768` | excluir | no-CI3 | - | Traditional data center operations are an environmentally burdensome resource utilization model | Centros de datos de aseguradoras. |
| BS221 | `10.52783/jisem.v11i3s.14905` | excluir | no-CI3 | - | This article offers an extensive academic examination of the fundamental concepts, architecture, performance metrics, and methodologies involved in the development of environmentally sustainable software systems. | Arquitectura verde en general. |
| BS222 | `10.5281/zenodo.17882775` | excluir | no-CI3 | - | This review examines the concept, architecture, and methodologies underlying serverless AI | aprendizaje automático serverless. |
| BS223 | `10.5281/zenodo.18000290` | excluir | no-CI3 | - | This review explores the convergence of wireless-first networking and cloud-native computing as a framework for next-generation IoT architectures. | IoT. |
| BS224 | `10.5281/zenodo.18043540` | excluir | CE3 | - | The architectural model incorporates the microservices design patterns that allow independent scaling and fault isolation | Comunicaciones de emergencia. |
| BS225 | `10.5281/zenodo.18067275` | excluir | CE1 | - | GreenAccounter is an all-in-one developer toolset for energy and carbon footprint monitoring within distributed systems. | Repositorio de software; no es un estudio. |
| BS226 | `10.5281/zenodo.18221693` | excluir | CE3 | - | This review article provides a comprehensive analysis of the design principles and architectural methodologies required to build autonomous, end-to-end medical ecosystems. | Salud. |
| BS227 | `10.5281/zenodo.18632801` | excluir | CE7 | - | Monitoring Component Artifact from the paper Spanergy | Sin resumen; artefacto del estudio G8UK2MG7 (en los 41). |
| BS228 | `10.5281/zenodo.18636650` | excluir | CE1 | - | Green Autoscaler for Performance Aware Microservices | Sin resumen; repositorio de software. |
| BS229 | `10.5281/zenodo.18669026` | excluir | no-CI4 | - | energy-aware telemetry-driven sustainability | Observabilidad sin energía; energía solo mencionada. |
| BS230 | `10.5281/zenodo.18669307` | excluir | no-CI4 | - | energy-efficient redundancy design | Rendimiento y fiabilidad; energía solo mencionada. |
| BS231 | `10.5281/zenodo.18669462` | excluir | no-CI3 | - | This review systematically examines the foundational principles, architectural frameworks, and enabling technologies that underpin operational excellence in distributed cloud–network ecosystems. | Operación de nube y red. |
| BS232 | `10.5281/zenodo.18670138` | excluir | no-CI3 | - | This review provides a comprehensive and structured analysis of contemporary approaches to monitoring architectures | Monitoreo de sistemas distribuidos. |
| BS233 | `10.5281/zenodo.18670236` | excluir | no-CI4 | - | future research directions aimed at achieving energy-efficient computing | Escalabilidad; energía solo mencionada. |
| BS234 | `10.5281/zenodo.18670337` | excluir | no-CI4 | - | energy-efficient infrastructure utilization | Ciclo de vida; energía solo mencionada. |
| BS235 | `10.5281/zenodo.18677079` | excluir | no-CI3 | - | This review provides a comprehensive examination of enterprise modernization strategies across both application and network domains. | Modernización empresarial. |
| BS236 | `10.5281/zenodo.18677257` | excluir | CE7 | - | This artifact accompanies the CCGrid 2026 paper | Artefacto del estudio G8UK2MG7 (en los 41). |
| BS237 | `10.5281/zenodo.19563125` | excluir | CE3 | - | The paper introduces an Energy-Aware Multi-Stop Route Optimization framework of Electric Vehicles | Vehículos eléctricos. |
| BS238 | `10.5281/zenodo.19606649` | excluir | no-CI3 | - | The paper discusses design trends for deploying advanced AI models | Despliegue de modelos de aprendizaje automático. |
| BS239 | `10.5281/zenodo.20347972` | excluir | CE3 | - | This Research explores architectural designs that facilitate energy visibility and manageability in the Service-Oriented Architecture (SOA) designs that are implemented on the current vehicle systems. | Vehículos. |
| BS240 | `10.5281/zenodo.20816904` | incluir | CI | medición | Using the Sock Shop benchmark with Kepler and Prometheus, we measured throughput, latency, total energy consumption, and energy per request across different failure scenarios. | Póster; confirmar CI1 a texto completo. |
| BS241 | `10.5281/zenodo.20820348` | excluir | CE6 | - | This paper delivers a purposive thematic mini-review on how software engineering can build secure and scalable IoT setups. | IoT-edge; seguridad y escalado. |
| BS242 | `10.5281/zenodo.21343693` | frontera | no-CI3/CI | arquitectónica | This article investigates the architectural approaches, infrastructure optimization methods, and performance techniques that contribute to enabling high throughput and energy efficiency in transactional systems operating in real time. | Sistemas transaccionales; no consta método ni que el objeto sean los microservicios. |
| BS243 | `10.5281/zenodo.21650767` | excluir | CE3 | - | Green charcoal offers a potential alternative to traditional biomass fuels in Uganda | Carbón vegetal. |
| BS244 | `10.5281/zenodo.21793213` | excluir | no-CI3 | - | This paper proposes a comprehensive, Architecture-Agnostic Framework(AAF) designed to measure and compare the performance of cryptographic protocols across these divergent domains. | Criptografía. |
| BS245 | `10.5281/zenodo.22161330` | excluir | CE3 | - | This paper presents a scalable cloud-enabled smart city architecture | Ciudad inteligente. |
| BS246 | `10.5281/zenodo.22898700` | excluir | no-CI3 | - | two diametrically opposed kernel-bypass paradigms | Red del núcleo. |
| BS247 | `10.5281/zenodo.23127749` | excluir | no-CI4 | - | to minimize architectural coupling, enhance system integrability, and optimize device energy efficiency, Event-Driven Architecture (EDA) serves as a critical operational enabler | Arquitectura de referencia IoT; energía lateral. |
| BS248 | `10.5281/zenodo.23416570` | excluir | CE1 | - | This release archives the experiment built for that question on the banking-monolith prototype code. | Publicación de repositorio; «green» de blue-green. |
| BS249 | `10.5281/zenodo.23660880` | excluir | CE3 | - | comprehensive review of intelligent transportation systems | Tráfico. |
| BS250 | `10.5281/zenodo.24017816` | excluir | no-CI3 | - | this term paper establishes a structured literature review analyzing fifteen peer-reviewed primary studies | Ciberseguridad. |
| BS251 | `10.55041/ijsrem28676` | excluir | CE6 | - | Node.js is a fast green and scalable web development tool | «Green» como adjetivo. |
| BS252 | `10.55041/ijsrem37928` | excluir | no-CI3 | - | This survey addresses open issues for system analysis and design, compares open-source tools, explores energy efficiency and deep learning optimisation | Edge computing en general. |
| BS253 | `10.55041/ijsrem54253` | excluir | CE6 | - | This paper describes the establishment of a Continuous Integration and Continuous Deployment (CI/CD) system | CI/CD. |
| BS254 | `10.55041/ijsrem59992` | excluir | CE6 | - | This paper presents a Hyperlocal Circular Economy Platform that facilitates resource sharing within trusted community networks. | Sostenibilidad de consumo, no del software. |
| BS255 | `10.55041/isjem00206` | excluir | CE6 | - | Automated debugging and deployment frameworks address these challenges | Telecomunicaciones. |
| BS256 | `10.55041/isjem05617` | excluir | no-CI3 | - | This paper explores emerging frontend architectural paradigms—such as micro-frontends, server-side rendering, static site generation, and edge-based delivery | Frontend. |
| BS257 | `10.55248/gengpi.07.1026.34082` | excluir | CE3 | - | a decoupled microservice web application that matches | Mercados de carbono como dominio. |
| BS258 | `10.56131/pstp.2024.28.2.323` | excluir | no-CI3 | - | This paper presents a comparative analysis of energy and resource utilization between containers and virtual machines (VMs) | Contenedores frente a máquinas virtuales. |
| BS259 | `10.56201/rjmcit.vol.12.no2.2026.pg13.33` | excluir | no-CI3 | - | This paper critically analyzes the IPC mechanisms employed in client-server communication | IPC cliente-servidor en general. |
| BS260 | `10.56975/ijedr.v14i2.306573` | excluir | CE3 | - | This study presents a blockchain-enabled edge computing architecture | Internet de vehículos. |
| BS261 | `10.56975/ijrar.v12i3.319603` | excluir | CE6 | - | Modern progressive deployment strategies, including Canary, Rolling, and Blue-Green deployments | «Green» de blue-green. |
| BS262 | `10.56975/ijrti.v10i7.205402` | excluir | no-CI4 | - | compare performance and energy efficiency | Cumplimiento financiero; energía solo mencionada. |
| BS263 | `10.5753/sbrc.2020.12318` | excluir | no-CI4 | - | emerging IoT applications that demand requirements such as low latency, geo-localization, and energy efficiency | Energía como requisito. |
| BS264 | `10.58168/modinfsys2026_32-39` | excluir | CE6 | - | A comparative analysis of three microservice deployment strategies | «Green» de blue-green. |
| BS265 | `10.58257/ijprems32424` | excluir | no-CI3 | - | Furthermore, we explore the role of containerization and microservices in enhancing the flexibility and scalability of cloud solutions. | Arquitectura de nube para datos. |
| BS266 | `10.58414/scientifictemper.2024.15.spl.37` | excluir | no-CI3 | - | This literature review investigates existing approaches and methodologies focused on expanding the number of VMs in open-source cloud environments. | Máquinas virtuales. |
| BS267 | `10.58532/nbennur3156c10` | excluir | no-CI3 | - | The chapter covers the most critical trends | Tendencias de programación. |
| BS268 | `10.58532/nbennurdmebda7` | excluir | CE3 | - | The trained model is deployed via a lightweight Flask microservice architecture | Red eléctrica. |
| BS269 | `10.58532/nbennurmoml6` | excluir | no-CI3 | - | This chapter provides a comprehensive understanding of how trained models are operationalized | Despliegue de modelos. |
| BS270 | `10.5935/jetia.v12i59.3379` | incluir | CI | operacional | It does this by controlling CPU usage and service copies. | Aprovisionamiento de CPU y réplicas con potencia y retardo como objetivos. |
| BS271 | `10.59461/ijdiic.v4i4.241` | excluir | CE4 | - | We propose a fault-tolerance aware placement algorithm for microservices in distributed fog environments | Colocación en fog. |
| BS272 | `10.59573/emsj.9(3).2025.31` | excluir | CE6 | - | Advanced deployment strategies encompassing rolling updates, blue-green transitions, and canary releases | Kubernetes empresarial. |
| BS273 | `10.59573/emsj.9(4).2025.64` | excluir | CE6 | - | including blue-green deployments, canary releases, and rolling updates | Despliegue. |
| BS274 | `10.61784/adsj03036` | excluir | no-CI3 | - | Conventional autoscalers inherited from microservice stacks scale on request rate or coarse utilization | Servicio de LLM; no son microservicios. |
| BS275 | `10.63278/jicrcr.vi.3324` | excluir | CE6 | - | blue/green deployment methodologies | Resiliencia. |
| BS276 | `10.63282/3050-922x.ijeret-v1i1p112` | excluir | no-CI4 | - | enhanced energy efficiency in using the CPU | Mensajería; energía solo mencionada. |
| BS277 | `10.63282/3050-9246.ijetcsit-v7i2p113` | excluir | CE6 | - | Designing cloud-native distributed systems for continuous availability involves combining microservices-based architectures | Disponibilidad. |
| BS278 | `10.63282/3050-9262.ijaidsml-v3i4p116` | excluir | CE6 | - | The paper concludes by proposing a conceptual framework for sustainable optimization of microservices | «Sustainable» sin energía. |
| BS279 | `10.63282/3050-9416.ijaibdcms-v3i4p107` | excluir | CE6 | - | modern Blue-Green deployment and a Canary deployment | «Green» de blue-green. |
| BS280 | `10.63282/3117-5481/aijcst-v2i6p101` | excluir | no-CI3 | - | This paper presents a comparative study of contemporary edge-intelligence frameworks | Marcos de inferencia en el borde. |
| BS281 | `10.63282/3117-5481/aijcst-v3i2p101` | incluir | CI | operacional | learns scaling and placement policies that jointly minimize p95 latency, cloud spend, and energy while meeting per-service SLOs | Autoescalado con energía como objetivo; confirmar resultados energéticos. |
| BS282 | `10.63282/3117-5481/aijcst-v7i3p103` | excluir | no-CI4 | - | smart cities, and energy infrastructure, that need sub-second responsiveness | La energía es un dominio de ejemplo. |
| BS283 | `10.63665/8efcjb06` | excluir | no-CI3 | - | This study suggests a paradigm for dynamic cross-domain network slicing in cloud-native 5G/6G core architectures based on Deep Reinforcement Learning (DRL). | Redes 5G/6G. |
| BS284 | `10.64235/2s5zg938` | excluir | no-CI3 | - | framework for enterprise cloud infrastructure optimization and autonomous workload management | Infraestructura de nube. |
| BS285 | `10.64751/ijdim.2025.v4.n3.pp173-183` | frontera | CI/no-CI4 | operacional | The GA dynamically creates solutions that balance load distribution, limit energy consumption, and maximize resource usage | Asignación de recursos de microservicios; la energía es uno de los objetivos. |
| BS286 | `10.64777/hb26.001b` | excluir | CE3 | - | we propose a novel conceptual research model that integrates a geothermal model and edge computing with microservice orchestration | Invernaderos. |
| BS287 | `10.65521/ijacte.v14i2.2029` | excluir | no-CI3 | - | This paper presents a systematic review of 30 studies published between 2018 and 2023 | Analítica de redes sociales. |
| BS288 | `10.65521/ijeecs.v13i2.877` | excluir | CE4 | - | Experimental implementation using Kubernetes-managed microservices on NVIDIA Jetson and Google Cloud environments demonstrated a 38% reduction in latency, 21% improvement in decision accuracy, and 25% reduction in energy consumption compared to traditional cloud-centric systems. | Orquestación híbrida en el continuo. |
| BS289 | `10.67228/30715628/ijmiet-2021pi9y6l` | excluir | no-CI3 | - | This research paper is a detailed analysis of the edge computing architecture of ultra-low latency applications. | Edge computing. |
| BS290 | `10.69987/jacs.2023.30301` | excluir | CE4 | - | This study proposes an Adaptive Orchestration Algorithm (AOA) that dynamically optimizes microservice placement and resource allocation in real-time | Colocación en el edge. |
| BS291 | `10.70315/uloap.ulete.2024.0102007` | excluir | CE6 | - | The article describes a methodology for building scalable microservice architectures in the Go language for high-load e-commerce platforms. | «Green» de blue-green. |
| BS292 | `10.70393/6a696574.343034` | excluir | CE4 | - | deploying microservice architecture in the heterogeneous edge cloud continuum has become a mainstream choice | Scheduling en el continuo. |
| BS293 | `10.70593/978-81-984306-5-6_11` | excluir | no-CI3 | - | This abstract explores key developments shaping the future | Nube híbrida. |
| BS294 | `10.70593/978-81-984306-5-6_2` | excluir | no-CI3 | - | This abstract examines the core components of hybrid cloud architecture | Nube híbrida. |
| BS295 | `10.70593/978-81-984306-5-6_5` | excluir | no-CI3 | - | Integrating public and private clouds into a cohesive hybrid cloud environment | Nube híbrida. |
| BS296 | `10.70593/978-93-7185-126-8_2` | excluir | no-CI4 | - | energy and carbon footprint reduction, and lifecycle-management support are now a requirement rather than a luxury | Energía como requisito. |
| BS297 | `10.70917/ijcisim-2026-5215` | excluir | CE3 | - | This article presents a unified architectural framework integrating multi-modal digital twin construction | Hospitales. |
| BS298 | `10.71097/ijsat.v17.i2.10889` | excluir | no-CI3 | - | This survey presents a systematic review of the most salient developments in cloud computing from 2018 to 2024 | Nube en general. |
| BS299 | `10.71238/snnst.v1i02.182` | incluir | CI | operacional | to create a unified framework for shaping workloads in a carbon-aware fashion for multi-region clouds | Desplazamiento temporal y geográfico de carga de microservicios dirigidos por eventos; síntesis de 20 fuentes sin experimento propio. |
| BS300 | `10.71465/ijictt64` | excluir | no-CI3 | - | This paper analyzes how their intersection enables elastic, data-centric, and intelligence-driven systems | Analítica, big data y nube. |
| BS301 | `10.7250/csimq.2025-44.02` | excluir | CE4 | - | This work proposes a graph-based microservice placement approach using user-centered local community detection. | Colocación en el continuo. |
| BS302 | `10.7256/2454-0714.2025.4.76208` | excluir | no-CI4 | - | predictability, energy efficiency, reliability, and security | Rendimiento de la malla de servicios; energía solo mencionada. |
| BS303 | `10.7771/3067-4883.1696` | excluir | CE3 | - | we have designed and implemented an IoT-based intelligent construction energy monitoring and management system | Construcción. |
| BS304 | `10.9734/ajrcos/2026/v19i8891` | excluir | no-CI3 | - | The study synthesizes 102 foundational, methodological, and technical sources on task scheduling in fog enabled IoT environments. | Scheduling en fog. |
| BS305 | `openalex:W4287521485` | excluir | CE4 | - | This paper presents a Dynamic Energy cost and Carbon emission-efficient Application placement method (DECA) for green ECs. | Colocación en el edge; el resumen coincide con el de 10.1109/access.2021.3075973 (posible duplicado). |
| BS306 | `openalex:W7126682887` | excluir | CE3 | - | This paper presents a comprehensive conceptual design framework for edge computing architectures that minimize end-to-end latency in teleoperation systems | Teleoperación. |
| BS307 | `openalex:W7216621852` | excluir | no-CI3 | - | We propose an interpretable AI-driven software ecosystem that unites three core capabilities | ERP. |
| BS308 | `openalex:W7216929444` | excluir | no-CI3 | - | This research article provides an extensive investigation into the integration of neural code comprehension and generative artificial intelligence across the software development lifecycle. | Ingeniería de software cognitiva. |
| BS309 | `openalex:W7217024041` | excluir | CE6 | - | This paper proposes a scalable cloud-native architecture leveraging Kubernetes and Amazon EKS | «Green» de blue-green. |
| BS310 | `openalex:W7217237423` | excluir | CE6 | - | This study presents a novel unified CI/CD pipeline framework that integrates three progressive delivery strategies | «Green» de blue-green. |
| BS311 | `openalex:W7217968880` | frontera | CI/no-CI2 | medición | A technique has been developed and tested to obtain detailed energy consumption metrics at the level of individual microservices | Perfilado energético de microservicios Python con eBPF; el título en ruso sugiere que el texto no está en inglés (CI2). |
| BS312 | `openalex:W7217992800` | excluir | CE6 | - | this study proposes a unified framework for dependable cloud computing | Resiliencia. |
| BS313 | `openalex:W7218023646` | excluir | CE6 | - | This research examines the intersection of DevOps methodologies and .NET Core microservices | Despliegue. |
| BS314 | `openalex:W7218328742` | incluir | CI | mixta | Key metrics collected include latency percentiles (P50, P90, P95, P99), throughput (requests per second), error rates, infrastructure cost per transaction, and energy consumption (or proxy of power use). | Comparación de estilos monolítico, microservicios, dirigido por eventos y serverless. |
| BS315 | `openalex:W7220236527` | excluir | CE4 | - | This survey provides a comprehensive review of service placement algorithms and strategies proposed for integrated Cloud-Fog-Edge environments. | Colocación en el continuo. |
| BS316 | `openalex:W7220336587` | excluir | no-CI3 | - | This paper presents a system-level analysis of a contrastive learning framework designed for network traffic anomaly detection in cloud-native environments. | Seguridad de red. |
| BS317 | `openalex:W7220820248` | excluir | CE1 | - | the detailed characterization of cloud-native environments presented in this thesis shows | Tesis. |
| BS318 | `openalex:W7221210292` | excluir | no-CI3 | - | This paper delivers a comprehensive empirical comparative evaluation between a general-purpose monolithic baseline (Windows 10 Enterprise) and a type-safe library operating system paradigm | Sistemas operativos; resumen idéntico a BS319 con otro título. |
| BS319 | `openalex:W7221302950` | excluir | no-CI3 | - | This paper delivers a comprehensive empirical comparative evaluation between a general-purpose monolithic baseline (Windows 10 Enterprise) and a type-safe library operating system paradigm | Sistemas operativos. |
