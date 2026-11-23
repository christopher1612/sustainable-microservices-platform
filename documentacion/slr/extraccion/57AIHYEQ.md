# Fila de extracción · `57AIHYEQ`

**Estado:** extraída. Contrastados DOI `10.1109/ICSIT65336.2025.11294470`, SCALE, kWh, kg CO₂ equivalent, 50,4 %, 25 ms, 310 kg CO₂ eq. y 99,8 %. No se reabre el cribado. Un porcentaje del paper no es un resultado de esta tesis.

**Paper:** Nunavath, Marannan, Siddagoni Bikshapathi, Mirzayev y Sottarov. *Sustainable Cloud-Native Infrastructure: AI, Edge, and 5G.* 2025 International Conference on Sustainability, Innovation & Technology (ICSIT).  
**PDF local:** `/home/chris/Zotero/storage/4S2JSRVM/57AIHYEQ.pdf` (5 páginas; capa de texto leída con `pdftotext -f N -l N -layout`). Las citas usan la página del PDF (1–5). No hay folio de proceedings impreso en el cuerpo. Figuras 1–5: diagramas; valores internos no leíbles en capa de texto. No se usó la web. No se infiere lo que el paper no escribe.

Fuente de la fila: `documentacion/slr/protocoloExtraccion.md`.

| Campo | Registro |
|---|---|
| Clave y DOI | `57AIHYEQ`. DOI 10.1109/ICSIT65336.2025.11294470, impreso en la cabecera IEEE de PDF p. 1 (`DOI: 10.1109/ICSIT65336.2025.11294470`). También `979-8-3315-3549-0/25/$31.00 ©2025 IEEE` (PDF p. 1). |
| Atributo verde | El paper nombra *carbon footprint*, *energy use* / *energy usage* / *energy consumption*, *carbon emission(s)*, *sustainability*, *green computing* y *green infrastructure*. Puede anclarse a consumo energético y huella de carbono. No define un atributo de calidad verde ni lo mapea a una taxonomía. *Green AI* aparece como trabajo relacionado, no como atributo propio (PDF p. 1). Greenability, SCI, agua: no reportado. Citas: «the digital infrastructure carbon footprint is growing» (PDF p. 1); «energy use and carbon emission savings» (PDF p. 1); Keywords: «Sustainable Computing, Cloud-Native Architecture, AI Optimization, Edge Computing, 5G Networks» (PDF p. 1); «sustainability, especially energy usage and carbon footprint» (PDF p. 2). |
| Métrica, unidad, fuente | Señales que el paper lista como «metrics were measured» (PDF p. 4): Energy Consumption (kWh); Network Latency (ms); Carbon Emissions (kg CO₂ equivalent); Service Uptime (%). El experimento «simulated workload deployments using container orchestration with and without carbon-aware scheduling, AI optimization, and edge offloading strategies» frente a «Traditional Cloud» y «Edge + 5G» (PDF p. 4). Herramienta de medición o estimación (Scaphandre, RAPL, CodeCarbon u otra): no reportada. Factor o región de intensidad de carbono: no reportado. Banco, duración, repeticiones, carga (req/s) y sistema sujeto: no reportados. El paper llama *measured* a esas cuatro métricas (PDF p. 4); no escribe *estimation* para el experimento propio. kWh absoluto de energía: no reportado en prosa (solo porcentajes y Fig. 2). Valores internos de Fig. 2–5: no verificables en capa de texto. |
| Clase | Mixta. Aporte principal: modelo teórico SCALE de cinco pilares (orquestación sostenible, microservicios cloud-native, optimización con IA, edge de baja latencia, red 5G) (PDF p. 2–3). Tácticas operacionales (scheduling, scaling, offloading, network slicing). Sección IV declara un experimento simulado; no es revisión ni plataforma entregada. |
| Condición de activación | Vaga. Sin umbral numérico, smell ni métrica estática. Condiciones que el paper escribe: selección de nodo «Dependent on the carbon intensity of the node» y «availability of renewable energy and the carbon workload profile» (PDF p. 2); offloading «to specific regions or times when renewable energy is readily available» (PDF p. 3); slicing «in accordance with the QoS and sustainability needs» (PDF p. 3). |
| Táctica y trade-off | Cambio propuesto: modelo SCALE que combina orquestación *carbon-conscious* / *carbon-aware* sobre frameworks «such as Kubernetes», diseño de microservicios (stateless, contenedores, service mesh), despliegue/offloading en edge, scheduler con IA y red 5G (PDF p. 1–4). Costo que el paper reconoce para SCALE: no reportado. El paper afirma ausencia de sacrificio: «sustainability enhancements did not compromise reliability» (PDF p. 4); «without affecting performance and system reliability» (PDF p. 4). Los costos de la Tabla 1 (PDF p. 2) son de trabajos citados, no de SCALE. Una táctica operacional no se convierte en regla de refactorización. Un porcentaje del paper no es un resultado de esta tesis. |
| Evidencia | Experimento simulado declarado, Fig. 2–5 y prosa de §4.1 (PDF p. 4). Citas y páginas abajo. Páginas PDF 1–5 verificadas. Valores internos de Fig. 1–5: no verificables en capa de texto. |
| Limitación declarada | no reportado. No hay sección de limitaciones ni de amenazas del estudio propio. La columna «Limitations Addressed / Highlighted» de la Tabla 1 (PDF p. 2) describe papers citados. El abstract anuncia «major possibilities of future research» (PDF p. 1) y no las lista en el cuerpo. |
| Sirve a | Capa operacional (orquestación carbon-aware, scheduling, edge offloading). Taxonomía solo por nombres (*energy usage*, *carbon footprint*), sin correspondencia. No a regla. Límite de medición: no (herramienta, método y sujeto no reportados). |

## Evidencia (citas breves, páginas del PDF)

1. Identificadores. Título *Sustainable Cloud-Native Infrastructure: AI, Edge, and 5G*; autores Veeresh Nunavath, Nithya Marannan, Mahaveer Siddagoni Bikshapathi, Bobur Mirzayev, Abduvali Sottarov; ICSIT 2025 (PDF p. 1). DOI `10.1109/ICSIT65336.2025.11294470` (PDF p. 1).

2. Objeto. «the concept of SCALE (Sustainable, Cloud-native, Low-latency, and Edge-optimized) model is presented» (PDF p. 1). «carbon-conscious orchestration, microservice system design, conscious edge deployment» (PDF p. 1). «our results suggest that the SCALE model can deliver substantial energy use and carbon emission savings, to say the least, and better system performance and availability» (PDF p. 1).

3. Modelo. «The model is based on five inter-related pillars: a) Sustainable Orchestration b) Microservices in Cloud-Native Architecture c) AI-Driven Optimization d) Low-Latency Edge Integration e) 5G-Aware Networking» (PDF p. 2). «resource orchestration frameworks such as Kubernetes» (PDF p. 2). «Dependent on the carbon intensity of the node, nodal selection is based on the availability of renewable energy and the carbon workload profile» (PDF p. 2).

4. Tácticas nombradas. «Scheduling and dynamic scaling policies to handle the in order to minimize the carbon footprint of containers and services» (PDF p. 2). «predictive edge resource scaling, energy-efficient workload scheduler, and dynamically policy optimization based on telemetry information, and constantly powers down CPU and disk utilization» (PDF p. 3). «load offloading of the central data centers reduces the energy consumption» (PDF p. 3). «AI-assisted routing provides power-aware traffic distribution along the network paths» (PDF p. 3). La cita [16] de network slicing (PDF p. 3) no tiene entrada en References (PDF p. 4–5, solo [1]–[15]).

5. Experimento. «The experiments simulated workload deployments using container orchestration with and without carbon-aware scheduling, AI optimization, and edge offloading strategies. The following metrics were measured: i) Energy Consumption (kWh) ii) Network Latency (ms) iii) Carbon Emissions (kg CO₂ equivalent) iv) Service Uptime (%)» (PDF p. 4). Baselines: «Traditional Cloud and Edge + 5G» (PDF p. 4).

6. Cifras que el paper escribe (no son resultado de esta tesis). «the SCALE model achieved a 50.4% reduction in energy consumption compared to traditional cloud and 30.3% compared to Edge + 5G setups» (PDF p. 4). «SCALE maintained the lowest latency at 25 ms, significantly outperforming traditional cloud infrastructure which averaged 135 ms» (PDF p. 4). «the lowest emissions profile—310 kg CO₂ eq.» (PDF p. 4). «the SCALE model achieved 99.8% uptime» (PDF p. 4). «Despite aggressive energy optimizations … sustainability enhancements did not compromise reliability» (PDF p. 4).

7. Cierre. «Through the carbon-conscious policy of managing workloads in containers, intelligent scheduling methods, and offloading workloads to edge contexts through 5G, we show that it is possible to have radical energy-saving and carbon footprints without affecting performance and system reliability» (PDF p. 4).

## Limitación declarada (el paper)

no reportado para el estudio propio.

Límites que el paper escribe de *otros* trabajos (Tabla 1, PDF p. 2), no de SCALE: [13] «Did not account for network latency or dynamic traffic patterns»; [8] «Training the AI model required large datasets; limited interpretability of decisions»; [7] «High infrastructure cost; complex security and coordination across distributed sites»; [9] «Required third-party carbon datasets; limited geographical adaptability»; [5] «Model accuracy dropped due to sparse local data»; [6] «Real-world deployment is complex due to vendor heterogeneity and legacy systems»; [10] «Scalability beyond regional clusters remains a challenge».

## Campos o subcampos no reportados

- Greenability, SCI, intensidad de carbono usada y uso de agua.
- Herramienta de medición o estimación de energía/carbono.
- kWh absoluto; emisiones de los baselines; latencia y uptime de Edge + 5G en prosa.
- Sistema sujeto, hardware, repeticiones, calentamiento y carga (req/s, usuarios).
- Condición de activación explícita (umbral, smell, métrica de código).
- Costo o trade-off negativo de SCALE.
- Limitación o amenazas del estudio propio; ítems de trabajo futuro (anunciados en el abstract, no listados).
- Correspondencia con una taxonomía de atributo de calidad verde.
- Folio de proceedings.
- Valores internos de las Figuras 1–5.
- Entrada bibliográfica [16].

Un kWh, un kg CO₂ o un porcentaje de §4.1 no es un resultado de esta tesis. Las tácticas de orquestación y offloading no se copian como regla de refactorización.
