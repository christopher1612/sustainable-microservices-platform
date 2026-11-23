# Ola 2 del cribado restante

Reglas confirmadas. Título y abstract solamente. No usar conocimiento externo ni PDF.

- Incluir solo si el objeto son microservicios y hay un aporte de métrica, táctica o herramienta sobre energía, carbono o un atributo verde.
- Si el abstract nombra microservicios, no usar no-CI3. Si el dominio domina, CE3. Si el aporte es el procesador o un estado C, CE2. Si la energía es solo un desafío o un eslogan, no-CI4.
- Scheduling energético de microservicios en clúster, edge o fog genérico: incluir, operacional. No es refactorización arquitectónica.
- Optimizar réplicas, placement o costo de despliegue sin cambiar contratos ni comunicación: incluir, operacional.
- Una plataforma de CI/CD o de medición que recomienda cambios, incluso pasar de monolito a microservicios, se incluye como plataforma. No es no-CI4.
- Una review cuyo aporte es el impacto ambiental del scheduling o de la arquitectura de microservicios se incluye como revisión.
- Energía o low power solo como requisito, desafío o beneficio lateral, sin aporte: excluir no-CI4.
- CE6 solo si el abstract no nombra energía ni carbono.
- El abstract no establece microservicios como objeto: excluir no-CI3.
- CE5 solo si se mide el costo energético del mecanismo de seguridad.
- Frontera solo si dos códigos siguen siendo honestamente posibles después de estas reglas.
- Devolver una tabla markdown: id, key, decision, criterion, class, evidence, note. evidence es una frase copiada del abstract.


## Registros

## W2A01 · `7ED6TN7H`

- **Título:** Continuous Delivery Platform Development in the Cloud-Native Era
- **Año:** 2025
- **Autores:** Z.G. Yang; A.S. Alon; L.L. Alejandro; J. Paguigan; C.H. Benito
- **DOI:** 10.1109/DASA68193.2025.11498845

With the rapid development of cloud computing technologies and the widespread adoption of microservices architecture, traditional software development and deployment models can no longer meet the strict requirements of modern enterprises for rapid delivery, high availability, and security. This paper proposes and implements an enterprise-level cloud-native continuous delivery platform that adopts a Flask server-side rendering architecture and integrates core technological innovations including service-level fine-grained permission isolation, unified management of massive Kubernetes service configurations, and production environment stability enhancement. Through innovative production environment stability control mechanisms, the platform implements key functions such as core service mandatory waiting mechanisms, monitoring screenshot upload verification, release process pause/resume control, rapid rollback mechanisms, release time window control, automated security scanning, and release notification closed-loop management. Deeply integrated with mainstream CI/CD toolchains such as Jenkins, it supports end-to-end automated delivery from code commit to production, covering advanced deployment strategies such as canary releases and blue-green deployments. According to the evaluation strategy indicators, compared to the traditional "cloud-based virtual machines + Jenkins"model, the new platform has improved deployment efficiency, rollback time, resource utilization, and fault recovery capability by 85.7%, 85.5%, 52.1%, and 69.6% respectively, providing strong technical support for enterprise digital transformation and meeting ISO 25010 software quality standards and security compliance requirements for enterprise applications. © 2025 IEEE.

## W2A02 · `7FIVZKAA`

- **Título:** A Measurement-Driven Approach to Enhancing Sustainability in Microservice Architectures
- **Año:** 2025
- **Autores:** E. O'Dea
- **DOI:** 10.1109/ICSA-C65153.2025.00031

The Information and Communication Technology (ICT) sector plays a significant role in shaping modern society, but its environmental impact has become a growing concern due to the increasing energy demands of complex systems. Among these, microservice architectures are gaining widespread adoption for their flexibility and scalability in software design. However, their distributed nature and intricate communication patterns may introduce unique challenges in achieving energy efficiency, further contributing to the sector's environmental footprint. This research proposes a comprehensive framework to evaluate the energy efficiency of microservice-based systems. The frame-work includes a systematic method for energy assessment, identification of inefficiencies through anti-pattern analysis, and the application of green refactoring strategies that optimize energy consumption while maintaining other software quality attributes, such as performance and maintainability. By addressing these attributes through measurement-driven optimization, this study ensures that energy efficiency improvements do not compromise the long-term health of software systems. The outcomes aim to provide actionable tools and insights to integrate sustainability into the software development lifecycle of microservice-based applications. © 2025 IEEE.

## W2A03 · `7I53RGGB`

- **Título:** IONIC-Vue Based Mobile Computing System Design for Smart Pole Air Quality Monitoring in Urban Areas
- **Año:** 2026
- **Autores:** D.K.S. Suditresnajaya; I.M.A.O. Gunawan; M.S. Gitakarma; I.M.A. Wirawan; G. Indrawan; Joshi A.; Ragel R.G.; [given-name] Kartik S.
- **DOI:** 10.1007/978-3-032-19690-3_6

Monitoring methods are necessary because urban air pollution has an impact on increasing serious risks to human health and the environment. Nevertheless, these systems have drawbacks such as expensive infrastructure, scant monitoring, and insufficient real-time capability. Based on these limitations, this research proposes a comprehensive mobile computing-based monitoring system by integrating an Internet of Things (IoT) sensor network with a cross-platform mobile application. Development with the IONIC-Vue framework results in a system capable of 90% code reuse and a 40% reduction in development costs compared to the original approach, while maintaining native performance. A three-tier, microservices-based architecture supports real-time scalability capable of handling up to 100,000 sensor readings per minute with a latency of <30 s. Data is transmitted over MQTT using smart pole hardware that is outfitted with environmental, particulate matter, and CO2 sensors, guaranteeing dependable and effective communication. In addition to meeting system performance goals for responsiveness, energy efficiency, and data usage, the system offers an interface that complies with accessibility standards. In comparison to current options, evaluation results show cost-effectiveness, real-time monitoring, and an improved user experience. This research offers a scalable framework for future smart city air quality monitoring and predictive analytics by presenting a revolutionary cross-platform mobile computing architecture tailored for IoT sensor integration. © The Author(s), under exclusive license to Springer Nature Switzerland AG 2026.

## W2A04 · `7RM6RQFX`

- **Título:** A cyber-physical management system for medium-scale solar-powered data centers
- **Año:** 2023
- **Autores:** M.D. Dikaiakos; N.G. Chatzigeorgiou; A. Tryfonos; A. Andreou; N. Loulloudes; G. Pallis; G.E. Georgiou
- **DOI:** 10.1002/cpe.7658

The effort to reduce the environmental impact and carbon footprint of data-center operations has led to the emergence of “green” data centers, which are designed to reduce energy consumption and to increase their use of Renewable Energy Sources (RES). Despite the advances demonstrated by hyper-scale facilities in energy efficiency and the use of green energy, small and medium-scale data centers, which contribute to over 50% of the total electricity consumption and carbon emissions of the sector, face significant challenges in the adoption and exploitation of RES. In this article, we present the steps taken to transform a medium-scale, academic data center into a “green” one that uses solar power. In particular, we describe the design and implementation of: (i) a collocated photovoltaic facility and (ii) a cyber-physical system comprising IoT sensor devices, a microservices platform, and a visualization and analytics dashboard that supports the configuration and monitoring of the infrastructure. Using data collected from the platform and dashboard, we show the environmental and financial advantages derived from this transformation, and the potential that arises from the availability of integrated operational data. © 2023 The Authors. Concurrency and Computation: Practice and Experience published by John Wiley & Sons Ltd.

## W2A05 · `7SX6VS3I`

- **Título:** Intelligent Automation of Ontology Validation Using SPARQL and AI-Driven Rule Engines
- **Año:** 2026
- **Autores:** I.K. Singh
- **DOI:** 10.51483/IJAIML.6.2s.2026.456-464

Ontology-driven systems increasingly underpin enterprise and biomedical data ecosystems, where semantic interoperability and standardized knowledge representation are essential for scientific discovery, regulatory reporting, and decision support. Yet maintaining ontological consistency and correctness at the scale of contemporary knowledge graphs, which routinely span hundreds of thousands to billions of triples, remains a labor-intensive endeavor that strains the limits of conventional Description Logic reasoners. This article proposes a hybrid validation framework that combines deterministic query-based validation expressed in the SPARQL Protocol and RDF Query Language with adaptive, AI-driven rule engines based on neuro-symbolic reasoning. The framework decomposes validation into two complementary layers: a symbolic layer that executes Shapes Constraint Language and SPARQL-based axioms for verifiable structural compliance, and a learning layer that identifies anomalies, infers candidate constraints, and ranks rule relevance using machine-learning models trained on curated ontology repair corpora. The framework is articulated as a microservices architecture engineered for scalability, sustainability, and operational governance. Empirical synthesis from comparable deployments suggests speedups of five to ten times over baseline reasoners, precision above ninety-five percent in rule recommendation, and carbon footprint reductions of up to forty percent through carbon-aware scheduling and infrastructure profiling. By embedding both verifiability and adaptability into a unified pipeline, the proposed approach establishes a practical foundation for continuous, sustainable, and high-assurance ontology governance in enterprise environments. © 2026, SvedbergOpen. All rights reserved.

## W2A06 · `7WGI8UKV`

- **Título:** Campus Electrical Energy Consumption Online Monitoring System Based on Microservice Architecture
- **Año:** 2026
- **Autores:** C. Wang
- **DOI:** 10.1109/ISCTIS70043.2026.11572046

With the rapid development of smart campus construction and the increasing demand for energy management in universities, traditional monolithic architecture-based energy monitoring systems have exposed significant limitations in terms of scalability, maintainability, and real-time performance. This paper proposes a campus electricity energy consumption online monitoring system based on microservice architecture, which integrates Internet of Things (IoT), big data processing, and cloudnative technologies. The system adopts Spring Cloud as the microservice framework, uses MQTT protocol for smart meter data collection, employs Apache Kafka as the message queue, and utilizes InfluxDB as the time-series database for efficient storage and query of massive energy consumption data. Through containerization based on Docker and Kubernetes, the system achieves flexible deployment and elastic scaling. Experimental results demonstrate that compared with traditional monolithic architecture, the proposed microservice-based system reduces average response time by 65%, improves throughput by 120%, and enhances horizontal scalability by 180%. The system has been deployed in a university campus with 328 smart meters, successfully monitoring 5 major functional areas and achieving 15.2% energy savings through data-driven optimization strategies. © 2026 IEEE.

## W2A07 · `87P7XUS6`

- **Título:** Towards smarter IoT through taxonomy and prospective directions for microservices placement in fog computing paradigms
- **Año:** 2026
- **Autores:** Y.M. Dalal; S. Supreeth; S. Rohith; G. Shruthi; B.J. Sowmya
- **DOI:** 10.1007/s44163-025-00601-5

The integration of fog computing and microservice architecture (MSA) is transforming the deployment of Internet of Things (IoT) applications by enabling scalable, low-latency, resource-efficient solutions at the network edge. This review thoroughly explores the relationship between MSA and fog computing, focusing on the dynamic placement of microservice-based IoT applications. We introduce a novel taxonomy that classifies placement strategies according to adaptability, QoS awareness, energy efficiency, security, and orchestration complexity. Through a systematic review of more than 50 peer-reviewed studies published between 2018 and 2025, we identified significant research gaps, including limited support for hybrid fog-cloud elasticity, insufficient attention to distributed security and privacy, and underdeveloped resource management for heterogeneous edge nodes. This review also highlights the emerging influence of technologies such as quantum computing, digital twins, and net-zero emission frameworks. By synthesizing state-of-the-art methods, practical case studies, and future research directions, this study provides actionable guidelines for optimizing microservice placement and orchestration in fog-IoT ecosystems, serving as a roadmap for researchers and practitioners aiming to advance next-generation IoT applications. © The Author(s) 2026.

## W2A08 · `896MXTKP`

- **Título:** An Intelligent Edge System for Face Mask Recognition Application
- **Año:** 2022
- **Autores:** T. Le-Anh; B. Nguyen-Van; Q. Le-Trung; Vo N.; Vien Q.; Ha D.
- **DOI:** 10.1007/978-3-031-08878-0_8

In the modern age, the growth of embedded devices, IoT (Internet of Things), 5G (Fifth Generation) and AI (Artificial Intelligence), has driven edge AI applications. Adopting Edge computing for AI applications intends to deal with power consumption, network capacity, response latency issues. In this paper, we introduce an intelligent edge system. It aims to assist with managing and developing microservices based AI applications on embedded computers with limited hardware resource. The proposed system uses Docker/Containerd and lightweight Kubernetes cluster (K3s) for high availability, self-healing, load balancing, scaling and automated deployment. It also facilitates GPU (Graphics Processing Unit) to speed up AI applications. The centralized cluster management and monitoring features simplify clusters and services administration, especially on a large scale. Meanwhile, container registry and DevOps platform with built-in code repository and CI/CD (Continuous Integration/Continuous Delivery) offer continuous integration and delivery for AI applications running on the cluster. This improves the process of AI applications development and management at the edge. In this experience, we implement the face mask recognition application with the proposed system. This application engages the state-of-the-art and lightweight object detection models with deep learning, observing mask violations to contribute to reducing the spread of COVID-19 disease. © 2022, ICST Institute for Computer Sciences, Social Informatics and Telecommunications Engineering.

## W2A09 · `8CFAWE9Z`

- **Título:** Smart Resource Allocation in Mobile Cloud Next-Generation Network (NGN) Orchestration with Context-Aware Data and Machine Learning for the Cost Optimization of Microservice Applications
- **Año:** 2024
- **Autores:** M.U. Hassan; A.A. Al-Awady; A. Ali; M.M. Iqbal; M. Akram; H. Jamil
- **DOI:** 10.3390/s24030865

Mobile cloud computing (MCC) provides resources to users to handle smart mobile applications. In MCC, task scheduling is the solution for mobile users’ context-aware computation resource-rich applications. Most existing approaches have achieved a moderate service reliability rate due to a lack of instance-centric resource estimations and task offloading, a statistical NP-hard problem. The current intelligent scheduling process cannot address NP-hard problems due to traditional task offloading approaches. To address this problem, the authors design an efficient context-aware service offloading approach based on instance-centric measurements. The revised machine learning model/algorithm employs task adaptation to make decisions regarding task offloading. The proposed MCVS scheduling algorithm predicts the usage rates of individual microservices for a practical task scheduling scheme, considering mobile device time, cost, network, location, and central processing unit (CPU) power to train data. One notable feature of the microservice software architecture is its capacity to facilitate the scalability, flexibility, and independent deployment of individual components. A series of simulation results show the efficiency of the proposed technique based on offloading, CPU usage, and execution time metrics. The experimental results efficiently show the learning rate in training and testing in comparison with existing approaches, showing efficient training and task offloading phases. The proposed system has lower costs and uses less energy to offload microservices in MCC. Graphical results are presented to define the effectiveness of the proposed model. For a service arrival rate of 80%, the proposed model achieves an average 4.5% service offloading rate and 0.18% CPU usage rate compared with state-of-the-art approaches. The proposed method demonstrates efficiency in terms of cost and energy savings for microservice offloading in mobile cloud computing (MCC). © 2024 by the authors.

## W2A10 · `8CTYYVB5`

- **Título:** Intelligent office environment measurement and control system
- **Año:** 2025
- **Autores:** J. Na; Y. Ma
- **DOI:** 10.1109/IoTAAI66837.2025.11213184

In response to problems of complex equipment management, energy waste, and difficult air quality control in traditional office environments, this paper designs and implements an intelligent office environment measurement and control system based on Internet of Things technology. The system adopts a six-layer architecture including perception layer, execution layer, transport layer, network layer, service layer, and application layer, combined with ZigBee wireless communication technology, to achieve real-time perception of environmental parameters and intelligent control of devices. The system adopts a fuzzy control algorithm designed based on Simulink, constructing temperature-humidity and air quality fuzzy control systems respectively, effectively handling nonlinear control problems with multi-parameter coupling. The hardware is based on STM32F407 microcontroller with multiple sensor nodes. The software includes FreeRTOS-based gateway software, Spring Boot microservice cloud architecture for data processing and storage, a Vue.js web management platform, and an Android application with MVVM architecture. Test results show the system can accurately collect environmental data in real-time, and the fuzzy controller intelligently adjusts device operation mode and intensity according to environmental status. This system improves office comfort and health protection levels, providing technical support for optimizing energy efficiency.  © 2025 IEEE.

## W2A11 · `8IK3HNRS`

- **Título:** Comparative analysis of rule-based heuristic algorithms for microservice chain placement in fog computing
- **Año:** 2025
- **Autores:** M.S.M. Pakpahan; L.E. Nugroho
- **DOI:** 10.1016/j.rineng.2025.104299

The rapid proliferation of IoT devices has created unprecedented demands for efficient, low-latency data processing in networks. Fog computing emerges as a critical solution by leveraging decentralized computational resources, yet faces fundamental challenges in resource management, particularly in solving the Fog Application Placement Problem (FAPP) efficiently while maintaining performance in dynamic scenarios. While recent works have gravitated toward sophisticated approaches with many dependencies, the often-overlooked rule-based heuristics offer fast, one-shot placement solutions. However, their performance characteristics remain inadequately analyzed, which is crucial given their one-shot nature without gradual improvement capabilities. This research addresses this gap through comprehensive empirical evaluation of rule-based approaches using the YAFS simulator, focusing on examining response time and network usage metrics. Our results demonstrate that rule-based heuristics consistently outperform genetic algorithms (GA) across all tested scenarios, achieving faster execution times while maintaining superior performance metrics. Through systematic analysis of placement patterns, network transmission patterns, and response time components, we provide a complete performance characterization of rule-based methods for FAPP. These findings offer critical insights for implementing lightweight placement solutions in emerging fog deployments. The study establishes a foundation for next-generation fog resource management through the development of dynamic heuristic algorithms, security-based algorithms, energy-aware solutions, and their integration with machine learning techniques for dynamic evaluation. © 2025 The Authors

## W2A12 · `8MQCJC8V`

- **Título:** Edge-to-Cloud Continuum Orchestrator Based on Heterogeneous Nodes for Urban Traffic Monitoring
- **Año:** 2025
- **Autores:** P. Ruiu; A. Lagorio; C. Rubattu; M. Anedda; M. Sanna; M. Fadda
- **DOI:** 10.3390/fi17120574

This paper presents an edge-to-cloud orchestrator capable of supporting services running at the edge on heterogeneous nodes based on general-purpose processing units and Field Programmable Gate Array (FPGA) platform (i.e., AMD Kria K26 SoM) in an urban environment, integrated with a series of cloud-based services and capable of minimizing energy consumption. A use case of vehicle traffic monitoring is considered in a mobility scenario involving computing nodes equipped with video acquisition systems to evaluate the feasibility of the system. Since the use case concerns the monitoring of vehicular traffic by AI-based images and video processing, specific support for application orchestration in the form of containers was required. The development concerned the feasibility of managing containers with hardware acceleration derived from the Vitis AI design flow, leveraged to accelerate AI inference on the AMD Kria K26 SoM. A Kubernetes-based controller node was designed to facilitate the tracking and monitoring of specific vehicles. These vehicles may either be flagged by law enforcement authorities due to legal concerns or identified by the system itself through detection mechanisms deployed in computing nodes. Strategically distributed across the city, these nodes continuously analyze traffic, identifying vehicles that match the search criteria. Using containerized microservices and Kubernetes orchestration, the infrastructure ensures that tracking operations remain uninterrupted even in high-traffic scenarios. © 2025 by the authors.

## W2A13 · `8QIR7RJ6`

- **Título:** Microservice Adaptability and Self-Organization of UAV-Assisted Wireless Networks in Failure Rural Scenarios
- **Año:** 2025
- **Autores:** A. García-López; D. Ramos-Ramos; S. García-Gil; J. Gómez-delaHiz; J.M. Murillo; J. Galán-Jiménez
- **DOI:** 10.1155/dsn/2399938

Internet access remains unavailable for approximately 2 billion people in remote areas, limiting their access to essential services such as healthcare and education. This paper presents a UAV-based wireless network architecture combined with a microservice model to ensure the dynamic deployment of IoT applications in rural environments. To address challenges arising from UAV failures and battery depletion, we propose an energy-aware, self-organizing mechanism integrated with a UAV controller for real-time network reconfiguration. Simulation results over realistic rural scenarios show that the proposed approach successfully satisfies over 90% of IoT application requests, maintains high service continuity despite UAV failures, and demonstrates strong scalability under increasing workloads. These findings highlight the effectiveness and resilience of our solution for reducing the digital divide in underserved regions. Copyright © 2025 Andrés García-López et al. International Journal of Distributed Sensor Networks published by John Wiley & Sons Ltd.

## W2A14 · `98M65KBB`

- **Título:** Identifying and Architecting Microservices for Edge Computing
- **Año:** 2025
- **Autores:** U. Vora
- **DOI:** 10.1109/ICSA-C65153.2025.00032

Microservices architecture (MSA) paradigm extends Service Oriented Architecture (SOA) to focus on specific aspects such as design of small lightweight services as independent cohesive components, development and service management using agile and DevOps methodologies and service delivery based on distributed data management and decentralized service governance and more. MSA thus has become a widely used architectural style for designing modern applications due to advantages like granular scalability and maintainability, especially in today's world of 'system of systems'. Edge computing facilitates segregation of computing responsibilities between edge devices and cloud infrastructure to process and analyze data acquired by edge devices. The number of IoT devices is increasing at such a high rate that the need for Edge AI is expected to reach the value of investment to USD 72.6 billion by 2030. The edge analytics bring correlated research challenges from the areas of cyber and physical security, data privacy, maintenance support, access, latency, reliability, power consumption and remoteness into the scope and require innovation at architecture level as does the improvement in all systems' quality related attributes. In this tutorial we discuss how microservices paradigm can be used effectively for edge computing-based systems resulting in a sustainable architecture with lower dependency on the data-center / cloud architecture. © 2025 IEEE.

## W2A15 · `9CR54DF7`

- **Título:** SmartNICs at edge for transient compute elasticity
- **Año:** 2022
- **Autores:** D.Z. Tootaghaj; A. Mercian; V. Adarsh; M. Sharifian; P. Sharma
- **DOI:** 10.1145/3565010.3569065

This paper proposes a new architecture that strategically harvests the untapped compute capacity of the SmartNICs to offload transient microservices workload spikes, thereby reducing the SLA violations while providing better performance/energy consumption. This is particularly important for ML workloads at Edge deployments with stringent SLA requirements. Usage of the untapped compute capacity is more favorable than deploying extra servers, as SmartNICs are economically and operationally more desirable. We propose Spike-Offload, a low-cost and scalable platform that leverages machine learning to predict the spikes and orchestrates seamless offloading of generic microservices workloads to the SmartNICs, eliminating the need for pre-deploying expensive host servers and their under-utilization. Our SpikeOffload evaluation shows that SLA violations can be reduced by up to 20% for specific workloads. Furthermore, we demonstrate that for specific workloads our approach can potentially reduce capital expenditure (CAPEX) by more than 40%. Also, performance per unit energy consumption can be improved by upto 2X.  © 2022 Association for Computing Machinery.

## W2A16 · `9E5UI9BK`

- **Título:** Resilient and Efficient Microservices: Stochastic Modeling and Quantification of Energy Consumption and Recovery Times
- **Año:** 2024
- **Autores:** I. Fé; L.G. Silva; A. Soares; F.A. Silva; A. Mei; P.A.L. Rego; E. Choi; T.A. Nguyen; J.W. Lee; D. Min
- **DOI:** 10.1109/GLOBECOM52923.2024.10901098

As the adoption of microservices architectures in cloud deployments grows, so does the challenge of ensuring rapid recovery and minimal energy consumption in the face of disasters. This paper introduces a Generalized Stochastic Petri Net (GSPN) model specifically designed to quantify recovery times and electrical consumption in such environments. The model supports the development of resilient and eco-conscious systems by allowing precise manipulation and planning based on various configuration scenarios. We identify critical architectural elements and define intervals that yield significant improvements. Our findings not only enhance the understanding of energy and recovery dynamics in microservices but also serve as a crucial tool for system designers aiming to optimize both performance and sustainability. The implications of this research facilitate a strategic approach to disaster recovery planning, contributing to the broader field of cloud computing resilience. © 2024 IEEE.

## W2A17 · `9H6NNB76`

- **Título:** Modular middleware for IoT: scalability, interoperability and energy efficiency in smart campus
- **Año:** 2025
- **Autores:** R. Gutierrez; W. Villegas-Ch; J. Govea
- **DOI:** 10.3389/frcmn.2025.1672617

The rapid expansion of IoT devices has led to increasingly complex networks, such as Smart Campuses, where ensuring interoperability, scalability, and energy efficiency becomes crucial. Existing middleware solutions, such as Z-Wave and LoRaWAN, have proven effective in specific applications but fail to address the diverse demands of dense and heterogeneous Internet of Things (IoT) environments. The limited scalability of Z-Wave (232 devices) and the high latency of LoRaWAN (150 ms) highlight the need for a more comprehensive solution. This study presents a middleware designed to overcome these limitations through a modular, microservices-based architecture. The system enables dynamic protocol translation and adaptive resource management, demonstrating robust performance with 120 devices deployed and validated in a Smart Campus scenario. Additionally, simulations using NS-3 extended the evaluation to 500 virtual devices, supporting scalability analysis under varying traffic and heterogeneity conditions. The middleware incorporates optimization strategies, such as data compression and adaptive task prioritization, to improve energy efficiency and operational performance. Experimental validation in a controlled environment demonstrated a 26.7% reduction in power consumption for optimized nodes, achieving an average of 60 W compared to 80 W for non-optimized nodes. Response times averaged 130 ms on optimized nodes, outperforming LoRaWAN while achieving a 94% interoperability success rate. Deployment in a real Smart Campus confirmed the robustness of the middleware, maintaining consistent performance under dynamic conditions and in the presence of external interference. Copyright © 2025 Gutierrez, Villegas-Ch and Govea.

## W2A18 · `9NQPJE64`

- **Título:** An Empirical Study of Industry Awareness and Adoption of Green Practices in Modern Software Architectures
- **Año:** 2025
- **Autores:** S. Lal; L. Narasannagari; S. Andalam; S. Shastri
- **DOI:** 10.1109/SOSE67019.2025.00016

This empirical study investigates industry awareness about the adoption of green practices across five modern software architectures: Microservices, Event-Driven, Serverless, Machine Learning, and Generative AI. Using an approach that combined surveys (109 responses) and interviews (19 professionals) from the industry, we gathered data to understand awareness of green practices throughout the design, development and maintenance of software architectures. Our findings reveal that while software professionals understand green software concepts, practical implementation lags due to higher priority given to performance, cost, accuracy, and reliability. Each architecture has specific energy challenges: Microservices struggles with resource allocation and excessive communication; Serverless faces over-invocation and cold-start issues; Event-Driven systems struggle with excessive triggering; Machine Learning systems have challenges with inadequate maintenance of model health and lack of awareness in compute requirements between training and inference phases; and Generative AI consumes high energy due to model size and algorithmic complexity. We identify both architecture-specific and common operational strategies for reducing energy consumption, establishing a foundation for future work in sustainable development in resource-intensive architectures.  © 2025 IEEE.

## W2A19 · `9NY7MTY4`

- **Título:** Smart City Digital Twin Platform Architecture for Mobility and Transport Decision Support Systems
- **Año:** 2024
- **Autores:** P. Bellini; E. Collini; M. Fanfani; L.A.I. Palesi; P. Nesi; Ding W.; Lu C.-T.; Wang F.; Di L.; Wu K.; Huan J.; Nambiar R.; Li J.; Ilievski F.; Baeza-Yates R.; Hu X.
- **DOI:** 10.1109/BigData62323.2024.10825075

Addressing mobility and transport problems is nowadays of paramount importance for any city due to the increasing urbanization. Traffic congestion, pollutant emissions, energy consumption are some of the problems related to urban mobility. Therefore, there is the need of tools able to support decision-makers in studying, evaluating, and planning sustainable urban evolutions. A few open-source and proprietary solutions are available requiring on-premises installations, large effort, and providing limited capabilities to actually handle real-time data (from data spaces, and standards). Moreover, they are limited in terms of analytic integration and do not offer automatic generation of suggestions. In practice they do not manage the explosion of complexity regarding computational and storage/models aspects. For these reasons, this paper presents a comprehensive architecture for a Smart City Digital Twin platform, specifically designed to support mobility and transportation decision-making through advanced what-if analysis and optimization. The platform, integrated within the Snap4City system, enables real-time data processing and complex analytics to create virtual urban environments for evaluating potential infrastructure changes. Through microservice architecture, the platform supports massive data ingestion, scenario creation, and predictive modelling, facilitating both short-term and long-term planning. The solution leverages artificial intelligence (AI), machine learning (ML), and reinforcement learning (RL) to optimize city operations and suggest actionable insights, aiding city planners in strategic and tactical decisions. This architecture has been validated through implementations in Italian cities, demonstrating scalability and flexibility to accommodate diverse urban needs and improve traffic flow, energy efficiency, and environmental impact. This work has been performed in the context of OPTIFaaS Flagship of CN MOST, the National Centre for Sustainable Mobility in Italy, and for CN HPC Big Data and Quantum Computing, ICSC. © 2024 IEEE.

## W2A20 · `9TQAQMH2`

- **Título:** Dyme: Dynamic Microservice Scheduling in Edge Computing Enabled IoT
- **Año:** 2020
- **Autores:** A. Samanta; J. Tang
- **DOI:** 10.1109/JIOT.2020.2981958

In recent years, the rapid development of mobile edge computing (MEC) provides an efficient execution platform at the edge for Internet-of-Things (IoT) applications. Nevertheless, the MEC also provides optimal resources to different microservices, however, underlying network conditions and infrastructures inherently affect the execution process in MEC. Therefore, in the presence of varying network conditions, it is necessary to optimally execute the available task of end users while maximizing the energy efficiency in edge platform and we also need to provide fair Quality-of-Service (QoS). On the other hand, it is necessary to schedule the microservices dynamically to minimize the total network delay and network price. Thus, in this article, unlike most of the existing works, we propose a dynamic microservice scheduling scheme for MEC. We design the microservice scheduling framework mathematically and also discuss the computational complexity of the scheduling algorithm. Extensive simulation results show that the microservice scheduling framework significantly improves the performance metrics in terms of total network delay, average price, satisfaction level, energy consumption rate (ECR), failure rate, and network throughput over other existing baselines. © 2014 IEEE.

## W2A21 · `A2V25FLE`

- **Título:** Cloud and High-Performance Computing for Smart Manufacturing
- **Año:** 2026
- **Autores:** V. Barkalov; D. Ena; I. Matytsina
- **DOI:** 10.1109/SmartIndustryCon68821.2026.11493077

As industrial enterprises transition to smart manufacturing, the role of cloud and high-performance computing is increasing as a foundation for processing and analyzing operational data in real time. In this paradigm, warehouse logistics is viewed as a distributed computing subsystem that generates significant flows of heterogeneous data and places increased demands on the scalability and resilience of information solutions. This article examines a cloud-based intelligent warehouse management system, implemented using a microservice architecture and designed for the analytical processing of warehouse data under variable computing loads. An approach to organizing a distributed computing circuit is described, in which accounting data is supplemented with the results of statistical and predictive calculations without disrupting the continuity of operational processes. Particular attention is paid to mechanisms for horizontal scaling of analytical services, the distribution of computing tasks, and ensuring system resilience as data volumes grow. It is shown that the use of cloud infrastructure allows for the isolation of computationally intensive analytical modules from critical accounting services, ensuring stable system operation and the possibility of gradual expansion of functionality. The presented approach demonstrates the practical applicability of cloud computing for improving the efficiency of warehouse process management within a smart manufacturing environment. © 2026 IEEE.

## W2A22 · `A6UDCVFI`

- **Título:** BMDD: A novel approach for IoT platform (broker-less and microservice architecture, decentralized identity, and dynamic transmission messages)
- **Año:** 2022
- **Autores:** L.T.T. Nguyen; S.X. Ha; T.H. Le; H.H. Luong; K.H. Vo; K.H.T. Nguyen; A.T. Nguyen; T.A. Dao; H.V.K. Nguyen
- **DOI:** 10.7717/peerj-cs.950

Undeniably, Internet of Things (IoT) devices are gradually getting better over time; and IoT-based systems play a significant role in our lives. The pervasiveness of the new essential service models is expanding, and includes self-driving cars, smart homes, smart cities, as well as promoting the development of some traditional fields such as agriculture, healthcare, and transportation; the development of IoT devices has not shown any sign of cooling down. On the one hand, several studies are coming up with many scenarios for IoT platforms, but some critical issues related to performance, speed, power consumption, availability, security, and scalability are not yet fully resolved. On the other hand, IoT devices are manufactured and developed by different organizations and individuals; hence, there is no unified standard (uniformity of IoT devices), i.e., sending and receiving messages among them and between them and the upper layer (e.g., edge devices). To address these issues, this paper proposes an IoT Platform called BMDD (Broker-less and Microservice architecture, Decentralized identity, and Dynamic transmission messages) that has a combination of two architectural models, including broker-less and microservices, with cutting-edge technologies such as decentralized identity and dynamic message transmission. The main contributions of this article are five-fold, including: (i) proposing broker-less and microservice for the IoT platform which can reduce single failure point of brokering architecture, easy to scale out and improve failover; (ii) providing a decentralized authentication mechanism which is suitable for IoT devices attribute (i.e., mobility, distributed); (iii) applying the Role-Based Access Control (RBAC) model for the authorization process; (iv) exploiting the gRPC protocol combined with the Kafka message queue enhances transmission rates, transmission reliability, and reduces power consumption in comparison with MQTT protocol; and (v) developing a dynamic message transmission mechanism that helps users communicate with any device, regardless of the manufacturer, since it provides very high homogeneity. © Copyright 2022 Nguyen et al.

## W2A23 · `A9NN7PXW`

- **Título:** Architecting a SDS for Microservices-based Distributed Edge Computing Systems
- **Año:** 2024
- **Autores:** U. Vora; Quwaider M.; Benkhelifa E.
- **DOI:** 10.1109/SDS64317.2024.10883885

Software Defined Systems (SDS) abstract the actual hardware at different layers with software components, layers such as Networking, Storage, Security, Servers, Data Centers, Clouds etc. This abstraction facilitates construction, integration / composition and management of complex systems effectively and sustainably. Microservices architecture is increasingly being used for designing and deploying large-scale application systems in both cloud-based and enterprise infrastructures where relatively small, loosely coupled microservices communicate with each other using lightweight communication protocols and abstract complex software application(s). We propose a sustainable SDS architecture to manage microservices of a distributed edge computing system which reduces dependency on any data centre / cloud infrastructure. © 2024 IEEE.

## W2A24 · `AA4ELJ6P`

- **Título:** Digital Twins for Data Centre Cooling Optimisation and Waste Heat Recovery
- **Año:** 2026
- **Autores:** S. Giordani; R. Scoccia; M. Aprile; Jurelionis A.; Fokaides P.A.; Mazzarella L.; Hartmann T.
- **DOI:** 10.1007/978-3-032-09040-9_8

The paper explores the development of a Digital Twin (DT) for the management and optimisation of heat recovery in data centres, using HYCOOL-IT project demo site. The project features the development of a “Building Digital Twin Environment” as a “Platform as a Service”, integrating SIMBOT-based interactive simulators and Web API microservices to support processes from planning to performance evaluation. The article describes the integration of a waste heat recovery system within the data centre Z3 to heat the adjacent university building BL26. The DT architecture incorporates real-time data processing and a Software-in-the-Loop Model Predictive Control system to optimise control actions. Two DTs are under development: the data centre DT and the active heat recovery system DT. The former will optimise performance by continuously monitoring and controlling data centre conditions, cooling system settings, and power supply system. Simulations of the server room, chillers, and power systems will enable testing of management strategies for use cases like free cooling and emission subsystem operation optimisation. The latter will monitor the integration of a water-water heat pump (WW-HP) with the BL26 heating system, tracking electricity use, water temperatures, and flow rates. Control strategies will adjust setpoints, operation modes, and flow or temperature differences to improve system efficiency. Dynamic simulations could assess BL26 heating demand and WW-HP. Use cases include integrating WW-HP into the current plant, optimising mid-season operation, and implementing free cooling strategies to enhance energy efficiency. © The Author(s) 2026.

## W2A25 · `ADS6R3UM`

- **Título:** Application of Generative AI in Predictive Analysis of Urban Energy Distribution and Traffic Congestion in Smart Cities
- **Año:** 2025
- **Autores:** Y. Lin; Y. Yao; J. Zhu; C. He
- **DOI:** 10.1109/EESPE63401.2025.10987500

This research explores the application of Generative Artificial Intelligence (GenAI) in smart cities, focusing on predictive analysis of urban energy distribution and traffic congestion. The study proposes a comprehensive framework that integrates edge computing, microservices architecture, and AI agents, utilizing Generative Adversarial Networks (GANs) and Variational Autoencoders (VAEs) for data generation and analysis. Experimental results demonstrate significant improvements across key metrics, including a 22% reduction in traffic congestion, 1 2 % optimization in energy consumption, and 35 % improvement in public safety response time, while also achieving environmental benefits such as 1 8 % CO2 emissions reduction and 25 % increase in energy efficiency. The system implementation, based on a three-layer architecture (data layer, processing layer, and application layer) combined with the deployment of over 200 microservices, resulted in a 45% reduction in processing time and 9 9. 9 9 % system availability. Twelve months of field deployment data validates the framework's effectiveness in improving urban operations and promoting environmental sustainability, providing an innovative solution for data-driven decision-making in smart cities. © 2025 IEEE.

## W2A26 · `AHBMCXXX`

- **Título:** Analysis of Digital Carbon Footprint in PM2.5 and CO2Air Quality Computation on VPS and Cloud Computing Infrastructure
- **Año:** 2026
- **Autores:** R. Azhar; I. Chandra; U.A. Ahmad
- **DOI:** 10.1088/1742-6596/3188/1/012008

This paper presents a comparative analysis of digital carbon footprint in PM2.5 and Carbon Dioxide (CO2) air quality data processing between Virtual Private Server (VPS) and Cloud Computing infrastructure. Using the Sustainable Web Design Model (SWDM) validated through Website Carbon Calculator and Green Web Foundation API, we quantified operational and embodied emissions for both infrastructures. Our empirical study reveals that Cloud Computing infrastructure generates 0.30 gCO2 per user visit (E rating), while VPS in Indonesia produces 0.92 gCO2 per visit (F rating), representing a significant 67.4% reduction in carbon emissions. This difference primarily stems from three key factors: (1) server location and energy source, with Cloud Computing leveraging Content Delivery Networks operating in regions with lower carbon intensity (378.625 gCO2e/kWh vs. Indonesia's 651 gCO2e/kWh); (2) microservices architecture enabling more efficient resource utilization; and (3) Docker containerization optimization reducing image size from 4.3 GB to 49.45 MB (98.85% reduction), directly contributing to a 60% emissions reduction. The study also demonstrates that optimized Cloud Computing infrastructure reduces bandwidth consumption by 39.8% and improves page load time by 64.3% compared to VPS. These findings provide actionable insights for organizations, particularly in regions with fossil-fuel dominated electricity like Indonesia, to make informed decisions about computing infrastructure that balance technical performance with environmental sustainability. © Published under licence by IOP Publishing Ltd.

## W2A27 · `AJBUF7FZ`

- **Título:** Adaptable Teastore with Energy Consumption Awareness: A Case Study
- **Año:** 2025
- **Autores:** H. De Medeiros; D. Muñante; S. Chabridon; C.P. Batista; D. Conan; De Palma G.; Giallorenzo S.
- **DOI:** 10.4204/EPTCS.438.6

[Context and Motivation] Global energy consumption has been steadily increasing in recent years, with data centers emerging as major contributors. This growth is largely driven by the widespread migration of applications to the Cloud, alongside a rising number of users consuming digital content. Dynamic adaptation (or self-adaptive) approaches appear as a way to reduce, at runtime and under certain constraints, the energy consumption of software applications. [Question/Problem] Despite efforts to make energy-efficiency a primary goal in the dynamic adaptation of software applications, there is still a gap in understanding how to equip these self-adaptive software systems (SAS), which are dynamically adapted at runtime, with effective energy consumption monitoring tools that enable energy-awareness. Furthermore, the extent to which such an energy consumption monitoring tool impacts the overall energy consumption of the SAS ecosystem has not yet been thoroughly explored. [Methodology] To address this gap, we introduce the EnCoMSAS (Energy Consumption Monitoring for Self-Adaptive Systems) tool that allows to gather the energy consumed by distributed software applications deployed, for instance, in the Cloud. EnCoMSAS enables the evaluation of energy consumption of SAS variants at runtime. It allows to integrate energy-efficiency as a main goal in the analysis and execution of new adaptation plans for the SAS. In order to evaluate the effectiveness of EnCoMSAS and investigate its impact on the overall energy consumption of the SAS ecosystem, we conduct an empirical study by using the Adaptable TeaStore case study. Adaptable TeaStore is a self-adaptive extension of the TeaStore application, a microservice benchmarking application. For this study, we focus on the recommender service of Adaptable TeaStore. Regarding the experiments, we first equip Adaptable TeaStore with EnCoMSAS. Next, we execute Adaptable TeaStore by varying workload conditions that simulate users’ interactions. Finally, we use EnCoMSAS for gathering and assessing the energy consumption of the recommender algorithms of Adaptable TeaStore. To run these experiments, we use nodes of the Grid5000 testbed. [Results] The results show that EnCoMSAS is effective in collecting energy consumption of software applications for enabling dynamic adaptation at runtime. The observed correlation between CPU usage and energy consumption collected by EnCoMSAS provides evidence supporting the validity of the collected energy measurements. Moreover, we point out, through EnCoMSAS, that energy consumption is influenced not only by the algorithmic complexity but also by the characteristics of the deployment environment. Finally, the results show that the impact of EnCoMSAS on the overall energy consumption of the SAS ecosystem is comparatively modest with respect to the entire set of the TeaStore application’s microservices. © H. De Medeiros et al.

## W2A28 · `AN449ZNF`

- **Título:** The Implementation of a Cloud-Edge Computing Architecture Using OpenStack and Kubernetes for Air Quality Monitoring Application
- **Año:** 2021
- **Autores:** E. Kristiani; C.-T. Yang; C.-Y. Huang; Y.-T. Wang; P.-C. Ko
- **DOI:** 10.1007/s11036-020-01620-5

The combination of edge and cloud computing is going to make the Internet of Things (IoT) rapid, light, and more reliable. IoT and cloud-edge computing are distinct disciples that have evolved separately over time. However, they are increasingly becoming interdependent, and are what the future holds. A crucial aspect is how to design a compound of cloud and edge computing architectures, and implement IoT effectively. In this paper, we proposed a combination of Cloud and Edge Computing architecture and built a set of an intelligent air-quality monitoring system in Tunghai University as a case study. In this case, we implemented container-based virtualization which constructs Kubernetes Minion (Nodes) in the Docker container service independently for each service on the Edge side. Finally, to monitor the high-performance computing systems, clusters, and networks, we used Ganglia Monitoring System. Ganglia collects relevant information such as Central Processing Unit (CPU), memory, network and usage of Protocol Data Unit (PDU) to monitor the power consumption and makes a measurement and evaluation for Kubernetes Pods. © 2020, Springer Science+Business Media, LLC, part of Springer Nature.

## W2A29 · `AUX6DSTG`

- **Título:** Distributed Service Choreography Framework for Interoperability Among Prosumers and Electric Power System
- **Año:** 2023
- **Autores:** P. Kannisto; E. Gumrukcu; F. Ponci; A. Monti; S. Repo; D. Hastbacka
- **DOI:** 10.1109/ACCESS.2023.3339766

The electric power system is transforming from a strict hierarchy into a distributed scheme that consists of prosumers and other service providers. Some services require interactions more complex than request-response. To reach functional interoperability, such services necessitate an agreement about what actions happen, in which order, and in which conditions. Such agreements can be modeled as service choreographies, a concept familiar from microservice architectures (MSA). However, the management of choreographies is demanding, especially in inter-organizational (or actor-to-actor) schemes, if changes occur frequently or the number of participants and choreography instances is high. This article proposes Discografia, a framework to support the distributed execution of service choreographies modeled with the standard Business Process Model and Notation 2.0 (BPMN2). Beyond distributed execution, certain operations must be centralized, specifically for security as well as lifecycle and execution support. The framework is proven with a software prototype to demonstrate applicability. The prototype coordinates the charging of electric vehicles (EV) among competing aggregators operating in urban charging hubs (UCH). Additionally, the concept is evaluated with theoretical calculations that suggest reduced manual effort in communicating choreography specifications. Thus, this paper argues that Discografia concept for distributed service choreographing facilitates inter-organizational interoperability, an essential factor in future power system.  © 2013 IEEE.

## W2A30 · `AXWA9GHB`

- **Título:** A Sustainable Future in Digital Health: Leveraging Environmentally Friendly Architectural Tactics for Sustainable Data Processing
- **Año:** 2025
- **Autores:** T. Haddad; P. Kumarapeli; S. de Lusignan; S. Barman; S. Khaddaj; Andrikopoulou E.; Gallos P.; Arvanitis T.N.; Austin R.; Benis A.; Cornet R.; Chatzistergos P.; Dejaco A.; Dusseljee-Peute L.; Mohasseb A.; Natsiavas P.; Nakkas H.; Scott P.
- **DOI:** 10.3233/SHTI250441

The rapid growth of big data in healthcare necessitates optimising data processing to reduce its environmental impact. This paper proposes a pilot architectural framework to evaluate the sustainability of a Big Healthcare Data (BHD) system using Microservices Architecture (MSA). The goal is to enhance MSA’s architectural tactics by incorporating environmentally friendly metrics into healthcare systems. This is achieved by adopting energy and carbon efficiency models, alongside exploring innovative architectural strategies. The framework, based on recent research, manipulates cloud-native system architecture by using a controller to adjust microservice deployment through real-time monitoring and modelling. This approach demonstrates how sustainability-driven metrics can be applied at different abstraction levels to estimate environmental impact from multiple perspectives. © 2025 The Authors.

## W2A31 · `B9IF5KY2`

- **Título:** ELTOS: Energy-Latency Trade-Off Optimization Strategy for Microservice Placement in Edge Environments
- **Año:** 2026
- **Autores:** I. Falco; A.K. Idrees; C. Colarusso; G. Frattini; R. Schuster; E. Zimeo
- **DOI:** 10.1109/FiCloud70576.2026.00020

The deployment of microservices in edge environments is increasingly critical to support latency-sensitive and data-intensive applications such as IoT analytics, real-time monitoring, and smart city services. Edge infrastructures are highly heterogeneous in terms of compute capacity, communication latency, and energy efficiency. Furthermore, the geographical distance between edge nodes may introduce non-negligible energy consumption for data transfers, which is often overlooked in traditional placement strategies. While prior works focus on minimizing response time, there is a need to adapt and extend such strategies for energy efficiency in edge computing. This paper proposes an Energy-Latency Trade-off Optimization Strategy (ELTOS) for microservice placement in edge environments. ELTOS formulates and solves a cost-based optimization for microservice placement on heterogeneous edge servers. The main goal of this optimization algorithm is to minimize the transmitted data size between microservices on different edge servers, saving energy while ensuring a suitable level of end-to-end latency for each request. Experimental evaluations using real edge computing infrastructure demonstrate the efficiency of the proposed ELTOS compared with previous work. A comparison result of energy consumption shows that ELTOS outperforms the previous method in 70% of all pairwise comparisons; therefore, ELTOS consumes less energy while maintaining QoS performance level. ELTOS enhances the median, 95th, and 99th percentile response times on average by 6.03%, 7.47%, and 3.30%, respectively. © 2026 IEEE.

## W2A32 · `BA5RFBFW`

- **Título:** PoMic: Dynamic Power Management of VM-Microservices in Overcommitted Cloud
- **Año:** 2023
- **Autores:** R. Noorabad; N.M. Charkari; S.D. Nogoorani
- **DOI:** 10.1007/s10723-023-09648-z

Changes in user requests and data processing volume induce changes in the processing pattern and demand for computing resources. One of the new models used in clouds is a microservices architecture. In the microservice model, each application consists of loosely coupled services. Global large-scale data centers are expanding due to the introduction of new technologies such as microservice in clouds. Electricity consumption is a crucial issue in data centers. However, electricity sources emit a significant amount of carbon dioxide into the environment. This paper proposes a novel method for managing the dynamic power consumption of microservices in cloud data centers. This approach assumes microservices located on virtual machines and follows a decision process to consolidate VM-microservices based on migration or resized virtual machines. The method aims to increase the productivity of computing resources and satisfy the Service Level Agreement (SLA) for the respective services. Moreover, the approach was evaluated on the PlanetLab dataset on the CloudSimPlus platform. The results showed that using the decision process reduced energy consumption by at least 10%. © 2023, The Author(s), under exclusive licence to Springer Nature B.V.

## W2A33 · `BCFD5ZG6`

- **Título:** Kube-Volttron: Rearchitecting the VOLTTRON Building Energy Management System for Cloud Native Deployment
- **Año:** 2023
- **Autores:** J. Kempf; Arai K.
- **DOI:** 10.1007/978-3-031-47457-6_6

Managing the energy consumption of the built environment is an important source of flexible load and decarbonization, enabling building managers and utilities to schedule consumption to avoid costly demand charges and peak times when carbon emissions from grid generated electricity are highest. A key technology component in building energy management is the building energy management system. Eclipse VOLTTRON is a legacy software platform which enables building energy management. It was developed for the US Department of Energy (DOE) at Pacific Northwest National Labs (PNNL) written in Python and based on a monolithic build-configure-and-run-in-place system architecture that predates cloud native architectural concepts. Yet the software architecture is componentized in a way that anticipates modular containerized applications, with software agents handling functions like data storage, web access, and communication with IoT devices over specific IoT protocols such as BACnet and Modbus. The agents communicate among themselves over a message bus. This paper describes a proof-of-concept prototype to rearchitect VOLTTRON into a collection of microservices suitable for deployment on the Kubernetes cloud native container orchestration platform. The agents are packaged in redistributable containers that perform specific functions and which can be configured when they are deployed. The deployment architecture consists of single Kubernetes cluster containing a central node, nominally in a cloud-based VM, where a microservice containing the database agent (called a “historian”) and the web site agent for the service run, and remote site nodes running on sites in buildings where a microservice containing IoT protocol-specific agents handles control and data collection to and from devices, and communication back to the central node. © 2023, The Author(s), under exclusive license to Springer Nature Switzerland AG.

## W2A34 · `BDEJJIN8`

- **Título:** Online Microservice Orchestration for IoT via Multiobjective Deep Reinforcement Learning
- **Año:** 2022
- **Autores:** Y. Yu; J. Liu; J. Fang
- **DOI:** 10.1109/JIOT.2022.3155598

By providing loosely coupled, lightweight, and independent services, the microservice architecture is promising for large-scale and complex service provision requirements in the Internet of Things (IoT). However, it requires more fine-grained resource management and orchestration for service provision. Most of the existing microservice orchestration solutions are based on those designed for the traditional cloud. They can only provide coarse-grained resource allocation using possibly conflicting weighted objectives. In this article, we present a fine-grained microservice orchestration approach to provide services online for dynamic requests of IoT applications. By using a fine-grained resource model of energy cost and service end-to-end response time of orchestrated microservices, we formulate the microservice orchestration problem as a multiobjective Markov decision process. We then propose a multiobjective optimization solution based on deep reinforcement learning (DRL) to simultaneously reduce energy consumption and response time. Through extensive experiments, our proposed algorithm presents significant performance results than the state of the art. To the best of our knowledge, this is the first work that addresses microservice orchestration using DRL for multiple conflicting objectives.  © 2014 IEEE.

## W2A35 · `BPSZQHJ9`

- **Título:** A survey on the scheduling mechanisms in serverless computing: a taxonomy, challenges, and trends
- **Año:** 2024
- **Autores:** M. Ghorbian; M. Ghobaei-Arani; L. Esmaeili
- **DOI:** 10.1007/s10586-023-04264-8

In recent years, serverless computing has received significant attention due to its innovative approach to cloud computing. In this novel approach, a new payment model is presented, and a microservice architecture is implemented to convert applications into functions. These characteristics make it an appropriate choice for topics related to the Internet of Things (IoT) devices at the network’s edge because they constantly suffer from a lack of resources, and the topic of optimal use of resources is significant for them. Scheduling algorithms are used in serverless computing to allocate resources, which is a mechanism for optimizing resource utilization. This process can be challenging due to a number of factors, including dynamic behavior, heterogeneous resources, workloads that vary in volume, and variations in number of requests. Therefore, these factors have caused the presentation of algorithms with different scheduling approaches in the literature. Despite many related serverless computing studies in the literature, to the best of the author’s knowledge, no systematic, comprehensive, and detailed survey has been published that focuses on scheduling algorithms in serverless computing. In this paper, we propose a survey on scheduling approaches in serverless computing across different computing environments, including cloud computing, edge computing, and fog computing, that are presented in a classical taxonomy. The proposed taxonomy is classified into six main approaches: Energy-aware, Data-aware, Deadline-aware, Package-aware, Resource-aware, and Hybrid. After that, open issues and inadequately investigated or new research challenges are discussed, and the survey is concluded. © The Author(s), under exclusive licence to Springer Science+Business Media, LLC, part of Springer Nature 2024.

## W2A36 · `BQVSGLUX`

- **Título:** Understanding the Energy Observability of Microservice Applications in edge-cloud environments
- **Año:** 2025
- **Autores:** M. Hussain; A. Muslim; S. Recker
- **DOI:** 10.1109/EdgeCom66327.2025.00020

Modern cloud-edge environments, particularly those utilizing Kubernetes for microservice deployment, present significant challenges for energy efficiency and observability. While the importance of minimizing carbon output is well-established, much of the existing research focuses on cluster-wide energy observability, often neglecting the crucial aspect of individual workload power consumption. This lack of fine-grained observability hinders opportunities for application-level refactoring and deployment optimization. This paper addresses this gap by experimentally evaluating Kepler, a state-of-the-art energy estimation tool designed for container-level energy measurement. We establish an observability testbed on datacenter-grade hardware, and conduct a rigorous empirical evaluation of Kepler’s performance. Our investigation, assesses Kepler’s node level power measurements and its ability to accurately attribute this to individual containers, using both controlled CPU loads and a real-world microservice application. Our findings reveal that Kepler does not consistently produce satisfactory power usage metrics for container power attribution and exhibits significant limitations in several of its node power measurement strategies. These findings highlight that the methodology for effective energy observability in multi-layered cloud-native infrastructures is still evolving, and that Kepler requires further refinement to be a reliable solution for energy-aware workload optimization. ©2025 IEEE.

## W2A37 · `C52LU8BI`

- **Título:** A holistic and interoperable approach towards the implementation of services for the digital transformation of smart cities: The case of Vitoria-Gasteiz (Spain)
- **Año:** 2021
- **Autores:** F. Larrinaga; A. Pérez; I. Aldalur; J.L. Hernández; J.L. Izkara; P.S. de Viteri
- **DOI:** 10.3390/s21238061

Cities in the 21st century play a major role in the sustainability and climate impact reduction challenges set by the European agenda. As the population of cities grows and their environmental impact becomes more evident, the European strategy aims to reduce greenhouse gas emissions—the main cause of climate change. Measures to reduce the impact of climate change include reducing energy consumption, improving mobility, harnessing resources and renewable energies, integrating nature-based solutions and efficiently managing infrastructure. The monitoring and control of all this activity is essential for its proper functioning. In this context, Information and Communication Technology (ICT) plays a key role in the digitisation, monitoring, and managing of these different verticals. Urban data platforms support cities on extracting Key Performance Indicators (KPI) in their efforts to make better decisions. Cities must be transformed by applying efficient urban planning measures and taking into account not only technological aspects, but also by applying a holistic vision in building solutions where citizens are at the centre. In addition, standardisation of platforms where applications are integrated as one is necessary. This requires interoperability between different verticals. This article presents the information platform developed for the city of Vitoria-Gasteiz in Spain. The platform is based on the UNE 178104 standard to provide a holistic architecture that integrates information from the different urban planning measures implemented in the city. The platform was constructed in the context of the SmartEnCity project following the urban transformation strategy established by the city. The article presents the value-added solutions implemented in the platform. These solutions have been developed by applying co-creation techniques in which stakeholders have been involved throughout the process. The platform proposes a step forward towards standardization, harmonises the integration of data from multiple vertical, provides interoperability between services, and simplifies scalability and replicability due to its microservice architecture. © 2021 by the authors. Licensee MDPI, Basel, Switzerland.

## W2A38 · `C7SRT5A5`

- **Título:** Edge In-Network Computing Meets Blockchain: A Multi-Domain Heterogeneous Resource Trust Management Architecture
- **Año:** 2021
- **Autores:** L. Ruan; S. Guo; X. Qiu; L. Meng; S. Wu; R. Buyya
- **DOI:** 10.1109/MNET.110.2100029

In-network computing indicates the convergence of computing and network, which can be further considered as computing-based networking and network-enabled computing, from which comes the edge in-network computing paradigm. In this newly proposed paradigm, the computing, caching, and communication resources are deployed on in-transit edge nodes, such as routers or switches; hence, services are provided with less delay and energy consumption by the deep aggregation of edge-side resources. However, open challenges still exist in dealing with heterogeneous resource sharing, scheduling, and ensuring credibility of service processing. Given this background, this article aims to address the edge-side heterogeneous resource trust management in multi-domain scenarios. A multi-domain heterogeneous resource trust management architecture is first constructed to achieve trusted resource sharing and transaction. Then, under the proposed architecture, a smart-contract-based resource sharing mechanism is formulated, including an incentive mechanism based on end-side node contribution. Furthermore, a differential-evolution-enabled containerized microservice orchestration algorithm is finally designed to minimize operation delay and load imbalance during the container deployment. The application of this platform in a highly elastic power grid scenario has been tested as an example.  © 1986-2012 IEEE.

## W2A39 · `CAFPND5D`

- **Título:** Enhancing Sustainability in Secure Mobile Cloud Data and Blockchain Integration with FaaS for Healthcare
- **Año:** 2025
- **Autores:** L. Shakkeera; T.M. Chen; M. Sathiyanarayanan
- **DOI:** 10.22266/ijies2025.0731.17

Integrating mobile cloud data in healthcare has transformed real-time health monitoring, telemedicine, and personalized care. However, this rapid adoption raises critical challenges, including data privacy, security, and sustainable cloud resource management. Centralized cloud computing models face issues like data breaches, high latency, and energy inefficiency, especially with the increasing use of mobile devices in healthcare. Addressing these concerns requires a shift towards decentralized, efficient, and privacy-preserving frameworks. This study proposes a Federated Learning and Blockchain Integration (FL-BC-I) framework with Function-as-a-Service (FaaS) to address these challenges. The framework supports decentralized training of healthcare models on mobile devices, reducing the transmission of sensitive data to centralized servers. BC ensures transparent, secure data management, while FaaS enhances resource allocation and energy efficiency through event-driven architecture. FL-BC-I is designed to handle intermittent network connectivity, ensuring low-latency data processing for real-time healthcare services. By leveraging microservices in FaaS, the framework promotes scalability and sustainability while protecting patient privacy through FL. The framework exceeds earlier models such as MES, IoT-H-GCT, and BCT with increases in privacy protection (98.61%), data security (97%), real-time data processing (95.28%), and energy efficiency (94%). © This article is licensed under a Creative Commons Attribution-ShareAlike 4.0 International License. License details: https://creativecommons.org/licenses/by-sa/4.0/

## W2A40 · `CAUG45P5`

- **Título:** GeoScale: Microservice Autoscaling With Cost Budget in Geo-Distributed Edge Clouds
- **Año:** 2024
- **Autores:** K. Cheng; S. Zhang; M. Liu; Y. Gu; L. Wei; H. Cheng; K. Liu; Y. Song; X. Shi; A. Zhu; L. Tang
- **DOI:** 10.1109/TPDS.2024.3366533

Deploying microservice instances in geo-distributed edge clouds which are located at the network edge and in proximity to end-users can provide on-site processing, thereby improving the quality of service (QoS). To accommodate the time-varying request arrival rate of each edge cloud, the deployment scheme of microservice instances is dynamically adapted, which is called microservice autoscaling. However, existing studies on microservice autoscaling at the edge either only optimize the QoS without considering the cost of deploying microservice instances or simply focus on the cost per individual timeslot, and thus always severely violate the long-term budget constraint. To solve this problem, in this article, we propose GeoScale, a novel method that aims to optimize the average request response time under the long-term cost budget constraint. GeoScale first utilizes the Lyapunov optimization framework to decompose the long-term optimization problem into a series of per-timeslot sub-problems and then applies a signomial geometric programming (SGP)-based algorithm to obtain a near-optimal solution to each NP-hard sub-problem. Through extensive trace-driven experiments, we validate the superiority of GeoScale. The experimental results show that compared with existing strategies and designed baselines, GeoScale can improve QoS by reducing the average request response time up to 87.8% while significantly mitigating the violation of the long-term cost budget constraint. © 1990-2012 IEEE.
