# Revisiones competidoras: posicionamiento y solapamiento medido

**Fecha de consulta:** 2026-11-14. **Protocolo:** `protocolo.md` §7.
**Fuentes leídas:** O'Dea, Capuano, Avgeriou y Muccini, *Energy Efficiency in Microservice Architectures: A Systematic Literature Review*, arXiv:2608.04070v1 (4 de agosto de 2026; 35 páginas; preprint «Manuscript submitted to ACM», sin revisión por pares a la fecha). Texto leído con `pdftotext -layout`; las citas «p. N» son páginas del PDF. Paquete de replicación citado en su referencia [59]: `https://github.com/eoanodea/slr`, commit `d97d364bc0d5540b32139f8e8abefa812451c498` (7 de abril de 2026), leído por la API pública de GitHub.
**Datos y guion:** `datos/competidoras_odea2026_primarios.json` (40 primarios con su estado en nuestro corpus), las copias de `final-dataset.csv` y `search-string.md` del paquete de replicación (no se versionan porque el repositorio no declara licencia; se conservan en la copia local de trabajo y se pueden volver a bajar del commit citado), `datos/competidoras_openalex_primarios.json` (respuesta cruda de OpenAlex), `datos/competidoras_s2_resumenes_faltantes.json` (respuesta cruda de Semantic Scholar) y `guiones/competidoras_solape.py`.

## 1. O'Dea et al. (2026), arXiv:2608.04070

### 1.1. Diseño

| Aspecto | Lo que declara | Dónde |
|---|---|---|
| Guía | Kitchenham et al. | §3, p. 5 |
| Preguntas | RQ1 dónde se considera la eficiencia energética (etapa del ciclo de vida, elementos arquitectónicos); RQ2 cómo se mide (métodos, herramientas, métricas); RQ3 qué soluciones arquitectónicas existen (enfoques, compromisos con otros atributos, barreras de adopción) | Tabla 2, p. 5 |
| Cadena | `("microservice" OR "micro-service" OR "microservices" OR "micro-services") AND ("energy consumption" OR "power consumption" OR "energy efficiency") AND ("measurement" OR "measurements" OR "profiling" OR "monitoring") AND ("tradeoff" OR "trade-off" OR "quality" OR "qualities" OR "pattern" OR "patterns" OR "tactic" OR "tactics")` | §3.1, p. 5; idéntica en `1-paper-extraction/search-string.md` del paquete |
| Campos de búsqueda | Texto completo, porque algunas bibliotecas no permiten limitar a título y resumen | §3.2, p. 5; p. 6 |
| Bases | ACM Digital Library, IEEE Xplore, Scopus y SpringerLink | §3.1, p. 5; Fig. 1, p. 7 |
| Periodo | 2015–2025 (IC1); inglés; revista o conferencia arbitrada | §3.2, p. 5; Tabla 3, p. 6 |
| Fecha de ejecución | No reportada en el artículo. **[I]** Los archivos de exportación aparecen en un commit del paquete fechado el 2025-10-27 («Restructuring & preparation for snowball»), así que la búsqueda es anterior o igual a esa fecha; no es la fecha de búsqueda | Historial de `1-paper-extraction/iteration-6` en GitHub |
| Identificados | 5147 (Fig. 1: ACM 720, ACM ampliado 806, IEEE 2107, Scopus 804, Springer 710); 3146 tras deduplicar | p. 6; Fig. 1, p. 7 |
| Cribado preliminar | Filtro por palabras clave en título y resumen, con ASReview (aprendizaje activo; parada tras 100 irrelevantes consecutivos): 3146 → 215 | pp. 6–7 |
| Cribado primario (título y resumen) | Tres rondas sobre los mismos 215: una manual del primer autor y dos asistidas por un modelo de lenguaje (GPT-4o-mini, temperatura 0); se conserva si una ronda incluye: 215 → 117 | p. 7 |
| Cribado secundario (introducción y conclusión) | Un autor, con consulta a un segundo en caso de duda: 117 → 55 | p. 7 |
| Texto completo | Puntuación de parámetros en [0,1]: 55 → 37 | pp. 7–8 |
| Bola de nieve | Hacia atrás y hacia adelante sobre los 37, según Wohlin: 2504 candidatos (1503 atrás, 1001 adelante) → 3 incluidos | p. 8; Fig. 1, p. 7 |
| Primarios | 40 | Resumen, p. 1; Fig. 1, p. 7; §9, p. 31 |
| Exclusiones notables | Tesis e informes (EC1); no arbitrados (EC2); solo hardware o infraestructura (EC4); sin medición, análisis o evaluación de energía (EC5); **estudios secundarios (EC6)**; sin texto completo (EC7) | Tabla 3, p. 6 |
| Calidad | No se describe una evaluación de calidad separada; la puntuación de parámetros se usa para «assess relevance» **[I: ausencia inferida del texto de §3]** | pp. 7–8 |
| Límites que declaran | Términos que dejan fuera «sustainability, resource optimisation»; cribado asistido por un modelo con riesgo de mala clasificación; cribado secundario y final por un solo autor, sin doble codificación independiente | §8, p. 31 |

Discrepancias internas, verificadas: el `README.md` del paquete dice «Scopus, IEEE Xplore, and ACM Digital Library (2015-2025)», sin SpringerLink, y en `1-paper-extraction/iteration-6/` no hay ningún archivo de SpringerLink (árbol del commit citado), mientras que el artículo nombra cuatro bibliotecas (p. 5) y la Fig. 1 da 710 registros de Springer (p. 7). No se puede resolver con lo publicado.

### 1.2. Hallazgos que importan para esta tesis

- La eficiencia energética se trata sobre todo en tiempo de ejecución (monitorización, adaptación, planificación), con poca consideración en diseño (§4.1, p. 8; Fig. 2, p. 9; respuesta a RQ1, §4.3, p. 13).
- La medición es mayoritariamente de infraestructura y por estimación basada en modelos, con métricas brutas de energía o potencia; las métricas por petición o por unidad de funcionalidad son raras (§5.4, p. 21; §7.4, p. 30).
- Las soluciones son runtime y operacionales (planificación, autoescalado, colocación); la reestructuración arquitectónica es escasa (§6.1, pp. 23–24; respuesta a RQ3, §6.4, p. 28).
- Las decisiones estructurales (descomposición, topología de interacción, ubicación de datos) «are rarely evaluated from an energy perspective» (§7.1, p. 29). La granularidad de la medición limita el espacio de soluciones explorado (§7.2, p. 29). Recomiendan métricas orientadas a la carga, como energía por petición (§7.5, p. 31).

### 1.3. Lista de primarios

Los 40 primarios son las entradas de la lista de referencias que llevan la marca «[n. d.]» y DOI (formato de la exportación del conjunto final). El guion comprueba que esos 40 DOI coinciden uno a uno con `4-data-extraction/dataset/final-dataset.csv` del paquete de replicación (40 filas). Números de referencia: [1], [2], [3], [7], [14]–[18], [22], [26], [27], [32], [35]–[37], [39]–[44], [51]–[53], [57], [63], [64], [72], [73], [75], [78], [79], [81], [86]–[88], [90]–[92] (pp. 32–35). [73] y [81] son primarios; [12] y [80] son las mismas obras citadas como antecedentes.

## 2. Solapamiento medido con nuestro corpus

Comparación por DOI normalizado y, si no coincide, por título normalizado (razón ≥ 0,93) contra el RIS congelado de 273 registros; las 41 fichas y la lista maestra de 118 se cruzan por la clave Zotero. Todas las coincidencias fueron por DOI.

| Conjunto | Primarios de O'Dea 2026 | Proporción |
|---|---:|---:|
| Presentes en los 273 | 21 | 21/40 = 52,5 % |
| Pasan nuestro cribado de título y resumen (en los 118) | 17 | 17/40 |
| — de ellos, en los 41 con ficha | 9 | 9/40 |
| — de ellos, en el lote 3 operacional (sin evaluar a texto completo) | 7 | 7/40 |
| — de ellos, `T7P48XJA` (informe con adjunto corregido, sin ficha) | 1 | 1/40 |
| En los 273 pero excluidos en título y resumen | 4 | 4/40 |
| Ausentes de los 273 | 19 | 19/40 |
| — publicados antes de 2020 (fuera de nuestra ventana por diseño) | 7 | |
| — publicados de 2020 a 2025 | 12 | |

Restringido a nuestra ventana (2020–2027): 33 primarios, de los cuales 21 están en los 273 (21/33 = 63,6 %).

### 2.1. Primarios presentes en los 273

| Ref. | Año | DOI | Título | Clave | Estado en nuestro cribado |
|---:|---:|---|---|---|---|
| [7] | 2024 | 10.1145/3674734 | Agile C-states: A Core C-state Architecture for Latency Critical Applications Optimizing both T | `2WW6GXS3` | excluido en título y resumen |
| [15] | 2020 | 10.1145/3418899 | A Black-box Monitoring Approach to Measure Microservices Runtime Performance | `T7P48XJA` | pasa título y resumen; lote 2, Medición |
| [16] | 2024 | 10.1109/iscc61673.2024.10733735 | Studying the end-to-end performance, energy consumption and carbon footprint of fog application | `ELY9YAAQ` | incluido (41) |
| [17] | 2023 | 10.1109/icpads56603.2022.00082 | Service Level Objective Adaptive Energy Efficiency Management | `VYZ8ZDEK` | pasa título y resumen; lote 3, Operacional |
| [22] | 2024 | 10.1109/icsa59870.2024.00012 | Exploring Sustainable Alternatives for the Deployment of Microservices Architectures in the Clo | `KGNC2NVS` | pasa título y resumen; lote 3, Operacional |
| [26] | 2023 | 10.1007/978-3-031-48421-6_13 | An Empirical Evaluation of the Energy and Performance Overhead of Monitoring Tools on Docker-Ba | `LUA9TF6L` | incluido (41) |
| [32] | 2024 | 10.1109/icscc62041.2024.10690844 | Green Computing Implementation for Indonesian Higher Education Adopting Serverless Microservice | `4ILWDXXW` | incluido (41) |
| [36] | 2020 | 10.1109/wetice49692.2020.00026 | DRACeo: A smart simulator to deploy energy saving methods in microservices based networks | `SGGNRE7P` | incluido (41) |
| [37] | 2022 | 10.1109/ie54923.2022.9826775 | PISCO: A smart simulator to deploy energy saving methods in microservices based networks | `2ELB7TYN` | incluido (41) |
| [39] | 2023 | 10.1109/access.2023.3340195 | Model-Driven Dependability and Power Consumption Quantification of Kubernetes-Based Cloud-Fog C | `44ALZ2L7` | incluido (41) |
| [43] | 2024 | 10.1109/access.2024.3461149 | Efficient Microservice Deployment in the Edge-Cloud Networks With Policy-Gradient Reinforcement | `9EPN65BA` | pasa título y resumen; lote 3, Operacional |
| [44] | 2022 | 10.1109/micro56248.2022.00040 | SIMR: Single Instruction Multiple Request Processing for Energy-Efficient Data Center Microserv | `HJSYWV93` | excluido en título y resumen |
| [51] | 2024 | 10.1109/icws62655.2024.00079 | Anomaly Detection and Root Cause Analysis of Microservices Energy Consumption | `UEGZCAUF` | incluido (41) |
| [63] | 2020 | 10.1109/jiot.2020.3011057 | Improved QoS at the Edge Using Serverless Computing to Deploy Virtual Network Functions | `LXVJNI96` | pasa título y resumen; lote 3, Operacional |
| [64] | 2022 | 10.3390/app12125793 | Containerized Microservices Orchestration and Provisioning in Cloud Computing: A Conceptual Fra | `LDK3MY44` | incluido (41) |
| [73] | 2024 | 10.1109/icws62655.2024.00112 | Is it Worth Migrating a Monolith to Microservices? An Experience Report on Performance, Availab | `VYPWIQ5W` | incluido (41) |
| [79] | 2024 | 10.1109/access.2024.3486983 | Adaptive Security Framework for the Internet of Things: Improving Threat Detection and Energy O | `YGW5GKF4` | excluido en título y resumen |
| [81] | 2025 | 10.1109/tc.2025.3535826 | Energy-Delay-Aware Joint Microservice Deployment and Request Routing with DVFS in Edge: A Reinf | `SENWCA8L` | pasa título y resumen; lote 3, Operacional |
| [88] | 2023 | 10.1109/access.2023.3330649 | SatEdge: Platform of Edge Cloud at Satellite and Scheduling Mechanism for Microservice Modules | `B8B2X6EL` | excluido en título y resumen |
| [91] | 2024 | 10.1109/tgcn.2024.3420957 | GAS: DVFS-Driven Energy Efficiency Approach for Latency-Guaranteed Edge Computing Microservices | `SI97F7R3` | pasa título y resumen; lote 3, Operacional |
| [92] | 2021 | 10.1109/tnsm.2021.3126822 | X-MAN: A Non-Intrusive Power Manager for Energy-Adaptive Cloud-Native Network Functions | `JH3V7N2T` | pasa título y resumen; lote 3, Operacional |

Los cuatro excluidos en título y resumen: `B8B2X6EL` (SatEdge) salió por CE3 en la calibración (`cribadoMuestra30.md`, C12); `2WW6GXS3` (Agile C-states) por CE2 (`cribadoOla1A.md`, WA08); `HJSYWV93` (SIMR) y `YGW5GKF4` (marco de seguridad IoT) no tienen el código registrado en los archivos de cribado. Son decisiones coherentes con CE2, CE3 y CE5 de nuestro protocolo, que O'Dea et al. no tienen como tales: su EC4 solo excluye lo que es «only hardware or infrastructure» (Tabla 3, p. 6).

### 2.2. Primarios ausentes de los 273

Facetas de nuestra cadena congelada comprobadas por expresión regular sobre título y resumen (P = microservicio; V = ancla verde de la cadena o `sustainab*` a ≤ 3 palabras de microservicio; L = lente). No incluye las palabras clave indexadas de Scopus, que `TITLE-ABS-KEY` sí busca.

| Ref. | Año | DOI | Título | Ventana 2020–2027 | P | V | L | Texto comprobado |
|---:|---:|---|---|---|:-:|:-:|:-:|---|
| [87] | 2016 | 10.1109/tsusc.2017.2661339 | Energy Efficient Scheduling of Cloud Application Components with Brownout | no | sí | sí | no | título + resumen (OpenAlex) |
| [86] | 2017 | 10.1007/978-3-319-69035-3_14 | Energy efficient scheduling of application components via brownout and approximate markov decis | no | sí | sí | no | título + resumen (Semantic Scholar) |
| [42] | 2018 | 10.1109/mascots.2018.00030 | TeaStore: A Micro-Service Reference Application for Benchmarking, Modeling and Resource Managem | no | sí | sí | no | título + resumen (OpenAlex) |
| [53] | 2018 | 10.1109/tsusc.2018.2808493 | iBrownout: An Integrated Approach for Managing Energy and Brownout in Container-Based Clouds | no | sí | sí | no | título + resumen (OpenAlex) |
| [41] | 2019 | 10.1109/globecom38437.2019.9014114 | A Microservice Store for Efficient Edge Offloading | no | sí | sí | no | título + resumen (OpenAlex) |
| [57] | 2019 | 10.1109/icac.2019.00018 | Online Power Consumption Estimation for Functions in Cloud Applications | no | sí | sí | sí | título + resumen (OpenAlex) |
| [90] | 2019 | 10.1016/j.jnca.2019.102441 | Joint optimization of service request routing and instance placement in the microservice system | no | sí | sí | sí | título + resumen (Semantic Scholar) |
| [35] | 2020 | 10.1145/3423211.3425683 | Fifer: Tackling Resource Underutilization in the Serverless Era | sí | sí | no | no | título + resumen (OpenAlex) |
| [14] | 2021 | 10.1145/3472883.3486992 | Kraken: Adaptive Container Provisioning for Deploying Dynamic DAGs in Serverless Platforms | sí | sí | no | no | título + resumen (OpenAlex) |
| [27] | 2021 | 10.1109/access.2021.3075973 | DECA: A Dynamic Energy Cost and Carbon Emission-Efficient Application Placement Method for Edge | sí | sí | sí | no | título + resumen (OpenAlex) |
| [75] | 2021 | 10.1145/3412841.3441888 | An energy saving approach: understanding microservices as multidimensional entities in p2p netw | sí | sí | sí | no | título + resumen (OpenAlex) |
| [72] | 2022 | 10.1007/978-3-031-20984-0_38 | GreenFog: A Framework for Sustainable Fog Computing | sí | no | no | no | solo título |
| [78] | 2022 | 10.1007/978-3-031-07472-1_6 | Towards Greener Applications: Enabling Sustainable-aware Cloud Native Applications Design | sí | no | no | no | solo título |
| [52] | 2023 | 10.1109/ic2e59103.2023.00011 | Enriching Cloud-native Applications with Sustainability Features | sí | no | no | sí | título + resumen (OpenAlex) |
| [1] | 2024 | 10.1109/ic2e61754.2024.00021 | Towards Digital Sustainability: Involving Cloud Users as Key Players | sí | no | sí | no | título + resumen (OpenAlex) |
| [2] | 2024 | 10.1109/tnsm.2024.3497155 | Dynamic Management of Constrained Computing Resources for Serverless Services | sí | sí | sí | no | título + resumen (OpenAlex) |
| [3] | 2024 | 10.1007/s10723-024-09789-9 | Analyzing Energy-Efficient and Kubernetes-Based Autoscaling of Microservices Using Probabilisti | sí | sí | sí | no | solo título |
| [40] | 2024 | 10.1109/wetice64632.2024.00024 | RADIANCE: A CASE Tool For Green Software Design | sí | no | sí | sí | título + resumen (OpenAlex) |
| [18] | 2025 | 10.1016/j.comnet.2025.111158 | Enabling efficient collection and usage of network performance metrics at the edge | sí | sí | no | sí | título + resumen (OpenAlex) |

Lectura:

- Ninguno de los 12 ausentes de 2020 a 2025 tiene las tres facetas en título y resumen según el texto disponible. La ausencia es atribuible a la cadena, no a la cobertura de Scopus, con la salvedad de las palabras clave de Scopus, que no se pudieron consultar.
- De los 12 de la ventana: cuatro tienen población y ancla verde pero no la lente ([27] DECA, [75] Alvarez Valera et al., SAC 2021, [2] Adeppady et al. y [3] Agos Jawaddi et al., este último comprobado solo en el título). Es el patrón que la auditoría 13 (§5.2) atribuyó a la tercera faceta. Tres nombran microservicios pero ninguna frase de la faceta verde ([35] Fifer, [14] Kraken, [18] Calagna et al.). Cinco no nombran microservicios en título y resumen ([72], [78], [52], [1], [40]); con nuestro CI3 serían no-CI3 en título y resumen aunque la cadena los hubiera recuperado. O'Dea et al. buscaron en texto completo (p. 5), lo que explica que los alcanzaran.
- Por clase, los ausentes de la ventana son casi todos operacionales (colocación, autoescalado, aprovisionamiento serverless) o herramientas de diseño ([40] RADIANCE, [78] Vitali). RADIANCE y Vitali 2022 son los dos únicos con orientación de diseño entre los ausentes.

### 2.3. Nuestros 41 que no son primarios de O'Dea 2026

32 de nuestros 41 no están entre sus 40. Por qué, según su propio diseño:

- **Fuera de su ventana (2026):** `PXXW2JPD`, `DHXHSJRB`, `G8UK2MG7`, `Y2HZD6TC`, `YIT7ZVC9`, `Q6K44ERE`, `87P7XUS6`, `WYX84M93`, `WAFLHJ86`, `QTP7YREF` (10; IC1 limita a 2015–2025, Tabla 3, p. 6).
- **Secundarios, excluidos por su EC6:** `MP2NQLGA` (Araujo 2024), además de `YIT7ZVC9`, `87P7XUS6` y `WAFLHJ86`, ya contados arriba.
- **Citados por ellos como antecedente, no como primario:** Xiao, Gao y Bogner 2025 (`PADJYJWH`, su [84]) y Zhao, De Matteis y Bogner 2025 (`LPH2JHA6`, su [93]) aparecen en §2.1 (p. 3) como estudios que «analyse microservice granularity and architectural patterns in relation to energy consumption»; Legler et al. 2025 (`WYX84M93`, su [46]) igual. Son precisamente los estudios de diseño más cercanos a nuestras reglas. No se pudo verificar por qué no son primarios: la fecha de su búsqueda no está publicada **[NV]**.
- **Resto (2021–2025), 19:** `IZT7XDB9`, `DC4ZMY4T`, `KDH5VCPR`, `A6UDCVFI`, `J2CF6BGT`, `IDP3X2UU`, `JHZL6V2N`, `9E5UI9BK`, `RPULKEBA`, `CMBRXCGG`, `57AIHYEQ`, `AXWA9GHB`, `9NQPJE64`, `EK2P5EXC`, `6IH2RRGU`, `DUEP8RSF`, `BQVSGLUX`, `6N7IZBJ6`, `AJBUF7FZ` (incluye la encuesta `9NQPJE64`). Su cadena exige a la vez un término de medición y uno de compromiso, calidad, patrón o táctica (p. 5), y solo tres frases de energía; nuestra cadena admite carbono, *green software*, *energy-aware* y sostenibilidad próxima a microservicio. Ninguna de las dos contiene a la otra.

## 3. O'Dea (2025), ICSA-C, doi:10.1109/ICSA-C65153.2025.00031

- **Qué es.** *A Measurement-Driven Approach to Enhancing Sustainability in Microservice Architectures*, autor único, ICSA-C 2025, pp. 167–172 (Crossref y OpenAlex, 2026-11-14). Según su resumen (Semantic Scholar), propone un marco para evaluar la eficiencia energética de sistemas de microservicios con «a systematic method for energy assessment, identification of inefficiencies through anti-pattern analysis, and the application of green refactoring strategies». Es una propuesta de investigación doctoral; las «outcomes aim to provide actionable tools» (resumen). Está en nuestros 273 y en el lote 1 como `7FIVZKAA`, entre los informes no recuperados (`documentacion/protocoloRevisionSistematica.md` §11).
- **Versión abierta: no localizada.** OpenAlex: `is_oa: false`, `oa_status: closed`, `any_repository_has_fulltext: false`. Semantic Scholar: `openAccessPdf.status: CLOSED`. OpenAIRE: acceso `CLOSED`. arXiv: sin resultados por título. El portal de investigación de Groningen (`research.rug.nl`) respondió 403 a un cliente automático y el repositorio IRIS de L'Aquila (`ricerca.univaq.it`) devolvió un desafío de verificación de navegador; no se insistió ni se eludió. Queda como «identificado, no recuperado», con este motivo. No se leyó su texto completo: lo de arriba sale solo del resumen.
- **Relación con la revisión de 2026.** No figura entre los 40 primarios ni en la lista de referencias de arXiv:2608.04070 (búsqueda de «Measurement-Driven» en el texto: sin resultados). La revisión de 2026 cita del mismo grupo a Capuano, O'Dea y Muccini 2025 (ECSA), su [20], como antecedente (p. 2).

## 4. En qué se diferencia el aporte de esta tesis

Las afirmaciones sobre la tesis salen de `documentacion/protocoloRevisionSistematica.md` §1, §2 (punto 4), §3 y §10; las afirmaciones sobre O'Dea et al. llevan su página.

| Dimensión | O'Dea et al. 2026 | Esta tesis |
|---|---|---|
| Pregunta | Dónde se considera la energía, cómo se mide y qué soluciones arquitectónicas hay (Tabla 2, p. 5) | Unir un atributo verde, una métrica estimable en ejecución y una táctica, y distinguir la táctica que cambia el diseño de la que solo cambia la ejecución (§1, §3) |
| Producto | Mapa del campo y cuatro conclusiones generales (§7, pp. 29–30) | Catálogo acotado de 5–7 reglas de refactorización arquitectónica con condición de activación observable, y una plataforma que las evalúa sobre señales de ejecución (§2 punto 4; §3, RQ2–RQ3) |
| Táctica operacional frente a arquitectónica | Clasifica por etapa del ciclo de vida y por categoría de táctica; concluye que domina lo runtime (§4.1, p. 8; §6.1, pp. 23–24) | La clase de aporte es un campo obligatorio de extracción y protege la hipótesis: una táctica operacional no se convierte en regla de refactorización (§2 punto 4; §10) |
| Condición de aplicabilidad | No es un parámetro de extracción (parámetros de RQ1–RQ3, pp. 8, 23) **[I: a partir de los parámetros publicados]** | Se extrae como explícita, vaga o ausente (§10, «Condición de activación») |
| Medición frente a estimación | Diagnostica que domina la estimación basada en modelos (§5.4, p. 21) | Cada métrica se registra como medición o estimación según el propio estudio (§10, «Métrica y fuente») |
| Hueco declarado | Piden evaluar descomposición, topología de interacción y ubicación de datos desde la energía (§7.1, p. 29), atribución fina a interacciones entre servicios (§7.2, p. 29) y métricas por petición (§7.4, p. 30) | Es el espacio en el que la tesis propone y evalúa sus reglas: comunicación, granularidad y acoplamiento, con observaciones en ejecución (§2 punto 4; §3, RQ3) |
| Ventana y fuentes | 2015–2025; cuatro bibliotecas, texto completo; bola de nieve en dos sentidos (pp. 5–8) | 2020–2026 (registros indexados hasta el 2026-10-18); Scopus en título, resumen y palabras clave; bola de nieve de un nivel y búsqueda suplementaria abierta en esta caja |
| Secundarios | Excluidos (EC6, Tabla 3, p. 6) | Incluidos como clase «revisión»; la auditoría pide tratarlos aparte para no contar dos veces la evidencia |

Lectura de conjunto: las dos revisiones llegan a un diagnóstico compatible (lo runtime domina y la decisión de diseño está poco evaluada), pero la de O'Dea et al. termina en ese diagnóstico, mientras que esta tesis lo usa como punto de partida para separar la evidencia de diseño de la operacional y para convertir la primera en reglas con condición observable. La comparación no se puede apoyar en la cobertura: con solapamiento de 21 de 40 y 9 de nuestros 41 entre sus primarios, cada revisión recoge evidencia que la otra no tiene.

## 5. Lo que no se verificó

- La fecha exacta de la búsqueda de O'Dea et al. y las consultas adaptadas de ACM, Scopus y SpringerLink (solo se leyó la de IEEE y la cadena principal del paquete).
- Por qué Xiao et al. 2025, Zhao et al. 2025 y Legler et al. 2025 no son primarios suyos.
- El texto completo de O'Dea 2025 (sin versión abierta).
- La versión arbitrada de arXiv:2608.04070: a la fecha es un preprint enviado a ACM.
- Las palabras clave de Scopus de los 19 ausentes: la atribución «pérdida de la cadena» se apoya en título y resumen.
