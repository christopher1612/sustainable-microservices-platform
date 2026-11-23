# Búsqueda suplementaria en fuentes abiertas: resumen y contabilidad

**Fecha de consulta:** 2026-11-14. **Protocolo:** `protocolo.md`, inscrito antes de ejecutar (commit `baa42ee`).
**Alcance acotado:** solo fuentes con API abierta, sin sesión ni acceso institucional. No sustituye a reejecutar Scopus.
**Estado del cribado:** primer cribado de título y resumen (`cribado.md`) y segundo cribado independiente con `paqueteCandidatos.md` (`cribado2-parte1.md`, `cribado2-parte2.md`): kappa 0,818, 15 discrepancias, adjudicadas por los autores el 2026-11-18, con una muestra de 31 acuerdos revisada (`acuerdoCribado.md`). Las cifras de la caja son las de después de la adjudicación; el primer cribado daba 278 excluidos y 41 que pasan (S-L: 84 y 22).
**Otros productos de esta carpeta:** `revisionesCompetidoras.md` (posicionamiento frente a O'Dea et al. 2026 y solapamiento) y `sensibilidad.md` (validación de sensibilidad de la cadena canónica).

## 1. Caja PRISMA 2020 de la búsqueda suplementaria

Dos rutas. PRINCIPAL es la traducción de la cadena congelada (tres facetas). S-L son los registros que solo aparecen en OpenAlex al quitar la tercera faceta; es una ruta de sensibilidad, reportada aparte, y los autores deciden si entra en la caja PRISMA (protocolo §2).

| Etapa | PRINCIPAL | S-L | Total |
|---|---:|---:|---:|
| Registros devueltos | OpenAlex 524; Semantic Scholar 342; arXiv 34; DBLP 0 (no consultable) | OpenAlex 714 − 524 = 190 | 1090 |
| Registros únicos tras unir fuentes | 536 | 179 | 715 |
| Duplicados del corpus canónico (en los 273) | 225 | 8 | 233 |
| Duplicados de la bola de nieve (ya identificados en esa vía) | 22 | 25 | 47 |
| Retirados por P2 (tipo de documento) | 34 | 15 | 49 |
| Retirados por P2-preprint (sin versión arbitrada localizada) | 26 | 13 | 39 |
| Retirados por P3 (idioma) | 2 | 3 | 5 |
| Retirados por P4 (sin microservicio y ancla verde en título y resumen) | 14 | 9 | 23 |
| P1 (años) | 0: la ventana se aplicó en la consulta | 0 | 0 |
| P5 (regla de volumen) | no aplicada (213 < 400) | no aplicada (106 < 400) | — |
| **Cribados en título y resumen** | **213** | **106** | **319** (17 sin resumen) |
| Excluidos | 194 | 77 | 271 |
| **Pasan a texto completo** | **19** (incluir 11, frontera 8) | **29** (incluir 18, frontera 11) | **48** |
| Recuperados en versión abierta | | | 15 |
| Identificados, no recuperados, con URL abierta cuya descarga automática se rechazó | | | 20 |
| Identificados, no recuperados, sin versión abierta localizada | | | 13 |

Exclusiones por criterio. PRINCIPAL: no-CI3 58, CE3 49, CE6 45, no-CI4 24, CE1 8, CE4 7, CE5 1, CE2 1, CE7 1. S-L: CE3 21, no-CI3 20, CE4 13, CE6 7, no-CI4 7, CE1 4, CE2 2, CE5 2, CE7 1. Con la adjudicación, 7 exclusiones CE4 de S-L pasan y `BS070` y `BS096` cambian de CE4 a CE3 (`acuerdoCribado.md`); `BS161` y `BS221` (PRINCIPAL) no pasan con el criterio del primer cribado.

**Cobertura del corpus por las fuentes abiertas.** OpenAlex y Semantic Scholar, con la cadena traducida, reencuentran 233 de los 273 registros del corpus (85 %) y 40 de las 41 fichas admitidas.

**Por fuente (PRINCIPAL y S-L).** OpenAlex: 507 registros, 203 cribados, 91 de ellos solo en OpenAlex. Semantic Scholar: 339 registros, 122 cribados, 7 solo en Semantic Scholar. arXiv: 34 registros, 6 cribados, ninguno exclusivo; los preprints de arXiv sin versión arbitrada salen por P2-preprint.

## 2. Actualización a la fecha (registros posteriores a la exportación de Scopus)

Registros creados en OpenAlex después del 2026-10-18 (o, sin esa fecha, publicados después): 28 (PRINCIPAL 21, S-L 7), ninguno duplicado del corpus. Llegan al cribado 20 y pasan 4: BS054, BS153, BS155 (S-L) y BS299 (PRINCIPAL). Es una aproximación abierta a la actualización; la actualización formal exige reejecutar la cadena en Scopus y cotejar por EID, que requiere acceso institucional y queda fuera de este alcance.

## 3. Fuentes que no se pudieron consultar o se consultaron con límites

| Fuente | Qué pasó | Consecuencia |
|---|---|---|
| DBLP | La API respondió 202 con una página de verificación anti-bot («Making sure you're not a bot!») a un cliente automatizado (`datos/crudo/dblp/dblp_no_consultable.json`). No se eludió. | Sin aporte de DBLP. DBLP solo busca en títulos y casi todo lo que indexa en este campo está también en OpenAlex y Semantic Scholar. |
| OpenAlex | Sin clave, rechaza la paginación con cursor (401). Se usó paginación por página, que sí respondió y devolvió los 524 y 714 registros completos. Presupuesto diario compartido por IP. | Ninguna. |
| Crossref | No admite booleanos sobre título y resumen; se usó para metadatos, resúmenes y versiones publicadas de preprints. Respondió 429 en momentos de carga. | Ninguna sobre la búsqueda. |
| IEEE Xplore, ACM DL, Web of Science, Scopus | Fuera del alcance acotado (exigen clave, sesión o acceso institucional). | Declarado como límite. |
| Proximidad `W/3` | Solo Semantic Scholar admite proximidad de frase; en OpenAlex y arXiv se tradujo con frases fijas («sustainable microservice(s)», «microservice(s) sustainability»). | Traducción algo más estrecha que la cadena original en ese término. |

## 4. Candidatos que pasan

| id | Ruta | Decisión | Clase | DOI | Año | Título (abreviado) |
|---|---|---|---|---|---:|---|
| BS014 | PRINCIPAL | frontera | plataforma | 10.1007/978-3-032-19239-4_5 | 2026 | Optimizing CI/CD Pipelines for Microservices in High-Availability Azure… |
| BS035 | PRINCIPAL | incluir | medición | 10.1016/j.suscom.2025.101088 | 2025 | Energy consumption and workload prediction for edge nodes in the Computing Continuum |
| BS052 | PRINCIPAL | incluir | operacional | 10.1109/ccgrid49817.2020.00-65 | 2020 | A NSGA-II-based Approach for Multi-objective Micro-service Allocation… |
| BS075 | PRINCIPAL | incluir | operacional | 10.1109/icnpcv69434.2026.11708766 | 2026 | Empirical Evaluation of Energy Savings from Scale-to-Zero in Kubernetes |
| BS097 | PRINCIPAL | frontera | arquitectónica | 10.1109/jlt.2021.3063325 | 2021 | Energy Efficient Placement of Workloads in Composable Data Center Networks |
| BS140 | PRINCIPAL | frontera | arquitectónica | 10.17762/ijritcc.v11i2s.6027 | 2023 | An Adaptable Optimal Network Topology Model for Efficient Data Centre Design (resumen casi idéntico a BS097; posible CE7) |
| BS175 | PRINCIPAL | frontera | medición | 10.32520/stmsi.v13i1.3565 | 2024 | Microservices implementation using REST API for MSMEs based on Raspberry Pi |
| BS190 | PRINCIPAL | frontera | operacional | 10.34218/gjit_02_01_002 | 2025 | ECO CLOUD: AI-driven sustainable cloud architecture |
| BS211 | PRINCIPAL | incluir | mixta | 10.5120/ijca2025925975 | 2025 | Green Microservices: Energy-Efficient Design Strategies for Cloud-Native… |
| BS212 | PRINCIPAL | incluir | mixta | 10.5120/ijca2025926171 | 2025 | Zero-Trust Optimization for Energy-Efficient Microservices… |
| BS213 | PRINCIPAL | frontera | arquitectónica | 10.5120/ijca2025926173 | 2025 | A Context-Aware Adaptive Client–Server Optimization Model for Secure and Energy… |
| BS216 | PRINCIPAL | incluir | operacional | 10.5220/0014196800004932 | 2025 | Time-Aware Energy Optimization in Real-Time Fog-Based Microservices Environments |
| BS240 | PRINCIPAL | incluir | medición | 10.5281/zenodo.20816904 | 2026 | Energy Cost of Resilience in Kubernetes Microservices (depósito en Zenodo, póster: verificar CI1) |
| BS242 | PRINCIPAL | frontera | arquitectónica | 10.5281/zenodo.21343693 | 2026 | Enabling Real-Time Transaction Processing in Distributed Cloud Systems (Zenodo: verificar CI1) |
| BS270 | PRINCIPAL | incluir | operacional | 10.5935/jetia.v12i59.3379 | 2026 | Energy and QoS-Aware Microservice Resource Management Using Multi-Objective… |
| BS281 | PRINCIPAL | incluir | operacional | 10.63282/3117-5481/aijcst-v3i2p101 | 2021 | Adaptive Resource Management in Cloud-Native Architectures Using Predictive… |
| BS299 | PRINCIPAL | incluir | operacional | 10.71238/snnst.v1i02.182 | 2024 | Carbon-Aware Workload Shaping for Event-Driven Microservices Across Multi-Region… |
| BS311 | PRINCIPAL | frontera | medición | openalex:W7217968880 | 2025 | Perfilado energético de microservicios Python con eBPF (título en ruso: probable no-CI2) |
| BS314 | PRINCIPAL | incluir | mixta | openalex:W7218328742 | 2025 | Performance, Cost, and Sustainability Trade-offs in E-Commerce Platform Architectures |
| BS023 | S-L | frontera | operacional | 10.1007/s10586-026-06520-z | 2026 | Failure-resilient and carbon-efficient deployment of microservices… |
| BS028 | S-L | incluir | operacional | 10.1016/j.comnet.2026.112213 | 2026 | Investigating Pareto front multi-objective optimization for edge computing service placement (adjudicación) |
| BS031 | S-L | incluir | operacional | 10.1016/j.jnca.2025.104218 | 2025 | Energy-aware elastic scaling algorithm for microservices in Kubernetes clouds |
| BS032 | S-L | frontera | operacional | 10.1016/j.jpdc.2023.02.011 | 2022 | Affinity-Aware Resource Provisioning for Long-Running Applications… |
| BS044 | S-L | incluir | operacional | 10.1109/acsos49614.2020.00021 | 2020 | PRESTO: a latency-aware power-capping orchestrator for cloud-native microservices |
| BS054 | S-L | incluir | operacional | 10.1109/cec69861.2026.11727408 | 2026 | An Investigation of Multiobjective Dynamic Resource Allocation in Cloud… |
| BS055 | S-L | incluir | operacional | 10.1109/cloud60044.2023.00067 | 2023 | A Microservice-based SaaS Deployment in a Data Center Considering… |
| BS057 | S-L | incluir | operacional | 10.1109/cloudsummit68932.2026.00015 | 2026 | COSMOS-R2: Risk-Bounded Carbon-Constrained… |
| BS058 | S-L | incluir | operacional | 10.1109/compsac61105.2024.00077 | 2024 | Response Time and Energy-Aware Optimization for Co-Locating Microservices… |
| BS059 | S-L | frontera | operacional | 10.1109/csci51800.2020.00238 | 2020 | Kubernetes-based Workload Allocation Optimizer for Minimizing Power Consumption… |
| BS066 | S-L | frontera | operacional | 10.1109/ic2e59103.2023.00015 | 2023 | Towards Serverless Sky Computing: global workload distribution… |
| BS067 | S-L | frontera | operacional | 10.1109/ic2e65552.2025.00018 | 2025 | Energy-aware Prediction-based Scheduling of Dataflow Processing on the Cloud, Fog, and Edge (adjudicación) |
| BS071 | S-L | incluir | operacional | 10.1109/iccike67021.2025.11318214 | 2025 | Swarm Intelligence for Edge Microservices: Bio-Inspired Algorithms… (adjudicación) |
| BS074 | S-L | frontera | medición | 10.1109/icecet65726.2026.11633068 | 2026 | Application-Level Performance Benchmarking of AWS EKS and Azure AKS for Microservices |
| BS077 | S-L | incluir | operacional | 10.1109/icoeca66273.2025.00151 | 2025 | Predictive Auto-Scaling for Efficient Microservices Deployment… |
| BS088 | S-L | frontera | operacional | 10.1109/ipdpsw66978.2025.00162 | 2025 | DEEP: Edge-Based Dataflow Processing with Hybrid Docker Hub and Regional Registries |
| BS101 | S-L | incluir | operacional | 10.1109/nca61908.2024.00031 | 2024 | An analysis of Genetic Algorithms to support the management of edge computing infrastructures (adjudicación) |
| BS105 | S-L | frontera | operacional | 10.1109/tcc.2026.3668867 | 2026 | A Dual-Layer DRL-Based Bilateral Consensus Service Placement Approach for Edge Computing (adjudicación) |
| BS109 | S-L | incluir | operacional | 10.1109/tmc.2025.3641936 | 2025 | Hybrid Learning for Cold-Start-Aware Microservice Scheduling in Dynamic Edge… |
| BS112 | S-L | incluir | operacional | 10.1109/tnsm.2024.3497155 | 2024 | Dynamic Management of Constrained Computing Resources for Serverless Services |
| BS120 | S-L | frontera | mixta | 10.1145/3703790.3703831 | 2024 | Resource Slicing through Intelligent Orchestration of Energy-aware IoT services in Edge-Cloud Continuum (adjudicación) |
| BS122 | S-L | incluir | operacional | 10.1145/3757892.3757902 | 2025 | Towards Performance and Energy Aware Kubernetes Scheduler |
| BS123 | S-L | incluir | operacional | 10.1145/3773274.3774698 | 2025 | Power Aware Cluster Orchestration: Taxonomy, Initial Results, and Challenges |
| BS124 | S-L | incluir | operacional | 10.1145/3786148.3788624 | 2026 | Learning to Be Green: A Reinforcement Learning Agent for Sustainable Microservices |
| BS128 | S-L | frontera | operacional | 10.12732/ijam.v38i3s.178 | 2025 | Intelligent orchestration and energy-aware microservices for scalable big data… |
| BS152 | S-L | incluir | operacional | 10.23919/softcom66362.2025.11197363 | 2025 | A Comparison of Static and Dynamic Micro-Service Placement Strategies for Edge Computing (adjudicación) |
| BS153 | S-L | incluir | operacional | 10.23919/softcom70073.2026.11761162 | 2026 | ML-based Non-intrusive TCO Optimization for Media Microservices |
| BS155 | S-L | incluir | mixta | 10.24193/ubbi.2026.05 | 2026 | Edge Filtering and Energy-Aware Scheduling for IoT Anomaly Detection Pipelines |
| BS285 | S-L | frontera | operacional | 10.64751/ijdim.2025.v4.n3.pp173-183 | 2025 | Efficient resource allocation in heterogeneous cloud using genetic algorithm |

Los siete marcados «(adjudicación)» pasan por la resolución de las discrepancias del 2026-11-18: el primer cribado los excluía por CE4 y el segundo los hacía pasar. Seis son colocación o escalado de microservicios dentro de una red edge de un mismo nivel con la energía como objetivo, que la regla de la calibración y E4.3-bis, punto 1, sacan de CE4 (`BS067` y `BS105`, como frontera); `BS120` pasa como frontera por la decisión de granularidad de su resumen, y a texto completo sale por CE4 (`elegibilidad-2.csv`). Estado del texto completo de cada uno, con la URL abierta o el motivo: `textoCompleto.md`. Metadatos para importar: `candidatosParaZotero.bib`. Las copias abiertas están en `material-local/slr-candidatos/<id>/`, que no se versiona.

Lectura: 33 de los 48 son operacionales (autoescalado, scheduling, colocación con energía o carbono). La ruta S-L, que la cadena canónica no podía alcanzar, aporta más candidatos que la principal y casi todos son de esa capa.

## 5. Observaciones del cribado que deben revisarse al adjudicar

- **Preprints que el prefiltro no retiró:** BS142 (`10.20944/…`, preprints.org) y BS210 (arXiv, `10.48550/…`). La regla de prefijos de servidores de preprints se añadió en la bola de nieve (`bn03_resolver.py`) y no en esta vía; los dos salieron en el cribado por criterio. Los depósitos de Zenodo (`10.5281/…`: BS240, BS242) tampoco se trataron como preprints: su arbitraje se verifica a texto completo (CI1).
- **Duplicados probables:** BS140 y BS097 (resúmenes casi idénticos con autores distintos); BS305 tiene el resumen de DECA (BN073); BS227 y BS236 son artefactos de `G8UK2MG7` (CE7). BS170 y BS318 traen un resumen que no corresponde a su título.
- **Resumen de un tercero que menciona su propio uso de herramientas:** un depósito de Zenodo del conjunto declara en su resumen el uso de herramientas de generación de código; es contenido ajeno, se conserva literal en los datos crudos y en el paquete.

## 6. Límites

- Fuentes abiertas solamente; IEEE Xplore, ACM DL, Web of Science y Scopus quedan fuera. DBLP no fue consultable.
- La traducción de la cadena no es idéntica: sin `W/3` fuera de Semantic Scholar, con lematización en OpenAlex y sin filtro de idioma en la consulta (se aplicó en el prefiltro).
- El primer cribado lo hizo un solo revisor; el segundo cribado independiente, con el paquete ciego, da kappa 0,818 [0,722; 0,901], y sus 15 discrepancias las adjudicaron los autores el 2026-11-18 (`acuerdoCribado.md`).
- La actualización a la fecha es aproximada (fecha de creación en OpenAlex), no una reejecución de Scopus.
- La sede de varios candidatos (revistas de acceso abierto con revisión rápida) puede plantear dudas de CI1; el protocolo prohíbe decidir por la sede, así que se resuelve a texto completo.

## 7. Reejecución

```sh
G=documentacion/slr/busquedaSuplementaria/guiones; D=documentacion/slr/busquedaSuplementaria/datos; B=documentacion/slr/bolaDeNieve
python3 $G/sup01_buscar.py $D
python3 $G/sup02_candidatos.py $D $B/datos
python3 $B/guiones/cr01_paquete.py $D/candidatos.json BS "Búsqueda suplementaria en fuentes abiertas: paquete de cribado de título y resumen" documentacion/slr/busquedaSuplementaria/paqueteCandidatos.md $D/paquete_ids.json
python3 $B/guiones/cr02_tabla.py $D/candidatos.json $D/paquete_ids.json $D/decisiones.tsv documentacion/slr/busquedaSuplementaria/cribado.md "Búsqueda suplementaria en fuentes abiertas: cribado de título y resumen"
python3 $B/guiones/ft01_texto_completo.py $D/candidatos.json $D/paquete_ids.json $D/decisiones.tsv material-local/slr-candidatos documentacion/slr/busquedaSuplementaria/textoCompleto.md documentacion/slr/busquedaSuplementaria/candidatosParaZotero.bib bs:
# Sensibilidad (sensibilidad.md)
python3 $G/sens01_qgs.py $D $B/datos
python3 $G/sens02_decisiones_qgs.py $D/qgs_candidatos.json $D/qgs_paquete_ids.json $D/qgs_decisiones.tsv
python3 $G/sens03_sensibilidad.py $D $B/datos
```

`sup02` necesita los candidatos de la bola de nieve, porque deduplica entre vías. `datos/decisiones.tsv` es el primer cribado y no se modifica: de él salen `cribado.md` y el acuerdo de `../segundoCribado/kappaCandidatos.py`. La adjudicación está en la tabla «Resolución de las discrepancias» de `acuerdoCribado.md`, que `../sintesis/contarOtrasFuentes.py` aplica encima. `kappaCandidatos.py` reescribe `acuerdoCribado.md` sin esa tabla, y `ft01_texto_completo.py` con `decisiones.tsv` no la conoce (perdería las siete filas que entran por la adjudicación en `textoCompleto.md`): antes de reejecutarlos hay que conservar la resolución. Los guiones reutilizan las respuestas guardadas en `datos/crudo/`.
