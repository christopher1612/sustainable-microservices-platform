# Acuerdo entre cribados de los candidatos: bolaDeNieve

Generado por `../segundoCribado/kappaCandidatos.py` con el análisis inscrito en `../segundoCribado/protocolo.md`. No editar a mano.

| | Segundo: pasa | Segundo: no pasa | Total |
|---|---:|---:|---:|
| **Primero: pasa** | 19 | 2 | 21 |
| **Primero: no pasa** | 3 | 117 | 120 |
| **Total** | 22 | 119 | 141 |

| Medida | Valor |
|---|---:|
| Kappa de Cohen | 0,863 |
| IC 95 % (remuestreo, 10000 réplicas, semilla 20261114, percentiles) | [0,721; 0,969] |
| Acuerdo observado | 0,965 |
| Acuerdo positivo, 2a/(2a+b+c) | 0,884 |
| Acuerdo negativo, 2d/(2d+b+c) | 0,979 |
| PABAK, 2·Po − 1 | 0,929 |
| Discrepancias (b + c) | 5 |

## Discrepancias

Cada una la resuelven los autores con el resumen delante. Un candidato que la adjudicación hace pasar entra a la elegibilidad a texto completo solo si tiene una versión abierta; si no, queda como identificado y no recuperado.

Adjudicadas por los autores el 2026-11-18, con el resumen delante y sin suponer que ninguno de los dos cribados tenga razón. De las 2 que pasa solo el primer cribado, pasa 1 (`BN087`) y no pasa 1 (`BN126`, no-CI5); de las 3 que pasa solo el segundo, no pasa ninguna (CE7, CE4, no-CI3). Pasan a texto completo 20 (21 − 1); `BN087` no tiene versión abierta y sigue como identificado, no recuperado. La tabla de resolución está al final, con la revisión de una muestra de acuerdos; `../sintesis/contarOtrasFuentes.py` la lee para la caja PRISMA. `kappaCandidatos.py` reescribe este archivo sin estas resoluciones: hay que conservarlas antes de volver a ejecutarlo (si se pierden, `contarOtrasFuentes.py` falla).

### BN078 · `10.1109/ccgridw69005.2026.00036`

- **Primer cribado:** excluir · CE7 · -
  - Evidencia: This paper describes the implementation artifact of Spanergy
  - Nota: Apéndice de artefacto del estudio G8UK2MG7 (en los 41); se conserva el informe completo.
- **Segundo cribado:** incluir · CI1–CI5 · medición
  - Evidencia: «attributes measured energy consumption to request segments, namely trace spans»
  - Nota: Apéndice de artefacto: posible CE7 frente al artículo principal de Spanergy; verificar a texto completo.
- **Resolución de los autores:** no pasa
- **Criterio aplicado en la resolución:** CE7
- **Motivo:** El resumen se presenta como el apéndice de artefacto de Spanergy («This paper describes the implementation artifact of Spanergy that also provides the full raw dataset, and the reproducibility-oriented analysis workflow»): mismos autores, mismo método y misma evaluación que el artículo principal, que ya está en el corpus e incluido como medición (`G8UK2MG7`). Es otro informe del mismo estudio; se conserva el más completo. La medición por tramo de traza que cita el segundo cribado es el aporte de `G8UK2MG7`, no uno nuevo.
- **¿Se consultó el texto completo?:** No (el resumen basta).

### BN079 · `10.1109/comsnets56262.2023.10041344`

- **Primer cribado:** excluir · CE4 · -
  - Evidencia: allows the efficient allocation of resources within the continuum
  - Nota: Scheduling en el continuo.
- **Segundo cribado:** frontera · CE4 · operacional
  - Evidencia: «Our EELAS prototype integrates with Kubernetes and is capable of reducing the overall energy consumption of cloud-to-things resources»
  - Nota: Scheduling energético en Kubernetes (operacional) o asignación en el continuo (CE4); cargas de inferencia ML.
- **Resolución de los autores:** no pasa
- **Criterio aplicado en la resolución:** CE4
- **Motivo:** La decisión reparte cargas de inferencia de ML entre niveles del continuo («allows the efficient allocation of resources within the continuum»; «reducing the overall energy consumption of cloud-to-things resources»; latencia «from far-edge devices»). Es reparto entre niveles (E4.3-bis, punto 2) sin decisión sobre el diseño del microservicio; que el prototipo use Kubernetes no lo convierte en un clúster genérico, y los microservicios solo aparecen como contexto en la primera frase.
- **¿Se consultó el texto completo?:** No (el resumen basta).

### BN087 · `10.1109/percomworkshops59983.2024.10502788`

- **Primer cribado:** incluir · CI · operacional
  - Evidencia: This paper proposes a framework LEASE that dynamically schedules resources in serverless functions catering to different microservices
  - Nota: Scheduling con energía en edge genérico; resultados centrados en tiempo; confirmar a texto completo.
- **Segundo cribado:** excluir · CE4 · 
  - Evidencia: «offloads functions from over-provisioned edge nodes to under-provisioned peer nodes, considering the expended energy in the process»
  - Nota: Offloading entre nodos edge serverless; resultados en tiempo y fallos.
- **Resolución de los autores:** pasa (incluir)
- **Criterio aplicado en la resolución:** CI1–CI5 · operacional
- **Motivo:** Scheduling de funciones serverless que sirven microservicios dentro de una red de nodos edge pares, de un mismo nivel («offloads functions from over-provisioned edge nodes to under-provisioned peer nodes, considering the expended energy in the process»), con la energía como criterio de la decisión (título: «Leveraging Energy-Awareness»). Es la regla de la calibración (scheduling energético de microservicios en edge genérico) y no reparto entre niveles (E4.3-bis, punto 1), así que CE4 no aplica. Que los resultados del resumen sean de tiempo y fallos deja abierto no-CI4, que se decide a texto completo.
- **¿Se consultó el texto completo?:** No: sin versión abierta en OpenAlex y Semantic Scholar (por DOI) ni en arXiv (por DOI y por título), búsqueda del 2026-11-18. Queda como identificado, no recuperado.

### BN102 · `10.3390/s21041378`

- **Primer cribado:** excluir · no-CI3 · -
  - Evidencia: two container orchestration tools (i.e., Docker Swarm and Kubernetes) are tested and compared on a baseline IoT gateways testbed
  - Nota: Contenedores en pasarelas IoT; no son sistemas de microservicios.
- **Segundo cribado:** frontera · CI3 · plataforma
  - Evidencia: «evaluate the time it takes to prepare and deploy a container (creation time), Central Processing Unit (CPU) utilization for concurrent containers deployment, memory usage under different traffic loads, and energy consumption»
  - Nota: Mide energía de Docker Swarm frente a Kubernetes en pasarelas IoT; dudoso si el objeto es un sistema de microservicios.
- **Resolución de los autores:** no pasa
- **Criterio aplicado en la resolución:** no-CI3
- **Motivo:** El objeto son dos orquestadores de contenedores comparados en pasarelas IoT («two container orchestration tools (i.e., Docker Swarm and Kubernetes) are tested and compared on a baseline IoT gateways testbed»); los servicios desplegados son contenedores independientes de analítica y de detección de intrusiones, y la arquitectura de microservicios solo aparece en la última frase. Mismo trato que `BS041` (contenedores en ARM) y `BS258` (contenedores frente a máquinas virtuales), que los dos cribados excluyen por no-CI3.
- **¿Se consultó el texto completo?:** No (el resumen basta).

### BN126 · `txt:liue3energyefficientmicroservicesonsmartnicacceleratedserver`

- **Primer cribado:** frontera · CI/CE2 · operacional
  - Evidencia: E3: Energy-efficient microservices on SmartNIC-accelerated servers
  - Nota: Referencia sin DOI y sin año; ejecución de microservicios en SmartNIC; verificar año (CI5) y CE2.
- **Segundo cribado:** excluir · CI5 · 
  - Evidencia: «Liu E3: Energy-efficient microservices on SmartNIC-accelerated servers Proc. USENIX Annu. Tech. Conf. (USENIX ATC)»
  - Nota: Mismo estudio que BN127 (CE7), de 2019 según BN127; además podría ser CE2 (SmartNIC).
- **Resolución de los autores:** no pasa
- **Criterio aplicado en la resolución:** no-CI5
- **Motivo:** Referencia sin DOI, sin año y sin resumen. La otra cadena de la misma obra entre los candidatos (`BN127`) la fecha en 2019 («E3: energy-efficient microservices on smartnic-accelerated servers. In: USENIX, pp. 363–378 (2019)»), antes de la ventana 2020–2027; los dos cribados excluyen `BN127` (CE7 y CI5). Sin un año propio que la sitúe en la ventana, no puede pasar; además es el mismo informe que `BN127` (CE7). CE2 no llega a valorarse.
- **¿Se consultó el texto completo?:** No.

## Resolución de las discrepancias

Decisión de los autores del 2026-11-18. «Pasa» lleva entre paréntesis la decisión con que entra a la búsqueda del texto completo (incluir o frontera), que es la que cuenta en la caja PRISMA.

| id | clave | resolución | criterio | motivo |
|---|---|---|---|---|
| BN078 | `10.1109/ccgridw69005.2026.00036` | no pasa | CE7 | Apéndice de artefacto de Spanergy: mismo estudio que `G8UK2MG7`, ya incluido; se conserva el informe completo. |
| BN079 | `10.1109/comsnets56262.2023.10041344` | no pasa | CE4 | Reparte cargas de ML entre niveles del continuo («allocation of resources within the continuum», «cloud-to-things»); E4.3-bis, punto 2. |
| BN087 | `10.1109/percomworkshops59983.2024.10502788` | pasa (incluir) | CI1–CI5 · operacional | Scheduling con la energía como criterio entre nodos edge pares de un mismo nivel; regla de la calibración y E4.3-bis, punto 1. Sin versión abierta: no recuperado. |
| BN102 | `10.3390/s21041378` | no pasa | no-CI3 | El objeto son dos orquestadores de contenedores en pasarelas IoT; los microservicios solo aparecen en la última frase (como `BS041` y `BS258`). |
| BN126 | `txt:liue3energyefficientmicroservicesonsmartnicacceleratedserver` | no pasa | no-CI5 | La misma obra (`BN127`) es de 2019, fuera de la ventana; además, duplicado de `BN127`. |

## Muestra de acuerdos revisada

Para los candidatos no se había generado una muestra de acuerdos. Los autores decidieron revisarla, con el mismo diseño que la del corpus (`../segundoCribado/muestraAcuerdos.md`): muestra aleatoria simple del 10 % de los acuerdos en la variable principal (pasa o no pasa), redondeado hacia arriba, con semilla fija. Los 136 acuerdos se ordenan por id y se extraen con `random.Random(20261118).sample`: 14 registros. Revisada el 2026-11-18 con el resumen delante: 14 confirmados y 0 en que discrepan. Donde los dos cribados usan códigos distintos para excluir, se anota cuál corresponde; ninguno cambia la decisión.

| id | clave | decisión común | criterio primero | criterio segundo | resolución | criterio | motivo |
|---|---|---|---|---|---|---|---|
| BN001 | `10.1007/978-3-030-59155-7_16` | no pasa | CE6 | CI4 | confirmado | CE6 | Métricas de mantenibilidad de APIs REST; «green» es un color de umbral, no un atributo verde. El «CI4» del segundo cribado lleva a lo mismo. |
| BN005 | `10.1007/978-3-030-96308-8_15` | no pasa | CE6 | CE6 | confirmado | CE6 | Sin resumen; el título no nombra energía, carbono ni un atributo verde. |
| BN012 | `10.1007/978-3-031-70797-1_16` | no pasa | no-CI3 | no-CI3 | confirmado | no-CI3 | Sin resumen; el título trata la sostenibilidad de una arquitectura sin nombrar microservicios. |
| BN020 | `10.1007/978-3-032-20631-2_3` | no pasa | no-CI3 | no-CI3 | confirmado | no-CI3 | Sin resumen; el título no nombra microservicios. |
| BN043 | `10.1007/s10723-024-09788-w` | pasa | CI | CI1–CI5 | confirmado | pasa · operacional | Sin resumen; el título es scheduling energético de microservicios en Kubernetes. |
| BN053 | `10.1016/j.comnet.2023.109603` | no pasa | no-CI3 | no-CI3 | confirmado | no-CI3 | Sin resumen; scheduling de tareas en fog para IoT, sin microservicios en el título. |
| BN056 | `10.1016/j.energy.2022.125495` | no pasa | no-CI3 | CE2 | confirmado | no-CI3 | Sin resumen; centros de datos con enfriamiento libre y renovables. El CE2 del segundo cribado también se sostiene; no cambia la decisión. |
| BN058 | `10.1016/j.future.2022.07.024` | no pasa | no-CI3 | no-CI3 | confirmado | no-CI3 | Sin resumen; descarga de tareas en una red 5G IoT, sin microservicios en el título. |
| BN059 | `10.1016/j.future.2024.03.010` | no pasa | CE6 | CE4 | confirmado | CE6 | Sin resumen; selección de instancias y balanceo de carga en fog, sin energía en el título. El CE4 del segundo cribado también se sostiene. |
| BN083 | `10.1109/jiot.2021.3103053` | no pasa | CE4 | CE4 | confirmado | CE4 | Marco distribuido de contenedores en el edge y el fog con placas de bajo coste; reparto en el continuo. |
| BN091 | `10.1145/3412841.3441888` | pasa | CI/no-CI4 | CE4 | confirmado | pasa (frontera) · operacional | Despliegue de microservicios en redes p2p con el ahorro de energía como propósito declarado del título; resumen truncado en la fuente: la frontera es honesta. |
| BN101 | `10.3390/s20061714` | no pasa | CE4 | CE4 | confirmado | CE4 | Discusión de schedulers de contenedores en el continuo cloud-fog-IoT. |
| BN113 | `s2:787c9dac32e18c69bd408068e908f90636e9c9e7` | no pasa | no-CI3 | CE2 | confirmado | no-CI3 | Sin resumen; modelos de depreciación del carbono de centros de datos. El CE2 del segundo cribado también se sostiene. |
| BN132 | `txt:newmanbuildingmicroservicesdesigningfinegrainedsystems2021` | no pasa | CE1 | CI1 | confirmado | CE1 | Libro completo (Newman, *Building Microservices*), no un estudio. El «CI1» del segundo cribado lleva a lo mismo. |
