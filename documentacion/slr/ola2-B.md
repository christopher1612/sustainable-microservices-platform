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

## W2B01 · `MWAE6KKH`

- **Título:** Energy-Efficient Microservice Orchestration for Latency-Sensitive Applications in Edge Computing: A Reinforcement Learning Approach
- **Año:** 2026
- **Autores:** Y. Hu; X. Liao; J. Hu; H. Wen; H. Xu; K. Peng; M. Hu
- **DOI:** 10.1109/JIOT.2025.3627985

With the rapid development of the Internet of Things (IoT), emerging microservice architectures support scalable and flexible deployment to handle a significant increase in latency-sensitive requests in resource-limited edge. Due to complex data dependencies and instance sharing among microservices, service deployment and request routing are tightly coupled, which motivates a complex joint optimization problem. In this case, the difficulty of service orchestration is extremely enlarged when considering multi-instance modeling and fine-grained latency analysis for the strict quality of service (QoS). Furthermore, since the objectives of end-to-end response latency and energy consumption present an inherent conflicting relationship, carefully reconciling the tradeoffs between them through efficient microservice orchestration is necessary, but significantly challenging. However, most previous work failed to propose suitable approaches and models to address the above difficulties. Therefore, this article investigates the energy-efficient microservice orchestration for latency-sensitive applications in edge computing, aiming to minimize both latency and energy consumption. We first develop a multi-instance queuing network model that accurately captures data dependencies and enables detailed analysis of queuing, computing, and communication delays. Then, we propose the energy-efficient determination of microservice instance (EDMI) algorithm to derive the minimal required number of instances. Furthermore, we design a deep reinforcement learning (DRL)-based orchestration method, global-reward soft actor-critic (GRSAC), which integrates local reward signals into global feedback to mitigate sparse rewards. Finally, we provide a theoretical analysis of time complexity and convergence. Experimental results show that our proposed algorithm significantly outperforms existing approaches in reducing both response latency and energy consumption. © 2014 IEEE.

## W2B02 · `NBVND9N9`

- **Título:** Energy- and Resource-Aware Graph-Based Microservices Placement in the Cloud-Fog-Edge Continuum
- **Año:** 2024
- **Autores:** I. Taleb; J.-L. Guillaume; B. Duthil; Franco L.; de Mulatier C.; Paszynski M.; Krzhizhanovskaya V.V.; Dongarra J.J.; Sloot P.M.A.
- **DOI:** 10.1007/978-3-031-63749-0_17

The development of Cloud-Fog-Edge computing infrastructures in response to the rapid advance of IoT technologies requires applications to be positioned closer to users at the edge of the network. Characterised by a geographically distributed configuration with numerous heterogeneous nodes, these infrastructures face challenges such as node failures, mobility constraints, resource limitations and network congestion. To address these issues, the adoption of microservices-based application architectures has been encouraged. However, the interdependencies and function calls between services require careful optimisation, as each has unique resource requirements. In this paper, we propose a new model and heuristic for the placement of microservices in the Cloud-Fog-Edge continuum, based on community detection and a greedy algorithm to optimise energy use while taking into account the resource constraints and ensuring that response time is acceptable. This method aims to reduce energy consumption and network load, thereby improving the efficiency and sustainability of the infrastructure. Results have been compared with different scenarios and show that our approach can significantly reduce energy consumption and make efficient use of resources. © The Author(s), under exclusive license to Springer Nature Switzerland AG 2024.

## W2B03 · `NIGNT8EX`

- **Título:** Real-world implementation of a cloud-based MPC for HVAC control in educational buildings
- **Año:** 2024
- **Autores:** S. Taheri; A.J. Amiri; A. Razban
- **DOI:** 10.1016/j.enconman.2024.118270

In their quest to enhance energy efficiency and carbon footprint management, many enterprises are turning their attention towards optimizing their facilities through amplified data monitoring and innovative control methods. In this context, this research highlights a practical solution in a commercial building located in the United States. It explains the creation, implementation, and costs of a universally applicable model predictive control (MPC) framework for the building's heating, ventilation, and air conditioning (HVAC) system. The paper elaborates on both the hardware and software used to accumulate pertinent data and the formulation of the MPC system. This approach leverages cloud-based microservices and can be seamlessly integrated into current building management systems. In this regard, this paper presents three innovative strategies: Proportional–integral (PI)+Preheating, MPC, and occupancy-based control. These scenarios were designed to improve energy efficiency and thermal comfort significantly by reducing temperature fluctuations and adhering more closely to the setpoint temperature. The implementation of these strategies resulted in substantial energy savings, with reductions in energy consumption of 12.83%, 19.21%, and 14.98%, respectively. © 2024 Elsevier Ltd

## W2B04 · `NKCJAVUR`

- **Título:** SPaMeR: Securing Patient Medical Records in the Cloud - A Microservice and Brokerless Architecture Approach
- **Año:** 2023
- **Autores:** T.B. Nam; H.G. Khiem; M.N. Triet; K.V. Hong; T.D. Khoa; Q.T. Bao; N.T. Phuc; M.D. Hieu; V.C.P. Loc; T.L. Quy; N.T. Anh; Q.N. Hien; L.K. Bang; D.P.N. Trong; N.T.K. Ngan; H. Son; H.H. Luong; Zhang Y.; Zhang L.J.
- **DOI:** 10.1007/978-3-031-44836-2_3

The expansion of Internet of Things (IoT) technologies has revolutionized various sectors, one of the most critical being healthcare. The effective management of Patient Medical Records (PMRs) is an area where IoT plays a significant role, and its integration with Cloud Computing offers an enormous opportunity to enhance data accessibility, efficiency, and cost-effectiveness. However, the challenge of securing PMRs in the cloud remains a key concern. This paper introduces SPaMeR, an innovative IoT platform based on microservice and brokerless architecture, tailored to address this challenge and the specific requirements of healthcare environments. SPaMeR platform incorporates and extends the core functionalities of the IoT platform designed in our previous work - data collection, device and user management, and remote device control - while specifically addressing six critical issues for healthcare data: a) secure and reliable transmission of medical data, b) energy efficiency for healthcare devices, c) high-speed and accurate data collection from medical devices, d) robust security mechanisms to protect sensitive patient information, e) scalability to accommodate the ever-growing number of patients and medical devices, and f) compliance with healthcare data regulations and standards. To demonstrate the effectiveness and feasibility of SPaMeR, we provide a comprehensive evaluation with two distinct healthcare scenarios. Our results indicate significant improvements in the areas of data security, energy efficiency, and system scalability compared to traditional healthcare platforms. © 2023, The Author(s), under exclusive license to Springer Nature Switzerland AG.

## W2B05 · `NQMJW86M`

- **Título:** JuNo-OPS: A DevOps Framework for the Engineering of Digital Twins for Built Assets
- **Año:** 2024
- **Autores:** S. Aissat; J. Beaulieu; F. Bordeleau; J. Gascon-Samson; A. Motamedi; É. Poirier
- **DOI:** 10.1145/3652620.3688266

Digital Twins (DT) constitute complex software systems that need to be continuously modified/updated to meet evolving user requirements and priorities, and support continual improvement. Because they aim at monitoring and improving different system aspects, their development requires the collaboration of people from different domains of expertise, e.g. the development of a DT for built assets may involve the collaboration of experts in software engineering, thermal comfort, air quality, and energy consumption, etc. Consequently, DTs need to be engineered to enable the fast and secure integration and deployment of new code, the systematic and iterative evolution of their components, and the independent development of different system aspects by those experts. In this paper, we present JuNo-OPS, a DevOps framework for the engineering of DTs for built assets. The framework is being developed, tested and validated in the the context of a multi-function room at École de Technologie Supérieure (ETS). We focus on two main facets of the DT software: the microservices architecture; and the DevOps infrastructure used to support the development, continuous integration, continuous delivery and the automation thereof. We also discuss challenges and next steps related to the development and evolution of the framework. © 2024 Copyright held by the owner/author(s).

## W2B06 · `NS7ULEKG`

- **Título:** An Empirical Study of Energy Efficiency Monitoring for Container-Based Data Exchange Systems
- **Año:** 2026
- **Autores:** A. Koufakis; C. Poetoehena; T. Van Engers; A.M. Oprescu
- **DOI:** 10.1145/3786148.3788628

Optimizing energy efficiency in software systems has become an increasingly critical concern. The ICT sector contributes significantly to global greenhouse gas emissions, with cloud computing and microservice-based architectures playing a substantial role in this energy demand. Moreover, with the advent of various data exchange technologies, data-centric multi-domain applications are growing. We address this challenge by investigating energy efficiency optimizations for data exchange archetypes within policy-aware dynamically adaptive microservice-based middleware. We introduce an energy consumption monitoring pipeline applicable to microservice-based policy-aware middleware designed to support data exchanges, such as DYNAMOS (Dynamically Adaptive Microservice-based OS). The monitoring pipeline is integrated in the system's architecture and utilizes monitoring tools to retrieve energy consumption data and statistical tools to identify which stages of the execution contributed the most to energy consumption. Using this analysis, we design and implement two optimizations that demonstrate reductions in energy usage. Both optimisations are deployed in both centralized and decentralized setups.  © 2026 Copyright is held by the owner/author(s). Publication rights licensed to ACM.

## W2B07 · `NWDYEGS9`

- **Título:** Energy-Latency-Aware Microservice Orchestration in Edge Computing via Node Ranking Matrix and Proportional Routing
- **Año:** 2025
- **Autores:** L. Wang; Z. Wen; H. Ge; M. Hu; J. Xu; K. Peng; C. Cai; Z. Xiong
- **DOI:** 10.1109/JIOT.2025.3615211

The deployment of the microservice architecture in edge networks presents new opportunities for supporting latency-sensitive network services. However, most such services are both computation-intensive and energy-consuming, posing significant challenges for edge nodes with constrained computing resources and energy supply. Therefore, designing efficient microservice orchestration strategies to reduce service latency and network energy consumption is essential but highly challenging. Due to frequent communication among microservices, service deployment and request routing are tightly coupled, which lead to a complex joint optimization problem. This complexity further increases when considering large-scale microservices under multi-instance modeling and fine-grained analysis. Nevertheless, previous work has failed to address these challenges and largely overlooked the balance between latency and energy consumption. To overcome these issues, this paper proposes an energy-latency balanced microservice orchestration method to jointly minimize service latency and energy usage. First, we adopt multi-instance modeling to enable precise end-to-end latency analysis, and integrate an energy model to quantify overall network consumption. Then, we design the Node Ranking Matrix-based Microservice Orchestration Algorithm (NRMA), which dynamically selects high-ranking nodes based on centrality and energy metrics, thereby balancing latency and energy in the deployment stage. Moreover, we use the proportional routing strategy that distributes user request traffic according to the number of deployed instances, preventing node overload and reducing cross-node communication. Experimental results show that the proposed method is significantly better than the baseline algorithms in terms of latency and energy consumption, and achieves significant results. © 2014 IEEE.

## W2B08 · `NXUUPS4K`

- **Título:** Edge-supported Microservice-based Resource Discovery for Mist Computing
- **Año:** 2020
- **Autores:** A. Sattari; R. Ehsani; T. Leppanen; S. Pirttikangas; J. Riekki
- **DOI:** 10.1109/DASC-PICom-CBDCom-CyberSciTech49142.2020.00087

Mist computing extends the Internet of Things computing infrastructures to the IoT devices at the edges of the networks. The dynamic characteristics of the IoT environments and resource limitations of the devices introduce challenges to the orchestration of the mist platform resources. In this paper, we present a hybrid resource discovery solution for mist, based on the IETF CoRE Resource Directories deployed as containerized Microservices to the supporting edge devices. This way the directory instances can be deployed on-demand as part of the edge platform, where each instance serves a mist network connected to the hosting edge device. This enables low latency resource queries at one-hop distance for the mist applications. At the edge layer, the directories form a distributed discovery infrastructure, connecting resources in disparate mist networks with each other and cloud and edge applications. A real-world prototype of such discovery infrastructure is implemented, based on low resource edge devices hosting the directory instances and low-power embedded devices as the mist resource servers and clients. The prototype is evaluated with latency and power consumption measurements, where the results show that discovery latency is as low as half a millisecond with a low power consumption. © 2020 IEEE.

## W2B09 · `P4CSBMJ4`

- **Título:** Adaptive Task Scheduling in Digital Twin Empowered Cloud-Native Vehicular Networks
- **Año:** 2024
- **Autores:** X. Tan; M. Wang; T. Wang; Q. Zheng; J. Wu; J. Yang
- **DOI:** 10.1109/TVT.2024.3362841

Intelligent driving has advanced significantly in recent decades, paving the path for the transportation of the future. Digital twin (DT) technology, which can bridge the physical and virtual space gaps in real time, plays an important role in the collaboration of vehicles and roads for intelligent driving. In this paper, we design the Digital Twin empowered Cloud-native Vehicular Networks (DT-CVN) architecture as well as the workflow for task execution aiming at executing intelligent driving tasks efficiently and reliably. In DT-CVN, we propose a design and implementation scheme for digital twins, in which different modules of the same digital twin entity can be deployed in different network locations in a distributed manner by taking advantage of the distributed features of microservices based on cloud-native technology. Furthermore, we design the modules reuse and requests aggregation mechanisms of digital twins invocation for task scheduling in DT-CVN, which can improve its efficiency even further. Then we model the task scheduling in DT-CVN into a combinational optimization problem and propose a deep reinforcement learning (DRL) based adaptive task scheduling algorithm. Simulation results show that the proposed scheme can improve the efficiency of task scheduling while reducing energy consumption.  © 1967-2012 IEEE.

## W2B10 · `PADJYJWH`

- **Título:** On the Effectiveness of Microservices Tactics and Patterns to Reduce Energy Consumption: An Experimental Study on Trade-Offs
- **Año:** 2025
- **Autores:** X. Xiao; C. Gao; J. Bogner
- **DOI:** 10.1109/ICSA65012.2025.00025

Context: Microservice-based systems have established themselves in the software industry. However, sustainability-related legislation and the growing costs of energy-hungry software increase the importance of energy efficiency for these systems. While some proposals for architectural tactics and patterns exist, their effectiveness as well as potential trade-offs on other quality attributes (QAs) remain unclear.Goal: We therefore aim to study the effectiveness of microservices tactics and patterns to reduce energy consumption, as well as potential trade-offs with performance and maintainability.Method: Using the open-source Online Boutique system, we conducted a controlled experiment with three tactics (Distribute pods to different nodes, Distribute microservices to different containers, Use different proxies for different demands) and three patterns (Backends for Frontends, Request Bundle, Caching of Read Requests) and analyzed the impact of each technique compared to a baseline. We also tested with three levels of simulated request loads (low, medium, high).Results: Request load moderated the effectiveness of reducing energy consumption. All techniques (tactics and patterns) reduced the energy consumption for at least one load level, up to 5.6%. For performance, the techniques could negatively impact response time by increasing it by up to 25.9%, while some also decreased it by up to 72.5%. Two techniques increased the throughput, by 1.9% and 34.0%. For maintainability, three techniques had a negative, one a positive, and two no impact.Conclusion: Some techniques reduced energy consumption while also improving performance. However, these techniques usually involved a trade-off in maintainability, e.g., via more code duplication and module coupling. Overall, all techniques significantly reduced energy consumption at higher loads, but most of them sacrificed one of the other QAs. This highlights that the real challenge is not simply reducing energy consumption of microservices, but to achieve energy efficiency.  © 2025 IEEE.

## W2B11 · `PJRV55NW`

- **Título:** Building network slice for healthcare equipment over 5G services
- **Año:** 2025
- **Autores:** S. Muniyappan; S.K. Saravanan; S.K. Mani
- **DOI:** 10.1201/9781003535843-8

The integration of 5G technology into healthcare represents a transformative step toward enhancing the performance, connectivity, and management of critical medical devices. This chapter presents the design and implementation of an innovative 5G-based system specifically engineered to address the unique requirements of various healthcare devices data and its characteristics, with an emphasis on machine asset data management. The proposed system employs advanced network orchestration techniques, such as Network Slicing and dynamic resource allocation, to meet the diverse demands of medical equipment including MRI machines, CT scanners, and remote monitoring devices. Each healthcare device imposes distinct demands on latency, throughput, and bandwidth, driven by the need for reliable, real-time transmission of high-density data. For instance, MRI machines require ultra-low latency and high throughput for efficient imaging data transfer, whereas other devices may prioritize reliability and energy efficiency. The solution addresses these varying needs through the creation of customized network slices, ensuring that each device’s specific latency, bandwidth, and security requirements are met without compromising overall network performance. The system integrates AI-driven analytics, edge computing, and dynamic slice provisioning to adapt to the real-time needs of healthcare environments. By leveraging advanced machine learning algorithms such as reinforcement learning and genetic algorithms, the system optimizes resource allocation and slice management, ensuring resilience and efficiency even under fluctuating network conditions. The deployment of a private hybrid cloud network further ensures high-speed, reliable connectivity for healthcare devices data and its characteristics, and it is proven by simulating the device characteristics, surpassing the capabilities of traditional public network solutions. Key to the proposed Novel solution is the use of Kubernetes for optimal slice provisioning for intelligent adaptation. The scalable architecture, implemented with AWS cloud services, Docker containers, microservices, and monitoring tools like Prometheus and Grafana, supports a variety of network slice. This approach addresses critical challenges in functionality, latency, reliability, security, and capacity, offering a paradigm shift in 5G orchestration. © 2026 selection and editorial matter, K. Srinivasan, Jude Hemanth, and V. Rukkumani; individual chapters, the contributors.

## W2B12 · `PMAUGHF2`

- **Título:** Dynamic Microservice Applications Deployment in Clouds Based on Multi-Tasking Genetic Programming
- **Año:** 2026
- **Autores:** Z. Fang; H. Ma; G. Chen; S. Hartmann
- **DOI:** 10.1109/TCC.2026.3706413

Microservice architecture has gained popularity in application development due to it can develop, deploy and maintain lightweight microservices independently. Microservice application deployment in clouds has emerged as a challenging problem for cloud providers. This is because of the fine-grained resource requirements and the dynamic arrival of microservice applications in cloud data centers. Meanwhile, a cloud provider faces multiple different but related microservices application deployment tasks. For example, a cloud provider focuses on reducing the energy consumption in a cloud data center for deploying microservice applications that require huge computational resources, while focusing on reducing the communication overhead for those communication-intensive microservice applications. These different optimization objectives give rise to different microservices application deployment tasks. However, existing microservice deployment approaches solve each task separately. In this article, we propose a novel multi-tasking genetic programming approach, named MGPBS, to not only solve multiple microservice application deployment tasks simultaneously but also utilize useful knowledge of solving one task to improve the performance of solving others. Simulation experiments based on real-world traces are conducted to evaluate MGPBS. The results show that MGPBS outperforms several state-of-the-art microservice application deployment approaches. © 2013 IEEE.

## W2B13 · `PU97N888`

- **Título:** Distributed Edge Cloud Proposal Based on VNF/SDN Environment
- **Año:** 2024
- **Autores:** C.S.M. Babou; Y. Owada; M. Inoue; K. Takizawa; T. Kuri
- **DOI:** 10.1109/ACCESS.2024.3454357

The integration of lightweight virtualization and distributed management techniques effectively addresses various challenges in edge cloud environments, including optimizing service provision and reducing energy consumption. As the ICT sector transitions from traditional cloud computing to edge cloud to enhance proximity, it has adopted hypervisor-based virtualization. The emergence of beyond 5G systems, characterized by the need for autonomous orchestration, decentralized processing, ultra-low latency, and high throughput, necessitates a shift towards a distributed cloud system with autonomous functionalities. This infrastructure enables proactive control and management of network functions, allowing the delivery of services and microservices through a preconfigured setup at the edge. In regions prone to geographical instability, where network integrity can be compromised by natural disasters like earthquakes and tsunamis, establishing a robust, self-managing network is crucial. Such a network should be capable of independently providing services using local resources, functioning autonomously without external reliance, and effectively managing itself. This paper introduces NerveNet-VNF, a concept focusing on container-based virtualization of network functions. This system is coupled with SDN technology and integrated with a Dynamic Load Balancing (D-LB) system within a distributed cloud architecture. This integrated solution enables the hosting, management, and provisioning of local microservice requirements. Additionally, it introduces a new concept for splitting network functionality based on containers compared to the traditional abstract splitting system. Evaluation of this system demonstrates improvements in latency and throughput. Notably, there is a 20% reduction in NerveNet-VNF request execution time compared to the pre-existing NerveNet network. Moreover, integrating the distributed SDN controller technique into the distributed cloud system (HEC) has reduced latency by 88.91% and improved throughput by 28.48%. © 2013 IEEE.

## W2B14 · `PUTTD53V`

- **Título:** Improving scalability, energy efficiency, and cost-effectiveness in Kubernetes clusters using a nonlinear regression-based predictive replica model and ORLE algorithm
- **Año:** 2025
- **Autores:** I. Vasireddy; R. Wankar; R.R. Chillarige
- **DOI:** 10.1016/j.eij.2025.100732

Container-based deployments have transformed how modern applications are packaged, deployed, and scaled. They bring increasing benefits in terms of development agility, testing, and collaboration. Kubernetes is a famous container orchestration engine that manages the life cycle of containerized applications by automatically scaling the containers and load balancing among them. In this paper, we present an application-level leader election method known as ORLE(Optimal Replica Leader Election). After conducting a detailed performance analysis of ORLE, we also developed a nonlinear regression Predictive Replica Model that predicts the throughput in real time, which helps in the early identification of conditions that require replicas’ scaling up or down. We integrated the proposed ORLE with this nonlinear regression Predictive Replica Model to improve the performance of Kubernetes clusters. Our model autoscales replicas concerning real-time traffic measurements to maximize resource utilization and system scalability. ORLE selects the most suitable replica as the leader to optimize the load distribution and reduce the overall latency of the request. Our experimental results show that our proposed solution outperforms the original leader election mechanism (Default RAFT) of Kubernetes and an existing state-of-the-art algorithm Balanced Leader Distribution (BLD) by up to 25% throughput improvement, 40% latency reduction, optimization of energy consumed, and cost efficiency per working replica under real-time conditions. The proposed model is more beneficial for stateful applications and microservices architectures since consistent performance and fast leader election are crucial in ensuring the Kubernetes cluster reliability and performance and are highly suitable for Kubernetes clusters deployed in a cloud computing environment, which demands high scalability, low latency, and efficient resource management. © 2025 The Authors

## W2B15 · `PVCE4GE9`

- **Título:** Diffusing High-level SLO in Microservice Pipelines
- **Año:** 2024
- **Autores:** B. Sedlak; V.C. Pujol; P.K. Donta; S. Dustdar
- **DOI:** 10.1109/SOSE62363.2024.00008

Complex interactions within microservice architectures obfuscate the implications of individual services to high-level requirements. This becomes even more grave for multi-tenant and multi-vendor scenarios, like Edge computing, where different stakeholders might specify opposing Service Level Objectives (SLOs), e.g., minimizing both energy consumption and response time. To avoid contradictions within SLOs and to infer how SLOs can be fulfilled, this paper presents a methodology that diffuses high-level SLOs into multiple lower levels of SLOs and parameter assignments. Thus, it becomes clear how individual sub-processes contribute to high-level SLOs, and how these must be configured to foster their fulfillment. We evaluated our methodology for several microservice pipelines, where the challenge is to ensure multiple high-level SLOs (e.g., customer satisfaction) by finding and constraining all influential factors. The results show that by inferring multiple layers of lower-level constraints, we can fulfill high-level SLOs up to 100%. Notably, we could extract that the restrictiveness of low-level SLOs and the occurrence of conflicts have a severe impact on SLO fulfillment. © 2024 IEEE.

## W2B16 · `PXXW2JPD`

- **Título:** An Empirical Study on How Architectural Topology Affects Microservice Performance and Energy Usage
- **Año:** 2026
- **Autores:** I. Ristova; V. Stoico
- **DOI:** 10.1109/ICSA-C68850.2026.00064

Microservice architectures form the backbone of modern software systems for their scalability, resilience, and maintainability, but their rise in cloud-native environments raises energy efficiency concerns. While prior research addresses microservice decomposition and placement, the impact of topology, the structural arrangement and interaction pattern among services, on energy efficiency remains largely underexplored. This study quantifies the impact of topologies on energy efficiency and performance across six canonical ones (Sequential Fan-Out, Parallel Fan-Out, Chain, Hierarchical, Probabilistic, Mesh), each instantiated at 5-, 10-, and 20-service scales using the μ Bench framework. We measure throughput, response time, energy usage, CPU utilization, and failure rates under an identical workload. The results indicate that topology influences the energy efficiency of microservices under the studied conditions. As system size increases, energy consumption grows, with the steepest rise observed in dense Mesh and Chain topologies. Mesh topologies perform worst overall, with low throughput, long response times, and high failure rates. Hierarchical, Chain, and Fan-Out designs balance performance and energy use better. As systems scale, metrics converge, with Probabilistic and Parallel Fan-Out emerging as the most energy-efficient under CPU-bound loads. These results guide greener microservice architecture design and serve as a baseline for future research on workload and deployment impacts.  © 2026 IEEE.

## W2B17 · `Q464SKY9`

- **Título:** Mixed-Runtime Pod Networking for Kubernetes-Based Edge Computing
- **Año:** 2025
- **Autores:** T. Goethals; M. Verkerken; M. Sebrechts; F. De Turck; B. Volckaert
- **DOI:** 10.1109/ACCESS.2025.3639761

In recent years, microservice-based applications have shifted towards cloud-edge computing, taking advantage of green energy, lower latencies, and local computational resources. Simultaneously, various alternatives to containers, such as unikernels and WebAssembly, have emerged and are gradually being adopted by container-based orchestration software such as Kubernetes. However, solutions that integrate such alternatives are not generic: they only integrate a single specific non-container option, and generally do not allow for mixed-workload pods with both container and non-container workloads. Importantly, no solution is currently capable of integrating mixed-workload pods with all the features of pod networking as standardized by Kubernetes. This article presents a generic, runtime-agnostic solution which provides mixed-workload pods with all the standard behavioral features of pod networking. The core functionality of the proposed solution is sub-pod networking, which sets up small independent subnets for each pod rather than providing them a single IP address, and which is based on eBPF programs for efficient and secure traffic processing. The architecture is implemented in Feather, a Kubernetes-compatible orchestration agent which supports both containerd and OSv unikernels, and evaluations show that the end-to-end latency overhead of the implementation for various types of network traffic ranges from just 22μs to 200μs, and scales predictably with the number of non-container workloads in a pod. Additionally, the implementation has no significant memory overhead, and CPU overhead is 2Gbps to 6.4Gbps per percentage of a single core, depending on runtime and evaluation scenario. © 2013 IEEE.

## W2B18 · `Q5DFVCR5`

- **Título:** Sparse Matrix Factorization for Scalable Machine Learning in Cloud Environments
- **Año:** 2025
- **Autores:** S. Yalamati
- **DOI:** 10.1109/IC2NC67409.2025.11376338

Demand for intelligent and versatile resource management techniques has increased with the proliferation of cloud computing and acceleration of industry adoption of microservice-style architectures. Dynamic, heterogenous, and dynamic workloads encountered by large-scale cloud systems are commonly not appropriate to be served by classic static or rule-based orchestration systems. AISF is a decentralized intelligent orchestration architecture that exploits predictive modeling and mutants-enabled deep reinforcement learning for contextually-aware, real-time resource allocation. In order to forecast load dynamics and dynamically re-distribute resources automatically using hierarchical control loops, including always evaluating system telemetry data, the AISF architecture makes use of learning agents that are deployed directly at service fabric level. AISF surpasses other baselines that include static-auto scaling and single-agent reinforcement learning in Google Cluster Workload Traces. It maintains 98.6% SLA satisfaction and demonstrates up to 25% resources saving, 40% latency reduction, and 21.9% energy expenditure mitigation. The model also possesses advantages of the better scalability, faster policy convergence, fault tolerance through distributed multi-agent coordination. AISF realizes energy-efficient and greening of cloud by the help of prediction with energy-awareness to stimulate carbon-conscious operation. The proposed solution positions AI as a fundamental power supply for future intelligent infrastructure management solutions and is a major step toward self-learning, self-healing, and self-optimization in the cloud. © 2025 IEEE.

## W2B19 · `Q6K44ERE`

- **Título:** Multivariate anomaly detection and root cause analysis of energy issues in microservice-based systems
- **Año:** 2026
- **Autores:** B.R. Sanchez; L. Giamattei; A. Guerriero; R. Pietrantuono; I. Malavolta
- **DOI:** 10.1016/j.jss.2025.112626

Context: Microservice-based systems have become the architecture style of choice for modern applications, offering scalability, flexibility, and resilience. However, their distributed nature leads to increased resource consumption and energy inefficiencies, posing challenges for maintaining sustainable operations. Accurate anomaly detection (AD) and root cause analysis (RCA) tools are critical for diagnosing energy consumption issues in these systems, yet existing solutions often lack focus on energy metrics. Goal: This study aims to evaluate the effectiveness of AD and RCA algorithms in identifying and diagnosing performance-related energy consumption anomalies in microservice-based systems. Method: Two representative systems, Sock Shop and Train Ticket, are deployed under controlled environments. Then, anomalies are deliberately introduced by stressing at the same time CPU, memory, and disk resources. The data collection is conducted using Prometheus for performance metrics and Scaphandre for energy metrics. Once normal and anomalous datasets are constructed for each system, the study evaluates five AD algorithms (Birch, iForest, KNN, LOF, and SVM) and four RCA algorithms (MicroRCA, CausalRCA, CIRCA, and RCD) based on their precision, recall, and scalability across varied scenarios and workloads. Results: The experiment reveals that overall, iForest is the most effective AD algorithms in detecting energy anomalies (0.59 F-Score in Sock Shop and 0.634 F-Score in Train Ticket). In particular, iForest performs better in precision when the user load is high (1000 concurrent users). For RCA, CIRCA performs well in identifying root causes in smaller systems, while RCD is more scalable for larger and more complex systems. Conclusions: The findings of this study provide insights for both researchers and practitioners. In the context of our experiment, AD algorithms tend to perform relatively well, whereas RCA algorithms tend to be imprecise in localizing energy issues. © 2025 The Authors

## W2B20 · `QLU22X7R`

- **Título:** Container Power Consumption Prediction Based on GBRT-PL for Edge Servers in Smart City
- **Año:** 2023
- **Autores:** D. Ou; C. Jiang; M. Zheng; Y. Ren
- **DOI:** 10.1109/JIOT.2023.3281368

Edge computing and Internet of Things (IoT) devices have been widely deployed in smart city applications due to the rapid promotion and implementation of 5G communication technology. Limited by power supply and hardware computing capability, applications on edge servers are mostly deployed and run in the form of container microservices to improve resource utilization. Therefore, identifying the power consumption at the container granularity is of great importance for the load scheduling and service quality assurance of edge servers. In this article, a gradient boosting piecewise linear regression tree (GBRT-PL)-based container power prediction method is proposed. Performance metrics with a strong correlation between container and server power consumption are selected for power consumption modeling. To effectively suit the nonlinear relationship between container performance metrics and server power consumption, the integrated predictive capabilities of multiple regression trees (RTs) and the segmented linear model of single RT leaf nodes are applied. The data from the experiments prove that the GBRT-PL model predicts power consumption more accurately than other models for single and multiple container groups. The highest average relative error rate in the four multicontainer group tests is 6.72%, whereas the highest relative error rate in the 90% quantile is 11.66%. In addition, it can accurately predict the majority of power consumption peaks, which contributes to the precise detection of power consumption anomalies.  © 2023 IEEE.

## W2B21 · `QTP7YREF`

- **Título:** Green Architectural Reconstruction: Bridging the Gap between Code Efficiency and Sustainable Design
- **Año:** 2026
- **Autores:** E.H. Kim; A. Kapenekakis; B. Thomsen; D. Ionescu; M. Albano; Sø.K. Jensen
- **DOI:** 10.1145/3774748.3795873

As the carbon footprint of the Information and Communication Technology (ICT) sector continues to grow, Sustainability is increasingly recognized as a critical non-functional requirement in software engineering. While existing research predominantly focuses on Green Code, which targets implementation-level optimizations, such micro-level improvements can be undermined by architectural inefficiencies. This vision paper articulates the concept of Green Architectural Reconstruction, advocating a shift from performance-centric code optimization to energy-centric architectural reasoning. To address structural inefficiencies that cannot be resolved at the implementation level, we propose an LLM-driven method to reverse-engineer legacy software architectures and support architectural reasoning about energy-related design trade-offs. Specifically, we explore how AI-assisted architectural distillation can identify architectural energy anti-patterns (e.g., over-provisioned or overly chatty microservices) and inform refactoring decisions toward more sustainable designs. We outline a research roadmap and an experimental framework for architectural energy analysis, providing a conceptual basis for defining architectural energy metrics and guiding future empirical validation. By positioning energy efficiency as a first-class architectural concern, this work contributes a foundation for future research on sustainability-aware software architecture.  © 2026 Copyright held by the owner/author(s).

## W2B22 · `QWHKM7JW`

- **Título:** Order, Unite, and Conquer: A Group Formulation for Multi-Armed Bandits in Microservice Provisioning
- **Año:** 2025
- **Autores:** J.V.B. Labres; P.S.S. De Souza; D.V.L. Moreira; P.R.B. Da Silva; M.B. De Paiva; E.C. Alves; L.M. Azevedo
- **DOI:** 10.1109/PDP66500.2025.00017

Bringing intelligent decision-making to industrial facilities involves coordinating a complex ecosystem of applications with different performance requirements that often depend on each other. A promising approach to managing this complexity is leveraging loosely coupled software architectures, such as microservices, with distributed infrastructures, such as the Edge-to-Cloud Continuum. The order in which microservices are provisioned in the Edge-to-Cloud Continuum can significantly impact outcomes when distributing tasks to agents. Poor provisioning orderings can lead to non-critical microservices overburdening servers with lower latency while leaving latencysensitive microservices with no option but to run on more distant servers. To address this challenge, we introduce a novel provisioning ordering mechanism within a Multi-Armed Bandit (MAB) algorithm, helping to conquer the problem. Simulations based on real-world specifications indicate a $\mathbf{3 8 \%}$ reduction in latency violations and up to 6% decrease in power consumption compared to an unordered approach.  © 2025 IEEE.

## W2B23 · `R2NPP8XJ`

- **Título:** CPU-Based Horizontal Pod Autoscaling for Distributed IIoT Control in Kubernetes Edge Environments
- **Año:** 2025
- **Autores:** V.Y.F. Freitas; M.J.O.A. De Melo; A.P.O. De Queiroz; M.A.C. Fernandes
- **DOI:** 10.1109/SIoT68426.2025.11368803

This paper presents a distributed control architecture for Industrial Internet of Things (IIoT) environments, combining stateless microservices and adaptive horizontal scaling via a CPU-based Kubernetes Horizontal Pod Autoscaler (HPA). The proposed approach leverages a custom BufferedAverage HPA (BA-HPA) mechanism that dynamically allocates control resources in response to real-time system demand. The architecture was validated in a real-time experimental setup with IIoT devices emulating an industrial plant, under different scaling configurations and workloads. Results show that the BAHPA effectively maintains control performance and keeps CPU utilization close to target values even under high load, reducing error indices compared to fixed resource allocation. The findings highlight the importance of adaptive autoscaling strategies for balancing control quality and resource efficiency in dynamic edge computing scenarios.  © 2025 IEEE.

## W2B24 · `RLKRDDYE`

- **Título:** Heterogeneous Resources Adaptive Co-Optimization in Edge Networks
- **Año:** 2025
- **Autores:** Y. Yang; Z. Zhou; L. Meng; Chang R.N.; Chang C.K.; Yang J.; Atukorala N.; Chen D.; Helal S.; Tarkoma S.; He Q.; Kosar T.; Ardagna C.A.; Beheshti A.; Cheng B.; Gaaloul W.
- **DOI:** 10.1109/ICWS67624.2025.00060

The heterogeneous resources co-optimization in edge networks is essential to enhance the network throughput. Existing load-sensitive (re-)scheduling approaches mostly formulate the heterogeneous resources balancing as a single-objective optimization issue, omitting the balanced usage of heterogeneous resources on a given edge node. Moreover, these approaches are inadequate for the heterogeneous resources adaptive cooptimization, microservice dependency modeling at a more granular level, and multi-step online re-scheduling. Thus, a Dependency-aware Online Microservice re-Scheduling (DOMS) approach is introduced. In particular, we formulate the microservice re-scheduling as a multiple knapsack optimization issue, and solve it through the Double Dueling Deep Q-Network (D3QN) with prioritized experience replay. Our DOMS incorporates a heterogeneous resources adaptive balancing detection algorithm to enable adaptive co-optimization of heterogeneous resources. A fine-grained dependency graph of microservice performance metrics is built, upon which a multi-step scheduling partition algorithm is devised to facilitate multi-step online re-scheduling. Extensive experiments on a public dataset show that DOMS outperforms comparison approaches in terms of latency, energy consumption, balance degree, and throughput. © 2025 IEEE.

## W2B25 · `RPC52XYZ`

- **Título:** Design and Implementation of an IoT Cluster with Raspberry Pi Powered by Solar Energy: A Theoretical Approach
- **Año:** 2025
- **Autores:** N. Portillo; Cardona M.; Vasquez B.
- **DOI:** 10.1109/CONCAPAN66820.2025.11512441

This paper presents the design and theoretical implementation of a low-power IoT server cluster based on Raspberry Pi 3 Model B and powered by solar energy. The architecture integrates Kubernetes (K3s) and Docker to provide a scalable and efficient environment for web microservices. Energy use is modeled for a 200 W photovoltaic array and a 100 Ah lithium-ion battery, and performance is estimated from literature-based benchmarks, considering resource allocation, power consumption, and expected service availability. The analysis provides bounds for autonomy under idle, moderate, and peak load profiles and outlines operating conditions for offgrid deployments. Results indicate that the proposed approach is a feasible and sustainable alternative for edge computing and small-scale cloud services, reducing reliance on traditional data centers and associated costs, while highlighting the need for future empirical validation.  © 2025 IEEE.

## W2B26 · `RPULKEBA`

- **Título:** Evaluating Performance and Resource Consumption of REST Frameworks and Execution Environments: Insights and Guidelines for Developers and Companies
- **Año:** 2024
- **Autores:** S.D. Meglio; L. Libero Lucio Starace
- **DOI:** 10.1109/ACCESS.2024.3489892

The REST (REpresentational State Transfer) paradigm has become essential for designing distributed applications that leverage the HTTP protocol, enabling efficient data exchange and the development of scalable architectures such as microservices. However, selecting an appropriate framework among the myriad available options, especially given the diversity of emerging execution environments, presents a significant challenge. Often, this decision neglects crucial factors such as performance and energy efficiency, favoring instead developer familiarity and popularity within the industry. To address this, we conducted a comprehensive benchmark study using a prototype REST API application provided by an industry partner, which was implemented multiple times using different REST API frameworks. We evaluated five different REST API frameworks across three popular programming languages, incorporating both traditional and emerging execution environments, resulting in twelve distinct configurations. Our results reveal significant differences in performance and computational resource consumption across different frameworks and execution environments, highlighting the necessity of making informed technology choices based on thorough analysis rather than convenience or familiarity. In addition to our findings, we offer other contributions to the field: an automated pipeline that benchmarks different configurations with various frameworks and execution environments, and a reference benchmark REST API that can be used in other studies. This research provides valuable insights and tools for developers and organizations aiming to select high-performance, resource-efficient technologies that promote environmental sustainability and reduce operational costs. ©2024 The Authors.

## W2B27 · `RT7ESXQD`

- **Título:** Private Microservice with Retrieval-Augmented Generation and Embedded LLM
- **Año:** 2025
- **Autores:** O. Chaplia; H. Klym
- **DOI:** 10.22364/bjmc.2025.13.3.09

This research introduces a modern private microservice architecture that integrates Retrieval-Augmented Generation and embedded local execution of Large Language Models based on MLX-LM, specifically optimised for Apple Silicon (M-series) hardware. By embedding RAG pipelines and LLM inference directly into a unified local microservice, the system achieves enhanced data confidentiality, private data, and embedding storage compared to conventional cloud based deployments. Performance evaluations demonstrate that the architecture efficiently manages computational resources, maintaining availability even under intense workloads. Leveraging Apple’s MLX framework, the solution attains great inference speed, reduced power consumption, and flexible deployment workflows. This study provides a practical foundation and clear guidelines for deploying secure, efficient, and privacy-centric AI microservices on local Apple Silicon infrastructure, highlighting significant opportunities for future research and industrial adoption. © 2025, University of Latvia. All rights reserved.

## W2B28 · `RVE7T2JD`

- **Título:** An IoT platform based on microservices and serverless paradigms for smart farming purposes
- **Año:** 2020
- **Autores:** S. Trilles; A. González-Pérez; J. Huerta
- **DOI:** 10.3390/s20082418

Nowadays, the concept of “Everything is connected to Everything” has spread to reach increasingly diverse scenarios, due to the benefits of constantly being able to know, in real-time, the status of your factory, your city, your health or your smallholding. This wide variety of scenarios creates different challenges such as the heterogeneity of IoT devices, support for large numbers of connected devices, reliable and safe systems, energy efficiency and the possibility of using this system by third-parties in other scenarios. A transversal middleware in all IoT solutions is called an IoT platform. the IoT platform is a piece of software that works like a kind of “glue” to combine platforms and orchestrate capabilities that connect devices, users and applications/services in a “cyber-physical” world. In this way, the IoT platform can help solve the challenges listed above. This paper proposes an IoT agnostic architecture, highlighting the role of the IoT platform, within a broader ecosystem of interconnected tools, aiming at increasing scalability, stability, interoperability and reusability. For that purpose, different paradigms of computing will be used, such as microservices architecture and serverless computing. Additionally, a technological proposal of the architecture, called SEnviro Connect, is presented. This proposal is validated in the IoT scenario of smart farming, where five IoT devices (SEnviro nodes) have been deployed to improve wine production. A comprehensive performance evaluation is carried out to guarantee a scalable and stable platform. © 2020 by the authors. Licensee MDPI, Basel, Switzerland.

## W2B29 · `SGGNRE7P`

- **Título:** DRACeo: A smart simulator to deploy energy saving methods in microservices based networks
- **Año:** 2020
- **Autores:** H.H.A. Valera; M. Dalmau; P. Roose; J. Larracoechea; C. Herzog
- **DOI:** 10.1109/WETICE49692.2020.00026

Nowadays, many researchers work to identify microservices-based application deployments and scheduling solutions to save energy without decreasing functional QoS. In this work, we present DRACeo: A simulator that allows facing this challenge in a simple and efficient way, enabling its users to focus uniquely on microservices deployment/scheduling algorithms and its hardware/software repercussions (load vs. energy consumption) without worrying about low-level network configurations or operating system issues. DRACeo is able to deploy and schedule (move, duplicate, start/stop) microservices and their dependencies on various devices with software and hardware heterogeneity (CPU, bandwidth, RAM, Battery, etc.), taking into account various scheduling heuristics algorithms: centralized vs non-centralized. To do this, DRACeo allows deploying custom network topologies based on client-server schemes or p2p distributions, where devices can (dis)appear, turn on/off obeying random circumstances or user strategies. Finally, the simulator performs relevant operations such as QoS definition, resource monitoring, calculation of energy saved and consumption tracking (at device and network level). We tested some ideas based on our previous work 'Kaligreen' to demonstrate the effectiveness of DRACeo. © 2020 IEEE.

## W2B30 · `SH73UQ4Z`

- **Título:** Intent-based Decentralized Orchestration for Green Energy-Aware Provisioning of Fog-native Workflows
- **Año:** 2022
- **Autores:** M. Al-Naday; T. Goethals; B. Volckaert; Charalambides M.; Papadimitriou P.; Cerroni W.; Kanhere S.; Mamatas L.
- **DOI:** 10.23919/CNSM55787.2022.9964993

The cloud native paradigm is emerging as a pathway to developing applications for intrinsic operation on the cloud. This prompted application modularity, leveraging the adoption of the microservices architecture. Meanwhile, fog computing is emerging as a geo-dispersed cloud, bringing services closer to the end-user for localization and improved responsiveness. Transitioning to fog-native applications, i.e. managing microservice workflows over the fog, is a non-Trivial challenge. On one hand, engineering workflows require awareness of the dependencies across microservices, as they impact the perceived quality of service. On the other hand, the heterogeneity of capacities, energy prices and supply, introduce challenges that can negate the sought advantages of the fog. This work proposes a novel algorithm based on Alternating Direction Method of Multipliers for intent-based workflow mapping and admission, iADMM. The performance of the algorithm is evaluated analytically and experimentally and compared to a baseline compute-network cost minimization alternative. Evaluation results show that iADMM achieves near optimal decisions in minimizing operational costs without violating workflow intents.  © 2022 IFIP.

## W2B31 · `SI97F7R3`

- **Título:** GAS: DVFS-Driven Energy Efficiency Approach for Latency-Guaranteed Edge Computing Microservices
- **Año:** 2025
- **Autores:** Z. Bellal; L. Lahlou; N. Kara; I. El Khayat
- **DOI:** 10.1109/TGCN.2024.3420957

Edge computing-based microservices (ECM) are pivotal infrastructure components for latency-critical applications such as Virtual Reality/Augmented Reality (VR/AR) and the Internet of Things (IoT). ECM involves strategically deploying microservices at the network's edge to fulfill the low latency needs of modern applications. However, achieving efficient resource and energy consumption while meeting the latency requirement in the ECM environment remains challenging. Dynamic Voltage and Frequency Scaling (DVFS) is a common technique to address this issue. It adjusts the CPU frequency and voltage to balance energy cost and performance. However, selecting the optimal CPU frequency depends on the nature of the microservice workload (e.g., CPU-bound, memory-bound, or mixed). Moreover, various microservices with different latency requirement can be deployed on the same edge node. This makes the DVFS application extremely challenging, particularly for a chip-wide DVFS implementation for which CPU cores operate at the same frequency and voltage. To this end, we propose GAS, enerGy Aware microServices edge computing framework, which enables CPU frequency scaling to meet diverse microservice latency requirement with the minimum energy cost. Our evaluation indicates that our CPU scaling policy decreases energy consumption by 5% to 23% compared to Linux governors while maintaining latency requirement and significantly contributing to sustainable edge computing.  © 2017 IEEE.

## W2B32 · `SMADXT43`

- **Título:** Feature Degradation for Frugality: A Case Study of Overleaf Application
- **Año:** 2026
- **Autores:** L. Gazeau; T. Ledoux
- **DOI:** 10.1109/ICSA-C68850.2026.00063

The increasing energy consumption of Information and Communication Technologies (ICT) contributes significantly to global greenhouse gas emissions, requiring strategies for energy reduction. Techniques such as Diagonal Scaling and Brownout, originally proposed for managing peak loads through the degradation of quality of service, also present a promising opportunity for energy savings. However, a lack of case studies applying these techniques to real-world, production-grade applications persists. This paper presents a case study that applies feature degradation to the widely adopted, open-source Overleaf LaTeX editor, built on a microservices architecture, to reduce its energy consumption. First, an energy profile of all major services under load was conducted on the Grid'5000 testbed. This profiling identified the LaTeX compilation process as the primary energy consumer, responsible for approximately 90% of the application's total energy use. Focusing on this service, the energy savings achieved by enabling Overleaf's 'fast mode', a compilation setting that reduces processing load, were then evaluated. Experimental results across various load levels demonstrate that activating this mode reduces the energy consumed per compilation request by 4% to 15%. Finally, strategies to mitigate the potential rebound effect through the integration of behavioural and economic approaches into software design are discussed.  © 2026 IEEE.

## W2B33 · `SXLVYU7M`

- **Título:** Carbon-Aware Microservices Scheduling: Machine Learning for Sustainable Cloud-Native Applications
- **Año:** 2025
- **Autores:** A. Khanna; D. Negi; A. Sah; B.K. Dewangan; G.V. Londhe
- **DOI:** 10.1109/ICAAIC64647.2025.11331008

The paper presents a machine learning architecture of carbon-aware microservice scheduling in cloud-native environments. The goal is to reduce carbon emissions and maintain service reliability across the distributed cloud environments, such as deploying Kubernetes on Amazon Web Services. The methodology combines three supplementary frameworks. To begin with, the temporal forecasting model is based on attentionenhanced temporal convolutional networks to forecast regional carbon intensity and service load, enabling proactive decisionmaking. Second, the topology-aware placement oracle utilizes graph neural networks to execute microservice dependencies, calculate communication costs, and estimate carbon projections, thereby producing effective placement suggestions. Third, the tight, multi-agent reinforcement learning controller is a dynamic, dynamically scaling, migrating, and scheduling workload, realtime scheduling controller that meets service-level objectives. This is implemented across Kubernetes clusters that can be spread across several AWS regions, along with realistic load generation and power modelling being integrated. Empirical analysis illustrates that there are significant emissions and energy savings when compared to the carbon ignorant auto scaling and human schedulers, and observable with strict performance limitations. This article highlights the potential in the utilization of intelligent scheduling to support the development of sustainable cloud-native applications in the form of an integrated approach to forecasting, graph learning, and reinforcement learning. © 2025 IEEE.

## W2B34 · `T25D9TET`

- **Título:** Practical event-driven microservices architecture: Building sustainable and highly scalable event-driven microservices
- **Año:** 2021
- **Autores:** H.F. Oliveira Rocha
- **DOI:** 10.1007/978-1-4842-7468-2

In the simplest terms, event-driven architectures are like onions; they are manageable as a single layer (like a monolith) but when you get into them, they begin to cascade apart and you quickly realize that there are many complex layers (distributed microservices architecture). And that's when the tears begin. This prescriptive guide takes you through the steps of moving a platform with millions of users from a monolith to a microservices event-driven architecture. You will learn about the challenges and complexities that arise in high-throughput environments that often contain upwards of hundreds of microservices. This book is designed to be your single best resource for learning how to apply event-driven architectures in real-world scenarios and offers hundreds of patterns to overcome the common and not so common challenges. While event-driven architectures have been the standard for decoupled, pluggable, evolutionary architectures for years, they have only recently been adopted by enterprises for the purpose of distributed microservices and there is little information about adopting them. Using them at scale can save valuable resources, but requires different considerations, including the added complexity of supporting several moving parts and getting the event schema right from the start in order to avoid large restructuring later on. Author Hugo Rocha understands that these kinds of challenges, as well as many others, need to be considered from the beginning, and helps teach you the mindset needed to create a deliberate strategy upfront. This book offers learning approaches and patterns to get you up to speed in order to sustainably build and manage event-driven architectures. What You Will Learn: Understand the real-world challenges of event-driven architectures and the patterns to deal with those challenges and the trade-offs of each solution. Leverage the advantages of event-driven architectures to build scalable solutions and address legacy applications. Plan successful future implementations to avoid common pitfalls and apply proven patterns to deal with challenges in a real-world platform with millions of users. Decide whether event-driven solutions are the right choice for the requirements at hand. Discuss and understand advanced concepts about event-driven architectures. Who Is This Book For: Software engineers and software architects. Anyone currently working with microservice architectures, primarily event-driven microservices, will greatly benefit from this book. Readers working with monoliths will benefit, as the book explores migration from a monolithic application to an event-driven microservice architecture. © 2022 by Hugo Filipe Oliveira Rocha. All rights reserved.

## W2B35 · `T5WKY25F`

- **Título:** Advancing of Microservices Architecture with Dockers
- **Año:** 2024
- **Autores:** K.P. Sah; N. Jain; P. Jha; J. Hawari; B.M. Beena
- **DOI:** 10.1109/ICCCNT61001.2024.10724035

Docker has revolutionized web hosting. It offers efficiency, scalability, security, and automation. With Docker, businesses and individuals can simplify their hosting. With the help of Docker, the development process is simplified via managing to package the application into standardized units called containers. They can enhance website performance and contribute to a sustainable digital ecosystem. Micro-service architecture might be adopted for smooth flow for the development process. Resource optimization might get improved. Security measures could be bolstered. Multi-cloud deployment strategies may be explored. Server-less computing integration is a possibility. Containerized data storage solutions might be explored. . In the future, Docker based hosting could involve Kubernetes for container orchestration. Machine learning capabilities could be incorporated. Green computing initiatives might be implemented. ©2024 IEEE.

## W2B36 · `T7P48XJA`

- **Título:** A Black-box Monitoring Approach to Measure Microservices Runtime Performance
- **Año:** 2020
- **Autores:** R. Brondolin; M.D. Santambrogio
- **DOI:** 10.1145/3418899

Microservices changed cloud computing by moving the applications' complexity from one monolithic executable to thousands of network interactions between small components. Given the increasing deployment sizes, the architectural exploitation challenges, and the impact on data-centers' power consumption, we need to efficiently track this complexity. Within this article, we propose a black-box monitoring approach to track microservices at scale, focusing on architectural metrics, power consumption, application performance, and network performance. The proposed approach is transparent w.r.t. the monitored applications, generates less overhead w.r.t. black-box approaches available in the state-of-the-art, and provides fine-grain accurate metrics. © 2020 ACM.

## W2B37 · `TDZPDJ5Z`

- **Título:** Hyperplane: A scalable low-latency notification accelerator for software data planes
- **Año:** 2020
- **Autores:** A. Mirhosseini; H. Golestani; T.F. Wenisch
- **DOI:** 10.1109/MICRO50266.2020.00074

I/O software stacks have evolved rapidly due to the growing speed of I/O devices - including network adapters, storage devices, and accelerators - and the emergence of microservice-based programming models. Datacenters rely on fast, efficient Software Data Planes (SDPs), which orchestrate data transfer between applications and I/O devices. Modern data planes are user-level software stacks, wherein cores spin-poll a large number of queues to avoid the attendant overheads of kernel-based I/O. Cores often poll empty queues before finding work in non-empty ones. Interrogating empty queues hurts peak throughput, tail latency, and energy efficiency as it often entails fruitless cache misses. In this work, we propose HyperPlane, an efficient accelerator for the notification mechanism of SDPs. The key features of HyperPlane are (1) avoiding iteration over empty I/O queues, unlike software-only designs, resulting in queue scalability, (2) halting execution when I/O queues are idle, leading to work proportionality and energy efficiency, and (3) efficiently sharing queues across cores to enjoy strong theoretical properties of scale-up queuing. HyperPlane is realized through a hardware subsystem associated with a familiar programming model. HyperPlane's microarchitecture consists of a monitoring set that watches for work arrival from I/O, and a ready set, which tracks ready queues and distributes work to cores based on various service policies and priority levels. We show that HyperPlane improves peak throughput by 4.1× and tail latency by 16.4× compared to a state-of-the-art SDP.  © 2020 IEEE.

## W2B38 · `TIE5YLIJ`

- **Título:** Reliability and performance of resource efficiency in dynamic optimization scheduling using multi-agent microservice cloud-fog on IoT applications
- **Año:** 2024
- **Autores:** R. Krishnan; S. Durairaj
- **DOI:** 10.1007/s00607-024-01301-1

In the ever-evolving landscape of technology, both in the Internet of Things (IoT) and of microservice-based cloud-fog with IoT applications, reliability has emerged as a pivotal challenge. This research explores the intricate integration of the IoT with cloud computing through fog computing, addressing critical challenges and presenting an advanced strategy for dynamic task scheduling, reliability, and performance enhancement. It highlights the limitations of current cloud-only architectures in meeting the dynamic requirements of IoT with fog, which demand more efficient data processing and enhanced communication management. Fog and cloud computing are the best options, and an optimal solution is leveraging fog computing’s proximity to IoT devices for reduced latency and cloud computing’s extensive storage and processing capabilities. The paper introduces a novel Dynamic Mayfly optimization Scheduling (DMOS) algorithm based on and designed to minimize energy usage while meeting task deadlines and maintaining system reliability and performance. This algorithm’s effectiveness is validated through simulations on an enhanced CloudSim platform, demonstrating its superiority in energy efficiency and performance reliability over traditional methods. This work contributes significantly to IoT and cloud computing, proposing a dynamic and intelligent approach to task scheduling crucial for IoT systems’ sustainable, reliable, and efficient operation. Through comprehensive experimentation and comparative analysis, we demonstrate the efficacy of our approach in improving reliability, reducing latency, and optimizing resource utilization in Cloud-Fog-based IoT applications. Our findings highlight the potential of dynamic optimization scheduling with multi-agent microservices to significantly enhance the performance and scalability of IoT systems, paving the way for more efficient and reliable IoT deployments in diverse domains. © The Author(s), under exclusive licence to Springer-Verlag GmbH Austria, part of Springer Nature 2024.

## W2B39 · `TL5YBNAI`

- **Título:** Energy AI Optimizer: Multi-agent LLM System for Building Energy Optimization
- **Año:** 2026
- **Autores:** H.T. Dat; V.T. Diep; P.D. Hung; Degen H.; Ntoa S.
- **DOI:** 10.1007/978-3-032-31048-4_19

Energy management in commercial buildings presents a critical challenge in achieving sustainability objectives and operational efficiency. This paper introduces the Energy AI Optimizer (EAIO)—a sophisticated multi-agent system leveraging the Lang Stack Integrated Architecture, which combines Langflow visual orchestration, Langfuse observability, and Docker-based microservices to transform building energy consumption analysis and optimization through advanced AI workflows and comprehensive monitoring. EAIO integrates the Building Data Genome Project 2 (BDG2) dataset, comprising 53.6 million data points from 3,053 energy meters across 1,636 non-residential buildings, and utilizes the Lang Stack’s automated tracing system for intelligent energy pattern analysis. A conversational AI interface enables natural language interaction with energy data via Langflow workflows and Langfuse monitoring, making advanced analytics accessible to facility managers and energy analysts. Performance evaluation demonstrates strong potential for modern, integrated energy management with thorough technical, operational, and business validation. © The Author(s), under exclusive license to Springer Nature Switzerland AG 2026.

## W2B40 · `TL6IXUAA`

- **Título:** OAS-Telemetry A Telemetry Framework for Microservices in the Cloud Continuum
- **Año:** 2026
- **Autores:** M. Otero; J.M. García; P. Fernandez; Kallel S.; Raibulet C.; Bouassida Rodriguez I.; Faci N.; Bennaceur A.; Cheikhrouhou S.; Ben Ayed L.; Sellami M.; Nakagawa E.Y.; Ben Halima R.
- **DOI:** 10.1007/978-981-96-7423-7_29

Microservice architectures have become the go-to paradigm for developing scalable distributed systems, offering significant advantages in managing complex applications. However, diagnosing and resolving performance and reliability issues remains a challenge. Traditional centralized telemetry solutions, such as Prometheus, ELK, and cloud platforms like Datadog, require complex configurations and are not specifically tailored to monitor RESTful microservices. Moreover, while the OpenAPI Specification (OAS) is widely used for defining microservice APIs, current telemetry tools do not fully utilize it for improving diagnostics. This paper showcases OAS-Telemetry, a NodeJS package implementing a lightweight, distributed telemetry approach that leverages OAS-based API data. It offers an automated, configuration-free system that streamlines root cause analysis without compromising system performance. The model is designed for the dynamic environment of the Cloud Continuum, where resources and services are dispersed. By allowing telemetry features to be toggled as needed, the proposed tool minimizes performance impact and promotes energy efficiency. Demo video available at https://doi.org/10.5281/zenodo.13905014 © The Author(s), under exclusive license to Springer Nature Singapore Pte Ltd. 2026.
