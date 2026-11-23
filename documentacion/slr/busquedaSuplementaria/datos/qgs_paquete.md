# Conjunto de referencia (QGS): cribado de título y resumen de los primarios no cribados en otra vía

Reglas confirmadas. Título y abstract solamente. No usar conocimiento externo ni PDF.

- Incluir solo si el objeto son microservicios y hay un aporte de métrica, táctica o herramienta sobre energía, carbono o un atributo verde.
- Scheduling energético de microservicios en clúster o edge genérico: incluir, clase operacional.
- Si la infraestructura de dominio domina (satélite, UAV, red eléctrica, hogar, almacén, smart city, incendio): excluir CE3, aunque programe microservicios.
- Energía o low power solo como requisito, desafío o beneficio lateral: excluir no-CI4. No pasar a texto completo.
- CE6 solo si el abstract no nombra energía ni carbono.
- El abstract no establece microservicios como objeto: excluir no-CI3. No recodificar como CE3.
- CE4 si el aporte es placement, scheduling u orquestación del continuo edge-fog-cloud sin decisión sobre el diseño del microservicio; un estudio de microservicios que evalúe autoscaling, scale-to-zero o desplazamiento de carga entra como operacional.
- CE5 solo si el aporte es seguridad y se mide su costo energético. Watts de una máquina industrial son CE3.
- CE1 si es un volumen de actas, editorial, carta, nota o resumen sin método.
- Frontera solo si dos códigos siguen siendo honestamente posibles después de aplicar estas reglas.
- Si el registro dice «sin resumen disponible», decidir con el título: frontera si el título permite ambas lecturas.
- Devolver una tabla markdown: id, key, decision, criterion, class, evidence, note. evidence es una frase copiada del abstract (o del título si no hay abstract). key es el DOI o identificador que figura en el registro.
- Criterios completos: `documentacion/protocoloRevisionSistematica.md` §6 y §7. Clases: arquitectónica, mixta, medición, operacional, plataforma, revisión.


Registros: 137.

## Registros

## QG001 · `10.1002/9781119675525.ch7`

- **Título:** Reinforcement Learning for Service Function Chain Allocation in Fog Computing
- **Año:** 2021
- **Autores:** no constan
- **DOI:** 10.1002/9781119675525.ch7

Recently, distributed cloud infrastructures have become a potential business opportunity for most service providers due to the exponential growth of connected devices. The advent of the Internet of Things (IoT) and softwarized networks made centralized cloud systems impractical. In response, Fog Computing (FC) emerged, enabling the deployment of services on computational resources from the cloud up to the edge. However, the adoption of FC concepts is still in its early stages and challenges persist to fully benefit from fog–cloud infrastructures. One of them is known as Service Function Chaining (SFC) where providers benefit from network softwarization to create virtual chains of connected services. Recent research has tackled SFC allocation through theoretical modeling and heuristic algorithms, which often cannot cope with the dynamic behavior of the network. Thus, in this chapter, we explore a subset of machine learning (ML) called Reinforcement Learning (RL) to provide an efficient solution for SFC allocation in FC. The proposed approach learns about the best resource allocation decisions, focused on energy efficiency from a previously presented mixed-integer linear programming (MILP) formulation. Results showed that RL algorithms perform comparably to state-of-the-art ILP-based implementations while offering more scalable solutions. Future research directions and open challenges are discussed.

## QG002 · `10.1007/978-3-030-94822-1_14`

- **Título:** Adaptive Replica Selection in Mobile Edge Environments
- **Año:** 2022
- **Autores:** João Dias; João A. Silva; Hervé Paulino
- **DOI:** 10.1007/978-3-030-94822-1_14

(sin resumen disponible en OpenAlex, Semantic Scholar ni Crossref)

## QG003 · `10.1007/978-3-030-96772-7_22`

- **Título:** Temperature Matrix-Based Data Placement Using Improved Hungarian Algorithm in Edge Computing Environments
- **Año:** 2022
- **Autores:** Yuying Zhao; Pengwei Wang; Hengdi Huang; Zhaohui Zhang
- **DOI:** 10.1007/978-3-030-96772-7_22

(sin resumen disponible en OpenAlex, Semantic Scholar ni Crossref)

## QG004 · `10.1007/978-3-031-20984-0_13`

- **Título:** SCORE: A Resource-Efficient Microservice Orchestration Model Based on Spectral Clustering in Edge Computing
- **Año:** 2022
- **Autores:** Ning Li; Yusong Tan; Xiaochuan Wang; Bao Li; Jun Luo
- **DOI:** 10.1007/978-3-031-20984-0_13

(sin resumen disponible en OpenAlex, Semantic Scholar ni Crossref)

## QG005 · `10.1007/978-3-031-20984-0_38`

- **Título:** GreenFog: A Framework for Sustainable Fog Computing
- **Año:** 2022
- **Autores:** Adel N. Toosi; Chayan Agarwal; Lena Mashayekhy; Sara Kardani Moghaddam; Redowan Mahmud; Zahir Tari
- **DOI:** 10.1007/978-3-031-20984-0_38

(sin resumen disponible en OpenAlex, Semantic Scholar ni Crossref)

## QG006 · `10.1007/978-3-031-63783-4`

- **Título:** Computational Science – ICCS 2024
- **Año:** 2024
- **Autores:** Leonardo Franco; Clélia de Mulatier; Maciej R. Paszyński; Valeria V. Krzhizhanovskaya; Jack J. Dongarra; Peter M. A. Sloot
- **DOI:** 10.1007/978-3-031-63783-4

(sin resumen disponible en OpenAlex, Semantic Scholar ni Crossref)

## QG007 · `10.1007/s10586-023-03985-0`

- **Título:** Imperialist competitive based approach for efficient deployment of IoT services in fog computing
- **Año:** 2023
- **Autores:** Mansoureh Zare; Yasser Elmi Sola; Hesam Hasanpour
- **DOI:** 10.1007/s10586-023-03985-0

(sin resumen disponible en OpenAlex, Semantic Scholar ni Crossref)

## QG008 · `10.1007/s10586-023-04183-8`

- **Título:** A two-tier multi-objective service placement in container-based fog-cloud computing platforms
- **Año:** 2023
- **Autores:** no constan
- **DOI:** 10.1007/s10586-023-04183-8

The utilization of cloud computing in Internet of Things (IoT) applications has become widespread. However, it presents challenges for latency-sensitive scenarios due to data transmission to the centralized cloud structure, which leads to increased network traffic and service delays. To address this, fog computing has emerged as an intermediary layer between the cloud and IoT, ensuring low-latency interactions. A pivotal challenge within the fog computing paradigm is the service placement problem, involving assigning services to appropriate nodes, which is recognized as NP-hard. Recognizing the intricate nature of service placement, this study introduces a multi-objective optimization approach tailored for dynamic service placement within container-based fog computing environments. Considering multiple objectives is imperative due to the complex interplay of performance metrics in fog computing scenarios. A two-tier resource management framework based on Kubernetes is proposed to manage these diverse yet interrelated objectives effectively. The framework harnesses the power of the multi-objective, non-dominated sorting genetic algorithm II (NSGA-II) to reconcile conflicting objectives and facilitate optimal service placement decisions. Incorporating multi-objective optimization enables a comprehensive evaluation of service placement solutions, ensuring a balanced trade-off between latency, cost-efficiency, and energy consumption. Empirical evaluations demonstrate that the proposed method improves cost, average latency time, and energy consumption by 8% to 36% compared to state-of-the-art methods.

## QG009 · `10.1007/s10586-024-04420-8`

- **Título:** Dynamic task offloading for resource allocation and privacy-preserving framework in Kubeedge-based edge computing using machine learning
- **Año:** 2024
- **Autores:** Sadananda Lingayya; Sathyendra Bhat Jodumutt; Sanjay Rangrao Pawar; V. Anoop; Senthil Kumar Chandrasekaran
- **DOI:** 10.1007/s10586-024-04420-8

(sin resumen disponible en OpenAlex, Semantic Scholar ni Crossref)

## QG010 · `10.1007/s10586-024-04870-0`

- **Título:** Joint resource autoscaling and request scheduling for serverless edge computing
- **Año:** 2025
- **Autores:** Armin Choupani; Sadoon Azizi; Mohammad Sadegh Aslanpour
- **DOI:** 10.1007/s10586-024-04870-0

(sin resumen disponible en OpenAlex, Semantic Scholar ni Crossref)

## QG011 · `10.1007/s10723-022-09604-3`

- **Título:** A QoS-Aware IoT Service Placement Mechanism in Fog Computing Based on Open-Source Development Model
- **Año:** 2022
- **Autores:** Defu Zhao; Qunying Zou; Milad Boshkani Zadeh
- **DOI:** 10.1007/s10723-022-09604-3

(sin resumen disponible en OpenAlex, Semantic Scholar ni Crossref)

## QG012 · `10.1007/s10723-024-09782-2`

- **Título:** The Goodness of Nesting Containers in Virtual Machines for Server Consolidation
- **Año:** 2024
- **Autores:** no constan
- **DOI:** 10.1007/s10723-024-09782-2

Virtualization and server consolidation are the technologies that govern today’s data centers, allowing both efficient management at the functionality level as well as at the energy and performance levels. There are two main ways to virtualize either using virtual machines or containers. Both have a series of characteristics and applications, sometimes being not compatible with each other. Not to lose the advantages of each of them, there is a trend to load data centers by nesting containers in virtual machines. Although there are good experiences at a functional level, the performance and energy consumption trade-off of these solutions is not completely clear. Therefore, it is necessary to study how this new trend affects both energy consumption and performance. In this work, we present an experimental study aimed to investigate the behavior of nesting containers in virtual machines while executing CPU-intensive workloads. Our objective is to understand what performance and energy nesting configurations are equivalent or not. In this way, administrators will be able to manage their data centers more efficiently.

## QG013 · `10.1007/s10922-022-09660-w`

- **Título:** Meta-heuristic Based Hybrid Service Placement Strategies for Two-Level Fog Computing Architecture
- **Año:** 2022
- **Autores:** B. V. Natesha; Ram Mohana Reddy Guddeti
- **DOI:** 10.1007/s10922-022-09660-w

(sin resumen disponible en OpenAlex, Semantic Scholar ni Crossref)

## QG014 · `10.1007/s11063-021-10708-2`

- **Título:** Solving the Multi-Objective Problem of IoT Service Placement in Fog Computing Using Cuckoo Search Algorithm
- **Año:** 2022
- **Autores:** Chang Liu; Jin Wang; Zhou Liang; Amin Rezaeipanah
- **DOI:** 10.1007/s11063-021-10708-2

(sin resumen disponible en OpenAlex, Semantic Scholar ni Crossref)

## QG015 · `10.1007/s11227-021-03749-w`

- **Título:** Computation offloading and service allocation in mobile edge computing
- **Año:** 2021
- **Autores:** Chunlin Li; Qianqian Cai; Chaokun Zhang; Bingbin Ma; Youlong Luo
- **DOI:** 10.1007/s11227-021-03749-w

(sin resumen disponible en OpenAlex, Semantic Scholar ni Crossref)

## QG016 · `10.1007/s11227-022-04521-4`

- **Título:** A self-learning approach for proactive resource and service provisioning in fog environment
- **Año:** 2022
- **Autores:** Mohammad Faraji‐Mehmandar; Sam Jabbehdari; Hamid Haj Seyyed Javadi
- **DOI:** 10.1007/s11227-022-04521-4

(sin resumen disponible en OpenAlex, Semantic Scholar ni Crossref)

## QG017 · `10.1007/s11227-023-05271-7`

- **Título:** Energy-aware edge server placement using the improved butterfly optimization algorithm
- **Año:** 2023
- **Autores:** no constan
- **DOI:** 10.1007/s11227-023-05271-7

To improve the quality of services provided to their customers, cloud service providers move some of their resources closer to the users. Proper server placement, considering the volume of service demands in different parts of the network, plays an important role in providing better services to users, more effective use of resources, and reducing the server's energy consumption. However, designing a model that can meet the requirements of both the users and the service providers has received less attention. Most researchers use discrete models to select candidate locations for resource deployment and servers can only be placed in these predefined locations. The proposed method explores the entire search area to find optimal locations for server placement with a continuous approach. To reduce the complexity of the problem and faster convergence in reaching the optimal solution, the resource deployment area is divided into smaller subregions. In the first step of the proposed method, the Butterfly optimization algorithm is used to find the best local locations for resource deployment. To avoid falling into the local optimum and to converge the subregions, the coral reefs optimization algorithm is used. The experiments show that the proposed method can effectively save energy and reduces network latency.

## QG018 · `10.1007/s11227-024-06315-2`

- **Título:** MOTORS: multi-objective task offloading and resource scheduling algorithm for heterogeneous fog-cloud computing scenario
- **Año:** 2024
- **Autores:** no constan
- **DOI:** 10.1007/s11227-024-06315-2

Along with the rising popularity of pay-as-you-go cloud services, many businesses and communities are deploying their business or scientific workflow applications on cloud-based computing platforms. The primary responsibility of cloud service providers is to reduce the monetary cost and execution time of Infrastructure as a Service (IaaS) cloud services. The majority of current solutions for cost and makespan reduction were developed for conventional cloud platforms and are incompatible with heterogeneous computing systems (HCS) having service-based resource management approaches and pricing models. Fog-cloud infrastructures (FCI) have emerged as desirable target areas for workflow automation across several fields of application. In heterogeneous FCI, the execution of workflows involving tasks having different properties might influence the performance in terms of resource usage. The primary goal of this research is to efficiently offload the computational task and optimally schedule the workflow in such diverse computing environment. In this article, we present a novel strategy for building an environment that includes techniques for offloading and scheduling while balancing competing demands from the user and the resource providers. In order to address the issue of uncertainty, our approach incorporates a fuzzy dominance-based task clustering and offloading technique. To construct a suitable execution sequence of tasks that helps to limit the precedence relationship, by preserving dependency constraints among the tasks, a novel algorithm for tasks segmentation is employed. To simplify the problem of the complexity, a hybrid-heuristics based on Harmony Search Algorithm (HSA) and Genetic Algorithm (GA) for resource scheduling algorithm is used. The multi-objective optimization using three competing objectives is taken into consideration for investigation in heterogeneous FCI. The fitness function derived includes minimization of makespan and cost along with maximization of resource utilization. We performed experimental research using five workflow datasets in order to investigate and verify the efficacy of our proposed technique. We contrasted our proposed strategy with the primary, closely comparable strategies. Extensive testing using scientific workflows confirms the effectiveness of our offloading approach. Our solution provided a substantially better cost-makespan tradeoffs, while achieving significantly less energy consumption and can execute marginally quicker than the existing algorithms.

## QG019 · `10.1007/s11227-024-06389-y`

- **Título:** MOHHO: multi-objective Harris hawks optimization algorithm for service placement in fog computing
- **Año:** 2024
- **Autores:** Arezoo Ghasemi
- **DOI:** 10.1007/s11227-024-06389-y

(sin resumen disponible en OpenAlex, Semantic Scholar ni Crossref)

## QG020 · `10.1007/s11227-024-06550-7`

- **Título:** Energy-efficient time and cost constraint scheduling algorithm using improved multi-objective differential evolution in fog computing
- **Año:** 2024
- **Autores:** no constan
- **DOI:** 10.1007/s11227-024-06550-7

The recent surge in Internet of Things (IoT) applications and smart devices has led to a substantial rise in the data generation. One of the major issues involved is to meet strict quality of service (QoS) requirements for computing these applications in terms of execution time, cost and in an energy-efficient manner. To extract useful information, fast processing and analysis of data is needed. Consequently, moving all the data to centralized cloud data centers would lead to high processing times, increased cost and energy consumption and more bandwidth usage; thus, processing of applications with strict latency requirements becomes challenging. The addition of fog layer between cloud and IoT devices has provided promising solutions to such issues. However, efficient employment of computing resources in the hybrid infrastructure of fog and cloud nodes is of great significance and demands an optimal scheduling strategy. Toward this direction, a novel Pareto-based algorithm in fog computing, namely energy-efficient time and cost (ETC) constraint scheduling algorithm, is introduced in this paper for scheduling workflow applications. ETC attempts to optimize monetary cost along with time and energy objectives. Improved multi-objective differential evolution (I-MODE) meta-heuristic is introduced and incorporated with deadline-aware stepwise frequency scaling approach that is based on our previously proposed energy makespan multi-objective optimization (EM-MOO) algorithm. Synthetic and real-world application workflows are used to conduct evaluation of the proposed work with existing well-known algorithms from the literature. The experimental results for synthetic workflows reveal that the proposed algorithm lessens energy utilization by 14–21%, execution time by almost 25% and cost consumption by 22–27%, while for real-world application workflows, energy consumption is reduced by 12–24%, execution time by 14–16% and cost consumption by 23–29%.

## QG021 · `10.1016/j.asoc.2023.111142`

- **Título:** A bi-objective workflow scheduling in virtualized fog-cloud computing using NSGA-II with semi-greedy initialization
- **Año:** 2024
- **Autores:** Shahriar Karami; Sadoon Azizi; Fardin Ahmadizar
- **DOI:** 10.1016/j.asoc.2023.111142

(sin resumen disponible en OpenAlex, Semantic Scholar ni Crossref)

## QG022 · `10.1016/j.comcom.2021.01.022`

- **Título:** Intelligent workload allocation in IoT–Fog–cloud architecture towards mobile edge computing
- **Año:** 2021
- **Autores:** Mahdi Abbasi; Ehsan Mohammadi-Pasand; Mohammad R. Khosravi
- **DOI:** 10.1016/j.comcom.2021.01.022

(sin resumen disponible en OpenAlex, Semantic Scholar ni Crossref)

## QG023 · `10.1016/j.comnet.2021.108752`

- **Título:** Optimized task scheduling for cost-latency trade-off in mobile fog computing using fuzzy analytical hierarchy process
- **Año:** 2022
- **Autores:** Entesar Hosseini; Mohsen Nickray; Shamsollah Ghanbari
- **DOI:** 10.1016/j.comnet.2021.108752

(sin resumen disponible en OpenAlex, Semantic Scholar ni Crossref)

## QG024 · `10.1016/j.comnet.2025.111158`

- **Título:** Enabling efficient collection and usage of network performance metrics at the edge
- **Año:** 2025
- **Autores:** no constan
- **DOI:** 10.1016/j.comnet.2025.111158

(sin resumen disponible en OpenAlex, Semantic Scholar ni Crossref)

## QG025 · `10.1016/j.compeleceng.2022.107839`

- **Título:** Federated Learning-Aware Multi-Objective Modeling and blockchain-enable system for IIoT applications
- **Año:** 2022
- **Autores:** Abdullah  Raza Lakhan; Mazin Abed Mohammed; Seifedine Kadry; Salman Ali AlQahtani; Mashael  Suliaman Maashi; Karrar Hameed Abdulkareem
- **DOI:** 10.1016/j.compeleceng.2022.107839

(sin resumen disponible en OpenAlex, Semantic Scholar ni Crossref)

## QG026 · `10.1016/j.csi.2020.103432`

- **Título:** Multiple users replica selection in data grids for fair user satisfaction: A hybrid approach
- **Año:** 2020
- **Autores:** no constan
- **DOI:** 10.1016/j.csi.2020.103432

Abstract Replica selection in data grids aims to select the best replica location based on the quality-of-service parameters preferred by the user. This choice is important because of the limited number of available data resources in comparison with the large number of users. Typically, user requests are fulfilled in a first-in, first-out manner. This may satisfy the users at the beginning of the queue more than those at the end. Better results can be achieved by considering the requests of all users simultaneously, thereby leading to a higher level of overall satisfaction; however, this is a difficult task because it requires a vast order of magnitude to search through a huge set of users. Therefore, in this study, the proposed combination of hybrid of the genetic algorithm and user-preference algorithm is used to overcome this problem. The results overwhelmingly verify that the proposed hybrid approach outperformed previously known used methods significantly.

## QG027 · `10.1016/j.dajour.2023.100295`

- **Título:** An optimal fog-cloud offloading framework for big data optimization in heterogeneous IoT networks
- **Año:** 2023
- **Autores:** no constan
- **DOI:** 10.1016/j.dajour.2023.100295

Executing complex and time-sensitive operations has become difficult due to the increased acceptance of Internet of Things (IoT) devices and IoT-generated big data, which can result in problems with power consumption and lag time. The fog computing layer is a distributed computing option that can handle some of these issues. However, fog computing devices’ limited computing and power capabilities make it difficult to complete operations under time constraints while minimizing service latency and fog resource energy consumption in delay-sensitive IoT-Fog applications. This paper suggests a dynamic integer linear programming technique for facilitating optimal task offloading that distributes resources from the fog computing layer to IoT devices while considering the constraints on timely task execution and resource availability. The offloading challenge is modeled as an integer linear programming (ILP) problem to ease the burden on finite fog resources and speed up the completion of time-sensitive operations. Given the large dimensionality of tasks in a dynamic environment, a task prioritization method is adopted to minimize tasks’ latency and the energy consumption of fog nodes. The findings demonstrate that the suggested approach performs better than benchmark approaches regarding energy utilization and service latency. Overall, the proposed technique offers an efficient and practical response to the issues raised by IoT devices and fog computing while enhancing system efficiency regarding power consumption and latency.

## QG028 · `10.1016/j.dajour.2023.100379`

- **Título:** A hybrid meta-heuristic algorithm for multi-objective IoT service placement in fog computing environments
- **Año:** 2024
- **Autores:** no constan
- **DOI:** 10.1016/j.dajour.2023.100379

The fog computing paradigm is promising for deploying various delay-sensitive Internet of Things (IoT) applications. The resource-constrained fog devices restrict the number of application deployments due to a lack of efficient resource estimation and discovery mechanisms for various emergent heterogeneous IoT applications. An efficient resource allocation strategy is one of the best choices to meet these application’s Quality of Service (QoS) requirements and improve system performance. However, finding the best allocation strategy for IoT applications with more than one QoS parameter is a challenge, and it has been proved as a non-deterministic polynomial time (NP)-complete problem. This article formulates a classical weighted multi-objective IoT service placement to optimize three parameters, i.e., makespan, cost, and energy. The non-convexity nature of the solution space motivates us to focus on the population-based meta-heuristic algorithm, i.e. Genetic Algorithm (GA), Simulated Annealing (SA) and Particle Swarm Optimization (PSO), along with their combination GA-SA, and GA-PSO. It implements the algorithm and compares it with the greedy-based random placement approach, varying the number of IoT applications with different parameters. The final results reveal that the hybrid method GA-SA outperforms other state-of-the-art algorithms.

## QG029 · `10.1016/j.eswa.2020.113719`

- **Título:** A whale optimization system for energy-efficient container placement in data centers
- **Año:** 2021
- **Autores:** no constan
- **DOI:** 10.1016/j.eswa.2020.113719

Abstract The recent popularity of the container-as-a-service (CaaS) paradigm in data centers and with cloud providers increases the significance of the process of container deployment modeling in cloud environments. Modern data centers face the significant challenge of optimizing two objectives, power consumption and resource utilization. Thus, the task of initial placement has a new dimension, placing the containers on virtual machines (VMs) and placing these host VMs on physical machines (PMs) such that the power consumption is minimized and the resource utilization is maximized. From another perspective, the complexity of this problem increases when the heterogeneity of the containers, VMs and PMs, is considered. Therefore, in this paper, we address the problem of container and VM placement in CaaS environments with consideration of optimizing both power consumption and resource utilization. Existing solutions have addressed this problem by applying simple heuristics to the container placement problem and then applying a more sophisticated approach to the VM placement problem. In other words, the existing methods separate the two search spaces. In this work, we propose an algorithm based on the Whale Optimization Algorithm (WOA) to solve these two stages of placement as one optimization problem. The proposed algorithm searches for the optimal numbers of VMs and PMs in one search space. The proposed method is evaluated over different levels of heterogeneous environments against recent methods. Experimental results show the superiority of the proposed method over the methods of comparison on the suite of test environments.

## QG030 · `10.1016/j.eswa.2022.117012`

- **Título:** A cost-efficient IoT service placement approach using whale optimization algorithm in fog computing environment
- **Año:** 2022
- **Autores:** Mostafa Ghobaei‐Arani; Ali Shahidinejad
- **DOI:** 10.1016/j.eswa.2022.117012

(sin resumen disponible en OpenAlex, Semantic Scholar ni Crossref)

## QG031 · `10.1016/j.future.2018.01.060`

- **Título:** Towards energy efficient service composition in green energy powered Cyber–Physical Fog Systems
- **Año:** 2020
- **Autores:** no constan
- **DOI:** 10.1016/j.future.2018.01.060

Abstract After decades of fast development in Cyber–Physical System (CPS), CPS services are becoming more and more ubiquitous. While, the still growing trends on ambient intelligence asks for more smart CPS applications. Meanwhile, fog computing may also exhibit advantage on the energy efficiency as the fog nodes are distributed in the environment and can harvest green energy from the environment. Fog computing has been regarded as an ideal platform for the distributed and diverse CPS applications. In this paper, we are motivated to investigate how to explore the energy generation diversity in fog computing platform to achieve energy efficient service composition in a green energy powered Cyber–Physical Fog System (CPFS), with the joint consideration of source rate control, load balancing and service replica deployment. The energy efficiency problem is formulated as a mixed integer linear programming (MILP) and proved as NP-hard. To address the computation complexity, we further propose a heuristic algorithm. Extensive simulation studies are conducted and the results show the high energy efficiency of our algorithm by the fact it performs much close to the optimal solution.

## QG032 · `10.1016/j.future.2023.12.032`

- **Título:** Intent-driven orchestration of serverless applications in the computing continuum
- **Año:** 2024
- **Autores:** Nikos Filinis; Ioannis Tzanettis; Dimitrios Spatharakis; Eleni Fotopoulou; Ioannis Dimolitsas; Anastasios Zafeiropoulos; Constantinos Vassilakis; Symeon Papavassiliou
- **DOI:** 10.1016/j.future.2023.12.032

(sin resumen disponible en OpenAlex, Semantic Scholar ni Crossref)

## QG033 · `10.1016/j.hcc.2022.100071`

- **Título:** A joint function warm-up and request routing scheme for performing confident serverless computing
- **Año:** 2022
- **Autores:** no constan
- **DOI:** 10.1016/j.hcc.2022.100071

Serverless computing has become increasingly popular recently due to its cost efficiency and flexibility. However, running serverless computing functions in the cloud can incur high end-to-end service latency and operational costs. Running them on edge servers may significantly reduce service latency but is limited by computing power and memory availability. Given the limitations of cloud and edge environments for performing serverless computing, this paper proposes a joint function warm-up and request routing scheme to perform serverless computing functions on edge and cloud collaboratively. The key idea of the new scheme is to maximize the hit ratio of serverless computing requests, thereby reducing the cold-start latency that dominates the overall serving latency. This scheme explicitly considers allocating server memory and operation budget for executing concurrent requests during the scheduling. The proposed scheme has been evaluated through extensive simulations. Its effectiveness has been proved by comparison with the upper-bound results.

## QG034 · `10.1016/j.ins.2020.05.057`

- **Título:** Adaptive computation offloading and resource allocation strategy in a mobile edge computing environment
- **Año:** 2020
- **Autores:** no constan
- **DOI:** 10.1016/j.ins.2020.05.057

Abstract With the popularity of smart mobile equipment, the amount of data requested by users is growing rapidly. The traditional centralized processing method represented by the cloud computing model can no longer satisfy the effective processing of large amounts of data. Therefore, the mobile edge computing (MEC) is used as a new computing model to process the big growing data, which can better meet the service requirements. Similar to the task scheduling problem in cloud computing, an important issue in the MEC environment is task offloading and resource allocation. In this paper, we propose an adaptive task offloading and resource allocation algorithm in the MEC environment. The proposed algorithm uses the deep reinforcement learning (DRL) method to determine whether the task needs to be offloaded and allocates computing resources for the task. We simulate the generation of tasks in the form of Poisson distribution, and all tasks are submitted to be processed in the form of task flow. Besides, we consider the mobility of mobile user equipment (UE) between base stations (BSs), which is closer to the actual application environment. The DRL method is used to select the suitable computing node for each task according to the optimization objective, and the optimal strategy for solving the objective problem is learned in the algorithm training process. Compared with other comparison algorithms in different MEC environments, our proposed algorithm has the best performance in reducing the task average response time and the total system energy consumption, improving the system utility, which meets the profits of users and service providers.

## QG035 · `10.1016/j.iot.2023.100817`

- **Título:** An integrated approach of ML-metaheuristics for secure service placement in fog-cloud ecosystem
- **Año:** 2023
- **Autores:** Supriya Singh; Deo Prakash Vidyarthi
- **DOI:** 10.1016/j.iot.2023.100817

(sin resumen disponible en OpenAlex, Semantic Scholar ni Crossref)

## QG036 · `10.1016/j.iot.2024.101112`

- **Título:** Intelligent service placement algorithm based on DDQN and prioritized experience replay in IoT-Fog computing environment
- **Año:** 2024
- **Autores:** Ankur Kumar Sharma; Veni Thangaraj
- **DOI:** 10.1016/j.iot.2024.101112

(sin resumen disponible en OpenAlex, Semantic Scholar ni Crossref)

## QG037 · `10.1016/j.iot.2024.101368`

- **Título:** EdgeBus: Co-Simulation based resource management for heterogeneous mobile edge computing environments
- **Año:** 2024
- **Autores:** Babar Ali; Muhammed Golec; Sukhpal Singh Gill; Huaming Wu; Félix Cuadrado; Steve Uhlig
- **DOI:** 10.1016/j.iot.2024.101368

(sin resumen disponible en OpenAlex, Semantic Scholar ni Crossref)

## QG038 · `10.1016/j.jnca.2020.102674`

- **Título:** QoS-aware service provisioning in fog computing
- **Año:** 2020
- **Autores:** no constan
- **DOI:** 10.1016/j.jnca.2020.102674

Abstract Fog computing has emerged as a complementary solution to address the issues faced in cloud computing. While fog computing allows us to better handle time/delay-sensitive Internet of Everything (IoE) applications (e.g. smart grids and adversarial environment), there are a number of operational challenges. For example, the resource-constrained nature of fog-nodes and heterogeneity of IoE jobs complicate efforts to schedule tasks efficiently. Thus, to better streamline time/delay-sensitive varied IoE requests, the authors contributes by introducing a smart layer between IoE devices and fog nodes to incorporate an intelligent and adaptive learning based task scheduling technique. Specifically, our approach analyzes the various service type of IoE requests and presents an optimal strategy to allocate the most suitable available fog resource accordingly. We rigorously evaluate the performance of the proposed approach using simulation, as well as its correctness using formal verification. The evaluation findings are promising, both in terms of energy consumption and Quality of Service (QoS).

## QG039 · `10.1016/j.jnca.2020.102915`

- **Título:** Towards end-to-end resource provisioning in Fog Computing over Low Power Wide Area Networks
- **Año:** 2021
- **Autores:** no constan
- **DOI:** 10.1016/j.jnca.2020.102915

Abstract Recently, with the advent of the Internet of Things (IoT), Smart Cities have emerged as a potential business opportunity for most cloud service providers. However, centralized cloud architectures cannot sustain the requirements imposed by many IoT services. High mobility coverage and low latency constraints are among the strictest requirements, making centralized solutions impractical. In response, theoretical foundations of Fog Computing have been introduced to set up a distributed cloud infrastructure by placing computational resources close to end-users. However, the acceptance of its foundational concepts is still in its early stages. A key challenge still to answer is Service Function Chaining (SFC) in Fog Computing, in which services are connected in a specific order forming a service chain to fully leverage on network softwarization. Also, Low Power Wide Area Networks (LPWANs) have been getting significant attention. Opposed to traditional wireless technologies, LPWANs are focused on low bandwidth communications over long ranges. Despite their tremendous potential, many challenges still arise concerning the deployment and management of these technologies, making their wide adoption difficult for most service providers. In this article, a Mixed Integer Linear Programming (MILP) formulation for the IoT service allocation problem is proposed, which takes SFC concepts, different LPWAN technologies and multiple optimization objectives into account. To the best of our knowledge, our work goes beyond the current state-of-the-art by providing a complete end-to-end (E2E) resource provisioning in Fog-cloud environments while considering cloud and wireless network requirements. Evaluations have been performed to evaluate in detail the proposed MILP formulation for Smart City use cases. Results show clear trade-offs between the different provisioning strategies. Our work can serve as a benchmark for resource provisioning research in Fog-cloud environments since the model approach is generic and can be applied to a wide range of IoT use cases.

## QG040 · `10.1016/j.jnca.2020.102972`

- **Título:** Adopting elitism-based Genetic Algorithm for minimizing multi-objective problems of IoT service placement in fog computing environment
- **Año:** 2021
- **Autores:** B. V. Natesha; Ram Mohana Reddy Guddeti
- **DOI:** 10.1016/j.jnca.2020.102972

(sin resumen disponible en OpenAlex, Semantic Scholar ni Crossref)

## QG041 · `10.1016/j.jnca.2021.103017`

- **Título:** Cost-aware automatic scaling and workload-aware replica management for edge-cloud environment
- **Año:** 2021
- **Autores:** Chunlin Li; Jun Liu; Bo Lü; Youlong Luo
- **DOI:** 10.1016/j.jnca.2021.103017

(sin resumen disponible en OpenAlex, Semantic Scholar ni Crossref)

## QG042 · `10.1016/j.jnca.2022.103333`

- **Título:** Deadline-aware and energy-efficient IoT task scheduling in fog computing systems: A semi-greedy approach
- **Año:** 2022
- **Autores:** no constan
- **DOI:** 10.1016/j.jnca.2022.103333

With the rapid advancement of Internet of Things (IoT) devices, a variety of IoT applications that require a real-time response and low latency have emerged. Fog computing has become a viable platform for processing emerging IoT applications. However, fog computing devices tend to be highly distributed, dynamic, and resource-constrained, so deploying fog computing resources e ﬀ ectively for executing heterogeneous and delay-sensitive IoT tasks is a fundamental challenge. In this paper, we mathematically formulate the task scheduling problem to minimize the total energy consumption of fog nodes (FNs) while meeting the quality of service (QoS) requirements of IoT tasks. We also consider the minimization of the deadline violation time in our model. Next, we propose two semi-greedy based algorithms, namely priority-aware semi-greedy (PSG) and PSG with multistart procedure (PSG-M), to e ﬃ ciently map IoT tasks to FNs. We evaluate the performance of the proposed task scheduling approaches with respect to the percentage of IoT tasks that meet their deadline requirement, total energy consumption, total deadline violation time, and the system’s makespan. Compared with existing algorithms, the experiment results conﬁrm that the proposed algorithms improve the percentage of tasks meeting their deadline requirement up to 1.35x and decrease the total deadline violation time up to 97.6% compared to the second-best results, respectively, while the energy consumption of fog resources and makespan of the system are optimized.

## QG043 · `10.1016/j.knosys.2021.106831`

- **Título:** Towards the optimality of service instance selection in mobile edge computing
- **Año:** 2021
- **Autores:** Guobing Zou; Zhen Qin; Shuiguang Deng; Kuan‐Ching Li; Yanglan Gan; Bofeng Zhang
- **DOI:** 10.1016/j.knosys.2021.106831

(sin resumen disponible en OpenAlex, Semantic Scholar ni Crossref)

## QG044 · `10.1016/j.measen.2023.100670`

- **Título:** An effective technique to schedule priority aware tasks to offload data on edge and cloud servers
- **Año:** 2023
- **Autores:** no constan
- **DOI:** 10.1016/j.measen.2023.100670

Recent advancements in the Internet of Things (IoT) have enhanced the quality of life globally. Billions of devices are brought under the ambit of IoT to make them smarter. IoT-based applications are generating voluminous data and managing this widespread amount of data in real-time through Cloud Technology, which offers high computational and storage facilities. However, sending all data to the cloud can bring serious concerns for applications, which are critical and require instant action without any delay. Edge computing has recently emerged as an effective technology to handle the instant processing of tasks of IoT-based applications locally. Additionally, an important concern in IoT networks is response to emergency tasks on time to increase the performance of large-scale IoT systems. As such, scheduling of tasks becomes vital, where emergency and non-emergency tasks can be prioritized to offload data to the nearby edge and cloud servers respectively and enhance Quality of Service (QoS). The execution order of tasks and allocating resources for computation to avoid delays are two of the most important factors that must be addressed during task scheduling in Edge Computing. With the aforementioned issues, we design a Priority aware Task Scheduling (PaTS) algorithm for sensor networks to schedule priority aware tasks to offload data on edge and cloud servers. The problem is formulated as a multi-objective function and the efficiency of the proposed algorithm is evaluated using the Bio-inspired NSGA-2 technique. The overall improvement for average queue delay, computation time, and energy obtained for 200 tasks is 17.2%, 7.08% and 11.4%, respectively. The results obtained show significant improvement when compared with the benchmark algorithms demonstrating the effectiveness of the proposed solution. Similarly, comparative results for tasks when increased from 200 to 1000 tasks also shows subsequent improvements.

## QG045 · `10.1016/j.measen.2023.100939`

- **Título:** EdgeAISim: A toolkit for simulation and modelling of AI models in edge computing environments
- **Año:** 2024
- **Autores:** no constan
- **DOI:** 10.1016/j.measen.2023.100939

To meet next-generation IoT application demands, edge computing moves processing power and storage closer to the network edge to minimise latency and bandwidth utilisation. Edge computing is becoming popular as a result of these benefits, but resource management is still challenging. Researchers are utilising AI models to solve the challenge of resource management in edge computing systems. However, existing simulation tools are only concerned with typical resource management policies, not the adoption and implementation of AI models for resource management, especially. Consequently, researchers continue to face significant challenges, making it hard and time-consuming to use AI models when designing novel resource management policies for edge computing with existing simulation tools. To overcome these issues, we propose a lightweight Python-based toolkit called EdgeAISim for the simulation and modelling of AI models for designing resource management policies in edge computing environments. In EdgeAISim, we extended the basic components of the EdgeSimPy framework and developed new AI-based simulation models for task scheduling, energy management, service migration, network flow scheduling, and mobility support for edge computing environments. In EdgeAISim, we have utilised advanced AI models such as Multi-Armed Bandit with Upper Confidence Bound, Deep Q-Networks, Deep Q-Networks with Graphical Neural Network, and ActorCritic Network to optimize power usage while efficiently managing task migration within the edge computing environment. The performance of these proposed models of EdgeAISim is compared with the baseline, which uses a worst-fit algorithm-based resource management policy in different settings. Experimental results indicate that EdgeAISim exhibits a substantial reduction in power consumption, highlighting the compelling success of power optimization strategies in EdgeAISim.

## QG046 · `10.1016/j.simpat.2020.102127`

- **Título:** A novel energy-aware resource management technique using joint VM and container consolidation approach for green computing in cloud data centers
- **Año:** 2020
- **Autores:** no constan
- **DOI:** 10.1016/j.simpat.2020.102127

Abstract Cloud computing is being rapidly adopted for managing IT services as a notable solution due to diverse beneficiaries such as automatically optimized resource management as well as modern service delivery models. The container as a service has been recently introduced by cloud providers as a new service apart from traditional cloud services. Containers enable applications to run and deploy on isolated virtual space, and the operating system kernel is shared among them. Also, containerization has some attributes such as scalability, highly portable properties, and lightweight, for those reasons, it is applied for running isolated applications. Reducing energy consumption, as well as their CO2 emissions, are great deals for cloud providers. In this direction, consolidation is recommended as a vital energy-aware approach in cloud data centers. Previously, independent virtual machine migration or container migration was proposed in the literature for green computing in cloud data centers. However, this paper proposes a new cloud resource management procedure based on a multi-criteria decision-making method that takes advantage of a joint virtual machine and container migration approach concurrently. The results of simulations using ContainerCloudsim simulator validates the applicability of the proposed approach which shows notable reductions in energy consumption, SLA violation, and number of migrations in comparison with the state-of-the-art algorithms.

## QG047 · `10.1016/j.suscom.2020.100463`

- **Título:** Container-based load balancing for energy efficiency in software-defined edge computing environment
- **Año:** 2021
- **Autores:** no constan
- **DOI:** 10.1016/j.suscom.2020.100463

Abstract The workload generated by the Internet of Things (IoT)-based infrastructure is often handled by the cloud data centers (DCs). However, in recent time, an exponential increase in the deployment of the IoT-based infrastructure has escalated the workload on the DCs. So, these DCs are not fully capable to meet the strict demand of IoT devices in regard to the lower latency as well as high data rate while provisioning IoT workloads. Therefore, to reinforce the latency-sensitive workloads, an intersection layer known as edge computing has successfully balanced the entire service provisioning landscape. In this IoT-edge-cloud ecosystem, large number of interactions and data transmissions among different layer can increase the load on underlying network infrastructure. So, software-defined edge computing has emerged as a viable solution to resolve these latency-sensitive workload issues. Additionally, energy consumption has been witnessed as a major challenge in resource-constrained edge systems. The existing solutions are not fully compatible in Software-defined Edge ecosystem for handling IoT workloads with an optimal trade-off between energy-efficiency and latency. Hence, this article proposes a lightweight and energy-efficient container-as-a-service (CaaS) approach based on the software-define edge computing to provision the workloads generated from the latency-sensitive IoT applications. A Stackelberg game is formulated for a two-period resource allocation between end-user/IoT devices and Edge devices considering the service level agreement. Furthermore, an energy-efficient ensemble for container allocation, consolidation and migration is also designed for load balancing in software-defined edge computing environment. The proposed approach is validated through a simulated environment with respect to CPU serve time, network serve time, overall delay, lastly energy consumption. The results obtained show the superiority of the proposed in comparison to the existing variants.

## QG048 · `10.1016/j.sysarc.2021.101996`

- **Título:** A priority, power and traffic-aware virtual machine placement of IoT applications in cloud data centers
- **Año:** 2021
- **Autores:** no constan
- **DOI:** 10.1016/j.sysarc.2021.101996

Abstract Recent telecommunication paradigms, such as big data, Internet of Things (IoT), ubiquitous edge computing (UEC), and machine learning, are encountering with a tremendous number of complex applications that require different priorities and resource demands. These applications usually consist of a set of virtual machines (VMs) with some predefined traffic load between them. The efficiency of a cloud data center (CDC) as prominent component in UEC significantly depends on the efficiency of its VM placement algorithm applied. However, VM placement is an NP-hard problem and thus there exist practically no optimal solution for this problem. In this paper, motivated by this, we propose a priority, power and traffic-aware approach for efficiently solving the VM placement problem in a CDC. Our approach aims to jointly minimize power consumption, network consumption and resource wastage in a multi-dimensional and heterogeneous CDC. To evaluate the performance of the proposed method, we compared it to the state-of-the-art on a fat-tree topology under various experiments. Results demonstrate that the proposed method is capable of reducing the total network consumption up to 29%, the consumption of power up to 18%, and the wastage of resources up to 68%, compared to the second-best results.

## QG049 · `10.1049/iet-com.2020.0007`

- **Título:** Priority, network and energy‐aware placement of IoT‐based application services in fog‐cloud environments
- **Año:** 2020
- **Autores:** no constan
- **DOI:** 10.1049/iet-com.2020.0007

Fog computing is a decentralised model which can help cloud computing for providing high quality-of-service (QoS) for the Internet of Things (IoT) application services. Service placement problem (SPP) is the mapping of services among fog and cloud resources. It plays a vital role in response time and energy consumption in fog–cloud environments. However, providing an efficient solution to this problem is a challenging task due to difficulties such as different requirements of services, limited computing resources, different delay, and power consumption profile of devices in fog domain. Motivated by this, in this study, we propose an efficient policy, called MinRE, for SPP in fog–cloud systems. To provide both QoS for IoT services and energy efficiency for fog service providers, we classify services into two categories: critical services and normal ones. For critical services, we propose MinRes, which aims to minimise response time, and for normal ones, we propose MinEng, whose goal is reducing the energy consumption of fog environment. Our extensive simulation experiments show that our policy improves the energy consumption up to 18%, the percentage of deadline satisfied services up to 14% and the average response time up to 10% in comparison with the second-best results.

## QG050 · `10.1109/access.2020.3021354`

- **Título:** Delay-Aware SFC Provisioning in Hybrid Fog-Cloud Computing Architectures
- **Año:** 2020
- **Autores:** no constan
- **DOI:** 10.1109/access.2020.3021354

Network function virtualization (NFV) technology enables service providers to implement software-based network processing functionalities on standard computing servers (nodes). As such, this approach mandates the need for mapping virtual network functions (VNFs) in service function chains (SFCs) on these nodes for incoming service requests. Now traditional VNF mapping schemes use cloud nodes for its abundant available resources, at the detriment of prolonged network delays. Alternative schemes use fog nodes that return reduced delays, at the detriment of limited resources. Hence in this work, a novel SFC provisioning scheme is proposed for a hybrid fog-cloud architecture of various resources. The architecture is composed of a single fog and single cloud layer, in order to accommodate both delay-sensitive and delay-tolerant requirements for large number of incoming requests, respectively. This scheme yields a tradeoff between standalone cloud and fog solutions when implemented on the proposed hybrid architecture, in terms of the number of satisfied requests, network delay, resources consumption, energy consumption, and realization cost at large traffic volumes. The proposed scheme achieves 15–40% higher traffic capacity than fog solutions, 21–43% reduced delay, 45–52% less energy consumption levels and 28–30% less cost as compared to cloud solutions.

## QG051 · `10.1109/access.2021.3081559`

- **Título:** Kubernetes-Container-Cluster-Based Architecture for an Energy Management System
- **Año:** 2021
- **Autores:** no constan
- **DOI:** 10.1109/access.2021.3081559

This paper proposes an energy management system (EMS) architecture based on the Kubernetes container cluster to solve the problem of traditional EMSs being unable to simultaneously achieve high reliability and high resource utilization. Container cluster technology is used to encapsulate, isolate and deploy applications, which solves the problem of low system reliability caused by interlocking failures. Discrete Markov theory is applied to propose a dynamic Pod fault-tolerant EMS model. The results of the solution model are used to adjust the Pod redundancy in real-time to achieve the highest reliability to satisfy physical resource constraints. The results of the performance analysis show that the reliability of the proposed architecture is 99.9999504%. Compared with the EMS of the service-oriented architecture (SOA), the annual failure time is reduced from 3.83 minutes to 0.26 minutes. The comprehensive utilization of hardware resources increases by approximately 20%, and performance indicators such as the peak access success rate improve significantly. The proposed architecture is implemented in a real-power system, with good operating results and broad application prospects.

## QG052 · `10.1109/access.2022.3201112`

- **Título:** Energy Efficient UAV-Based Service Offloading Over Cloud-Fog Architectures
- **Año:** 2022
- **Autores:** no constan
- **DOI:** 10.1109/access.2022.3201112

Unmanned Aerial Vehicles (UAVs) are poised to play a central role in revolutionizing future services offered by the envisioned smart cities, thanks to their agility, flexibility, and cost-efficiency. UAVs are being widely deployed in different verticals including surveillance, search and rescue missions, delivery of items, and as an infrastructure for aerial communications in future wireless networks. UAVs can be used to survey target locations, collect raw data from the ground (i.e., video streams), generate computing task(s) and offload it to the available servers for processing. In this work, we formulate a multi-objective optimization framework for both the network resource allocation and the UAV trajectory planning problem using Mixed Integer Linear Programming (MILP) optimization model. In consideration of the different stake holders that may exist in a Cloud-Fog environment, we minimize the sum of a weighted objective function, which allows network operators to tune the weights to emphasize/de-emphasize different cost functions such as the end-to-end network power consumption (EENPC), processing power consumption (PPC), UAV’s total flight distance (UAVTFD), and UAV’s total power consumption (UAVTPC). Our optimization models and results enable the optimum offloading decisions to be made under different constraints relating to EENPC, PPC, UAVTFD and UAVTPC which we explore in detail. For example, when the UAV’s propulsion efficiency (UPE) is at its worst (10% considered), offloading via the macro base station is the best choice and a maximum power saving of 34% can be achieved. Extensive studies on the UAV’s coverage path planning (CPP) and computation offloading have been conducted, but none has tackled the issue in a practical Cloud-Fog architecture in which all the elements of the access, metro and core layers are considered when evaluating the service offloading in a distributed architecture like the Cloud-Fog.

## QG053 · `10.1109/access.2023.3234021`

- **Título:** Proactive Random-Forest Autoscaler for Microservice Resource Allocation
- **Año:** 2023
- **Autores:** no constan
- **DOI:** 10.1109/access.2023.3234021

Cloud service providers have been shifting their workloads to microservices to take advantage of their modularity, flexibility, agility, and scalability. However, numerous obstacles remain to achieving the most out of microservice deployments, especially in terms of a Quality of Service (QoS). One possible approach to overcoming these obstacles is to perform autoscaling, which is the ability of cloud infrastructure and services to scale themselves up or down by changing their resource pool. There are two major categories of autoscaling: reactive and proactive. In reactive autoscaling, a feedback loop based on current workload resource usage is implemented to guide resource scaling. One disadvantage of reactive autoscaling is that it may result in inconsistencies between workload demand and resource allocation. In proactive autoscaling, a prediction model is used to guide the future allocation of resources according to current workload metrics. In this paper, a novel proactive autoscaling method is introduced where a two-state, machine-learning Random Forest (RF) model is designed to forecast the future CPU and memory utilization values required by the microservice workload. These predicted values are then used to adjust the resource pool both vertically (hardware resources) and horizontally (microservice replicas). The RF proactive autoscaler has been implemented on a home-grown, open-source microservice prototyping platform and verified using real-world workloads. The experiments show that the RF proactive autoscaler outperforms state-of-the-art ones in terms of allocated resources and latency. The increase in the utilization of allocated resources can reach 90% and the improvement in end-to-end latency, measured by the $95^{th}$ percentile, can reach 95%.

## QG054 · `10.1109/access.2024.3357122`

- **Título:** An Energy-Aware Task Offloading and Load Balancing for Latency-Sensitive IoT Applications in the Fog-Cloud Continuum
- **Año:** 2024
- **Autores:** no constan
- **DOI:** 10.1109/access.2024.3357122

With the voluminous information being produced by the Internet of Things (IoT) smart gadgets, the consumers with their countless service requests are also growing rapidly. As there is a huge distance between the IoT devices and the Cloud datacenter, some latency is incurred in the communication between the IoT devices and the Cloud datacenter. This latency can be reduced by introducing a Fog layer in between the Cloud and the IoT layer and therefore, it is paramount to offload those tremendous data to leverage the overloaded storage and computation to the Cloud-based systems and Fog-assisted nodes. Moreover, these heavy computations consume significant energy from the distributed Fog servers as well as Cloud datacenters. Therefore, this work addresses the task migration problem in a Fog-Cloud system and load balancing to reduce the latency rate, energy utilized and service time while increasing the resource utilization for latency-sensitive systems. This paper uses a Fuzzy logic algorithm for determining the target layers for offloading considering the resource heterogeneity and the system requirements (i.e., network bandwidth, task size, resource utilization and latency sensitivity). A Binary Linear-Weight JAYA (BLWJAYA) task scheduling algorithm has been proposed to map the incoming IoT requests to computation-rich Fog nodes/virtual machines (VMs). Numerous experimental simulations have been carried out to appraise the efficacy of the suggested method and it is evident that the suggested method outperforms other baselines with an approximate improvement of 26.2%, 12%, 7%, 8.63% and 6% for Resource utilization, Service rate, Latency rate, Energy consumption and Load balancing rate. The presented approach is generic and scalable concerning addressing the unpredictability of data and the associated latency due to the task offloading criteria within the Fog layer.

## QG055 · `10.1109/access.2024.3390723`

- **Título:** A Secure and Distributed Placement for Quality of Service-Aware IoT Requests in Fog-Cloud of Things: A Novel Joint Algorithmic Approach
- **Año:** 2024
- **Autores:** no constan
- **DOI:** 10.1109/access.2024.3390723

The fast proliferation of internet-enabled devices generates massive amounts of data every day from every aspect of life. These internet-enabled devices lack the storage, processing power, and capacity necessary to handle and store this massive amount of accurate and volumetric data. Cloud computing has been proposed as a compelling substitute to process these requests. However, the ingress traffic to the Cloud is huge which causes latency overhead due to the gap that exists between end devices and the Cloud datacentre. Additionally, processing these dynamic and heterogeneous requests with disparate requirements is a computationally NP-hard problem. In this regard, Fog computing appears to be an appealing solution to surpass the aforementioned challenges as a complementary to Cloud. Therefore, this research integrated a Fog layer between the end devices and Cloud datacenters enabling a collaborative computation framework. For the classification of requests and determining the target layers for processing, this research suggests an Adaptive Neuro-Fuzzy Inference System (ANFIS). Furthermore, an improved Honey Badger Algorithm (IHBA) is implemented for scheduling those requests at the target layer. To improve the convergence rate of the traditional HBA, a chaos mapping function has been implemented with an Opposition-based Learning (OBL) method. The proposed task consolidation approach has been validated using extensive simulations for QoS parameters on real-world benchmark datasets. With percentage improvements of 13.69%, 28.4%, 33.85%, 7.66%, 26.48%, and 5.63% for makespan, resource utilization, energy consumption, service delay, service cost, and delay violation, respectively, the obtained simulation results show that the suggested algorithm works better than the current state-of-the-art.

## QG056 · `10.1109/ccgrid54584.2022.00028`

- **Título:** Energy-Aware Resource Scheduling for Serverless Edge Computing
- **Año:** 2022
- **Autores:** no constan
- **DOI:** 10.1109/ccgrid54584.2022.00028

In this paper, we present energy-aware scheduling for Serverless edge computing. Energy awareness is critical since edge nodes, in many Internet of Things (IoT) domains, are meant to be powered by renewable energy sources that are variable, making low-powered and/or overloaded (bottleneck) nodes unavailable and not operating their services. This awareness is also required since energy challenges have not been previously addressed by Serverless, largely due to its origin in cloud computing. To achieve this, we formally model an energy-aware resource scheduling problem in Serverless edge computing, given a cluster of battery-operated and renewable-energy powered nodes. Then, we devise zone-oriented and priority-based algorithms to improve the operational availability of bottleneck nodes. As assets, our algorithm coins terms “sticky offloading” and “warm scheduling” in the interest of the Quality of Service (QoS). We evaluate our proposal against well-known benchmarks using real-world implementations on a cluster of Raspberry Pis enabled with container orchestration, Kubernetes, and Serverless computing, OpenFaaS, where edge nodes are powered by real-world solar irradiation. Experimental results achieve significant improvements, up to 33%, in helping bottleneck node's operational availability while preserving the QoS. With energy awareness, now Serverless can unconditionally offer its resource efficiency and portability at the edge.

## QG057 · `10.1109/ciot53061.2022.9766522`

- **Título:** Forecasting the Energy Consumption of Cloud Data Centers Based on Container Placement with Ant Colony Optimization and Bin Packing
- **Año:** 2022
- **Autores:** no constan
- **DOI:** 10.1109/ciot53061.2022.9766522

Currently, the energy consumption in the data centers is a major problem due to the increase in the number of servers and services. Physical machines represent huge energy consumers who work continuously to ensure quality in services through virtual instances. The placement of these instances as containers in hosts has an impact on the minimization of energy consumption. Precisely, the guarantee of an efficient placement without wasting material resources of the hosts, makes it possible to minimize the number of active hosts and thus reduce energy consumption. In this article, we will calculate the energy consumed by a data center using CloudSim before and after applying the placement of containers in the hosts by the First Fit Decreasing algorithm (FFD) of Bin Packing and Ant Colony Optimization (ACO). The results show the FFD's superiority over the ACO in minimizing the energy consumed by any type of Cloud system.

## QG058 · `10.1109/ic2e59103.2023.00011`

- **Título:** Enriching Cloud-native Applications with Sustainability Features
- **Año:** 2023
- **Autores:** no constan
- **DOI:** 10.1109/ic2e59103.2023.00011

Due to the ever-growing demand for computational resources, the environmental impact of data centers is continuously increasing. Recently, a great effort has been made to mitigate this impact, while the demand for computational resources has continued to grow. Current mitigation strategies focus on the infrastructure perspective, while the application perspective has been neglected. This paper aims to engage application designers and developers on the path to greener application design. Following the Sustainable Application Design Process (SADP) methodology, we introduce a Sustainable Application Design Architecture (SADA) for enriching cloud-native application components with sustainability features that can be exploited to adapt the application workflow to the environmental context. The architecture enables synergies from design to deployment between all stakeholders involved in the application management. The paper focuses on enriching the application with sustainability features in the design and development phases. We also present and discuss a prototype that can translate design-level sustainability features into development features.

## QG059 · `10.1109/ic2e61754.2024.00021`

- **Título:** Towards Digital Sustainability: Involving Cloud Users as Key Players
- **Año:** 2024
- **Autores:** no constan
- **DOI:** 10.1109/ic2e61754.2024.00021

(sin resumen disponible en OpenAlex, Semantic Scholar ni Crossref)

## QG060 · `10.1109/icdcs60910.2024.00059`

- **Título:** Fine-Grained Service Lifetime Optimization for Energy-Constrained Edge-Edge Collaboration
- **Año:** 2024
- **Autores:** no constan
- **DOI:** 10.1109/icdcs60910.2024.00059

Collaborative edge computing has been widely advo-cated by network operators and service providers to promote the quality of service (QoS), provisioning diverse delay-sensitive and computation-intensive applications. Existing studies mainly focus on cloud-edge collaboration, since cloud servers have massive resources to provide diverse services and edge servers can provide low-delay services with close proximity to end users. However, in scenarios that capture privacy, e.g., personal bioinformation and business areas, there is a great need for zero cloud involvement. Moreover, current edge servers are typically energy-constrained, which poses great challenges in enabling high-QoS services in ever-densely deployed edge networks. To tackle these issues, in this paper, we study the energy-constrained edge-edge collaboration problem. First, we formulate the edge-edge collaboration with delay minimization and energy reduction aims and prove its NP-hardness. Second, we propose a novel Fine-Grained Service Lifetime Optimization (FGSLO) scheme as a possible solution. The problem is then transformed and decoupled into three sub-problems, namely service placement, service lifetime decision, and task scheduling, which are solved by our proposed method, respectively. Finally, real-world data-driven experimental results show that FGSLO is capable of reducing 21.4%~90.1 % system delay in different energy-constrained scenarios, compared to baselines without service lifetime control.

## QG061 · `10.1109/ice/itmc61926.2024.10794207`

- **Título:** ENACT - A Framework for Adaptive Scheduling and Deployments of Data Intensive Workloads on Energy Efficient Edge to Cloud Continuum
- **Año:** 2024
- **Autores:** no constan
- **DOI:** 10.1109/ice/itmc61926.2024.10794207

In the last couple of decades, enterprises have relished and leveraged the capacity, performance, scalability, and quality of cloud computing services. However, a few years ago, the edge computing concept enabled data processing and application execution near compute and data resources, aiming to reduce latency and promote higher security and sovereignty regarding data transfers. The simultaneous use of these two service models by enterprises has lately resulted in the concept of edge-to-cloud continuum, which combines edge and cloud technologies and promotes standards and algorithms for resource orchestration, data management, and the deployment of solutions across the connected edge and cloud resources. Taking a step further in this direction, this paper introduces a framework to realise the Cognitive Computing Continuum (CCC). The framework leverages AI techniques to address the needs for optimal (edge and cloud) resource management and dynamic scaling, elasticity, and portability of hyper-distributed data-intensive applications. The proposed ENACT framework enables the automated management of distributed (edge and cloud) resources and the development of hyper-distributed applications that can take advantage of distributed deployment and execution opportunities to optimize their behaviors in terms of execution time, resource utilisation and energy efficiency.

## QG062 · `10.1109/icecet55527.2022.9873056`

- **Título:** A Discrete Cuckoo Search Algorithm for Reliability-aware Energy-efficient IoT Applications Multi-service Deployment in Fog Environment
- **Año:** 2022
- **Autores:** no constan
- **DOI:** 10.1109/icecet55527.2022.9873056

The service deployment of IoT applications on fog computing platforms improve overall performance especially for time-sensitive applications. It also saves network bandwidth and cloud computing resources. Several researches have been published in literature to exploit fog resource capabilities for execution and supporting of IoT applications, but inefficient service deployment of IoT applications leads resource dissipation, additional bandwidth usage, and high rate of power consumption. From a power management viewpoint, the deployment of services on the minimum number of fog and cloud nodes decrease the degree of reliability although it significantly decreases power consumption. To make a good compromise between the required reliability degree of IoT applications and Fog-Cloud power consumption, a cuckoo search based algorithm is extended to avoid one point of failure phenomenon and to improve applications’ reliability. To this end, the proposed algorithm distributes less time-sensitive services on cloud nodes and the time-sensitive ones are deployed on fog nodes, but at the same time it tries to deploy them on the appropriate number of nodes. The simulation results prove that the proposal significantly decreases total power consumption while it meets high level of reliability requested for IoT applications in comparison with other comparative state-of-the-arts.

## QG063 · `10.1109/icws60048.2023.00014`

- **Título:** Adaptive Service Placement for Multi-Access Edge Computing: A Formal Methods Approach
- **Año:** 2023
- **Autores:** no constan
- **DOI:** 10.1109/icws60048.2023.00014

Multi-Access Edge Computing (MEC) is increasingly growing in prominence as the de facto enabler for ultra-low latency access to services. MEC averts the high network latencies often encountered in accessing cloud services by deploying application instances on edge servers situated near Internet-of-Things (IoT) device users. Workloads generated by IoT devices can then either be executed locally on the devices or offloaded to the MEC servers. A key cornerstone of the MEC environment is a service placement policy that determines the deployment of services on MEC servers. A service placement policy plays a critical role towards determining the trade-offs involved between latency experienced by users as a function of the resource contention and the resulting energy consumption. In this context, we propose a static-dynamic service placement policy for MEC. The static policy is geared towards placement of services in a prioritised order by leveraging Probabilistic Model Checking, a Formal Methods technique, to ensure probabilistic guarantees on the trade-offs between latencies and energy consumption of edge sites. The dynamic policy alters the static service allocation to cater to runtime variability in latency requirements. We present experimental results on a real-world service usage dataset to show the benefits of our approach over conventional approaches.

## QG064 · `10.1109/infocomwkshps51825.2021.9484436`

- **Título:** PGA: A Priority-aware Genetic Algorithm for Task Scheduling in Heterogeneous Fog-Cloud Computing
- **Año:** 2021
- **Autores:** no constan
- **DOI:** 10.1109/infocomwkshps51825.2021.9484436

Fog-Cloud computing has become a promising platform for executing Internet of Things (IoT) tasks with different requirements. Although the fog environment provides low latency due to its proximity to IoT devices, it suffers from resource constraints. This is vice versa for the cloud environment. Therefore, efficiently utilizing the fog-cloud resources for executing tasks offloaded from IoT devices is a fundamental issue. To cope with this, in this paper, we propose a novel scheduling algorithm in fog-cloud computing named PGA to optimize the multi-objective function that is a weighted sum of overall computation time, energy consumption, and percentage of deadline satisfied tasks (PDST). We take the different requirements of the tasks and the heterogeneous nature of the fog and cloud nodes. We propose a hybrid approach based on prioritizing tasks and a genetic algorithm to find a preferable computing node for each task. The extensive simulations evaluate our proposed algorithm to demonstrate its superiority over the state-of-the-art strategies.

## QG065 · `10.1109/ipdps47924.2020.00049`

- **Título:** Amoeba: QoS-Awareness and Reduced Resource Usage of Microservices with Serverless Computing
- **Año:** 2020
- **Autores:** no constan
- **DOI:** 10.1109/ipdps47924.2020.00049

While microservices that have stringent Quality-of-Service constraints are deployed in the Clouds, the long-term rented infrastructures that host the microservices are under-utilized except peak hours due to the diurnal load pattern. It is resource efficient for Cloud vendors and cost efficient for service maintainers to deploy the microservices in the long-term infrastructure at high load and in the serverless computing platform at low load. However, prior work fails to take advantage of the opportunity, because the contention between microservices on the serverless platform seriously affects their response latencies.Our investigation shows that the load of a microservice, the shared resource contentions on the serverless platform, and its sensitivities to the contention together affect the response latency of the microservice on the platform. To this end, we propose Amoeba, a runtime system that dynamically switches the deployment of a microservice. Amoeba is comprised of a contention-aware deployment controller, a hybrid execution engine, and a multi-resource contention monitor. The deployment controller predicts the tail latency of a microservice based on its load and the contention on the serverless platform, and determines the appropriate deployment of the microservice. The hybrid execution engine enables the quick switch of the two deploy modes. The contention monitor periodically quantifies the contention on multiple types of shared resources. Experimental results show that Amoeba is able to significantly reduce up to 72.9% of CPU usage and up to 84.9% of memory usage compared with the traditional pure IaaS-based deployment, while ensuring the required latency target.

## QG066 · `10.1109/isitia59021.2023.10221035`

- **Título:** Istio API Gateway Impact to Reduce Microservice Latency and Resource Usage on Kubernetes
- **Año:** 2023
- **Autores:** no constan
- **DOI:** 10.1109/isitia59021.2023.10221035

The rapid development of technology has caused a massive demand for technology applications. Infrastructure plays a vital role in application performance, and unreliable infrastructure can hinder application performance, resulting in a poor customer experience. One of the core components that enables application accessibility is the proxy server, which routes incoming traffic to the application that executing business logic. The proxy server runs in the Kubernetes environment in the abstraction of operating system virtualization. As the gateway to applications running in the Kubernetes environment, a gateway server with excellent performance, reliability, and efficient resource utilization is required. The selection of the proxy server as the gateway to the backend application significantly impacts application performance from the user’s perspective. The experiment conducted in this research is to test the backend application accessed through two different proxy servers in the Kubernetes environment. This research compares the response time and hardware resource utilization of the proxy server application, representing common microservice architecture and mesh microservice. This paper proposed the modern microservice architecture and evaluate the performance of common microservice paradigm so enterprise application with high request rate can serve client with lowest latency and efficient resource. The results shows that the Istio ingress proxy is suitable for microservice applications with high request rates while nginx ingress proxy performs better when serving lower request.

## QG067 · `10.1109/it-ela57378.2022.10107926`

- **Título:** Best Replicas Selection using A priori Algorithm in Data Grid
- **Año:** 2022
- **Autores:** no constan
- **DOI:** 10.1109/it-ela57378.2022.10107926

Data Grids are constructed in such a way that grid facilities can oversee the storage of original and duplicate data files from anywhere on the planet. The best replica from several geographically dispersed locations is chosen using quality-of-service characteristics, making replica selection in Data Grids a sophisticated process. Without taking into account the requesting users' network or hardware constraints, all replica selection algorithms seek the optimal replica for them to utilize. Replication is the primary strategy for improving distributed system performance metrics including access time, data transmission speed, and congestion caused by a high volume of requests. It's in your favor to choose the right reproductions. In this work, we describe a novel, highly successful approach to reducing transmission times between replicas (servers) by analyzing a wide range of metrics, such as CPU performance, Memory size, and bandwidth, and selecting the optimal replicas (servers) based on these metrics and others.

## QG068 · `10.1109/jiot.2020.2967502`

- **Título:** Dynamic Task Offloading and Resource Allocation for Mobile-Edge Computing in Dense Cloud RAN
- **Año:** 2020
- **Autores:** no constan
- **DOI:** 10.1109/jiot.2020.2967502

With the unprecedented development of smart mobile devices (SMDs), e.g., Internet-of-Things devices and smartphones, various computation-intensive applications are explosively increasing in ultradense networks (UDNs). Mobile-edge computing (MEC) has emerged as a key technology to alleviate the computation workloads of SMDs and decrease service latency for computation-intensive applications. With the benefits of network function virtualization, MEC can be integrated with the cloud radio access network (C-RAN) in UDNs for computation and communication cooperation. However, with stochastic computation task arrivals and time-varying channel states, it is challenging to offload computation tasks online with energy-efficient computation and radio resource management. In this article, we investigate the task offloading and resource allocation problem in MEC-enabled dense C-RAN, aiming at optimizing network energy efficiency. A stochastic mixed-integer nonlinear programming problem is formulated to jointly optimize the task offloading decision, elastic computation resource scheduling, and radio resource allocation. To tackle the problem, the Lyapunov optimization theory is introduced to decompose the original problem into four individual subproblems which are solved by convex decomposition methods and matching game. We theoretically analyze the tradeoff between energy efficiency and service delay. Extensive simulations evaluate the impacts of system parameters on both energy efficiency and service delay. The simulation results also validate the superiority of the proposed task offloading and resource allocation scheme in dense C-RAN.

## QG069 · `10.1109/jiot.2020.3007751`

- **Título:** IoT Application Modules Placement and Dynamic Task Processing in Edge-Cloud Computing
- **Año:** 2021
- **Autores:** no constan
- **DOI:** 10.1109/jiot.2020.3007751

In today’s era of Internet of Things (IoT), efficient and real-time processing of massive data generated by IoT device has become the primary issue for traditional cloud computing network architectures. As a supplement of cloud computing, edge computing enhances the real-time performance of service completion by offloading services to edge servers closer to the terminal device for execution, while reducing power consumption and computing load in the cloud. In this article, we propose the following solutions to resolve the different requests of the IoT device: in an “edge-cloud” heterogeneous network environment, create a mapping scheme between application modules and basic resource equipment, considering the two factors of tolerant task latency and system power consumption. In the application step-by-step execution process, heuristic dynamic task processing algorithm is used to reduce the task latency time. Experiments with the “iFogSim” simulator show that, application service quality is significantly improved and system power consumption is greatly reduced, which compared with the stable application module placement strategy and the static task scheduling strategy.

## QG070 · `10.1109/jiot.2020.3012617`

- **Título:** Energy-Aware Metaheuristic Algorithm for Industrial-Internet-of-Things Task Scheduling Problems in Fog Computing Applications
- **Año:** 2021
- **Autores:** no constan
- **DOI:** 10.1109/jiot.2020.3012617

In Industrial-Internet-of-Things (IIoT) applications, fog computing (FC) has soared as a means to improve the Quality of Services (QoSs) provided to users through cloud computing, which has become overwhelmed by the massive flow of data. Transmitting all these amounts of data to the cloud and coming back with a response can cause high latency and requires high network bandwidth. The availability of sustainable energy sources for FC servers is one of the difficulties that the service providers can face in IIoT applications. The most important factor contributing to energy consumption on fog servers is task scheduling. In this article, we suggest an energy-aware metaheuristic algorithm based on a Harris Hawks optimization algorithm based on a local search strategy (HHOLS) for task scheduling in FC (TSFC) to improve the QoSs provided to the users in IIoT applications. First, we describe the high virtualized layered FC model taking into account its heterogeneous architecture. The normalization and scaling phase aids the standard Harris hawks algorithm to solve the TSFC, which is discrete. Moreover, the swap mutation ameliorates the quality of the solutions due to its ability to balance the workloads among all virtual machines. For further improvements, a local search strategy is integrated with HHOLS. We compare HHOLS with other metaheuristics using various performance metrics, such as energy consumption, makespan, cost, flow time, and emission rate of carbon dioxide. The proposed algorithm gives superior results in comparison with other algorithms.

## QG071 · `10.1109/jiot.2021.3063471`

- **Título:** Energy-Efficient Deep Reinforced Traffic Grooming in Elastic Optical Networks for Cloud–Fog Computing
- **Año:** 2021
- **Autores:** no constan
- **DOI:** 10.1109/jiot.2021.3063471

Cloud–fog computing emerges to satisfy the low latency and high computation requirements of Internet of Things (IoT) services. Elastic optical networks (EONs) are excellent substrate communication networks between fog datacenters and cloud datacenters. However, the uneven traffic of massive cloud–fog services incurs many spectrum fragments, leading to high extra energy consumption. To solve this problem, we propose an energy-efficient deep reinforced traffic grooming (EDTG) algorithm based on deep reinforcement learning. Unlike existing manually network features extracting methods, we convert the traditional network modal and the service routing path into colored network images to represent their states and extract the features automatically by MobilenetV3 according to these images. With the extracted features, we implement an advantage actor–critic (A2C) algorithm, whose actor module and critic module share an artificial neural network (ANN) to get optimal grooming actions. Additionally, after repeated attempts and experiments, we set up an objective reward and punishment mechanism to evaluate the grooming actions. We conduct extensive simulations for performance evaluation, and the results have shown that EDTG can significantly reduce energy consumption compared with two well-performed traffic grooming algorithms.

## QG072 · `10.1109/jiot.2021.3064986`

- **Título:** Energy-Aware Service Function Chain Embedding in Edge–Cloud Environments for IoT Applications
- **Año:** 2021
- **Autores:** no constan
- **DOI:** 10.1109/jiot.2021.3064986

The implementation of Internet-of-Things (IoT) applications faces several challenges in practice, such as compliance with Quality-of-Service requirements, resource constraints, and energy consumption. In this context, the joint edge–cloud paradigm for IoT applications can resolve some of the issues arising in pure cloud computing scenarios, such as those related to latency, energy, or privacy. Therefore, an edge–cloud environment could be promising for resource and energy-efficient IoT applications that implement virtual network functions (VNFs) bound together into service function chains (SFCs). However, a resource and energy-efficient SFC placement requires smart SFC embedding mechanisms in the edge–cloud environment, as several challenges arise, such as IoT service chain modeling and evaluation, the tradeoff between resource allocation, energy efficiency and performance, and the resource dynamics. In this article, we address issues in modeling resource and energy utilization for IoT applications in edge–cloud environments. A smart traffic monitoring IP camera system is deployed as a use case for a realistic modeling of a service chain. The system is implemented in our testbed, which is designed and developed specifically to model and investigate the resource and energy utilization of SFC embedding strategies. A resource and energy-aware SFC strategy in the edge–cloud environment for IoT applications is then proposed. Our algorithm is able to cope with dynamic load and resource situations emerging from dynamic SFC requests. The strategy is evaluated systematically in terms of the acceptance ratio of SFC requests, resource efficiency and utilization, power consumption, and VNF migrations depending on the offered system load. Results show that our strategy outperforms some existing approaches in terms of resource and energy efficiency, thus it overcomes the relevant challenges from practice and meets the demands of IoT applications.

## QG073 · `10.1109/jiot.2021.3111115`

- **Título:** Virtual Reality Streaming in Blockchain-Enabled Fog Radio Access Networks
- **Año:** 2022
- **Autores:** no constan
- **DOI:** 10.1109/jiot.2021.3111115

Virtual reality (VR) streaming is becoming a popular mobile application that requires ultralow latency and active participation of devices. Meanwhile, blockchain is a promising paradigm to decentralize the traditional ledger of a single trusted entity. In this article, a deep deterministic policy gradient (DDPG)-based scheme is proposed to tackle the joint resource allocation and replica selection challenge of VR streaming in blockchain-enabled fog radio access networks (F-RANs). The proposed scheme balances the load on VR streaming and blockchain maintenance and fully exploits the edge caching and computing resources on fog-based access points (F-APs). Thus, less energy is consumed compared with other learning schemes based on extensive simulations.

## QG074 · `10.1109/jiot.2022.3162581`

- **Título:** Energy-Efficient Service Placement for Latency-Sensitive Applications in Edge Computing
- **Año:** 2022
- **Autores:** no constan
- **DOI:** 10.1109/jiot.2022.3162581

Edge computing is a promising solution to host artificial intelligence (AI) applications that enable real-time insights on user-generated and device-generated data. This requires edge computing resources (storage and compute) to be widely deployed close to end devices. Such edge deployments require a large amount of energy to run as edge resources are typically overprovisioned to flexibly meet the needs of time-varying user demand with a low latency. Moreover, AI applications rely on deep neural network (DNN) models that are increasingly larger in size to support high accuracy. These DNN models must be efficiently stored and transferred, so as to minimize their energy consumption. In this article, we model the problem of energy-efficient placement of services (namely, DNN models) for AI applications as a multiperiod optimization problem. The formulation jointly places services and schedules requests such that the overall energy consumption is minimized and latency is low. We propose a heuristic that efficiently solves the problem while taking into account the impact of placing services across time periods. We assess the quality of the proposed heuristic by comparing its solution to a lower bound of the problem, obtained by formulating and solving a Lagrangian relaxation of the original problem. Extensive simulations show that our proposed heuristic outperforms baseline approaches in achieving a low energy consumption by packing services on a minimal number of edge nodes, while at the same time keeping the average latency of served requests below a configured threshold in nearly all time periods.

## QG075 · `10.1109/jiot.2023.3281603`

- **Título:** SD-AETO: Service-Deployment-Enabled Adaptive Edge Task Offloading Scheme in MEC
- **Año:** 2023
- **Autores:** no constan
- **DOI:** 10.1109/jiot.2023.3281603

In recent years, edge computing, as an important pillar for future networks, has been developing rapidly. Task offloading is a key part of edge computing that can provide computing resources for resource-constrained devices to run computing-intensive applications, accelerate computing speed, and save energy. An efficient and feasible task offloading scheme can not only greatly improve the Quality of Experience (QoE) but also provide strong support and assistance for 5G/B5G networks, the Industrial Internet of Things (IIoT), computing networks, etc. To achieve these goals, this article proposes an adaptive edge task offloading scheme assisted by service deployment (SD-AETO) focusing on optimizing the energy utilization ratio (EUR) and the processing latency. In the preimplementation stage of the SD-AETO scheme, a service deployment scheme is invoked to assist with task offloading considering each service’s popularity. The optimal service deployment scheme is obtained by using the approximate deployment graph (AD-graph). Furthermore, a task scheduling and queue offloading design procedure is proposed to complete the SD-AETO scheme based on task priority. The task priority is generated by corresponding service popularity and task offloading. Finally, we analyze our SD-AETO scheme and compare it with related approaches, and the results show that our scheme has a higher edge offloading rate and lower resource consumption for massive task scenarios in the edge network.

## QG076 · `10.1109/jiot.2024.3410546`

- **Título:** Minimizing Service Latency Through Image-Based Microservice Caching and Randomized Request Routing in Mobile Edge Computing
- **Año:** 2024
- **Autores:** no constan
- **DOI:** 10.1109/jiot.2024.3410546

In the context of mobile edge computing (MEC), the traditional method of requesting microservices from a central cloud can result in increased delay for users due to the physical distance between the user and the cloud server. To address this issue, MEC advocates for placing servers closer to the users at the edge of the network. However, this approach is constrained by the storage capacity and computing resources of edge servers (ESs). Therefore, it is crucial to devise a strategy for processing user requests that minimizes the average request delay. To address this problem, This article formulates the microservice caching problem as an image-based microservice placement and task request routing problem. We model the problem as an integer linear programming problem with multicondition constraints. Considering the limited resources of ESs, we propose a microservice placement algorithm called approximate algorithm based on randomized task request routing. The proposed algorithm is designed to provide near-optimal solutions in polynomial time, leveraging Chernoff’s theorem. Our approach is evaluated through comparisons with two existing algorithms: 1) the image-pull-based microservice cache request algorithm and 2) the greedy-based microservice cache and request routing algorithm. The results demonstrate that our algorithm exhibits superior performance compared to existing methods.

## QG077 · `10.1109/jiot.2024.3447159`

- **Título:** Joint Task Allocation and Computation Offloading in Mobile Edge Computing With Energy Harvesting
- **Año:** 2024
- **Autores:** no constan
- **DOI:** 10.1109/jiot.2024.3447159

Mobile edge computing (MEC) is a burgeoning paradigm that MEC servers provide the computing capabilities to release the workload of the mobile devices by transferring the computational tasks, which can vastly reduce the latency and energy cost for executing tasks. In consideration of the battery capacity limitation with the mobile devices, the computation task process may be interrupted. To improve the computational service capacity as well as the popularity of the green computing, the energy of mobile devices is considered to be supplied effectively by energy harvesting (EH), capturing the energy from the environment. We propose an effective task allocation strategy that minimizes the weight sum of energy cost and computational latency of mobile devices in an MEC system with EH. Furthermore, we construct a task queue to fetch the upcoming tasks for mobile devices. On the basis of the Lyapunov optimization approach, we propose an online Lyapunov optimization-based dynamic task allocation (LODTA) algorithm that determines the task assignment policy through adjusting mobile devices with the CPU execution frequency and the transmission power caused by offloading. The LODTA algorithm has a superiority that only the current system state is necessary for the task allocation strategy, but without predicting the future state. In our simulation, the proposed model and algorithm can stabilize the battery energy level with a trade-off between energy consumption and execution latency.

## QG078 · `10.1109/jsac.2021.3088660`

- **Título:** Service Provisioning for UAV-Enabled Mobile Edge Computing
- **Año:** 2021
- **Autores:** no constan
- **DOI:** 10.1109/jsac.2021.3088660

Unmanned aerial vehicle (UAV)-enabled mobile edge computing has been recognized as a promising technology to flexibly and efficiently handle computation-intensive and latency-sensitive tasks in the era of fifth generation (5G) and beyond. In this paper, we study the problem of Service Provisioning for UAV-enabled mobile edge computiNg (SPUN). Specifically, under task latency requirements and various resource constraints, we jointly optimize the service placement, UAV movement trajectory, task scheduling, and computation resource allocation, to minimize the overall energy consumption of all terrestrial user equipments (UEs). Due to the non-convexity of the SPUN problem as well as complex coupling among mixed integer variables, it is a non-convex mixed integer nonlinear programming (MINLP) problem. To solve this challenging problem, we propose two alternating optimization-based suboptimal solutions with different time complexities. In the first solution with relatively high complexity in the worst case, the joint service placement and task scheduling subproblem, and UAV trajectory subproblem are iteratively solved by the Branch and Bound (BnB) method and successive convex approximation (SCA), respectively, while the optimal solution to the computation resource allocation subproblem is efficiently obtained in the closed form. To avoid the high complexity caused by BnB, in the second solution, we propose a novel approximation algorithm based on relaxation and randomized rounding techniques for the joint service placement and task scheduling subproblem, while the other two subproblems are solved in the same way as that of the first solution. Extensive simulations demonstrate that the proposed solutions achieve significantly lower energy consumption of UEs compared to three benchmarks.

## QG079 · `10.1109/jsac.2022.3213343`

- **Título:** Service-Oriented Resource Allocation for Blockchain-Empowered Mobile Edge Computing
- **Año:** 2022
- **Autores:** no constan
- **DOI:** 10.1109/jsac.2022.3213343

Integrating dense small cell (DSC) networks with mobile edge computing is employed by 5G to tackle the contradiction between the computation limitations of user equipment (UE) and the stringent latency requirement of services. This paper investigates the service-oriented edge resource allocation problem in DSC networks, determining where to deploy the service entity, how many service entities should be deployed at each edge cloud, and how to assign the UEs to service entities. The problem is challenging for the following three aspects: 1) Service entity deployment and UE assignment are highly coupled. 2) Due to the overlap of coverage regions of densely deployed small cells, the allocation mechanism of different base stations has mutual effects on the overall service performance. 3) Considering the limited resources of edge clouds, it is a thorny problem to encourage edge clouds to cache and share service startup images. We devote the following efforts to tackle the problem under these challenges. First, we explore blockchain’s decentralized, traceable, and secure characteristics, and propose a scheme to encourage image sharing in mobile edge computing. Second, we formulate the service-oriented edge resource allocation as mixed integer non-linear programming. Third, towards the target of reducing the computational complexity, we decouple UE assignment from service entity deployment and solve it through Gibbs sampling. Moreover, the power of Lyapunov optimization and convex optimization is incorporated to reduce the long-term power consumption and budget. Experiment results demonstrate the superiority of our approach over current notable solutions.

## QG080 · `10.1109/jsac.2022.3229378`

- **Título:** Service Routing in Multi-Tier Edge Computing: A Matching Game Approach
- **Año:** 2023
- **Autores:** no constan
- **DOI:** 10.1109/jsac.2022.3229378

Although microservice envisioned as a promising approach for edge applications which can improves the development efficiency and the deployment productivity, it also leads to the operational complexity during service runtime. This leads to the emergence of service mesh, a decided infrastructure layer over microservices for reliable service-to-service communication. However, when migrating the service mesh to the multi-tier edge computing, the corresponding extensions on the top of service mesh is needed to overcome the challenges brought by the multi-tier edge servers, shared microservices and diverse QoS requirements. Therefore, in this paper, we investigate the problem of service routing to achieve the efficient microservice-based service provision in multi-tier edge computing. The objective is to route user requests to the optimal microservice instances with low service delay and resource cost. To this end, we first formulate the service routing problem as an integer non-linear optimization problem, which is NP-hard. Then we map it to a many-to-one matching problem by employing the matching game theory and propose a dependency-aware deferred acceptance algorithm with dynamic quota. The experimental results based on a real-world dataset demonstrate that our proposed algorithm can significantly outperform existing representative algorithms in terms of service delay and resource cost.

## QG081 · `10.1109/mascots50786.2020.9285953`

- **Título:** Voilà: Tail-Latency-Aware Fog Application Replicas Autoscaler
- **Año:** 2020
- **Autores:** no constan
- **DOI:** 10.1109/mascots50786.2020.9285953

Latency-sensitive fog computing applications may use replication both to scale their capacity and to place application instances as close as possible to their end users. In such geo-distributed environments, a good replica placement should maintain the tail network latency between end-user devices and their closest replica within acceptable bounds while avoiding overloaded replicas. When facing non-stationary workloads it is essential to dynamically adjust the number and locations of a fog application's replicas. We propose Voilà, a tail-Iatency-aware auto-scaler integrated in the Kubernetes orchestration system. Voila maintains a fine-grained view of the volumes of traffic generated from different user locations, and uses simple yet highly-effective procedures to maintain suitable application resources in terms of size and location.

## QG082 · `10.1109/micro56248.2022.00063`

- **Título:** AgileWatts: An Energy-Efficient CPU Core Idle-State Architecture for Latency-Sensitive Server Applications
- **Año:** 2022
- **Autores:** no constan
- **DOI:** 10.1109/micro56248.2022.00063

User-facing applications running in modern datacenters exhibit irregular request patterns and are implemented using a multitude of services with tight latency requirements (30–250$\mu$s). These characteristics render existing energy-conserving techniques ineffective when processors are idle due to the long transition time (order of 100$\mu$s) from a deep CPU core idle power state (C-state). While prior works propose management techniques to mitigate this inefficiency, we tackle it at its root with AgileWatts (AW): a new deep CPU core C-state architecture optimized for datacenter server processors targeting latency-sensitive applications.AW drastically reduces the transition latency from deep CPU core idle power states while retaining most of their power savings based on three key ideas. First, AW eliminates the latency (several microseconds) of savinglrestoring the core context when powering-off/-on the core in a deep idle state by i) implementing medium-grained power-gates, carefully distributed across the CPU core, and ii) reraining context in the power-ungated domain. Second, AW eliminates rhe flush latency (several tens of microseconds) of the LllL2 caches when entering a deep idle state by keeping LllL2 content power-ungated. A small control logic also remains ungated to serve cache coherence traffic. AW implements cache sleep-mode and leakage reduction for the power-ungated domain by lowering a core’s voltage to the minimum operational level. Third, using a state-of-the-art power efficient all-digital phase-locked loop (ADPLL) clock generator, AW keeps the PLL active and locked during the idle state, cutting microseconds of wake-up latency at negligible power cost.Our evaluation with an accurate industrial-grade simulator calibrated against an Intel Skylake server shows that AW reduces the energy consumprion of Memcached by up to 71% (35% on average) with<1% end-to-end performance degradation. We observe similar trends for other evaluated services (MySQL and Kafka). AW’s new deep C-states C6A and C6AE reduce transition-time by up to 900$\times$ as compared to the deepest existing idle state C6, while consuming only 7% and 5% of the active state (C0) power, respectively.

## QG083 · `10.1109/noms56928.2023.10154298`

- **Título:** gym-hpa: Efficient Auto-Scaling via Reinforcement Learning for Complex Microservice-based Applications in Kubernetes
- **Año:** 2023
- **Autores:** no constan
- **DOI:** 10.1109/noms56928.2023.10154298

Containers have revolutionized application deployment and life-cycle management in current cloud platforms. Applications have evolved from large monoliths to complex graphs of loosely-coupled microservices aiming to improve deployment flexibility and operational efficiency. However, modern microservice-based architectures are challenging since proper allocation and scaling of microservices is a difficult task due to their complex inter-dependencies. Existing works do not consider microservice dependencies, which could lead to the application’s performance degradation when service demand increases. This paper studies the impact of microservice interdependencies in auto-scaling mechanisms by proposing a novel framework named gym-hpa that enables different auto-scaling goals via Reinforcement Learning (RL). The framework has been developed based on the OpenAI Gym library for the popular Kubernetes (K8s) platform to bridge the gap between RL and auto-scaling research by training RL agents on real cloud environments. The aim is to improve resource usage and reduce the application’s response time in future cloud platforms by considering microservice inter-dependencies in horizontal scaling. Experiments with microservice benchmark applications show that RL agents trained with the gym-hpa framework can reduce on average resource usage by 30% and reduce the application’s response time by 25% compared to default scaling mechanisms.

## QG084 · `10.1109/sbac-padw60351.2023.00027`

- **Título:** Optimizing Microservices Performance and Resource Utilization through Containerized Grouping: An Experimental Study
- **Año:** 2023
- **Autores:** no constan
- **DOI:** 10.1109/sbac-padw60351.2023.00027

This study investigates microservices grouping within containers, exploring its impact on performance, resource utilization, and availability. Experiments using the Sock-Shop microservice benchmark tool across varying workloads revealed benefits in terms of optimizing performance, computational resources and improving availability in scenarios grouping loosely-coupled microservices. However, this approach can incur operational complexity and costs. Therefore, grouping microservices within containers offers potential advantages, but careful consideration is needed to balance benefits and challenges effectively.

## QG085 · `10.1109/smart-tech49988.2020.00030`

- **Título:** Containerization: For Over-the-Air Programming of Field Deployed Internet-of-Energy Based on Cost Effective LPWAN
- **Año:** 2020
- **Autores:** no constan
- **DOI:** 10.1109/smart-tech49988.2020.00030

Containerization is widely investigated as a secure and lightweight virtualization solution. They have outclassed the traditional virtual machines (VMs) architecture in the cloud because of having built-in capabilities to provide platform-as-a-service (PaaS) to the edge devices. Containers consume less hardware resource, scalable and provide faster patch times, thus they have been suggested as a solution for more practical and real-time virtualization resource in energy utilities. Containers can be used as a replacement for VMs because the main feature of the modern cloud architecture, i.e. workloads are able to utilize shared hardware resources that are provided across all data-center nodes for any purpose. This article reviews the implementation architecture of the containers for energy sector applications, i.e. next-generation substation automation systems. Moreover, we analysed the power consumed by the edge devices, based on the low power wide area network (LPWAN), for over-the-air programming through containers. In addition, we studied the success factors of containers, by considering specific used-cases and explain the benefits of using containers over traditional VMs.

## QG086 · `10.1109/spin48934.2020.9071005`

- **Título:** Energy Efficient Genetic Algorithm for Container Consolidation in Cloud System
- **Año:** 2020
- **Autores:** no constan
- **DOI:** 10.1109/spin48934.2020.9071005

A lot of work has been done and extensive research is going on for reducing the energy consumption of large-scale cloud data centers along with the maximization of host level utilization. Because of on-demand service provisioning, the number of users’ requests increases which leads to an increase in the number of physical machines and data center size. This results in increased energy consumption in the data center as energy consumption is directly proportional to the number of the active physical machine. The container is a lightweight approach to operating system virtualization, offers an opportunity to improve the efficiency in cloud data centers. Containerized cloud gaining widespread popularity in recent years, so an efficient container consolidation is an open research challenge. Container consolidation is used to optimize energy consumption, as the resource utilization by the containers is directly relates to energy consumption. Container consolidation is an NP-Hard problem which can be solved by heuristic and metaheuristic algorithm. Therefore, in this paper, we implemented the heuristic and metaheuristic algorithm for energy reduction in the cloud. We implemented the next fit, best fit, best fit decreasing, first fit, first fit decreasing and compare their result. The experimental result shows that the best fit decreasing and first fit decreasing gave the almost same result. Further, this result is compared with the proposed Energy Efficient Genetic Algorithm(EEGA). We got the best result with the proposed EEGA.

## QG087 · `10.1109/tase.2020.3000946`

- **Título:** Profit-Maximized Collaborative Computation Offloading and Resource Allocation in Distributed Cloud and Edge Computing Systems
- **Año:** 2021
- **Autores:** no constan
- **DOI:** 10.1109/tase.2020.3000946

Edge computing is a new architecture to provide computing, storage, and networking resources for achieving the Internet of Things. It brings computation to the network edge in close proximity to users. However, nodes in the edge have limited energy and resources. Completely running tasks in the edge may cause poor performance. Cloud data centers (CDCs) have rich resources for executing tasks, but they are located in places far away from users. CDCs lead to long transmission delays and large financial costs for utilizing resources. Therefore, it is essential to smartly offload users’ tasks between a CDC layer and an edge computing layer. This work proposes a cloud and edge computing system, which has a terminal layer, edge computing layer, and CDC layer. Based on it, this work designs a profit-maximized collaborative computation offloading and resource allocation algorithm to maximize the profit of systems and guarantee that response time limits of tasks are strictly met. In each time slot, this work jointly considers CPU, memory, and bandwidth resources, load balance of all heterogeneous nodes in the edge layer, maximum amount of energy, maximum number of servers, and task queue stability in the CDC layer. Considering the abovementioned factors, a single-objective constrained optimization problem is formulated and solved by a proposed simulated-annealing-based migrating birds optimization procedure to obtain a close-to-optimal solution. The proposed method achieves joint optimization of computation offloading between CDC and edge, and resource allocation in CDC. Realistic data-based simulation results demonstrate that it realizes higher profit than its peers. Note to Practitioners—This work considers the joint optimization of computation offloading between Cloud data center (CDC) and edge computing layers, and resource allocation in CDC. It is important to maximize the profit of distributed cloud and edge computing systems by optimally scheduling all tasks between them given user-specific response time limits of tasks. It is challenging to execute them in nodes in the edge computing layer because their computation resources and battery capacities are often constrained and heterogeneous. Current offloading methods fail to jointly optimize computation offloading and resource allocation for nodes in the edge and servers in CDC. They are insufficient and coarse-grained to schedule arriving tasks. In this work, a novel algorithm is proposed to maximize the profit of distributed cloud and edge computing systems while meeting response time limits of tasks. It explicitly specifies the task service rate and the selected node for each task in each time slot by considering resource limits, load balance requirement, and processing capacities of nodes in the edge, and server and energy constraints in CDC. Real-life data-driven simulations show that the proposed method realizes a larger profit than several typical offloading strategies. It can be readily implemented and incorporated into large-scale industrial computing systems.

## QG088 · `10.1109/tcc.2019.2920914`

- **Título:** An Energy and Performance Aware Consolidation Technique for Containerized Datacenters
- **Año:** 2021
- **Autores:** no constan
- **DOI:** 10.1109/tcc.2019.2920914

Cloud datacenters have become a backbone for today’s business and economy, which are the fastest-growing electricity consumers, globally. Numerous studies suggest that <inline-formula><tex-math notation="LaTeX">$\sim$</tex-math><alternatives><mml:math><mml:mo>∼</mml:mo></mml:math><inline-graphic xlink:href="zakarya-ieq1-2920914.gif"/></alternatives></inline-formula>30% of the US datacenters are comatose and the others are grossly less-utilized, which make it possible to save energy through resource consolidation techniques. However, consolidation comprises migrations that are expensive in terms of energy consumption and performance degradation, which is mostly not accounted for in many existing models, and, possibly, it could be more energy and performance efficient not to consolidate. In this paper, we investigate how migration decisions should be taken so that the migration cost is recovered, as only when migration cost has been recovered and performance is guaranteed, will energy start to be saved. We demonstrate through several experiments, using the Google workload data for 12,583 hosts and approximately one million tasks that belong to three different kinds of workload, how different allocation policies, combined with various migration approaches, will impact on datacenter’s energy and performance efficiencies. Using several plausible assumptions for containerised datacenter set-up, we suggest, that a combination of the proposed energy-performance-aware allocation (<sc>Epc-Fu</sc>) and migration (<sc>Cper</sc>) techniques, and migrating relatively long-running containers only, offers for ideal energy and performance efficiencies.

## QG089 · `10.1109/tccn.2021.3051947`

- **Título:** Optimization of Task Scheduling and Dynamic Service Strategy for Multi-UAV-Enabled Mobile-Edge Computing System
- **Año:** 2021
- **Autores:** no constan
- **DOI:** 10.1109/tccn.2021.3051947

In this study, we introduce a multi-unmanned aerial vehicle (multi-UAV) enabled mobile edge computing (MEC) system, with UAVs as the computing server for the task offloading of ground users. The energy consumption for ground users is minimized by jointly optimizing the UAV task scheduling, bit allocation, and UAV trajectory in a unified framework. To accomplish such goal, we propose a two-layer optimization strategy, where the upper layer optimizes the UAV task scheduling based on a dynamic programming-based bidding optimization method, while the lower one solves the bit allocation and UAV trajectory. In particular, the lower layer is decoupled into several subproblems to reduce the computational complexity, which can be easily solved using an alternating direction method of multipliers. However, the UAV trajectories optimized by solving the decoupled subproblems may lead to path conflicts. As such, we further propose a re-optimization strategy to eliminate such conflicts. Experimental results demonstrate that the proposed strategy achieves a favorable performance than those of greedy and random strategies in terms of total user energy consumption, the trajectory conflicts can be eliminated effectively, and the UAV trajectory can satisfy the safety constraints.

## QG090 · `10.1109/tcss.2021.3049152`

- **Título:** Cloud/Edge Computing Resource Allocation and Pricing for Mobile Blockchain: An Iterative Greedy and Search Approach
- **Año:** 2021
- **Autores:** no constan
- **DOI:** 10.1109/tcss.2021.3049152

Blockchain can provide a dependable environment for the Internet of Things (IoT), while the high computing power and energy required by blockchain hinder its applications in IoT. Offloading the computation at the resource-limited IoT devices to a cloud/edge computing service provider (CESP) is a feasible solution to the execution of computation-intensive blockchain tasks. The CESP provides computing resources to IoT users with a cloud and multiple edge servers that work collaboratively such that the users are able to perform mobile blockchain services. Resource allocation and pricing of computing resources at the cloud/edges have a significant impact on the revenues of CESP and users. Most of the existing works on the cooperative edge–cloud for computation offloading assumes that a user is mapped to a prespecified edge server or the cloud. However, the CESP may choose a server from either the edge servers or the cloud to run the offloaded tasks by jointly considering the cost and income of the service provisioning. In this article, we formulate a Stackelberg game with CESP as the leader and users as the followers for cloud/edge computing resource management. We prove the existence of Stackelberg equilibrium and analyze the equilibrium. We then model the resource allocation and pricing at the CESP as a mixed-integer programming problem (MIP) with the objective to optimize the CESP’s revenue and propose an efficient iterative greedy-and-search-based resource allocation and pricing algorithm (IGS). The algorithm solves two subproblems comprising the CESP’s revenue optimization problem: resource allocation under a given resource price and resource pricing based on a specified resource allocation scheme. The first subproblem evaluates where to execute the computing tasks via a greedy-and-search-based approach, whereas the second subproblem estimates the resource price through golden section search. We conduct experiments through simulations. Simulation results show that the proposed algorithm can effectively improve the revenue of both the CESP and the IoT terminals.

## QG091 · `10.1109/tcss.2022.3161627`

- **Título:** A DRL-Based Service Offloading Approach Using DAG for Edge Computational Orchestration
- **Año:** 2024
- **Autores:** no constan
- **DOI:** 10.1109/tcss.2022.3161627

Edge infrastructure and Industry 4.0 required services are offered by edge-servers (ESs) with different computation capabilities to run social application’s workload based on a leased-price method. The usage of Social Internet of Things (SIoT) applications increases day-to-day, which makes social platforms very popular and simultaneously requires an effective computation system to achieve high service reliability. In this regard, offloading high required computational social service requests (SRs) in a time slot based on directed acyclic graph (DAG) is an $NP$ -complete problem. Most state-of-art methods concentrate on the energy preservation of networks but neglect the resource sharing cost and dynamic subservice execution time (SET) during the computation and resource sharing. This article proposes a two-step deep reinforcement learning (DRL)-based service offloading (DSO) approach to diminish edge server costs through a DRL influenced resource and SET analysis (RSA) model. In the first level, the service and edge server cost is considered during service offloading. In the second level, the R-retaliation method evaluates resource factors to optimize resource sharing and SET fluctuations. The simulation results show that the proposed DSO approach achieves low execution costs by streamlining dynamic service completion and transmission time, server cost, and deadline violation rate attributes. Compared to the state-of-art approaches, our proposed method has achieved high resource usage with low energy consumption.

## QG092 · `10.1109/tgcn.2024.3392813`

- **Título:** Sustainable Virtual Network Function Placement and Traffic Routing for Green Mobile Edge Networks
- **Año:** 2024
- **Autores:** no constan
- **DOI:** 10.1109/tgcn.2024.3392813

Green Mobile Edge Networks (GMENs) are emerging networks that harvest green energy for powering mobile edge nodes, thereby reducing carbon dioxide emissions and energy costs. In GMENs, network service providers can flexibly place multiple virtual network functions (VNFs) that form a service function chain (SFC) in a specific order on geographically distributed edge nodes based on the level of harvested green energy, providing customized and sustainable network services for users. To meet the diversified availability requirements of users, backup SFCs need to be provided in addition to the primary SFC. These backup SFCs can be activated for providing uninterrupted services when the primary SFC is unavailable. However, due to the dynamic nature of wireless communication links, the uncertainty and unpredictability of green energy, and the limited resources available at edge nodes, optimizing the VNF placement and route traffic in real-time is challenging to minimize energy costs of all nodes and form expected SFCs with higher availability than user demand value. In this paper, the above problem is first formulated as an integer nonlinear programming and proven to be NP-hard. Then, it is discretized into a sequence of one-slot optimization problems to handle real-time changes in green energy and link availability. Finally, an online approximation strategy with a constant approximation ratio is proposed to solve the one-slot problems in polynomial time. This is the first study into online link availability-aware VNF placement and traffic routing problems in GMENs, motivated by sustainability concerns. The evaluation results indicate that the proposed scheme can ensure service availability while reducing the energy costs of all edge nodes and has achieved better performance when compared with other state-of-the-art methods.

## QG093 · `10.1109/tii.2020.2978946`

- **Título:** Dynamic Resource Allocation and Computation Offloading for IoT Fog Computing System
- **Año:** 2021
- **Autores:** no constan
- **DOI:** 10.1109/tii.2020.2978946

Fog computing system is able to facilitate computation-intensive applications and emerges as one of the promising technology for realizing the Internet of Things (IoT). By offloading the computational tasks to the fog node (FN) at the network edge, both the service latency and energy consumption can be improved, which is significant for industrial IoT applications. However, the dynamics of computational resource usages in the FN, the radio environment and the energy in the battery of IoT devices make the offloading mechanism design become challenging. Therefore, in this article, we propose a dynamic optimization scheme for the IoT fog computing system with multiple mobile devices (MDs), where the radio and computational resources, and offloading decisions, can be dynamically coordinated and allocated with the variation of radio resources and computation demands. Specifically, with the objective to minimize the system cost related to latency, energy consumption, and weights of MDs, we propose a joint computation offloading and radio resource allocation algorithm based on Lyapunov optimization. Through minimizing the derived upper bound of the Lyapunov drift-plus-penalty function, we divide the main problem into several subproblems at each time slot and address them accordingly. Through performance evaluation, the effectiveness of the proposed scheme can be verified.

## QG094 · `10.1109/tii.2020.2985030`

- **Título:** Energy-Efficient Workflow Scheduling Using Container-Based Virtualization in Software-Defined Data Centers
- **Año:** 2020
- **Autores:** no constan
- **DOI:** 10.1109/tii.2020.2985030

Workflow scheduling is one of the most difficult tasks due to the variation in the traffic flows generated from diverse cloud applications. Hence, in this article, a container-based virtualization is used to design an energy-efficient workflow scheduling in software-defined data centers. The containers provide the flexibility to the applications to access the underlying resource as per their requirements. Moreover, a runtime scheduler is responsible to handle all the scheduling decisions in the proposed workflow scheduling scheme. Even more, a doubly linked list-based access mechanism is used to provide access to the servers and virtual machines by traversing both ways. Finally, a hashing scheme is used to select an ideal location for the allocation of the containers. The proposed scheme is evaluated with respect to different performance metrics (makespan, execution time, fault tolerance, energy consumption, etc.) on the real data traces. The results obtained depict the superiority of the proposed scheme in comparison to the other existing schemes of its category.

## QG095 · `10.1109/tii.2020.3001067`

- **Título:** Energy-Aware Marine Predators Algorithm for Task Scheduling in IoT-Based Fog Computing Applications
- **Año:** 2021
- **Autores:** no constan
- **DOI:** 10.1109/tii.2020.3001067

To improve the quality of service (QoS) needed by several applications areas, the Internet of Things (IoT) tasks are offloaded into the fog computing instead of the cloud. However, the availability of ongoing energy heads for fog computing servers is one of the constraints for IoT applications because transmitting the huge quantity of the data generated using IoT devices will produce network bandwidth overhead and slow down the responsive time of the statements analyzed. In this article, an energy-aware model basis on the marine predators algorithm (MPA) is proposed for tackling the task scheduling in fog computing (TSFC) to improve the QoSs required by users. In addition to the standard MPA, we proposed the other two versions. The first version is called modified MPA (MMPA), which will modify MPA to improve their exploitation capability by using the last updated positions instead of the last best one. The second one will improve MMPA by the ranking strategy based reinitialization and mutation toward the best, in addition to reinitializing, the half population randomly after a predefined number of iterations to get rid of local optima and mutated the last half toward the best-so-far solution. Accordingly, MPA is proposed to solve the continuous one, whereas the TSFC is considered a discrete one, so the normalization and scaling phase will be used to convert the standard MPA into a discrete one. The three versions are proposed with some other metaheuristic algorithms and genetic algorithms based on various performance metrics such as energy consumption, makespan, flow time, and carbon dioxide emission rate. The improved MMPA could outperform all the other algorithms and the other two versions.

## QG096 · `10.1109/tii.2021.3114300`

- **Título:** An Effective Edge-Intelligent Service Placement Technology for 5G-and-Beyond Industrial IoT
- **Año:** 2022
- **Autores:** no constan
- **DOI:** 10.1109/tii.2021.3114300

With the rapid development of wireless communication, traditional cloud computing cannot fully support low-latency services, especially in sensor networks. Mobile edge computing (MEC) can improve the quality of experience of end users and save the energy consumption of mobile end devices by providing computing resources and storage space. However, it may cause discontinuity of services if these mobile end devices roam around different MEC servers’ areas. To solve the aforementioned problem, in this article, we propose an effective edge-intelligent service placement algorithm (EISPA), which transforms the service placement problem into finding a globally optimal solution via nature-inspired particle swarm optimization (PSO). Moreover, we use a shrinkage factor and combine it with the simulated annealing (SA) algorithm to adjust the position of particles in our algorithm, which aims to avoid falling into an optimal local solution to a certain extent. Performance analysis results show that the EISPA is approaching the optimal enumeration collaborative computation offloading algorithm, and system cost under energy constraints is 83.6%, 20.4%, and 20.3% lower than that in Only Local, Finding the Nearest Edge, and the genetic SA-based PSO algorithms, respectively, which proves that the EISPA has better performance.

## QG097 · `10.1109/tits.2021.3059455`

- **Título:** Large-Scale Many-Objective Deployment Optimization of Edge Servers
- **Año:** 2021
- **Autores:** no constan
- **DOI:** 10.1109/tits.2021.3059455

The development of the Internet of Vehicles (IoV) has made transportation systems into intelligent networks. However, with the increase in vehicles, an increasing number of data need to be analyzed and processed. Roadside units (RSUs) can offload the data collected from vehicles to remote cloud servers for processing, but they cause significant network latency and are unfriendly to applications that require real-time information. Edge computing (EC) brings low service latency to users. There are many studies on computing offloading strategies for vehicles or other mobile devices to edge servers (ESs), and the deployment of ESs cannot be ignored. In this paper, the placement problem of ESs in the IoV is studied, and the six-objective ES deployment optimization model is constructed by simultaneously considering transmission delay, workload balancing, energy consumption, deployment costs, network reliability, and ES quantity. In addition, the deployment problem of ESs is optimized by a many-objective evolutionary algorithm. By comparing with the state-of-the-art methods, the effectiveness of the algorithm and model is verified.

## QG098 · `10.1109/tmlcn.2024.3479109`

- **Título:** NeIL: Intelligent Replica Selection for Distributed Applications
- **Año:** 2024
- **Autores:** no constan
- **DOI:** 10.1109/tmlcn.2024.3479109

Distributed applications such as cloud gaming, streaming, etc., are increasingly using edge-to-cloud infrastructure for high availability and performance. While edge infrastructure brings services closer to the end-user, the number of sites on which the services need to be replicated has also increased. This makes replica selection challenging for clients of the replicated services. Traditional replica selection methods including anycast based methods and DNS re-directions are performance agnostic, and clients experience degraded network performance when network performance dynamics are not considered in replica selection. In this work, we present a client-side replica selection framework NeIL, that enables network performance aware replica selection. We propose to use bandits with experts based Multi-Armed Bandit (MAB) algorithms and adapt these algorithms for replica selection at individual clients without centralized coordination. We evaluate our approach using three different setups including a distributed Mininet setup where we use publicly available network performance data from the Measurement Lab (M-Lab) to emulate network conditions, a setup where we deploy replica servers on AWS, and finally we present results from a global enterprise deployment. Our experimental results show that in comparison to greedy selection, NeIL performs better than greedy for 45% of the time and better than or equal to greedy selection for 80% of the time resulting in a net gain in end-to-end network performance. On AWS, we see similar results where NeIL performs better than or equal to greedy for 75% of the time. We have successfully deployed NeIL in a global enterprise remote device management service with over 4000 client devices and our analysis shows that NeIL achieves significantly better tail service quality by cutting the $99th$ percentile tail latency from 5.6 seconds to 1.7 seconds.

## QG099 · `10.1109/tnse.2020.3021792`

- **Título:** Joint Computation Offloading and Scheduling Optimization of IoT Applications in Fog Networks
- **Año:** 2020
- **Autores:** no constan
- **DOI:** 10.1109/tnse.2020.3021792

In recent times, fog computing becomes an emerging technology that can exhilarate the cloud services towards the network edge for increasing the speeds up of various Internet-of-Things (IoT) applications. In this context, integrating priority-aware scheduling and data offloading allow the service providers to efficiently handle a large number of real-time IoT applications and enhance the capability of the fog networks. But the energy consumption has become skyrocketing, and it gravely affects the performance of the fog networks. To address this issue, in this paper, we introduce an Energy-Efficient Task Offloading (EETO) policy combined with a hierarchical fog network for handling energy-performance trade-off by jointly scheduling and offloading the real-time IoT applications. To achieve this objective, we formulate a heuristic technique for assigning a priority on each incoming task and formulate a stochastic-aware data offloading issue with an efficient virtual queue stability approach, namely the Lyapunov optimization technique. The proposed technique utilizes the current state information for minimizing the queue waiting time and overall energy consumption while meeting drift-plus-penalty. Furthermore, a constraint restricted progressive online task offloading policy is incurred to mitigate the backlog tasks of the queues. Extensive simulation with various Quality-of-Service (QoS) parameters signifies that the proposed EETO mechanism performs better and saves about 23.79% of the energy usage as compared to the existing ones.

## QG100 · `10.1109/tnsm.2021.3069993`

- **Título:** Dynamic Offloading and Resource Scheduling for Mobile-Edge Computing With Energy Harvesting Devices
- **Año:** 2021
- **Autores:** no constan
- **DOI:** 10.1109/tnsm.2021.3069993

Driven by Internet of Things (IoT) and 5G communication technologies, the paradigm of mobile computing has changed from centralized mobile cloud computing to distributed mobile edge computing (MEC). Narrowing the gap between high quality of service (QoS) requirements and limited computing resources, and improving the utilization of computing resources between IoT devices and edge servers have become key issues. In this paper, we formulate a stochastic optimization problem involving dynamic offloading and resource scheduling between the local devices, base station (BS) and the back-end cloud. The goal is to minimize the consumption of energy and computing resources in the MEC system with energy harvesting (EH) devices, while meeting the QoS requirements of IoT devices. In order to solve this stochastic optimization problem, we convert it into a deterministic optimization problem, and propose an online dynamic offloading and resource scheduling algorithm (DORS) based on Lyapunov optimization theory. It is proved that the DORS algorithm can effectively balance the relationship between scheduling cost and MEC system’s performance. The comparison experiments show the effectiveness of the DORS algorithm in reducing the energy consumption.

## QG101 · `10.1109/tnsm.2021.3096673`

- **Título:** Multi-Agent DRL for Task Offloading and Resource Allocation in Multi-UAV Enabled IoT Edge Network
- **Año:** 2021
- **Autores:** no constan
- **DOI:** 10.1109/tnsm.2021.3096673

The Internet of Things (IoT) edge network has connected lots of heterogeneous smart devices, thanks to unmanned aerial vehicles (UAVs) and their groundbreaking emerging applications. Limited computational capacity and energy availability have been major factors hindering the performance of edge user equipment (UE) and IoT devices in IoT edge networks. Besides, the edge base station (BS) with the computation server is allowed massive traffic and is vulnerable to disasters. The UAV is a promising technology that provides aerial base stations (ABSs) to assist the edge network in enhancing the ground network performance, extending network coverage, and offloading computationally intensive tasks from UEs or IoT devices. In this paper, we deploy a clustered multi-UAV to provide computing task offloading and resource allocation services to IoT devices. We propose a multi-agent deep reinforcement learning (MADRL)-based approach to minimize the overall network computation cost while ensuring the quality of service (QoS) requirements of IoT devices or UEs in the IoT network. We formulate our problem as a natural extension of the Markov decision process (MDP) concerning stochastic game, to minimize the long-term computation cost in terms of energy and delay. We consider the stochastic time-varying UAVs’ channel strength and dynamic resource requests to obtain optimal resource allocation policies and computation offloading in aerial to ground (A2G) network infrastructure. Simulation results show that our proposed MADRL method reduces the average costs by 38.643%, and 55.621% and increases the reward by 58.289% and 85.289% compared with the different single agent DRL and heuristic schemes, respectively.

## QG102 · `10.1109/tnsm.2024.3443872`

- **Título:** Joint Optimization of Microservice Deployment and Routing in Edge via Multi-Objective Deep Reinforcement Learning
- **Año:** 2024
- **Autores:** no constan
- **DOI:** 10.1109/tnsm.2024.3443872

Edge computing technologies with container-based microservice architectures promise to provide stable and low-latency services for large-scale and complex edge applications. However, due to the limited CPU and storage resources in edge computing scenarios, the coarse-grained service deployment on edge nodes causes performance bottlenecks. In addition, the effective deployment of microservices is tightly correlated with request routing, but the current research ignores the joint optimization of multi-instance deployment and routing. In this paper, we first model the problem of jointly optimizing service deployment and routing in a dynamically changing environment with multi-edge network collaboration based on a queuing network analysis. Secondly, we design heuristic algorithms to scale microservice instances horizontally in dynamic user request states. In addition, we propose a reinforcement learning algorithm based on reward shaping (RSPPO) to minimize user waiting delay and edge network resource consumption. We also solve the microservice deployment and request routing problem for multi-edge collaboration to achieve load balancing among edge nodes. Finally, extensive experiments verify the significant and extensive effectiveness of our algorithm.

## QG103 · `10.1109/tpds.2021.3087349`

- **Título:** COSCO: Container Orchestration Using Co-Simulation and Gradient Based Optimization for Fog Computing Environments
- **Año:** 2022
- **Autores:** no constan
- **DOI:** 10.1109/tpds.2021.3087349

Intelligent task placement and management of tasks in large-scale fog platforms is challenging due to the highly volatile nature of modern workload applications and sensitive user requirements of low energy consumption and response time. Container orchestration platforms have emerged to alleviate this problem with prior art either using heuristics to quickly reach scheduling decisions or AI driven methods like reinforcement learning and evolutionary approaches to adapt to dynamic scenarios. The former often fail to quickly adapt in highly dynamic environments, whereas the latter have run-times that are slow enough to negatively impact response time. Therefore, there is a need for scheduling policies that are both reactive to work efficiently in volatile environments and have low scheduling overheads. To achieve this, we propose a Gradient Based Optimization Strategy using Back-propagation of gradients with respect to Input (GOBI). Further, we leverage the accuracy of predictive digital-twin models and simulation capabilities by developing a Coupled Simulation and Container Orchestration Framework (COSCO). Using this, we create a hybrid simulation driven decision approach, GOBI*, to optimize Quality of Service (QoS) parameters. Co-simulation and the back-propagation approaches allow these methods to adapt quickly in volatile environments. Experiments conducted using real-world data on fog applications using the GOBI and GOBI* methods, show a significant improvement in terms of energy consumption, response time, Service Level Objective and scheduling time by up to 15, 40, 4, and 82 percent respectively when compared to the state-of-the-art algorithms.

## QG104 · `10.1109/tpds.2021.3128037`

- **Título:** Adaptive Resource Efficient Microservice Deployment in Cloud-Edge Continuum
- **Año:** 2022
- **Autores:** no constan
- **DOI:** 10.1109/tpds.2021.3128037

User-facing services are now evolving towards the microservice architecture where a service is built by connecting multiple microservice stages. Since the entire service is heavy, the microservice architecture shows the opportunity to only offload some microservice stages to the edge devices that are close to the end users. However, emerging techniques often result in the violation of Quality-of-Service (QoS) of microservice-based services in cloud-edge continuum, as they do not consider the communication overhead or the resource contention between microservices and external co-located tasks. We propose Nautilus, a runtime system that effectively deploys microservice-based user-facing services in cloud-edge continuum. Nautilus ensures the QoS of microservice-based user-facing services while minimizing the required computational resources, which is comprised of a communication-aware microservice mapper, a contention-aware resource manager and an IO-sensitive and load-aware microservice migration scheduler. The mapper divides the microservice graph into multiple partitions based on the communication overhead and maps the partitions to appropriate nodes. On each node, the resource manager determines the optimal resource allocation for its microservices based on reinforcement learning that may capture the complex contention behaviors. Once the microservices are suffered from external IO pressure, the IO-sensitive microservice scheduler migrates the critical one to idle nodes. Furthermore, when the load of microservices changes dynamically, the load-aware microservice scheduler migrates microservices from busy nodes to idle ones to ensure the QoS goal of the entire service. Our experimental results show that Nautilus can guarantee the required QoS target under external shared resources contention while the state-of-the-art suffers from QoS violations. Meanwhile, Nautilus reduces the computational resource usage by 23.9% and the network bandwidth usage by 53.4%, while achieving the required 99%-ile latency.

## QG105 · `10.1109/tsc.2022.3186099`

- **Título:** Heterogeneous Computational Resource Allocation for NOMA: Toward Green Mobile Edge-Computing Systems
- **Año:** 2023
- **Autores:** no constan
- **DOI:** 10.1109/tsc.2022.3186099

Mobile Edge Computing (MEC) is a viable solution in response to the growing demand for broadband services in the new-generation heterogeneous systems. The dense deployment of small cell networks is a key feature of next-generation radio access networks aimed at providing the necessary capacity increase. Nonetheless, the problem of green networking and service computing will be of great importance in the downlink, because the uncontrolled installation of too many small cells may increase operational costs and emit more carbon dioxide. In addition, given the resource and computational limitation of the user layer, energy efficiency (EE) and fairness assurance are critical issues in MEC-based cellular systems. Considering the user fairness criteria, this paper proposes a dynamic optimization model which maximizes the total UL/DL EE along with satisfying the necessary QoS constraints. Based on the non-convex characteristics of the EE maximization problem, the mathematical model can be divided into two separate subproblems, i.e., computational carrier scheduling and resource allocation. So that, a subgradient method is applied for the computational resource allocation and also successive convex approximation (SCA) and dual decomposition methods are adopted to solve the max-min fairness problem. The simulation results exhibit considerable EE improvement for various traffic models in addition to guaranteeing the fairness requirements. It also proved that the proposed computational partitioning scheme managed to significantly improve the total throughput for mobile computing services.

## QG106 · `10.1109/tsc.2024.3479909`

- **Título:** Winning at the Starting Line: Unreliable Data Replica Selection for Edge Data Integrity Verification
- **Año:** 2024
- **Autores:** no constan
- **DOI:** 10.1109/tsc.2024.3479909

<underline>M</underline>obile <underline>E</underline>dge <underline>C</underline>omputing (MEC) is an emerging technology, where App vendors are allowed to cache multiple data replicas on geographically distributed edge servers to serve adjacent mobile subscribers. However, this benefit introduces an extra workload for edge servers and App vendors, as they must audit the integrity of multiple data replicas periodically considering various threats caused by distributed and dynamic MEC environments. The large-scale growth of data replicas certainly is a challenge to design more efficient <underline>E</underline>dge <underline>D</underline>ata <underline>I</underline>ntegrity (EDI) verification approaches. Existing solutions are mostly limited to improving efficiency by optimizing proof generation and verification methods, while the improvement is still far from satisfactory due to adopting indiscriminate inspection philosophy (checking all data replicas without discrimination). In this paper, we make the first attempt to abstract a pre-processing phase and correspondingly study the <underline>U</underline>nreliable data <underline>R</underline>eplica <underline>S</underline>election (URS) problem. It can be seamlessly integrated into existing EDI solutions by solving the URS problem at the start of each verification round. Such pre-selection can significantly enhance overall EDI verification efficiency by incorporating the cache service <underline>Q</underline>uality <underline>o</underline>f <underline>S</underline>ervice (QoS) and verification success rate, especially in scenarios with a large number of data replicas. Specifically, we first formalize the URS problem as a constrained optimization problem, and further prove its <inline-formula><tex-math notation="LaTeX">$\mathcal {NP}$</tex-math><alternatives><mml:math><mml:mi mathvariant="script">NP</mml:mi></mml:math><inline-graphic xlink:href="gao-ieq1-3479909.gif"/></alternatives></inline-formula> -hardness. To address the problem efficiently, we transform it into an easy-to-handle form and develop a <underline>P</underline>riority-based approach named URS-P. Both theoretical analysis and experimental evaluation validate the effectiveness and efficiency of our proposed solution.

## QG107 · `10.1109/tvt.2020.2968343`

- **Título:** Energy-Efficient UAV-Assisted Mobile Edge Computing: Resource Allocation and Trajectory Optimization
- **Año:** 2020
- **Autores:** no constan
- **DOI:** 10.1109/tvt.2020.2968343

In this paper, we study unmanned aerial vehicle (UAV) assisted mobile edge computing (MEC) with the objective to optimize computation offloading with minimum UAV energy consumption. In the considered scenario, a UAV plays the role of an aerial cloudlet to collect and process the computation tasks offloaded by ground users. Given the service requirements of users, we aim to maximize UAV energy efficiency by jointly optimizing the UAV trajectory, the user transmit power, and computation load allocation. The resulting optimization problem corresponds to nonconvex fractional programming, and the Dinkelbach algorithm and the successive convex approximation (SCA) technique are adopted to solve it. Furthermore, we decompose the problem into multiple subproblems for distributed and parallel problem solving. To cope with the case when the knowledge of user mobility is limited, we adopt a spatial distribution estimation technique to predict the location of ground users so that the proposed approach can still be applied. Simulation results demonstrate the effectiveness of the proposed approach for maximizing the energy efficiency of UAV.

## QG108 · `10.1109/tvt.2020.3040596`

- **Título:** Energy-Latency Tradeoff for Dynamic Computation Offloading in Vehicular Fog Computing
- **Año:** 2020
- **Autores:** no constan
- **DOI:** 10.1109/tvt.2020.3040596

Vehicular Fog Computing (VFC) provides solutions to relieves overload cloudlet nodes, reduces service latency during peak times, and saves energy for battery-powered cloudlet nodes by offloading user tasks to a vehicle (vehicular node) by exploiting the under-utilized computation resources of nearby vehicular node. However, the wide deployment of VFC still confronts several critical challenges: lack of energy-latency tradeoff and efficient resource allocation mechanisms. In this paper, we address the challenges and provide an Energy-efficient dynamic Computation Offloading and resources allocation Scheme (ECOS) to minimize energy consumption and service latency. We first formulate the ECOS problem as a joint energy and latency cost minimization problem while satisfying vehicular node mobility and end-to-end latency deadline constraints. We then propose an ECOS scheme with three phases. In the first phase, we propose an overload cloudlet node detection policy based on resource utilization. In the second phase, we propose a computational offloading selection policy to select a task from an overloaded cloudlet node for offloading, which minimizes offloading cost and the risk of overload. Next, we propose a heuristic approach to solve the resource allocation problem between the vehicular node and selected user tasks for energy-latency tradeoff. Extensive simulations have been conducted under realistic highway and synthetic scenarios to examine the ECOS scheme's performance. In comparison, our proposed scheme outperforms the existing schemes in terms of energy-saving, service latency, and joint energy-latency cost.

## QG109 · `10.1109/tvt.2020.3040645`

- **Título:** Energy-Minimization Task Offloading and Resource Allocation for Mobile Edge Computing in NOMA Heterogeneous Networks
- **Año:** 2020
- **Autores:** no constan
- **DOI:** 10.1109/tvt.2020.3040645

Mobile edge computing (MEC) has been regarded as a promising technology to improve the quality of service (QoS) of users by offloading their computation-intensive and delay-sensitive tasks to the wireless network edge. Furthermore, applying non-orthogonal multiple access (NOMA) technology in heterogeneous networks (HetNets) has become a trend to improve system throughput and spectrum efficiency. Exploiting these benefits, we investigate the joint task offloading and resource allocation problem for MEC in NOMA-based HetNets. To minimize the energyconsumption of all users, we jointly consider task offloading decision, local CPU frequency scheduling, power control, computation resource and subchannel resource allocation. The optimization problem is challenging due to the combinatorial nature of the offloading decision and its strong coupling with the resource allocation. We thus decouple the problem into two sub-problems of offloading decision and resource allocation, and propose an efficient approach to find the joint solution by solving these two sub-problems iteratively. Simulation results show that the proposed approach can achieve a near optimal performance, and outperform other benchmark approaches in terms of saving energy consumption of all users with an acceptable complexity.

## QG110 · `10.1109/tvt.2021.3108508`

- **Título:** Energy-Aware Task Offloading and Resource Allocation for Time-Sensitive Services in Mobile Edge Computing Systems
- **Año:** 2021
- **Autores:** no constan
- **DOI:** 10.1109/tvt.2021.3108508

Mobile Edge Computing (MEC) is a promising architecture to reduce the energy consumption of mobile devices and provide satisfactory quality-of-service to time-sensitive services. How to jointly optimize task offloading and resource allocation to minimize the energy consumption subject to the latency requirement remains an open problem, which motivates this paper. When the latency constraint is taken into account, the optimization variables, including offloading ratio, transmission power, and subcarrier and computing resource allocation, are strongly coupled. To address this issue, we first decompose the original problem into three subproblems named as offloading ratio selection, transmission power optimization, and subcarrier and computing resource allocation. Then, we propose an iterative algorithm to deal with them in a sequence. To be specific, we derive the closed-form solution of offloading ratios, employ the equivalent parametric convex programming to obtain the optimal power allocation policy, and deal with subcarrier and computing resource allocation by the primal-dual method. Simulation results demonstrate that the proposed algorithm can save 20%–40% energy compared with the reference schemes, and can converge to local optimal solutions.

## QG111 · `10.1109/ucc56403.2022.00044`

- **Título:** A proactive energy-aware auto-scaling solution for edge-based infrastructures
- **Año:** 2022
- **Autores:** no constan
- **DOI:** 10.1109/ucc56403.2022.00044

Proactive auto-scaling mechanisms in edge-based infrastructures can anticipate user service requests by allocating computing resources while supporting the quality of service needed by a vast range of applications requiring, e.g., a low latency or response time. However, managing the dynamic needs of user service requests is challenging due to the edge infrastructure’s heterogeneity and dynamic nature. Also, minimizing global energy consumption is a must in today’s systems, which should be addressed inherently as part of any resource scaling solution. This paper presents a proactive horizontal auto-scaling framework for edge infrastructures, which takes into account both the base (idle) and dynamic (due to application execution) energy consumption of edge nodes, as well as of the node scaling mechanism. Simulations were performed with the EdgeCloudSim simulator with a workload provided by Shanghai Telecom and the results show up to a 92.5% decrease in energy consumption, a failed request rate of up to 0%, and reasonable execution times of the auto-scaling process for different problem sizes.

## QG112 · `10.1109/wetice64632.2024.00024`

- **Título:** RADIANCE: A CASE Tool For Green Software Design
- **Año:** 2024
- **Autores:** no constan
- **DOI:** 10.1109/wetice64632.2024.00024

(sin resumen disponible en OpenAlex, Semantic Scholar ni Crossref)

## QG113 · `10.1145/3373017.3373030`

- **Título:** A Bandwidth and Latency Based Replica Selection Mechanism for Data-Intensive Workflow Applications in the Multi-Cloud Environment
- **Año:** 2020
- **Autores:** no constan
- **DOI:** 10.1145/3373017.3373030

Data-intensive workflow applications need effective data management strategies to handle large amount of data generated. To fit this goal, data replication is one of the most significant strategies to balance the data access load and improve the quality of services. The replica selection strategy can help users decide which replica is the most suitable to access. This paper proposes a bandwidth and latency based replica selection mechanism (namely, BLRS) to avoid potential network overloading issues and increase the number of concurrent-running instances in the multi-cloud environment. The simulation results show that our BLRS mechanism can significantly increase the number of concurrent-running workflow instances, in comparison with the least response time replica selection, on the traditional three-replica placement basis.

## QG114 · `10.1145/3423211.3425683`

- **Título:** Fifer: Tackling Resource Underutilization in the Serverless Era
- **Año:** 2020
- **Autores:** no constan
- **DOI:** 10.1145/3423211.3425683

(sin resumen disponible en OpenAlex, Semantic Scholar ni Crossref)

## QG115 · `10.1145/3445814.3446693`

- **Título:** Sinan: ML-based and QoS-aware resource management for cloud microservices
- **Año:** 2021
- **Autores:** no constan
- **DOI:** 10.1145/3445814.3446693

Cloud applications are increasingly shifting from large monolithic services, to large numbers of loosely-coupled, specialized microservices. Despite their advantages in terms of facilitating development, deployment, modularity, and isolation, microservices complicate resource management, as dependencies between them introduce backpressure effects and cascading QoS violations. We present Sinan, a data-driven cluster manager for interactive cloud microservices that is online and QoS-aware. Sinan leverages a set of scalable and validated machine learning models to determine the performance impact of dependencies between microservices, and allocate appropriate resources per tier in a way that preserves the end-to-end tail latency target. We evaluate Sinan both on dedicated local clusters and large-scale deployments on Google Compute Engine (GCE) across representative end-to-end applications built with microservices, such as social networks and hotel reservation sites. We show that Sinan always meets QoS, while also maintaining cluster utilization high, in contrast to prior work which leads to unpredictable performance or sacrifices resource efficiency. Furthermore, the techniques in Sinan are explainable, meaning that cloud operators can yield insights from the ML models on how to better deploy and design their applications to reduce unpredictable performance.

## QG116 · `10.1145/3460352`

- **Título:** SLO-Aware Inference Scheduler for Heterogeneous Processors in Edge Platforms
- **Año:** 2021
- **Autores:** no constan
- **DOI:** 10.1145/3460352

With the proliferation of applications with machine learning (ML), the importance of edge platforms has been growing to process streaming sensor, data locally without resorting to remote servers. Such edge platforms are commonly equipped with heterogeneous computing processors such as GPU, DSP, and other accelerators, but their computational and energy budget are severely constrained compared to the data center servers. However, as an edge platform must perform the processing of multiple machine learning models concurrently for multimodal sensor data, its scheduling problem poses a new challenge to map heterogeneous machine learning computation to heterogeneous computing processors. Furthermore, processing of each input must provide a certain level of bounded response latency, making the scheduling decision critical for the edge platform. This article proposes a set of new heterogeneity-aware ML inference scheduling policies for edge platforms. Based on the regularity of computation in common ML tasks, the scheduler uses the pre-profiled behavior of each ML model and routes requests to the most appropriate processors. It also aims to satisfy the service-level objective (SLO) requirement while reducing the energy consumption for each request. For such SLO supports, the challenge of ML computation on GPUs and DSP is its inflexible preemption capability. To avoid the delay caused by a long task, the proposed scheduler decomposes a large ML task to sub-tasks by its layer in the DNN model.

## QG117 · `10.1145/3472883.3486992`

- **Título:** Kraken: Adaptive Container Provisioning for Deploying Dynamic DAGs in Serverless Platforms
- **Año:** 2021
- **Autores:** no constan
- **DOI:** 10.1145/3472883.3486992

The growing popularity of microservices has led to the proliferation of online cloud service-based applications, which are typically modelled as Directed Acyclic Graphs (DAGs) comprising of tens to hundreds of microservices. The vast majority of these applications are user-facing, and hence, have stringent SLO requirements. Serverless functions, having short resource provisioning times and instant scalability, are suitable candidates for developing such latency-critical applications. However, existing serverless providers are unaware of the workflow characteristics of application DAGs, leading to container over-provisioning in many cases. This is further exacerbated in the case of dynamic DAGs, where the function chain for an application is not known a priori. Motivated by these observations, we propose Kraken, a workflow-aware resource management framework that minimizes the number of containers provisioned for an application DAG while ensuring SLO-compliance. We design and implement Kraken on OpenFaaS and evaluate it on a multi-node Kubernetes-managed cluster. Our extensive experimental evaluation using DeathStarbench workload suite and real-world traces demonstrates that Kraken spawns up to 76% fewer containers, thereby improving container utilization and saving cluster-wide energy by up to 4x and 48%, respectively, when compared to state-of-the art schedulers employed in serverless platforms.

## QG118 · `10.1145/3472883.3486999`

- **Título:** SHOWAR
- **Año:** 2021
- **Autores:** no constan
- **DOI:** 10.1145/3472883.3486999

Microservices architecture have been widely adopted in designing distributed cloud applications where the application is decoupled into multiple small components (i.e. "microservices"). One of the challenges in deploying microservices is finding the optimal amount of resources (i.e. size) and the number of instances (i.e. replicas) for each microservice in order to maintain a good performance as well as prevent resource wastage and under-utilization which is not cost-effective. This paper presents SHOWAR, a framework that configures the resources by determining the number of replicas (horizontal scaling) and the amount of CPU and Memory for each microservice (vertical scaling). For vertical scaling, SHOWAR uses empirical variance in the historical resource usage to find the optimal size and mitigate resource wastage. For horizontal scaling, SHOWAR uses basic ideas from control theory along with kernel level performance metrics. Additionally, once the size for each microservice is found, SHOWAR bridges the gap between optimal resource allocation and scheduling by generating affinity rules (i.e. hints) for the scheduler to further improve the performance. Our experiments, using a variety of microservice applications and real-world workloads, show that, compared to the state-of-the-art autoscaling and scheduling systems, SHOWAR on average improves the resource allocation by up to 22% while improving the 99th percentile end-to-end user request latency by 20%.

## QG119 · `10.1145/3493229.3493306`

- **Título:** FADE
- **Año:** 2021
- **Autores:** no constan
- **DOI:** 10.1145/3493229.3493306

Lately, more and more applications are deployed on heterogeneous, power-constrained edge-computing devices. Bringing computation closer to the data, contributes both to latency and energy consumption reduction due to the elimination of excessive data transfers. However, while the main concern in such environments is the minimization of energy consumption, the heterogeneity in compute resources found at the edge may lead to Quality of Service (QoS) violations. At the same time, Serverless computing, the next frontier of Cloud computing has emerged to offer unprecedented elasticity by utilizing fine-grained, stateless functions. The reduction in the execution time and the modest memory footprint of such decomposed applications, allow for fine-grained resource multiplexing. In this work, we propose a methodology for application decomposition into fine-grained functions and energy-aware function placement on a cluster of edge devices subject to user-specified QoS guarantees.

## QG120 · `10.1145/3502181.3531460`

- **Título:** Practical Efficient Microservice Autoscaling with QoS Assurance
- **Año:** 2022
- **Autores:** no constan
- **DOI:** 10.1145/3502181.3531460

Cloud applications are increasingly moving away from monolithic services to agile microservices-based deployments. However, efficient resource management for microservices poses a significant hurdle due to the sheer number of loosely coupled and interacting components. The interdependencies between various microservices make existing cloud resource autoscaling techniques ineffective. Meanwhile, machine learning (ML) based approaches that try to capture the complex relationships in microservices require extensive training data and cause intentional SLO violations. Moreover, these ML-heavy approaches are slow in adapting to dynamically changing microservice operating environments. In this paper, we propose PEMA (Practical Efficient Microservice Autoscaling), a lightweight microservice resource manager that finds efficient resource allocation through opportunistic resource reduction. PEMA's lightweight design enables novel workload-aware and adaptive resource management. Using three prototype microservice implementations, we show that PEMA can find efficient resource allocation and save up to 33% resources compared to the commercial rule-based resource allocations.

## QG121 · `10.1145/3503047.3503088`

- **Título:** Cloud-Based Smart Energy Framework for Accelerated Data Analytics with Parallel Computing of Orchestrated Containers: Study Case of CU-BEMS
- **Año:** 2021
- **Autores:** no constan
- **DOI:** 10.1145/3503047.3503088

This paper proposes a practical smart energy framework for data analytic on energy management system at Chulalongkorn University, called CU-BEMS. This serves as an example of demand-sided smart energy application that copes with the challenges of big data analytic and real-time processing needs. The framework is based on the divide and conquer paradigm to accelerate data analytics with parallel computing. The workload is containerized and deployed on the Kubernetes cloud facility of our internationally collaborated IoTcloudServe@TEIN playground. With this playground, the workload scalability and portability can be achieved. Applying the proposed framework, this paper reports on a practical data log analysis to determine the wasted energy consumption. Based on the experimental result, the wasted energy consumption of the whole data set of CU-BEMS's communication research laboratory area from March 2014 to August 2017 can be computed within 81 seconds by using 32 cores running in parallel. The framework is expected to serve as a basis template for further research ongoing at CU-BEMS and smart energy applications that can be computationally enhanced by data analytic pipelining with containerized services as orchestrated by Kubernetes.

## QG122 · `10.1145/3567955.3567964`

- **Título:** Erms: Efficient Resource Management for Shared Microservices with SLA Guarantees
- **Año:** 2022
- **Autores:** no constan
- **DOI:** 10.1145/3567955.3567964

A common approach to improving resource utilization in data centers is to adaptively provision resources based on the actual workload. One fundamental challenge of doing this in microservice management frameworks, however, is that different components of a service can exhibit significant differences in their impact on end-to-end performance. To make resource management more challenging, a single microservice can be shared by multiple online services that have diverse workload patterns and SLA requirements. We present an efficient resource management system, namely Erms, for guaranteeing SLAs in shared microservice environments. Erms profiles microservice latency as a piece-wise linear function of the workload, resource usage, and interference. Based on this profiling, Erms builds resource scaling models to optimally determine latency targets for microservices with complex dependencies. Erms also designs new scheduling policies at shared microservices to further enhance resource efficiency. Experiments across microservice benchmarks as well as trace-driven simulations demonstrate that Erms can reduce SLA violation probability by 5× and more importantly, lead to a reduction in resource usage by 1.6×, compared to state-of-the-art approaches.

## QG123 · `10.1145/3603166.3632240`

- **Título:** Energy-Efficient Resource Management for Real-Time Applications in FaaS Edge Computing Platforms
- **Año:** 2023
- **Autores:** no constan
- **DOI:** 10.1145/3603166.3632240

Edge computing and Function-as-a-Service are two emerging paradigms that enable a timed analysis of data directly in the proximity of cyber-physical systems and users. Function-as-a-service platforms deployed at the edge require mechanisms for resource management and allocation to schedule function execution and to scale the available resources in order to ensure the proper quality of service to applications. Large-scale deployments will also require mechanisms to control the energy consumption of the overall system, to ensure long-term sustainability. In this paper, we propose a technique to schedule function invocations on Edge resources by powering down idle edge nodes during period of low demands. In doing so, our technique aims at reducing the overall energy consumption without incurring in service level agreements violations. Experimental evaluations demonstrate that the proposed approach reduces service level agreement violations by at least 78.1% and energy consumption by at least 62.5% on average using synthetic and real-world datasets w.r.t. different baselines.

## QG124 · `10.1145/3620678.3624644`

- **Título:** Carbon Containers
- **Año:** 2023
- **Autores:** no constan
- **DOI:** 10.1145/3620678.3624644

To reduce their environmental impact, cloud datacenters' are increasingly focused on optimizing applications' carbon-efficiency, or work done per mass of carbon emitted. To facilitate such optimizations, we present Carbon Containers, a simple system-level facility, which extends prior work on power containers, that automatically regulates applications' carbon emissions in response to variations in both their work-load's intensity and their energy's carbon-intensity. Specifically, Carbon Containers enable applications to specify a maximum carbon emissions rate (in g.CO2e/hr), and then transparently enforce this rate via a combination of vertical scaling, container migration, and suspend/resume while maximizing either energy-efficiency or performance. Carbon Containers are especially useful for applications that i) must continue running even during high-carbon periods, and ii) execute in regions with few variations in carbon-intensity. These low-variability regions also tend to have high average carbon-intensity, which increases the importance of regulating carbon emissions. We implement a Carbon Container prototype by extending Linux Containers to incorporate the mechanisms above and evaluate it using real workload traces and carbon-intensity data from multiple regions. We compare Carbon Containers with prior work that regulates carbon emissions by suspending/resuming applications during high/low carbon periods. We show that Carbon Containers are more carbon-efficient and improve performance while maintaining similar carbon emissions.

## QG125 · `10.1155/2022/2131699`

- **Título:** Mayfly Taylor Optimisation-Based Scheduling Algorithm with Deep Reinforcement Learning for Dynamic Scheduling in Fog-Cloud Computing
- **Año:** 2022
- **Autores:** no constan
- **DOI:** 10.1155/2022/2131699

Fog computing domain plays a prominent role in supporting time-delicate applications, which are associated with smart Internet of Things (IoT) services, like smart healthcare and smart city. However, cloud computing is a capable standard for IoT in data processing owing to the high latency restriction of the cloud, and it is incapable of satisfying needs for time-sensitive applications. The resource provisioning and allocation process in fog-cloud structure considers dynamic alternations in user necessities, and also restricted access resources in fog devices are more challenging. The global adoption of IoT-driven applications has led to the rise of fog computing structure, which permits perfect connection for mobile edge and cloud resources. The effectual scheduling of application tasks in fog environments is a challenging task because of resource heterogeneity, stochastic behaviours, network hierarchy, controlled resource abilities, and mobility elements in IoT. The deadline is the most significant challenge in the fog computing structure due to the dynamic variations in user requirement parameters. In this paper, Mayfly Taylor Optimisation Algorithm (MTOA) is developed for dynamic scheduling in the fog-cloud computing model. The developed MTOA-based Deep Q-Network (DQN) showed better performance with energy consumption, service level agreement (SLA), and computation cost of 0.0162, 0.0114, and 0.0855, respectively.

## QG126 · `10.1371/journal.pone.0261856`

- **Título:** Dynamic performance–Energy tradeoff consolidation with contention-aware resource provisioning in containerized clouds
- **Año:** 2022
- **Autores:** no constan
- **DOI:** 10.1371/journal.pone.0261856

Containers have emerged as a more portable and efficient solution than virtual machines for cloud infrastructure providing both a flexible way to build and deploy applications. The quality of service, security, performance, energy consumption, among others, are essential aspects of their deployment, management, and orchestration. Inappropriate resource allocation can lead to resource contention, entailing reduced performance, poor energy efficiency, and other potentially damaging effects. In this paper, we present a set of online job allocation strategies to optimize quality of service, energy savings, and completion time, considering contention for shared on-chip resources. We consider the job allocation as the multilevel dynamic bin-packing problem that provides a lightweight runtime solution that minimizes contention and energy consumption while maximizing utilization. The proposed strategies are based on two and three levels of scheduling policies with container selection, capacity distribution, and contention-aware allocation. The energy model considers joint execution of applications of different types on shared resources generalized by the job concentration paradigm. We provide an experimental analysis of eighty-six scheduling heuristics with scientific workloads of memory and CPU-intensive jobs. The proposed techniques outperform classical solutions in terms of quality of service, energy savings, and completion time by 21.73–43.44%, 44.06–92.11%, and 16.38–24.17%, respectively, leading to a cost-efficient resource allocation for cloud infrastructures.

## QG127 · `10.15439/2021f005`

- **Título:** A Distributed Application Placement and Migration Management Techniques for Edge and Fog Computing Environments
- **Año:** 2021
- **Autores:** no constan
- **DOI:** 10.15439/2021f005

Fog/Edge computing model allows harnessing of resources in the proximity of the Internet of Things (IoT) devices to support various types of latency-sensitive IoT applications. However, due to the mobility of users and a wide range of IoT applications with different resource requirements, it is a challenging issue to satisfy these applications’ requirements. The execution of IoT applications exclusively on one fog/edge server may not be always feasible due to limited resources, while the execution of IoT applications on different servers requires further collaboration and management among servers. Moreover, considering user mobility, some modules of each IoT application may require migration to other servers for execution, leading to service interruption and extra execution costs. In this article, we propose a new weighted cost model for hierarchical fog computing environments, in terms of the response time of IoT applications and energy consumption of IoT devices, to minimize the cost of running IoT applications and potential migrations. Besides, a distributed clustering technique is proposed to enable the collaborative execution of tasks, emitted from application modules, among servers. Also, we propose an application placement technique to minimize the overall cost of executing IoT applications on multiple servers in a distributed manner. Furthermore, a distributed migration management technique is proposed for the potential migration of applications’ modules to other remote servers as the users move along their path. Besides, failure recovery methods are embedded in the clustering, application placement, and migration management techniques to recover from unpredicted failures. The performance results demonstrate that our technique significantly improves its counterparts in terms of placement deployment time, average execution cost of tasks, the total number of migrations, the total number of interrupted tasks, and cumulative migration cost.

## QG128 · `10.17559/tv-20180528134139`

- **Título:** Container-Based Virtualization for Bluetooth Low Energy Sensor Devices in Internet of Things Applications
- **Año:** 2021
- **Autores:** no constan
- **DOI:** 10.17559/tv-20180528134139

Internet of Things (IoT) has become a continuously growing concept with the developments of ubiquitous computing, wireless sensor networks (WSN). With the industry 4.0 revolution, all production activities such as logistics, finance, agriculture, energy and almost all the service and infrastructure applications used by people in the cities we live in will undergo a major change within the IoT paradigm. In this study, a prototype model has been developed and its performance is investigated. Our prototype model can reach the advertisement data of Bluetooth Low Energy sensor devices by using container-based virtualization technology and directly working at layer 2 (L2) of Transmission Control Protocol/Internet Protocol (TCP/IP). Virtualization mechanism for the sensor devices could help to exchange context-aware information with Internet Protocol Version 6 (IPv6) structure. Also with virtualization may emerge interoperable sensor node platforms of heterogeneous environments from different vendors.

## QG129 · `10.21203/rs.3.rs-3053859/v1`

- **Título:** A greedy randomized adaptive search procedure for scheduling IoT tasks in virtualized fog-cloud computing
- **Año:** 2023
- **Autores:** no constan
- **DOI:** 10.21203/rs.3.rs-3053859/v1

Abstract 
         Virtualized fog-cloud computing (VFCC) has become an ideal platform for processing the growing number of emerging Internet of Things (IoT) applications. VFCC resources are provided to IoT applications as a set of virtual machines (VMs). How VMs may be used efficiently for performing IoT tasks with various requirements is a primary challenge considering that they are heterogeneous in terms of processing power, communication delay, and energy consumption. In order to deal with this problem, we initially present a system model for scheduling IoT tasks in VFCCs, that considers not only each task's deadline but also the system's energy consumption. Then, a greedy randomized adaptive search process (GRASP) is utilized to determine the optimal assignment of IoT tasks among VMs. GRASP is a metaheuristic-based technique that provides several appealing characteristics, such as simplicity and ease of implementation, a limited number of tuning parameters, and the capability of parallel implementation. We conducted comprehensive experiments to evaluate the efficacy of the proposed method and compared its performance to that of the most advanced algorithms. Extensive experiments show that the proposed technique is superior to the baseline method in terms of deadline satisfaction ratio, average response time, energy consumption, and makespan.

## QG130 · `10.3390/en13092162`

- **Título:** Containergy—A Container-Based Energy and Performance Profiling Tool for Next Generation Workloads
- **Año:** 2020
- **Autores:** no constan
- **DOI:** 10.3390/en13092162

Run-time profiling of software applications is key to energy efficiency. Even the most optimized hardware combined to an optimally designed software may become inefficient if operated poorly. Moreover, the diversification of modern computing platforms and broadening of their run-time configuration space make the task of optimally operating software ever more complex. With the growing financial and environmental impact of data center operation and cloud-based applications, optimal software operation becomes increasingly more relevant to existing and next-generation workloads. In order to guide software operation towards energy savings, energy and performance data must be gathered to provide a meaningful assessment of the application behavior under different system configurations, which is not appropriately addressed in existing tools. In this work we present Containergy, a new performance evaluation and profiling tool that uses software containers to perform application run-time assessment, providing energy and performance profiling data with negligible overhead (below 2%). It is focused on energy efficiency for next generation workloads. Practical experiments with emerging workloads, such as video transcoding and machine-learning image classification, are presented. The profiling results are analyzed in terms of performance and energy savings under a Quality-of-Service (QoS) perspective. For video transcoding, we verified that wrong choices in the configuration space can lead to an increase above 300% in energy consumption for the same task and operational levels. Considering the image classification case study, the results show that the choice of the machine-learning algorithm and model affect significantly the energy efficiency. Profiling datasets of AlexNet and SqueezeNet, which present similar accuracy, indicate that the latter represents 55.8% in energy saving compared to the former.

## QG131 · `qgs:abhishekhazramainakadhikaritarachandamgothandsatis`

- **Título:** Abhishek Hazra, Mainak Adhikari, Tarachand Amgoth, and Satish Narayana Srirama. 2021. Collaborative AI-enabled intelligent partial service provisioning in green industrial fog networks. IEEE Internet of Things Journal 10, 4 (2021), 2913–2921.
- **Año:** 2021
- **Autores:** no constan
- **DOI:** sin DOI

(sin resumen disponible en OpenAlex, Semantic Scholar ni Crossref)

## QG132 · `qgs:habenbirhanegebreweld2023evaluatingtheenergyconsum`

- **Título:** Haben Birhane Gebreweld. 2023. Evaluating the energy consumption impact of a carbon aware autoscaling in microservice-based applications on the public cloud: a sustainability perspective. (2023).
- **Año:** 2023
- **Autores:** no constan
- **DOI:** sin DOI

(sin resumen disponible en OpenAlex, Semantic Scholar ni Crossref)

## QG133 · `qgs:optimalresourceutilizationstrategyforcloudusingmap`

- **Título:** Optimal Resource Utilization Strategy for Cloud using MAPE-K model and Microservices on Kubernetes Federation
- **Año:** 2020
- **Autores:** no constan
- **DOI:** sin DOI

(sin resumen disponible en OpenAlex, Semantic Scholar ni Crossref)

## QG134 · `qgs:qiliuruichaomoxiaolongxuandxuma2024multiobjectiver`

- **Título:** Qi Liu, Ruichao Mo, Xiaolong Xu, and Xu Ma. 2024. Multi-objective resource allocation in mobile edge computing using PAES for Internet of Things. Wireless networks 30, 5 (2024), 3533–3545.
- **Año:** 2024
- **Autores:** no constan
- **DOI:** sin DOI

(sin resumen disponible en OpenAlex, Semantic Scholar ni Crossref)

## QG135 · `qgs:resourceprovisioninginfogcomputingthroughdeepreinf`

- **Título:** Resource Provisioning in Fog Computing through Deep Reinforcement Learning
- **Año:** 2021
- **Autores:** no constan
- **DOI:** sin DOI

(sin resumen disponible en OpenAlex, Semantic Scholar ni Crossref)

## QG136 · `qgs:simonedelloro2022anadaptivedeploymentapproachforsu`

- **Título:** SIMONE DELL’ORO. 2022. An adaptive deployment approach for sustainable microservice-based applications. (2022).
- **Año:** 2022
- **Autores:** no constan
- **DOI:** sin DOI

(sin resumen disponible en OpenAlex, Semantic Scholar ni Crossref)

## QG137 · `qgs:xiaolongxuhaocaoqingfangengxihualiufeidaiandchuanj`

- **Título:** Xiaolong Xu, Hao Cao, Qingfan Geng, Xihua Liu, Fei Dai, and Chuanjian Wang. 2022. Dynamic resource provisioning for workflow scheduling under uncertainty in edge computing environment. Concurrency and Computation: Practice and Experience 34, 14 (2022), e5674.
- **Año:** 2022
- **Autores:** no constan
- **DOI:** sin DOI

(sin resumen disponible en OpenAlex, Semantic Scholar ni Crossref)
