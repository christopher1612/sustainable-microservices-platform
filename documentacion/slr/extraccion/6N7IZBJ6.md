# Fila de extracción · `6N7IZBJ6`

**Estado:** admitida. «Testing on the ground» no trae cifras propias. Las cifras de energía son de otros papers. No es una regla.

**Paper:** Ratra, Seth y Uppuluri. *Energy-Efficient Microservices Architecture for Large-Scale E-Commerce Platforms.* 2025 IEEE Conference on Technologies for Sustainability (SusTech). Walmart Global Tech, Sunnyvale, CA, USA (PDF p. 1).  
**PDF local:** `/home/chris/Zotero/storage/4WM9CK47/6N7IZBJ6.pdf` (8 páginas; `pdfinfo`: letter). Las citas usan la página del PDF (1–8). No hay folio de proceedings impreso en el cuerpo. Fig. 1 (PDF p. 3): diagrama; valores internos no leíbles en capa de texto. No se usó la web. No se infiere lo que el paper no escribe.

Fuente de la fila: `documentacion/slr/protocoloExtraccion.md`.

| Campo | Registro |
|---|---|
| Clave y DOI | `6N7IZBJ6` · 10.1109/SusTech63138.2025.11025688, impreso en la cabecera IEEE de PDF p. 1 (`DOI: 10.1109/SusTech63138.2025.11025688`). También `979-8-3315-0431-1/25/$31.00 ©2025 IEEE` (PDF p. 1). |
| Atributo verde | El paper nombra *energy efficiency*, *energy consumption*, *energy-efficient computing*, *energy-aware* microservices / design, *sustainable* e-commerce / computing / IT, *carbon footprint*, *carbon dioxide*, *green energy* y *greener IT infrastructures*. No define un atributo de calidad verde ni lo mapea a una taxonomía. Sin correspondencia. Greenability, SCI, agua: no reportado. Citas: «architecture for energy efficiency without compromising performance or scalability» (PDF p. 1); Keywords: «Energy-Efficient Computing», «Sustainable ECommerce», «Real-Time Energy Monitoring» (PDF p. 1); «basis for greener IT infrastructures» (PDF p. 1); «integrating energy-aware design principles» (PDF p. 2); «used to calculate the carbon footprint» (PDF p. 3); «sustainability indicators (e.g., the carbon footprint of individual processes)» (PDF p. 4); «This green energy use in the workflow» (PDF p. 6); «a greener, more sustainable digital economy» (PDF p. 7). |
| Métrica, unidad, fuente | Señales que el paper *propone* recoger en «The Energy Metrics» (PDF p. 3): «CPU utilization, power draw from server racks, cooling efficiency from data center cooling systems, and service requests and network latency». Esas señales «are timestamped and are used to calculate the carbon footprint» (PDF p. 3). En monitoreo en tiempo real: «These measurements are read with sensors and log tools built into hardware and software»; «CPU utilization, power consumption, cooling, and network latency» (PDF p. 4). Unidad de energía o de carbono de la arquitectura propia (J, W, kWh, kgCO₂e): no reportada. Herramienta (RAPL, Scaphandre, CodeCarbon u otra): no reportada. Factor de intensidad de carbono: no reportado. El paper llama *measurements* / *monitors* / *tracks energy usage* a ese diseño (PDF p. 3–4); no publica cifras propias. El abstract afirma «Testing on the ground has proven the architecture to save energy consumption» (PDF p. 1); las páginas de «Simulation and Results» (PDF p. 4–5) no evalúan esta arquitectura: citan a Zheng et al. (EdgeCloudSim, tiempos de servicio 3 s / 2,5 s / 1,9 s y fallos 3 % / 6 % / 4 % a 2000 dispositivos; PDF p. 4), EPOS Fog (retraso 1 %–25 % e igualdad de carga 40–90 % vs First Fit; PDF p. 4) y Liu et al. IOMVT (41,49 % distancia, 35,98 % costo, 39,37 % combustible; PDF p. 5). El propio paper marca el salto de IOMVT a microservicios como «[not from sources, analogy]» y «[not from sources, inference]» (PDF p. 5). Throughput, latencia o energía del prototipo propio: no reportados. |
| Clase | Arquitectónica. Propuesta de «AI-powered hybrid edge-cloud microservices system» en 4 capas (User Layer, Edge Layer, AI Management Layer, Cloud Infrastructure) (PDF p. 1–2). Fig. 1 (PDF p. 3). Docker / «Workload Orchestrator», GSLB, Envoy, HAProxy aparecen como soporte, no como plataforma nueva. No es medición de la arquitectura propia. La §V es revisión de simulaciones ajenas, no un experimento de este diseño. |
| Condición de activación | Vaga. Sin umbral numérico, smell ni métrica de código. Condiciones que el paper escribe: «when there is a significant sale» (PDF p. 2); «a day like Black Friday» (PDF p. 3); «peak traffic times like Holidays Shopping» (PDF p. 3); «scaling up or down microservices based on the need» (PDF p. 3); «During high-demand periods, it redistributes workloads to regions with better energy availability or lower operational capacity» (PDF p. 3); «if an edge node has almost enough energy» (PDF p. 4); «low-use cloud servers can be rolled down or de-energized during non-peak hours» (PDF p. 4). |
| Táctica y trade-off | Cambio propuesto: arquitectura híbrida edge-cloud con IA; *predictive resource scaling*; *context-aware routing*; diseño *energy-aware* de microservicios (contenedores ligeros, JIT, lazy loading, I/O asíncrono); monitoreo energético en tiempo real (PDF p. 1–4). Costo que el paper reconoce: «a good trade-off between energy efficiency, response time, and scalability» (PDF p. 2) se afirma como beneficio, no como sacrificio medido. Costos en §VIII: integración «highly expert intensive and require substantial upfront investments»; curva de aprendizaje; hardware de edge, IoT y monitoreo; «ongoing operational expenditure»; límites de escalabilidad del edge (tareas compute-intensive, cuellos de botella, fallo de hardware); seguridad y cumplimiento GDPR/CCPA en edge+cloud (PDF p. 6). Una táctica operacional no se convierte en regla de refactorización. Un porcentaje del paper (ni de Zheng, EPOS Fog o IOMVT) no es un resultado de esta tesis. |
| Evidencia | Propuesta arquitectónica y Fig. 1 (PDF p. 2–3). No hay banco, sujeto, repeticiones ni cifras de energía/carbono del diseño propio. El abstract declara prueba «on the ground» (PDF p. 1); §V no la publica. Páginas PDF 1–8 verificadas. Folio de proceedings: no verificable en esta copia. Valores internos de Fig. 1: no verificables en capa de texto. |
| Limitación declarada | §VIII *Challenges and Limitations* (PDF p. 6): *Implementation Complexity*, *Scalability of Edge Nodes*, *Data Security Concerns* (citadas arriba). Son límites de la arquitectura propuesta, no amenazas a la validez de un experimento propio. Trabajo futuro: «integrating renewable energy sources to a deeper level, improving AI-driven workload models, and upgrading edge hardware» (PDF p. 7). Disclaimer: «This document reflects individual views and does not represent Walmart’s current or future stance» (PDF p. 7). |
| Sirve a | Límite de medición (declara ahorro energético «on the ground» y solo describe métricas; §V cita a terceros). Capa operacional (escalado predictivo, enrutado, monitoreo). Taxonomía: nombra energía y carbono sin anclarlos. No alimenta regla de refactorización. |

## Evidencia (citas breves, páginas del PDF)

1. Identificadores. Título *Energy-Efficient Microservices Architecture for Large-Scale E-Commerce Platforms*; autores Karan Kumar Ratra, Dhruv Kumar Seth, Sriram Uppuluri; SusTech 2025 (PDF p. 1). DOI `10.1109/SusTech63138.2025.11025688` (PDF p. 1).

2. Objeto. «The architecture for energy efficiency without compromising performance or scalability is proposed in this paper as an AI-powered hybrid edge-cloud microservices system.» «The design principles are energy-aware microservices, resource scalability, and real-time energy monitoring.» «Testing on the ground has proven the architecture to save energy consumption at high-demand times such as Black Friday» (PDF p. 1).

3. Arquitectura. «It is designed as a 4-tiered architecture containing the User Layer, Edge Layer, AI Management Layer, and Cloud Infrastructure.» Edge: «Energy Monitoring to monitor power, CPU, cooling, and network» (PDF p. 2). Fig. 1: «AI-Driven Hybrid Edge-Cloud Architecture» (PDF p. 3).

4. Métricas propuestas. «The Energy Metrics is the fundamental data structure and is responsible for collecting critical measurements across the entire distributed network.» «each microservice reports its core metrics: from application servers, CPU utilization, power draw from server racks, cooling efficiency from data center cooling systems, and service requests and network latency. These metrics are timestamped and are used to calculate the carbon footprint» (PDF p. 3). «A central dashboard monitors energy usage statistics» «read with sensors and log tools built into hardware and software» (PDF p. 4).

5. Tácticas nombradas. «predicting workload patterns from historical data and user behavior patterns and external factors such as seasonal demand» (PDF p. 2). «scaling up or down microservices based on the need and enabling just-in-time (JIT) compilation» «lazy loading» (PDF p. 3). «global server load balancer (GSLB)» «service proxies such as Envoy or API gateways» «Load balancers like HAProxy» (PDF p. 4).

6. Cifras que el paper escribe y atribuye a *otros* (no son resultado de esta tesis ni de esta arquitectura). Zheng et al.: «average service time which lowered from 3 seconds for Deep Deterministic Policy Gradient (DDPG)-based approaches to 2.5 seconds for Proximal Policy Optimization (PPO)-based methods and ultimately reached 1.9 seconds when handling 2000 mobile devices»; fallos «just a 3% failure rate at 2000 devices. In contrast, PPO-based methods had 6%, and DDPG-based methods resulted in 4% failed tasks» (PDF p. 4). EPOS Fog: «improves the service execution delay by 1% to 25% compared to First Fit» «workload equality among the network nodes by 40 – 90%» (PDF p. 4). IOMVT: «a 41.49% reduction in the total distribution distance, a 35.98% reduction in the total cost, and a 39.37% reduction in the total fuel consumption» (PDF p. 5); el paper etiqueta el traslado a microservicios como «[not from sources, analogy]» y «[not from sources, inference]» (PDF p. 5).

7. Cierre. «The solution provided in this paper is AI-supported Hybrid Edge Cloud microservices architecture.» «which saves energy without compromising the maximum capacity and scalability» (PDF p. 6). «Although the architecture has the potential to solve the problems of the complexity of implementation, scalability barriers at the edge, and data security risks» (PDF p. 7).

## Limitación declarada (el paper)

- Complejidad de implementación, inversión inicial, formación y gasto operacional continuo (PDF p. 6).
- Escalabilidad del edge limitada por hardware y proximidad; las tareas compute-intensive «cannot be done in edge nodes» (PDF p. 6).
- Seguridad de datos en edge+cloud y cumplimiento GDPR/CCPA (PDF p. 6).
- Trabajo futuro: renovables, modelos de carga con IA, hardware de edge (PDF p. 7).
- Disclaimer Walmart (PDF p. 7).

Sección de amenazas a la validez del estudio propio: no reportada.

## Campos o subcampos no reportados

- Correspondencia del atributo con una taxonomía verde (*greenability* u otra).
- Valor, unidad e instrumento de energía o de carbono de *esta* arquitectura (J, kWh, W, kgCO₂e, SCI, RAPL, Scaphandre).
- Factor o región de intensidad de carbono usada en el «calculate the carbon footprint» (PDF p. 3).
- Experimento propio: sujeto, hardware, duración, repeticiones, carga, baseline no híbrido.
- Cifras del «Testing on the ground» anunciado en el abstract (PDF p. 1).
- Condición de activación explícita (umbral de carga, smell o métrica de código).
- Evaluación de mantenibilidad u otro atributo de calidad de software.
- Folio de proceedings.
- Valores internos de la Figura 1.

Una táctica de escalado, enrutado o monitoreo no se copia como regla de refactorización. Un porcentaje de Zheng, EPOS Fog o IOMVT no es un resultado de esta tesis.
