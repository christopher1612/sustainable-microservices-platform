# Fila de extracción · `4ILWDXXW`

**Estado:** admitida como contraejemplo, no como regla. El abstract afirma reducción de energía y carbono. Los resultados miden latencia y CPU, no joules ni CO₂. La clase «arquitectónica» describe el prototipo, no un efecto verde verificado. No se reabre el cribado.

**Paper:** *Green Computing Implementation for Indonesian Higher Education Adopting Serverless Microservices Architecture* (Prathama, Gunawan, Gama, 2024).  
**PDF:** `/home/chris/Zotero/storage/5UKMSZ6M/4ILWDXXW.pdf` (5 páginas). Folio IEEE 323–327 = PDF p. 1–5. Las citas usan la página PDF.

Fuente de la fila: `documentacion/slr/protocoloExtraccion.md`.

| Campo | Registro |
|---|---|
| Clave y DOI | `4ILWDXXW` · 10.1109/ICSCC62041.2024.10690844 (PDF p. 1). |
| Atributo verde | El paper nombra *green computing* / *sustainable IT*, *eco-friendly computing*, *energy consumption*, *carbon footprints*, *energy efficiency* y *ecological footprint*. No define un atributo de calidad verde ni lo mapea a una taxonomía. Sin correspondencia. Citas: "a notable reduction in energy consumption and carbon footprints" (PDF p. 1); "Green computing, also known as sustainable IT" (PDF p. 1); "decrease energy usage, mitigate electronic wastage, and lessen the overall ecological footprint of information technology systems" (PDF p. 1). |
| Métrica, unidad, fuente | Señales reportadas en resultados: latencia de arranque del contenedor y latencia de petición en milisegundos (PDF p. 3); utilización de CPU y memoria en porcentaje (PDF p. 4). Intervalo de observación: 28 sep 2023 – 19 oct 2023, UTC-8 (PDF p. 3–4). Cifras: Administrative, picos de startup 1900 ms y de petición 150 ms; Course, startup inicial >5 s y latencia media 20 ms; Student, startup ~60 ms (picos >100 ms) y petición ~25 ms (PDF p. 3). CPU media del Administrative Service 45 % (DE 5 %); pico de CPU del Course Service 75 %; memoria del Administrative ~10 % y del Course "below 10%" (PDF p. 4). Despliegue: "GCP cloud run" y "GCP API Gateway"; también nombra MySQL, NoSQL y "GCP cloud storage" (PDF p. 2). El paper llama *measured* / *measuring* / *tracking* a esas señales (PDF p. 1–2). Energía, potencia, joules, kWh, vatios, CO₂ o huella: no reportados como valor ni unidad. El proxy anunciado ("Energy efficiency will be assessed by tracking the actual expenses on CPU, memory, and container", PDF p. 2) no trae cifras de gasto. Throughput e instancias de contenedor se anuncian (PDF p. 1–2) y no aparecen en resultados. Herramienta de medición energética (RAPL, Scaphandre u otra): no reportado. |
| Clase | Arquitectónica. Prototipo de "serverless microservices architecture" con tres servicios (student administration / Student Registration, course allocation, administrative functions) (PDF p. 2–3). GCP Cloud Run es el soporte de despliegue, no una plataforma nueva. No es revisión. No es medición de energía: los resultados son latencia y % de CPU/memoria. |
| Condición de activación | Ausente. No hay umbral, carga cuantificada, smell ni regla que diga cuándo adoptar serverless. El texto describe el mecanismo de la plataforma ("automatically scaling resources according to demand", PDF p. 2; "to match the current workload", PDF p. 3) sin cifra de demanda. "Under varying loads" (PDF p. 2) no fija niveles. |
| Táctica y trade-off | Cambio propuesto: implementar el prototipo serverless de microservicios en Cloud Run + API Gateway, con escala según demanda (PDF p. 2–3). Costo que el paper reconoce: "there are performance trade-offs to consider. These trade-offs involve the impact of latency when dynamically scaling resources to meet workload demands" (PDF p. 3); los cold starts / *scale-up* "might temporarily increase energy consumption" (PDF p. 3); pide "architectural optimization to reduce cold starts" (PDF p. 3). Eso no se copia como regla de refactorización. Un porcentaje del paper no es un resultado de esta tesis. |
| Evidencia | Prototipo de tres microservicios, 28 sep–19 oct 2023. Fig. 2 latencia (PDF p. 3) y Fig. 3 CPU/memoria (PDF p. 4). El abstract afirma "notable reduction in energy consumption and carbon footprints" (PDF p. 1) y la conclusión "decreased energy usage and minimized carbon emissions" (PDF p. 5); las páginas de resultados (PDF p. 3–4) no publican energía ni carbono. "They guarantee that energy consumption and resource utilization are closely synchronized with actual demand" (PDF p. 4) no trae medición de energía. Páginas PDF 1–5 verificadas. Folio IEEE 323–327. |
| Limitación declarada | no reportado. No hay sección de limitaciones ni de amenazas. Trabajo futuro: "the scalability aspect across broader institutional networks" y "long-term sustainability implications to further substantiate these discoveries" (PDF p. 5). |
| Sirve a | Límite de medición (el paper declara reducción de energía y carbono y solo reporta ms y % de CPU/memoria; sin instrumento energético). Capa operacional (escala automática en Cloud Run), no catálogo de reglas. Taxonomía: nombra energía y carbono sin anclarlos. No alimenta regla de refactorización. |

## Campos no reportados

- Correspondencia del atributo con una taxonomía verde (*greenability* u otra).
- Valor, unidad e instrumento de energía o de carbono (J, kWh, W, kgCO₂e, SCI, RAPL, Scaphandre).
- Cifras del proxy anunciado: *expenses* de CPU, memoria y contenedor (PDF p. 2).
- Throughput e *container instances* (anunciados en PDF p. 1–2; no están en resultados).
- Baseline no serverless con el que contrastar la "reduction".
- Condición de activación explícita (umbral de carga, smell o métrica de código).
- Limitación o amenaza declarada.
- Evaluación de mantenibilidad u otro atributo de calidad de software.
