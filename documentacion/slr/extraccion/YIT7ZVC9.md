# Fila de extracción · `YIT7ZVC9`

**Estado:** admitida. Contrastados 475 resultados y la distinción físico = medición, lógico = estimación. El 88 % de estudios usa energy consumption. Esta copia no trae los folios Springer. El paper no mide. No es una regla.

**Paper:** Batista, Barros, Batista, Chabridon y Conan. *Achieving Energy Efficiency in Microservice-based Cloud Applications: A Systematic Study.*  
**PDF local:** `/home/chris/Zotero/storage/R34HBTEN/YIT7ZVC9.pdf` (20 páginas; capa de texto leída con `pdftotext -f N -l N -layout`). PDF p. 1: portada HAL, *51st Euromicro Conference on Software Engineering and Advanced Applications (SEAA)*, Salerno, Sep 2025, `pp.405-424`, HAL Id `hal-05253474`. El cuerpo (PDF p. 2–20) imprime folios de autor `1`–`19` y cabecera *Energy Efficiency in Microservice-based Cloud Applications: A SLR*. Las citas usan la página del PDF (1–20). Folios de actas 405–424: no verificables en esta copia. No se usó la web. No se infiere lo que el paper no escribe.

Fuente de la fila: `documentacion/slr/protocoloExtraccion.md`.

| Campo | Registro |
|---|---|
| Clave y DOI | `YIT7ZVC9` · 10.1007/978-3-032-04200-2_28 (impreso en la portada HAL, PDF p. 1: `⟨10.1007/978-3-032-04200-2_28⟩`). El cuerpo del artículo (PDF p. 2) no reimprime el DOI. |
| Atributo verde | El paper nombra *energy efficiency* (título, keywords, objeto de la SLR; PDF p. 2). También *energy consumption*, *energy savings*, *power efficiency* (cadena de búsqueda e IC3; PDF p. 5–6), *carbon emissions* y *environmental and financial sustainability* (abstract, PDF p. 2), *operational carbon footprint* (PDF p. 3). Puede anclarse a eficiencia energética / consumo energético. *Carbon intensity* y *carbon emission* aparecen como señal de estudios primarios (S18; «The studies that do not focus on energy itself focus on carbon emission instead», PDF p. 11), no como atributo medido por esta SLR. *Greenability*, SCI, agua: no reportado. No mapea el nombre a una taxonomía verde de calidad; la taxonomía propia es de estrategias, experimentación y mecanismos (Fig. 2, PDF p. 13). |
| Métrica, unidad, fuente | Este paper no mide energía. Cataloga las de 25 estudios. Señal más citada: «energy consumption measured in 88% of the studies», latencia «in nearly half», violaciones de SLA «one-quarter»; los que no se centran en energía «focus on carbon emission instead» (PDF p. 11). Unidad (J, kWh, W) de ese 88 %: no reportada. *Performance per watt* solo en S13 (PDF p. 10). Herramientas: son de los primarios, no de esta SLR. Físicas: Eaton ePDUs (S2), PDU de rack (S2, S3), medidores físicos (S12, S21, S24), Watts Up Pro «1-second sampling» y SAR (S21) (PDF p. 10–12). Lógicas: PowerAPI (S18, PDF p. 11–12); eBPF e Intel RAPL (S1, PDF p. 9); modelos matemáticos (S6, S9, S11, S13, S15, S16, S18, S19, S20, S23) y *software-based power meters* (S1, S4, S5, S7, S8, S10, S11, S12, S14, S17, S25) (PDF p. 12). S11 figura en ambos subgrupos lógicos. S22 «does not specify a way to measure energy consumption» (PDF p. 12). El paper llama *measurement* a los mecanismos físicos («Physical mechanisms involves collecting data directly»; PDU y medidores «energy measurement mechanisms», PDF p. 12) y *estimate* a los lógicos («Logical-level measurement mechanisms estimate energy consumption using consumption profiles and operating system metrics», PDF p. 12). El hallazgo de RQ3 vuelve a decir que modelos y *software-defined power meters* «measure the energy consumption» (PDF p. 12). Kepler, Scaphandre, enchufe propio de los autores: no reportado. |
| Clase | Revisión. Abstract y §2: «systematic literature review (SLR)» (PDF p. 2, 4). Parsif.al y guía [19] (PDF p. 4). No hay experimento propio, plataforma entregada ni catálogo de reglas. |
| Condición de activación | Ausente. RQ1–RQ3 delimitan el mapeo (PDF p. 4–5), no un umbral observable que dispare una táctica. Las IC/EC (Tabla 1, PDF p. 6) son criterios de inclusión, no de activación. |
| Táctica y trade-off | Táctica o patrón de refactorización propuesto por este paper: no reportada. El tratamiento es sintetizar siete estrategias de la literatura (PDF p. 7–10): *Resource Allocation and Optimization*, *Consolidation and Scheduling*, *Architectural Optimization*, *Dynamic Adaptation*, *Workload Prediction and Management*, *Energy-Aware Monitoring*, *Design-Time Sustainability*. Costo que el paper escribe: *energy efficiency* «can impact performance» (PDF p. 3); retries, circuit breakers y tracing «may increase network and CPU overhead, and thus energy consumption, if applied without energy-aware tuning» (PDF p. 3); *architectural optimization* «may require upfront design modifications» (PDF p. 8); «The trade-off between measurement granularity and system overhead» (PDF p. 9); S1 «precision but introducing CPU overhead»; S21 «improves accuracy but increases energy and performance costs» (PDF p. 9); S8 «energy and availability trade-offs» (PDF p. 10); RQ3 «trade-offs in granularity and measurement overhead» (PDF p. 14); cierre: «balancing the trade-off between observability and energy overhead» (PDF p. 17). El «15% energy savings» de S3 (PDF p. 8) es de un primario. Una táctica operacional no se convierte en regla de refactorización. Un porcentaje del paper no es un resultado de esta tesis. |
| Evidencia | SLR 475→25 y taxonomía Fig. 2. Citas y páginas abajo. Páginas PDF 1–20 verificadas. Folios SEAA/LNCS 405–424: no verificables. |
| Limitación declarada | §6 *Threats to Validity* (PDF p. 15). Ver bloque. |
| Sirve a | Taxonomía (Fig. 2: estrategias RQ1, reproducibilidad RQ2, mecanismos RQ3; ancla CA/CB de [1], PDF p. 12–14). Límite de medición (físico *measure* vs lógico *estimate*; 20 lógicos, 4 físicos, 1 sin mecanismo; PDF p. 12). No a regla. No a capa operacional de un sistema en ejecución. |

## Evidencia (citas breves, páginas del PDF)

1. Objeto. «we conducted a systematic literature review (SLR) aiming to establish an overview of the state-of-the-art on energy-efficient microservice-based Cloud applications.» (PDF p. 2). RQs: (i) estrategias, (ii) metodologías experimentales, (iii) «mechanisms for measuring energy consumption» (PDF p. 2). «This paper also presents a taxonomy» (PDF p. 2).

2. Identificadores de la copia. Portada HAL: DOI `10.1007/978-3-032-04200-2_28`, `hal-05253474`, SEAA Sep 2025, `pp.405-424` (PDF p. 1). Cuerpo: título *Achieving Energy Efficiency in Microservice-based Cloud Applications: A Systematic Study*; autores Batista, Barros, Batista, Chabridon, Conan (PDF p. 2). Keywords: «Energy Efficiency · Microservices · Cloud Applications · Systematic Literature Review.» (PDF p. 2).

3. Corpus. ACM 95, IEEE Explore 3, Scopus 290, SpringerLink 87; «n = 475» (Fig. 1, PDF p. 6). «After the removal of duplicates, 456 studies remain» (PDF p. 5). Fase 2: 101 por título, 355 restantes; fase 3: abstract, 92 restantes; fase 4: texto completo, «final set of 25 studies» S1–S25 (PDF p. 6). Fig. 1: Phase 1 19; Phase 3 263; Phase 4 67; «n = 25» (PDF p. 6). Replicación: «https://zenodo.org/records/15514643» y «page 18» (PDF p. 4); esa «page 18» impresa es PDF p. 19. No se abrió Zenodo.

4. Cadena e IC. Hasta fin de 2024: `("cloud" OR "cloud-based") AND ("microservice" OR "microservices") AND ("energy efficient" OR "energy efficiency" OR "power efficiency" OR "power efficient") AND ("evaluation" OR "performance evaluation") AND NOT ("edge" OR "edge computing" OR "fog" OR "fog computing")` (PDF p. 5). El texto dice «Table 2 lists inclusion criteria» (PDF p. 5); la tabla impresa es «Table 1. Inclusion and Exclusion Criteria» (PDF p. 6). IC3: «It focuses on power efficiency.» (PDF p. 6). Se registra, no se reconcilia.

5. Siete estrategias (RQ1). «seven dominant strategies»; «Dynamic Adaptation and Resource Allocation and Optimization are the most prevalent»; «Architectural Optimization and Design-Time Sustainability highlight a shift towards application-level energy management» (PDF p. 10). Ejemplos que el paper atribuye a primarios, no a un experimento propio: S1 eBPF+RAPL; S18 escala con «carbon-intensity data»; S16 co-localiza por afinidad; S23 agrupa peticiones (PDF p. 8–9).

6. Experimentación (RQ2). Simulación, testbed y híbrido (PDF p. 10–11). «The main metrics are energy consumption measured in 88% of the studies, with latency and SLA violations addressed in nearly half and one-quarter of the studies, respectively.» (PDF p. 11). Reproducibilidad Low / Medium / High (PDF p. 11, 13). «lack of standardized methodologies» (PDF p. 11).

7. Medir vs estimar (RQ3). «Physical mechanisms involves collecting data directly from the physical infrastructure» (PDF p. 12). «Logical-level measurement mechanisms estimate energy consumption using consumption profiles and operating system metrics such as CPU, memory, disk, and network usage.» (PDF p. 12). «twenty studies» lógicos; «four selected studies» físicos; S22 sin mecanismo (PDF p. 12). «Most of the studies adopted a logical-level mechanism approach.» (PDF p. 12).

8. Taxonomía. Fig. 2 (PDF p. 13). CA: *Resource Optimization*. CB: *Monitoring and Profiling*, *Communication Efficiency*, *Renewable Energy and Sustainability*, sobre el marco de [1] (PDF p. 13). Rama derecha: *Physical-Level* vs *Logical-Level*; «logical-level methods that estimate energy use via software metrics and mathematical models, highlighting the trade-offs in granularity and measurement overhead» (PDF p. 14). En la Fig. 2, *Architectural Optimization* lista S9, S16, S17, S18, S23; el §3.2 nombra S23, S17, S16 (PDF p. 8, 13). Se registra, no se reconcilia.

9. Retos. «optimal balance between monitoring granularity, responsiveness and measurement overhead»; «resilience patterns are applied without considering their energy impact» (PDF p. 14). «Traditional server or VM measurements, coupled with energy estimations per microservice or individual requests» (PDF p. 14). Cierre: «balancing the trade-off between observability and energy overhead» (PDF p. 17).

10. Tabla 2 (PDF p. 16). Fila «This study», año 2025, Cloud Yes, Energy Yes, µS Yes, «Implementable strategies for energy-efficient microservices applications». Frente a [4]: «only one literature review integrates them»; [4] «does not address techniques for improving energy efficiency tailored for microservices» (PDF p. 16–17).

La Fig. 2 está en la capa de texto de la PDF p. 13 (nombres de ramas y conjuntos S#). Los valores de ejes de otras figuras: no hay figuras numéricas de energía propia.

## Limitación declarada (el paper)

- EV: riesgo de omitir estudios; mitigan con 4 bases. Persisten: (i) «technical constraints inherent to search engines»; (ii) selección de bases «was not exhaustive»; (iii) «no grey literature was included»; (iv) «no snowballing techniques were applied» (PDF p. 15).
- Selection validity: «insufficient search strategies, selection bias, or overlooked studies»; mitigan «via consensus meetings» (PDF p. 15).
- Data validity: sesgo o inexactitud; «rigorous review and discussion» (PDF p. 15).
- RQ2: «lack of standardized methodologies» (PDF p. 11).
- RQ3: S22 no especifica medición (PDF p. 12).
- Cierre: quedan por abordar «refining inter-service communication patterns and establishing standardized evaluation methodologies» (PDF p. 17).
- Conflicto de intereses: «The authors have no competing interests to declare» (PDF p. 17).

## Campos o subcampos no reportados

- Folios Springer/SEAA 405–424 en el cuerpo del PDF.
- DOI reimpreso en la primera página del artículo (solo portada HAL).
- Año 2026 (la portada y la Tabla 2 dicen 2025).
- Unidad de *energy consumption* en el 88 % (J, kWh, W).
- Medición propia de los autores (RAPL, medidor de enchufe, Kepler, PowerAPI aplicado por ellos).
- Energía por microservicio, contenedor o petición producida por esta SLR.
- *Greenability*, SCI, intensidad de carbono cuantificada por este paper, uso de agua.
- Condición de activación explícita o vaga de una táctica (ausente).
- Táctica o patrón de refactorización con nombre propio propuesto por los autores.
- Plataforma que una la observación en ejecución con una recomendación de diseño.
- Correspondencia con una taxonomía verde de calidad ya fijada de la tesis.

Un porcentaje de esta SLR no es un resultado de la tesis. Las siete estrategias y el 15 % de S3 son objetos de la literatura, no regla de refactorización.
