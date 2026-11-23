# Fila de extracción · `LDK3MY44`

**Estado:** admitida por la dirección. El DOI está en el PDF. El abstract promete menos energía y menos CO₂; la evaluación impresa es tiempo de respuesta en milisegundos (623,83 y 457,45). No es una regla.

**Paper:** *Containerized Microservices Orchestration and Provisioning in Cloud Computing: A Conceptual Framework and Future Perspectives* (Abdul Saboor, Mohd Fadzil Hassan, Rehan Akbar, Syed Nasir Mehmood Shah, Farrukh Hassan, Saeed Ahmed Magsi, Muhammad Aadil Siddiqui). *Appl. Sci.* 2022, 12, 5793. Received 31 March 2022 / Accepted 19 April 2022 / Published 7 June 2022. Open Access CC BY 4.0. Tipo: `Article` (PDF p. 1).  
**PDF:** `/home/chris/Zotero/storage/B4IC3JSQ/LDK3MY44.pdf` (21 páginas; `pdfinfo`: A4, Title y Author coinciden; Creator `LaTeX with hyperref`; Producer `pdfTeX-1.40.21`). Cabecera `Appl. Sci. 2022, 12, 5793`. Folio impreso «n of 21» = PDF p. n. Las citas usan la página PDF. Capa de texto leída con `pdftotext -f N -l N -layout`. En varias páginas queda la marca `Appl. Sci. 2022, 12, x FOR PEER REVIEW` (p. ej. PDF p. 2, 4, 8, 10–12, 14–15): artefacto de maquetación, no añade páginas. Fig. 1–11: diagramas; interiores no tabulados como cifra. Fig. 12–13: series de tiempo de respuesta; solo se usan los números de la prosa. XMP: `pdfinfo -meta` no devolvió DOI. No se usó la web. No se infiere lo que el paper no escribe.

Fuente de la fila: `documentacion/slr/protocoloExtraccion.md`. Lista maestra: Plataforma. No se reabre el cribado.

| Campo | Registro |
|---|---|
| Clave y DOI | `LDK3MY44` · 10.3390/app12125793 (PDF p. 1: `Appl. Sci. 2022, 12, 5793. https://doi.org/10.3390/app12125793`). Venue: *Applied Sciences*. Financiación: FRGS/1/2020/SS02/UTP/03/1, Malaysia Ministry of Higher Education, cost centre `015MA0-057`, y CGS-UTP (PDF p. 18). |
| Atributo verde | El paper nombra *efficient energy usage*, *carbon footprint reduction*, *energy consumption*, *eco-friendly data centers*, *green energy use*, *power consumption*, *PUE* y *carbon dioxide emissions*. Keywords: «cloud computing; virtual machine; containers; microservices; multicloud» (PDF p. 1): **no** incluyen energía ni sostenibilidad. No define un atributo de calidad verde ni lo mapea a una taxonomía de calidad (*greenability* u otra). Puede anclarse a consumo energético / huella de carbono como **meta de orquestación en el centro de datos**, no como QA de código. Sin correspondencia. SCI, agua: no reportados. Citas: «cloud service providers must optimize resource management, efficient energy usage, and carbon footprint reduction» (PDF p. 1); «reducing response time, energy consumption, and execution costs» (PDF p. 1); «eco-friendly dynamic resource discovery and resource allocation models» (PDF p. 11). |
| Métrica, unidad, fuente | Señal verde **propia de este experimento**: **no reportada**. El §4 solo publica tiempo de respuesta en milisegundos (PDF p. 16–17). Unidad de energía o potencia (J, Wh, kWh, W, kg CO₂): **no reportada**. Herramienta (RAPL, Scaphandre, Kepler, Powerstat, CodeCarbon, enchufe, PDU): **no reportada**. El §3.5 lista fórmulas «from the literature» (PDF p. 15): `EC = ECp + ECt + ECm + ECe` (CPU, switching, storage, «other units’ energy consumption, including current conversion losses») y `P(u) = k · Pmax + (1 − k) · Pmax · u` (PDF p. 15–16). Las llama *metrics* / «can be defined as», no *measurement* ni *estimation* de un dato propio. PUE, *server utilization rate*, *server refresh rate*, *virtualization ratio* y *carbon footprint* quedan como «key evaluation parameters will include» (PDF p. 17–18): futuro, no medido aquí. El abstract afirma «lower energy consumption, and relatively reduced carbon dioxide emissions» (PDF p. 1); el cuerpo atribuye CO₂ y *green energy* al paper previo [58] (PDF p. 17). |
| Clase | Plataforma. Marco conceptual de cuatro servicios-agente más una simulación parcial y a medida de un módulo. No hay catálogo de reglas de refactorización. El §2 es revisión de literatura, no el aporte. Lista maestra: Plataforma. No se reabre el cribado. |
| Condición de activación | Vaga como disparo operacional; ausente como regla de refactorización (no hay smell, métrica estática ni umbral «si X entonces cambiar el código»). Agrupación: «(1) based upon connections/dependencies among microservices, (2) the usage history of the microservices invoked by the actors» (PDF p. 12). Migración: cumplir SLA, consolidar hosts, u «a specific host performs better» (PDF p. 13). Mutación: «When an event is generated (due to factors such as overloaded resources)» (PDF p. 14); microservicios «turned off or on, replicated due to workload, aggregated, or distributed according to geographical carbon footprints» (PDF p. 14). Ninguna cifra de corte. |
| Táctica y trade-off | Cambio que el paper propone: marco de cuatro agentes — *intelligent partitioning*, *dynamic allocation*, *resource optimization*, *mutation actions* (PDF p. 1, 10, 18) — para clasificar, colocar, migrar y «mutar» microservicios en contenedores/multicloud. El agrupado por patrones / DDD (PDF p. 16) se usa para **asignar contenedores a centros de datos**, no para partir o fusionar código. Eso no se copia como regla de merge/split ni de mallado. Costo que **el paper reconoce** para su enfoque: «in some cases, the dynamic approach tends to produce worse results when compared to the static approach [31,54]. This is due to frequent container shifts […] extra network overhead» (PDF p. 13). Trade-off de literatura, no propio: Khan et al. [20], «VM migration is more performance-efficient, while container migration is energy-efficient»; muchas migraciones de contenedor «high energy utilization and a decline in performance» (PDF p. 5). Una táctica operacional de colocación/migración no se convierte en regla de refactorización. Un milisegundo o un porcentaje del paper no es un resultado de esta tesis. |
| Evidencia | Simulación a medida **solo** del módulo de partición inteligente: 150 microservicios, 3 centros de datos, 3 regiones, 750 min / 12,5 h; baseline aleatorio vs agrupado por patrón/DDD; tiempos de respuesta en ms (PDF p. 16–17). El resto del marco no se evalúa aquí. Citas y páginas abajo. Páginas PDF 1–21 verificadas. Interiores de Fig. 1–13: no verificables como cifra más allá de los números de la prosa. |
| Limitación declarada | No hay sección *Threats to Validity*. El paper declara evaluación parcial, simulación a medida, un solo módulo, y trabajo futuro. Ver bloque. |
| Sirve a | Taxonomía (cuatro agentes; energía/carbono como meta de orquestación, no QA anclada). Capa operacional (placement, consolidación de hosts, mutación, broker multicloud): se registra, no se copia como regla de diseño. Límite de medición: el paper **no mide** energía; copia fórmulas de literatura sin instrumento. No alimenta regla de refactorización. |

## Evidencia (citas breves, páginas del PDF)

1. Objeto. «This study presents a conceptual framework to manage the high amount of microservice execution while reducing response time, energy consumption, and execution costs.» Cuatro agentes: intelligent partitioning, dynamic allocation, resource optimization, mutation actions. «The suggested framework was partially evaluated using a custom-built simulation environment» (PDF p. 1).

2. Identificadores. Título y autores Saboor (corresponding, `abdul_19001745@utp.edu.my`), Hassan M.F., Akbar, Shah, Hassan F., Magsi, Siddiqui; HPC3 / CeRDaS / +COMP UTP y KICSIT-IST (PDF p. 1). DOI `10.3390/app12125793` (PDF p. 1). Received 31 March 2022 / Accepted 19 April 2022 / Published 7 June 2022 (PDF p. 1). CC BY 4.0 (PDF p. 1). Academic Editor: Eui-Nam Huh (PDF p. 1).

3. Keywords y hueco verde en el vocabulario de indización. «Keywords: cloud computing; virtual machine; containers; microservices; multicloud» (PDF p. 1). Energía, carbono, *green* o sostenibilidad: no están en keywords.

4. Meta verde en introducción. «the cloud computing environment also needs to make efficient use of energy to minimize the operational cost and introduce eco-friendly data centers.» «reducing energy consumption and lowering the carbon footprint produced by the hardware used in the cloud platform» (PDF p. 2–3).

5. Aporte declarado (PDF p. 10). (1) intelligent partitioning: clasificación por uso y dependencia; (2) dynamic allocation: pre-ejecución y runtime; (3) resource optimization: desplazar workloads; (4) mutation actions: «procedures that will mutate the microservices based on cloud data center workloads.» Futuro de la literatura que cita: «increase the performance and lower the energy consumption of the cloud-based applications» (PDF p. 10).

6. Método. «literature review, feature selection, data collection, agent definition, and evaluation» (PDF p. 10–11, Fig. 6). «The eco-friendly dynamic resource discovery and resource allocation models were identified» (PDF p. 11). Crítica a técnicas previas: apagan nodos según carga; el *scheduler* en el master es «single point of failure»; «only consider the CPU allocation»; no consideran latencia on/off (PDF p. 11).

7. Intelligent partitioning. Agrupa por dependencias o historial de invocación; documentos de desarrollador o logs; acerca servicios a la fuente de datos «to reduce latency and network utilization» (PDF p. 12, Fig. 9).

8. Dynamic allocation. *Service registry* de IP/puerto; «it can use the Git logs for changing the allocations according to software updates.» Costo: enfoques dinámicos «frequent container shifts […] extra network overhead» frente a estático [31,54] (PDF p. 13).

9. Resource optimization. Migración de contenedores (Fig. 10). Motivos: SLA; «Consolidating the number of hosts; thus, a smaller number of hosts will result in lower consumption of energy»; un host rinde mejor (PDF p. 13). No hay cifra de energía de esta migración en este paper.

10. Mutation actions. Define mutación como cambio de ADN y luego «transferring procedures from one microservice contender towards another [56]». En el modelo: apagar/encender, replicar, agregar o «distributed according to geographical carbon footprints, thus giving an impression of mutation» (PDF p. 14, Fig. 11). Disparo: evento por «overloaded resources» hacia un *event handler* que «will mutate (in this case, shut down the microservices […] shown in black color in Figure 11)» (PDF p. 14). Broker: negociación «SLA, cost, energy, and other details» en multicloud/híbrido/federado (PDF p. 14–15).

11. Cold vs warm. Nombra tres situaciones (provider cold, container cold, warm) y dice que «The response time implication is evaluated» (PDF p. 15). El §4 no publica esos tres valores.

12. Fórmulas de evaluación (literatura, no instrumento). «Details of some of the notations from the literature are listed below» (PDF p. 15). Energía: `EC = ECp + ECt + ECm + ECe`. Potencia: `P(u) = k · Pmax + (1 − k) · Pmax · u`, con `u` = CPU utilization (PDF p. 15–16). Unidad e instrumento: no reportados.

13. Qué sí mide este paper. «To narrow the test, the evaluation of an intelligent partitioning module that uses the dependency agent has been made.» Simulación: «microservices calls spread across 750 min, utilizing 150 microservices distributed across three data centers in three distinct geographical regions» (PDF p. 16). Arbitrary: media 623,83 ms; mín. 237,28 ms; máx. 1228,16 ms (PDF p. 16–17, Fig. 12). Patrón/DDD: media 457,45 ms; mín. 197,55 ms; máx. **1228,71 ms** en PDF p. 16 y **1228,71 s** en PDF p. 17. Se registran; no se reconcilian. Fig. 12–13: «Response time over a period of 12.5 h» (PDF p. 17).

14. Energía y CO₂ no salen de este §4. «The resource optimization part […] was tested and evaluated in a separate study […] The details of which are out of scope for this study» (PDF p. 17). «The simulation findings showed that the predistribution of microservices depending on their levels of engagement activities greatly decreases carbon dioxide emissions while increasing green energy use [58]» (PDF p. 17). [58] = Saboor et al., *Enabling Rank-Based Distribution of Microservices among Containers for Green Cloud Computing Environment*, 2022 (PDF p. 21). Un resultado de [58] no es un resultado de esta tesis ni de esta ficha.

15. Evaluación futura (no hecha). ContainerCloudSim [59] / CloudSim; DeathStarBench [60] (social network, hotel reservation, media service); escenarios hybrid/multicloud/federated; parámetros «power usage efficiency (PUE), server utilization rate, server refresh rate, virtualization ratio, and carbon footprint» (PDF p. 17–18). Conclusión: solo afirma reducción de *response time* del módulo DDD frente a distribución arbitraria (PDF p. 18).

16. Inconsistencias (se registran, no se reconcilian). Máximo DDD 1228,71 ms (PDF p. 16) vs 1228,71 s (PDF p. 17). Abstract: menos energía y menos CO₂ (PDF p. 1) vs §4 sin esas señales. «portioning» / «partitioning» en el mismo §4–§5 (PDF p. 16–18). Marca `x FOR PEER REVIEW` mezclada con el VoR.

Páginas PDF 1–21 verificadas. Interiores de Fig. 1–13: no verificables como cifra salvo los ms/s de la prosa. XMP DOI: no verificable con `pdfinfo -meta`.

## Limitación declarada (el paper)

- No hay *Threats to Validity*.
- Evaluación parcial y preliminar: «partially evaluated using a custom-built simulation environment» (PDF p. 1); «preliminary results of the limited framework evaluation» (PDF p. 16).
- Un solo módulo: intelligent partitioning; resource optimization «out of scope for this study» (PDF p. 16–17).
- Seguridad de contenedores: «Containers have less isolation and security than virtual machines (VMs) due to kernel sharing, which is an open issue but not addressed in the article due to the study’s focus and limitation» (PDF p. 10).
- Trabajo futuro obligatorio según el propio texto: «It however, requirs performing intensive modeling and simulation […] ContainerCloudSim» y DeathStarBench en entorno real (PDF p. 17); CloudSim + ContainerCloudSim + clúster real «to lower the temporal complexity» (PDF p. 18).
- Datos: «Data Availability Statement: Not applicable.» (PDF p. 18).
- IRB / consentimiento: Not applicable (PDF p. 18).

## Campos o subcampos no reportados

- Correspondencia del atributo con *greenability* u otra taxonomía de calidad verde.
- Medición propia de energía, potencia, PUE, carbono, SCI o agua (unidad, instrumento, banco).
- RAPL, Scaphandre, Kepler, Powerstat, CodeCarbon, medidor de enchufe, PDU.
- Energía por servicio, contenedor, petición o traza.
- Umbral numérico, smell o métrica estática que dispare una refactorización.
- Táctica de diseño de microservicios con nombre de catálogo (BFF, split/merge, REST→gRPC, etc.) como tratamiento medido de los autores. Los *decomposition / observability / database / integration / cross-cutting* y DDD se usan para **colocar** servicios, no para cambiar el código (PDF p. 16).
- Evaluación de dynamic allocation, resource optimization o mutation actions **en este PDF**.
- Cifras de cold vs warm (PDF p. 15 nombra el diseño; §4 no las da).
- Dataset o replicación pública (Data Availability: Not applicable).
- Sección de amenazas a la validez.
- Unidad de las Ecs. (5) y (7).
- DOI en XMP.
- Interiores numéricos de Fig. 1–13 (salvo 623,83 / 237,28 / 1228,16 / 457,45 / 197,55 / 1228,71 en la prosa).
- Conciliación impresa de 1228,71 ms vs 1228,71 s, y del abstract (energía, CO₂) frente al §4 (solo ms).

Una táctica operacional de partición, migración o «mutación» por carga o huella geográfica no se convierte en regla de refactorización. Un porcentaje, un milisegundo o el CO₂ de [58] no es un resultado de esta tesis.
