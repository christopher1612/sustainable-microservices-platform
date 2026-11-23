# Fila de extracción · `DHXHSJRB`

**Estado:** admitida. Contrastados en la Tabla III `886,75`, `1.381,91` y `1.290,71` J de CPU. El aporte es el pipeline, no el cambio HS256 a RS256. PowerJoular se llama medición en el método y estimación en el trabajo relacionado. Esos joules no son un resultado de la tesis.

**Paper:** Aneggi, Li y Janes, 2026. *PPTAMη: Energy Aware CI/CD Pipeline for Container Based Applications.*
**PDF local:** `/home/chris/Zotero/storage/D2ME92E8/DHXHSJRB.pdf` (4 páginas; capa de texto leída con `pdftotext -f N -l N`). Cabecera `arXiv:2602.12081v1 [cs.SE] 12 Feb 2026`. Las páginas citadas son las del PDF (1–4). Las páginas del companion IEEE SANER-C 2026 no se pueden verificar en esta copia. No se usó la web. No se infiere lo que el paper no escribe.

Fuente de la fila: `documentacion/slr/protocoloExtraccion.md`.

| Campo | Registro |
|---|---|
| Clave y DOI | `DHXHSJRB`. DOI 10.1109/SANER-C67878.2026.00035 (handoff / Zotero / lista maestra). El PDF no imprime ese DOI. Imprime `arXiv:2602.12081v1` (PDF p. 1). El paquete de replicación cita `https://doi.org/10.5281/zenodo.17985442` (PDF p. 4, ref. [8]). |
| Atributo verde | El paper nombra *energy efficiency*, *energy consumption* / *energy use*, *energy behaviour* y *energy footprint*. Ancla a eficiencia energética como meta de software sostenible. No define un atributo de calidad verde ni lo mapea a una taxonomía. Sin correspondencia. *Greenability*, carbon intensity, SCI o agua: no reportados. Citas: «Energy efficiency is critical for sustainable software development and operational costs» (PDF p. 1); «design patterns, code smells and refactoring decisions substantially affect energy consumption» (PDF p. 1); «the energy footprint of container-based API systems» (PDF p. 4). |
| Métrica, unidad, fuente | Señal energética del PoC: «CPU (J)» y «DRAM (J)» por versión (Tabla III, PDF p. 3); potencia en W en la Figura 3 (PDF p. 3). Tabla I (PDF p. 2): cAdvisor «Memory usage» «Byte (b)»; Powerjoular «CPU power consumption» «Watt (W)» y «CPU utilization» «Percent (%)»; perf «DRAM power consumption» «Microjoule (µJ)»; locust «Response time» «Millisecond (ms)» y «Failures» «Amount». Las marcas Host/Container/Endpoint/Direct/Derived/Point/Cumulative de la Tabla I no se pueden leer en la capa de texto. Herramientas: PowerJoular «Reads RAPL power measurements and associates them to containers or processes through the PPTAM agent»; perf «DRAM related events»; cAdvisor recursos de contenedor y host; Locust carga HTTP (Tabla II, PDF p. 3). El pipeline guarda «power and energy metrics per host and per logical group of containers» (PDF p. 2) y deriva «CPU package and DRAM power at host level, and derived energy per request» (PDF p. 3). Analytics Tool «computes indicators like energy per request» (PDF p. 3). El paper llama *measurement* a su aportación («energy measurement», «power measurements», PDF p. 1–2). En related work, «Tools such as Scaphandre and PowerJoular use RAPL to estimate power at process and container level» (PDF p. 4). PoC: «power sampled every second» (PDF p. 3). Cómo se pasa de W o µJ a los J de la Tabla III, y los valores de energy per request: no reportados. Scaphandre no se usa en PPTAMη (solo related work). |
| Clase | Plataforma. Contribución: pipeline CI/CD que orquesta medición de energía. Secciones «Tool Overview», arquitectura C4 y GitLab CI. El experimento de cuatro commits es «proof-of-concept» / «illustrative example» (PDF p. 1, 3), no un estudio de medición como aportación principal, ni catálogo de reglas, ni revisión. |
| Condición de activación | Explícita para disparar la medición: commit/push a GitLab; «The GitLab Runner then triggers the PPTAMη pipeline»; «When a new version is ready, it is pushed to the repository, the PPTAMη pipeline runs automatically» (PDF p. 1–2). Para una táctica de diseño o refactorización: ausente. «If a regression is detected, the developer can inspect detailed metric views and refine the code or configuration accordingly» (PDF p. 2) no define umbral. El ejemplo JWT HS256→RS256 (PDF p. 1, 3) no es condición de activación. |
| Táctica y trade-off | Cambio propuesto: integrar medición de potencia y energía en GitLab CI para APIs contenedorizadas (PPTAMη), no una refactorización del microservicio. Tratamientos del PoC (no catálogo): v1 HS256 «with inefficient code»; v2 payload más grande; v3 «replaces HS256 with RS256»; v4 «optimizes the previously inefficient algorithm» (PDF p. 3). Costo que el paper reconoce: RS256 «computationally heavier and leads to higher power usage and CPU utilisation» con throughput que «changes only marginally» (PDF p. 3); setup «requires a careful setup, including a bare-metal testbed and manual configuration» (PDF p. 4); trade-off de carga futura entre comparabilidad y cubrir funciones nuevas (PDF p. 4). Una táctica operacional no se convierte en regla de refactorización. Un joule o un porcentaje del paper no es un resultado de esta tesis. |
| Evidencia | PoC de cuatro commits sobre una API JWT propia, un plan de carga fijo. Citas y páginas abajo. Páginas PDF 1–4 verificadas. Folios SANER-C: no verificables. |
| Limitación declarada | Las que escribe el paper en *Future work* (no hay sección de amenazas). Ver bloque. |
| Sirve a | Capa operacional (medición continua en GitLab CI / Docker Swarm). Límite de medición (RAPL vía PowerJoular y perf; host y grupo lógico de contenedores; el mismo paper dice *measure* y, de PowerJoular, *estimate*). No a regla. Taxonomía: nombra *energy efficiency* sin anclarla a un modelo. |

## Evidencia (citas breves, páginas del PDF)

1. Objeto. «We present PPTAMη, an automated pipeline that integrates power and energy measurement into GitLab CI for containerised API systems, coordinating load generation, container monitoring and hardware power probes to collect comparable metrics at each commit.» (PDF p. 1)

2. Motivación. «CI/CD pipelines are widely adopted, but they rarely provide consistent mechanisms to assess energy use.» (PDF p. 1). «switching a JSON Web Token (JWT) signing algorithm (e.g., from HS256 to RS256) can change energy consumption while leaving throughput almost unaffected.» (PDF p. 1)

3. Alcance de la herramienta. Tres aspectos: «(1) integrated measurement… (2) methodology grounded in real scenarios… (3) longitudinal analysis» (PDF p. 1). Usuarios: developers, test engineers, researchers (PDF p. 1).

4. Orquestación. GitLab Runner construye imágenes Docker, PPTAM despliega en Docker Swarm, Locust lanza la carga; «cAdvisor, Perf and PowerJoular operate under the control of a PPTAM Agent to gather container level resource metrics and power measurements» (PDF p. 2). Máquinas: driver (GitLab Runner, PPTAM, Locust, registry) y testbed bare-metal (Tabla II, PDF p. 3).

5. PoC. «a JWT based login… four successive commits» (PDF p. 3). Carga: «ten concurrent users executing three login operations for 100 seconds, with power sampled every second»; «ten-second warm-up» (PDF p. 3). Testbed: «Lenovo X1 Yoga 3rd Gen with an Intel Core i5-8250U CPU, which was never fully saturated» (PDF p. 3). Driver virtual + testbed bare-metal (PDF p. 3).

6. Tabla III (PDF p. 3). v1: CPU 886.75 J, DRAM 29.71 J, Resp. 26.5 (39.4) ms, Thr. 12.6 (13.8), CPU % 33.3 (45.6). v2: 882.70 J, 30.01 J, 23.1 (30.9) ms, 12.9 (14.1), 35.9 (46.9). v3: 1,381.91 J, 29.66 J, 109.7 (149.5) ms, 11.1 (12.1), 63.1 (83.9). v4: 1,290.71 J, 29.30 J, 92.0 (123.7) ms, 11.3 (12.3), 58.6 (79.9). Unidad de Thr.: no reportada en la tabla.

7. Lectura de versiones. «The use of RS256 is computationally heavier and leads to higher power usage and CPU utilisation.» (PDF p. 3). «Between versions v3 and v4 we also observe a decrease in energy consumption due to the introduction of a more efficient search algorithm.» (PDF p. 3). v1 vs v2: «the data show a decrease in response time for v2 together with an increase in CPU utilisation and only limited differences in energy and power» (PDF p. 3).

8. Estimación vs medición. Aportación: «systematic CPU and DRAM power measurements after each commit» (PDF p. 1); PowerJoular «Reads RAPL power measurements» (PDF p. 3). Related work: «Tools such as Scaphandre and PowerJoular use RAPL to estimate power at process and container level» (PDF p. 4); citan a Poy et al.: «hardware-based instruments are generally more accurate than software-based tools» (PDF p. 4).

9. Conclusión. «By making energy consumption visible and measurable at each commit, it supports early detection of energy regressions and helps practitioners reason about the impact of design and implementation choices on the energy footprint of container-based API systems.» (PDF p. 4)

La Figura 3 (PDF p. 3) tiene ejes «Response (ms)», «CPU (%)» y «Power (W)» en la capa de texto; los valores de los boxplots no se leyeron como números. Las marcas de clasificación de la Tabla I no se verificaron.

## Limitación declarada (el paper)

- «The current prototype has been validated on a single benchmark API and requires a careful setup, including a bare-metal testbed and manual configuration of containers, test plans and GitLab CI pipelines.» (PDF p. 4)
- Perfil de carga: «it is unclear whether to keep the original workload for comparability or extend it to exercise new functionality, at the cost of changing the overall load and reducing comparability with earlier versions.» (PDF p. 4)
- Validación futura: «representative benchmarks with diverse architectural patterns and deployment scenarios» para «assess the generalizability» (PDF p. 4).
- Analytics: falta «distinguish noise from significant energy regressions» (PDF p. 4).
- Herramienta hoy acoplada a GitLab; exploran «other continuous integration platforms beyond GitLab» (PDF p. 4).
- CPU del testbed «never fully saturated» (PDF p. 3). Sección de amenazas a la validez: no reportada.

## Campos o subcampos no reportados

- DOI IEEE 10.1109/SANER-C67878.2026.00035 y folios SANER-C en el cuerpo del PDF.
- Atributo verde distinto de *energy efficiency* / *energy consumption* (carbon intensity, greenability, SCI, agua): no reportado.
- Correspondencia con una taxonomía verde: no reportada.
- Marcas Host/Container/Endpoint/Direct/Derived/Point/Cumulative de la Tabla I: no verificables en la capa de texto.
- Conversión de W (PowerJoular) o µJ (perf) a los J de la Tabla III: no reportada.
- Valores de *energy per request* (solo se nombra el indicador): no reportados.
- Unidad de throughput en la Tabla III: no reportada.
- Número de repeticiones del PoC (el test engineer «specifies… number of repetitions», PDF p. 2; la Tabla III tiene una fila por versión): no reportado.
- Medición con instrumento de enchufe: no reportada.
- Umbral numérico de regresión energética: no reportado.
- Táctica o patrón de refactorización con nombre propio para el catálogo: no reportada (HS256/RS256 y el algoritmo de búsqueda son commits ilustrativos).
- Kubernetes, réplicas o *placement* multi-nodo: no reportados (Docker Swarm; un testbed).
- Amenazas a la validez como sección: no reportada.

Un joule o un porcentaje de este paper no es un resultado de la tesis. PPTAMη es capa operacional de medición en CI, no regla de refactorización.
