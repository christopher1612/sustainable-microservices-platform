# Fila de extracción · `WAFLHJ86`

**Estado:** admitida por la dirección. El PDF deja el DOI vacío e imprime arXiv. El abstract dice 136 estudios. No mide. El placement y el scheduling en fog no son una regla de refactorización.

**Paper:** Vali, Azizi, Shojafar y Buyya. *Energy-Efficient Resource Management in Microservices-Based Fog and Edge Computing: State-of-the-Art and Future Directions.*  
**PDF:** `/home/chris/Zotero/storage/KFXW8QBR/WAFLHJ86.pdf` (46 páginas; `pdfinfo`: letter, Title y Author coinciden; Creator `arXiv GenPDF`). Cabecera `arXiv:2512.04093v1 [cs.DC] 18 Nov 2025` (PDF p. 1). Pie: `ACM Comput. Surv., Vol. 1, No. 01, Article 01. Publication date: January 2025.`; ISSN de artículo `ACM 1557-7341/2025/01-ART01` (PDF p. 1). Folio impreso `01:2`–`01:46` = PDF p. 2–46; PDF p. 1 no lleva `01:1`. Las citas usan la página PDF. Capa de texto leída con `pdftotext -layout`. Fig. 1–3: diagramas; alturas de Fig. 1 y ramas internas de Fig. 2–3 no leíbles como cifra en la capa de texto. Ticks de las columnas PL/RP/TS/RA/RS/EE/MS de la Tabla 1: no verificables en la capa de texto (el layout los deja en blanco). No se usó la web. No se infiere lo que el paper no escribe.

Fuente de la fila: `documentacion/slr/protocoloExtraccion.md`.

| Campo | Registro |
|---|---|
| Clave y DOI | `WAFLHJ86`. DOI ACM `10.1145/3797911` (lista maestra / cribado W3B18). El PDF no imprime ese DOI: deja `https://doi.org/` vacío (PDF p. 1). Imprime `arXiv:2512.04093v1 [cs.DC] 18 Nov 2025` (PDF p. 1). Venue en esta copia: *ACM Comput. Surv.*, Vol. 1, No. 01, Article 01, January 2025, «46 pages» (PDF p. 1). Año 2026 de la lista maestra: no está en el PDF. Received / Revised / Accepted: no reportado. |
| Atributo verde | El paper nombra *Energy Efficiency* (título, keywords, objeto del survey; PDF p. 1), *energy-efficient solutions*, *energy-aware*, *energy consumption*, *sustainability* / *sustainable* y, en primarios, *carbon emissions* y *green energy*. Keywords: «Fog Computing, Edge Computing, Internet of Things, Resource Management, Energy Efficiency, Microservices Architecture, Optimization Techniques» (PDF p. 1). No define un atributo de calidad verde ni lo mapea a una taxonomía de calidad. Puede anclarse a eficiencia energética / consumo energético en fog y edge con microservicios. Sin correspondencia. *Greenability*, SCI, agua: no reportado. Carbono propio: no medido; solo en primarios (Ahvar/DECA, PDF p. 11; Abdel-Basset, PDF p. 25). Citas: «focusing on energy-efficient solutions» (PDF p. 1); «unified, energy-aware perspective» (PDF p. 1); «energy-aware objectives within microservices-based fog or edge architectures» (PDF p. 3); «Energy optimization in fog/edge systems manifests in three primary forms—computation, communication, and storage energy» (PDF p. 10). |
| Métrica, unidad, fuente | Este paper no mide energía. Cataloga objetivos de ≥136 primarios. Señal verde que usa: *energy consumption* / *energy efficiency* como objetivo de optimización, sin unidad (J, Wh, kWh, W: no reportadas). Dominios que impone a cada primario: CE = Computation Energy, CoE = Communication Energy, SE = Storage Energy (abreviaturas de Tablas 3, 5, 7, 9, 11; PDF p. 15–36). «each reviewed work is categorized according to its dominant energy domain» (PDF p. 10). El paper no llama *measurement* ni *estimation* a un instrumento propio. RAPL, Kepler, Scaphandre, PowerAPI, medidor de enchufe, PDU: no reportados. Otras señales, no verdes, de los primarios: latencia, costo, load balancing, QoS, throughput (guías de Tablas 2, 4, 6, 8, 10). DVFS aparece en primarios (p. ej. Asghari, PDF p. 15; Ijaz, PDF p. 24; Bellal/GAS, PDF p. 29), no como sonda de esta revisión. |
| Clase | Revisión. CCS: «Surveys and overviews» (PDF p. 1). Se autodenomina «comprehensive survey» (PDF p. 1) con «systematic multi-stage research methodology inspired by evidence-based review practices» (PDF p. 3). No se llama SLR. No hay experimento propio, plataforma entregada ni catálogo de reglas de refactorización. El cribado ya la clasificó como revisión; no se reabre. |
| Condición de activación | Ausente como regla de refactorización (no hay smell, métrica estática ni umbral «si energía > X, cambiar el código»). Lo que delimita el corpus es el cribado bibliográfico: bases IEEE Xplore, ACM DL, SpringerLink, ScienceDirect, Wiley; enero 2020–diciembre 2024; early-access 2025 si salió online en el periodo; queries por los cinco dominios + *microservice* + fog/edge/MEC; 1 171 → 136 tras quitar duplicados, no inglés y no peer-reviewed, y cribado título/abstract + texto completo con «energy-aware objectives» (PDF p. 3). Eso no es una condición de activación en runtime. |
| Táctica y trade-off | Táctica o patrón de refactorización de microservicios (split/merge, BFF, REST→gRPC, etc.) propuesto por este paper: no reportada. Cambio que el paper propone: una taxonomía unificada de cinco dimensiones (placement, provisioning/autoscaling, scheduling/offloading, allocation, replica/instance selection) bajo MSA y energía (PDF p. 1–2, 8–10), más seis direcciones futuras (§4, PDF p. 37–38). Eso no se copia como regla. Costo / trade-off que el paper reconoce: «trade-offs between energy efficiency and other objectives such as latency and QoS» (PDF p. 10); en futuro, «AI-driven optimization provides adaptivity, its energy overhead may offset gains in low-power nodes»; «serverless paradigms improve scalability but introduce cold-start energy spikes»; idle serverful vs cold-start (PDF p. 37–38). Cifras de primarios, no de esta tesis: iBADMM «15% improvement in workflow greenness» (PDF p. 21); MOHHO, idle «approximately 70% of their active state energy» (PDF p. 15); Santos DRL «95% request acceptance rate» (PDF p. 30). Una táctica operacional de fog/edge no se convierte en regla de refactorización. Un porcentaje del paper no es un resultado de esta tesis. |
| Evidencia | Survey 1 171→136; taxonomía Fig. 3; cinco bloques algorítmicos (mathematical / ML / heuristic / metaheuristic). Citas y páginas abajo. Páginas PDF 1–46 verificadas. Folio ACM de revista distinto de `01:n` / DOI `10.1145/3797911`: no verificables en esta copia. Interiores de Fig. 1–3 y ticks de Tabla 1: no verificables. |
| Limitación declarada | No hay sección *Threats to Validity*. El paper declara el hueco frente a surveys previos y limitaciones de los primarios en las tablas de ventajas/desventajas. Ver bloque. |
| Sirve a | Taxonomía (cinco dimensiones + CE/CoE/SE + familias de algoritmos; Fig. 3, PDF p. 10). Capa operacional de fog/edge (placement, autoscaling, offloading, allocation, replica selection): se registra, no se copia como regla de diseño de microservicios. No alimenta límite de medición (no discute *measure* vs *estimate* ni instrumento). No alimenta regla de refactorización. |

## Evidencia (citas breves, páginas del PDF)

1. Objeto. «This paper presents a comprehensive survey of state-of-the-art resource management strategies in microservices-based fog and edge computing, focusing on energy-efficient solutions.» «We systematically review and classify over 136 studies (2020–2024) into five key subdomains: service placement, resource provisioning, task scheduling and offloading, resource allocation, and instance selection.» (PDF p. 1)

2. Identificadores de la copia. Título y autores Vali, Azizi (corresponding), Shojafar, Buyya; `arXiv:2512.04093v1 [cs.DC] 18 Nov 2025`; `ACM Comput. Surv., Vol. 1, No. 01, Article 01 (January 2025), 46 pages.`; `https://doi.org/` vacío; `ACM 1557-7341/2025/01-ART01` (PDF p. 1). DOI `10.1145/3797911`: no está en el PDF.

3. Hueco que declara. «existing surveys typically address only a subset of the problem space […] prior works rarely consider energy efficiency and microservices-driven system models as first-class concerns» (PDF p. 2). «To the best of our knowledge, none of the existing studies provides a unified and energy-aware perspective that simultaneously covers all five fundamental dimensions of resource management» (PDF p. 8). «lack of synergy among fundamental resource management components» (PDF p. 1).

4. Método de búsqueda. «IEEE Xplore, ACM Digital Library, SpringerLink, ScienceDirect, and Wiley Online Library — covering studies published between January 2020 and December 2024. Early-access 2025 papers were included if their online version appeared during the review period.» «This initial search yielded 1,171 publications.» «A full-text assessment of the remaining papers resulted in a final corpus of 136 studies» (PDF p. 3). «papers published online in late 2024 and assigned print dates in early 2025 are classified under 2024» (PDF p. 3). PRISMA, tabla IC/EC, snowballing: no reportados.

5. Estructura. §2 related surveys (Tabla 1, 36 previos + «This Survey», PDF p. 9); §3 cinco dimensiones (PDF p. 9–36); §4 open issues (PDF p. 37–38); §5 conclusion (PDF p. 38–39). Fig. 2 «Survey Structure» (PDF p. 3). Fig. 1 distribución anual (PDF p. 3; barras no leídas como cifra).

6. Taxonomía de gestión. Fig. 3 (PDF p. 10). Placement: ubicación de microservicios. Provisioning: autoscaling. Scheduling/offloading: dónde ejecutar. Allocation: CPU/red/almacenamiento y QoS (SLA, deadline, satisfied/failed requests). Replica selection: qué réplica atiende. «Energy optimization in fog/edge systems manifests in three primary forms—computation, communication, and storage energy.» (PDF p. 10)

7. Conteos de tablas de primarios (filas impresas, no únicos: algunos papers se reutilizan entre secciones). Placement Tabla 2: 34 filas (PDF p. 11). Provisioning Tabla 4: 17 (PDF p. 18). Scheduling Tabla 6: 39 (PDF p. 22). Allocation Tabla 8: 33 (PDF p. 28). Replica Tabla 10: 15 (PDF p. 34). Familias: Mathematical-based, ML-based, Heuristic-based, Metaheuristic-based.

8. Microservicios en fog/edge, no refactor de código. «the modular, distributed, and fine-grained nature of microservices intensifies the interactions among service placement, resource provisioning, task scheduling and offloading, resource allocation, and instance selection» (PDF p. 2). Ejemplos de tratamiento operacional: Kubernetes/NSGA-II (Dogani, PDF p. 15); KubeEdge (Huang, Lingayya; PDF p. 24, 30); GAS/DVFS en «edge computing microservices» (Bellal, PDF p. 29); replica selection y service mesh (Wang, PDF p. 36). BFF, split/merge, smell: no reportados.

9. Carbono y *green energy* son de primarios. Ahvar et al. DECA: «minimize energy costs and carbon emissions» (PDF p. 11). Zeng: «minimize brown energy use» / «maximize green energy utilization» (PDF p. 13). Abdel-Basset: «carbon emissions» (PDF p. 25). Liang: «dynamic green energy» (PDF p. 12).

10. Direcciones futuras (§4, PDF p. 37–38): (4.1) energy + security; (4.2) renewable-aware; (4.3) green self-healing; (4.4) hybrid serverful–serverless; (4.5) quantum-enhanced RM; (4.6) AI-driven edge intelligence. Cierre: «Bridging the gap between simulation-based studies and real-world deployment» (PDF p. 38).

11. Conclusión. «Our review of over 136 recent studies has identified key methodological trends, research gaps, and emerging opportunities, particularly in the context of energy efficiency, QoS, and the integration of MSAs.» «optimizing energy-QoS trade-offs» (PDF p. 38).

12. Inconsistencia de tablas (se registra, no se reconcilia). §3.5: «Table 5 outlines the advantages and disadvantages» de replica selection (PDF p. 33); la tabla impresa de replica es la Tabla 11 (PDF p. 36). La Tabla 5 es la de autoscaling (PDF p. 20). Fila 30 de Tabla 2 en capa de texto: `e{HU2023 et al. [60]` (PDF p. 11).

Páginas PDF 1–46 verificadas. Interiores de Fig. 1–3: no verificables como cifra. Ticks EE/MS de Tabla 1: no verificables.

## Limitación declarada (el paper)

- No hay *Threats to Validity*, PRISMA, ni declaración de sesgo de selección.
- Hueco de cobertura: surveys previos no unen las cinco dimensiones con energía y MSA (PDF p. 2, 8). Orchestration architectures: «beyond its intended scope» (PDF p. 8).
- Futuro: falta integrar sostenibilidad, inteligencia y seguridad; falta pasar de simulación a despliegue real; «open benchmarking platforms» (PDF p. 38).
- Limitaciones que atribuye a primarios (tablas 3, 5, 7, 9, 11): p. ej. replica selection a menudo «No energy efficiency» / «No energy management» (Tabla 11, PDF p. 36); DECA «Limited to batch applications» (PDF p. 15); muchos «No real-world implementation».
- El 70 %, el 15 % y el 95 % citados arriba son de primarios, no una amenaza formal de esta revisión.

## Campos o subcampos no reportados

- DOI `10.1145/3797911` impreso en esta copia (solo `https://doi.org/` vacío y arXiv `2512.04093v1`).
- Año 2026; fechas received/revised/accepted; tomo/páginas ACM distintos de Vol. 1 / Art. 01 / January 2025.
- Folio `01:1` en PDF p. 1.
- Correspondencia del atributo con *greenability* u otra taxonomía verde de calidad.
- Unidad de energía (J, Wh, kWh, W) y sonda (RAPL, Kepler, Scaphandre, PowerAPI, enchufe, PDU).
- Distinción *measurement* vs *estimation* hecha por este paper.
- Carbono, SCI, intensidad de carbono o agua como métrica propia.
- Energía por petición, por span, por contenedor o por microservicio producida por esta revisión.
- Condición de activación (smell, umbral, métrica estática) de una táctica verde.
- Táctica o patrón de diseño de microservicios con nombre de catálogo como tratamiento de los autores.
- Sección de amenazas a la validez; PRISMA; criterios IC/EC tabulados; snowballing.
- Ticks de las columnas de la Tabla 1 en la capa de texto.
- Interiores numéricos de Fig. 1–3.
- Reconciliación de «over 136» / «more than 136» / «final corpus of 136» con la suma de filas de las Tablas 2/4/6/8/10 (hay reutilización de primarios entre secciones).
- Reconciliación de «Table 5» citada en §3.5 (PDF p. 33) con la Tabla 11 impresa (PDF p. 36).

Un porcentaje o un julio de un primario de este survey no es un resultado de la tesis. Placement, autoscaling, offloading o replica selection no se convierten en regla de refactorización.
