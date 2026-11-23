# Fila de extracción · `AXWA9GHB`

> **Nota de exclusión (2026-11-14, armonización de CE1).** La decisión propuesta pasa a **excluido por CE1 (resumen extendido sin método)**, con la misma vara que el póster `73BZVFIY` del mismo grupo y volumen: el piloto se narra sin instrumento, sin montaje, sin cifras y sin línea base («High-level performance testing demonstrated that the dynamic scaling mechanism managed energy consumption effectively…», PDF p. 4), y KEPLER y Kube-green solo se nombran en las conclusiones (PDF p. 5). Argumento contrario: es un artículo de congreso de cinco páginas, no un póster; si los autores restringen CE1 al formato, entra como propuesta de táctica operacional con calidad baja. La ficha se conserva y no se usa como evidencia. Exclusión confirmada por los autores el 2026-11-18 (E2.3; `documentacion/slr/elegibilidad/confirmaciones.csv`). Registro: `documentacion/slr/elegibilidad/registro.csv`.

**Estado:** admitida. Contrastados el DOI y la frase de que el escalado «managed energy consumption effectively». No hay cifra. KEPLER y Kube-green se nombran, no se evalúan. No es una regla.

**Paper:** Haddad, Kumarapeli, de Lusignan, Barman y Khaddaj, 2025. *A Sustainable Future in Digital Health: Leveraging Environmentally Friendly Architectural Tactics for Sustainable Data Processing.*  
**PDF local:** `/home/chris/Zotero/storage/4U3BI6WF/AXWA9GHB.pdf` (5 páginas; `pdfinfo`: IOS Press / VTeX).  
Fuente de la fila: `documentacion/slr/protocoloExtraccion.md`.

| Campo | Registro |
|---|---|
| Clave y DOI | `AXWA9GHB` · 10.3233/SHTI250441 (PDF p. 1: `doi:10.3233/SHTI250441`). |
| Atributo verde | El paper nombra *environmental impact*, *environmentally friendly metrics*, *energy and carbon efficiency*, *sustainability* (junto a *performance* como quality attribute), *energy consumption*, *carbon footprints*, *green computing* y *green sustainability* (PDF p. 1–2 y 5). No define un atributo de calidad verde ni lo mapea a una taxonomía. Sin correspondencia. *Greenability*, SCI o agua: no reportado. |
| Métrica, unidad, fuente | Señal nombrada: *energy-aware data* / *energy-aware metrics* para el autoscaler, más CPU utilisation y memory usage como «baseline performance metrics» (PDF p. 4–5). Herramientas nombradas en conclusiones: KEPLER y Kube-green (PDF p. 5). El abstract dice que las métricas «estimate environmental impact» (PDF p. 1); la introducción habla de «measuring energy consumption» (PDF p. 2); las conclusiones hablan de «energy and carbon estimations» (PDF p. 5). Unidad (J, W, kWh, gCO₂ u otra): no reportada. Ecuaciones de *energy proportionality* / *energy-efficient equations*: nombradas, no escritas (PDF p. 4). Valores numéricos de energía, carbono, CPU, memoria o umbrales: no reportados. |
| Clase | Mixta. Sección 2: tácticas arquitectónicas de MSA. Sección 3 y conclusiones: autoscaler sostenible, *scaling-in*, load-balancing, KEPLER y Kube-green (capa operacional). No es medición cerrada ni revisión sistemática ni plataforma nueva. El «pilot implementation» en Kubernetes no publica diseño experimental ni cifras (PDF p. 4–5). |
| Condición de activación | Vaga. El paper dice que el autoscaler usa datos energéticos y «optimal threshold rates using energy-efficient equations» (PDF p. 4), y que el sistema «scale according to demand» / «workloads that change adaptively at run-time» (PDF p. 5). No da el umbral, la ecuación ni un smell observable. |
| Táctica y trade-off | Cambio propuesto: controlador que ajusta el despliegue de microservicios con monitorización en tiempo real (PDF p. 1); distribución de *pods* (PDF p. 1); *predictive autoscaling* (PDF p. 1–2); autoscaler sostenible con datos energéticos y *energy proportionality* para limitar el over-provisioning (PDF p. 4); load-balancing en cargas intensivas (PDF p. 5); KEPLER y Kube-green para decisiones de *scaling* (PDF p. 5). *Green coding* y *caching* aparecen como algo que «could incorporate» (PDF p. 2), no como el piloto. *Dynamic proxy selection* se describe al comentar la Figura 3 (PDF p. 3); el interior de la figura no se verifica. Costo que el paper reconoce: la flexibilidad de contenedores «can negatively impact power efficiency and sustainability» (PDF p. 2); hay que equilibrar *performance* y *sustainability* (PDF p. 2); «trade-offs between software quality attributes and sustainability», con el ejemplo de riesgos de seguridad de historias clínicas distribuidas frente a gestión energética (PDF p. 5); barreras citadas de [9]: pericia, formación, «high implementation costs» y falta de marcos (PDF p. 4). Una táctica operacional no se convierte en regla de refactorización. Un porcentaje del paper no es un resultado de esta tesis (aquí no hay porcentaje). |
| Evidencia | Propuesta y piloto narrado, sin cifra. Citas y páginas abajo. Páginas PDF 1–5 verificadas en texto. Figuras 1–4: solo el pie de figura. |
| Limitación declarada | No hay sección de limitaciones ni de amenazas. Lo que escribe el paper: falta de definiciones claras de modelos de carbono y eficiencia energética (PDF p. 5); «limitations in current energy-efficiency models» (PDF p. 2); hace falta más investigación y «resolve inconsistencies in energy and carbon estimations» (PDF p. 5). Limitación de la implementación piloto (n, sujeto, instrumento, validez): no reportada. |
| Sirve a | Capa operacional (autoscaler, *scaling-in*, load-balancing, KEPLER, Kube-green). Taxonomía: nombres de dominios/tácticas en texto y pies de figura, sin anclaje a una taxonomía verde de la tesis. No a regla. El hueco de modelos de carbono/energía señala un límite de medición, pero el paper no aporta uno. |

## Evidencia (citas breves, páginas del PDF)

1. Objeto. «This paper proposes a pilot architectural framework to evaluate the sustainability of a Big Healthcare Data (BHD) system using Microservices Architecture (MSA).» (PDF p. 1)

2. Métricas y estimación. «The goal is to enhance MSA’s architectural tactics by incorporating environmentally friendly metrics into healthcare systems. This is achieved by adopting energy and carbon efficiency models» (PDF p. 1). «sustainability-driven metrics can be applied at different abstraction levels to estimate environmental impact from multiple perspectives.» (PDF p. 1)

3. Controlador. «using a controller to adjust microservice deployment through real-time monitoring and modelling.» (PDF p. 1)

4. *Pods* y autoscaling. «distributing workloads across containerised units using pod distribution» (PDF p. 1). «integrating intelligent systems with predictive autoscaling» (PDF p. 1). Continúa en PDF p. 2: «only the necessary power is used for clinical image processing, effectively balancing the system's key quality attributes, performance, and sustainability.»

5. Medir frente a estimar. «Power monitoring is crucial for measuring energy consumption» (PDF p. 2). «this flexibility can negatively impact power efficiency and sustainability.» (PDF p. 2)

6. Táctica arquitectónica. «Architectural tactics are design decisions that influence the behaviour of quality attributes in software systems.» (PDF p. 2). «uncontrolled service management can lead to high energy consumption, highlighting the need for optimised energy control at the architectural level» (PDF p. 2). «green computing emphasises energy and carbon awareness, efficiency, and reduction strategies» (PDF p. 2).

7. Comentario de la Figura 3 (el dibujo no se verifica). «elastic containers enable dynamic resource allocation by continuously monitoring resource usage. This process can achieve optimal performance and energy efficiency through dynamic proxy selection.» (PDF p. 3)

8. Piloto. «A pilot implementation is conducted to deploy an MSA-based big healthcare data processing system on Kubernetes, aiming to reduce the energy consumption of microservices in the cloud environment. This implementation features a custom sustainable autoscaler that integrates energy-aware data to inform scaling decisions. The system employs energy efficiency strategies, such as energy proportionality, to establish optimal threshold rates using energy-efficient equations.» (PDF p. 4)

9. Prueba sin cifras. «High-level performance testing demonstrated that the dynamic scaling mechanism managed energy consumption effectively, particularly during the scaling-in process, while CPU utilisation and memory usage consistently stayed within baseline performance metrics.» (PDF p. 4)

10. Herramientas nombradas. «By leveraging sustainable cloud technologies, such as KEPLER and Kube-green, scaling decisions are made using energy-aware metrics.» (PDF p. 5). «application of load-balancing techniques on highly intensive workloads, to effectively optimise workload distribution and reduce energy use during scaling operations.» (PDF p. 5)

11. Pies de figura (interior no verificable). Fig. 1: «Sustainable software domains for data processing systems» (PDF p. 2). Fig. 2: «A comprehensive overview of sustainable software tactics» (PDF p. 3). Fig. 3: «The interconnections between key sustainable software tactics for achieving sustainable healthcare data processing» (PDF p. 4). Fig. 4: «A Pilot MSA-based Healthcare System Based on Sustainable Architectural Tactics» (PDF p. 4).

## Limitación declarada (el paper)

- «Addressing limitations in current energy-efficiency models are crucial» (PDF p. 2).
- Barreras de Green IT citadas de [9]: «poor technical expertise, limited training, high implementation costs, and a lack of standardised frameworks» (PDF p. 4).
- «The lack of clear definitions for carbon and energy efficiency models hinders the integration of green sustainability into architectural tactics.» (PDF p. 5)
- «Further research is needed to adopt widely accepted models for evaluating the carbon and energy efficiency of microservice systems and to conduct comprehensive reviews on environmental sustainability. This could introduce effective measurement models and resolve inconsistencies in energy and carbon estimations» (PDF p. 5)
- Trade-off declarado, no medido: «balancing the trade-offs between software quality attributes and sustainability, such as mitigating security risks associated with storing clinical records in distributed systems while ensuring energy efficient data management from Green-AI frameworks.» (PDF p. 5)

Amenazas a la validez, n del piloto, sujeto concreto, instrumento de potencia y unidad: no reportado.

## Campos o subcampos no reportados

- Correspondencia del atributo con una taxonomía verde de la tesis.
- Unidad de energía, potencia o carbono.
- Valor numérico de energía, carbono, CPU, memoria, umbral o ahorro.
- Texto de las *energy-efficient equations* / *energy proportionality*.
- Cómo usan KEPLER o Kube-green (configuración, señal, si miden o estiman en este piloto).
- Condición de activación explícita (umbral observable → cambio).
- Táctica de refactorización de código con nombre propio evaluada en el piloto.
- Evaluación empírica con diseño, repeticiones y cifras.
- Interior de las Figuras 1–4.
- Sección de amenazas a la validez / limitaciones del piloto.
- *Greenability*, SCI, agua.
- Energía por servicio, contenedor o petición.

El «managed energy consumption effectively» de PDF p. 4 no es un resultado de esta tesis. El autoscaler, KEPLER y Kube-green no entran al catálogo de reglas.
