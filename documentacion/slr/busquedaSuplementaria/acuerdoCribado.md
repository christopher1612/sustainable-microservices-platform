# Acuerdo entre cribados de los candidatos: busquedaSuplementaria

Generado por `../segundoCribado/kappaCandidatos.py` con el análisis inscrito en `../segundoCribado/protocolo.md`. No editar a mano.

| | Segundo: pasa | Segundo: no pasa | Total |
|---|---:|---:|---:|
| **Primero: pasa** | 41 | 0 | 41 |
| **Primero: no pasa** | 15 | 263 | 278 |
| **Total** | 56 | 263 | 319 |

| Medida | Valor |
|---|---:|
| Kappa de Cohen | 0,818 |
| IC 95 % (remuestreo, 10000 réplicas, semilla 20261114, percentiles) | [0,722; 0,901] |
| Acuerdo observado | 0,953 |
| Acuerdo positivo, 2a/(2a+b+c) | 0,845 |
| Acuerdo negativo, 2d/(2d+b+c) | 0,972 |
| PABAK, 2·Po − 1 | 0,906 |
| Discrepancias (b + c) | 15 |

## Discrepancias

Cada una la resuelven los autores con el resumen delante. Un candidato que la adjudicación hace pasar entra a la elegibilidad a texto completo solo si tiene una versión abierta; si no, queda como identificado y no recuperado.

Adjudicadas por los autores el 2026-11-18, con el resumen delante y sin suponer que ninguno de los dos cribados tenga razón. Las 15 son registros que pasa solo el segundo cribado (13 de la ruta S-L y 2 de la PRINCIPAL, `BS161` y `BS221`): pasan 7, todos de la ruta S-L (`BS028`, `BS067`, `BS071`, `BS101`, `BS105`, `BS120`, `BS152`), y no pasan 8 (CE3 3, no-CI3 3, CE1 1, CE4 1). Los que pasan son colocación o escalado de microservicios dentro de una red edge de un mismo nivel con la energía como objetivo, que la regla de la calibración y E4.3-bis, punto 1, sacan de CE4. De los 7, uno tiene versión abierta y se evaluó (`BS120`, excluido por CE4 a texto completo); `BS028` tiene una URL abierta cuya descarga se rechazó y los otros 5 no tienen versión abierta. La tabla de resolución está al final, con la revisión de una muestra de acuerdos; `../sintesis/contarOtrasFuentes.py` la lee para la caja PRISMA. `kappaCandidatos.py` reescribe este archivo sin estas resoluciones: hay que conservarlas antes de volver a ejecutarlo (si se pierden, `contarOtrasFuentes.py` falla).

### BS011 · `10.1007/978-3-031-92184-1_10`

- **Primer cribado:** excluir · no-CI3 · -
  - Evidencia: Engineering of Sustainability with Existing Levers in Cloud Services
  - Nota: Sin resumen.
- **Segundo cribado:** frontera · no-CI3 / CI1–CI5 · arquitectónica
  - Evidencia: "Engineering of Sustainability with Existing Levers in Cloud Services"
  - Nota: Solo título. «Levers» sugiere tácticas de sostenibilidad; no se sabe si los servicios en la nube son microservicios.
- **Resolución de los autores:** no pasa
- **Criterio aplicado en la resolución:** no-CI3
- **Motivo:** Sin resumen en ninguna fuente abierta. El título («Engineering of Sustainability with Existing Levers in Cloud Services») habla de servicios en la nube y de palancas de sostenibilidad, sin nombrar microservicios ni una arquitectura de servicios; la lectura de microservicios exige suponer lo que el título no dice, así que no se da la doble lectura que haría frontera. Mismo trato que `BN002` («Software Sustainability in the Age of Everything as a Service»), no-CI3 en los dos cribados.
- **¿Se consultó el texto completo?:** No (sin resumen ni versión abierta).

### BS020 · `10.1007/979-8-8688-2776-1_20`

- **Primer cribado:** excluir · CE1 · -
  - Evidencia: 12 services collapsed into one modular monolith
  - Nota: Capítulo divulgativo sin método.
- **Segundo cribado:** frontera · CE1 / CI1–CI5 · arquitectónica
  - Evidencia: "You watched the consolidation: 12 services collapsed into one modular monolith, the bill dropping to $8,000."
  - Nota: Capítulo divulgativo: consolidación de microservicios con encuadre verde en el título; el resumen no muestra método ni medición de energía.
- **Resolución de los autores:** no pasa
- **Criterio aplicado en la resolución:** CE1
- **Motivo:** Capítulo de un libro divulgativo cuyo resumen es la narración en segunda persona de un caso ilustrativo («You have already met David. In Chapter 9 , you watched his twelve-microservice analytics platform bleed money»), sin método, datos ni medición; la única cifra es la factura de la nube, no la energía. Es una nota sin método (CE1). La consolidación de doce servicios en un monolito modular sería una táctica, pero no hay un estudio que la sostenga.
- **¿Se consultó el texto completo?:** No (el resumen basta).

### BS028 · `10.1016/j.comnet.2026.112213`

- **Primer cribado:** excluir · CE4 · -
  - Evidencia: determining optimal micro-service placement within an edge infrastructure is a complex problem
  - Nota: Colocación en edge.
- **Segundo cribado:** incluir · CI1–CI5 · operacional
  - Evidencia: "a multi‐objective optimization effectively exploring the trade-off between power consumption and performances in micro-service edge placement is required"
  - Nota: Edge genérico con energía como objetivo (nodos activos); CE4 posible. Misma línea que BS101 y BS152.
- **Resolución de los autores:** pasa (incluir)
- **Criterio aplicado en la resolución:** CI1–CI5 · operacional
- **Motivo:** Colocación de microservicios en los nodos de una infraestructura edge con la energía como objetivo explícito («minimizing energy consumption is crucial, which requires limiting the number of active edge nodes»; «a multi-objective optimization effectively exploring the trade-off between power consumption and performances»): consolidación con la energía como objetivo dentro de una red edge de un mismo nivel. Es la regla de la calibración y E4.3-bis, punto 1; el resumen no reparte entre niveles, así que CE4 no aplica. Misma línea y autores que `BS101` y `BS152` (posible CE7 con `BS101` a texto completo).
- **¿Se consultó el texto completo?:** No: las fuentes informan dos copias abiertas (SSRN y el repositorio institucional de la universidad de los autores), pero la descarga automática respondió 403 y no se eludió. Queda como identificado, no recuperado, con URL abierta.

### BS062 · `10.1109/fnwf63303.2024.11028853`

- **Primer cribado:** excluir · CE4 · -
  - Evidencia: This paper introduces Edge-Mi, a microservice-based task migration framework tailored for mobility-aware edge computing
  - Nota: Migración en edge móvil.
- **Segundo cribado:** frontera · CE4 / CI1–CI5 · operacional
  - Evidencia: "We present the Edge-Mi framework, emphasizing its advantages in reducing latency, network usage, and energy consumption in an edge network."
  - Nota: Migración en edge; la granularidad de microservicio frente a VM o contenedor es una decisión de diseño.
- **Resolución de los autores:** no pasa
- **Criterio aplicado en la resolución:** CE4
- **Motivo:** Migración de tareas que sigue la movilidad de dispositivos IoT («a microservice-based task migration framework tailored for mobility-aware edge computing»), en un problema de descarga y migración de tareas del dispositivo al edge. La energía no es objetivo ni restricción de la decisión: es una de tres ventajas declaradas («emphasizing its advantages in reducing latency, network usage, and energy consumption»), es decir, métrica de resultado (E4.3-bis, punto 2). Usar el microservicio en lugar de la máquina virtual o el contenedor es la unidad de migración, no una decisión de diseño evaluada en energía. Si se leyera como edge de un nivel, saldría igual por no-CI4.
- **¿Se consultó el texto completo?:** No (el resumen basta).

### BS067 · `10.1109/ic2e65552.2025.00018`

- **Primer cribado:** excluir · CE4 · -
  - Evidencia: investigate an Energy-aware Prediction-based scheduling of dataflow processing on the cloud, fog, and edge method
  - Nota: Scheduling en el continuo.
- **Segundo cribado:** incluir · CI1–CI5 · operacional
  - Evidencia: "EPreMatch predicts the number of microservice replicas using GBR."
  - Nota: Continuo cloud-fog-edge (CE4 posible), pero evalúa el escalado de réplicas con energía y CO2.
- **Resolución de los autores:** pasa (frontera)
- **Criterio aplicado en la resolución:** CE4 / CI1–CI5 · operacional
- **Motivo:** El método tiene dos partes que caen en códigos distintos: predice el número de réplicas de cada microservicio («EPreMatch predicts the number of microservice replicas using GBR»), que es autoescalado y CE4 deja entrar, con la energía y el CO2 como objetivo («with the aim of reducing completion time and energy consumption»); y reparte esas réplicas entre dispositivos de nube, fog y edge, que es reparto entre niveles (CE4). Los dos códigos siguen siendo posibles después de aplicar las reglas; el texto completo diría cuál es el aporte principal (E4.3 a o b).
- **¿Se consultó el texto completo?:** No: sin versión abierta en OpenAlex y Semantic Scholar (por DOI) ni en arXiv (por DOI y por título), 2026-11-18. Queda como identificado, no recuperado.

### BS070 · `10.1109/iccc57788.2023.10233573`

- **Primer cribado:** excluir · CE4 · -
  - Evidencia: This paper focuses on minimizing energy consumption by addressing the joint microservice (MS) placement and computing resource allocation problem
  - Nota: Colocación en estaciones base.
- **Segundo cribado:** frontera · CE4 / CI1–CI5 · operacional
  - Evidencia: "This paper focuses on minimizing energy consumption by addressing the joint microservice (MS) placement and computing resource allocation problem"
  - Nota: Red celular (CE3 posible); BS096 es la versión ampliada de los mismos autores.
- **Resolución de los autores:** no pasa
- **Criterio aplicado en la resolución:** CE3
- **Motivo:** El objeto es un paradigma de red celular inalámbrica («distributed MS-aware wireless cellular networks»): la macro estación base invoca a las pequeñas estaciones base que tienen en caché los microservicios, con el modelo y los recursos de esa red. El microservicio es el módulo que se programa dentro de la infraestructura de dominio, que domina el objeto aunque la energía sea el objetivo (CE3). Mismo trato que `BS086` y `BS188` en esta vía. No se usa CE4: las pequeñas estaciones base son un mismo nivel.
- **¿Se consultó el texto completo?:** No (el resumen basta).

### BS071 · `10.1109/iccike67021.2025.11318214`

- **Primer cribado:** excluir · CE4 · -
  - Evidencia: The paper presents an edge computing framework of dynamic microservice location using swarm intelligence
  - Nota: Colocación en edge.
- **Segundo cribado:** incluir · CI1–CI5 · operacional
  - Evidencia: "a multi-objective placement model that balances cost, energy and latency"
  - Nota: Edge genérico; CE4 posible.
- **Resolución de los autores:** pasa (incluir)
- **Criterio aplicado en la resolución:** CI1–CI5 · operacional
- **Motivo:** Colocación dinámica de microservicios en un marco edge con la energía dentro del modelo de decisión («a multi-objective placement model that balances cost, energy and latency») y un resultado ligado a ella («optimization benchmarks can be reached faster when energy efficient is chosen as the priority»). El resumen no habla de niveles: es edge genérico y entra por la regla de la calibración; CE4 no aplica.
- **¿Se consultó el texto completo?:** No: sin versión abierta en OpenAlex y Semantic Scholar (por DOI) ni en arXiv (por DOI y por título), 2026-11-18. Queda como identificado, no recuperado.

### BS086 · `10.1109/infocom52122.2024.10621159`

- **Primer cribado:** excluir · CE3 · -
  - Evidencia: we propose ScalO-RAN, a control framework rooted in optimization and designed as an O-RAN rApp
  - Nota: Red de acceso radio.
- **Segundo cribado:** frontera · CE3 / CI1–CI5 · operacional
  - Evidencia: "We prototype ScalO-RAN on an OpenShift cluster with base stations, RIC, and a set of AI-based xApps deployed as micro-services."
  - Nota: Dominio O-RAN; escalado de aplicaciones en contenedores reduciendo energía.
- **Resolución de los autores:** no pasa
- **Criterio aplicado en la resolución:** CE3
- **Motivo:** El objeto es el control de la red de acceso radio abierta («a control framework rooted in optimization and designed as an O-RAN rApp that allocates and scales AI-based O-RAN applications»); las xApps desplegadas como microservicios son el vehículo, las restricciones que dominan son las de control de la RAN («must take control decisions within one second») y el hallazgo es de tiempo («primarily a time-constrained problem»). Dominio que domina (CE3), como `BS188` y `BS098` en esta vía.
- **¿Se consultó el texto completo?:** No (el resumen basta).

### BS096 · `10.1109/jiot.2024.3498905`

- **Primer cribado:** excluir · CE4 · -
  - Evidencia: aiming to minimize the total energy consumption
  - Nota: Caché y asignación en estaciones base.
- **Segundo cribado:** frontera · CE4 / CI1–CI5 · operacional
  - Evidencia: "we investigate the joint problem of MS caching, computation task assignment, and computing resource allocation, aiming to minimize the total energy consumption."
  - Nota: Ampliación de BS070 por los mismos autores; si ambos pasan, valorar CE7 a texto completo.
- **Resolución de los autores:** no pasa
- **Criterio aplicado en la resolución:** CE3
- **Motivo:** Ampliación de `BS070` por los mismos autores, con el mismo paradigma de red celular («decomposing large applications/services into lightweight microservices (MSs) distributed among small base stations»). Mismo motivo: la infraestructura de la red celular domina el objeto aunque la energía sea el objetivo (CE3). Al no pasar ninguno de los dos, no hace falta decidir CE7 entre ellos.
- **¿Se consultó el texto completo?:** No (el resumen basta).

### BS101 · `10.1109/nca61908.2024.00031`

- **Primer cribado:** excluir · CE4 · -
  - Evidencia: We propose a mechanism to solve the placement problem based on genetic algorithms to solve the micro-service placement problem
  - Nota: Colocación en edge.
- **Segundo cribado:** incluir · CI1–CI5 · operacional
  - Evidencia: "An additional goal is to minimize energy consumption, meaning that the number of powered-on edge nodes must be kept as low as possible."
  - Nota: Edge genérico; CE4 posible. Misma línea que BS028.
- **Resolución de los autores:** pasa (incluir)
- **Criterio aplicado en la resolución:** CI1–CI5 · operacional
- **Motivo:** Colocación de microservicios en una infraestructura edge con la energía como objetivo de la decisión («An additional goal is to minimize energy consumption, meaning that the number of powered-on edge nodes must be kept as low as possible»): consolidación dentro de una red edge de un mismo nivel (regla de la calibración; E4.3-bis, punto 1). CE4 no aplica. Mismos autores y misma línea que `BS028`, que parece su ampliación en revista: CE7 se decidiría a texto completo.
- **¿Se consultó el texto completo?:** No: sin versión abierta en OpenAlex y Semantic Scholar (por DOI) ni en arXiv (por DOI y por título), 2026-11-18. Queda como identificado, no recuperado.

### BS105 · `10.1109/tcc.2026.3668867`

- **Primer cribado:** excluir · CE4 · -
  - Evidencia: we propose a bilateral consensus service placement (BCSP) algorithm
  - Nota: Colocación en edge.
- **Segundo cribado:** frontera · CE4 / CI1–CI5 · operacional
  - Evidencia: "where ESs pursue higher incentive returns while reducing energy consumption"
  - Nota: Placement en edge; la energía entra en el modelo, pero los resultados solo informan eficiencia y fiabilidad.
- **Resolución de los autores:** pasa (frontera)
- **Criterio aplicado en la resolución:** no-CI4 / CI1–CI5 · operacional
- **Motivo:** Colocación de microservicios entre servidores edge una vez descargadas las tareas («effectively matching tasks with microservices after offloading»), es decir, dentro de un mismo nivel; la energía es parte del objetivo de los servidores en el modelo de decisión («ESs pursue higher incentive returns while reducing energy consumption»), así que CE4 no aplica (E4.3-bis, punto 1). Pero los resultados del resumen solo informan eficiencia y fiabilidad, y la energía puede ser lateral (no-CI4). Los dos códigos siguen siendo posibles: frontera.
- **¿Se consultó el texto completo?:** No: sin versión abierta en OpenAlex y Semantic Scholar (por DOI) ni en arXiv (por DOI y por título), 2026-11-18. Queda como identificado, no recuperado.

### BS120 · `10.1145/3703790.3703831`

- **Primer cribado:** excluir · CE4 · -
  - Evidencia: deploying them in an energy-aware manner to optimal computing nodes in the edge-cloud continuum by applying resource and network slicing methods
  - Nota: Colocación en el continuo.
- **Segundo cribado:** frontera · CE4 / CI1–CI5 · mixta
  - Evidencia: "an intelligent orchestration concept for breaking down IoT applications into granular microservices, called nanoservices, and deploying them in an energy-aware manner"
  - Nota: Continuo edge-cloud; la descomposición en nanoservicios es decisión de diseño. Concepto sin evaluación declarada.
- **Resolución de los autores:** pasa (frontera)
- **Criterio aplicado en la resolución:** CE4 / CI1–CI5 · mixta
- **Motivo:** El despliegue con conciencia energética en el continuo edge-nube sería CE4, pero el resumen incluye una decisión de granularidad («breaking down IoT applications into granular microservices, called nanoservices»), y CE4 solo excluye cuando no hay decisión sobre el diseño del microservicio. Si la descomposición es aporte o solo la unidad de despliegue lo dice el texto completo: frontera.
- **¿Se consultó el texto completo?:** Sí, después de la adjudicación: versión abierta en arXiv (2412.03181v1). Evaluado a texto completo el 2026-11-18 y excluido por CE4 (`elegibilidad-2.csv`): la descomposición en nanoservicios viene de un trabajo previo y no se estudia, la decisión elige entre nodos locales, edge y nube (PDF p. 1–2) y el escenario es hipotético.

### BS152 · `10.23919/softcom66362.2025.11197363`

- **Primer cribado:** excluir · CE4 · -
  - Evidencia: We propose an optimization model based on dynamic programming
  - Nota: Colocación en edge.
- **Segundo cribado:** incluir · CI1–CI5 · operacional
  - Evidencia: "The problem of optimal allocation of micro-services to the infrastructure is a typical problem that aims to reduce power consumption and response time."
  - Nota: Edge genérico; CE4 posible. Misma línea que BS028 y BS101.
- **Resolución de los autores:** pasa (incluir)
- **Criterio aplicado en la resolución:** CI1–CI5 · operacional
- **Motivo:** Asignación de microservicios a una infraestructura edge con la potencia como objetivo («a typical problem that aims to reduce power consumption and response time») y resultados ligados a ella (nodos que se encienden y apagan; «the power consumption is close to the minimum»): consolidación dentro de una red edge de un mismo nivel (regla de la calibración; E4.3-bis, punto 1). CE4 no aplica. Misma línea que `BS028` y `BS101`.
- **¿Se consultó el texto completo?:** No: sin versión abierta en OpenAlex y Semantic Scholar (por DOI) ni en arXiv (por DOI y por título), 2026-11-18. Queda como identificado, no recuperado.

### BS161 · `10.29304/jqcsm.2025.17.11963`

- **Primer cribado:** excluir · no-CI3 · -
  - Evidencia: This paper reviews the developments of recent distributed scheduling algorithms across cloud computing, energy systems, manufacturing, and quantum computing areas
  - Nota: Revisión de algoritmos de scheduling; los microservicios son el vehículo de la arquitectura propuesta.
- **Segundo cribado:** frontera · CI1–CI5 / no-CI3 · operacional
  - Evidencia: "We present an energy-efficient architecture that is realized via containerized microservices on a Kubernetes orchestration engine, achieving 30% decreased energy consumption"
  - Nota: Revisión de scheduling distribuido en varios dominios; no queda claro si los microservicios son el objeto o solo la realización de la arquitectura.
- **Resolución de los autores:** no pasa
- **Criterio aplicado en la resolución:** no-CI3
- **Motivo:** Revisión de algoritmos de scheduling distribuido en varios dominios («reviews the developments of recent distributed scheduling algorithms across cloud computing, energy systems, manufacturing, and quantum computing areas»); los microservicios en Kubernetes son solo la forma en que se realiza la arquitectura propuesta («an energy-efficient architecture that is realized via containerized microservices»), no el objeto de estudio. Mismo trato que `BS024` («implemented as containerized microservices»), no-CI3 en los dos cribados.
- **¿Se consultó el texto completo?:** No (el resumen basta).

### BS221 · `10.52783/jisem.v11i3s.14905`

- **Primer cribado:** excluir · no-CI3 · -
  - Evidencia: This article offers an extensive academic examination of the fundamental concepts, architecture, performance metrics, and methodologies involved in the development of environmentally sustainable software systems.
  - Nota: Arquitectura verde en general.
- **Segundo cribado:** frontera · CI1–CI5 / no-CI3 · revisión
  - Evidencia: "the study examines how architectural decisions, including service granularity, workload scheduling, and resource management, directly shape environmental outcomes"
  - Nota: Revisión de arquitectura verde general; los microservicios son uno de varios enfoques.
- **Resolución de los autores:** no pasa
- **Criterio aplicado en la resolución:** no-CI3
- **Motivo:** Revisión de arquitectura de software verde en general; los microservicios son uno de varios enfoques junto a serverless, edge y reducción de datos («green architectural approaches such as microservices, serverless architectures, edge computing, and data reduction techniques»). El objeto no es un sistema de microservicios; la granularidad de servicio aparece como una decisión arquitectónica entre otras.
- **¿Se consultó el texto completo?:** No (el resumen basta).

## Resolución de las discrepancias

Decisión de los autores del 2026-11-18. «Pasa» lleva entre paréntesis la decisión con que entra a la búsqueda del texto completo (incluir o frontera), que es la que cuenta en la caja PRISMA.

| id | clave | resolución | criterio | motivo |
|---|---|---|---|---|
| BS011 | `10.1007/978-3-031-92184-1_10` | no pasa | no-CI3 | Sin resumen; el título habla de servicios en la nube, no de microservicios (como `BN002`). |
| BS020 | `10.1007/979-8-8688-2776-1_20` | no pasa | CE1 | Capítulo divulgativo: narración de un caso, sin método ni medición de energía. |
| BS028 | `10.1016/j.comnet.2026.112213` | pasa (incluir) | CI1–CI5 · operacional | Colocación de microservicios en una red edge de un nivel con la energía como objetivo (nodos activos); CE4 no aplica (E4.3-bis, punto 1). URL abierta rechazada: no recuperado. |
| BS062 | `10.1109/fnwf63303.2024.11028853` | no pasa | CE4 | Migración de tareas que sigue la movilidad del dispositivo; la energía es una ventaja declarada, no objetivo (E4.3-bis, punto 2). |
| BS067 | `10.1109/ic2e65552.2025.00018` | pasa (frontera) | CE4 / CI1–CI5 · operacional | Autoescalado de réplicas con energía y CO2 como objetivo (entra) junto con reparto entre nube, fog y edge (CE4): dos códigos honestos. Sin versión abierta: no recuperado. |
| BS070 | `10.1109/iccc57788.2023.10233573` | no pasa | CE3 | La red celular (estaciones base) domina el objeto; el microservicio es el módulo programado en ella. |
| BS071 | `10.1109/iccike67021.2025.11318214` | pasa (incluir) | CI1–CI5 · operacional | Colocación de microservicios en edge genérico con la energía en el modelo multiobjetivo. Sin versión abierta: no recuperado. |
| BS086 | `10.1109/infocom52122.2024.10621159` | no pasa | CE3 | El control de la O-RAN domina el objeto; las xApps son el vehículo y el hallazgo es de tiempo. |
| BS096 | `10.1109/jiot.2024.3498905` | no pasa | CE3 | Ampliación de `BS070`: mismo motivo (red celular). |
| BS101 | `10.1109/nca61908.2024.00031` | pasa (incluir) | CI1–CI5 · operacional | Colocación en una red edge de un nivel con la energía como objetivo (nodos encendidos); posible CE7 con `BS028`. Sin versión abierta: no recuperado. |
| BS105 | `10.1109/tcc.2026.3668867` | pasa (frontera) | no-CI4 / CI1–CI5 · operacional | Colocación entre servidores edge de un nivel con la energía en el objetivo de los servidores, pero sin resultado energético en el resumen: táctica operacional o no-CI4. Sin versión abierta: no recuperado. |
| BS120 | `10.1145/3703790.3703831` | pasa (frontera) | CE4 / CI1–CI5 · mixta | Reparto en el continuo (CE4) con una decisión de granularidad (nanoservicios) que CE4 no excluye. Recuperado: excluido por CE4 a texto completo. |
| BS152 | `10.23919/softcom66362.2025.11197363` | pasa (incluir) | CI1–CI5 · operacional | Asignación de microservicios en una red edge de un nivel con la potencia como objetivo y resultado. Sin versión abierta: no recuperado. |
| BS161 | `10.29304/jqcsm.2025.17.11963` | no pasa | no-CI3 | Revisión de scheduling en varios dominios; los microservicios solo realizan la arquitectura propuesta (como `BS024`). |
| BS221 | `10.52783/jisem.v11i3s.14905` | no pasa | no-CI3 | Revisión de arquitectura verde general; los microservicios son un enfoque entre varios. |

## Muestra de acuerdos revisada

Para los candidatos no se había generado una muestra de acuerdos. Los autores decidieron revisarla, con el mismo diseño que la del corpus (`../segundoCribado/muestraAcuerdos.md`): muestra aleatoria simple del 10 % de los acuerdos en la variable principal (pasa o no pasa), redondeado hacia arriba, con semilla fija. Los 304 acuerdos se ordenan por id y se extraen con `random.Random(20261118).sample`: 31 registros. Revisada el 2026-11-18 con el resumen delante: 31 confirmados y 0 en que discrepan. Donde los dos cribados usan códigos distintos para excluir, se anota cuál corresponde; ninguno cambia la decisión.

| id | clave | decisión común | criterio primero | criterio segundo | resolución | criterio | motivo |
|---|---|---|---|---|---|---|---|
| BS002 | `10.1002/cpe.8035` | no pasa | no-CI3 | no-CI3 | confirmado | no-CI3 | Gestión y migración de contenedores y máquinas virtuales en la nube; los microservicios solo aparecen en la primera frase. |
| BS004 | `10.1002/itl2.70203` | no pasa | no-CI4 | no-CI4 | confirmado | no-CI4 | Co-ubicación de pods; la energía no se evalúa («quantifiable gains like latency and energy savings are reserved for future evaluation»). |
| BS010 | `10.1007/978-3-031-90065-5_26` | no pasa | no-CI3 | no-CI3 | confirmado | no-CI3 | Sin resumen; asignación dinámica de recursos en la nube, sin microservicios en el título. |
| BS026 | `10.1007/s11761-020-00306-w` | no pasa | CE3 | CE3 | confirmado | CE3 | Predicción del consumo de edificios; los microservicios son la metodología de soporte. |
| BS031 | `10.1016/j.jnca.2025.104218` | pasa | CI | CI1–CI5 | confirmado | pasa · operacional | Sin resumen; el título es escalado energético de microservicios en Kubernetes. |
| BS042 | `10.1109/access.2024.3416087` | no pasa | CE6 | CE6 | confirmado | CE6 | Técnicas de despliegue sin energía. |
| BS053 | `10.1109/ccgrid68966.2026.00080` | no pasa | no-CI3 | no-CI3 | confirmado | no-CI3 | Ajuste fino de modelos de lenguaje pequeños; la orquestación de microservicios es solo la tarea de ejemplo. |
| BS058 | `10.1109/compsac61105.2024.00077` | pasa | CI | CI1–CI5 | confirmado | pasa · operacional | Co-ubicación de microservicios y tareas fuera de línea con DVFS y un indicador de tiempo de respuesta y energía. |
| BS081 | `10.1109/icsd60021.2024.10751375` | no pasa | CE3 | CE3 | confirmado | CE3 | Agricultura. |
| BS093 | `10.1109/isie51358.2023.10228045` | no pasa | CE3 | CE3 | confirmado | CE3 | Calentador de agua doméstico. |
| BS116 | `10.1117/12.3111015` | no pasa | CE3 | CE3 | confirmado | CE3 | Control del tráfico; las emisiones son las del tráfico. |
| BS118 | `10.1142/s012915642540470x` | no pasa | CE3 | CE3 | confirmado | CE3 | Liquidación del mercado eléctrico. |
| BS122 | `10.1145/3757892.3757902` | pasa | CI | CI1–CI5 | confirmado | pasa · operacional | Scheduler de Kubernetes para microservicios con carbono operacional y embebido. |
| BS124 | `10.1145/3786148.3788624` | pasa | CI | CI1–CI5 | confirmado | pasa · operacional | Asignación de contenedores de microservicios con energía y nodos activos en la política. |
| BS128 | `10.12732/ijam.v38i3s.178` | pasa | CI/no-CI3 | no-CI3 / CI1–CI5 | confirmado | pasa (frontera) · operacional | Cargas Spark y Hadoop sobre microservicios en contenedores con la energía en el scheduling; la duda de CI3 es honesta. |
| BS130 | `10.13052/jwe1540-9589.2474` | no pasa | CE3 | CE3 | confirmado | CE3 | Canales de cobro de electricidad. |
| BS131 | `10.13272/j.issn.1671-251x.17808` | no pasa | CE3 | CE3 | confirmado | CE3 | Minería del carbón. |
| BS155 | `10.24193/ubbi.2026.05` | pasa | CI | CI1–CI5 | confirmado | pasa · mixta | Planificador energético de réplicas de microservicios en Kubernetes y filtrado en el borde. |
| BS176 | `10.32782/2663-5941/2025.6.2/47` | no pasa | CE6 | CE6 | confirmado | CE6 | «Green» es el de blue-green; sin energía. |
| BS190 | `10.34218/gjit_02_01_002` | pasa | no-CI3/CI | CI1–CI5 / no-CI3 | confirmado | pasa (frontera) · operacional | Scheduling del entrenamiento de modelos por carbono con un modelo de ejecución de microservicios; la duda con no-CI3 es honesta (a texto completo resultó no-CI3). |
| BS197 | `10.36348/gajeb.2026.v08i04.046` | no pasa | no-CI4 | no-CI4 | confirmado | no-CI4 | Revisión de streaming y arquitecturas de eventos; el scheduling energético solo aparece como línea futura. |
| BS204 | `10.37547/tajet/volume08issue01-17` | no pasa | CE3 | no-CI3 | confirmado | CE3 | Gestión de pedidos del comercio minorista; el dominio domina. El no-CI3 del segundo cribado lleva a lo mismo. |
| BS210 | `10.48550/arxiv.2204.00178` | no pasa | no-CI3 | CE4 | confirmado | no-CI3 | Colocación de funciones de red virtualizadas en redes móviles. El CE4 del segundo cribado lleva a lo mismo. |
| BS214 | `10.51483/ijaiml.6.6s.2026.378-386` | no pasa | CE6 | CE6 | confirmado | CE6 | «Green Anaconda» es el nombre del optimizador; el resumen no nombra energía ni carbono. |
| BS232 | `10.5281/zenodo.18670138` | no pasa | no-CI3 | no-CI3 | confirmado | no-CI3 | Revisión de monitorización de sistemas distribuidos en general. |
| BS268 | `10.58532/nbennurdmebda7` | no pasa | CE3 | CE3 | confirmado | CE3 | Previsión de carga de la red eléctrica. |
| BS269 | `10.58532/nbennurmoml6` | no pasa | no-CI3 | no-CI3 | confirmado | no-CI3 | Capítulo sobre despliegue de modelos de ML. |
| BS281 | `10.63282/3117-5481/aijcst-v3i2p101` | pasa | CI | CI1–CI5 / no-CI4 | confirmado | pasa · operacional | Autoescalado y colocación por aprendizaje por refuerzo con la energía en el objetivo, sobre microservicios en Kubernetes. |
| BS294 | `10.70593/978-81-984306-5-6_2` | no pasa | no-CI3 | no-CI3 | confirmado | no-CI3 | Arquitectura de nube híbrida en general. |
| BS307 | `openalex:W7216621852` | no pasa | no-CI3 | no-CI3 | confirmado | no-CI3 | Ecosistema de ERP. |
| BS314 | `openalex:W7218328742` | pasa | CI | CI1–CI5 | confirmado | pasa · mixta | Comparación de estilos de arquitectura con la energía entre las métricas (a texto completo salió por CE1). |
