# Fila de extracción · `6IH2RRGU`

**Estado:** admitida. Contrastados 430318 J frente a 443238 J y «runtime measurement is needed». Sumar perfiles aislados no predice la ejecución conjunta. No es una regla. La copia es HAL.

**Paper:** Batista, Chabridon y Conan. *Energy-efficient Microservice-based Software Architectures in Cloud Environments.* ICSA-C 2025.  
**PDF local:** `/home/chris/Zotero/storage/EUWUEMQN/6IH2RRGU.pdf` (7 páginas). PDF p. 1 = portada HAL. El cuerpo (PDF p. 2–7) imprime folios 2–6 en PDF p. 3–7; PDF p. 2 no trae folio en la capa de texto. Las citas usan la página del PDF. La portada HAL cita `pp.149-154`; esos folios del proceedings no se pueden verificar en el cuerpo. Table I está en la capa de texto.

Fuente de la fila: `documentacion/slr/protocoloExtraccion.md`.

| Campo | Registro |
|---|---|
| Clave y DOI | `6IH2RRGU`. DOI 10.1109/ICSA-C65153.2025.00028, impreso en la portada HAL (PDF p. 1) como `⟨10.1109/ICSA-C65153.2025.00028⟩`. También `⟨hal-05253178⟩` (PDF p. 1). El cuerpo del artículo no vuelve a imprimir el DOI. |
| Atributo verde | El paper nombra *energy efficiency* (título, index terms; PDF p. 2) y trata *energy consumption* como «first-class citizen» (PDF p. 2). También «sustainability goals» (PDF p. 2). Puede anclarse a eficiencia energética / consumo energético. No define un atributo de calidad verde ni lo mapea a una taxonomía. Greenability, SCI, carbono, agua: no reportado. Citas: «treat energy consumption as a first-class citizen» (PDF p. 2); «balance performance, scalability, and energy efficiency» (PDF p. 2); Index Terms: «Energy Efficiency» (PDF p. 2). |
| Métrica, unidad, fuente | Señal del experimento 1: consumo de energía del microservicio WebUI, en joules (J). El paper llama *estimation* al sumar perfiles de usuario aislados y *measured* / *measurement* a la lectura en runtime y al residual. Herramienta del experimento: Scaphandre v.1.0.0, a nivel de proceso; carga con Locust v.2.29.1 (100 usuarios, 10 hilos); TeaStore v.1.4.2 en Docker v.27.3.1; un nodo Taurus / Grid’5000 Lyon (PDF p. 6). Unidad de la potencia que reporta Scaphandre (W, µW u otra): no reportada. RAPL, NVML y watímetros aparecen en el related work como métodos de la literatura (PDF p. 3), no como herramienta del experimento. Fórmula que el paper escribe: `EActive = ETotal − EResidual` (PDF p. 6). Carbono, SCI, agua, energía por petición medida: no reportado. Citas: «energy consumption estimations in Joules (J)» (PDF p. 5); «The power consumption for each business process is measured» (PDF p. 5); «Scaphandre reports power consumption at the process level» (PDF p. 6); «runtime measurement is needed» (PDF p. 6). |
| Clase | Mixta. Propuesta operacional (MAPE-K: Monitor, Analysis, Knowledge; reconfiguración; DSU; tracing) con un experimento de medición (Escenario 1). No entrega una plataforma. La Sección II es related work de esta propuesta, no una revisión sistemática. La refactorización arquitectónica del intro cita a [10], no es el aporte evaluado. Solo el Escenario 1 «is implemented and executed» (PDF p. 5). |
| Condición de activación | Explícita en el caso ilustrativo 2: actualizar solo si la configuración destino consume igual o menos energía que la actual (PDF p. 4). El paper declara esa regla limitada (cardinalidad y costo de precomputar). El caso 3 vigila c2 para permanecer, revertir o pasar a c3, sin umbral numérico (PDF p. 5). Ausente para smell, métrica estática de código o carga como disparo de táctica. Los parámetros Locust (`i`, `u = 100`) son del experimento, no una condición de activación. |
| Táctica y trade-off | Cambio propuesto: integrar mediciones de energía en Monitor, Analysis y Knowledge de MAPE-K para planear reconfiguraciones (RO1); tracing distribuido con energía por petición extremo a extremo (RO2); monitorizar durante *Dynamic Software Updating* (RO3). El Escenario 1 no aplica una táctica de diseño: compara estimaciones aisladas frente a ejecución simultánea. Costo que el paper reconoce: precomputar configuraciones «may not be negligible»; el conjunto de reglas «may be intractable» (PDF p. 4); la reconfiguración «can last tens of seconds or minutes» (PDF p. 5). Trade-off medido de latencia o mantenibilidad de una táctica propia: no reportado. Una táctica operacional no se convierte en regla de refactorización. Un joule o un porcentaje del paper no es un resultado de esta tesis. |
| Evidencia | Escenario 1, TeaStore, 30 repeticiones, calentamiento 30 s, Table I (PDF p. 6). Citas y páginas abajo. Solo WebUI en la tabla. RO2 y RO3 no están evaluados. |
| Limitación declarada | No hay sección de amenazas. El paper declara los límites de estimar y de precomputar, y que solo el Escenario 1 está ejecutado. Ver bloque. |
| Sirve a | Límite de medición (la suma de perfiles aislados no predice la ejecución simultánea; Scaphandre a nivel de proceso; J; residual frente a activo). Taxonomía (granularidad: configuración, microservicio, petición; *energy efficiency* como preocupación). Capa operacional (MAPE-K, DSU, tracing). No a regla de refactorización. |

## Evidencia (citas breves, páginas del PDF)

1. Objeto. «This research aims to integrate energy metrics into the lifecycle of microservice-based applications to enable energy-aware decision-making. Using the MAPE-K framework, we enhance Monitoring, Analysis, and Knowledge components with energy metrics.» (PDF p. 2). «treat energy consumption as a first-class citizen» (PDF p. 2).

2. Aportes previstos. «Contributions include runtime monitoring tooling, energy-aware distributed tracing, and reconfiguration strategies, with initial results validated using the TeaStore benchmark application deployed on Grid'5000 testbed.» (PDF p. 2). Contextos: «(i) reconfiguration planning of microservices applications, (ii) end-user requests in microservices applications and (iii) impact of dynamic updating on energy management.» (PDF p. 2).

3. MAPE-K acotado. «we do not plan to build a full MAPE-K middleware, but we focus on enhancing the Monitoring and Analysis plus the Knowledge database capabilities to include energy consumption measurements in order to drive informed reconfiguration decisions.» (PDF p. 4).

4. Condición ilustrativa y su límite. «one would like that a configuration can only be updated if the target configuration is known to consume equal or less energy than the current one» (PDF p. 4). «This approach is limited by the cardinality of the configuration alternatives […] and the set of declared rules may be intractable. Furthermore, the cost of such pre-computations may not be negligible» (PDF p. 4).

5. Preguntas y objetivos. RQ1: «How to take into account energy efficiency of individual microservices when analysing microservice-based architectures?» RO1: «Provide runtime energy consumption data of individual microservices for planning a future reconfiguration.» (PDF p. 4). RQ2: «How to estimate energy consumption of individual end-to-end requests?» RO2: «Provide runtime energy consumption data of individual end-to-end requests» (PDF p. 5). RQ3: «How to monitor and analyse energy efficiency in a dynamic cloud environment with frequent application reconfigurations that involve dynamic updating of microservices?» RO3: «Monitor and analyse runtime energy consumption data during dynamic updating of microservice applications.» (PDF p. 5).

6. Alcance ejecutado. «As of now, only the Experimental Scenario 1 that is presented in Section IV is implemented and executed. The others will be performed as the research progresses.» (PDF p. 5).

7. Diseño del Escenario 1. «evaluate the accuracy of energy consumption estimation by comparing energy consumption estimations in Joules (J) during isolated and simultaneous executions of user profiles.» (PDF p. 5). UP1: «browsing without login»; UP2: «completing a purchase» (PDF p. 5). «The power consumption for each business process is measured, and the total consumption is calculated by summing the energy used by both processes (UP1 + UP2).» (PDF p. 5). Locust: `i` de 1 a 1000, `u = 100`, 10 hilos (PDF p. 6). «executed 30 times with a warm-up phase of 30 seconds» (PDF p. 6).

8. Banco e instrumento. «Taurus cluster from the Lyon site of the Grid'5000 testbed, on one node composed of two CPUs Intel Xeon E5-2630 (2.30 GHz) having 24 CPU threads equipped with 32 GiB of memory.» (PDF p. 6). «TeaStore application v.1.4.2 deployed in Docker v.27.3.1, Scaphandre v.1.0.0, and Locust v.2.29.1.» (PDF p. 6). «Scaphandre reports power consumption at the process level» y permite «energy consumption for each of the six microservices of the Teastore application […] as well as for the entire application by summing them.» (PDF p. 6). Table I reporta «WebUI Energy Consumption (J)» (PDF p. 6).

9. Table I (WebUI, J; PDF p. 6). ISOLATED (UP1 + UP2): `i=1` 3037; `i=10` 40594; `i=100` 430318; `i=1000` 4070097. SIMULTANEOUS (UP1 and UP2): `i=1` 3026; `i=10` 43189; `i=100` 443238; `i=1000` 4223264. «the energy consumption for the sum of the two isolated user profiles tends to be lower than the simultaneous execution, especially as i grows.» (PDF p. 6). «there is a lack of prediction accuracy in data when estimating energy consumption in microservice applications and runtime measurement is needed.» (PDF p. 6).

10. Residual y activo. «we also measure the residual energy consumption» (PDF p. 6). `EActive = ETotal − EResidual`. «For the Simultaneous UP1 and UP2 with i = 100 […] EActive = 443238 J − 421.9 J = 442816.1 J.» (PDF p. 6).

11. Cierre. «approaches relying on estimated data or pre-computed energy costs might fall short in capturing the runtime energy behaviour of these systems.» (PDF p. 7). Primera contribución: «Monitoring and Analysis components plus the Knowledge database from the MAPE-K control loop resulting in a semi-automatic process.» (PDF p. 7). Segunda: tracing con energía por petición. Tercera: monitorizar durante reconfiguraciones «that may last tens of seconds or minutes» (PDF p. 7).

12. Refactorización citada, no evaluada. «Proper architectural refactoring can mitigate such inefficiencies [10]. Refactoring can minimise excessive service invocations or data transfer to avoid negative effects in energy consumption.» (PDF p. 2).

## Limitación declarada (el paper)

- Estimación desde perfiles aislados: el Escenario 1 «shows the limitation of estimations due to the difficulty in predicting power consumption in the investigated scenarios» (PDF p. 6).
- Costes precomputados: cardinalidad «may be intractable»; el costo de precomputar «may not be negligible» (PDF p. 4). «Recognizing the limitations of estimated and pre-computed energy costs of application configurations, runtime measurements are needed» (PDF p. 4).
- Alcance: solo el Escenario 1 está implementado (PDF p. 5). DSU «to be considered later in our work» (PDF p. 5). «experimentation should be continued to assess preliminary results» (PDF p. 6).
- Duración de la reconfiguración: «tens of seconds or minutes» (PDF p. 5).
- Amenazas a la validez, verificación de Scaphandre con otra herramienta, sujeto único o tamaño del sistema: no reportado.

## Campos o subcampos no reportados

- Greenability, SCI, intensidad de carbono, emisiones y uso de agua.
- Unidad de la potencia que reporta Scaphandre (W, µW u otra).
- RAPL, NVML o watímetro como instrumento del experimento (solo aparecen en related work, PDF p. 3).
- Energía por petición extremo a extremo medida (RO2 no ejecutado).
- Energía de los seis microservicios en Table I (solo WebUI).
- Condición de activación por smell, umbral de código o métrica estática.
- Táctica de refactorización con nombre propio evaluada por los autores.
- Trade-off medido de latencia, throughput o mantenibilidad de una táctica propia.
- Sección de amenazas a la validez.
- DOI y folios IEEE 149–154 en el cuerpo del PDF (solo la portada HAL los cita).
- Folio impreso de la PDF p. 2.

Un joule o un porcentaje de Table I no es un resultado de esta tesis. MAPE-K, DSU y el tracing no se copian como regla de refactorización.
