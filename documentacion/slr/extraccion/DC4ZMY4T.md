# Fila de extracción · `DC4ZMY4T`

**Estado:** admitida. Contrastados el 8 % y el 15 %. La unidad publicada es watts, no joules. El enchufe «estimate» cada 10 s y el paper lo llama measurement. No es una regla. El 8 % no es un resultado de la tesis.

**Paper:** Pontes y Curry, 2021. *Cloud-Edge Microservice Architecture for DNN-based Distributed Multimedia Event Processing.* El PDF firma solo «Felipe Arruda Pontes and Edward Curry» (PDF p. 1).  
**PDF local:** `/home/chris/Zotero/storage/M4QHCP82/DC4ZMY4T.pdf` (8 páginas, `pdfinfo`: letter, pdfTeX). Las páginas citadas son las del PDF; coinciden con el pie 2–8. La p. 1 del PDF no lleva folio impreso. Las páginas del proceedings Springer no se pueden verificar en esta copia.

Fuente de la fila: `documentacion/slr/protocoloExtraccion.md`.

| Campo | Registro |
|---|---|
| Clave y DOI | `DC4ZMY4T`. DOI 10.1007/978-3-030-71906-7_6 (lista maestra / Zotero). El PDF no imprime ese DOI ni sello de editorial. |
| Atributo verde | El paper nombra *energy consumption* como métrica de estudio, no como atributo de calidad de una taxonomía. Motiva con *ecological significance* y con el *carbon footprint* de modelos DNN (cita a Strubell; no lo mide). No nombra *energy efficiency*, *environmental sustainability* ni *greenability*. Ancla a consumo energético. Carbono y agua: no medidos. Citas: «We selected energy and speed as our study metrics» (PDF p. 4); «14% of the worldwide energy consumption is for data-centres alone» (PDF p. 4); «the carbon footprint of DNN models can produce as much C02 as five cars would produce in a lifetime» (PDF p. 4). |
| Métrica, unidad, fuente | Señal que el paper llama *energy consumption*: promedio de lecturas del intervalo del experimento, unidad impresa **Watts** (no julios). Herramienta: «two smart power plugs monitors that can estimate the energy usage every 10 seconds» hacia un «smart home gateway», «follow on the work of Walker et al.» (PDF p. 6). El paper titula el método «energy consumption measurement» y a la vez dice que los enchufes «can estimate» (PDF p. 6). Granularidad: dispositivo completo (Jetson y servidor dedicado), no por microservicio ni contenedor. Velocidad: throughput en FPS; baseline del modelo suelto; en el framework, «gathered from the event tracing service» (PDF p. 5–6). Prometheus y Jaeger vigilan QoS y trazas, no la energía (PDF p. 4). |
| Clase | Mixta. Propone una MSA (DDD, cinco subdominios, 19 microservicios; Table 1 y Fig. 2, PDF p. 3–4) y evalúa energía y velocidad. No es revisión ni plataforma nueva. El *Adaptation Engine* está en Table 1 (PDF p. 4); el scheduler autoadaptativo queda como trabajo futuro (PDF p. 8), no se evalúa. |
| Condición de activación | Vaga. Escenario: IoMT/Edge con recursos limitados y Cloud-Edge heterogéneo; obras «in isolated regions without access to infrastructure» (PDF p. 1–2). Redis frente a Kafka se justifica por uso *idle* de las imágenes Docker, no con umbral de carga (PDF p. 4). Umbral numérico, smell o condición de código: no reportado. |
| Táctica y trade-off | Cambio: MSA «Edge-Friendly» y «Cloud-Independent» para MEP con DNN; Docker; Redis en lugar de Kafka; JSON; Python/Tensorflow; un microservicio de *Object Detection* en el Edge unido a un nodo Cloud sin *content extraction*; *lazy load* de imágenes por ID desde Redis en Cloud (PDF p. 3–7). Costo que el paper reconoce: «losing 15% of the throughput» en el Edge; en Cloud, aumento de energía «negligible»; la baja de energía en Edge «probably caused by the network communications while retrieving the image from the Cloud», que deja CPU/GPU idle (PDF p. 7). Redis vs Kafka (imágenes Docker en reposo): «100 times less memory, 10 times less disk space and 5 times less CPU» (PDF p. 4). Un porcentaje del paper no es resultado de esta tesis. Ni Redis-vs-Kafka ni el envoltorio Edge se copian como regla de refactorización. |
| Evidencia | Evaluación preliminar, un modelo SSD en Jetson + resto del MEP en servidor dedicado, dataset COCO 2017 Validation (80 clases, 5000 imágenes) (PDF p. 5–6). Table 3 (PDF p. 7): Edge-Baseline 2.0 W; Edge-SSD-Model 6.6 W / 1.3 FPS; Edge-OD-Service 6.1 W / 1.1 FPS; Cloud-Baseline 72.1 W; Cloud-MEP 72.3 W. Stand-by 5 min: «2 Watts (standard deviation of 0) and 72.1 Watts (standard deviation of 0.3)» (PDF p. 6). Citas abajo. Número de repeticiones y prueba estadística: no reportado. |
| Limitación declarada | El paper califica el trabajo de «preliminary investigation» / «preliminary results» (PDF p. 1, 2, 8). Trabajo futuro: «a complete Edge node that can run independently from any Cloud node», «varying range of workloads with multiple publishers and subscribers», y un «self-adaptive scheduler» (PDF p. 8). Sección de amenazas a la validez: no reportada. |
| Sirve a | Taxonomía (señal *energy consumption*; carbono solo como motivación). Límite de medición (Watts con enchufes inteligentes cada 10 s, aparato completo; el paper mezcla *measurement* y *estimate*). Capa operacional (herramientas y despliegue Cloud-Edge). No a regla de refactorización. |

## Evidencia (citas breves, páginas del PDF)

1. Objetivo y cifras del abstract. «we present a microservice architecture for DNN-based distributed MEP over heterogeneous Cloud-Edge environments.» «choosing the proper tools for an Edge-Friendly solution can lead to 100 times less resource utilisation.» «a reduction in energy consumption by 8% with a minor drawback of 15% in throughput in the Edge and a negligible increase in energy consumption on the Cloud.» (PDF p. 1)

2. Motivación energética. «many Edge devices are resource-constrained, with restrictions in energy consumption, CPU/GPU, and memory.» (PDF p. 2) «Energy’s importance comes in three-fold, first in its economical impact […] Second, for its ecological significance […] And third, for the context of resource-constrained Edge devices, where energy is often a limited resource.» (PDF p. 4)

3. Arquitectura y herramientas. Cinco subdominios, «19 in total» microservicios (PDF p. 3). «We selected Redis rather than Kafka because […] Redis uses 100 times less memory, 10 times less disk space and 5 times less CPU than Kafka when the systems are idle.» (PDF p. 4)

4. Medición. «For energy consumption measurement, we follow on the work of Walker et al. [8]. We are connecting our devices into two smart power plugs monitors that can estimate the energy usage every 10 seconds» (PDF p. 6). «calculate the average of the energy consumption value for the experiment as a whole.» (PDF p. 6)

5. Table 3 y trade-off. «losing 15% of the throughput the model originally had.» «With an average of 6.1 Watts, it indicates that our solution leads to 8% of reduction in energy consumption when compared to running the model on its own in the Edge» (PDF p. 7). «This is probably caused by the network communications while retrieving the image from the Cloud to the Edge device. This leaves the CPU and GPU idle, thus reducing the amount of energy consumed.» (PDF p. 7)

6. Conclusión. «The solution reduces the energy consumption by 8% with only a minor drawback of 15% in throughput in the Edge environment, while the energy usage in the Cloud is negligible.» (PDF p. 8)

Dispositivo Edge: Table 2 imprime «Jetson TX2» (PDF p. 5); el texto de §4.3 dice «Jetson TX» (PDF p. 5). Se cita lo que cada sitio escribe.

## Limitación declarada (el paper)

- Resultados «preliminary» (PDF p. 1, 2, 8).
- «Further testing of this solution is planned in a broader range of scenarios, such as a complete Edge node that can run independently from any Cloud node, as well as with a varying range of workloads with multiple publishers and subscribers.» (PDF p. 8)
- «A self-adaptive scheduler for the DNN-based tasks is being developed» (PDF p. 8).
- Amenazas a la validez, precisión del enchufe, o reclasificación explícita de Watts frente a energía: no reportado.

## Campos o subcampos no reportados

- DOI y páginas del proceedings impresos en el PDF.
- *Energy efficiency*, *greenability*, SCI, intensidad de carbono o uso de agua como métrica (el carbono aparece solo como motivación, PDF p. 4).
- Unidad de energía en julios u otra distinta de Watts.
- Energía por microservicio, contenedor o petición.
- Condición de activación explícita (umbral, smell o métrica de código).
- Número de repeticiones del experimento y prueba estadística.
- Sección de amenazas a la validez.
- Evaluación del *Adaptation Engine* / scheduler autoadaptativo (queda como futuro, PDF p. 8).
- Comparación Redis vs Kafka bajo carga (solo *idle*, PDF p. 4).

Un porcentaje de este paper no es un resultado de la tesis. La elección Redis/Docker y el envoltorio del modelo en el Edge son táctica operacional o de plataforma, no regla de refactorización.
