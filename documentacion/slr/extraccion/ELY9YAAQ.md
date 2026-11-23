# Fila de extracción · `ELY9YAAQ`

> **Confirmación de los autores (2026-11-18).** Se mantiene **incluido por E4.3(c)**: el aporte principal es un método de estimación de la energía y las emisiones de aplicaciones de microservicios en fog (PDF p. 2–5), no una decisión de colocación; la comparación nube frente a fog es su caso de uso (PDF p. 6). Frontera anotada: la energía se estima por componente de infraestructura (Tabla VI, PDF p. 7), no por servicio. Registro: `documentacion/slr/elegibilidad/confirmaciones.csv`.

**Estado:** admitida por la dirección. La Tabla VI dice «Estimated»: 944,6 kJ en cloud y 958,0 kJ en fog. El GEI pasa de 1,05 tCO₂e a más de 7 según el país. SimGrid estima. No es una regla. Esos kJ no son un resultado de la tesis.

**Armonización E4.3-bis (2026-11-14):** se mantiene incluido por E4.3(c), que la aclaración no modifica: el estudio aporta un método de estimación de energía y emisiones, no una decisión de colocación (PDF p. 2). Frontera que deben decidir los autores: la energía se estima por componente de infraestructura (Tabla VI, PDF p. 7), no por servicio o contenedor; con una lectura estricta de E4.3(c), el caso de uso nube frente a fog lo llevaría a CE4 (a).

**Paper:** Courageux-Sudan, Orgerie y Quinson. *Studying the end-to-end performance, energy consumption and carbon footprint of fog applications.* ISCC 2024.  
**PDF local:** `/home/chris/Zotero/storage/JAQUDU7H/ELY9YAAQ.pdf` (8 páginas; capa de texto leída con `pdftotext -layout -f N -l N`). PDF p. 1 = portada HAL (`hal-04581677`, *ISCC 2024*, `pp.1-7`, enviado 21 May 2024). El cuerpo ocupa PDF p. 2–8. Las citas usan la página del PDF. Folios IEEE 1–7 y DOI `10.1109/…`: no verificables en esta copia. Marcas de la Tabla I y puntos de la Fig. 2: no verificables en la capa de texto. No se usó la web. No se infiere lo que el paper no escribe.

Fuente de la fila: `documentacion/slr/protocoloExtraccion.md`.

| Campo | Registro |
|---|---|
| Clave y DOI | `ELY9YAAQ`. DOI IEEE 10.1109/ISCC61673.2024.10733735 (lista maestra / cribado `ola3-A.md`). El PDF no imprime ese DOI. Imprime `HAL Id: hal-04581677` y `https://hal.science/hal-04581677v1` (PDF p. 1). Venue en la portada: «ISCC 2024 - 29th IEEE Symposium on Computers and Communications, Jun 2024, Paris, France. pp.1-7» (PDF p. 1). |
| Atributo verde | El paper nombra *energy consumption*, *carbon footprint* (título; PDF p. 1–2), *greenhouse gas emissions* / *GHG* / *GHG emissions* / *CO2 e* y *energy efficiency* (solo al hablar de nodos fog que «offset» esa eficiencia; PDF p. 7). También PUE y tasas `gCO2e/kWh` (PDF p. 5–6). Puede anclarse a consumo energético y huella de carbono de la fase de uso de la infraestructura. No define un atributo de calidad verde ni lo mapea a una taxonomía. *Greenability*, SCI, agua, carbono *embodied*: no reportado. Citas: «energy consumption and carbon footprint of fog applications» (título, PDF p. 2); «response time, resource occupation, energy consumption, or greenhouse gas emissions» (PDF p. 2); «from examining application latencies to greenhouse gas emissions» (PDF p. 2). |
| Métrica, unidad, fuente | Dos capas. (1) Sección III: duración de flujos TCP y de tareas, en timestamps / ms; el paper llama *measurements* / *measured* a Grid’5000 y *predictions* a los simuladores. Instrumentos: EnosLib (límite 50 Mbps), iperf, script de CPU; nodos «2xIntel Xeon E5-2630 v3» y «2 x 10Gbps Ethernet»; versiones IFogSim 2.0.0, YAFS, ns-3 v3.39, SimGrid v3.32 (PDF p. 3–4). Energía en esa comparación: no reportada. (2) Caso de uso, Sección IV–V: el paper llama *estimate* a potencia, energía y GEI. Energía en kJ (`Enetdev`, `Erouters`, `Ehosts`; Tablas V–VI, PDF p. 7). Potencia de calibración en W (Tabla III, PDF p. 5). GEI en tCO₂e (Tabla VII, PDF p. 7) a partir de `gCO2e/kWh` (Francia 56, España 141, Gran Bretaña 184, EE. UU. 388; Tabla III, PDF p. 5). Latencia en ms/s (`Comfirst`, `Comother`, `Dexec`; Tabla V y Fig. 2). Herramienta del caso: SimGrid, con modelo de servidores [14], Ethernet [11] y Wi-Fi [5]; PUE 1,1 (cloud) y 1,7 (fog) (PDF p. 5–6). Fórmula que escribe: potencia = estática (`Pidle`) + dinámica; si no está a tope, «extrapolated between Pidle and Pmax using linear regression as in [14]»; GEI = energía × factor país; PUE «multiplied by the power consumption of datacenters’ machines» (PDF p. 5–6). Tabla V: «Energy results do not consider power usage effectiveness» (PDF p. 7). RAPL, Scaphandre, medidor USB u otra sonda energética en el caso de uso: no reportado. Energía por microservicio, contenedor o petición: no reportada. |
| Clase | Mixta. (1) Revisión de modelos de simulación (Sección II; no es SLR). (2) Comparación experimental de cuatro simuladores contra duraciones reales (Sección III). (3) Metodología / ensamblaje de modelos validados en SimGrid (Sección IV). (4) Estimación de energía y GEI de un caso de uso (Sección V). No entrega una plataforma nueva ni un catálogo de reglas. No mide julios del caso de uso. |
| Condición de activación | Explícita solo para el autoscaler del caso: «Every 5 seconds, an autoscaler deploys additional service instances if the average CPU usage of the nodes hosting a service exceeds 70%»; «Idle nodes are initially powered off and turned on by the autoscaler when needed» (PDF p. 6). Ausente como regla de refactorización (no hay smell, métrica estática ni umbral de código). Las políticas de colocación son binarias («cloud only» / «fog only»; PDF p. 6) sin cifra que diga cuándo elegir una. |
| Táctica y trade-off | Cambio propuesto: simular la misma aplicación de cuatro servicios como *cloud only* o *fog only* con SimGrid, no una refactorización de MSA (PDF p. 6). Costo que el paper reconoce: fog usa «more than 550 service instances» frente a 16 en cloud y tarda más en escalar (PDF p. 6); `Dexec` fog 148–149 ms frente a 9 ms cloud (Tabla V, PDF p. 7); energía fog 958,0 kJ frente a cloud 944,6 kJ por «high number of service replicas and less efficient PUE» (PDF p. 7); GEI fog ≥ cloud en el mismo país (Tabla VII, PDF p. 7); «Reducing the GHG emissions of an infrastructure without hindering the applicative performance is nearly impossible without proper evaluation tools» (PDF p. 7). Trade-off que anuncia: «energy and performance, communication delays and computing capabilities» (PDF p. 2); «communication delays and performance gains enabled by powerful nodes located in the cloud» (PDF p. 2). Descartan ns-3 (sin modelo de cómputo), iFogSim y YAFS (modelo *one-port*) (PDF p. 7). Una táctica operacional no se convierte en regla de refactorización. Un porcentaje, un kJ o un tCO₂e del paper no es un resultado de esta tesis. |
| Evidencia | Caso de uso de vigilancia (cuatro servicios), 230 s, 1–5 pet/s; Tablas V–VII. Citas y páginas abajo. Páginas PDF 1–8 verificadas. Folios IEEE 1–7: no verificables en el cuerpo. |
| Limitación declarada | No hay sección de limitaciones ni de amenazas. El paper escribe reservas y trabajo futuro. Ver bloque. |
| Sirve a | Límite de medición (energía/GEI = *estimate* con SimGrid, PUE y factor país; la evidencia real de la Sección III es duración, no J ni CO₂; Tabla V sin PUE). Taxonomía: nombra energía, huella y GEI de fase de uso sin anclarlos a un atributo de calidad verde. Capa operacional (colocación fog/cloud, autoscaler 70 %, apagado de idle). No alimenta regla de refactorización. |

## Evidencia (citas breves, páginas del PDF)

1. Objeto. «Our research first compares experimentally the accuracy of the existing integrated frameworks. We then combine one of these tools with a collection of validated models to obtain comprehensive metrics regarding microservice applications operating in the fog.» «from examining application latencies to greenhouse gas emissions» (PDF p. 2). Index Terms: «Modeling and simulation, Fog-computing, Microservice, Performance evaluation, Energy Consumption» (PDF p. 2).

2. Identificadores de la copia. Portada HAL: título, Courageux-Sudan / Orgerie / Quinson, ISCC 2024 París, `pp.1-7`, `hal-04581677` (PDF p. 1). Cuerpo: Univ. Rennes, Inria, CNRS, IRISA (PDF p. 2). DOI IEEE `10.1109/ISCC61673.2024.10733735`: no está en el PDF.

3. Aportes. «Reviewing energy and performance models»; «Comparing the predictions from four simulation frameworks against real-world network measurements»; «Combining validated models to simulate fog applications with performance, energy, and GHG metrics in order to compare microservices deployment strategies»; caso de uso «for studying trade-offs between energy and performance, communication delays and computing capabilities» (PDF p. 2).

4. Tabla I. Encabezados en texto: Simulator, Network (Wired / Wi-Fi), Computing (CPU / Memory), Energy (Network / Computing), Applications, Scalability. Filas: ns-3, OMNET++, CloudSim Plus, DISSECT-CF, µqsim, YAFS, IFogSim, SimGrid. Celdas de marcas (sí/no por columna): no verificables en la capa de texto (PDF p. 3).

5. Medir vs estimar. Sección III: «we compare real-world measurements of task executions and network communications to the predictions of» ns-3, SimGrid, YAFS e IFogSim (PDF p. 3). «We describe the setup used to measure real and simulated network and task durations» (PDF p. 3). Energía: «we estimate the energy consumption of an application» (PDF p. 5); «Energy consumption values allow to estimate GHG emissions»; «We multiply energy results by this factor to estimate GHG emissions» (PDF p. 6). Tabla VI: «Estimated energy consumption» (PDF p. 7). «Table VII shows estimated GHG emissions» (PDF p. 7).

6. Validación de duraciones (no energía). Grid’5000, 50 Mbps, latencia «below 0.2ms», 1–10 flujos TCP con iperf; tareas CPU 1–10; calibración «1 GFlops» (PDF p. 4). «ns-3 and SimGrid network models share the bandwidth»; «These results are consistent with the real-world measurements for both network and tasks» (PDF p. 4). YAFS e IFogSim: «exclusive access to network and execution resources»; «estimations of these simulators can greatly vary from real-world values» (PDF p. 4). «Our choice is to use SimGrid since it provides both network and execution models» (PDF p. 4).

7. Modelo de aplicación. DAG de microservicios; pipeline de tres pasos de [6] en SimGrid; `Creq` en flops y `sizereq` en bits (PDF p. 5). «Implemented in SimGrid, it has been validated against the DeathStarBench microservice benchmark [8]» (PDF p. 5). El caso de uso no ejecuta DeathStarBench: «an application loosely inspired from [13]» con MOTION DETECT, OBJECT DETECT, OBJECT TRACKER, USER INTERFACE (PDF p. 5–6). Tabla IV: `Creq` = ρ×500 / ρ×250 / ρ×500 / ρ×250 MFLOPS, ρ ∈ {0.1, 0.5, 1} (PDF p. 6).

8. Calibración energética (Tabla III, PDF p. 5). Cloud Taurus: 32 cores, 4 GFLOPS, `[Pidle, Pmax] = [94.75, 178.88] W`. Fog Raspberry Pi 4B: 4 cores, 1 GFLOPS, `[2.28, 6.82] W`. End-user: `[2.28, 6.82] W`, fuente «/». PUE fog 1,7 [27]; PUE cloud 1,1 [9]. Wi-Fi `{Pidle, PTx, PRx, Psleep} = {0.82:1.14:0.94:0.1} W`. Intra-Fog 1 Gbps, fuente «/».

9. Montaje del caso. Un datacenter cloud de 64 servidores y 14 micro-datacenters fog con 64 Raspberry Pi 4B cada uno; 4 AP 802.11n y 4 clientes por micro-datacenter; 1–5 pet/s durante 230 s; hops {2, 5, 7} a 5 ms; ρ y `sizereq` ∈ {80 kb, 1 Mb} (PDF p. 6). Políticas: «a) cloud only… b) fog only… each micro-datacenter having a copy of the application» (PDF p. 6). Código citado: `https://github.com/klementc/end-to-end-fog-reproducibility` (PDF p. 3 y 6). No se abrió ese repositorio.

10. Latencia. Escenario CPU-intensivo, 80 kbit, ρ = 1, 7 hops. Cloud: «16 service instances after 20 seconds». Fog: «more than 550 service instances»; «execution times dominate communication times» (PDF p. 6). Fig. 2: ejes Duration (s) y Nb Instances frente a Time (s); puntos de las curvas: no verificables en la capa de texto (PDF p. 7).

11. Tabla V, red intensiva, ρ = 0.1, `sizereq` = 1 Mb, sin PUE (PDF p. 7). Cloud hops 2 / 5 / 7: `Comfirst` 331 / 526 / 657 ms; `Comother` 16 ms; `Dexec` 9 ms; `Enetdev` 66,0 / 66,7 / 72,8 kJ; `Erouters` 3,7 / 9,2 / 12,8 kJ; `Ehosts` 425,1 / 425,0 / 425,1 kJ. Fog 2 ms / 5 ms: `Comfirst` 162 / 197 ms; `Comother` 74 / 148 ms; `Dexec` 148 / 149 ms; `Enetdev` 70,2 / 70,8 kJ; `Erouters` 0 kJ; `Ehosts` 368,5 kJ. El paper escribe «a significant 198% increase of Comfirst» (2→7 hops) y «increases by 200% the latency between services» (PDF p. 6). Esos % no se copian como resultado de la tesis.

12. Tabla VI, escenario CPU-intensivo de V-B (PDF p. 7). Cloud: total 944,6 kJ; Cloud/Edge 576,4; End-users 304,6; Network 63,6. Fog: 958,0; 587,0; 304,6; 66,4. «Network communications consume less than 10% of the overall energy.» «Fog nodes individually consume less power than cloud nodes, but their restricted processing capacity necessitates deploying more replicas… partially offsetting their energy efficiency.» «higher fog energy consumption due to a high number of service replicas and less efficient PUE» (PDF p. 7).

13. Tabla VII (PDF p. 7). «extrapolated for a year» con las tasas de la Tabla III. Cloud: Francia 1,05; España 2,64; Gran Bretaña 3,44; EE. UU. 7,25 tCO₂e. Fog: 1,07; 2,69; 3,50; 7,39. «Running a fog application in the USA… leads to more than 7 tCO2 e. Switching to a cloud placement in a French datacenter, GHG emissions drop to approximately 1.05 tCO2 e.» «the difference between emissions of a fog and a cloud application in the same country is very small since they have similar energy usage.» «Traveling long distances to clusters using clean energy production methods can be more efficient from a GHG emissions point-of-view» (PDF p. 7).

14. Conclusión. Evalúan «performance, energy consumption, and GHG emissions of the underlying infrastructure in the use phase» (PDF p. 8). «Considering and improving the PUE of fogs could allow consequent energy gains.» «fog computing can be negatively impacted in terms of GHG emissions depending on the location of fog clusters» (PDF p. 8).

## Limitación declarada (el paper)

- No hay sección *Limitations* ni *Threats to Validity*.
- IFogSim: «validity limitations of the underlying CloudSim execution and network models» (PDF p. 3); «unexplained results highly impacted by undocumented parameters» (`schedulingInterval`) (PDF p. 4); no lograron ejecuciones multi-core (PDF p. 4).
- YAFS: modelos «have not been validated»; canales compartidos Wi-Fi no representados; «cost per usage energy models also lack validation» (PDF p. 3); «do not permit» multi-core (PDF p. 4).
- ns-3: «has no execution model and is only used to measure network durations» (PDF p. 4); lo descartan «because it lacks computations modeling» (PDF p. 7).
- Tabla V: energía «do not consider power usage effectiveness» (PDF p. 7).
- Tabla III: fuente «/» en Intra-Fog y en potencia de end-user (PDF p. 5).
- GEI del caso: «extrapolated for a year» (PDF p. 7).
- Alcance ambiental: «in the use phase» (PDF p. 8). Futuro: «Integrating life-cycle assessment values into our methodology would also help in understanding the complete environmental costs of the numerous fog nodes» (PDF p. 8).
- Aplicación «loosely inspired from [13]» (PDF p. 6).

## Campos o subcampos no reportados

- DOI IEEE `10.1109/ISCC61673.2024.10733735` impreso en el PDF.
- Folios IEEE 1–7 en el cuerpo (solo la portada HAL los cita).
- Marcas (sí/no) de Network / Computing / Energy en la Tabla I.
- Puntos numéricos de las curvas de la Fig. 2.
- *Greenability*, SCI, agua, carbono de fabricación / ACV cuantificado.
- Valor, unidad e instrumento de energía medida (J, kWh, W de RAPL, Scaphandre, medidor USB) en el caso de uso.
- Energía o GEI por microservicio, contenedor o petición.
- Validación experimental de los kJ o tCO₂e del caso (la Sección III no mide energía).
- Condición de activación de una regla de refactorización (smell, umbral de código, granularidad).
- Táctica o patrón de MSA con nombre propio (BFF, *merge/split*, etc.).
- Sección de limitaciones o amenazas a la validez.
- Fórmula explícita kWh → tCO₂e más allá de «multiply energy results by this factor»; intervalo de agregación de la potencia simulada.

Los microservicios son el sujeto simulado (DAG de cuatro servicios, modelo validado antes contra DeathStarBench), no el objeto de una regla de diseño. Un kJ, un % o un tCO₂e de este paper no es un resultado de esta tesis.
