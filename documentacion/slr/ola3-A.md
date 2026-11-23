# Ola 3, última tanda del cribado restante

Reglas confirmadas. Título y abstract solamente. No usar conocimiento externo ni PDF.

- Incluir solo si el objeto son microservicios y hay un aporte de métrica, táctica o herramienta sobre energía, carbono o un atributo verde.
- Si el abstract nombra microservicios, no usar no-CI3. Dominio que domina (UAV, edificio, campus, red eléctrica, salud, transporte): CE3.
- La nube, el edge genérico, REST o serverless no son un dominio. No usar CE3 por eso.
- Scheduling, placement, réplicas o DVFS como política sobre microservicios, con energía medida: incluir, operacional. DVFS no es CE2 salvo que el aporte sea el diseño del procesador.
- Comparar frameworks, protocolos o entornos de ejecución de microservicios por energía o consumo: incluir, medición o arquitectónica si el protocolo es el cambio.
- Una survey que clasifica enfoques energy-aware de microservicios o serverless: incluir, revisión.
- Costo, latencia o throughput sin energía ni carbono: excluir CE6.
- Energía solo como ejemplo, eslogan o trabajo futuro: excluir no-CI4.
- Optimizar despliegue sin cambiar contratos ni comunicación: operacional, no arquitectónica.
- Devolver una tabla markdown: id, key, decision, criterion, class, evidence, note. evidence es una frase copiada del abstract.


## Registros

## W3A01 · `CD3LNSW3`

- **Título:** Energy-efficient Internet of Things using LoRa Network and modular universal programmable controller in bee apiary management
- **Año:** 2024
- **Autores:** V. Vatskel; A. Biloshchytskyi; A. Neftissov; O. Kuchanskyi; Y. Andrashko; I. Sachenko; Shakshuki E.
- **DOI:** 10.1016/j.procs.2023.12.257

Modern beekeeping uses various technological solutions to control and manage apiaries, but many need help with problems related to energy consumption and the inability to adapt to changing conditions. This article presents the development of the conceptual model of hardware-software complex architecture, focusing on the modularity and flexibility of the system. The main idea is to use a universal programmable logic controller with a modular architecture, which allows users to quickly adapt the system to new tasks by adding or replacing sensors and control mechanisms. The proposed approach considers minimizing energy consumption using energy-efficient LoRa technology for data transmission. Such a system's main advantages and potential risks are considered, and formulas for calculating energy consumption during data transmission are presented. The article can serve as a guide for specialists in the field of beekeeping and developers of automation systems. © 2024 Elsevier B.V.. All rights reserved.

## W3A02 · `CEINCCI7`

- **Título:** Advancements in Edge Computing Architectures: Optimizing Resource Allocation for IoT Applications
- **Año:** 2025
- **Autores:** R.B. Marqas; R. Rajab Asaad; S.M. Almufti; C. Suleiman Hussein; D.A. Majeed; R. Ismail Ali; A.A. Shaban; M. Shamal Salih
- **DOI:** 10.1109/ICICAT68430.2025.11414505

This market trend of Internet of Things devices has resulted in an avalanche of data generation which causes significant issues of low latency, bandwidth and real time data analysis requirements to traditional paradigms of cloud-based data processing. Edge computing also has become a new paradigm that allows making computers proximate holistically to the place where the data is being generated, and takes off the load on cloud-based data servers and interrogates data more efficiently and expedites decision making. Since the amount of IoT usage in various fields (i.e. smart city, healthcare, industrial automation and autonomous vehicle) is growing, the need to assign resources efficiently and dynamically to the edge computing architectures is growing as well. We present a review of recent state of the art on edge computing architectures in this article, paying special attention to the optimization of the allocation of resources in the context of an IoT deployment. We then give a summary of the current development of edge architectures to those which can support decentralization in processing, collaborative edge-cloud paradigm and distributed-AI paradigm as well as scalability, reliability and energy efficiency. This encompasses adaptive resource management techniques for dynamically sharing the processing power, memory and bandwidth in real-time depending on the user requirements, the network characteristics and the user priorities. Machine Learning Algorithms anticipating Resources and anomaly detection. These intelligent methods allow edge-systems to estimate possible resource bottlenecks and automatically re-plan computing tasks at a variety of levels (device, edge node and cloud). Mobility: Edge applications are becoming increasingly more modular and mobile through containerization: and microservice architecture. An outline of the new trends in hierarchical and federated edge structures and the enabling distributed decision-making and load-balancing among geographically dispersed edge nodes is also given in the paper. These architectures are essential in applications that need low responsiveness and latency. We as well examine the energy aware models of resource allocation that minimize the calculation burden in order to lengthen the battery life, primarily in remote environments and mobile eco systems. In line with the fact that the IoT data is so sensitive and the risks of cyberattacks are also growing, resource allocation issues characterized by security and privacy concerns are also researched accordingly. In order to enable the allocation processes that one can trust and verify, we introduce blockchain and secure multi-party computation methods. © 2025 IEEE.

## W3A03 · `CENJINRU`

- **Título:** Optimization of Cloud-Native Application Execution over the Edge-Cloud Continuum Enabled by DVFS
- **Año:** 2025
- **Autores:** G. Kontos; P. Soumplis; E. Varvarigos; Cardellini V.; van Steen M.
- **DOI:** 10.5220/0013291600003950

Microservice-based application architecture, despite its many merits - including enhanced flexibility, scalability and robustness-, adds significant complexity to the application’s orchestration process. Complex execution paths emerge during runtime as the demands traverse the application’s graph within an edge-cloud topology. In this work, we leverage Dynamic Voltage and Frequency Scaling (DVFS) combined with the application’s structure-represented as a Directed Acyclic Graph (DAG)-to determine optimal configuration for each service. Our goal is to perform assignments that optimize the weighted combination of the application’s execution time (i.e., the resulting critical path’s length) and the total energy consumption, subject to node capacity and power constraints, the communication limits of the microservices, and the different frequency levels of the processing units. The problem is initially modeled as a Mixed Integer Linear Problem (MILP). To tackle its complexity, we segregate the problem into two closely related subproblems. The first is addressed by a genetic algorithm, while a best-fit heuristic algorithm obtains the final solution, leveraging the genetics’ decisions. Extensive simulations demonstrate the efficiency of the proposed mechanism by contrasting its results with two baseline policies, while highlighting the inherent trade-offs between performance and energy consumption. Copyright © 2025 by SCITEPRESS - Science and Technology Publications, Lda.

## W3A04 · `CJMI9MSV`

- **Título:** Designing a high-fidelity testbed for 5G-based industrial IoT
- **Año:** 2023
- **Autores:** D. Cruz; T. Cruz; V. Pereira; P. Simões; Andreatos A.; Douligeris C.
- **DOI:** no reportado

With the rise of the Industrial IoT (Internet of Things) and Industry 4.0 paradigms, many control and sensor systems used for IACS (Industrial Automation and Control Systems) have become more complex, due to the increasing number of interconnected field devices, sensors and actuators often being geographically spread across large areas. Supporting these increasingly sophisticated networked scenarios calls for the involvement of telecommunications and utility providers to better support Machine-To-Machine (M2M) communications and infrastructure orchestration, for which 5G technology is considered a perfect match. Nowadays, such 5G networks empower solutions both for consumer and for industrial IoT scenarios, providing the capacity and the means to seamlessly connect a massive number of gadgets and sensors, with diverse data rate requirements, low latency, and low power consumption. Part of this flexibility is also due to the nature of the 5G Service Architecture (SA), which is based on a microservice concept, dividing its core through multiple functions, allowing it to horizontally scale in a flexible way. Furthermore, the 3GPP specifications encompass specific support for verticals by means of slicing and 5G LANs, paving the way for a paradigm shift in terms of the relationship between service, telecom, and operational infrastructure tenants. However, such benefits come at the cost of extra complexity and, consequently, an increased vulnerability surface. This calls for further research focused on improving 5G infrastructure management, service integration and security, which cannot be safely undertaken in production environments, thus motivating the development of suitable 5G testbeds. This research work, which was developed in the scope of the POWER and Smart5Grid P2020 projects, addresses the creation of a high-fidelity environment for 5G-related research, which encompasses a gNodeB and 5G core, together with emulated User Elements (terminal devices) and IoT nodes (in this specific case, Programmable Logic Controllers), constituting a 5G Industrial IoT scenario designed for development and validation of new solutions, security research, or even advanced training purposes. The entire infrastructure is supported via container orchestration technology, providing enhanced scalability and resilience characteristics. © 2023 Curran Associates Inc.. All rights reserved.

## W3A05 · `CKG7XEY7`

- **Título:** Practical Efficient Deployment and Updating for Microservice With Dependencies in Multi-Access Edge Computing
- **Año:** 2026
- **Autores:** S. Lu; R. Yan; J. Wu; Z. Cai; J. Yang; S. Zhou; H. Liu; J. Fang
- **DOI:** 10.1109/TSC.2025.3642155

As mobile edge computing technology advances rapidly, latency-sensitive and resource-intensive applications are being offloaded to edge servers to enhance Quality of Service (QoS) for users. Traditional monolithic architectures, however, struggle to meet the escalating service and traffic requirements of distributed users due to their inherent inflexibility. In response to these challenges, microservices architecture, characterized by scalability and flexibility, has been adopted for dynamic deployment at the network edge. However, the deployment of these lightweight, dependency-rich components in a way that minimally impacts the makespan and maximizes quality of service is complex. Current studies often overlook the deployment of microservices with specific dependencies within constrained environments of edge server clusters and communication links. This article introduces practical and effective strategies for the deployment and updating of microservices, tailored to various application contexts. Initially, two scenarios are analyzed: one constrained by bandwidth with unlimited storage, and the other by storage with unlimited bandwidth. For each scenario, optimal solutions are developed using a novel enhanced graph construction method. The study progresses to a more intricate scenario involving comprehensive constraints on storage, computation, and communication resources. An optimized deployment method is proposed, utilizing main path embedding followed by an innovative simulated annealing algorithm for iterative refinement. This method is validated by demonstrating that the main path coincides with the critical path. Furthermore, the dynamic reallocation of edge resources is explored through a critical path-based updating algorithm that optimizes microservice locations to reduce overall makespan. Extensive experiments demonstrate that our strategies outperform existing representative benchmark approaches in terms of overall performance and microservice deployment efficiency. © 2008-2012 IEEE.

## W3A06 · `CMBRXCGG`

- **Título:** Softwarized and containerized microservices-based network management analysis with MSN
- **Año:** 2024
- **Autores:** S.T. Arzo; D. Scotece; R. Bassoli; M. Devetsikiotis; L. Foschini; F.H.P. Fitzek
- **DOI:** 10.1016/j.comnet.2024.110750

Microservice architecture is a service-oriented paradigm that enables the decomposition of cumbersome monolithic-based software systems. Using microservice design principles, it is possible to develop flexible, scalable, reusable, and loosely coupled software that could be containerized and deployed in a distributed edge/cloud environment. The flexible deployment of microservices in an edge environment increases system performance in terms due to dynamic service function placement and chaining possibly resulting in latency reduction, fault tolerance, scalability, efficient resource utilization, cost reduction, and energy consumption reduction. On the other hand, virtualization and containerization of microservices add processing and communication overheads. Therefore, to evaluate end-to-end microservices-based system performance, we need to have an end-to-end mathematical formulation of the overall microservice-based network system. Incorporating the virtualization overhead, here we provide end-to-end mathematical formulation considering system parameters: latency, throughput, computational resource usage, and energy consumption. We then evaluate the formulation in a testbed environment with the Microservice-based SDN (MSN) framework that decomposes the Software-defined Networking (SDN) controller in microservices with Docker Container. The final result validates the presented mathematical modeling of the system's dynamic behavior which can be used to design a microservice-based system. © 2024 The Author(s)

## W3A07 · `CMF2FUCF`

- **Título:** CEMA: Cost Effective Multi-Layered Autoscaling for Microservice based Applications
- **Año:** 2025
- **Autores:** N. Shafi; M. Abdullah; W. Iqbal; F. Bukhari
- **DOI:** 10.1016/j.jnca.2025.104266

Microservices architecture offers flexibility, scalability, and modularity by dividing applications into small and independent services. However, traditional autoscaling methods often focus on the autoscaling of the container layer alone, leading to inefficiencies such as over-provisioning and under-provisioning of virtual machines (VMs). These inefficiencies can increase operational costs and energy consumption. To address these challenges, this paper presents a novel, cost-effective Multi-Layered Autoscaling (CEMA) strategy that includes service migration to optimize resource allocation across container and VM layers. CEMA leverages predictive autoscaling techniques to dynamically adjust the number of containers and VMs based on real-time workload demands. The strategy includes a service migration mechanism that moves containers from underutilized VMs to those with available capacity, enabling the shutdown of idle VMs and reducing energy consumption. Through extensive experimentation using real-world workloads, including the WorldCup, Wikipedia, Calgary, ClarkNet, and NASA, CEMA demonstrates significant improvements over existing autoscaling methods. Results show CEMA gives 11.7% more processed requests with 19% fewer SLO violations than the baseline methods. Moreover, CEMA reduces the 1.6× infrastructure cost as compared to baseline methods. This paper highlights CEMA's potential to enhance the efficiency and sustainability of microservices-based applications in cloud environments. © 2025 Elsevier Ltd

## W3A08 · `CU52UJEY`

- **Título:** Development of an Edge-Computing-Based Intelligent Service Framework for Smart Camera Applications
- **Año:** 2025
- **Autores:** B. Nguyen-Van; T. Le-Anh; Q. Le-Trung; Buntine W.; Fjeld M.; Tran T.; Tran M.-T.; Huynh Thi Thanh B.; Miyoshi T.
- **DOI:** 10.1007/978-981-96-4285-4_8

Advancements in the Internet of Things (IoT), Artificial Intelligence (AI), and wireless networks have fueled the growth of Artificial Intelligence of Things (AIoT) applications at the edge, addressing challenges such as power consumption, bandwidth constraints, and response latency. Our previous studies enhanced the management of edge AIoT applications, particularly for smart cameras. However, developing these systems remains challenging due to the lack of a unified platform, resulting in high complexity, inconsistency, and increased costs driven by limited code reuse and fragmented development processes. To address these challenges, this paper introduces an edge-computing-based intelligent service framework for smart camera applications. The framework provides a unified platform that enhances consistency, facilitates code reuse, and reduces costs and deployment time. It employs a microservices architecture deployed on a virtualization platform with container orchestration at the edge, allowing customization to meet specific application needs. The system also supports extended services, including cluster management, system monitoring, and DevOps practices for secure continuous integration and continuous deployment (CI/CD). This approach improves flexibility and efficiency in the development, deployment, management, and monitoring of smart camera applications at the edge. Experimental use cases, including face mask recognition and helmet detection applications, validate the proposed system’s effectiveness. © The Author(s), under exclusive license to Springer Nature Singapore Pte Ltd. 2025.

## W3A09 · `CZ6PJB57`

- **Título:** New Generation Virtualized ERTMS for Interoperable Railway Infrastructure
- **Año:** 2026
- **Autores:** D. Uomo; A.L. Ruscelli; G. Cecchetti; P. Castoldi
- **DOI:** 10.1007/978-3-032-18771-0_94

The European Railway Traffic Management System (ERTMS) is the next-generation traffic management system designed to enhance railway interoperability among European countries. ERTMS must also address critical challenges in the coming years, including reducing the power consumption of railway systems, promoting rail transport as a sustainable mode of transportation, enhancing international connections, and leveraging the vast amount of data produced by TMS to improve service quality. In order to address all these challenges, it is crucial to deploy a new generation ERTMS that is also able to perform a wide set of tasks based on the analysis of data collected from rolling stocks and railway infrastructure; therefore, a push through the softwarization of the components is unavoidable. This paper presents preliminary results on the use of virtualization technologies and microservices as a potential solution to the mentioned challenges, along with a monitoring system to ensure the minimum standard of system safety and predictability. © The Author(s), under exclusive license to Springer Nature Switzerland AG 2026.

## W3A10 · `DC4ZMY4T`

- **Título:** Cloud-Edge Microservice Architecture for DNN-based Distributed Multimedia Event Processing
- **Año:** 2021
- **Autores:** F.A. Pontes; E. Curry; Zirpins C.; Paraskakis I.; Andrikopoulos V.; Kratzke N.; Pahl C.; El Ioini N.; Andreou A.S.; Feuerlicht G.; Lamersdorf W.; Ortiz G.; Van den Heuvel W.; Soldani J.; Villari M.; Casale G.; Plebani P.
- **DOI:** 10.1007/978-3-030-71906-7_6

The rise of Big Data, Internet of Multimedia Things (IoMT), and Deep Neural Network (DNN) enabled the growth of DNN-based Computer Vision solutions to Multimedia Event Processing (MEP) applications. When these are applied to a real-world scenario we notice the importance of having a system with a satisfactory speed that can fit in the limited resources of most IoMT devices. However, most solutions for distributed MEP are dependent on a Cloud architecture, which makes these applications migration to the Edge more challenging. As a response to this, we present a microservice architecture for DNN-based distributed MEP over heterogeneous Cloud-Edge environments. We describe our solution that allows for an easier deployment both on the Edge and on the Cloud. We show that choosing the proper tools for an Edge-Friendly solution can lead to 100 times less resource utilisation. Our preliminary investigation shows promising results, with a reduction in energy consumption by 8% with a minor drawback of 15% in throughput in the Edge and a negligible increase in energy consumption on the Cloud. © 2021, Springer Nature Switzerland AG.

## W3A11 · `DE3C9Y5F`

- **Título:** Holochain-Based Secure and Energy Efficient IoT Network
- **Año:** 2024
- **Autores:** A.M. Kple; G. Deepak; B.P. Rimal
- **DOI:** 10.1109/IWCMC61514.2024.10592523

The security and performance of a microservicebased IoT platform rank among the top significant factors impacting the IoT clients within the network. It is also the case that the energy consumption of such a network has become a critical topic and is greatly under scrutiny. Therefore, it is necessary to design the network to protect against cyberattacks and keep energy consumption at the lowest possible level while maintaining higher system performance. A new Holochain architecture for IoT security is proposed in this paper. A Blockchain network memory usage and energy consumption for IoT data transmission are compared side by side with a Holochain-based IoT-microservice platform. The obtained results demonstrate that the proposed Holochain framework, when the network traffic is over 300 calls, achieves over 60% less energy consumption, and 50% more performance which proves better scalability than the Blockchain network.  © 2024 IEEE.

## W3A12 · `DFIU7C5L`

- **Título:** BMP: Toward a Broker-less and Microservice Platform for Internet of Thing
- **Año:** 2022
- **Autores:** L.N.T. Thanh; K.L. Quoc; T.A. Nguyen; H.H. Luong; H.K. Vo; T.D. Anh; H.N.V. Khang; K.N.H. Tuan; H.L. Van; N.H. Huu; K.T. Dang; K.H. Gia
- **DOI:** 10.14569/IJACSA.2022.0130496

The Internet of Things (IoT), currently, is one of the most interesting technology trends. IoT is the foundation and driving force for the development of other scientific fields based on its ability to connect things and the huge amount of data it collects. The IoT Platform is considered the backbone of every IoT architecture that not only allows the transfer of data between user and device but also the feed of high-level applications such as big data or deep learning. As a result, the optimal design of the IoT Platform is a very important issue, which should be carefully considered in many aspects. Although the IoT is applied in multiple domains, there are three indispensable features including (a) data collections, (b) devices and users management, and (c) remote device control. These functions usually come with some requirements, for example, security, high-speed transmission, low energy consumption, reliable data exchange, and scalable systems. In this paper, we propose the IoT Platform,called BMP (Broker-less and Microservice Platform) designed according to microservice and broker-less architecture combined with gRPC protocol to meet the requirements of the three features mentioned above. Our IoT Platform addresses five issues: (1) address the limited processing capacity of devices, (2) reduce energy consumption, (3) speed up transmission rate and enhance the accuracy of the data exchange, (4) improve security mechanisms, and (5) improve the scalability of the system. Moreover, we describe the evaluation to prove the effectiveness of the BMP (i.e., proof-of-concept) in three scenarios. Finally, a source code of the BMP is publicized on the GitHub repository to engage further reproducibility and improvement. © 2022. All Rights Reserved.

## W3A13 · `DFWVBM99`

- **Título:** ECO-TrackDrive: a tracking system for energy-efficient driving
- **Año:** 2021
- **Autores:** S. Ben-Aoun; M. Belguidoum; A. Hadj-Kacem; Bouanaka C.; Lacheheub M.N.; Belguidoum M.; Belala F.; Jmaiel M.; Kacem A.H.; Rodriguez I.B.; Kallel S.
- **DOI:** no reportado

Driving habits have a crucial role in road safety. They contribute significantly to the emissions of greenhouse gases and other air pollutants. Several studies have been conducted to provide possible solutions, including systems and mobile apps. Researchers have developed several systems for eco-driving and proposed new strategies to improve driving behaviour. However, there is still a lack of such systems to be scrutinized and exploited on the ground, particularly in the Maghreb, to improve real-time eco-driving. This paper presents ECO-TrackDrive; a driver-oriented mobile application. The Proposed approach is based on an IoT design methodology extended with the microservice-based architecture. the requirement specification is based on the modelling language SysML which is very suitable for IoT applications. The paper aims at improving the driver’s behaviour, reduce CO2 emissions and save energy. This study intends to achieve the goal without distracting drivers from safe driving. © 2022 Copyright for this paper by its authors.

## W3A14 · `DT6X6WL4`

- **Título:** Energy Consumption Management System for Smart Cities Using IoT Cloud
- **Año:** 2023
- **Autores:** R.V.K. Bevara
- **DOI:** 10.1007/978-3-030-97940-9_194

Smart cities are development of urban areas integrating the Internet of Things (IoT) and information and communications technology (ICT) to manage the city assets. Although we have better approaches to utilizing the resources for integrating the technologies, we also need to look for the source of energy and its utilization. All the architecture will be built using technology, but the powerhouse source generates the units that technology will run on, and it is important to conserve the least energy. So energy management is also important because electric energy is generated from nonrenewable resources. In this chapter, we will be proposing an Energy Consumption Management System (ECMS-ICloud) with high-end technologies including IoT and Cloud. So, we will be using the same technology that we are integrating to build smart cities in the urban area, to optimize the usage of the renewable source of energy consumption. This engineering idea is to use cutting-edge technologies to generate advice to the consumers regarding the optimization of the consumption of energy by bringing awareness about energy utilization. © Springer Nature Switzerland AG 2023.

## W3A15 · `DUEP8RSF`

- **Título:** Towards Sustainable Computing: Exploring Energy Consumption Efficiency of Alternative Configurations and Workloads in an Open Source Messaging System
- **Año:** 2025
- **Autores:** M. Voreakou; G. Kousiouris; M. Nikolaidou
- **DOI:** 10.1109/SoSE66311.2025.11083800

Energy consumption in current large scale computing infrastructures is becoming a critical issue, especially with the growing demand for centralized systems such as cloud environments. With the advancement of microservice architectures and the Internet of Things, messaging systems have become an integral and mainstream part of modern computing infrastructures, carrying out significant workload in a majority of applications. In this paper, we describe an experimental process to explore energy-based benchmarking for RabbitMQ, one of the main open source messaging frameworks. The involved system is described, as well as required components, and setup scenarios, involving different workloads and configurations among the tests as well as messaging system use cases. Alternative architectures are investigated and compared from an energy consumption point of view, for different message rates and consumer numbers. Differences in architectural selection have been quantified and can lead to up to 31% reduction in power consumption. The resulting dataset is made publicly available and can thus prove helpful for architectures' comparison, energy-based cost modeling, and beyond. © 2025 IEEE.

## W3A16 · `DZRLESWE`

- **Título:** Autonomous Resource Management in Microservice Systems via Reinforcement Learning
- **Año:** 2025
- **Autores:** Y. Zou; N. Qi; Y. Deng; Z. Xue; M. Gong; W. Zhang
- **DOI:** 10.1109/CISAT66811.2025.11181794

This paper proposes a reinforcement learning-based method for microservice resource scheduling and optimization, aiming to address issues such as uneven resource allocation, high latency, and insufficient throughput in traditional microservice architectures. In microservice systems, as the number of services and the load increase, efficiently scheduling and allocating resources such as computing power, memory, and storage becomes a critical research challenge. To address this, the paper employs an intelligent scheduling algorithm based on reinforcement learning. Through the interaction between the agent and the environment, the resource allocation strategy is continuously optimized. In the experiments, the paper considers different resource conditions and load scenarios, evaluating the proposed method across multiple dimensions, including response time, throughput, resource utilization, and cost efficiency. The experimental results show that the reinforcement learning-based scheduling method significantly improves system response speed and throughput under low load and high concurrency conditions, while also optimizing resource utilization and reducing energy consumption. Under multi-dimensional resource conditions, the proposed method can consider multiple objectives and achieve optimized resource scheduling. Compared to traditional static resource allocation methods, the reinforcement learning model demonstrates stronger adaptability and optimization capability. It can adjust resource allocation strategies in real time, thereby maintaining good system performance in dynamically changing load and resource environments. In summary, the reinforcement learning-based microservice resource scheduling and optimization method proposed in this paper offers an efficient and flexible solution. It provides effective support for improving the overall performance and reliability of microservice architectures.  © 2025 IEEE.

## W3A17 · `E9MP6ZFZ`

- **Título:** Design of a microservices-based architecture for residential energy efficiency monitoring
- **Año:** 2024
- **Autores:** I. Nuñez; C. Rovetto; E. Cruz; A. Smolarz; D. Concepcion; E.E. Cano
- **DOI:** 10.24425/ijet.2024.152511

With the significant advancement of electrical infrastructure in the context of smart buildings and smart homes, the need arises to overcome the limitations of the traditional energy efficiency control system based on service-oriented architecture (SOA). To address these challenges, this study proposes a distributed architecture based on microservices, with the main objective of improving the performance and stability of these systems. This proposal seeks to enable end users to effectively monitor and control their electrical devices while effectively integrating them into a wide network of power systems. The proposed architecture relies on a series of cloud services that enable better performance and control in energy efficiency management, highlighting key features of microservices such as fault tolerance, performance, and scalability. Using a structural methodology centered on preexisting components and an iterative approach, a versatile and scalable architecture was designed that addresses current challenges in energy efficiency management. The results show a significant impact on key performance indicators such as demand response, energy savings, and power quality, highlighting the resilience and scalability of the proposed architecture. The conclusions highlight the importance of energy efficiency in reducing the environmental impact and costs associated with electric power, suggesting future improvements in data access and the implementation of advanced machine learning algorithms. © The Author(s).

## W3A18 · `EBL2KTZF`

- **Título:** Analysis of Service Based Architecture to seek Energy Savings in 5G and beyond Networks
- **Año:** 2024
- **Autores:** A. Lachhwani; N. Sahayam
- **DOI:** 10.1109/ICIICS63763.2024.10859963

The requirement of sustainable development is growing exponentially. This has created a need for integrating sustainability in Mobile Communication Network. Due to high percentile, energy-saving efforts are majorly focused on Radio Access Network. However there are significant opportunities to reduce energy consumption in the Core Network. With the adoption of Service-Based Architecture (SBA) in 5G Core Network, not all services are utilized simultaneously. The network services continue to draw power despite being in an idle state. This creates a need for energy savings in the network. The aim of this paper is to analyze the SBA of the Core Network to increase the efficiency of the network by dynamically deactivating the services which are idle for a long duration. Results shows 0.6-31% Energy Saving under different scenarios compared to current NF based Energy Saving. Furthermore, we present scenarios where the proposed strategy could be more beneficial. © 2024 IEEE.

## W3A19 · `EC8TQC9G`

- **Título:** Adaptive Cloud-Native Architectures for Scalable and Energy-Efficient Smart Manufacturing Systems
- **Año:** 2026
- **Autores:** K. Redouane; S.A.B. Raju; R.V. Vegesna; K. Veernapu; R. Borkhade; D.R. Prabhu
- **DOI:** 10.1109/IMED68921.2026.11484430

The paper is a proposal of an adaptive cloud-native architecture on scalable and energy-efficient smart manufacturing systems. The developed solution combines containerized microservices, edge-cloud integration, and machine learning-inspired workload prediction to dynamically match the computational resources to dynamic manufacturing requirements. Power-efficient orchestration mechanism reduces power consumption without compromising on the latency and throughput. Experimental testing on realistic manufacturing workloads depicts that there are major gains in terms of energy efficiency, reduction in latency, improved throughput, and adherence to SLA in comparison to the state-of-the-art and reactive cloud strategies. The findings affirm that smart, dynamic cloud-native applications offer a valid and sustainable platform to the future intelligent manufacturing space. © 2026 IEEE.

## W3A20 · `ECSMMQ6N`

- **Título:** Edge Artificial Intelligence for Real-Time Decision Making using NVIDIA Jetson Orin, Google Coral Edge TPU and 6G for Privacy and Scalability
- **Año:** 2025
- **Autores:** J.V. Anchitaalagammai; S. Kavitha; R. Buurvidha; T.S. Santhiya; M.D. Roopa; S.S. Sankari
- **DOI:** 10.1109/ICVADV63329.2025.10960953

Edge AI or Edge Artificial Intelligence is the provision of AI within edge devices itself without needing a connection to the cloud. AI gets better with more information and time, and so a lot of AI models 'live in the cloud.' However, AI made Edge devices is more smarter by deploying models onboard. There are several factors like NVIDIA's Jetson Orin, Google's Coral Edge TPU, and Qualcomm's AI optimized Snapdragon platforms, which has accelerated the adoption of Edge AI and made these onboard Edge devices with modests resources, robust processing capabilities. Experts anticipate that the advent of 6G technology will further expand speeds, making it possible to utilize augmented (AR) and virtual (VR) reality as well as the Internet of Things (IoT). Privacy of the end user is still safeguarded through federated and differential learning which enables intelligent distribution while data is kept close to the source. The concept of optimization techniques such as quantization, pruning, and NAS are resources that help in considerations for deploying AI models at the Edge as highlighted in the literature. Containerization and microservices also provide a great ecosystem for Edge AI deployments supported by Docker, Kubernetes and KubeEdge which provide scalable infrastructure. Evaluations conducted on various use cases rangingfrom predictive maintenance of industrial IoT[l], real- time health monitoring as well as autonomous systems, show the performance of these models to improve in terms of model accuracy, inference computation as well as energy efficiency through the enhanced methodologies. The recent advancements in hardware and software capabilities have placed Edge AI as a preferred option for many applications that have strict latency requirements in addition to needing to make real time decisions. Edge AI is set to revolutionize industries likehealth care, smart cities, industrial automation despite hitches like data unification and barrier from privacylaws. Further studies is suggested to improve on energy management, security measures and reduce barriers to interoperability so as to optimize the chancesof Edge AI in many applications.  © 2025 IEEE.

## W3A21 · `EFV85Q5F`

- **Título:** Scheduling Latency-Sensitive Tasks in the Cloud Continuum with Hierarchical Reinforcement Learning
- **Año:** 2025
- **Autores:** D. Monaco; A. Sacco; C. Casetti; G. Marchetto; Zuckerman D.; Ulema M.; Limam N.; Kim Y.-T.; Granville L.Z.; Fulber-Garcia V.
- **DOI:** 10.1109/NOMS57970.2025.11073729

Service orchestrators such as Kubernetes are widely employed to automate the handling and scheduling of workloads, which involves determining the most suitable physical node on which to start a new task. The expanding application of Machine Learning (ML) algorithms, and in particular Reinforcement Learning (RL), opens up new development opportunities to make runtime decisions that can account for multiple metrics and varying network conditions. However, current RL-based solutions are unable to fit the growing complexity of distributed applications and infrastructure, characterized by a more heterogeneous resource continuum and the increasing need to minimize energy consumption while satisfying tasks' requirements. To fill this gap, we propose RL-ICE as an innovative scheduler that can work in such a cloud continuum by leveraging a multi-cluster and hierarchical RL to satisfy both user Quality of Experience (QoE) metrics and tenant's costs. We test RL-ICE in a simulated large-scale environment and in a real-world Kubernetes setup. In both scenarios, our solution effectively balances user-perceived latency, energy consumption, and deployment costs. Additionally, RL-ICE can dynamically respond to network failures by migrating microservices to maintain efficient management of resources.  © 2025 IEEE.

## W3A22 · `EK2P5EXC`

- **Título:** Sustainable Cloud Migration: An Analysis of Environmental Impacts and Strategic Optimizations
- **Año:** 2025
- **Autores:** F. Olariu; D. Haivas; L. Alboaie; Chen Y.-W.; Howlett R.J.; Howlett R.J.; Jain L.C.; Jain L.C.; Flearmoy J.
- **DOI:** 10.1016/j.procs.2025.09.461

This paper explores the sustainability implications of transitioning from on-premises infrastructure to cloud-based solutions. The research addresses the increasing importance of environmental sustainability in the rapidly growing cloud computing domain. Motivated by the desire to balance technological advancement with ecological responsibility, the study provides a comprehensive overview of cloud migration's environmental impact. It assesses this transition through the lens of energy consumption, resource utilization, and carbon emissions, uncovering the "green footprint" accompanying such changes. Key findings reveal that cloud providers are making significant strides towards sustainability goals, including aspirations for 100% renewable energy and carbon neutrality. In addition to these provider-level efforts, user adoption of best practices such as right-sizing resources, limiting test environments, and adhering to optimized coding practices can further enhance the environmental benefits. Using the CodeCarbon tool, we focused on illustrating that design and architectural optimizations at the application level can lead to up to 99% emission reductions. Code-level improvements, including algorithmic efficiency and strategic use of programming languages and libraries, can yield further decreases between 88% and 99%. Moreover, database-focused strategies like indexing and the choice of database type (NoSQL vs. SQL) can lead to emission reductions of up to 92%. Additionally, the decision between monolithic and microservice architectures has significant ramifications for carbon output, depending on the context of their deployment. This study presents actionable recommendations for cloud users to maintain a minimal carbon footprint during migration activities. It underscores the importance of selecting appropriate cloud infrastructures and resources and aligning them with specific application requirements to maximize operational and environmental efficiency. Through meticulous research and extensive experimentation, the thesis contributes valuable insights toward achieving a more sustainable integration of cloud technologies. © 2025 Elsevier B.V.. All rights reserved.

## W3A23 · `ELVQTS3A`

- **Título:** Sales Management for Compute Resources in Decentralized Edge Computing Platforms
- **Año:** 2025
- **Autores:** A. Muslim; S. Recker
- **DOI:** 10.1109/EdgeCom66327.2025.00023

The trading of compute and network resources is gaining momentum with the rise of decentralized physical infrastructure networks (DePINs). These networks enable independent providers to offer distributed resources to cloud services and applications. By utilizing resources closer to end users or powered by renewable energy, such trading can reduce service latency and lower the carbon footprint of compute workloads. A key challenge for providers of resources is to efficiently manage mixed workloads of different tenants with varying performance sensitivities. Co-locating such workloads can improve resource utilization but also introduces contention for compute resources, potentially degrading the performance of latency-critical applications. As a consequence, providers need to assess the workload of the current set of tenants and identify the resource capacity that can be leased to potential new tenants without jeopardizing the quality of service for either the existing or the new tenants. We propose a combination of latency-aware resource scheduling and impact prediction for additional workload as a solution to quantify the capacity for lease. Our approach focuses on compute resources and includes a controller that monitors CPU pressure using the Linux-based Pressure Stall Information (PSI) metric. The system dynamically reallocates CPU resources from best-effort to latency-critical tasks to maintain service guarantees. A prediction module estimates how much compute capacity can be safely offered to the marketplace without impacting the performance of existing workloads. The prediction is based on current usage metrics and historical PSI trends. Both the controller and predictor modules are implemented on a standard Kubernetes platform and are validated using emulated microservice application workloads of different tenant sets. ©2025 IEEE.

## W3A24 · `ELY9YAAQ`

- **Título:** Studying the end-to-end performance, energy consumption and carbon footprint of fog applications
- **Año:** 2024
- **Autores:** C. Courageux-Sudan; A.-C. Orgerie; M. Quinson
- **DOI:** 10.1109/ISCC61673.2024.10733735

The deployment of applications closer to end-users through fog computing has shown promise in improving network communication times and reducing contention. However, the use of fog applications such as microservices necessitates intricate network interactions among heterogeneous devices. Consequently, understanding the impact of different application and infrastructure parameters on performance becomes crucial. Current literature either offers end-to-end models that lack granularity and validation or fine-grained models that only consider a portion of the infrastructure. Our research first compares experimentally the accuracy of the existing integrated frameworks. We then combine one of these tools with a collection of validated models to obtain comprehensive metrics regarding microservice applications operating in the fog. Through a use-case, we demonstrate the effectiveness of our approach in investigating fog environments, from examining application latencies to greenhouse gas emissions.  © 2024 IEEE.

## W3A25 · `ETCED4GD`

- **Título:** OptiFog: A Framework to Optimize the Placement of Microservices in Fog Scenarios
- **Año:** 2026
- **Autores:** C. Canali; G.D. Modica; F. Faenza; L. Foschini; R. Lancellotti; D. Scotece
- **DOI:** 10.1109/TNSM.2025.3648449

The Fog computing paradigm makes use of dispersed, diverse, and resource-limited devices located at the network edge to effectively implement Internet of Things (IoT) application services that demand low latency and substantial bandwidth. At the same time, the adoption of microservice-based architectures in the IoT domain is on the rise due to their ability to align with the swift evolution and deployment demands of highly dynamic IoT applications and to elastically scale to fulfill load demands. In complex environments like Fog federations, characterized by highly heterogeneous computing and networking resources, the effective allocation of microservices to available nodes, while ensuring compliance with required Quality of Service (QoS) constraints, represents a significant challenge. In this paper, we present the design and implementation of OptiFog, a comprehensive framework that enables users to model, simulate, and validate microservice placement solutions within a realistic testbed environment. Compared to state-of-the-art approaches, OptiFog offers developers a controlled environment for experimenting with placement solutions while providing the assurance that the resulting deployments will meet the targeted QoS requirements in real-world scenarios, specifically in terms of service execution time and energy consumption of Fog nodes. To demonstrate the feasibility of the proposed approach, we implemented and evaluated a representative use case, involving both sub-optimal and optimal microservice placement, and utilizing real-world microservices drawn from the IoT domain. © 2004-2012 IEEE.

## W3A26 · `EWX7IA5H`

- **Título:** Optimizing edge microservices deployment and routing for smart city IoT using the soft actor-critic algorithm
- **Año:** 2026
- **Autores:** H. Yang; X. Zhang; Z. Li; Y. Chen; L. Chen; X. Kou
- **DOI:** 10.1007/s11235-026-01437-9

In the context of smart cities Internet of Things (IoT), enabling resilient and real-time urban services, such as intelligent transportation and public safety monitoring, depends on scalable data handling at the network edge. These services are increasingly developed using microservice architectures deployed within Mobile Edge Computing (MEC) environments. However, efficiently orchestrating these microservices to process vast streams of urban data under multiple real-world constraints is a critical challenge. Existing research often overlooks practical constraints like the energy consumption of edge nodes and service reliability, which are vital for sustainable and trustworthy urban operations. Existing microservice orchestration approaches in Mobile Edge Computing mainly focus on latency optimization, while energy consumption and service reliability are often insufficiently considered as strict constraints. This paper addresses the microservice orchestration problem to enable smart city applications. We construct a novel joint optimization model that, beyond traditional resource limits, introduces a total system energy consumption cap and an end-to-end service reliability floor as hard constraints, directly reflecting the operational demands of urban services. For latency analysis, crucial for real-time data processing, we employ Jackson’s open queuing network theory to accurately model request flows. To solve this complex multi-constraint optimization problem, we propose a solution based on the Soft Actor-Critic (SAC) deep reinforcement learning algorithm. By maximizing policy entropy, our method enhances exploration to find stable and efficient deployment and routing strategies within the complex solution space. We have designed a state space, action space, and a composite reward function tailored to guide the agent toward minimizing latency while satisfying all urban service requirements. Simulation results demonstrate that our proposed method significantly reduces response latency while strictly adhering to energy and reliability constraints, ensuring the scalable and robust enablement of smart city. © The Author(s), under exclusive licence to Springer Science+Business Media, LLC, part of Springer Nature 2026.

## W3A27 · `F7QU7NSA`

- **Título:** GIRP: Energy-Efficient QoS-Oriented Microservice Resource Provisioning via Multi-Objective Multi-Task Reinforcement Learning
- **Año:** 2025
- **Autores:** H. Yuan; T. Wang; M. Fu; Y. Shi
- **DOI:** 10.1109/TMC.2025.3547339

Microservice architecture has revolutionized web service development by facilitating loosely coupled and independently developable components distributed as containers or virtual machines. While existing studies emphasize end-to-end latency, this paper investigates energy-efficient quality-of-service (QoS)-oriented microservice provisioning, focusing on both QoS satisfaction and power consumption (PC) conservation. We propose the Green and Intelligent Resource Provision (GIRP) architecture, integrating a data-driven energy-latency-aware resource allocation and scheduling manager to balance latency and PC. To reconcile the trade-offs involved, a dual-objective optimization problem is formulated to minimize latency and energy use by selecting proper servers, allocating CPU cores, and determining service replicas. To address challenges with discrete variables, dual objectives, and implicit mappings, we leverage a model-free deep deterministic policy gradient-based reinforcement learning algorithm. Specifically, we develop a multi-task agent via the Multi-gate Mixture-of-Experts model to simultaneously make two separate actions regarding CPU core numbers and service replica numbers, followed by a single-task agent to determine service scheduling. Extensive experiments on the DeathStarBenchmark testbed validate GIRP’s effectiveness, demonstrating approximately 52% resource savings and a 43% reduction in PC compared to leading methods like Sinan, Firm, and heuristic-based algorithms. These results highlight GIRP’s capability to optimize microservice orchestration by balancing end-to-end latency and power efficiency. © 2002-2012 IEEE.

## W3A28 · `F9QHXC33`

- **Título:** Energy-Aware Service Mesh Deployment and Online Request Routing in Edge: A Hierarchical Deep Reinforcement Learning Approach
- **Año:** 2026
- **Autores:** Y. Hu; J. Hu; Y. Yang; M. Hu; K. Peng; T. Zheng; C. Cai; Z. Xiong
- **DOI:** 10.1109/TMC.2026.3674203

Service meshes built upon ubiquitous microservice architectures, as an emerging paradigm, promise to enhance the flexibility, scalability, and portability of energy-consuming and latency-sensitive applications in edge with limited resources. However, due to intricate microservice dependencies, service multiplexing, and parallel distributed instances, microservice deployment and request routing are highly interdependent. To reduce response latency and energy consumption, such collaborative optimization for efficient service mesh orchestration is necessary, but significantly challenging. Besides, strict service level objective (SLO) requirements and fine-grained latency analysis with multi-nest routing further impose great difficulties to online orchestration. When considering multi-instance modeling and multi-hop data communications for numerous microservices, the difficulty is extremely amplified. Nevertheless, most prevailing work failed to design sophisticate models and methods for addressing the above difficulties, and ignored the inherent transmission energy consumption for highly-concurrent multi-hop data interactions. Therefore, this paper investigates the energy-aware service mesh deployment and online request routing in edge. First, we establish a multi-instance queuing network model to accurately analyze the end-to-end response latency with complicated dependencies and multi-hop communications, and optimize energy consumption in a fine-grained manner. Then, to boost the overall performance, we design an efficient multi-dimensional hierarchical deep reinforcement learning algorithm, which enables edges and service instances to cooperate with each other to handle massively concurrent requests. Besides, we propose an energy-aware proactive autoscaling algorithm to carefully adapt to exceedingly dynamic scenarios. Finally, extensive experiments are performed to show our superior performance compared to other baselines.  © 2026 IEEE.

## W3A29 · `FAVG79I3`

- **Título:** Infrastructure design and application of pump-IoT
- **Año:** 2026
- **Autores:** Y. Li; W. Jing; W. Zhao; R. Zhang; Z. Wang; J. Zhang
- **DOI:** 10.3969/j.issn.1674-8530.24.0028

The design and implementation of an industrial IoT platform called pump-IoT (pump internet of things) to achieve intelligent status monitoring, fault diagnosis, and energy efficiency management for pump equipment. This platform integrates intelligent gateways, cloud storage, cloud computing, big data analytics, and artificial intelligence technologies to construct and continuously optimize digital models of pump equipment, thereby enabling real-time perception and intelligent judgment of operational conditions. In terms of methodology, the system collects multi-source operational data through a distributed sensor network, processes massive datasets via cloud computing resources for cleaning, integration, and storage massive amounts of data, and then employs machine learning algorithms for feature extraction, pattern recognition, and anomaly detection. It can support equipment health status assessment, fault type identification, and prediction of core component remaining lifespans. The platform has a scalable architecture that can adapt to various sizes and types of pump systems, and it can also effectively realize online monitoring, refined energy management, and predictive maintenance. It significantly improves equipment operation reliability and maintenance efficiency, and reduces unplanned downtime and energy consumption. The pump networking platform provides a complete intelligent solution for pump equipment management, which has significant value in improving overall operational efficiency and resource utilization rate. It is suitable for various application scenarios such as smart water management and industrial pump stations, and has good promotion prospects. © 2026, Editorial Department of Journal of Drainage and Irrigation Machinery Engineering.

## W3A30 · `FCAPIAAX`

- **Título:** Microservice Autoscaling With Fine-Grained DVFS in Dynamic Multi-Edge Collaboration via Deep Reinforcement Learning
- **Año:** 2026
- **Autores:** B. Xu; R. Zou; J. Nie; Z. Yao; Y. Hu; H. Wen; M. Hu; K. Peng
- **DOI:** 10.1109/TNSE.2026.3691933

Microservice architecture has become the mainstream approach for low-latency and robust edge scenarios. In practice, service demands exhibit high temporal variability and concurrency, making efficient autoscaling significantly critical. However, existing research on autoscaling adopts coarse-grained service models that treat instance adjustment and request routing in isolation. This simplification neglects the intricate interdependencies among services, thus undermining the efficacy of autoscaling. In addition, many current autoscaling models do not simultaneously account for autoscaling and dynamic voltage and frequency scaling (DVFS), making it difficult to achieve an effective balance between performance and energy consumption. To overcome these challenges, this paper proposes an autoscaling algorithm that synergistically combines deep reinforcement learning with DVFS. First, we build a multi-instance performance model grounded in queuing theory, formulating microservice autoscaling as an optimization that minimizes both latency and energy consumption. Second, we present the Reinforcement Learning and DVFS Joint Optimization Autoscaling Algorithm (RLDA), which observes system state changes and scales microservice instances in real time while jointly optimizing DVFS. Third, to balance latency and energy consumption, we design the Latency-Constrained Greedy Frequency Scaling Algorithm (LGFS), which adjusts server operating voltage based on deployment scheme. Extensive simulation results demonstrate that under the Twitter traffic pattern, our algorithm achieves comprehensive performance improvements in energy consumption and latency of 37%, 25%, and 29% compared to DRL, ProScale, and PPA, respectively. Under the World Cup traffic pattern, the gains are 33%, 28%, and 23%, respectively. © 2013 IEEE.

## W3A31 · `FEMF96ZV`

- **Título:** Development of microservices with machine learning algorithms for natural ventilation control in smart buildings
- **Año:** 2026
- **Autores:** W. Zhang; L. Norford; W. Wu
- **DOI:** 10.1016/j.buildenv.2026.114420

Smart buildings often struggle with the automatic control of complex heating, ventilation, and air conditioning systems, especially natural ventilation control. This paper introduces a novel microservices architecture to enable machine learning (ML) algorithms for natural ventilation control experiments in smart buildings. Implemented and evaluated in a three-story smart building in Cambridge, MA, from 2019 to 2021, the architecture incorporates a Python-based IoT network API and a Weather Forecast API. Experimental research demonstrated that predictive and reinforcement learning algorithms effectively controlled natural ventilation, optimizing CO2 levels (800–900 ppm) and indoor air temperature (below 26 °C). Additionally, augmented TABS control, leveraging solar radiation prediction, successfully prevented overheating and saved heating energy. This study highlights the critical importance of microservices architecture in transforming complex building systems into scalable, resilient IoT frameworks for control research, enabling advanced ML for more climate-responsive and energy-efficient buildings. © 2026 The Author(s)

## W3A32 · `FM7S9TGX`

- **Título:** MAGI: A Low-Cost IoT Architecture for Distributed AIS-Based Vessel Monitoring and Maritime Emissions Assessment in Panama
- **Año:** 2025
- **Autores:** M. Hidalgo-Rodriguez; E. Cruz; C. Pinzon-Acosta; F. Gonzalez-Olivardia; J.C. Rangel
- **DOI:** 10.3390/asi8060177

Real-time vessel tracking and environmental assessment in developing regions face significant challenges due to the high cost and proprietary constraints of commercial Automatic Identification System (AIS) services. We introduce MAGI, an open-source, low-cost, IoT-distributed architecture that integrates Orange Pi 5 edge nodes with software-defined radio (SDR) AIS receivers and containerized microservices to capture, preprocess, and stream AIS messages. During a ten-day field campaign in Panama, our decentralized deployment processed over 500,000 AIS transmissions, achieving 99% uptime and delivering vessel position and speed updates with sub-second latency. Based on the collected data, we also evaluated system scalability, energy consumption, and per node cost, demonstrating that a complete coastal network can be deployed for under USD 1200 per site. These results confirm that MAGI is a scalable, secure, and affordable IoT solution for AIS-based vessel tracking and environmental monitoring in resource-constrained settings. © 2025 by the authors.

## W3A33 · `FP4498N3`

- **Título:** Comparison of zero downtime based deployment techniques in public cloud infrastructure
- **Año:** 2020
- **Autores:** C.K. Rudrabhatla
- **DOI:** 10.1109/I-SMAC49090.2020.9243605

The ever-metamorphosing nature of modern businesses demand changes to be rapidly deployed to the production environments without causing any major outages. Cloud computing in conjunction with containerization and orchestration technologies has undoubtedly contributed to the development and proliferation of quicker and light weight deployment strategies. Of late, Micro service architecture (MSA) has become the de-facto standard for building such lightweight containers, which made the deployments even quicker. Though public cloud technologies and MSA based containers helped in rapid deployments, continuous deployment with zero downtime is not something which comes out of the box. It needs the implementation of Blue Green (BG) deployment techniques to achieve the zero downtime with no disruption to end users while applying the patches. But there are multiple ways to implement the BG deployment pattern. This research paper aims to address three things - (i) Explore Blue Green, Canary and Rolling deployment techniques possible in the cloud platforms (ii) Perform a research project, to simulate the BG deployment strategies using DNS routing swap versus Load Balancer swap versus newer image switch techniques(iii) Draw the comparisons and elucidate which deployment strategy is suitable for which scenario. © 2020 IEEE.

## W3A34 · `FQWW8TID`

- **Título:** Containerized Deployment of Microservices in Cloud Computing
- **Año:** 2023
- **Autores:** D. Kumar
- **DOI:** 10.1201/9781003438588-3

Containerization results in the proliferation of several benefits to cloud computing due to its speed, scalability, and security features. Additionally, the growing popularity of containerizing sophisticated applications (such as Netflix, Spotify, and the Times of India) and deploying them over the cloud has aided businesses in the development, testing, management, deployment, and security of their software and applications. This increase in popularity, embarked demand for research in the areas of efficiency and optimization of metrics such as resources (CPU, memory, storage, and network), power consumption, and cost, to make the deployment more feasible and efficient in developing and scaling services of the applications. This work proposed heuristics and PSO-based approach to optimize microservices-to-container placement and container-to-server placement, respectively. The proposed methods efficiently utilize resources and power, thus providing cost efficiency to the deployment and auto-scaling of the microservices of an application. More specifically, dynamic bin packing and Particle-swarm optimization techniques are adopted as optimization algorithms for minimizing resource wastage and power consumption. The proposed algorithms are then compared with state-of-the-art and the results verify the effectiveness of the proposed work. © 2024 selection and editorial matter, Mohammad Sajid, Anil Kumar Sagar, Jagendra Singh, Osamah Ibrahim Khalaf and Mukesh Prasad; individual chapters, the contributors.

## W3A35 · `FSN98HLJ`

- **Título:** Container Technologies in Fog Computing: An Overview of Architectures, Challenges, and Opportunities
- **Año:** 2025
- **Autores:** K.D. Albasheer; D.B. Abdullah; bin Fazalul Rahiman M.H.; bini Mohd Kanafiah S.N.A.; binti Ali H.; Jusman Y.; binti Abdul Nasir A.S.; bin Ismail A.H.
- **DOI:** 10.1109/ICoMMS66553.2025.11200204

The growing number of Internet of Things (IoT) devices has exposed cloud computing's limitations in meeting latency, availability, real-time response, and bandwidth requirements effectively. The emergence of such challenges necessitates the adoption of an alternative, and fog computing appears to be a suitable and effective solution in these cases, as it distributes workloads and processing across multiple local fog devices to mitigate congestion on the cloud. However, achieving seamless integration and collaboration, while maintaining an isolated and secure environment, and ensuring the easy deployment of services between heterogeneous fog devices, is a significant challenge. Container technology addresses these challenges, offering rapid startup and deployment, as well as an isolated and easy-to-use system for running applications and microservices. This paper provides an overview of containers and their use in fog computing. The question 'Why containers for fog computing?' is addressed and answered by giving background on fog computing concepts, containers, fog architectures, and the challenges associated with using containers. Research paths include the development of lightweight orchestration frameworks, container-based fog computing security, energy efficiency, and real-time container migration.  © 2025 IEEE.

## W3A36 · `G2DHAWJD`

- **Título:** An Integrated Lifecycle-Management Pipeline for UAV-Augmented Smart Parking Surveillance Across the Cloud–Edge–End Continuum
- **Año:** 2026
- **Autores:** A. Kadouma; A. Meliani; Q. Li; A.K. Shukla; M. Elmusrati
- **DOI:** 10.1109/ACCESS.2026.3725528

The proliferation of unmanned aerial vehicles (UAVs) and Internet of Things (IoT) devices in urban monitoring creates a need for automated management of heterogeneous distributed computing environments. This paper presents the design, implementation, and experimental validation of a UAV-augmented smart parking surveillance system deployed across a cloud, edge, and end/far-edge computing continuum. The contribution is an integrated lifecycle-management pipeline—rather than a new standalone algorithm—in which an Ontology Semantic Reasoner (OSR) captures application intent and deployment constraints, a lifecycle manager (LiSO) deploys the microservices across cloud, edge, and end/far-edge clusters, a software-defined wide-area network (SD-WAN) controller manages runtime connectivity, and a forecasting-assisted policy maintains service continuity during UAV-triggered service hand-offs. The pipeline is evaluated on a real multi-site testbed spanning IONOS cloud in Germany and EURECOM edge/far-edge infrastructure in France. Deploying deep-learning inference at the far edge reduces total network traffic by at least 82% relative to cloud-centric processing. SD-WAN-based dynamic path selection increases video-analytics throughput from 53.7 to 114.9 frames per second (FPS), a gain of 61.2 FPS, relative to a single static path. A checkpointer operator integrated with LiSO characterizes stateful-migration saving and restoration overhead across state sizes of 10–500 MB and up to five concurrent instances, and the downtime and total migration time are reported across seven heterogeneous migration scenarios. To assess the energy effect of onboard inference, a Jetson-based power-consumption experiment was conducted using a 10-minute idle window and a 20-minute active DeepStream detection window. The active workload increased board input power from 5.307 W to 6.137 W on average, an increment of 0.830 W or 15.6%, indicating that migrating the workload away from the UAV-class node reduces compute-side energy demand. A fine-tuned time-series forecasting model with a tunable sensitivity parameter \alpha drives proactive migration. The results provide experimental evidence for forecasting-assisted, descriptor-driven orchestration in multi-site IoT deployments. © 2013 IEEE.

## W3A37 · `G2EBLZYX`

- **Título:** Topology- and Physical-Aware Multi-Objective Scheduling for Microservice DAGs
- **Año:** 2026
- **Autores:** S. Xu; B. Liang
- **DOI:** 10.1109/ISAEECE70502.2026.11635280

Microservice DAG scheduling in heterogeneous clouds must address the dual challenges of heavy communication loads and high concurrency. Traditional multi-objective evolutionary algorithms often ignore data flow affinity and host memory limits. This oversight can trigger frequent Least Recently Used cache evictions and cascading container cold starts, leading to increased P95 tail latency. To solve these problems, this paper presents a topology- and physical-resource-aware multi-objective Memetic scheduling algorithm (MA-DPSO). The algorithm employs gene-block linkage crossover and an adaptive addressing mechanism to preserve the data flow affinity of workflows. Additionally, it introduces a nonlinear anti-congestion penalty function in the local search phase to reduce node overload risks. Results from multi-scale experiments using DAG workloads derived from Alibaba traces show that the proposed algorithm achieves favorable scalability. In high-concurrency scenarios with 1000 Jobs, MA-DPSO reduces total energy consumption by approximately 47.6% compared to the traditional NSGA-II algorithm, while P95 tail latency and average turnaround time decrease by 43.9% and 41.5%, respectively. These findings demonstrate that the proposed algorithm offers strong convergence stability and non-dominated search capabilities for multi-objective scheduling.  © 2026 IEEE.

## W3A38 · `G34P8ATV`

- **Título:** FSTS Fog-Based Smart Transportation System a Novel Approach: Navigating towards Future of Urban Mobility
- **Año:** 2026
- **Autores:** D. Arora; O. Sharma
- **DOI:** 10.12720/jait.17.3.488-499

The number of lives and possessions lost because of ineffective and dangerous traffic management has risen significantly in recent years. Innovative solutions are required for effective transportation management due to the accelerated urbanisation and rising demands on the transportation infrastructure. We propose a Fog-Based Smart Transportation System (FSTS) that utilizes fog computing to enhance traffic management, environmental monitoring, and road safety. In contrast to traditional centralized cloud solutions, the FSTS combines fog nodes, proxy servers, and cloud servers to facilitate low-latency, energy-efficient, and dynamic execution of data. The proposed framework was validated by iFogSim2, simulating up to 60 fog nodes together with various smart cameras and sensors. A comparison is conducted by utilizing two parameters, namely latency and energy consumption. The results indicated that the FSTS decreases latency by as much as 82% and energy consumption by approximately 75% in comparison to leading methodologies like Scalable Microservices Placement (SMP) and Reliable Resource Allocation and Management (R2AM). These enhancements underscore the system’s capacity to reduce congestion, facilitate real-time accident identification, and optimize energy use. The suggested architecture prioritizes data security and privacy through the integration of encryption and safe communication between fog nodes and the cloud. Therefore, experimental results validate that the proposed FSTS approach outperforms alternatives by reducing latency, energy consumption, and optimized traffic efficiency. © 2026 by the authors.

## W3A39 · `G6924WJS`

- **Título:** A Platform-Based Approach to Implementation of Future Smart Distributed Energy Control Systems
- **Año:** 2020
- **Autores:** S.P. Kovalyov; A.A. Nebera
- **DOI:** 10.1109/SUMMA50634.2020.9280709

Smart distributed energy is a combination of advanced power supply and information technologies that enable reliable and efficient management of circuit segments with distributed energy sources, electric energy storage systems, and controlled load. Smooth operation of such segments requires high level of unification and automation for such procedures as information exchange between participants of management cycles, optimal operation planning for equipment included into physical or virtual groups, clearing of financial transactions, etc. In order to meet such requirements with minimal time and labor, it is proposed to compose and operate applied control systems within the framework of a digital platform. The platform architecture is presented based upon reusable functional microservices, viz. small, loosely connected, and easily modifiable components with an open application program interface, that interact in a unified information environment. Applications that automate various business functions of smart distributed energy control are composed from calls to microservices, adapters of interaction with external systems, and graphical user interface. Algorithms are presented as part of the platform's mathematical means, for automatic modeling and analyzing electrical modes, forecasting load/generation and external technical and economic factors, and solving optimization control problems. Procedures for composing and operating digital twins of smart distributed energy objects over the platform's data bases and streams are described. © 2020 IEEE.

## W3A40 · `G8UK2MG7`

- **Título:** Spanergy: Energy-aware Distributed Tracing for Microservices
- **Año:** 2026
- **Autores:** C.P. Batista; D. Conan; S. Chabridon
- **DOI:** 10.1109/CCGRID68966.2026.00036

Cloud computing is gaining popularity by giving access to seemingly unlimited virtual resources. However, Cloud data centres are built with physical resources and their electricity consumption has been continuously growing over the past decades. Microservices are an important building block of Cloud applications, calling for new solutions to observe their energy consumption. Distributed tracing is widely deployed to diagnose latency and failures in microservice-based applications, yet it does not expose the energy cost of individual end-user requests. Such a gap limits energy-aware debugging, accountability, and control. This paper presents Spanergy, an energy-aware distributed tracing approach that correlates per-microservice power measurements with traces and that attributes measured energy consumption to request segments, i.e. trace spans. We showcase Spanergy with synchronous request chains and asynchronous interactions across microservices. We present a rigorous experimental protocol and statistical analysis plan to quantify overhead and to validate conservation and coverage properties on realistic configurations. Enabling OpenTelemetry tracing increased total experiment energy by 59.1% relative to the uninstrumented baseline, and Spanergy post-processing added 15.2% of the baseline energy. Hence, Spanergy’s incremental energy cost is smaller than the energy overhead of enabling tracing itself, making the approach lightweight in practice. Spanergy also reveals that a non-negligible fraction of request energy comes from spans outside the latency-critical path. These results show that energy-aware tracing is feasible at modest overhead and provides actionable insights for energy-efficient microservices. © 2026 IEEE.

## W3A41 · `GBVDB7HR`

- **Título:** Automatic Migration-Enabled Dynamic Resource Management for Containerized Workload
- **Año:** 2023
- **Autores:** S.A. Khan; M. Abdullah; W. Iqbal; M.A. Butt; F. Bukhari; S.-U. Hassan
- **DOI:** 10.1109/JSYST.2022.3204748

Containerized workloads are gaining traction due to microservices architecture adaptation in many fields, including healthcare, finance, Internet of Things, and smart cities. Modern data centers are containerized to facilitate this growing demand. Most of the existing resource allocation methods for data centers used efficient scheduling algorithms to place the containers using static computing resources. These static resource allocation techniques are not energy efficient and do not help maximize data center utilization. Dynamic resource allocation and a migration-enabled placement method can reduce energy utilization while improving the utilization of the available computing infrastructure. This article presents and evaluates a novel dynamic resource management system that uses active migrations to minimize energy utilization to serve containerized workloads and improve data center utilization. Our approach uses a deep learning method to estimate the job execution time and then employs an unsupervised learning method to identify similar jobs. Similar jobs are placed and migrated to achieve energy efficiency and better utilization of the available data center infrastructure. Our proposed system is evaluated and compared with the existing state-of-the-art baseline methods. The proposed solution reduces the energy consumption from × 1.18 to × 2.35 compared to the baseline methods while maintaining similar performance.  © 2007-2012 IEEE.

## W3A42 · `GCZPZ7LP`

- **Título:** AI-Driven Microservice Identification for Business Process Digital Transformation: A Multi-Dependency Collaborative Clustering Approach
- **Año:** 2026
- **Autores:** M. Daoud; F.E. Assamid; A. Ennouni; M.A. Sabri
- **DOI:** 10.19139/soic-2310-5070-2523

In the era of digital transformation, enterprises are increasingly seeking to modernize their legacy monolithic systems in favor of more agile and modular architectures. Microservices have emerged as a compelling solution, offering scalability, maintainability, and independent deployment. However, the automated extraction of microservices from legacy systems—particularly when documentation is sparse or outdated—remains a complex and unresolved challenge. This paper introduces an AI-powered, multi-view methodology for microservice identification based on business process (BP) models. Unlike traditional approaches that rely on static code analysis or single-view aggregation, our method simultaneously captures and analyzes three critical types of dependencies within business processes: control flow, data exchange, and semantic similarity. Each dependency is modeled separately and processed through a collaborative clustering framework, where AI agents exchange signals to achieve consensus-based service decomposition. Artificial Intelligence plays a dual role in our system: it is used for semantic enrichment—via Natural Language Processing (NLP) and Sentence-BERT embeddings—and for optimizing the clustering strategy through dependency alignment and explainability metrics. A real-world case study on the Bicing bike-sharing system in Barcelona, composed of over 50 business activities, demonstrates the effectiveness and scalability of our approach. Experimental results show that the AI-enhanced model achieves superior clustering performance in terms of cohesion, coupling, and interpretability compared to baseline methods. By integrating AI-driven analytics with business process understanding, our approach provides a robust pathway toward automated, explainable, and domain-aligned microservice extraction—supporting sustainable digital transformation at scale. Copyright © 2026 International Academic Press
