# Ola 1 del cribado restante

Reglas confirmadas. Título y abstract solamente. No usar conocimiento externo ni PDF.

- Incluir solo si el objeto son microservicios y hay un aporte de métrica, táctica o herramienta sobre energía, carbono o un atributo verde.
- Scheduling energético de microservicios en clúster o edge genérico: incluir, clase operacional.
- Si la infraestructura de dominio domina (satélite, UAV, red eléctrica, hogar, almacén, smart city, incendio): excluir CE3, aunque programe microservicios.
- Energía o low power solo como requisito, desafío o beneficio lateral: excluir no-CI4. No pasar a texto completo.
- CE6 solo si el abstract no nombra energía ni carbono.
- El abstract no establece microservicios como objeto: excluir no-CI3. No recodificar como CE3.
- CE5 solo si el aporte es seguridad y se mide su costo energético. Watts de una máquina industrial son CE3.
- Frontera solo si dos códigos siguen siendo honestamente posibles después de aplicar estas reglas.
- Devolver una tabla markdown: id, key, decision, criterion, class, evidence, note. evidence es una frase copiada del abstract.


## Registros

## WA01 · `22IX884W`

- **Título:** A Novel Approach to Energy Management in Large Passenger and Cruise Ships: Integrating Simulation and Machine Learning Models
- **Año:** 2022
- **Autores:** E. Barri; C. Bouras; A. Gkamas; N. Karacapilidis; D. Karadimas; G. Kournetas; Y. Panaretou; Obaidat M.S.; Oren T.; Rango F.D.
- **DOI:** 10.1007/978-3-030-84811-8_10

It is generally confessed that the energy consumption in large passenger and cruise ships cannot be predicted and that is a complex and also difficult issue. Intending to resolve it, this chapter reports on an unique technique that improves an innovative agent-based simulation model, which considers varied specifications such as the size, kind as well as behavior of the different categories of passengers onboard, the energy consuming centers as well as devices of a ship, spatial data concerning the layout of a ship’s decks, and also alternate ship procedures. Based on the suggested approach, results acquired from multiple simulation runs are then used up by appropriate Machine Learning algorithms to extract purposeful patterns in between the structure of passengers as well as the corresponding energy needs in a ship. By doing this, our approach is able to predict different energy consumption situations as well as activate significant insights concerning the total power management in a ship. On the whole, the proposed approach may handle the hidden unpredictability by blending the process-centric character of a simulation model and the data-centric character of Machine Learning algorithms. The chapter also describes the general architecture of the suggested remedy, which is based upon the microservices strategy. © 2022, The Author(s), under exclusive license to Springer Nature Switzerland AG.

## WA02 · `2ANRJGBX`

- **Título:** Microservice Enhancement Measures Using Abstract Syntax Tree and Dependency Graph
- **Año:** 2025
- **Autores:** N. Sophatsathit
- **DOI:** 10.15866/irea.v13i2.24976

In the Internet world, some software that makes up the underlying microservices may lack the coding discipline and data binding. The fact that they are small and running on large available memory with high-speed supporting hardware, they can get by the ill-effects unnoticeably. At any rate, one shortfall that they cannot avoid is power consumption. Many small but clumsy codes are the culprit since they contain waste cycles that consume high power. Researchers recognize this malpractice and set out to study the microservices development, hoping to establish some well-disciplined coding guidelines with the help of Abstract Syntax Tree and Dependency Graph. These two methods are simple and straightforward to apply and can be applied using classical cohesion and coupling. Top-down and hierarchical input-process-output methods are deployed to test and compare the effectiveness of the proposed method. An experiment is conducted in order to compare the rigor and systematic practices that support the microservices over top-down and hierarchical input-process-output methods with better occupancy, distribution, and effort. It is envisioned that the rigor and disciplinary coding practice will be conducive toward microservices architecture enhancement for Internet software community. © 2025 Praise Worthy Prize S.r.l.-All rights reserved.

## WA03 · `2ELB7TYN`

- **Título:** PISCO: A smart simulator to deploy energy saving methods in microservices based networks
- **Año:** 2022
- **Autores:** H. Humberto Alvarez Valera; M. Dalmau; P. Roose; J. Larracoechea; C. Herzog
- **DOI:** 10.1109/IE54923.2022.9826775

Nowadays, many researchers work to identify microservices-based application deployments and scheduling solutions to save energy without decreasing functional QoS. In this work, we present PISCO: A simulator that allows facing this challenge in a simple and efficient way, enabling its users to focus uniquely on microservices deployment/scheduling algorithms and its hardware/software repercussions (load vs. energy consumption) without worrying about low-level network configurations or operating system issues. PISCO is able to deploy and schedule (move, duplicate, start/stop) microservices and their dependencies on various devices with software and hardware heterogeneity (CPU, bandwidth, RAM, Battery, etc.), taking into account various scheduling heuristics algorithms: centralized vs non-centralized. To do this, PISCO allows deploying custom network topologies based on client-server schemes or p2p distributions, where devices can (dis)appear, turn on/off obeying random circumstances or user strategies.Finally, the simulator performs relevant operations such as QoS definition, resource monitoring, calculation of energy saved and consumption tracking (at device and network level). We tested some ideas based on our previous work 'Kaligreen' to demonstrate the effectiveness of PISCO.  © 2022 IEEE.

## WA04 · `2MRU8ERV`

- **Título:** Sustainability-First Microservice Design: Extending GranMicro for Efficient Microservice Extraction
- **Año:** 2026
- **Autores:** O. Mustafa; J. Marx Gómez
- **DOI:** 10.1007/978-3-032-14099-9_59

The increasing environmental footprint of software systems has become critical as digital infrastructures expand globally. While microservices architecture offers sustainability benefits through improved resource allocation, suboptimal service boundaries can lead to excessive resource consumption. This paper extends the GranMicro approach—a methodology for extracting microservices from monolithic applications—to incorporate sustainability metrics and support applications lacking traditional logging mechanisms. We introduce a modified framework that integrates resource efficiency considerations into service boundary decisions while adapting to alternative data sources such as event logs, API metrics, and service communication patterns. The approach is validated through a case study of a middleware application level gateway system, demonstrating that sustainability-optimized microservice boundaries can reduce energy consumption by 21% overall, with up to 32% reduction during peak loads. The approach achieves comparable quality to manual domain-driven design while requiring significantly less effort, contributing to more environmentally sustainable information systems. © The Author(s), under exclusive license to Springer Nature Switzerland AG 2026.

## WA05 · `2P2KNEKT`

- **Título:** A Microservices-Based Solution with Hybrid Communication for Energy Management in Smart Grid Environments
- **Año:** 2026
- **Autores:** A.F.S. Veloso; J.V. Reis; R.A.L. Rabelo
- **DOI:** 10.3390/s26051714

The increasing variability of residential demand, combined with the expansion of distributed generation and electric vehicles, has introduced new challenges to the stability of Smart Grids (SGs). Centralized management models lack the flexibility required to operate under these conditions, reinforcing the need for scalable and data-driven architectures. This study proposes an energy management solution based on microservices, supported by hybrid communication in Low Power Wide Area Networks (LPWAN), integrating Long Range Wide Area Network (LoRaWAN) and LoRaMESH to enhance connectivity, local resilience, and reliability in data acquisition for Internet of Things (IoT) and Demand Response (DR) applications. A prototype composed of a Smart Meter (SM), a Data Aggregation Point (DAP), and a Concentrator (CON) was evaluated in a controlled environment, achieving Packet Delivery Rates above 97%, an average RSSI of −92 dBm, and a Signal-to-Noise Ratio close to 9 dB, validating the robustness of the hybrid communication. At a larger scale, data from 5567 households in the Low Carbon London (LCL) project were used to generate representative Load Profiles (LPs) through seven aggregation and clustering techniques, consistently identifying the 18:00–21:00 interval as the critical peak, with demand reaching up to 42% above the daily average. Fourteen load shifting algorithms were evaluated, and the Hybrid Adaptive Algorithm based on Intention and Resilience (HAAIR), proposed in this work, achieved the best overall performance with a 1.83% peak reduction, US$65.40 in cost savings, a reduction of 60 kg of CO2, a Comfort Loss Index of 0.04, resilience of 9.5, and reliability of 0.98. The results demonstrate that the integration of hybrid LPWAN communication, modular microservice-based architecture, and adaptive DR strategies driven by Artificial Intelligence (AI) represents a promising pathway toward scalable, resilient, and energy-efficient SGs. © 2026 by the authors.

## WA06 · `2PLYRDJJ`

- **Título:** Energy Metrics for Edge Microservice Request Placement Strategies
- **Año:** 2025
- **Autores:** K. Toczé; S. Nadjm-Tehrani
- **DOI:** 10.1145/3676151.3719380

Microservices are a way of splitting the logic of an application into small blocks that can be run on different computing units and used by other applications. It has been successful for cloud applications and is now increasingly used for edge applications. This new architecture brings many benefits but it makes deciding where a given service request should be executed (i.e. its placement) more complex as every small block needed for the request has to be placed. In this paper, we investigate energy-centric request placement for services that use the microservice architecture, and specifically whether using different energy metrics for optimization leads to different placement strategies. We consider the problem as an instance of a traveling purchaser problem and propose an integer linear programming formulation. This formulation aims at minimizing energy consumption while respecting latency requirements. We consider two different energy consumption metrics, namely overall or marginal energy, when applied as a measure to determine a placement. Our simulations show that using different energy metrics indeed results in different request placements. © 2025 Copyright held by the owner/author(s).

## WA07 · `2VLF64YC`

- **Título:** Cloud-Native Autonomous Control Plane using LLM for Self-Optimizing Microservices in Multi-Cloud Environments
- **Año:** 2026
- **Autores:** D.K. Chohan; G. Bisht; S. Saklani; N. Sharma; S. Aswal
- **DOI:** 10.1109/ICCNCT68477.2026.11590625

With the proliferation of cloud computing, effective resource utilization is increasingly being recognized as a key challenge in view of dynamic load conditions, stringent Service Level Agreement (SLA) constraints, and escalating power demands in cloud data centers. However, existing traditional forecasting models like ARIMA and LSTM usually have difficulty learning long-range workload dependencies, and reinforcement learning (RL) based methods might suffer from convergence instability and expensive computational cost. In response to these limitations, we propose a Transformer-based Cloud Transformer Resource Allocator (CTRA) for SLA-aware predictive compute resource management in this paper. The attention mechanism-based temporal modeling successfully predicts workload variations and can be used to make proactive virtual machine provisioning decisions. In contrast to the traditional approaches, the transformer-based designs are capable of utilization over short and long ranges of demand in addition to stable scaling when dynamic traffic occurs. The experimental results show that the proposed model only has 2.8% SLA violations, and improve resource utilization to 91.6%, reduce energy cost to 94.3kWh, increase throughput to 1108 request/second, which is substantially outperforms ARIMA, LSTM and DQN based baselines. The findings verify that the attention-guided predictive assignment indeed improves the reliability, operation efficiency, and sustainability of multi-tenant cloud systems. The proposed architecture gives a scalable and more intelligent approach for cloud infrastructure management that are capable of dealing with SLA in the cloud. © 2026 IEEE.

## WA08 · `2WW6GXS3`

- **Título:** Agile C-states: A Core C-state Architecture for Latency Critical Applications Optimizing both Transition and Cold-Start Latency
- **Año:** 2024
- **Autores:** G. Antoniou; D. Bartolini; H. Volos; M. Kleanthous; Z. Wang; K. Kalaitzidis; T. Rollet; Z. Li; O. Mutlu; Y. Sazeides; J. Haj Yahya
- **DOI:** 10.1145/3674734

Latency-critical applications running in modern datacenters exhibit irregular request arrival patterns and are implemented using multiple services with strict latency requirements (30-250μs). These characteristics render existing energy-saving idle CPU sleep states ineffective due to the performance overhead caused by the state's transition latency. Besides the state transition latency, another important contributor to the performance overhead of sleep states is the cold-start latency, or in other words, the time required to warm up the microarchitectural state (e.g., cache contents, branch predictor metadata) that is flushed or discarded when transitioning to a lower-power state. Both the transition latency and cold-start latency can be particularly detrimental to the performance of latency critical applications with short execution times. While prior work focuses on mitigating the effects of transition and cold-start latency by optimizing request scheduling, in this work we propose a redesign of the core C-state architecture for latency-critical applications. In particular, we introduce C6Awarm, a new Agile core C-state that drastically reduces the performance overhead caused by idle sleep state transition latency and cold-start latency while maintaining significant energy savings. C6Awarm achieves its goals by (1) implementing medium-grained power gating, (2) preserving the microarchitectural state of the core, and (3) keeping the clock generator and PLL active and locked. Our analysis for a set of microservices based on an Intel Skylake server shows that C6Awarm manages to reduce the energy consumption by up to 70% with limited performance degradation (at most 2%). © 2024 Copyright held by the owner/author(s).

## WA09 · `2Z22GPPT`

- **Título:** A Comparative Evaluation of Monolithic and Microservice Architectures for Load Profiling Services in Smart Grids
- **Año:** 2025
- **Autores:** A.F.S. Veloso; J.V.R. Júnior; M.M.D.N. Costa; R.A.L. Rabelo; P.R. Pinheiro
- **DOI:** 10.1007/978-3-031-78262-6_2

In recent years, the need for an efficient and scalable framework to handle the increasing demand for energy consumption data from residential consumers in the context of smart grids (SG) has been growing. In addition, this data is increasingly massive and in large volumes, making analysis slow and decision making by the power utility impractical. In addition, there is a need to transform all historical data into profiles that determine the energy consumption pattern of consumers independently, better known as load profiling (LP). Based on this, this paper proposes a comparative analysis between microservice architecture and monolithic architecture to provide LP services in SG. As a result, the microservice architecture presented significant advantages over the monolithic architecture, standing out for the modularity, independence, and scalability offered. The adoption of microservices was recommended by this work because it allows better maintainability, evolution, and flexibility in the implementation of LP services in SGs, meeting the growing demands of data and promoting greater agility in the development of these services, besides presenting a lower cost of deployment and maintenance. However, this work contributed to decision making in the scope of system architecture for the SG scenario. © The Author(s), under exclusive license to Springer Nature Switzerland AG 2025.

## WA10 · `3E8M7XQT`

- **Título:** Predictively controlling the computing continuum with distributed energy-aware orchestration
- **Año:** 2026
- **Autores:** P. Rodríguez; J. Mateos-Bravo; S. Laso; J.L. Herrera; J. Berrocal
- **DOI:** 10.1016/j.sysarc.2026.103752

Distributing microservices across the Computing Continuum reduces latency and preserves data locality but introduces management complexity on heterogeneous, resource-constrained edge nodes. Traditional reactive orchestration triggers only after saturation occurs. Under bursty or high-density workloads, this latency leads to service degradation, instability, and inefficient energy usage. To address this, the Adaptive Resource-Aware Predictive Orchestrator (ARAPO) couples per-service local forecasting with calibrated node-level aggregation. It employs a dual-threshold policy based on predicted and observed load to trigger migrations. It maps CPU forecasts to power for energy-aware placement without external instrumentation. ARAPO is evaluated in a realistic hospital reference scenario against a reactive-only baseline. Results demonstrate that the system anticipates saturation and prevents control plane congestion. It significantly improves stability in oscillating workloads. Overload time drops from 28.4% to 4.5%. Consequently, energy usage during overload falls to 14.9% of the reactive baseline. Node-level forecasting achieves R2 up to 0.86. The power model tracks consumption with a mean absolute error as low as 0.40W. This validates its suitability as a lightweight, energy-efficient controller. © 2026 The Authors

## WA11 · `3EUCJBYS`

- **Título:** Evolutionary Osmotic Migration for Real-Time Urban Traffic Control: Balancing Delays and Power in Multi-Tier Networks
- **Año:** 2026
- **Autores:** R. Kamboj; A. Goyal; R. Ranjan; B. Neha
- **DOI:** 10.1109/IC-ICNS68863.2026.11537454

Many smart city systems now depend on a lot of resource-limited devices to monitor, evaluate, and improve services of a city, like traffic control, etc. These devices require real-time data acquisition and control, but due to high latency, too many computations and network congestions, the devices run into problems. This study proposes a solution which uses an osmotic offloading method to reduce these problems by dynamically controlling the movement of microservices and their operations across different edge-fog-cloud layers. This study uses genetic algorithm which optimizes this distribution of tasks at cloud-fog-edge. It ensures that the devices which need computing power and require low latency are handled at the best layer accordingly. The solution reduces latency, balances the energy usage and eases network congestion by breaking large applications into smaller parts. It then distributes these smaller parts in an apt way across edge-fog-cloud layers. The simulations of the algorithm shows that the osmotic offloading based on genetic algorithm greatly improves average latency and energy efficiency. © 2026 IEEE.

## WA12 · `3FMG3JCU`

- **Título:** An Embedded Multi-Sensor IoT Platform for Agricultural Monitoring Using Meshtastic-Based LoRa Communication and Cloud Microservices
- **Año:** 2026
- **Autores:** C. Negulescu; T. Borangiu; S. Răileanu; V.-V. Anghel
- **DOI:** 10.3390/s26185839

The paper presents a low-cost agricultural monitoring platform based on embedded IoT sensing, LoRa mesh communication, and an Edge–Fog–Cloud architecture designed for real-time environmental monitoring in smart agriculture applications. The proposed system integrates distributed sensor nodes built around the Heltec Mesh Node T114 platform, combining an nRF52840 microcontroller with an SX1262 LoRa transceiver to support low-power, long-range communication in agricultural environments. Environmental data acquisition is performed using integrated BME280 temperature, humidity, and pressure sensors, capacitive soil moisture sensors, and TEMT6000 light sensors. A custom firmware architecture extending the Meshtastic framework was developed to support sensor integration, telemetry generation, packet forwarding, and energy-aware scheduling within the LoRa mesh network. The platform combines embedded telemetry modules, intermediate routing mechanisms, and cloud-based microservices responsible for data aggregation and processing. Experimental results showed stable radio-link conditions in the tested node-to-router configuration, with RSSI values around −55 dBm and SNR values of approximately 6–7 dB. Channel utilization varied between approximately 4% and 12%, while transmission airtime utilization remained below 5%. These results support the feasibility of the proposed sensing, communication, and data-processing architecture under the tested configuration. The architecture is designed to accommodate additional sensing and routing nodes, while multi-hop performance, long-term energy consumption, and network scalability remain to be evaluated in larger deployments. © 2026 by the authors.

## WA13 · `3G5X99IJ`

- **Título:** Cloud Native Architectures for Regulated Financial Platforms
- **Año:** 2026
- **Autores:** P. Joshi; H. Parnerkar; S. Malviya; A. Dixit; Senjyu T.; Mahmud M.; Joshi A.
- **DOI:** 10.1007/978-3-032-28293-4_37

An enormous pressure has been created on regulated financial institutions to upgrade their legacy platform along with maintaining strict compliance with banking and securities regulations, industry standard, data-protection laws such as PCI, Basel III, GDPR and DSS. Architectures of Cloud Native based on containers, microservices, DevSecOps, Kuberntes orchestration, policy-as-code provided increased time-for-market, elasticity, and better resilience, however they also brought about new risks around operational resilience, third-party cloud dependence and multi-jurisdictional data residency. This paper shows that cloud-native designs can meet regulatory expectations along with enabling continuous delivery envisioning that financial institutions have rigorous governance, risk management practices and observability. The paper is finished with and conclusion which consist of an open research direction on verifiable compliance, cross-border regulatory and energy efficient microservices. © The Author(s), under exclusive license to Springer Nature Switzerland AG 2026.

## WA14 · `3GH324NE`

- **Título:** Energy Efficiency Through Architectural Tactics for Self-Adaptive Cloud Systems
- **Año:** 2025
- **Autores:** H. Medeiros
- **DOI:** 10.1109/ICSE-Companion66252.2025.00058

[CONTEXT] Cloud computing provides many benefits, such as virtualization, high availability, low cost of maintenance, and elasticity. These characteristics provide a flexible resource management, transparent to users, giving the illusion of access to almost unlimited resources. [PROBLEM] The increase of the energy consumption of cloud environments turns light over the amount of hardware resources provisioned in virtual machines. Self-adaptive systems are designed as a way to avoid and correct, under certain constraints, the degradation of quality of service (QoS) of software during its execution, which may be due to changes in environmental conditions. Self-adaptation brings elasticity to cloud-based applications by providing various configurations, thus avoiding the degradation of their QoS. Recent works in the literature on self-adaptive cloud systems (SACS) mainly focus on the analysis of the CPU usage and resource allocation for running cloud applications, neglecting the analysis of their impact on energy consumption. [OBJECTIVE] This PhD proposes to investigate how to integrate energy efficiency and energy awareness, as QoS criteria, in a selfadaptive architecture for cloud applications. [METHODOLOGY] It implies to study what are the necessary elements of a self-adaptive architecture of cloud applications at design-time, and how these elements should be exploited at run-time to ensure energy efficiency without impacting the performance of cloud applications. © 2025 IEEE.

## WA15 · `3H8C7T6Z`

- **Título:** Application of Generative AI in Predictive Analysis of Urban Energy Distribution and Traffic Congestion in Smart Cities
- **Año:** 2025
- **Autores:** Y. Lin; Y. Yao; J. Zhu; C. He
- **DOI:** 10.1109/ICCSIE65832.2025.00113

This study explores the application of generative AI in smart cities to predict urban energy distribution and traffic congestion. It proposes a framework that integrates edge computing, microservices and AI agents to generate data using Generative Adversarial Networks (GAN) and Variational Autoencoders (VAE). The results show a 22% reduction in traffic congestion, a 12% optimisation of energy use and a 35% acceleration of public safety response times, as well as environmental benefits such as an 18% reduction in CO2 emissions and a 25% improvement in energy efficiency. The system, based on a three-tier architecture and more than 200 microservices, reduced processing time by 45 per cent and achieved 99.99 per cent system availability. © 2025 IEEE.

## WA16 · `3J75RDXS`

- **Título:** A Comparative Analysis of Monolith vs Microservices Energy Consumption
- **Año:** 2026
- **Autores:** R. Capuano; E. O’Dea; H. Muccini; Andrikopoulos V.; Pautasso C.; Ali N.; Soldani J.; Xu X.
- **DOI:** 10.1007/978-3-032-02138-0_17

As energy demands rise and sustainability becomes critical, Information and Communication Technology’s energy footprint is increasingly monitored. In this context, software architecture may play a significant role in determining a system’s energy consumption. This study aims to evaluate and compare the energy consumption of monolithic and microservice-based software to understand their implications for sustainable software design. We applied a cohort study approach in a controlled experimental environment using two open-source Java applications—PetClinic and TicketMonster—each implemented in both monolithic and microservice versions. Three use cases, representing different workloads, were defined and executed 30 times each per version, resulting in 360 total runs. Server energy use was measured with Powerstat and analyzed using Welch’s t-test. Our findings show that microservices may consume less energy than their monolithic counterparts under medium and heavy loads. Specifically, PetClinic and TicketMonster showed energy reductions of 4.99% and 5.05%, respectively. Across all use cases and applications, microservices demonstrated an average energy saving of 5.02% compared to monoliths. These results suggest that microservice architectures may offer improved energy efficiency in high-demand scenarios due to better resource utilization and modular execution. While the study is limited to controlled conditions and two case studies, it provides a foundation for further research on architectural decisions and sustainable software engineering practices. © The Author(s), under exclusive license to Springer Nature Switzerland AG 2026.

## WA17 · `3MFGNR2M`

- **Título:** Ensuring Quality of Service in beyond 5G Networks Through Evolving Architectures, Protocols, and Optimization Methods
- **Año:** 2025
- **Autores:** R. Sharma; S. Deswal; C. Singh; Gupta S.C.; Gandhi A.B.; Mehla S.; Lakhina U.
- **DOI:** 10.1109/ICCICA67008.2025.11337445

The proliferation of real-time mission-critical applications in Beyond 5G (B5G) networks has increased the demand for higher quality of service provisioning schemes. This review paper on recent QoS methods and systems evaluates the performance in terms of significant performance aspects, including latency, throughput, spectral efficiency, energy efficiency, packet loss, and edge latency. A new approach was conducted to select, classify, and discuss 20 high-impact articles of recent study, additionally rated according to both an empirical introduction and quantitative scoring evaluation. Orchestration methods with Mobile Edge Computing (MEC), microservices-based orchestration, and context-aware quality of service (QoS) models have been shown to perform better than others in various aspects of QoS, and in delay-sensitive and distributed domains. On the other hand, other techniques, such as satellite-5G integration and conventional Beamforming, failed to meet energy consumption and real-time flexibility expectations. This underlines the lack of a general and universal solution and the need to consider hybrid and cross-layer frameworks that combine programmability, dynamic resource management, and edge intelligence. The most important findings and the comparison of results are being combined to form the trading-offs in a table of performance, visualised using radar charts and a classification table. Future research directions and gaps are identified in the paper, and it is concluded that interoperable, scalable, and context-aware QoS architectures capable of supporting the various requirements of the new B5G services would be necessary. © 2025 IEEE.

## WA18 · `3NSUBZS7`

- **Título:** A Study on Emerging Artificial Intelligence for Sustainable Self-Healing Web Applications in the Cloud Era
- **Año:** 2026
- **Autores:** M.L. Dsouza; S.N. Kumaraswamy; S.L. Dsouza
- **DOI:** 10.1109/ICEI65890.2026.11448042

Cloud-native web applications are required to remain available even in the face of regular faults across distributed environments. However, in practice traditional monitoring pipelines and rule-based recovery mechanisms may times prove fragile, leading to longer outages and dissipated assists. To address this gap, this study presents a hybrid selfhealing framework that combines semantic fault diagnosis, an energy-aware reinforcement learning (RL) actuator and anomaly detection. The framework absorbs traces, metrics and logs, detects anomalies in real time, and maps them into higher-level 'failure intents' that leads an RL policy in choosing remediation actions such as restart, reroute, or scale-out. Unlike controllers that upgrade only for uptime, this proposed design clearly factors in energy cost when choosing the recovery strategies. Evaluation on a Kubernetes-based microservice benchmark with six injected fault types shows optimistic results: in more than 30 trials per scenario, the hybrid system cut median mean time to repair (MTTR) by as much as 70% while reducing per-incident energy consumption by 12-20% compared with rule-based baselines. While built on controlled experiments, the findings suggest that AI-driven self-healing can enhance both sustainability and reliability in cloud-native systems.  © 2026 IEEE.

## WA19 · `3U9G959H`

- **Título:** Development of a BIM-Based Cloud Platform for Green Building Lifecycle Information
- **Año:** 2026
- **Autores:** D. Luo; Q. Li
- **DOI:** 10.1145/3821835.3821885

Managing information for green buildings presents challenges such as data silos and inadequate collaboration throughout the entire lifecycle. This paper proposes the design of a Building Information Modelling (BIM)-based cloud platform for green building lifecycle information, incorporating a multidimensional data integration model and a microservices architecture. The paper innovatively proposes an automatic evaluation mechanism for green building indicators and a method for the associative analysis of multi-source, heterogeneous data. This achieves seamless data integration across the planning, design, construction, operation, and maintenance phases. The platform supports lightweight BIM model processing, visual analysis of green performance and collaborative management across multiple roles. It addresses industry-wide issues such as fragmented green building information and evaluation discrepancies, offering a novel approach to the digitalisation of green building management throughout the entire process. © 2026 Copyright held by the owner/author(s).

## WA20 · `3VVXYP3X`

- **Título:** FedSDM: Federated learning based smart decision making module for ECG data in IoT integrated Edge–Fog–Cloud computing environments
- **Año:** 2023
- **Autores:** S.M. Rajagopal; M. Supriya; R. Buyya
- **DOI:** 10.1016/j.iot.2023.100784

Massive data collection in modern systems has paved the way for data-driven machine learning, a promising technique for creating reliable and robust statistical models. By combining the data into centralized storage to develop a reliable learning model, there are concerns with privacy, ownership, and strict rules. It is self-evident that the samples in the typical machine learning centralized server paradigm have vastly different probability distributions of data supplied by each user. As a result, the typical model needs to be personalized for critical medical applications, and the deployment needs an efficient mechanism that can adapt to varying user inputs. Due to the heterogeneous and dynamic nature of critical medical IoT applications in such Edge/Fog scenarios, the privacy of patients become a crucial problem. Federated Learning, the model trained on diversity helps in addressing these concerns when used. This paper proposes the integration of Federated Learning for distributed Edge–Fog–Cloud architecture in the IoT smart healthcare sector. This paper presents FedSDM, the Federated Learning-based Smart Decision Making framework for the ECG data in microservice-based IoT medical applications. This proposal makes use of the advantages of Edge/Fog computing for real-time critical applications. It deploys the Federated Learning model at the Edge, Fog, and Cloud layers for performance comparison. The parameters considered for performance evaluation are energy consumption, network usage, cost, execution time, and latency. The proposed method shows that Edge-based deployment outperforms Fog and Cloud in terms of energy consumption, network usage, cost, execution time, and latency (i.e.) 0.3%, 2%, 15%, 11%, and 3% when compared with Fog and 1.6%, 31%, 41%, 24 % and 85% against Cloud respectively. © 2023 The Author(s)

## WA21 · `3WXMA6ST`

- **Título:** Integrating Life-Cycle Carbon Accounting and Real-Time Monitoring: A Framework for Green Building Sustainability Evaluation
- **Año:** 2025
- **Autores:** X. Guo; F. Zheng; D. Li; Y. Du; Xu Z.; Al Rabaee S.S.; Loyola-González O.; Ab Rahman N.H.
- **DOI:** 10.1007/978-3-031-88294-4_54

The building sector accounts for a significant proportion of global carbon emissions, making it a critical area for achieving carbon neutrality and sustainable development. This study addresses the limitations of existing carbon accounting methodologies by developing a Comprehensive Life-cycle Carbon Accounting Model and a Green Building Evaluation Framework and Monitoring System. The proposed model integrates life-cycle assessment (LCA) principles with electricity big data to accurately quantify carbon emissions across all building life-cycle stages-material production, construction, operation, and decommissioning. By leveraging real-time energy consumption data, the model enhances precision and provides actionable insights for emission reduction strategies. The Green Building Evaluation Framework complements this model by incorporating sustainability metrics such as energy efficiency, material usage, and environmental impact. These metrics are operationalized through a modular monitoring system based on a microservice architecture, enabling real-time data collection, analysis, and visualization. This system facilitates green certification, policy formulation, and decision-making for developers, regulators, and policymakers. This research provides a robust foundation for advancing green building practices, aligning with global carbon neutrality goals, and supporting broader adoption of data-driven sustainability initiatives. © The Author(s), under exclusive license to Springer Nature Switzerland AG 2025.

## WA22 · `44ZIKGIP`

- **Título:** Reinforcement Learning Based Edge Microservice Migration Strategy under Resource Constraints
- **Año:** 2024
- **Autores:** M. Dong; D. Huo; H. Zhang; Y. Zhang; Y. Hao; L. Hu; M. Chen
- **DOI:** 10.1109/MoNeTec60984.2024.10768109

Service migration can solve the issue of frequent user switching caused by the restricted coverage of edge cloud, which is currently a major focus of research. Simultaneously, microservice architecture gains traction in businesses for its benefits in maintainability and scalability. Existing migration strategies mainly target monolithic services, overlooking the complexities of microservice migration scenarios. Considering the limited edge cloud resources and the flexible combination of microservices to be migrated individually in the microservice migration process, we construct a microservice migration system architecture to solve this problem with the goal of minimizing latency and energy consumption. We transform the microservice migration problem to a Markov decision process and propose an intelligent microservice migration algorithm under resource constraints based on reinforcement learning algorithm. Simulation results indicate that our algorithm reduces user request latency and system energy consumption, while enhancing QoS compared to current approaches.  © 2024 IEEE.

## WA23 · `4DFJU6SY`

- **Título:** Peeling Back the Carbon Curtain: Carbon Optimization Challenges in Cloud Computing
- **Año:** 2023
- **Autores:** J. Wang; U. Gupta; A. Sriraman
- **DOI:** 10.1145/3604930.3605718

The increasing carbon emissions from cloud computing requires new methods to reduce its environmental impact. We explore extending data center server lifetimes to reduce embodied carbon emissions (from hardware manufacturing), rather than operational (from running hardware). Our experiments are the first to analyze a data center application’s end-to-end performance on different server generations, to reveal that older hardware can preserve performance in certain conditions (e.g., low load). Our observations show the need for a carbon-aware data center scheduler that schedules on older hardware when suitable. However, quantifying such a scheduler’s carbon savings is challenging today due to the lack of practical carbon measurement metrics/tools. We identify gaps in current methods for measuring operational and embodied carbon and call upon the broader systems research community to take action and conduct research that can pave the way for future carbon footprint analysis in systems. © 2023 Copyright held by the owner/author(s).

## WA24 · `4F63DRVU`

- **Título:** Q-Sentinel: Towards Adversarial Robustness for Quantum-Classical xApps in Intelligent O-RAN
- **Año:** 2026
- **Autores:** Y.A. Ergu; P.-C. Lin; R.-H. Hwang; V.-L. Nguyen
- **DOI:** 10.1109/WCNC65185.2026.11555596

As Open radio access networks(O-RAN) shifts toward microservice-based disaggregation, learning-enabled xApps now shoulder near-real-time tasks such as interference classification that must react within tens of milliseconds. Hybrid quantum-classical models are a potential fit for that workload because expressive quantum feature maps can be paired with lightweight classical heads to deliver low-latency, energy-efficient inference as the hardware matures. Yet the same variational circuits remain vulnerable to RF adversaries: input perturbations collapses the quantum decision boundary, while parameter-space attacks silently corrupt circuit weights. We present Q-Sentinel, a quantum-fidelity aware robust stack that unifies (i) quantum state transformation guided by trusted manifolds, (ii) fidelity-based decision-boundary reinforcement, and (iii) sentinel snapshots that monitor cosine drift and trigger auto-repair of the variational (fusion-inclusive) parameters. We also build a quantum-aware adversarial training (QAT) baseline that applies QC-FGSM/PGD to both spectrogram inputs and quantum encodings. Evaluating with the public dataset SOI-vs-CWI, Q-Sentinel sustains 98.2% clean accuracy, raises worst-case QC-FGSM/QC-PGD accuracy to 84.7% / 73.6% at ϵ=0.1, and retains 70.8% accuracy under QCPoison while capping mean parameter drift at 1.8 × 10-2 less than half that of the undefended model. These results indicate that future quantum-assisted O-RAN deployments will require defenses that preserve quantum-state geometry on Hilbert manifolds and continuously repair compromised circuits, extending beyond input-only adversarial training. © 2026 IEEE.

## WA25 · `4ILWDXXW`

- **Título:** Green Computing Implementation for Indonesian Higher Education Adopting Serverless Microservices Architecture
- **Año:** 2024
- **Autores:** G.H. Prathama; P.E.G. Gunawan; A.W.O. Gama
- **DOI:** 10.1109/ICSCC62041.2024.10690844

Sustainability poses a significant challenge within the realm of global information technology, especially within the resource-intensive settings of higher education. The present research delves into the application of serverless microservices architecture in universities in Indonesia as a prospective solution for eco-friendly computing. Through the utilization of cutting-edge serverless technologies, a prototype representing the IT framework of an Indonesian institution of higher education was formulated and assessed. The outcomes of this investigation reveal that the adoption of serverless microservices not only improves operational effectiveness but also brings about a notable reduction in energy consumption and carbon footprints. These findings offer valuable perspectives for academic leaders and IT experts who aspire to shift towards more sustainable IT infrastructures.  © 2024 IEEE.

## WA26 · `4TWCH763`

- **Título:** Leveraging Microservices Architecture With .NET Core for Scalable Enterprise Applications in Sustainable Industrial Processes
- **Año:** 2025
- **Autores:** G. Karunanithi
- **DOI:** 10.4018/979-8-3373-2205-6.ch006

The transition toward sustainable industrial processes has become an imperative in the face of growing environmental concerns, regulatory pressures, and the pursuit of operational efficiency. This chapter explores the integration of Microservices Architecture with.NET Core to develop scalable, resilient, and adaptable enterprise applications that directly support sustainability goals. By decoupling complex systems into independently deployable services, organizations can optimize resource utilization, reduce energy consumption, and streamline operational workflows. The discussion covers key architectural principles, deployment strategies, and performance optimization techniques, with a focus on enabling continuous innovation while minimizing environmental impact. Real-world applications are examined in sectors such as manufacturing, energy, and supply chain, highlighting the potential ofmicroservices to drive digitaltransformation alignedwithsustainable development objectives. The chapter also addresses challenges such as inter-service communication, data consistency, and governance, offering best practices to overcome them. Ultimately, this work provides a comprehensive framework for leveraging .NET Core microservices to foster both business scalability and environmental responsibility. Copyright © 2026, IGI Global Scientific Publishing. Copying or distributing in print or electronic forms without written permission of IGI Global Scientific Publishing is prohibited. Use of this chapter to train generative artificial intelligence (AI) technologies is expressly prohibited. The publisher reserves all rights to license its use for generative AI training and machine learning model development.

## WA27 · `54NL5CW4`

- **Título:** Smart Adapter System Architecture for Seamless and Scalable Integration of Industry and Smart Home IoT
- **Año:** 2022
- **Autores:** S. Javed; C. Paniagua; S. Patil; J. Van Deventer; J. Delsing
- **DOI:** 10.1109/IECON49645.2022.9969084

Integrating smart manufacturing ecosystems with industrial-grade smart energy and building automation systems enables real-time adaptation to changes in demands and factory conditions, the supply chain, and the needs of customers and society. However, integrating, managing, and controlling data exchange usually incurs high overheads in such a collaborative industrial environment. Smart home IoT technologies are a cost-effective solution for smart energy and building automation systems; they are not fully interoperable with industrial IoT technologies. This paper presents a mechanism to solve this interoperability problem using the Eclipse Arrowhead framework. The proposed solution provides a microservice-oriented architecture to develop protocol-specific smart adapter systems for the Arrowhead framework. These smart adapter systems provide seamless and highly scalable integrations between smart home and industrial IoT technologies. Our solution enables smart manufacturing ecosystems to meet Industry 5.0's core values and reduce their carbon footprint to save the planet. We present the performance of our solution using an example from a real-world use case of a smart heating system scenario in a smart factory. © 2022 IEEE.

## WA28 · `56FINH5J`

- **Título:** Integration and Optimization Strategy of Blockchain-Enabled Edge Computing System for Internet of Vehicles
- **Año:** 2025
- **Autores:** Z. Zhan; X. Wang; Y. Liu; Z. Sun; C. Gu
- **DOI:** 10.13052/jcsm2245-1439.1426

The existing methods do not effectively meet the security and performance demands for Internet of Vehicles (IoV) applications. They also do not provide low-latency, secure edge-computing solutions for end-users in vehicular environments. The study presented in this paper proposes a blockchain-based edge computing framework that utilises Double Deep Q-Network (DDQN) for reinforcement learning and lightweight Practical Byzantine Fault Tolerance (PBFT) consensus for simultaneously optimising latency, energy consumption, and security. For efficient microservice orchestration and task off-loading, the containerised architecture utilises Kubernetes with Hyperledger Fabric. The experiments conducted in urban, suburban, and highway scenarios confirmed that the proposed framework outperformed baseline algorithms with end-to-end latency reduction of 30–45% while also lowering energy consumption by up to 55% under moderate-to-heavy loads. With less than 1.2 seconds per block on the blockchain consensus, the system also maintained task completion rates exceeding 95% during peak conditions. The framework demonstrates consistent performance across various vehicular densities and consumes zero-knowledge proofs with attribute-based encryption for data against cybersecurity threats. These results confirm that the integration of DDQN and blockchain technology effectively tackles primary obstacles IoV faces by providing secure edge computing for next generation vehicular networks. © 2025 River Publishers.

## WA29 · `5ATJ9ZL5`

- **Título:** Dynamic Data Processing and Microservices in Promoting Sustainable Practices in Content Delivery Network Infrastructure
- **Año:** 2025
- **Autores:** M. Kyryk; N. Pleskanka; M. Jo; M. Pleskanka; Luntovskyy A.; Klymash M.; Beshley M.; Melnyk I.; Gütter D.
- **DOI:** 10.1007/978-3-032-02272-1_28

The fundamental architectural requirements for modern software application development are examined. It has been determined that enabling efficient delivery of dynamic data via Content Delivery Networks (CDNs), along with the capability to offload processing to edge locations, is closely tied to the adoption of microservice-based application architectures. A method for adaptive microservice creation at the edge location of СDN network to ensure effective dynamic data processing is presented. The contribution considers two ways of using the proposed adaptive microservice creation method. The first option involves the use of a centralized data store, which is located on the origin server side. The second one involves distributed data storage between CDN network locations. Several scenarios of the proposed method were simulated. The simulation was carried out on the created prototype of the content delivery network. The simulation results showed that even with the doubled number of requests, the latency for the end user decreased. The historical data of microservice activation on Edge locations can be leveraged to identify patterns in system behavior and enable predictive analytics aimed at forecasting periods of increased load. In addition, such a sustainable approach contributes to a more efficient use of resources, reduces their impact on the distributed environment, and increases the resilience of the system. © The Author(s), under exclusive license to Springer Nature Switzerland AG 2025.

## WA30 · `5SVHHHTC`

- **Título:** Architecture Design and Application of IIoT Platform in Automobile Manufacturing Based on Microservices and Deep Learning Techniques
- **Año:** 2024
- **Autores:** Y. He; Y. Zhang; C. Wu; M. Yang; W. Xu; H. Wan; Z. Chen
- **DOI:** 10.1109/ACCESS.2024.3487832

An Internet of Things (IoT) platform is a software architecture that enables the connection, management, and analysis of IoT devices, sensors, and data. It provides a centralized system for IoT devices to interact with each other and with the cloud, facilitating the collection, processing, and analysis of data from these devices. However, in the automotive manufacturing industry, traditional Internet of Things (IoT) platforms are facing challenges such as bottleneck issues due to business volume growth and system challenges. To address these challenges, we propose a design methodology for an IoT platform based on microservices. The platform's modules are divided into front end, database, security, and operation maintenance architecture, all effectively designed. Through practical applications, the platform enables interconnections between different information systems, production status monitoring, efficiency management, performance evaluation, energy consumption analysis, quality detection, and equipment asset evaluation. Finally, a data-driven deep learning algorithm, named Long Short-Term Memory Neural Network (LSTM) is developed for the state recognition of the industrial robot based on the Intelligent data services platform, which validate the effectiveness of the constructed IoT platforms. This platform offers advantages in extendibility, reusability, and provides methods for upgrading, expanding functions, and maintaining industrial IoT platforms in the discrete manufacturing industry. ©2024 The Authors.

## WA31 · `66LCBKFT`

- **Título:** Microservice Application Scheduling in Multi-Tiered Fog-Computing-Enabled IoT
- **Año:** 2023
- **Autores:** M. Ashraf; M. Shiraz; A. Abbasi; O. Alqahtani; G. Badshah; A. Lasisi
- **DOI:** 10.3390/s23167142

Fog computing extends mobile cloud computing facilities at the network edge, yielding low-latency application execution. To supplement cloud services, computationally intensive applications can be distributed on resource-constrained mobile devices by leveraging underutilized nearby resources to meet the latency and bandwidth requirements of application execution. Building upon this premise, it is necessary to investigate idle or underutilized resources that are present at the edge of the network. The utilization of a microservice architecture in IoT application development, with its increased granularity in service breakdown, provides opportunities for improved scalability, maintainability, and extensibility. In this research, the proposed schedule tackles the latency requirements of applications by identifying suitable upward migration of microservices within a multi-tiered fog computing infrastructure. This approach enables optimal utilization of network edge resources. Experimental validation is performed using the iFogSim2 simulator and the results are compared with existing baselines. The results demonstrate that compared to the edgewards approach, our proposed technique significantly improves the latency requirements of application execution, network usage, and energy consumption by 66.92%, 69.83%, and 4.16%, respectively. © 2023 by the authors.

## WA32 · `6IH2RRGU`

- **Título:** Energy-efficient Microservice-based Software Architectures in Cloud Environments
- **Año:** 2025
- **Autores:** C.P. Batista; S. Chabridon; D. Conan
- **DOI:** 10.1109/ICSA-C65153.2025.00028

Cloud servers face growing energy demands, imposing operational costs and challenges for sustainability goals. The proliferation of microservice architectures presents opportunities for energy management, offering modularity and scalability. However, microservices may introduce energy inefficiencies due to excessive inter-service communication and mismanaged scaling. Existing solutions commonly focus on hardware-level optimization, overlooking application-level energy consumption. This research aims to integrate energy metrics into the lifecycle of microservice-based applications to enable energy-aware decision-making. Using the MAPE-K framework, we enhance Monitoring, Analysis, and Knowledge components with energy metrics. Contributions include runtime monitoring tooling, energy-aware distributed tracing, and reconfiguration strategies, with initial results validated using the TeaStore benchmark application deployed on Grid'5000 testbed. The research will deliver tools and strategies for improving energy efficiency in microservice-based applications, benefiting cloud providers, architects, and end-users striving for sustainable operations. © 2025 IEEE.

## WA33 · `6LQTWG5W`

- **Título:** OPTIHEMS: Optimization and orchestration solution for energy management in households
- **Año:** 2026
- **Autores:** G. Kormpakis; A. Lekidis; I. Papias; N. Dimitropoulos; K. Christakis; F. Serepas; V. Marinakis
- **DOI:** 10.1016/j.segan.2026.102537

The growing complexity of residential energy environments, driven by smart devices, flexible loads (e.g., electric vehicle chargers and heat pumps), and time-varying retail tariffs, creates a need for practical and scalable Home Energy Management Systems (HEMS). This article presents OPTIHEMS, a novel HEMS platform built on top of an extensible multi-service orchestration engine. The platform follows a layered edge-to-cloud architecture that integrates heterogeneous smart home devices through standardized communication protocols, a containerized microservices backend, and a multi-layer data model combining time-series, document, and object storage to provide a clear transition path beyond basic monitoring. By providing a standardized data interface, this modular framework allows diverse, resource-intensive workflows to be progressively developed and co-executed without backend redesign. To demonstrate this capability, the platform hosts an advanced validation suite in real, occupied households (110 dwellings), allowing the development of demand forecasting, comfort modeling, heat pump scheduling, and load disaggregation modules, without modifying the baseline infrastructure. These deployments also map operational considerations currently under active review, including dependencies on broadband network reliability and disaggregation sensitivities under sparse appliance activations. The results demonstrate that OPTIHEMS provides a practical and extensible foundation for residential energy management, supporting the gradual transition from monitoring and cost awareness to demand-responsive household operation. © 2026 The Author(s).

## WA34 · `6QUAV7DF`

- **Título:** Advances in Kubernetes Scheduling for Efficient Resource Utilization and Environmental Impact Mitigation: A Review
- **Año:** 2026
- **Autores:** M. Tartari; G. Daci; S. Prifti; E.K. Meçe; Frasheri N.; Ivanovic M.; Koloniari G.; Cico B.; Manolopoulos Y.
- **DOI:** 10.1007/978-3-032-24513-7_3

In recent years, application development has increasingly embraced microservice architectures, with containerization, serving as its foundation. Kubernetes has emerged as the de facto orchestrator of container lifecycle in cloud scale. In this paper, we review novel scheduling solutions proposed by the research community to address issues like resource fragmentation, interference and unexpected evictions, that impact resource utilization and solutions to mitigate environmental impact. We also review strategies to address scheduling complexities in realistic multi-cluster environments. This work will serve as a valuable reference for researchers exploring this emerging field. © The Author(s), under exclusive license to Springer Nature Switzerland AG 2026.

## WA35 · `72D7PPTR`

- **Título:** Architecture proposal for adding FOG processing capability to a smart building management system
- **Año:** 2026
- **Autores:** D.M. Casas; A.R. Presas; J.M.C. Yáñez; J.A.T. González
- **DOI:** 10.1007/s10586-026-06106-9

This article examines the current state of the intelligent building monitoring system created for the University of Santiago de Compostela (USC) in the framework of the OPERE european project and proposes a modification based on the Fog Computing paradigm. The study carried out in the present paper is developed in the context of the European regulations on energy efficiency of installations and reduction of greenhouse gases. The current system implements data processing in DADIS modules, developed by this research group, for the flexible acquisition and transmission of information. These modules provide information to the monitoring system that offers functionalities such as energy consumption dashboards, configurable operating schedules, and ad hoc data visualization, among others. However, the current system has some limitations, including the difficulty in scaling the processing of acquired information and database queries. A system upgrade is proposed that leverages fog processing capabilities through microservices-based development, with each microservice has a specific responsibility and is deployed as an intermediate layer between the sensors and the application. The clarity and maintainability advantages of the resulting architecture are analyzed, and it is proposed that this architecture could support big data infrastructures to address more complex problems than those described in this scenario. © The Author(s) 2026.

## WA36 · `73BZVFIY`

- **Título:** A Sustainable Approach to Processing Big Healthcare Data (BHD) Workloads
- **Año:** 2025
- **Autores:** T. Haddad; P. Kumarapeli; Andrikopoulou E.; Gallos P.; Arvanitis T.N.; Austin R.; Benis A.; Cornet R.; Chatzistergos P.; Dejaco A.; Dusseljee-Peute L.; Mohasseb A.; Natsiavas P.; Nakkas H.; Scott P.
- **DOI:** 10.3233/SHTI250463

The growing volume of Big Healthcare Data (BHD) workloads requires sustainable solutions to minimise environmental impact. This poster presents a pilot architectural framework that leverages Microservices Architecture (MSA) to enhance the sustainability of BHD workflows. The framework optimises cloud scaling strategies by integrating energy-efficient models with autoscaling tools, such as Kubernetes Event-driven Autoscaling (KEDA) and Horizontal Pod Autoscaling (HPA). © 2025 The Authors.

## WA37 · `76U74E5L`

- **Título:** Digital Computing Continuum Abstraction for Neuromorphic Systems
- **Año:** 2024
- **Autores:** F. Sandin; U. Bodin; A. Lindgren; O. Schelen
- **DOI:** 10.1109/ICONS62911.2024.00033

The rising complexity and data generation in cyber-physical systems and the Internet of Things require a shift towards an edge-to-cloud computing continuum ecosystem with enhanced artificial intelligence (AI) capabilities. Furthermore, resource limitations and the projected doubling of the electricity used by information and communication technologies until 2030 require innovative resource-efficient solutions. Neuromor-phic computing and intelligence are prominent examples that take inspiration from the function of brains, the most energy-efficient processors known. However, neuromorphic systems differ from conventional von Neumann computers and clock-driven sensor systems and likely require different continuum-enabling abstractions and concepts for large-scale and high-utility neuromorphic systems integration. This paper focuses on communication aspects and summarises recent developments in this area, including a problem analysis aiming to identify challenges and open issues for integrating neuromorphic systems in the digital continuum. Our main contribution is a description of event- and query-based communication models commonly used in microservice architectures, with mappings to defining characteristics of neuromorphic systems and the continuum. In this, we outline an abstraction where each neuromorphic system has a digital counterpart called a Gemi. A Gemi keeps an abstract digital model of its corresponding neuromorphic system, is programmable, and provides digital interfaces. Spike and temporal embedding representations in the neuromorphic systems are mapped to an efficient event-based publish-subscribe model in the digital domain.  © 2024 IEEE.

## WA38 · `782VF7BI`

- **Título:** Green Autoscaler for Performance Aware Microservices: A Machine Learning Approach
- **Año:** 2026
- **Autores:** T.-P. Tran; A. Roul; I.G. Hewage; M. Ibnath Joytu; R. Capuano; E. O'Dea; R. Omar; H. Rexha; S. Lafond; H. Muccini
- **DOI:** 10.1109/ICSA66085.2026.00032

Cloud-native microservice systems increasingly rely on autoscaling to maintain performance under fluctuating workloads, yet scaling decisions strongly influence energy consumption and carbon emissions, making sustainability a growing concern for modern cloud infrastructures. Traditional mechanisms such as the Kubernetes Horizontal Pod Autoscaler optimize only performance metrics and ignore the carbon intensity of electricity sources, leading to excessive provisioning and higher emissions. To address this limitation, this paper proposes a Carbon-Aware Autoscaling System based on Spatio-Temporal Graph Convolutional Networks that jointly model workload dynamics and inter-service dependencies while integrating real-time regional carbon intensity. The autoscaler dynamically moderates scaling levels using carbon-aware thresholds, enabling adaptive tradeoffs between performance and sustainability. We evaluated our approach on three benchmark microservice applications using a synchronized monitoring stack for performance, energy, and carbon metrics. Experimental results show that the proposed approach achieves an average carbon emission reduction of approximately 24% in high-intensity regions (300 gCO2/kWh) and 17% in low-intensity regions (100 gCO2/kWh) as compared to HPA while maintaining comparable performance in low-carbon conditions.  © 2026 IEEE.

## WA39 · `786VKL59`

- **Título:** Energy-Efficient QoS-Aware Application and Network Configuration for Next-Gen IoT
- **Año:** 2023
- **Autores:** J.L. Herrera; J. Galan-Jimenez; J. Berrocal; P. Bellavista; L. Foschini
- **DOI:** 10.1109/CAMAD59638.2023.10478393

The growth of the Internet of Things (IoT) paradigm has brought the attention from intensive domains, with the objective of automating their critical processes in what is known as the next-generation IoT. Nonetheless, nextgeneration IoT applications will be critical, and thus, will have very high Quality of Service (QoS) requirements, like very short response times. To achieve these short response times, the research community proposes using the Cloud Continuum, as well as Software-Defined Networking (SDN). Moreover, IoT applications are often based on microservices architectures due to their distributed nature, enabling them to fully obtain the benefits of the Cloud Continuum. Therefore, placing the next-generation IoT application's microservices and the SDN controllers in a manner that minimizes the response times is key. However, using the Cloud Continuum and SDN with the sole objective of minimizing response times will incur in a higher energy consumption and, by proxy, an even larger carbon footprint due to the implementation of next-generation IoT. In this paper, we present Q-NGINE, a framework that enables an energy-efficient microservice and SDN controller placement through the Cloud Continuum, trading off the energy consumption of the next-generation IoT application and its response time. An evaluation over an Internet of Medical Things use case shows that Q-NGINE can reduce the energy consumption up to 24.19% with an increase of only 1.5% in response times. © 2023 IEEE.

## WA40 · `7DVKDHW5`

- **Título:** Digital twin based on edge computing/fog computing/cloud computing toward smart home
- **Año:** 2026
- **Autores:** C. P.; K. P.
- **DOI:** 10.1016/B978-0-443-44084-7.00016-0

Smart home automation is being revolutionized by the incorporation of digital twin (DT) technology, which makes it possible for real-time monitoring, predictive modeling, and improved decision-making. This chapter examines the design and application of DTs in smart homes, with an emphasis on important layers including data collection, processing, connection, and storage. The study addresses the cloud-based infrastructures, edge computing, and Internet of Things (IoT)- enabled sensors contribute to intelligent automation and smooth data synchronization. Additionally the study highlights opportunistic sensing, semantic web technologies, and linked data principles as essential components for improving data interoperability and system responsiveness. To identify the best infrastructure for implementing DTs in smart home settings a comparison between cloud-based and fog-based solutions is performed. Cloud computing facilitates extensive data analysis and remote access, while fog computing ensures low-latency, localized processing for real-time automation. This study further presents a practical design and implementation of DTs for smart home approach by utilizing microservices and external Application Programming Interfaces for energy optimization, climate control, security monitoring, and appliance management. The proposed system employs a decentralized linked data structure and a hypermedia multiagent system to enhance scalability and adaptability. By leveraging artificial intelligence-driven predictive capabilities and advanced data integration methodologies, DTs offer an intelligent and adaptive framework for smart homes. The findings underscore the potential of such systems in optimizing energy consumption, improving security, and enhancing user experience through automated and data-driven decision-making. This chapter contributes to the ongoing development of smart home ecosystems, emphasizing the significance of interconnected digital environments in the era of IoT and artificial intelligence. © 2026 Elsevier Inc. All rights reserved.
