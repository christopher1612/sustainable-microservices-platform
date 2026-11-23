# Extracción a texto completo · `MP2NQLGA`

**Estado:** admitida por la dirección. El PDF es el preprint 10.21203/rs.3.rs-3069141/v1, no IEEE Access. Contrastados 3625 y 37. El título dice revisión sistemática y las palabras clave dicen mapping. No se reconcilia. No mide. No es una regla.

**Paper:** Araújo, Sabino, Lima, Costa, Brito, Rego, Fé y Silva. *Energy Consumption in Microservices Architectures: A Systematic Literature Review.*  
**PDF local:** `/home/chris/Zotero/storage/FKX8SQS9/MP2NQLGA.pdf` (41 páginas; capa de texto leída con `pdftotext`). Portada Research Square (PDF p. 1): Posted Date 21 Jun 2023. Table 1 etiqueta el trabajo como 2023 (PDF p. 6). Las páginas citadas son las del PDF (1–41), verificadas con `pdftotext -f N -l N`. El PDF no imprime el DOI IEEE ni folios de IEEE Access; esas páginas no se pueden verificar en esta copia. No se usó la web. No se infiere lo que el paper no escribe.

Fuente de la fila: `documentacion/slr/protocoloExtraccion.md`.

| Campo | Registro |
|---|---|
| Clave y DOI | `MP2NQLGA`. DOI del handoff / Zotero: 10.1109/ACCESS.2024.3389064. El PDF no imprime ese DOI. Imprime `https://doi.org/10.21203/rs.3.rs-3069141/v1` (PDF p. 1). |
| Atributo verde | El paper nombra *energy consumption* (título, keywords, objeto del mapeo; PDF p. 1–2). También *energy efficiency* y *sustainability* como retos de las arquitecturas de microservicios (PDF p. 4). Puede anclarse a consumo energético / eficiencia energética. *Carbon footprint* solo aparece al resumir a Kumar et al. [49] (PDF p. 18). Greenability, SCI, intensidad de carbono propia, agua: no reportado. Citas: «research trends and gaps around energy consumption in microservices» (PDF p. 2); «challenges, particularly concerning energy efficiency and sustainability» (PDF p. 4). |
| Métrica, unidad, fuente | Este paper no mide energía. Cataloga las métricas de 37 estudios. Q3: «What are the different evaluation metrics related to energy consumption in microservices?» (PDF p. 8). Macro-métricas (Fig. 5): performance 59.5 %, elasticity 29.7 %, reliability 5.4 %, sustainability 2.7 %, availability 2.7 % (PDF p. 14). Fig. 6 coloca *Energy Consumption* como micro-métrica de Sustainability, junto a *Resource Cost* y *Sustainability* (PDF p. 15). Unidad (J, kWh, W) de esa micro-métrica: no reportada. Métodos de evaluación de los 37: Simulation, Measurement, Modeling (Table 3, PDF p. 11; Fig. 7, PDF p. 19). Measurement 37.8 %; modeling 5.4 % (PDF p. 19). La frase que abre el 56.8 % queda cortada en la capa de texto (PDF p. 18); Fig. 7 imprime 21 Simulation, 14 Measurement, 2 Modeling (PDF p. 19). El paper llama *measurement* al método de los estudios mapeados («Measurement provides more accurate and realistic data»; PDF p. 18–19) y no llama *estimation* a una señal propia. Herramientas: son de los papers mapeados, no de este. De los que especifican simulador, «55% of them used CloudSim»; DRACeo 10 %; Linpack, MATLAB, BookSim, SimTec, Accel 5 % cada uno entre los que especifican (PDF p. 19–20). «Of the papers classified as measurement, 60% of them chose not to inform the tools used»; Raspberry Pi 20 %; Grid’5000 20 %; DEEP-Mon y Containergy se citan como herramientas de otros (PDF p. 13 y 20). Energía por servicio, contenedor o petición medida por este paper: no reportada. |
| Clase | Revisión. Título y abstract: «systematic review» (PDF p. 1–2). Keywords y Table 1: «systematic mapping» / «Systematic Mapping» (PDF p. 1, 3 y 6). No propone plataforma, catálogo de reglas ni experimento propio. |
| Condición de activación | Ausente. No hay táctica de diseño o de ejecución cuya aplicabilidad se condicione. Las preguntas Q1–Q3 delimitan el mapeo (PDF p. 8), no un umbral observable que dispare una refactorización. |
| Táctica y trade-off | Táctica o patrón de refactorización propuesto por este paper: no reportada. El tratamiento es clasificar 37 trabajos (contexto, métricas, método, arquitectura, orquestador, deployment; PDF p. 10–11). Los cambios que describe son de la literatura mapeada (elasticidad, placement de contenedores, migración, scheduling, load balancing; PDF p. 34–35). Costo que el paper escribe: «there are several techniques to mitigate energy consumption, such as load balancing and efficient task scheduling, although these techniques can degrade the quality of service and reduce the performance of cloud applications» (PDF p. 34); «migrations are costly in terms of power consumption and performance degradation, which is often not accounted for in many existing models» (PDF p. 35). Una táctica operacional no se convierte en regla de refactorización. Un porcentaje del paper no es un resultado de esta tesis. |
| Evidencia | Mapeo 3625→37. Citas y páginas abajo. El recuento del filtrado no es el mismo en el texto y en la Fig. 3; se registra, no se reconcilia. |
| Limitación declarada | Tres amenazas en la conclusión, PDF p. 36. Ver bloque. |
| Sirve a | Taxonomía (atributo *energy consumption* ligado a macro/micro métricas, métodos de evaluación y tipos de arquitectura). Límite de medición (el campo mezcla simulation / measurement / modeling; el 60 % de los papers de measurement no nombra herramienta; no hay unidad). No a regla. No a capa operacional de un sistema en ejecución. |

## Evidencia (citas breves, páginas del PDF)

1. Objeto. «We aim to systematically identify, rank, and compare existing research trends and gaps around energy consumption in microservices. This paper presents a systematic review of energy consumption in microservices architectures.» (PDF p. 2)

2. Corpus. «The paper selection started with 3625 papers, followed by three refinement processes in which 37 papers were selected for a full review.» (PDF p. 2). String: `energy AND (microservices OR container)` en título y abstract; IEEE Xplore 635, Elsevier 1165, Springer 77, ACM 751, ScienceDirect 997 (PDF p. 9–10). Criterio de exclusión: «Being a Survey/Mapping/Review»; «Work is not about power in microservices» (Table 2, PDF p. 9).

3. Conflicto de filtrado. Texto: quitan 3436 por título, 139 por abstract, quedan 50, leen 37 (PDF p. 9–10). Fig. 3: 3625 → 175 → 44 → 37 (PDF p. 10). No se elige la cifra conveniente.

4. Tipo de estudio que el paper se asigna. Table 1, fila «Our work», año 2023, tipo «Systematic Mapping» (PDF p. 6). Título: «Systematic Literature Review» (PDF p. 1–2). Keywords: «systematic mapping» (PDF p. 1 y 3).

5. Preguntas. Q1 goals; Q2 architectures; Q3 «evaluation metrics related to energy consumption in microservices» (PDF p. 8).

6. Métricas. «five types of metrics were categorized: performance, present in 59.5% of the papers; elasticity, present in 29.7% of the papers; reliability, present in 5.4% of the papers. Sustainability is present in 2.7% of the papers, and availability is present in 2.7% of the papers.» (PDF p. 14). El abstract y el cierre de la p. 3 listan también *scalability*; Table 3 incluye Scalability (PDF p. 3 y 11). Fig. 5 no imprime barra de Scalability (PDF p. 14). Fig. 6: *Energy Consumption* bajo Sustainability (PDF p. 15).

7. Métodos. Fig. 7: 21 Simulation, 14 Measurement, 2 Modeling (PDF p. 19). «Measurement was the second most used method in classified papers; 37.8%» (PDF p. 19; la frase no completa el predicado). «Only 5.4% of the papers analyzed used modelling.» (PDF p. 19). «Simulation is the most frequently utilized method, with a majority of works relying on the CloudSim simulator.» (PDF p. 36). «only two papers utilized modeling»; «lower accuracy compared to practical experiments» (PDF p. 36).

8. Arquitectura y contexto. «Cloud Computing appears in 30 works (81.1%), Edge Computing in 5 works (13.5%) and Hybrid Computing in 2 works (5.4%)» (PDF p. 21). Contextos: Data Centers e IoT; 83.8 % informan contexto, 16.2 % no (PDF p. 12). Fig. 4: Uninformed 6, Data Center 21, intersección 3, IoT 7 (PDF p. 12).

9. Orquestador. «46.2% of the analyzed jobs do not inform the type of orchestrator used» (PDF p. 23). Kubernetes 17.9 %; Docker Swarm 35.9 % (PDF p. 24). Fig. 9 imprime Uninformed 18, Docker Swarm 14, Kubernetes 7 (PDF p. 23); 18+14+7 = 39, no 37. Se registra, no se reconcilia. Deployment: «83.8% of the mapped papers do not specify the Deployment Model type» (PDF p. 24).

10. Trade-offs de la literatura mapeada, no de un experimento propio. Load balancing y task scheduling «can degrade the quality of service and reduce the performance of cloud applications» (PDF p. 34). Migración de contenedores: «costly in terms of power consumption and performance degradation» (PDF p. 35). «Inefficient scheduling also raises issues of increased power consumption and SLA violations» (PDF p. 35).

11. Conclusión. «The majority of the reviewed works have primarily centered their studies on performance metrics.» «nine works specifically focused on elasticity metrics» (PDF p. 35). «only a few works have delved into the exploration of reliability, availability, and sustainability metrics» (PDF p. 36).

## Limitación declarada (el paper)

- (i) Preguntas: «Research questions that may not have covered all relevant work regarding power consumption in microservices.» Mitigan con «a broad text research chain» y discusiones (PDF p. 36).
- (ii) Sesgo de selección: «we cannot guarantee that all relevant studies have been covered»; mitigan «by following references in relevant studies» (PDF p. 36).
- (iii) Extracción: «we ranked studies based on our judgment. although some studies may have been classified incorrectly. To mitigate this risk, six researchers performed the classification process.» (PDF p. 36).
- Trabajo futuro: «address the little-explored challenges in energy consumption control in microservices» y «other systematic reviews» (PDF p. 36).
- Declaraciones: «Availability of data and materials Data sharing not applicable.» (PDF p. 37).

## Campos o subcampos no reportados

- DOI 10.1109/ACCESS.2024.3389064 y folios de IEEE Access en el cuerpo del PDF.
- Unidad de *Energy Consumption* (J, kWh, W) en la taxonomía de la Fig. 6.
- Medición propia (RAPL, medidor de enchufe, Kepler, EnergiBridge) de este paper.
- Energía por microservicio, contenedor o petición producida por este paper.
- Greenability, SCI, intensidad de carbono cuantificada, emisiones medidas, uso de agua.
- Condición de activación explícita de una regla (umbral observable → refactorización).
- Táctica o patrón de refactorización con nombre propio propuesto por los autores.
- Plataforma que una la observación en ejecución con una recomendación de diseño.
- El paper no llama estimación a una señal energética propia.

Un porcentaje de este mapeo no es un resultado de la tesis. La elasticidad, la migración y el scheduling aparecen aquí como objetos de la literatura, no como regla de refactorización.
