# Fila de extracción · `NS7ULEKG`

**Estado:** extraída a texto completo el 2026-11-14; elegibilidad: incluido (CI1–CI5 se cumplen; pipeline de monitoreo energético por contenedor con Kepler y análisis de causa raíz que guía dos optimizaciones, caché y compresión, evaluadas en J sobre un middleware de microservicios). Preguntas: P1, P2, P3.

**Paper:** Alexandros Koufakis, Collin Poetoehena, Tom van Engers y Ana Maria Oprescu, 2026. *An Empirical Study of Energy Efficiency Monitoring for Container-Based Data Exchange Systems.* 10th International Workshop on Green and Sustainable Software (GREENS ’26), 12–18 de abril de 2026, Río de Janeiro. ACM, 8 páginas. ISBN 979-8-4007-2381-0/26/04. Universiteit van Amsterdam (PDF p. 1).  
**PDF:** adjunto de Zotero `GW5HX46P` (`/home/chris/Zotero/storage/GW5HX46P/NS7ULEKG.pdf`; 8 páginas, carta 612 × 792 pts; plantilla acmart 2025/08/27; metadatos: Title coincide, Author vacío). Es la versión del editor: bloque «ACM Reference Format», DOI y cabecera GREENS (PDF p. 1). Folio impreso 83–90 = PDF p. 1–8 (folio = PDF p. + 82), verificado en PDF p. 6 (folio 88) y p. 7 (folio 89). Las citas usan la página PDF. Capa de texto leída desde Zotero; tablas 2 y 3 verificadas sobre la imagen de página. Figuras 1–6: interiores no leídos como cifra salvo lo que el cuerpo imprime. No se usó la web. No se infiere lo que el paper no escribe.

Fuente de la fila: `documentacion/slr/protocoloExtraccion.md`. Cribado: `documentacion/slr/ola2-B.md` W2B06; lista maestra, clase «Mixta», lote 2 (`documentacion/slr/listaMaestra118.md`). Estaba en la caja de no recuperados (`documentacion/protocoloRevisionSistematica.md` §11); hoy tiene PDF en Zotero.

## Elegibilidad a texto completo

- **CI1.** Artículo de workshop en actas de ACM: GREENS ’26, 8 páginas, DOI 10.1145/3786148.3788628 (PDF p. 1). Texto completo con método y evaluación. El PDF no declara el proceso de revisión; CE1 indica que un artículo de GREENS no se excluye por el nombre de la sede.
- **CI2.** Inglés (PDF p. 1–8).
- **CI3.** El objeto es DYNAMOS, «Dynamically Adaptive Microservice-based OS», un middleware de microservicios sobre Kubernetes (PDF p. 1–2). Los arquetipos se ejecutan como cadenas de microservicios en grafo dirigido acíclico, mediante *jobs* efímeros de Kubernetes. Hay servicios con nombre: Gateway, Policy Evaluator, Orchestrator, Distributed Agents y contenedor *sidecar* (PDF p. 3–4). Los autores lo eligen como «a suitable case study for a complex microservice-based system» (PDF p. 2).
- **CI4.** Se cumplen las tres ramas. Métrica a nivel de contenedor: energía por contenedor con Kepler y Prometheus, elegido por «its superior accuracy in container-level energy metrics» (PDF p. 3). Tácticas: caché por agente y compresión condicional de la transferencia, evaluadas en energía (PDF p. 5–7). Herramienta que usa observaciones en ejecución para informar una decisión de diseño: el pipeline de monitoreo con detección de anomalías (BIRCH) y análisis de causa raíz (RCD) guía el diseño de las dos optimizaciones (PDF p. 3–5).
- **CI5.** 2026 (PDF p. 1).
- **CE1.** No aplica: texto completo, artículo con método; no es un volumen de actas.
- **CE2.** No aplica: las decisiones son de software (caché, compresión, pipeline de telemetría).
- **CE3.** No aplica: el intercambio de datos entre universidades es el caso de uso (PDF p. 4), pero el objeto es el middleware de microservicios y sus optimizaciones de software. No hay infraestructura de dominio que domine.
- **CE4.** No aplica: no es placement, scheduling ni orquestación del continuo edge-fog-cloud. Las optimizaciones cambian el comportamiento del sistema en los agentes y en la comunicación entre microservicios (PDF p. 5–6).
- **CE5.** No aplica: DYNAMOS gestiona intercambio de datos bajo políticas (PDF p. 2), pero el aporte no es un mecanismo de seguridad; la energía es el objeto.
- **CE6.** No aplica: mide energía en J (tablas 2 y 3, PDF p. 6–7).
- **CE7.** No aplica: no hay otro reporte del mismo estudio en el corpus. La tesis de máster asociada, ref. [20] (PDF p. 8), no está en el corpus. El pipeline se inspira en Floroiu et al., ref. [12] (PDF p. 1, 4), pero es otro estudio.

| Campo | Registro |
|---|---|
| Clave y DOI | `NS7ULEKG`; 10.1145/3786148.3788628 (PDF p. 1). Código: `github.com/CollinPoetoehena/EnergyEfficiency_DYNAMOS` (nota 11, PDF p. 6). DYNAMOS: `github.com/Jorrit05/DYNAMOS` (nota 1, PDF p. 1). Financiación: proyecto BNVw (MOOI-224049) y GreenDIGIT, acuerdo de subvención UE 101131207 (PDF p. 8). |
| Atributo verde | Nombre del paper: *energy efficiency* y *energy consumption* (PDF p. 1). Encuadre: «green in software», distinto de «green by software» (PDF p. 2). No define un atributo de calidad ni lo mapea a una taxonomía. Puede anclarse a consumo o eficiencia energética. Carbono propio: no medido; el 2,1–3,9 % de emisiones de GEI del sector TIC es cita de Freitag et al. (PDF p. 1). *Greenability*, SCI: no reportados. |
| Métrica, unidad, fuente | Señal: energía en J por ejecución de un arquetipo (media y desviación típica), junto con la duración en s (tablas 2 y 3, PDF p. 6–7). Herramienta: Kepler con Prometheus a nivel de contenedor (PDF p. 3, 6). El paper llama a estos datos *measurements*: «The energy measurements are obtained using the Kepler and Prometheus telemetry tools» (PDF p. 6; también PDF p. 4). Pero describe a Kepler como estimador: usa contadores y modelos de aprendizaje automático «to estimate energy consumption» (PDF p. 2) y admite «energy estimation via pre-trained power models» cuando no hay acceso a métricas de hardware, como en máquinas virtuales (PDF p. 3). En trabajo futuro escribe «validating energy estimates obtained on the deployed pipeline versus actually measured energy consumption at machine level» (PDF p. 8). No reporta si Kepler operó con contadores de hardware o con modelo en cada entorno. Prometheus recoge CPU y memoria por contenedor (PDF p. 3). Proxy auxiliar: tiempo de ejecución por etapa, usado «as a proxy for energy usage» (PDF p. 4; tabla 1, PDF p. 5). Correlación tiempo–energía: Kendall τ = 0,553 en local y 0,222 en FABRIC (PDF p. 7). |
| Clase | Mixta: plataforma, arquitectónica y medición. Plataforma: pipeline de telemetría y diagnóstico integrado en la arquitectura del sistema (Kepler, Prometheus, BIRCH, RCD; PDF p. 1, 3–4). Arquitectónica: caché Redis en cada Distributed Agent y compresión gzip en las transferencias AMQ y gRPC entre microservicios (PDF p. 5–6). Medición: comparación en J con prueba estadística (PDF p. 6–7). |
| Condición de activación | Explícita para la compresión: solo se aplica cuando la carga útil supera 100 bytes (PDF p. 6). Explícita para el diagnóstico: el RCA se dispara cuando BIRCH detecta anomalías por distancia al centro del clúster mayor que un umbral (PDF p. 4). El umbral numérico no se imprime: remite a la configuración de Floroiu et al. (PDF p. 4). Vaga para pasar de las causas raíz a las optimizaciones: las causas RC1–RC3 se asignan a las optimizaciones por argumento (PDF p. 5), sin regla ni umbral. Caché: TTL de 10 minutos, alta en cada fallo; «the optimal caching parameters depend on the specific expected usage» (PDF p. 5). |
| Táctica y trade-off | (1) Caché de peticiones con Redis en cada agente distribuido. Ataca arranque (RC1), procesamiento (RC2) y transferencia (RC3), y se ubica en los agentes para preservar la soberanía de los datos y no interferir con el Policy Evaluator (PDF p. 5). (2) Compresión gzip de las transferencias AMQ y gRPC con carga útil > 100 bytes; ataca la transferencia (RC3) (PDF p. 5–6). Costo reconocido: la compresión tiene resultados mixtos. En DvTTP local, la energía sube de 1174,316 J a 1348,404 J, con significancia negativa (tabla 3, PDF p. 7); «in the case of the DvTTP archetype, performance is negatively impacted» (PDF p. 7). La caché es «less efficient in the FABRIC environment» que en local (PDF p. 7). FABRIC consume más energía y tarda menos que local, quizá por la configuración más compleja (PDF p. 7). Un J del paper no es un resultado de esta tesis. |
| Evidencia | Experimento con dos arquetipos, Compute to Data (CtD) y Data via Trusted Third Party (DvTTP), en el caso «Universities of The Netherlands» (UvA, VU, SURF) con una consulta SQL (PDF p. 4). Dos entornos: local con 32 GB de RAM y 12 núcleos, y FABRIC con Kubernetes de un solo clúster montado con kubeadm, plano de control en VM de 4 núcleos y 16 GB y demás nodos en VM de 8 núcleos y 16 GB (PDF p. 6; fig. 4). RCA sobre 100 ciclos de una secuencia de siete peticiones (PDF p. 4). Depuración con DBSCAN, prueba de Shapiro–Wilk y Mann–Whitney U con α = 0,05 (PDF p. 6). Páginas PDF 1–8 leídas. |
| Limitación declarada | No hay sección de amenazas. Las limitaciones están dispersas: ver bloque abajo (PDF p. 4–8). |
| Sirve a | Límite de medición: Kepler es estimación según el propio paper, sin validar contra medición de máquina (PDF p. 2–3, 8). La agregación por contenedor y pod de Kubernetes deja ambiguo *system_processes* (PDF p. 4). La correlación tiempo–energía es moderada o baja (PDF p. 7). Regla, como evidencia de trade-off: el costo energético de la comunicación es visible en el *sidecar* (PDF p. 4), y reducir bytes por compresión no siempre reduce energía (tablas 2 y 3, PDF p. 6–7). Plataforma: cadena observación → anomalía → causa raíz → optimización, con el último paso manual. Taxonomía: *energy efficiency* sin anclar. |

## Evidencia (citas breves, páginas del PDF)

1. Aporte. «We introduce an energy consumption monitoring pipeline applicable to microservice-based policy-aware middleware designed to support data exchanges, such as DYNAMOS» (PDF p. 1). Tres contribuciones: monitoreo de energía en sistemas distribuidos aplicado a DYNAMOS; monitoreo y diagnóstico para identificar mejoras, con dos optimizaciones; evaluación local y en FABRIC (PDF p. 2).

2. Elección de herramienta. «Kepler is chosen as the primary energy monitoring tool due to its superior accuracy in container-level energy metrics», con apoyo en Akbari et al. Scaphandre «tends to underestimate memory-related energy consumption at the container level» (PDF p. 3). Kepler «supports energy estimation via pre-trained power models when direct access to hardware metrics is unavailable»; «In bare-metal Kubernetes clusters, Kepler can still use real-time metrics for greater accuracy» (PDF p. 3).

3. Kepler según el paper. «Kepler probes CPU performance counters and kernel tracepoints, using these metrics along with machine learning models to estimate energy consumption accurately» (PDF p. 2).

4. Diagnóstico. BIRCH para anomalías y RCD para causa raíz, elegidos por el estudio de Floroiu et al.; «we use exactly the same algorithmic configuration as Floroiu et al. [12], including all parameters and threshold values». El RCA se entrena con mediciones de DYNAMOS en reposo (PDF p. 4). Preprocesado: media móvil, normalización, árbol CF de BIRCH y umbral de distancia (PDF p. 4).

5. Recogida. «The measurements from Kepler and Prometheus were polled during 100 cycles of a sequence of seven DYNAMOS archetype requests each» (PDF p. 4).

6. Causa raíz. «The RCA identified the *sidecar* and *system_processes* to be the main contributors to energy use.» «the energy cost of the *sidecar* container is associated with the communication costs of the system.» *system_processes* es ambiguo porque Kubernetes agrega la energía a nivel de contenedor y pod (PDF p. 4).

7. Proxy temporal. Para examinar *system_processes*, «we examined the execution time as a proxy for energy usage», según Yuki y Rajopadhye (PDF p. 4). Tabla 1, porcentaje de tiempo por etapa (arranque / procesamiento / transferencia): CtD 36,06 / 43,12 / 20,82; DvTTP 29,47 / 27,77 / 42,76 (PDF p. 5). Causas: RC1 arranque (*cold starts*), RC2 procesamiento, RC3 transferencia (PDF p. 5).

8. Caché. Redis en lugar de Memcached por estructuras de datos y tamaño de valor. Implementada «at each Distributed Agent» para preservar la soberanía de los datos; TTL de 10 minutos (PDF p. 5).

9. Compresión. gzip por su equilibrio entre razón y velocidad; aplicada a AMQ y gRPC; «we enabled compression only when the payload size exceeded 100 bytes» (PDF p. 5–6).

10. Tabla 2, CtD (PDF p. 6, verificada sobre imagen). Local: línea base 1003,871 J (StD 249,825), 7,598 s; compresión 928,958 J, 7,324 s, sin significancia; caché 13,153 J* y 0,397 s*. FABRIC: línea base 2083,912 J, 6,537 s; compresión 1903,897 J y 6,247 s*; caché 101,575 J* y 0,347 s*. El asterisco marca significancia positiva.

11. Tabla 3, DvTTP (PDF p. 7, verificada sobre imagen). Local: línea base 1174,316 J, 8,327 s; compresión 1348,404 J† (significancia negativa), 8,592 s; caché 39,120 J* y 0,582 s*. FABRIC: línea base 4071,103 J, 5,357 s; compresión 4079,854 J, sin significancia, y 5,258 s*; caché 179,234 J* y 0,349 s*.

12. Síntesis. «the data transfer compression optimization leads to modest improvements across most measurements. However, in the case of the DvTTP archetype, performance is negatively impacted.» «the caching optimization consistently delivers significant benefits in all tested scenarios» (PDF p. 7).

13. Tiempo frente a energía. Local, τ = 0,553: «shorter execution times do not always result in the lowest energy consumption». FABRIC, τ = 0,222: «faster execution time does not always imply lower energy use for every individual run» (PDF p. 7).

14. Conclusión y futuro. «our results indicate that caching and data transfer compression can provide significant benefits for data exchange archetypes, depending on the specific use case.» Futuro: incorporar la energía en la selección de arquetipos de DYNAMOS y validar las estimaciones contra la medición de máquina (PDF p. 8).

## Limitación declarada (el paper)

- No hay sección de amenazas a la validez.
- Ambigüedad de *system_processes* por el modelo de reporte de Kubernetes, que agrega a nivel de contenedor y pod (PDF p. 4).
- Uso del tiempo de ejecución como proxy de la energía para examinar ese contenedor (PDF p. 4).
- Parámetros de caché dependientes del uso esperado; la configuración elegida «performs effectively for our use case» (PDF p. 5).
- Más energía en FABRIC, atribuida quizá a la configuración más compleja y a la sobrecarga de los sistemas distribuidos (PDF p. 7).
- Trabajo futuro: validar las estimaciones del pipeline frente a energía medida a nivel de máquina; generalizar contrastando con el estado del arte; más optimizaciones; energía como criterio de selección de arquetipos (PDF p. 8).

## Campos o subcampos no reportados

- Versión de Kepler y modo de operación (contadores de hardware o modelo) en cada entorno: no reportados.
- Modelo de CPU y tipo de máquina del entorno local; si Kubernetes corre en metal desnudo o virtualizado en local: no reportado.
- Cómo se agrega la energía por contenedor en J por ejecución de arquetipo (ventana, contenedores sumados): no reportado.
- Número de repeticiones de cada configuración en la evaluación de §5: no reportado (los 100 ciclos son del RCA, PDF p. 4).
- Valor numérico del umbral de anomalía de BIRCH: no impreso (remite a Floroiu et al.).
- Energía del *sidecar* en J o en porcentaje: no reportada (solo el resultado cualitativo del RCA).
- Energía de red o de NIC: no reportada.
- Tasa de aciertos de la caché, razón de compresión y tamaños de carga útil: no reportados.
- Carbono, SCI, intensidad de carbono: no reportados como métrica propia.
- Regla que traduzca la salida del RCA en una optimización concreta: no reportada (el paso es manual).
- Validación de Kepler contra un medidor físico: no reportada (trabajo futuro).

Un J o un τ de este paper no es un resultado de la tesis. Kepler es, según el propio paper, un estimador con modelos. La caché y la compresión son tácticas evaluadas en un middleware concreto, con un resultado de la compresión que depende del arquetipo.
