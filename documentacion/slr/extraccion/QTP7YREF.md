# Extracción a texto completo · `QTP7YREF`

**Estado:** admitida el 2026-10-18. Las frases de visión, gRPC, chatty, "risky and costly" y "cannot quantify" están en el PDF. El −1,8 kW de la figura no es un resultado.

**PDF:** `/home/chris/Zotero/storage/3NIMTZJG/QTP7YREF.pdf` (6 páginas). Folios impresos 495–500. Páginas citadas = índice del PDF (1–6), verificadas con `pdftotext`.

| Campo | Registro |
|---|---|
| Clave y DOI | `QTP7YREF` · 10.1145/3774748.3795873 (PDF p. 1) |
| Atributo verde | El paper nombra *Sustainability* como “critical non-functional requirement” (PDF p. 1) y *energy efficiency* como “first-class architectural concern” y, vía GAF, “primary quality attribute” (PDF p. 1). También usa *carbon footprint*, GHG y “operational carbon emissions” (PDF p. 1 y 4). No usa *greenability*. Anclaje a la taxonomía de la tesis: sin correspondencia. |
| Métrica, unidad, fuente | No hay resultado numérico publicado. Señales previstas: RAPL y Kepler, “energy measurements at the pod and process levels” —el paper lo llama *measurement*— (PDF p. 4); Metrion “we plan to use” (PDF p. 4); flame graphs para “function-level resource profiling” (PDF p. 4); *Software Carbon Intensity (SCI) score* como baseline y “estimate system idle and load energy use characteristics” —estimación— (PDF p. 4); ahorros en “kWh or carbon emissions”, “energy must be measured through profiling” (PDF p. 3); para el LLM, “proxy metrics” / “proxy variables” (tipo de modelo, tokens de entrada/salida, *token caching*) (PDF p. 3–4). “Architectural energy metrics”: base conceptual, aún por definir (PDF p. 1 y 4). El “−1.8 kW” de la Figura 1 (PDF p. 3) es ilustración del pipeline, no un dato medido. |
| Clase | Arquitectónica. “Vision paper” de *Green Architectural Reconstruction* (PDF p. 1). Kepler/RAPL son el marco experimental previsto, no un aporte de medición cerrado. El agente a publicar es trabajo futuro (PDF p. 4). |
| Condición de activación | Vaga. Describe antipatrones (*Granularity Trap*, *Unnecessary Polling/Cron*, *Unnecessary Horizontal Integration*, *Semantic Redundancy*, microservicios “chatty”) sin umbral observable (PDF p. 2–4). El usuario aporta “energy profiles and development constraints” (PDF p. 3); no hay regla de disparo. |
| Táctica y trade-off | Cambio: pipeline de tres fases — destilación arquitectónica (LLM + call graph, UML/C4), detección de *Architectural Energy Anti-patterns*, *Green Refactoring* (PDF p. 2). Ejemplos: consolidar “chatty” microservices; webhooks frente a polling; “migrating from REST to gRPC for internal communications”; desacoplar módulos de alto consumo para *independent scaling*; sustituir componentes de IA pesados por algoritmos más ligeros (PDF p. 3–4). Costo que el paper reconoce: “architectural refactoring risky and costly” (PDF p. 2); *cost–benefit* de esfuerzo (“man-hours”) frente a ahorro (PDF p. 3); el LLM “cannot quantify the real energy savings or refactoring effort” (PDF p. 3); *Granularity Trap*: modularidad excesiva vs “communication overhead” (PDF p. 2–3). Migrar un servicio de Google Cloud a AWS (PDF p. 3) es táctica operacional, no regla de diseño. |
| Evidencia | Propuesta de visión y caso industrial en curso, sin evaluación publicada. “Collaborative case study with an industrial partner in Denmark”; “high-throughput web service deployed using Kubernetes”; monolito hacia microservicios (PDF p. 3–4). “Preliminary results suggest … significant reductions in operational carbon emissions. We plan to present the metrics, energy deltas … in a future publication” (PDF p. 4). “Initial results suggest that Decomposed Prompting significantly improves the detection” sin cifra (PDF p. 2). Páginas PDF 1–6 verificadas. |
| Limitación declarada | El LLM “cannot quantify the real energy savings or refactoring effort” (PDF p. 3). “Accurately accounting for the energy consumption of LLMs remains challenging”; los servicios cloud “do not expose energy data per request or token” (PDF p. 3). El sistema se comporta como “black box” para *profiling*; “container-level resource abstractions hinder fine-grained attribution” (PDF p. 4). Este trabajo “primarily serves to establish the theoretical and methodological foundation” (PDF p. 4). Métricas y deltas quedan para otra publicación (PDF p. 4). |
| Sirve a | Taxonomía (antipatrones de energía arquitectónicos: *Granularity Trap*, microservicios *chatty*) y regla (consolidar servicios habladores, granularidad, REST→gRPC). También límite de medición: las *Green Architectural Metrics* aún no existen; Kepler/RAPL están planeados; la energía del auditor LLM no es medible aquí. *Scaling* independiente y cambio de nube → capa operacional, no catálogo de reglas. |

## Campos no reportados

- Valor medido de energía, potencia, SCI o delta de carbono.
- Unidad fijada del aporte (solo ejemplos: kWh, kW, SCI).
- Nombre del partner industrial y del sistema.
- Umbral numérico de activación.
- Catálogo cerrado de métricas arquitectónicas.
- Evaluación empírica terminada.
- Correspondencia a una taxonomía ya fijada de la tesis.
