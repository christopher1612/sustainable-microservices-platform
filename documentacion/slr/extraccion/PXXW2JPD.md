# Fila de extracción · `PXXW2JPD`

**Estado:** admitida. Contrastados 180 corridas, Mesh 18,38 kJ a 5 servicios y 39,13 kJ a 20, y EnergiBridge/RAPL. El abstract y la tabla no cuentan la misma historia del Mesh. No es una regla.

**Paper:** Ristova y Stoico, 2026. *An Empirical Study on How Architectural Topology Affects Microservice Performance and Energy Usage.*  
**PDF local:** `/home/chris/Zotero/storage/XQ5U99ND/PXXW2JPD.pdf` (8 páginas; capa de texto leída con `pdftotext`). Cabecera `arXiv:2604.00080v1 [cs.SE] 31 Mar 2026`. Las páginas citadas son las del PDF (1–8). Las páginas del companion IEEE ICSA-C 2026 no se pueden verificar en esta copia. No se usó la web. No se infiere lo que el paper no escribe.

Fuente de la fila: `documentacion/slr/protocoloExtraccion.md`.

| Campo | Registro |
|---|---|
| Clave y DOI | `PXXW2JPD`. DOI 10.1109/ICSA-C68850.2026.00064 (handoff / Zotero). El PDF no imprime ese DOI. Imprime `arXiv:2604.00080v1` (PDF p. 1). |
| Atributo verde | El paper nombra *energy efficiency* y *energy usage* / *energy consumption*. Index terms: «Energy Efficiency», «Green Software», «Software Sustainability» (PDF p. 1). Ancla a eficiencia energética. Greenability, carbon intensity, SCI u otro atributo verde distinto: no reportado. Citas: «raises energy efficiency concerns» (PDF p. 1); «guide greener microservice architecture design» (PDF p. 1); «energy efficiency is increasingly treated as a core architectural concern» (PDF p. 2). |
| Métrica, unidad, fuente | Señal energética: «energy usage of each topology as the total energy consumed by the CPU package during workload execution in kiloJoules» (PDF p. 3). Table II reporta «Energy Usage (kJ)» (PDF p. 5). Herramienta: «System-wide energy consumption is measured using EnergiBridge [36], which leverages Intel RAPL counters to record CPU and DRAM energy during each run» (PDF p. 4). La Figura 1 etiqueta por separado «Package Energy (J)» y «DRAM energy (J)» (PDF p. 3). El paper lo llama medición («measure», «measured», «energy measurements», «energy readings») en abstract, método y amenazas (PDF p. 1, 2, 4, 7). No lo llama estimación. Cómo se combinan paquete CPU y DRAM en el kJ de Table II: no reportado. Energía normalizada («energy per request or per unit throughput») se nombra en discusión (PDF p. 6–7) sin valores. CPU (cores) vía Prometheus; throughput (rps), response time (s) y failure rate (%) vía Locust: no son métrica verde. Energía por servicio o por contenedor: no reportada. |
| Clase | Medición. Experimento controlado sobre un factor de diseño (topología de comunicación) y el tamaño del sistema. No propone plataforma, catálogo de reglas ni revisión. |
| Condición de activación | Vaga. Los niveles experimentales son 5, 10 y 20 servicios y una carga CPU-bound fija (PDF p. 2–4). En implicaciones: «For smaller systems, probabilistic branching structures can provide favorable energy behavior, while for larger systems, Parallel Fan-Out offers a more consistent performance–energy trade-off»; «densely connected Mesh topologies should be avoided in CPU-bound synchronous settings» (PDF p. 7). No dan umbral observable (smell, métrica de código, corte numérico) que active una refactorización. |
| Táctica y trade-off | Táctica o patrón de refactorización con nombre propio: no reportada. El tratamiento es instanciar seis familias µBench: Sequential Fan-Out, Parallel Fan-Out, Chain with Branching, Hierarchical Tree, Probabilistic Tree, Complex Mesh (PDF p. 2, Tabla I). Costo / trade-off que el paper reconoce: «Trade-offs vary by structure: Hierarchical and fan-out topologies link higher performance with lower energy, whereas Mesh reverses this pattern» (PDF p. 1); bajo carga CPU-bound «performance optimization and energy efficiency are aligned objectives» (PDF p. 7); Mesh combina peor rendimiento con energía total que «does not always isolate mesh as significantly higher» (PDF p. 6). Una táctica operacional (réplicas, placement, scaling) no se ensaya. |
| Evidencia | Experimento factorial 6 topologías × 3 tamaños × 10 repeticiones = 180 corridas, más 18 de validación (PDF p. 3). Citas y páginas abajo. Un kJ o un porcentaje del paper no es un resultado de esta tesis. |
| Limitación declarada | Amenazas, PDF p. 7. Ver bloque. |
| Sirve a | Límite de medición (EnergiBridge/RAPL a nivel de máquina, CPU y DRAM, sin red ni almacenamiento, sin contabilidad por servicio; Minikube de un nodo). Taxonomía del atributo *energy efficiency* ligado a familias de topología. No a regla. No a capa operacional. |

## Evidencia (citas breves, páginas del PDF)

1. Objetivo. «The goal of this study is to determine whether the topology of a microservice-based application influences its performance and energy efficiency.» RQ1: «What is the impact of the architectural topology on the energy efficiency of microservices?» RQ2: «How does performance correlate to energy usage across topologies?» (PDF p. 1)

2. Tratamiento. Seis topologías canónicas «each instantiated at 5-, 10-, and 20-service scales using the µBench framework» (PDF p. 1). Tabla I: Sequential Fan-Out, Parallel Fan-Out, Chain with Branching, Hierarchical Tree, Probabilistic Tree, Complex Mesh (PDF p. 2). Carga interna idéntica: «computing π to 100 decimal places and repeating this computation 10–20 times per request in a single thread. Memory, disk, and sleep stress are disabled.» (PDF p. 2)

3. Diseño. «18 unique topology–size configurations»; «ten repetitions per configuration»; «a total of 180 experimental runs» (PDF p. 3). Locust: «100 concurrent users over a fixed duration of 10 minutes»; spawn rate 50/s; HTTP GET a `/s0` (PDF p. 4). Infraestructura: servidor con «two Intel Xeon processors (32 vCPUs in total), 384 GB RAM»; clúster Minikube de un nodo, 28 vCPUs y ~350 GB; orquestador HP EliteBook 650 (PDF p. 3).

4. Energía (abstract). «Dense Mesh and Chain topologies show higher energy use (up to 39.13 kJ at 20 services) due to coordination overhead, while Probabilistic routing is most efficient at smaller scales (≈ 29 kJ at 5–10 services). Energy stabilizes around 38–39 kJ as systems grow.» (PDF p. 1)

5. Energía (Table II y texto, medianas). A 5 servicios: Mesh 18.38 kJ (mínima), Parallel Fan-Out 30.37 kJ (máxima) (PDF p. 4–5). A 10: Probabilistic 29.05 kJ, Chain 38.43 kJ (PDF p. 4–5). A 20: Parallel Fan-Out 37.31 kJ, Mesh 39.13 kJ; el texto dice que las medianas se agrupan «narrowly around 38-39 kJ» (PDF p. 4–5). Kruskal-Wallis: efecto de topología sobre energía `p = 0.001` (PDF p. 5). Contrastes de familias (Table III): Energy Usage, Dense vs Others `0.236`; Centralized vs Structured `0.024`; Sequential vs Parallel `0.569`; Probabilistic vs Deterministic `0.003` (PDF p. 5).

6. Rendimiento (no verde). Mesh a 5 servicios: throughput mediano 6.4 rps, response time 13.43 s, failure rate 2.61 %; Parallel Fan-Out: 24.67 rps, 2.05 s (PDF p. 4–5). A 20 servicios el throughput converge ~8–9 rps y el response time ~9–10 s (PDF p. 4). «architectural structure influences performance more strongly than energy demand under fixed workload conditions» (PDF p. 5).

7. Trade-off y normalización. «Normalized efficiency metrics such as energy per request or per unit throughput reveal clearer structural differences than raw kJ totals, particularly for densely connected designs.» (PDF p. 6). «Evaluating energy per request or per throughput unit reveals structural inefficiencies that total energy consumption may conceal.» (PDF p. 7). Valores de esas métricas normalizadas: no reportados en el PDF. Table IV: en Chain, Hierarchical y Sequential Fan-Out, throughput–energía ρ negativo y response time–energía ρ positivo; Complex Mesh invierte el signo (throughput–energía `0.96`) (PDF p. 6).

8. Conclusión. «dense topologies show lower throughput, higher response time, and greater energy consumption, while hierarchical and fan-out designs perform more efficiently.» (PDF p. 7–8)

La Figura 1 (PDF p. 3) está en capa de texto; las etiquetas «Package Energy (J)» y «DRAM energy (J)» se leyeron. Los números de Table II se leyeron de la capa de texto de la PDF p. 5.

## Limitación declarada (el paper)

- Interna: «Docker/Minikube were not restarted between runs, and CPU scaling or throttling was uncontrolled, potentially introducing noise»; retrasos de *pod readiness* en topologías grandes (PDF p. 7).
- Externa: seis familias sintéticas, 5/10/20 servicios, carga CPU-bound, clúster de un nodo; «Real microservices combine I/O-bound, database, and network interactions. Thus, our results may not generalize to distributed systems.» Omite costes de comunicación entre nodos; despliegues industriales «may show different quantitative behaviors and topology–energy trade-offs» (PDF p. 7).
- Constructo: µBench no cubre «asynchronous, event-driven, or hybrid systems»; «Energy is measured via Intel RAPL counters (CPU and DRAM only); network and storage energy are excluded, which may understate costs for dense Mesh topologies»; «abstracting per-service accounting» (PDF p. 7).
- Conclusión: diez repeticiones «limit power for small effects»; interacciones topología–tamaño «at small scales (5–20 services) and may differ in production» (PDF p. 7).
- Trabajo futuro: clústeres Kubernetes «(200+ services)» (PDF p. 8).

## Campos o subcampos no reportados

- DOI IEEE y folios del companion ICSA-C 2026 en el cuerpo del PDF.
- Atributo verde distinto de *energy efficiency* / *energy usage* (carbon intensity, greenability, SCI, agua): no reportado.
- Cómo se agregan «Package Energy (J)» y «DRAM energy (J)» al «Energy Usage (kJ)» de Table II: no reportado.
- Valores de energía por petición o por unidad de throughput (solo se nombran): no reportados.
- Energía a nivel de servicio, de contenedor o de petición: no reportada.
- Medición con instrumento hardware de enchufe: no reportada.
- El paper no llama estimación a EnergiBridge/RAPL.
- Condición de activación explícita de una regla (umbral observable → refactorización): no reportada.
- Táctica o patrón de refactorización con nombre propio: no reportada.
- Plataforma que una la observación en ejecución con una recomendación de diseño: no reportada.
- Scaling horizontal, réplicas o *placement* multi-nodo: no reportados (fuera de alcance; Minikube de un nodo).

Un kJ o un porcentaje de este paper no es un resultado de la tesis. La topología aquí es factor experimental, no regla de refactorización.
