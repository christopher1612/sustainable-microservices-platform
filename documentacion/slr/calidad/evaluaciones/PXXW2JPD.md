# Calidad · `PXXW2JPD` · primera evaluación

**Estudio:** Ristova y Stoico, 2026, *An Empirical Study on How Architectural Topology Affects Microservice Performance and Energy Usage*
**PDF leído:** adjunto `XQ5U99ND` (`PXXW2JPD.pdf`), PDF pp. 1–8 completas, versión preprint (arXiv 2604.00080v1, cabecera de PDF p. 1)
**Tipo:** E, porque compara seis topologías a tres tamaños con la misma carga, el mismo servidor y 10 repeticiones (control experimental, sección 4); las topologías son variantes construidas como tratamiento y no cuentan como artefacto propio
**Bloque M:** aplica (energía de CPU en kJ medida con EnergiBridge)

| Ítem | Respuesta | Valor | Evidencia (PDF p. N) |
|---|---|---:|---|
| G1 | Sí | 1 | PDF p. 1: «RQ1 – What is the impact of the architectural topology on the energy efficiency of microservices? RQ2 – How does performance correlate to energy usage across topologies?» |
| G2 | Sí | 1 | (1) Sistemas sintéticos de µBench con seis topologías (PDF p. 2, Tabla I); (2) servidor con dos Intel Xeon (32 vCPU), 384 GB, Ubuntu Server 24.04, Minikube de un nodo con 28 vCPU (PDF p. 3); (3) 5, 10 y 20 servicios, 100 usuarios concurrentes durante 10 min (PDF pp. 3–4) |
| G3 | Sí | 1 | Diseño factorial completo 6 × 3, 10 repeticiones, orden aleatorio, Kruskal–Wallis, Mann–Whitney con Holm y Spearman (PDF p. 3 §V–VI; p. 5); procedimiento automatizado descrito paso a paso (PDF p. 4). Responde RQ1 y RQ2 |
| G4 | No | 0 | El cuerpo se contradice en un hallazgo: las conclusiones dicen que «dense topologies show lower throughput, higher response time, and greater energy consumption» (PDF pp. 7–8) y la discusión que «densely connected architectures (Mesh) differ significantly from other groups» en energía (PDF p. 6), pero la Tabla III da p = 0,236 para energía en *Dense vs Others* y el texto lo reconoce («Dense vs. others does not differ significantly», PDF p. 6); en la Tabla II la malla tiene la menor energía mediana a 5 servicios (18,38 kJ) (PDF p. 5). Además, «Normalized efficiency metrics such as energy per request ... reveal clearer structural differences» (PDF p. 6) no se apoya en ninguna cifra presentada |
| G5 | Sí | 1 | §X «Threats to Validity» con validez interna, externa, de constructo y de conclusión (PDF p. 7) |
| G6 | No | 0 | El resumen afirma «the steepest rise observed in dense Mesh and Chain topologies» (PDF p. 1). Con las medianas de la Tabla II (PDF p. 5), de 5 a 20 servicios la malla sube 39,13 − 18,38 = 20,75 kJ, pero la cadena sube 39,09 − 30,33 = 8,76 kJ, menos que Probabilistic (38,68 − 19,71 = 18,97), Sequential Fan-Out (10,54) y Hierarchical (10,16) |
| E1 | Sí | 1 | VI: topología (6 niveles) y tamaño (5, 10, 20); VD: energía del paquete de CPU (kJ), rendimiento, latencia, CPU, fallos (PDF pp. 2–3 §IV–V) |
| E2 | Parcial | 0,5 | Factorial entre tratamientos sin nivel declarado como referencia (PDF p. 3 §V) |
| E3 | Sí | 1 | Orden aleatorio («Configuration order is randomized», PDF p. 3) y enfriamiento de 60 s entre corridas (PDF p. 4); clúster dedicado (PDF p. 7) |
| E4 | Parcial | 0,5 | µBench nombrado y justificado («absence of reusable benchmarking datasets», PDF p. 1), sin versión, etiqueta ni commit (PDF pp. 1–4); el enlace al paquete [17] no es versión |
| M1 | Sí | 1 | EnergiBridge sobre contadores Intel RAPL (PDF p. 4); alcance: «total energy consumed by the CPU package» (PDF p. 3); tratada como medición («energy consumption is measured», PDF p. 4) |
| M2 | Sí | 1 | 10 repeticiones por configuración (PDF p. 3) y desviación típica, mínimo, máximo y CV por topología y tamaño (Tabla II, PDF p. 5) |
| M3 | Sí | 1 | Locust, 100 usuarios concurrentes, *spawn rate* 50/s, 10 min, GET a `/s0` (PDF p. 4) |
| M4 | Parcial | 0,5 | Una medida de aislamiento: clúster dedicado (PDF p. 7); el generador de carga va en otra máquina, pero Prometheus y las herramientas de monitorización corren en el mismo servidor (PDF p. 3). No se mide el reposo (PDF pp. 3–4, 7) |
| M5 | Parcial | 0,5 | Energía en kJ, correcta (PDF pp. 3, 5); la unidad de trabajo (una corrida de 10 min con 100 usuarios) solo se infiere del método: la Tabla II rotula «Energy Usage (kJ)» sin unidad funcional (PDF pp. 4–5) |
| M6 | Parcial | 0,5 | Kruskal–Wallis y Mann–Whitney con Holm (PDF pp. 5–6, Tabla III) sin tamaño de efecto, aunque el apartado se titula «Hypothesis Testing and Effect Size» (PDF p. 5); la mayor subida de malla y cadena y la eficiencia de Probabilistic y Parallel Fan-Out a escala se apoyan solo en medianas |
| M7 | Sí | 1 | Paquete de replicación en `https://github.com/S2-group/greenarch26-topology-impact` (PDF p. 8, ref. [17]) |

**Rigor (G + tipo):** 0,70 (7,0 / 10)
**Metrología (M):** 0,79 (5,5 / 7)
**Global:** 0,74 (12,5 / 17) → banda media

**Observaciones:**

- G4 (valor menor No; alternativo Parcial): la contradicción afecta a la conclusión sobre la energía de las topologías densas, por lo que se aplica No. Con Parcial, global 13,0/17 = 0,76 → alta.
- G6 (valor menor No; alternativo Parcial): la afirmación contradicha es de orden («steepest rise») y no un valor recalculado; con Parcial, global 13,0/17 = 0,76 → alta. Con G4 y G6 en Parcial, 13,5/17 = 0,79 → alta.
- M1: la p. 4 habla de «system-wide energy» y de CPU y DRAM, y la p. 7 de «CPU and DRAM only»; la variable dependiente se define como paquete de CPU (p. 3). Se lee como lo que registra la herramienta frente a lo que se analiza, no como alcance incompatible. Con Parcial, global 12,0/17 = 0,71 → media.
- M5 (valor menor Parcial; alternativo Sí): con Sí, global 13,0/17 = 0,76 → alta.
- G2: el entorno da hardware y sistema operativo con versión, pero no la versión de Minikube o Kubernetes; se acepta porque el hardware y una plataforma con versión están impresos.
- La introducción (PDF p. 1) dice «Probabilistic routing is most efficient at smaller scales (≈ 29 kJ at 5–10 services)», pero a 5 servicios su mediana es 19,71 kJ (Tabla II); y la p. 4 dice que Probabilistic tiene la menor latencia a 5 servicios (2,24 s) cuando Parallel Fan-Out da 2,05 s. Se registran en G4 como contradicciones de cifra; no cambian el valor ya asignado.
