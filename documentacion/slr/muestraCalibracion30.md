# Muestra de calibración: 30 registros

**Corpus:** colección `01-identificacion-scopus`, 273 ítems verificados el 2026-10-18.
**Función:** propuesta de cribado de título y abstract. No incluye estudios. Los autores confirman los desacuerdos y los casos frontera antes de repartir el resto.
**Método:** claves Zotero ordenadas de forma ascendente; Fisher-Yates con LCG `seed = (seed * 1664525 + 1013904223) mod 2^32`, semilla `20261018`; se toman los 30 primeros índices del barajado y se presentan otra vez ordenados por clave. No se eliminó el par de mismo título con DOI distintos.
**Etapa:** solo título y abstract. No se lee el PDF. Un abstract ausente no es CE1; se marca como metadato insuficiente.

## Registros

## C01 · `2GGPW8IV`

- **Título:** Design of an IoT-Based Smart City Energy Management System
- **Año:** 2025
- **Tipo:** conferencePaper
- **Autores:** Y. Zhu; M. Yue
- **DOI:** 10.1109/ICGEPS65133.2025.11034388

In response to the current issues in urban energy management, such as insufficient real-Time monitoring, delayed data analysis, and low energy scheduling efficiency, this paper designs an IoT-based smart city energy management system. The system adopts a distributed microservice architecture and constructs a four-layer system structure consisting of the perception layer, network layer, platform layer, and application layer, achieving unified collection and management of multi-source heterogeneous data. In terms of technical implementation, Docker container technology is used to build a microservice cluster, Kafka is employed to process high-concurrency data streams, and InfluxDB is used to store massive sensor data. Test results show that the system has strong concurrency processing and data analysis capabilities, significantly improving energy usage efficiency and effectively reducing operational costs, providing a reliable energy management solution for smart city construction.  © 2025 IEEE.

## C02 · `3HUQXEWH`

- **Título:** Energy-Efficient Joint Deployment and Routing for Delay-Sensitive Microservices in Edge Computing
- **Año:** 2026
- **Tipo:** journalArticle
- **Autores:** K. Peng; H. Wen; Z. Guo; H. Ge; C. Cai; B. Zhou; M. Hu
- **DOI:** 10.1109/TSUSC.2025.3633312

Microservice as a promising architecture has been widely employed in edge computing to support sensitive-latency online applications. Unfortunately, the deployment of numerous microservices creates complex invocations and requires frequent communications, which brings significant challenges to service deployment and request routing. Moreover, the strict requirements for low energy consumption and low latency in edge computing further exacerbate these difficulties. In this case, it is crucial to optimize the joint microservices deployment and request routing using a meticulous and energy-efficient approach. However, existing studies often overlook their interdependence and treat them as separate problems. Therefore, we propose a fine-grained approach in this paper to jointly optimize the deployment and request routing of microservices within edge computing scenarios. First, we utilize queuing networks to conduct detailed modeling and mathematical analysis that study the complex invocation relationships, microservice instance sharing, and communication latency. Second, we propose an energy-efficient microservice orchestration algorithm, referred to as Cluster-Processing-based Adaptive Memory Procedure. This algorithm maintains a memory storing elite solution elements, and it iteratively picks up suitable elements from the memory to construct superior solutions. Finally, extensive simulation experiments demonstrate that the proposed algorithm outperforms baseline algorithms significantly in terms of response latency and energy consumption. © 2016 IEEE.

## C03 · `44ALZ2L7`

- **Título:** Model-Driven Dependability and Power Consumption Quantification of Kubernetes-Based Cloud-Fog Continuum
- **Año:** 2023
- **Tipo:** journalArticle
- **Autores:** I. Fe; T.A. Nguyen; A.B. Soares; S. Son; E. Choi; D. Min; J.-W. Lee; F.A. Silva
- **DOI:** 10.1109/ACCESS.2023.3340195

System dependability is pivotal for the reliable execution of designated computing functions. With the emergence of cloud-fog computing and microservices architectures, new challenges and opportunities arise in evaluating system dependability. Enhancing dependability in microservices often involves component replication, potentially increasing energy costs. Thus, discerning optimal redundancy strategies and understanding their energy implications is crucial for both cost efficiency and ecological sustainability. This paper presents a model-driven approach to evaluate the dependability and energy consumption of cloud-fog systems, utilizing Kubernetes, a container application orchestration platform. The developed model considers various determinants affecting system dependability, including hardware and software reliability, resource accessibility, and support personnel availability. Empirical studies validate the model's effectiveness, demonstrating a 22.33% increase in system availability with only a 1.33% rise in energy consumption. Moreover, this methodology provides a structured framework for understanding cloud-fog system dependability, serves as a reference for comparing dependability across different systems, and aids in resource allocation optimization. This research significantly contributes to the efforts to enhance cloud-fog system dependability.  © 2013 IEEE.

## C04 · `4DMWUFUV`

- **Título:** Microservices by Optimization and Experience: Lessons from a Large-Scale Industrial Migration
- **Año:** 2026
- **Tipo:** conferencePaper
- **Autores:** F.S. Felizardo; V.L. Nogueira; J.S. Castanho; T.E. Colanzi; A.M.M.M. Amaral; W.K.G. Assuncao
- **DOI:** 10.1109/SANER67736.2026.00061

The modernization of legacy monolithic systems to microservices architectures promises benefits such as scalability, maintainability, and faster evolution. However, migrating largescale industrial systems remains a challenging task. Existing research on automated or semi-automated decomposition primarily evaluates small-scale applications, neglecting the complexity of large systems with extensive database schemas, and thus provides limited evidence on real-world adoption. This paper reports an industrial case study on migrating a large system comprising over 15,000 classes and 2,300 database tables from a monolithic architecture to a microservices-based architecture. The case study focuses on the initial stages of the migration process, in which the boundaries of the microservices are defined. The migration follows a structured roadmap, using toMicroservices to decompose the legacy system and generate candidate microservice architectures. toMicroservices is an optimization-based approach guided by five criteria: coupling, cohesion, feature modularization, network overhead, and reusability. Candidate architectures were assessed both quantitatively and qualitatively through questionnaires and focus groups with senior practitioners. The results show that the optimization approach produced technically consistent decompositions but inherited modularization deficiencies from the legacy system, leading to fragmented and interdependent services. Practitioners valued the insights and alternatives provided by the approach but emphasized the need for manual refinement to achieve domain alignment and service autonomy. Our findings highlight that optimization-based approaches are best used as decision-support mechanisms rather than as final solutions. This implies that practitioner expertise and business-driven adjustments remain necessary to ensure the feasibility and sustainability of microservice architectures. © 2026 IEEE.

## C05 · `57AIHYEQ`

- **Título:** Sustainable Cloud-Native Infrastructure: AI, Edge, and 5G
- **Año:** 2025
- **Tipo:** conferencePaper
- **Autores:** V. Nunavath; N. Marannan; M.S. Bikshapathi; B. Mirzayev; A. Sottarov
- **DOI:** 10.1109/ICSIT65336.2025.11294470

Smart systems, edge computing, and 5G connection infrastructure are rapidly innovating, and the digital infrastructure carbon footprint is growing. It is shown in this paper that the concept of SCALE (Sustainable, Cloud-native, Low-latency, and Edge optimized) model is presented as a background tool to the resolution of the burning problems of sustainability in cloud-native implementations. We show how carbon conscious orchestration, microservice system design, conscious edge deployment and esoteric optimization methods are combined to build more sustainable digital infrastructure. Unlike older system design and existing edge-facilitated 5G, our results suggest that the SCALE model can deliver substantial energy use and carbon emission savings, to say the least, and better system performance and availability. In addition to providing a significant theoretical background and experimental evidence, some major possibilities of future research are also proposed in this paper. © 2025 IEEE.

## C06 · `6N7IZBJ6`

- **Título:** Energy-Efficient Microservices Architecture for Large-Scale E-Commerce Platforms
- **Año:** 2025
- **Tipo:** conferencePaper
- **Autores:** K.K. Ratra; D. Kumar Seth; S. Uppuluri
- **DOI:** 10.1109/SusTech63138.2025.11025688

The more significant the e-commerce websites are and the greater the number of users and transactions each day, the greater the energy demand, both economically and environmentally. The architecture for energy efficiency without compromising performance or scalability is proposed in this paper as an AI-powered hybrid edge-cloud microservices system. The infrastructure intelligently distributes workloads across edge and cloud nodes using AI to identify traffic trends, dynamically assign resources, and run energy efficiently. The design principles are energy-aware microservices, resource scalability, and real-time energy monitoring. The solution saves on overhead using lightweight containerization and allows for elasticity to change. Testing on the ground has proven the architecture to save energy consumption at high-demand times such as Black Friday or latency-sensitive tasks such as personalized retail offers. Implementation issues, scaling of edge nodes, data security are discussed, and more generally, the consequences for viable e-commerce. It builds the basis for greener IT infrastructures and catalyzes innovation toward a sustainable digital future. © 2025 IEEE.

## C07 · `6RJ3CZA6`

- **Título:** Carbon-Aware SLO Enforcement for Cloud-Native Microservices Using Adaptive Reliability Policies
- **Año:** 2026
- **Tipo:** conferencePaper
- **Autores:** J. Almaipeta; S. Madineni; U.R. Sheri
- **DOI:** 10.1109/ICAISET66439.2026.11542095

Cloud-native microservices architectures have transformed how modern enterprises build and operate distributed systems. However, the rapid expansion of elastic cloud workloads has significantly increased energy consumption and associated carbon emissions. Traditional Service Level Objective (SLO) enforcement mechanisms focus primarily on availability and latency guarantees without considering environmental impact. This paper introduces a carbon-aware SLO enforcement framework that dynamically adjusts reliability policies based on real-time carbon intensity signals and workload criticality. By integrating carbon telemetry with adaptive reliability controllers, the proposed system balances performance, resilience, and sustainability objectives. The framework enables enterprises to reduce carbon footprint while preserving business-critical reliability guarantees. Experimental validation in a Kubernetes-based microservices environment demonstrates measurable reductions in energy consumption without violating SLO constraints. The results highlight the feasibility of embedding sustainability directly into reliability engineering practices for next-generation cloud-native platforms. © 2026 IEEE.

## C08 · `7S7LJCP8`

- **Título:** Research and Application of Distributed Task Scheduling for Smart Energy Services
- **Año:** 2024
- **Tipo:** conferencePaper
- **Autores:** Z. Zhang; Z. Xu; R. Li; Mokhlis H.; Siano P.
- **DOI:** 10.1117/12.3024334

Smart energy services are an important support platform for the development of a comprehensive energy business. Based on CPS, they connect with energy consumption scenarios such as communities, commercial buildings, industrial enterprises, and parks, achieve massive data acquisition of energy equipment, energy conservation, and consumption reduction, and smart regulation of flexible loads. They are also built on cloud platforms and microservice architectures. Distributed task scheduling technology is widely used in massive data acquisition, data archiving, data supplementary acquisition, data quality, data calculation, energy consumption analysis, energy efficiency analysis, energy efficiency diagnosis, monitoring alarm, instruction encryption, and issuance, energy efficiency report generation and push and many other scenarios for processing. There are various shortcomings in the existing distributed task scheduling under the microservice architecture mode. In order to fully leverage the important role of distributed task scheduling in smart energy services based on microservice architecture, this article analyzes the characteristics of microservice architecture and the shortcomings of existing distributed task scheduling and applies the design concepts of distributed application coordination services, balanced sharding, and microservice architecture to study a distributed task scheduling oriented towards microservice architecture, effectively supporting the widespread application of smart energy in distributed task scheduling. © 2024 SPIE.

## C09 · `9EPN65BA`

- **Título:** Efficient Microservice Deployment in the Edge-Cloud Networks with Policy-Gradient Reinforcement Learning
- **Año:** 2024
- **Tipo:** journalArticle
- **Autores:** K. Afachao; A.M. Abu-Mahfouz; G.P. Hanke
- **DOI:** 10.1109/ACCESS.2024.3461149

The rise of user-centric design demands ubiquitous access to infrastructure and applications, facilitated by the Edge-Cloud network and microservices. However, efficiently managing resource allocation while orchestrating microservice placement in such dynamic environments presents a significant challenge. These challenges stem from the limited resources of edge devices, the need for low latency responses, and the potential for performance degradation due to service failures or inefficient deployments. This paper addresses the challenge of microservice placement in Edge-Cloud environments by proposing a novel Reinforcement Learning algorithm called Bi-Generic Advantage Actor-Critic for Microservice Placement Policy. This algorithm's ability to learn and adapt to the dynamic environment makes it well-suited for optimizing resource allocation and service placement decisions within the Edge-Cloud. We compare this algorithm against three baseline algorithms through simulations on a real-world dataset, evaluating performance metrics such as execution time, network usage, average migration delay, and energy consumption. The results demonstrate the superiority of the proposed method, with an 8% reduction in execution time, translating to faster response times for users. Additionally, it achieves a 4% decrease in network usage and a 2% decrease in energy consumption compared to the best-performing baseline. This research contributes by reproducing the Edge-Cloud environment, applying the novel Bi-Generic Advantage Actor-Critic technique, and demonstrating significant improvements over the state-of-the-art baseline algorithms in microservice placement and resource management within Edge-Cloud environments.  © 2013 IEEE.

## C10 · `9XBFUL5R`

- **Título:** Energy-efficient deployment of IoT applications in remote rural areas using UAV networks
- **Año:** 2022
- **Tipo:** conferencePaper
- **Autores:** J. Galan-Jimenez; A.G. Vegas; J. Berrocal; Youssef H.; Kamoun F.; Zhani M.F.; Kassar M.; Yahia T.; Curado M.; Nguyen T.M.T.
- **DOI:** 10.23919/WMNC56391.2022.9954292

The Internet penetration rates are increasing every year, reaching more than 80% in developed countries. However, there are at least two billion people living in rural and low-income areas experiencing a complete lack of Internet connectivity, which prevents the deployment of key services such as remote health-care, emergency services, remote learning, or personal communications. In order to bring services closer to people living in rural areas, this paper exploits the capabilities of Unmanned Aerial Vehicles (UAVs) to propose an UAV-based network architecture and an energy-efficient algorithm to deploy IoT applications that can improve the quality of life of rural population. In particular, IoT applications are decomposed into microservices, which are deployed into a subset of UAVs to overcome the limitations of running the whole IoT application at a single UAV, which could result in worse outcomes due to their battery and computation limitations. Simulation results over a realistic scenario show the effectiveness of the proposed solution, evaluating the percentage of IoT requests that are served to users in the area under evaluation and reducing the energy consumption required by UAVs when handling such requests.  © 2022 IFIP.

## C11 · `AH79SGKA`

- **Título:** Optimal control of cooling management system for energy conservation in smart home with ANNs-PSO data analytics microservice platform
- **Año:** 2024
- **Tipo:** journalArticle
- **Autores:** S. Sirisumrannukul; T. Intaraumnauy; N. Piamvilai
- **DOI:** 10.1016/j.heliyon.2024.e26937

An intelligent cooling management system with a smart home application is proposed to evaluate optimal target temperatures and air conditioner fan modes, thereby maximizing energy efficiency while ensuring residents' comfort. The proposed system integrates a home energy management system with a sophisticated backend infrastructure designed to enable seamless hardware connectivity for real-time data acquisition from various sensors, a gateway, internet of things (IoT) devices, and servers. Furthermore, it serves as a platform for implementing a software data analytics model, structured upon a microservice architecture, aimed at providing optimal feedback control. The data analytics platform utilized in this research integrates two sets of artificial neural networks (ANNs) and a particle swarm optimization (PSO) algorithm for computation and control. This platform is designed not only to gather real-time ambient data and air conditioner usage records but also to regulate the air conditioner's operation autonomously. By considering aprevailing ambient air condition, the ANNs accurately predict power consumption, indoor temperature, and indoor humidity following adjustments in target temperature and fan mode. The PSO-based data analytics model efficiently selects the most suitable target temperature and fan mode, thereby achieving a dual purpose of enhancing energy conservation while minimizing potential occupant discomfort. This optimization is driven by utilizing the predicted mean vote (PMV) calculated through the analysis performed by the ANNs. Validation of the developed intelligent cooling management system was conducted in a real smart home environment inside a single detached two-story house, using an 8,000 BTU air conditioner as the testbed within an 8 × 5 m2 space accommodating four occupants. The implementation results indicate that the proposed intelligent cooling management system can reliably predict the behavior and ambient data of the air conditioner and give the best-operating settings in any different environment scenarios and therefore shows potential for energy savings in smart home applications. © 2024 The Authors

## C12 · `B8B2X6EL`

- **Título:** SatEdge: Platform of Edge Cloud at Satellite and Scheduling Mechanism for Microservice Modules
- **Año:** 2023
- **Tipo:** journalArticle
- **Autores:** Y. Huang; X. Zhang; Z. Xu
- **DOI:** 10.1109/ACCESS.2023.3330649

Edge cloud at satellite (ECS) is a newly developed edge computing (EC) technology that uses EC services offered by satellites to support high reliability and seamless global coverage. Satellites assume the role of computing and storage nodes for edge clouds, while terrestrial control centers function as cloud centers. In this paper, we propose a novel system and software architecture for the ECS to improve the cloud management of satellite networks and increase the flexibility of satellite service provision at the edge. Then, we propose a platform for the ECS based on KubeEdge called SatEdge. SatEdge has many function modules to meet the needs of the satellite-terrestrial network (STN) such as high reliability, high flexibility, and low latency. On this platform, we designed a microservice scheduling algorithm called optimal microservice scheduling with adaptivity and mobility (OMS-AM). OMS-AM can schedule a globally optimal workflow for microservice modules on the satellites to minimize task processing latency, failed task rate, and energy consumption. Compared with our last work, OMS-AM reduces the task processing latency by 14% at most. Additionally, OMS-AM improves the mobility of the current scheduling method put forth in our previous study, which may help lower the task failure rate. Energy usage and the total normalized costs are additional indicators of the efficiency of the microservice architecture.  © 2013 IEEE.

## C13 · `CBALEIWR`

- **Título:** A Review of Kubernetes Scheduling and Load Balancing Methods
- **Año:** 2023
- **Tipo:** conferencePaper
- **Autores:** Y. Sun; H. Xiang; Q. Ye; J. Yang; M. Xian; H. Wang
- **DOI:** 10.1109/ISPDS58840.2023.10235497

Kubernetes, an open-source project initiated by Google for managing and organizing containers in cloud platforms, has become the preferred choice for deploying large-scale containerized microservice architectures. However, there exist challenges related to allocating hardware resources and optimizing load balancing strategies for external access, which require high reliability and low power consumption. This paper introduces the native scheduling and load balancing strategies in Kubernetes and highlights the current issues in these strategies. Subsequently, it presents four existing optimization and improvement strategies for addressing these issues, along with related research. Furthermore, the paper proposes research directions and development suggestions for large-scale cluster applications and diversified business expansions.  © 2023 IEEE.

## C14 · `DHXHSJRB`

- **Título:** PPTAMη: Energy Aware CI/CD Pipeline for Container Based Applications
- **Año:** 2026
- **Tipo:** conferencePaper
- **Autores:** A. Aneggi; X. Li; A. Janes
- **DOI:** 10.1109/SANER-C67878.2026.00035

Modern container-based microservices evolve through rapid deployment cycles, but CI/CD pipelines still rarely measure energy consumption, even though prior work shows that design patterns, code smells and refactorings affect energy efficiency. We present PPTAMη, an automated pipeline that integrates power and energy measurement into GitLab CI for containerised API systems, coordinating load generation, container monitoring and hardware power probes to collect comparable metrics at each commit. The pipeline makes energy visible to developers, supports version comparison for test engineers and enables trend analysis for researchers. We evaluate PPTAMη on a JWT-authenticated API across four commits, collecting performance and energy metrics and summarising the architecture, measurement methodology and validation. © 2026 IEEE.

## C15 · `FX5VS3KD`

- **Título:** Robotic warehouse management system
- **Año:** 2021
- **Tipo:** journalArticle
- **Autores:** T. Likhouzova; Y. Demianova
- **DOI:** 10.15866/ireaco.v14i1.19993

This study presents two approaches to the prevention of inter-robot collisions. The first approach is to develop trajectory planning and motion control algorithms. The second approach is to reduce the number of auxiliary robots as much as possible. The rigidly programmed systems are less flexible and adaptive than systems capable of independent data analysis and pattern identification. Therefore, this study uses the neural network for robot training and an analytical module (AN) to make decisions regarding the quantity of robots. The AN assisted and non-assisted management systems were examined under the two scenarios, namely the steady and random increment of applications. In both scenarios, using the AN reduced the number of auxiliary robots and, consequently, robot collisions in the operating area. This can help to reduce the warehouse maintenance costs and improve manufacturing scalability. Therefore, the proposed robotic management system has the potential to enhance warehouse efficiency. © 2021 Praise Worthy Prize S.r.l.-All rights reserved.

## C16 · `GNGKJ8F4`

- **Título:** A Green DevOps Framework for Energy-Aware Governance of Digital Services
- **Año:** 2026
- **Tipo:** conferencePaper
- **Autores:** S. Khalfaoui; A. Azmani; Motahhir S.; Bossoufi B.; Siano P.
- **DOI:** 10.1007/978-3-032-19760-3_56

The environmental impact of the information and communication technology sector is growing as data centers and communication networks consume an increasing share of global electricity. This raises concerns about how daily software delivery and operations can account for energy use and emissions. Although DevOps teams have industrialized software delivery, monitoring still focuses on technical indicators such as CPU, memory, and latency with limited visibility into energy use or emissions. GreenOps and Green DevOps seek to integrate sustainability into DevOps workflows, but concrete end-to-end architectures connecting low-level energy measurements to DevOps tooling are rare. We propose a practical Green DevOps monitoring framework that connects per-process and per-container power measurements to an observability stack, using Scaphandre for power metrics, and a lightweight service for aggregation and carbon calculations. This framework enables real-time energy and CO2 monitoring, providing actionable metrics for DevOps team. A case study demonstrates its ability to compare service versions, detect energy regressions in CI pipelines, and support GreenOps use cases. © The Author(s), under exclusive license to Springer Nature Switzerland AG 2026.

## C17 · `IDP3X2UU`

- **Título:** Breaking Down Barriers: Building Sustainable Microservices Architectures with Model-Driven Engineering
- **Año:** 2024
- **Tipo:** conferencePaper
- **Autores:** G. Morais; M. Adda; D. Bork
- **DOI:** 10.1145/3652620.3687799

Despite their promise of circularity and optimized resource consumption, the concrete achievement of sustainability through Microservices Architecture (MSA) faces challenges. Numerous intricate factors can negatively influence MSAs’ design and implementation, compromising their economic and environmental effectiveness. We advocate for adopting standard and shared modeling practices to address these challenges. In this paper, we initiate an open discussion on the root causes of these challenges, relating them to the foundational microservices tenets of independence and autonomy. We also propose directions for researchers and practitioners to expand theoretical and practical knowledge of achieving sustainable microservices architectures through model-driven engineering (MDE). © 2024 Copyright held by the owner/author(s).

## C18 · `IZ3WMT8A`

- **Título:** A Modular Digital Twin Framework for Waste Heat Recovery and Workload Orchestration in Data Centres
- **Año:** 2026
- **Tipo:** conferencePaper
- **Autores:** H.A. Barestrand; A. Kärnebro; R. Upadhyay; J. Summers; C. Yilmaz
- **DOI:** 10.1145/3765611.3815066

Data centres consumed roughly 2 % of European electricity in 2024, rising to approximately 3 % within the EU alone (International Energy Agency, 2025). Demand is projected to grow a further 70 % by 2030, yet nearly all input energy is dissipated as heat that is seldom recovered. The EU Energy Efficiency Directive (2023/1791) now mandates waste heat reporting for facilities above 500 kW of installed IT capacity, but reporting alone does not deliver heat to nearby buildings or district networks. Doing so requires linked monitoring and control across weather forecasts, building demand, the cooling plant, and IT workload. This paper presents the software architecture of a modular digital twin platform that integrates these four domains, evaluated at a laboratory-scale liquid-cooled pilot at the RISE ICE Datacenter. Heat to workload coordination today runs through policy-based planning rules, with a numerical optimiser variant under development. Developed within the EU Horizon Europe HEATWISE project, the platform is built from a pipeline of Julia and Go microservices behind a reactive web dashboard. Its contributions are architectural: a server-authoritative reactive model shared across all connected operators via WebSockets; a deployment split that withholds hardware credentials from simulation containers, so what-if analysis cannot reach pumps, fans, or valves; an in-process Model Context Protocol (MCP) server that gives AI agents the same state view as human operators; and a centralised MQTT bridge for all hardware communication. Each model in the pipeline (weather forecasting, building heat demand, cooling loop simulation, workload-heat coordination) occupies a replaceable service slot behind a defined HTTP contract (endpoints and schemas), so that site-specific models can be substituted without altering the platform. The platform is deployed at the RISE ICE Datacenter in Luleå, Sweden, with ZutaCore HyperCool two-phase direct-to-chip cooling across blade servers and thermal load emulators. Prior characterisation on Open Compute Project (OCP) servers reached up to 90 % liquid-side heat capture at full load [13], and the project targets an Energy Reuse Factor (ERF) of 95 % or above pending system-level measurement.  © 2026 Copyright held by the owner/author(s).

## C19 · `JH3V7N2T`

- **Título:** X-MAN: A Non-Intrusive Power Manager for Energy-Adaptive Cloud-Native Network Functions
- **Año:** 2022
- **Tipo:** journalArticle
- **Autores:** Z. Xiang; M. Howeler; D. You; M. Reisslein; F.H.P. Fitzek
- **DOI:** 10.1109/TNSM.2021.3126822

Emerging microservices demand flexible low-latency processing of network functions in virtualized environments, e.g., as containerized network functions (CNFs). While ensuring highly responsive low-latency CNF processing, the computing environments should conserve energy to reduce costs. In this systems integration study, we develop and evaluate the novel XDP-Monitoring Energy-Adaptive Network Functions (X-MAN) framework for managing the CPU operational states (P-states) so as to reduce the power consumption while prioritizing low-latency service. Architecturally, X-MAN consists of lightweight traffic monitors that are attached to the virtual network interfaces in the kernel space for per-CNF traffic monitoring and a power manager in user space with a global view of the CNFs on a CPU core. Algorithmically, X-MAN monitors the CPU core utilization via hybrid simple and weighted moving average prediction fed by the traffic monitors and a power management based on step-based CPU core frequency (P-state) adjustments. We evaluate X-MAN through extensive measurements in a real physical testbed operating at up to 10 Gbps. We find that X-MAN incurs significantly shorter and more consistent monitoring latencies for the CPU utilization than a state-of-the-art CPU hardware counter approach. Also, X-MAN achieves more responsive CPU core frequency adjustments and more pronounced reductions of the CPU power consumption than a state-of-the-art code instrumentation approach. We make the X-MAN source code publicly available.  © 2004-2012 IEEE.

## C20 · `K6RGHZDG`

- **Título:** Cloud-Native Network Slicing in 5G-Enabled Iot Systems: Architectures, Mechanisms, and Applications
- **Año:** 2026
- **Tipo:** conferencePaper
- **Autores:** V.K. Sharma
- **DOI:** 10.1109/ICCCES62661.2026.11436789

Cloud-native network slicing has emerged as a transformative paradigm in advancing 5G-enabled Internet of Things (IoT) ecosystems. By decomposing traditional monolithic network functions into modular, containerized microservices orchestrated through Software-Defined Networking (SDN), Network Function Virtualization (NFV), and Kubernetes, it enables agile, scalable, and programmable communication infrastructures. This study examines the theoretical foundations and operational mechanisms of cloudnative slicing, emphasizing multi-layered architecture, service mesh integration, and edge-cloud coordination as critical enablers of efficient Quality of Service (QoS) delivery. Artificial intelligence (AI) and machine learning (ML) play an increasingly vital role in predictive orchestration, adaptive resource management, and intent-driven automation for managing distributed network functions. Despite significant advancements, studies reveal continuing challenges in achieving seamless interoperability, energy-efficient orchestration, and secure isolation within multi-tenant domains. Addressing these complexities requires lightweight, standardized frameworks that support cross-domain adaptability and sustainable operation. The advancement of 5 G architectures thus underscores the importance of intelligent orchestration, distributed automation, and context-aware network management to achieve resilient, efficient, and scalable IoT service delivery across diverse application domains. © 2026 IEEE.

## C21 · `P3EDH6QF`

- **Título:** AI-Augmented Chaos Testing: Toward Intelligent Resilience Engineering in Cloud-Native Systems (2025)
- **Año:** 2026
- **Tipo:** conferencePaper
- **Autores:** S. Nigam; S. Patel; A.I. Khan
- **DOI:** 10.1109/ICSEDI66420.2026.11568339

Chaos engineering has become an essential discipline for validating the resilience of cloud-native and distributed systems. However, traditional fault injection often relies on static scenarios that waste resources and overlook cascading interactions. This paper introduces an AI-Augmented Chaos Testing framework that integrates graph neural networks (GNNs) for component criticality analysis, transformer-based anomaly forecasting, and reinforcement learning (RL) for adaptive experiment orchestration, all governed by declarative policy guardrails. A central contribution is the Resilience Mirror, a synchronized digital twin that enables predictive, risk-free, and accelerated experimentation - thereby reducing the energy, time, and cost associated with trial-and-error chaos campaigns. Evaluations across Kubernetes microservices, edge/IoT deployments, and GPU-based AI workloads demonstrate reductions of up to 46% in service-level objective (SLO) violations and 38% in mean time to recovery (MTTR) compared to random baselines, with only ∼7% overhead. By enabling sustainable, intelligent, and quantitatively validated resilience testing, this work positions AI-driven chaos engineering as a cornerstone of dependable and energy-efficient cloud-native systems. © 2026 IEEE.

## C22 · `R3BKH983`

- **Título:** Joint Deployment and Routing for Hybrid AI Services and Microservices in Edge via Deep Reinforcement Learning
- **Año:** 2026
- **Tipo:** journalArticle
- **Autores:** S. Zhang; Y. Yang; F. Guo; Y. Hu; M. Hu; K. Peng; C. Cai; Z. Xiong
- **DOI:** 10.1109/JIOT.2026.3655386

The big data era has accelerated the development of artificial intelligence (AI). The model-as-a-service (MaaS) paradigm has been used to address the substantial challenges associated with the organization and development of AI services. However, the successful delivery of complete AI applications is contingent upon the robust collaboration between microservice architectures and AI services. In this case, hybrid orchestration of AI services and microservices is highly necessary, but it still brings challenges. Furthermore, due to the heterogeneity of servers, resource competition, and multi-instance, the difficulty of hybrid orchestration modeling is increased. When considering intricate service dependencies among AI services and microservices, the tight coupling of deployment and routing leads to complex joint optimization problems, vastly aggravating the pressure of hybrid orchestration. Nonetheless, extant literature largely failed to address the intricate competitive and collaborative relationships between AI services and microservices, and fine-grained latency analysis with multi-instance modeling in the hybrid orchestration problem. Therefore, we study joint deployment and routing for hybrid AI services and microservices in heterogeneous edge. First, we conduct a precise analysis of latency and energy consumption, based on queuing networks and multi-instance models. Second, we propose a reinforcement learning (RL) method based on potential functions and segmented rewards (PS_SAC) to optimize end-to-end latency and system energy consumption, achieving efficient hybrid orchestration. Finally, through extensive simulation experiments, the algorithm demonstrates significant advantages in reducing latency, improving resource utilization, and lowering system energy consumption.  © 2026 IEEE.

## C23 · `RI7V4DD4`

- **Título:** SEGA: Secured Edge Gateway Microservices Architecture for IIoT-Based Machine Monitoring
- **Año:** 2022
- **Tipo:** journalArticle
- **Autores:** A. Ghosh; A. Mukherjee; S. Misra
- **DOI:** 10.1109/TII.2021.3102158

In this article, we propose SEGA, a secured edge gateway microservices architecture for industrial Internet of things-based monitoring of machines in industries. SEGA allows the secured collection, transmission, and temporary storage of data within the edge network. A k-nearest neighbors-based analytics module hosted on the edge gateway processes time-sensitive machine monitoring data on the gateway itself and identifies machines' operational status. The system predicts the machine state and displays the monitored parameters such as current consumed, power factor, power consumption, and vibrational state of machinery. SEGA also enables secured offloading of data and advanced analytical functions from the edge gateway to the cloud. SEGA's deployment results show negligible changes in the edge gateway's performance due to the inclusion of various security and encryption mechanisms. However, the resource-constrained edge sensor nodes show an increase in wireless packet transmission latencies between them and the gateway by approximately 84.12 ms.  © 2005-2012 IEEE.

## C24 · `SENWCA8L`

- **Título:** Energy-Delay-Aware Joint Microservice Deployment and Request Routing With DVFS in Edge: A Reinforcement Learning Approach
- **Año:** 2025
- **Tipo:** journalArticle
- **Autores:** L. Wang; X. Liu; H. Ding; Y. Hu; K. Peng; M. Hu
- **DOI:** 10.1109/TC.2025.3535826

The emerging microservice architecture offers opportunities for accommodating delay-sensitive applications in edge. However, such applications are computation-intensive and energy-consuming, imposing great difficulties to edge servers with limited computing resources, energy supply, and cooling capabilities. To reduce delay and energy consumption in edge, efficient microservice orchestration is necessary, but significantly challenging. Due to frequent communications among multiple microservices, service deployment and request routing are tightly-coupled, which motivates a complex joint optimization problem. When considering multi-instance modeling and fine-grained orchestration for massive microservices, the difficulty is extremely enlarged. Nevertheless, previous work failed to address the above difficulties. Also, they neglected to balance delay and energy, especially lacking dynamic energy-saving abilities. Therefore, this paper minimizes energy and delay by jointly optimizing microservice deployment and request routing via multi-instance modeling, fine-grained orchestration, and dynamic adaptation. Our queuing network model enables accurate end-to-end time analysis covering queuing, computing, and communicating delays. We then propose a delay-aware reinforcement learning algorithm, which derives the static service deployment and routing decisions. Moreover, we design an energy-aware dynamic frequency scaling algorithm, which saves energy with fluctuating request patterns. Experiment results demonstrate that our approaches significantly outperform baseline algorithms in both delay and energy consumption. © 1968-2012 IEEE.

## C25 · `UJNHCQDA`

- **Título:** FUDGE: A frugal edge node for advanced IoT solutions in contexts with limited resources
- **Año:** 2020
- **Tipo:** conferencePaper
- **Autores:** K. Nakamura; P. Manzoni; M. Zennaro; J.-C. Cano; C.T. Calafate; J.M. Cecilia
- **DOI:** 10.1145/3410670.3410857

The growing connection between the Internet of Things (IoT) and Artificial Intelligence (AI) poses many challenges that require novel approaches and even a rethinking of the entire communication and processing architecture to meet new requirements for latency, reliability, power consumption and resource usage. Edge computing is a promising approach to meet these challenges that can also be beneficial in delivering advanced AI-based IoT solutions in areas where connectivity is scarce and resources are generally limited. In this paper, we introduce an edge/fog generic architecture to allow the adoption of edge solutions in IoT deployments in poorly connected and resource limited scenarios. To this end, we integrate, using microservices, an MQTT based system that can collect ingress data, handle their persistency, and coordinate data integration with the cloud using a specific service called aggregator. The edge stations have a dedicated channel with the aggregator based on LoRa to enable long-range transmissions with low power consumption. Some details of the implementation aspects are described along with some preliminary results. Initial testing of the architecture indicates that it is flexible and robust enough to become an alternative for the deployment of advanced IoT services in resource-constrained contexts. © 2020 ACM.

## C26 · `VWX7WVLB`

- **Título:** Research and Application of Cloud Master Station Architecture for The Acquisition of Electric Energy Data Based on Big Data
- **Año:** 2023
- **Tipo:** conferencePaper
- **Autores:** X. Ding; C. Wang; Z. Li; J. Wang; Q. Xu; Z. Huang
- **DOI:** 10.1145/3627377.3627396

With the continuous deepening of the construction of new power systems and the deepening application of user side data collection, the main station of the electric energy data collection system has encountered bottlenecks in data collection, calculation, storage, etc. which cannot meet the needs of rapid business development. This paper proposes a master station system technical scheme with high-frequency real-time acquisition characteristics, which comprehensively resolves the efficiency issues of high-frequency concurrent interaction, Real-time computing, and massive data storage. It is based on Microservices architecture, distributed storage, real-time stream computing, memory batch computing, and other technologies. It has been established through experimental environment verification and on-site application in a particular Chinese province that the suggested scheme can significantly increase the collection capacity of the power consumption information collection master station and enhance the functionality of the conventional centralized collection master station. © 2023 ACM.

## C27 · `W9XHA8RD`

- **Título:** Multi-Criteria Deep Reinforcement Learning Energy-Aware and QoS-Driven Scheduling for Containerized Microservices in Docker Swarm Clusters
- **Año:** 2026
- **Tipo:** journalArticle
- **Autores:** A.A. Prajapati; M.M. Patel
- **DOI:** 10.22034/aeis.2026.568553.1405

Efficient scheduling of containerized microservices is essential to ensure performance, scalability, and quality of service in cloud native environments. Docker Swarm comes with three container scheduling strategies by default: Spread, Binpack, and Random. These policies are based on static heuristics and lack awareness of dynamic resource conditions and application-level performance metrics. As a result, they often lead to resource imbalance and degraded performance under cumulative and chronic workloads. This paper proposes MCSCM-RL (Multicriteria Scheduling of Containerized Microservices-Reinforcement Learning), a scheduler evaluated on Docker Swarm clusters. The new scheduling approach integrates container-level metrics, such as CPU and memory utilization, and container counts, with application-level QoS metrics, such as average startup time and average response time. A three-node Docker Swarm cluster with one manager and two worker nodes are used to gather real-time data, which is then used to continuously train the best node selection policies using a Deep Q-Network. Extensive experimental evaluation is conducted under both clean and cumulative deployment scenarios for containerised microservices. The results show that the proposed scheduler consistently outperforms default Docker Swarm schedulers across all evaluated metrics. Against the reference container scheduling strategies, the proposed scheduler can attain a reduction of CPU utilization by up to 25%, improve memory utilization, have lower startup latency, and provide consistent response time behavior. The proposed scheduler avoids the instability associated with the Random scheduler while effectively mitigating resource peaks commonly observed with Spread and Binpack schedulers. The proposed scheduler offers an adaptive, quality of service-aware, and energy-efficient solution for scheduling of containerized microservices in Docker Swarm architecture. Future work will focus on applying predictive workload modelling, extending to larger heterogeneous clusters or Kubernetes. © 2026 by the authors.

## C28 · `WI3GQKNF`

- **Título:** User-Centric IoT Service Placement in Shared Edge Computing Infrastructures
- **Año:** 2025
- **Tipo:** journalArticle
- **Autores:** T. Sylla; L. Mendiboure; M.A. Chalouf; L. Alouache; H. Aniss; F. Krief
- **DOI:** 10.1007/s42979-025-04065-3

Edge Computing is now emerging as an essential component of network architectures for guaranteeing short response times to IoT applications that are increasingly demanding in terms of processing power and latency. However, the multitude of IoT applications and the existence of heterogeneous Edge architectures means that we need to define an effective placement solution to determine, in real time, how to best distribute (micro)services between the various Edge Computing servers. To do this, in addition to user mobility, which is a point that is almost systematically taken into account, two other elements seem to be decisive for service placement: (a) interdependency between microservices, for example, for regular access to a database, and (b) prioritization between applications, for example to guarantee the smooth running of critical applications. That is why in this article we propose a fuzzy logic-based placement solution that includes these two ideas (interdependence, priority) and also proposes, for the first time in this field, the idea of taking user priority into account for scenarios of low availability of resources and applications with identical levels of criticality. The evaluations carried out, based on a Kubernetes deployment, tend to demonstrate the potential of our solution compared to existing placement work in terms of performance (in particular latency, reliability of placement), energy efficiency and scalability. © The Author(s), under exclusive licence to Springer Nature Singapore Pte Ltd. 2025.

## C29 · `ZAVB6MMR`

- **Título:** Energy-Efficient and Communication-Aware Resource Allocation in Container-Based Cloud with Group Genetic Algorithm
- **Año:** 2023
- **Tipo:** conferencePaper
- **Autores:** Z. Fang; H. Ma; G. Chen; S. Hartmann; Monti F.; Mecella M.; Rinderle-Ma S.; Ruiz Cortés A.; Zheng Z.
- **DOI:** 10.1007/978-3-031-48421-6_15

Microservice is a new architecture for application development that makes applications more flexible to deploy, extend and update compared to monolithic architectures. As container-based clouds rapidly gained popularity in recent years, more microservices are deployed in containers and composed of complex and elaborated applications for users. The challenges of microservices deployment in a container-based clouds arise from two-level resource allocations to not only minimize the overall energy consumption but also to reduce the communication data volume between microservices in physical networks to improve application performance. However, there is still a lack of research that considers these two important challenges jointly during microservice composition and resource allocation. Motivated by this, in this work, we propose a genetic algorithm-based algorithm, namely EC-GGA, to not only minimize the energy consumption in cloud data centers but also minimize the communication data volume of applications. We compare EC-GGA with several state-of-the-art algorithms to demonstrate the effectiveness of our proposed algorithm. © 2023, The Author(s), under exclusive license to Springer Nature Switzerland AG.

## C30 · `ZDJ9Z26V`

- **Título:** Energy-Aware Microservice-Based SaaS Deployment in a Cloud Data Center Using Hybrid Particle Swarm Optimization
- **Año:** 2024
- **Tipo:** journalArticle
- **Autores:** A. Alzahrani; M. Tang
- **DOI:** 10.1109/ACCESS.2024.3462894

The deployment of software as a service (SaaS) using a microservice architecture offers several benefits, including scalability, flexibility, and ease of maintenance. One of the most important advantages of the new microservice-based SaaS deployment is that the increase in energy consumption incurred by the deployment of a new microservice-based SaaS can be considered. With the aim of reducing the increase in energy consumption, this paper proposes a new method, namely Hybrid Particle Swarm Optimization (HPSO), to solve the microservice-based SaaS deployment problem. The HPSO incorporates adaptive inertia weight, cognitive, and social parameters to balance the trade-off between exploration and exploitation during the optimization process. Furthermore, the HPSO incorporates a local optimizer to improve the best global solution within the swarm, with a specific emphasis on improving energy efficiency. To evaluate the performance of the HPSO, we have implemented it and compared it with a GA method by experiment. The experimental results have shown that the HPSO can further reduce the increase in energy consumption by 3.68% compared to GA.  © 2013 IEEE.
