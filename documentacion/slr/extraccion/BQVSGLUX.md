# Extracción a texto completo · `BQVSGLUX`

**Estado:** admitida. Contrastados el abstract, la respuesta a RQ2 y la conclusión. Esas tres frases no dicen lo mismo. No se elige la conveniente. No alimenta una regla.

**PDF:** `/home/chris/Zotero/storage/59F8QUEF/BQVSGLUX.pdf` (6 páginas). Folios impresos 79–84. Páginas citadas = índice del PDF (1–6), verificadas con `pdftotext -f N -l N`. No se usó la web. No se infiere lo que el paper no escribe.

**Paper:** Hussain, Muslim y Recker, 2025. *Understanding the Energy Observability of Microservice Applications in edge-cloud environments.*

| Campo | Registro |
|---|---|
| Clave y DOI | `BQVSGLUX` · 10.1109/EdgeCom66327.2025.00020 (PDF p. 1) |
| Atributo verde | El paper nombra *energy efficiency* y *energy observability* como retos del cloud-edge (PDF p. 1), *energy consumption* de microservicios (PDF p. 1) y *carbon output* / *carbon footprint* (PDF p. 1 y 6). No define un atributo de calidad verde ni lo mapea a una taxonomía. Sin correspondencia. Citas: "challenges for energy efficiency and observability" (PDF p. 1); "the importance of minimizing carbon output is well-established" (PDF p. 1); "their energy consumption becomes a growing concern" (PDF p. 1). *Greenability*, SCI o agua: no reportado. |
| Métrica, unidad, fuente | Señal Kepler en julios (J): `container_core_joules`, `container_joules_total` («Total energy»: RAPL Package + Uncore + DRAM + GPU + other host components), `node_core_joules_total`, `node_platform_joules_total` (Tabla I, PDF p. 2). Potencia de nodo en vatios (W), idle/load, core / platform / total (Tabla II, PDF p. 3). Figuras de energía por pod también en J (Fig. 3, PDF p. 4). Herramienta principal: Kepler (Intel RAPL y eBPF; atribución con «ratio-power model and pre-trained ML models»; release 0.9.0) (PDF p. 5–6). Comparación: perf sobre RAPL/HwPC («near-ground-truth power data at the CPU domain level»), PowerAPI/SmartWatts (SPM), `kubectl top pods` para CPU (PDF p. 5); medidor Shelly del módulo (PDF p. 3); cAdvisor para contrastar el offset de contenedor (PDF p. 3). Carga: `stress-ng` y wrk2 (PDF p. 3). El abstract llama a Kepler «energy estimation tool designed for container-level energy measurement» (PDF p. 1). RQ2 pregunta «With what level of accuracy does Kepler measure» (PDF p. 2). Secciones IV.A–C hablan de *measurement*; en p. 5 «Kepler overestimates». |
| Clase | Medición. Experimento controlado sobre la observabilidad/atribución de Kepler (stress-ng y DeathStarBench) y, como uso de esa campaña, un modelo empírico de cinco clases con KWOK/Containerlab (PDF p. 4–5). No aporta plataforma nueva, catálogo de reglas ni revisión sistemática. |
| Condición de activación | Ausente. No hay táctica de diseño o de ejecución cuya aplicabilidad se condicione. Los perfiles de carga (stress-ng 8/16/24, 5 min load + 5 min sleep × 3; wrk2 300 s; Tabla III Master-W1-W2, PDF p. 3 y 5) son del experimento, no umbrales de una regla. |
| Táctica y trade-off | Táctica de refactorización o de cambio de diseño: no reportada. El abstract dice que la falta de observabilidad fina «hinders opportunities for application-level refactoring and deployment optimization» (PDF p. 1): es motivación, no el tratamiento. El cambio que el paper ejecuta es evaluar Kepler y «developed an energy consumption model using empirical data», cinco clases, pods KWOK anotados (PDF p. 4–5). Costo que el paper reconoce: atribución de contenedor insatisfactoria; métricas de nodo inconsistentes; datos «not statistically robust enough to support a definitive conclusion»; inexactitudes «fundamental to the power allocation model» si se usa para «attribute carbon footprint among different workloads» (PDF p. 1 y 6). Una táctica operacional no se convierte en regla de refactorización. Un porcentaje del paper no es un resultado de esta tesis. |
| Evidencia | Citas y páginas abajo. Páginas PDF 1–6 verificadas. |
| Limitación declarada | Las que escribe el paper en discusión y conclusión (no hay sección de amenazas). Ver bloque. |
| Sirve a | Límite de medición (Kepler/RAPL preciso a nivel de nodo o clúster BM, no de contenedor individual; estimación vs medición mezcladas). No a regla. El *refactoring* del abstract no entra al catálogo. KWOK/Containerlab no es capa operacional de un sistema en producción. |

## Evidencia (citas breves, páginas del PDF)

1. Objeto. «This paper addresses this gap by experimentally evaluating Kepler, a state-of-the-art energy estimation tool designed for container-level energy measurement.» (PDF p. 1)

2. Hallazgo de atribución. «Kepler does not consistently produce satisfactory power usage metrics for container power attribution and exhibits significant limitations in several of its node power measurement strategies.» (PDF p. 1)

3. RQ2. «With what level of accuracy does Kepler measure the energy consumption of test load containers as well as microservice applications?» (PDF p. 2)

4. Sistema. «a broadcast-style social network microservice application […] implemented with 27 loosely-coupled microservices or pods communicating with each other via Thrift RPCs» (PDF p. 3). Carga wrk2, «Each loading iteration runs for 300s» (PDF p. 3). Edge: «a desktop BM server as an edge device configured as a K8s cluster»; VMs sobre Intel Xeon Platinum 8358, KVM/QEMU, CRI-O (PDF p. 3).

5. Inconsistencia de métricas. «for VM environment in idle states, Kepler’s power attribution is inconsistent. For instance, the idle core power of VMs is more than of platform power which itself violates the metrics definitions in Table I.» (PDF p. 3). «the sum of container energy (≈ 433W) is more than the total node energy.» (PDF p. 3). Módulo ≈ 1.2 kW: «This matches with the readings of a shelly meter» (PDF p. 3).

6. Por pod. «the compose-post pod consumes the highest energy among all.» Carga «maximum (98-99%)» (PDF p. 3).

7. Modelo. «categorizing the per-container power consumption, retrieved from a 16-core single-node K8s cluster, into five representative classes» (PDF p. 4). KWOK + Containerlab, «without deploying actual workloads» (PDF p. 5).

8. Comparación de herramientas. «Kepler overestimates the energy of user-shorten-mongodb pod. The value of Pearson correlation coefficient is 0.934, 0.936, and 0.909 for perf, powerAPI, and Kepler, respectively.» (PDF p. 5)

9. RQ2 respondida. «For BM, it gives significantly accurate results at node level but not individual container levels.» (PDF p. 5). «the generated data is not statistically robust enough to support a definitive conclusion.» (PDF p. 6). «Kepler, is able to produce accurate results at cluster- but not individual-container levels.» (PDF p. 6)

10. Conclusión. «revealed Kepler’s strengths in providing fine-grained energy data for containers and pods, but also highlighted its limitations in accurately measuring host-level metrics.» (PDF p. 6). Esa frase de la conclusión no coincide con RQ2 (nodo/clúster sí, contenedor no); se registra, no se reconcilia.

## Limitación declarada (el paper)

- Atribución de contenedor y estrategias de potencia de nodo insatisfactorias (PDF p. 1).
- Core vs platform en VM idle viola la Tabla I; suma de contenedores > nodo (PDF p. 3).
- Kepler 0.9.0: tendencia preliminar, datos no estadísticamente robustos (PDF p. 6).
- Entrenar un modelo Kepler propio «is not an easy task»; falta guía de configuración, depuración y validación; «The current documentation is also confusing» (PDF p. 6).
- Inexactitudes «fundamental to the power allocation model» y «serious misalignment if used e.g. to attribute carbon footprint among different workloads (applications) running on a cluster» (PDF p. 6).
- «significant challenges remain in achieving precise and scalable energy observability in dynamic, multi-layered cloud infrastructures» (PDF p. 6).
- Kepler «requires further refinement to be a reliable solution for energy-aware workload optimization» (PDF p. 1).

## Campos no reportados

- Correspondencia del atributo con una taxonomía verde de la tesis.
- SCI, intensidad de carbono cuantificada, emisiones medidas y uso de agua.
- Táctica o patrón de refactorización con nombre propio.
- Condición de activación explícita (umbral observable → cambio de diseño).
- Trade-off de un cambio arquitectónico (latencia, mantenibilidad, etc.).
- Energía por petición.
- Sección de amenazas a la validez.
- Evaluación empírica de una regla de diseño.

Un porcentaje o un coeficiente de este paper no es un resultado de la tesis. Kepler aquí es el objeto medido, no una regla de refactorización.
