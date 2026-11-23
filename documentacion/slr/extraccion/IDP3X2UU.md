# Fila de extracción · `IDP3X2UU`

**Estado:** admitida por la dirección. Contrastada la frase de energía asociada al hardware y «we initiate an open discussion». Sostenibilidad aquí es circularidad y las dimensiones de Lago, no eficiencia energética. No alimenta una regla ni un límite de medición.

**Paper:** Morais, Adda y Bork, 2024. *Breaking Down Barriers: Building Sustainable Microservices Architectures with Model-Driven Engineering.*  
**PDF local:** `/home/chris/Zotero/storage/RW4D8GX2/IDP3X2UU.pdf` (5 páginas; capa de texto leída con `pdftotext -f N -l N -layout`). Cabecera `MODELS Companion ’24`. El DOI `10.1145/3652620.3687799` está impreso (PDF p. 1). No hay folios de actas numerados en esta copia. Las citas usan la página del PDF (1–5). No se usó la web. No se infiere lo que el paper no escribe.

Fuente de la fila: `documentacion/slr/protocoloExtraccion.md`.

| Campo | Registro |
|---|---|
| Clave y DOI | `IDP3X2UU` · 10.1145/3652620.3687799 (PDF p. 1). |
| Atributo verde | El paper nombra *Software Sustainability* (KEYWORDS, PDF p. 1), *circularity* y *optimized resource consumption* (PDF p. 1), y *economic and environmental effectiveness* (PDF p. 1). Cita Lago et al. [18] para sostenibilidad como propiedad de calidad con dimensiones social, económica, ambiental y técnica (PDF p. 1 y 4). *Energy consumption* aparece como asociación histórica con hardware, no como atributo medido: «associated with the energy consumption of hardware components and software longevity» (PDF p. 1). También usa *resource overutilization* (PDF p. 1) y *resource overconsumption* (PDF p. 2). *Greenability*, eficiencia energética como QA, SCI o carbono: no reportado. No mapea el nombre a una taxonomía verde. Sin correspondencia. |
| Métrica, unidad, fuente | no reportado. No hay señal, unidad ni herramienta. No llama medición ni estimación a ningún instrumento. En método conceptual: «sustainability quality requirements measured using evaluation criteria aligned with stakeholder concerns» (PDF p. 4), sin criterio, unidad ni valor. Trabajo futuro: «we are working on designing sustainability profiles and metrics» (PDF p. 5). RAPL, Kepler, Scaphandre, enchufe u otra fuente: no reportado. |
| Clase | Arquitectónica. Paper de posición: «we initiate an open discussion» y «propose directions» vía MDE (PDF p. 1). No hay experimento, plataforma entregada ni revisión sistemática. |
| Condición de activación | Ausente. No hay táctica de diseño o de ejecución cuya aplicabilidad se condicione. Los cuatro retos (lack of standards, local-driven design, lack of coordination, opportunistic reuse; PDF p. 1) son diagnósticos cualitativos, no umbrales. |
| Táctica y trade-off | Táctica o patrón de refactorización con nombre propio: no reportada. El cambio que propone son cuatro *perspectives* / *mitigation strategies* (Tabla 1, PDF p. 3): *Bottom-up Modeling*, *Real-time Modeling*, *Systematic Analysis*, *Systematic Reuse*. Costo que el paper reconoce: duplicados y «unnecessary infrastructure scaling and resource overutilization» (PDF p. 1); inner-sourcing «jeopardizes a team's autonomy» (PDF p. 3); reúso sistemático «centralized processes and important initial investment, which may not comply with MSA independence and autonomy tenets» (PDF p. 4); MDE «can be costly due to the need for specific training and tooling» (PDF p. 5). Una perspectiva MDE no se convierte en regla de refactorización. |
| Evidencia | Discusión y agenda; sin evaluación publicada. Citas y páginas abajo. Un porcentaje del paper no es un resultado de esta tesis (aquí no hay porcentaje). Páginas PDF 1–5 verificadas. |
| Limitación declarada | Las que escribe el paper en §4 y en la conclusión (no hay sección de amenazas). Ver bloque. |
| Sirve a | Taxonomía de retos de diseño y gobernanza (falta de estándares, diseño local, falta de coordinación, reúso oportunista) ligados a sostenibilidad/circularidad. No a regla. No a límite de medición. El *scale-up* on-demand del texto es característica de MSA, no capa operacional evaluada. |

## Evidencia (citas breves, páginas del PDF)

1. Objeto. «we initiate an open discussion on the root causes of these challenges, relating them to the foundational microservices tenets of independence and autonomy.» «propose directions […] of achieving sustainable microservices architectures through model-driven engineering (MDE).» (PDF p. 1)

2. Promesa y atributo. «Despite their promise of circularity and optimized resource consumption, the concrete achievement of sustainability through Microservices Architecture (MSA) faces challenges.» «compromising their economic and environmental effectiveness.» (PDF p. 1)

3. Cuatro retos. «We identified four challenges related to these tenets that model-driven approaches could help solve: 1. lack of standards, 2. local-driven design, 3. lack of coordination, and 4. opportunistic reuse.» (PDF p. 1)

4. Costo de la autonomía. «microservices duplicates may be created, and without proper alignment and governance, this can lead to unnecessary infrastructure scaling and resource overutilization.» «The very qualities that make this architecture reusable and reliable can also be its limitation in achieving sustainability.» (PDF p. 1)

5. Diseño local y auto-escalado. «unanticipated usage levels, which, coupled with automatic scalability mechanisms, lead to resource overconsumption and systems outages» (PDF p. 2). Granularidad: «There are no clear guidelines to help developers define and assess the granularity of microservices» (PDF p. 2); citan a Vera-Rivera et al. [35], no miden.

6. Tabla 1 (PDF p. 3). Independence → Lack of Standards → Design → Bottom-up Modeling. Design → Local-driven Design → Design & Circularity → Real-time Modeling. Autonomy → Lack of Coordination → Design & Circularity → Systematic Analysis. Reuse → Opportunistic Reuse → Circularity → Systematic Reuse.

7. Perspectivas (no implementadas). «explore bottom-up modeling strategies that preserve teams' independence and autonomy while providing mechanisms to build organization-wide consistent systems views» (PDF p. 4). «explore models at runtime approaches» (PDF p. 4). «explore the applicability of systematic analysis frameworks in a granular and coordinated way» (PDF p. 4). «explore how existing MDE and business process modeling approaches can collaborate to support systematic development with reuse in MSA» (PDF p. 4).

8. Trabajo futuro, no resultado. «Currently, we are working on bottom-up strategies to build cross-team views of systems supported by mining mechanisms [23].» «we are working on designing sustainability profiles and metrics to support sustainability-driven decisions in MSA.» (PDF p. 5)

La Tabla 1 está en la capa de texto de la PDF p. 3. No hay figuras de energía ni tablas numéricas.

## Limitación declarada (el paper)

- Independencia vs sostenibilidad: las mismas cualidades de MSA «can also be its limitation in achieving sustainability» (PDF p. 1).
- «no widely accepted and applied formalism to describe MSA has emerged» (PDF p. 2).
- Inner-sourcing: evidencia práctica «pointed out the complexity of harmonizing inner-sourcing ownership and microservice practices»; las reglas de reúso «jeopardizes a team's autonomy» (PDF p. 3).
- Reúso oportunista: clones, «unexpected errors or inefficiencies», adaptaciones no documentadas (PDF p. 3).
- Reúso sistemático: «centralized processes and important initial investment, which may not comply with MSA independence and autonomy tenets» (PDF p. 4). Sun et al. [33] «overlooks sustainability, not assessing the impact of additional consumers on resource consumption and systems performance» (PDF p. 4); es limitación que el paper atribuye a otro trabajo.
- §4: gestión de modelos colaborativos, detección de conflictos, adaptación en runtime, integrar «sustainability and stability criteria» en runtime (PDF p. 4–5). «an MDE approach can be costly due to the need for specific training and tooling» (PDF p. 5).
- Conclusión: hay que «extend our theoretical and practical knowledge and continuously reflect on and stay critical about using cross-team, centralized, and top-down modeling approaches in MSA» (PDF p. 5).

## Campos o subcampos no reportados

- Folios numerados de las actas MODELS Companion ’24 en el cuerpo del PDF.
- Atributo verde medible (*energy efficiency* como QA, *greenability*, SCI, carbono, agua): no reportado.
- Métrica, unidad, herramienta, y si el paper llama medición o estimación a un instrumento: no reportado.
- Valor de energía, potencia, carbono o delta: no reportado.
- Condición de activación explícita o vaga de una táctica: no reportada (ausente).
- Táctica o patrón de refactorización con nombre propio (merge/split, REST→gRPC, topología, réplicas): no reportada.
- Evaluación empírica, sujeto experimental o amenaza de validez de un experimento: no reportado.
- Plataforma MDE entregada: no reportada (agenda y trabajo en curso).
- Correspondencia a una taxonomía verde ya fijada de la tesis: no reportada.

Una perspectiva MDE no es una regla del catálogo. Un porcentaje de este paper no es un resultado de la tesis (no hay porcentaje que copiar).
