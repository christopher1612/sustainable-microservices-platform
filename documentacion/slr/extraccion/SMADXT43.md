# Fila de extracción · `SMADXT43`

**Estado:** extraída a texto completo el 2026-11-14; elegibilidad: incluido (Overleaf CE en microservicios; perfil energético por servicio y degradación funcional de nivel de aplicación con energía medida por vatímetro; CE4 no aplica). Preguntas: P1, P2.

**Paper:** Gazeau y Ledoux, 2026. *Feature Degradation for Frugality: A Case Study of Overleaf Application.* GreenArch 2026, 1st ICSA workshop on Software Architecture for Green Sustainable Carbon-aware Software Systems, Ámsterdam (PDF p. 1); actas ICSA-C 2026. IMT Atlantique, INRIA, LS2N.  
**PDF:** adjunto de Zotero `952FMAH5` (`SMADXT43.pdf`, 9 páginas), biblioteca de grupo. Es la versión depositada en HAL (`hal-05576157v2`, «Submitted on 30 Apr 2026», CC BY 4.0), no la paginación del editor. PDF p. 1 es la portada HAL; el folio impreso de la versión HAL es PDF p. N − 1 (PDF p. 2 = folio 1; PDF p. 9 = folio 8). Las páginas de las actas IEEE no se pueden verificar en esta copia. Las citas usan la página PDF. Las nueve páginas se leyeron en imagen y en capa de texto. Fig. 2, 5 y 6: alturas internas no leídas como cifra salvo lo que el cuerpo imprime. No se usó la web. No se infiere lo que el paper no escribe.

Fuente de la fila: `documentacion/slr/protocoloExtraccion.md`. Cribado: `documentacion/slr/ola2-B.md` W2B32.

| Campo | Registro |
|---|---|
| Clave y DOI | `SMADXT43` · 10.1109/ICSA-C68850.2026.00063 (PDF p. 1: «⟨10.1109/ICSA-C68850.2026.00063⟩»). HAL `hal-05576157v2` (PDF p. 1). Financiación: ANR, France 2030, «ANR-23-PECL-0008» (PDF p. 8). |
| Atributo verde | Nombres del paper: *energy consumption*, *energy savings* / *energy reduction*, *energy efficiency*, *frugality* (título y PDF p. 2–3, 7–8). Index Terms: «Green computing, Software Microarchitecture, Sustainable development» (PDF p. 2). No define un atributo de calidad verde ni lo mapea a una taxonomía. Puede anclarse a consumo energético por servicio y por petición. *Frugality* se plantea como cambio de enfoque («shift from software optimization to frugality», PDF p. 3), no como atributo medido. Carbono propio: no medido (los porcentajes de GHG y electricidad son citas [1]–[3], PDF p. 2). *Greenability*, SCI, agua: no reportado. |
| Métrica, unidad, fuente | Dos señales. (1) Perfil por servicio: energía por servicio en **Wh** con Kepler v0.11.3, «which performs energy attribution based on CPU usage via Intel's RAPL»; se excluye el servidor NFS (PDF p. 4; Fig. 2 en Wh, PDF p. 5). El paper dice que los datos se «collected using Kepler» (PDF p. 4) y en limitaciones lo llama «practical energy estimation» con imprecisiones de atribución (PDF p. 8). (2) Efecto de la táctica: potencia «measured directly at the hardware level using physical wattmeters» con precisión de 0.1 W y muestreo de 50 a 100 Hz, remuestreado a 240 ms (PDF p. 6); modelos Adecwatts Multivoies 1 (Nova, Taurus) y Multivoies 2 (Neowise) (PDF p. 6). Indicadores publicados: porcentaje de energía ahorrada por petición (Fig. 5, PDF p. 6) y diferencia porcentual de energía total en 30 minutos (Fig. 6, PDF p. 8; comentada en el texto de la PDF p. 6–7). El paper llama medición a los vatímetros y estimación a Kepler. Fórmula de energía por petición y máquinas cubiertas por los vatímetros: no reportadas. |
| Clase | Mixta: medición y táctica de nivel de aplicación. El paper distingue degradación a nivel de contenedor (apagar un servicio entero) y a nivel de aplicación («specific features within the application code are degraded») y sitúa su táctica en el segundo, aunque «instead of removing optional code, we trigger a specific compilation parameter» (PDF p. 3). En el experimento la táctica cambia la ejecución de la compilación (fast mode activado durante 30 minutos), no la descomposición, los contratos ni la comunicación entre servicios (PDF p. 6). La condición de diseño es que la aplicación tolere niveles de calidad (PDF p. 2). No es orquestación ni placement. No entrega plataforma ni catálogo de reglas. |
| Condición de activación | Vaga. Como motivación, QoS «dynamically adjusted based on environmental constraints, such as grid congestion, energy availability, or carbon intensity» (PDF p. 2), sin umbral. El perfil identifica el objetivo de la táctica, no un disparador: la compilación «accounts for roughly 90% of the total application energy use, it presents a clear target for optimization» (PDF p. 5). En el experimento el modo se activa por protocolo (30 minutos full y 30 minutos fast, PDF p. 6). |
| Táctica y trade-off | Cambio evaluado: activar el *fast mode* de Overleaf, que aplica la opción *draft* solo a los paquetes graphics y graphicx y reemplaza las imágenes por marcadores (PDF p. 5–6). Descartado como táctica para este caso: apagar contenedores individuales, por ahorro «negligible» (PDF p. 5). Efecto por petición: «reduce energy consumption per request by 4–15%, depending on the cluster and load» (PDF p. 7). Costo reconocido: pérdida de calidad del documento compilado (Fig. 3, PDF p. 5) y efecto rebote: «a 4% to 29% increase in the number of compilations executed within a 30-minute period»; la energía total «is not consistently saved and in some cases, consumption actually increases» (PDF p. 6–7). Mitigaciones propuestas, no evaluadas: cuotas o créditos, eco-feedback, comparación social, incentivos económicos, gamificación (PDF p. 7). Un porcentaje de este paper no es un resultado de esta tesis. |
| Evidencia | Caso de estudio con dos experimentos sobre Overleaf Community Edition 5.3.2 en K3s v1.33.5+k3s1 sobre Grid'5000 (PDF p. 4). Experimento 1: 4 máquinas Nova (master con plano de control y monitorización, un nodo de trabajo dedicado a los servicios de Overleaf, NFS, generador de carga), Locust con 40 usuarios concurrentes y ocho tareas, 10 repeticiones de 8 + 60 + 5 minutos, documentos de 7, 47 y 208 páginas (PDF p. 4). Experimento 2: clústeres Taurus (2012), Nova (2016) y Neowise (2021) (Tabla I, PDF p. 4), cuatro nodos con dos réplicas de CLSI y web, Traefik round-robin, cargas de 80, 140 y 500 usuarios, pruebas t de Student (PDF p. 6). Replicación en Zenodo 10.5281/zenodo.19219385 (PDF p. 4). |
| Limitación declarada | Sección *Limitations* (PDF p. 7–8): carga sintética; tres documentos; tres configuraciones de hardware; Community Edition sin Sandboxed Compiles; Kepler basado en CPU vía RAPL sin E/S, P-states, C-states ni contención. Detalle abajo. |
| Sirve a | Límite de medición (Kepler/RAPL como estimación por atribución de CPU frente a vatímetro físico; NFS fuera de la atribución). Taxonomía (energía por servicio y energía por petición frente a energía total; rebote). Capa de aplicación en ejecución para P2: la táctica degrada una funcionalidad sin cambiar la estructura del servicio; no se convierte por sí sola en regla de refactorización. |

## Evidencia (citas breves, páginas del PDF)

1. Objeto. «This paper presents a case study that applies feature degradation to the widely adopted, open-source Overleaf LaTeX editor, built on a microservices architecture, to reduce its energy consumption.» (PDF p. 2)

2. Precondición de diseño. «Using these strategies requires that the application itself is designed to be resilient and can tolerate such quality changes. A microservices architecture is well-suited for this» (PDF p. 2).

3. Dos niveles. «The first operates at the container-level. […] this approach consists of shutting down an entire service by terminating its container. The second, more fine-grained, operates at the application-level, where specific features within the application code are degraded.» (PDF p. 3). «In the second step of our approach, we perform degradation at the application-level […] However, instead of removing optional code, we trigger a specific compilation parameter.» (PDF p. 3)

4. Sistema. «The platform comprises 12 core services, including CLSI (Common LaTeX Service Interface) for compilation, Document Updater […], Docstore and Filestore […], Web Frontend and Backend […]»; Git Bridge excluido por ser función premium (PDF p. 4). «Each service was deployed in its own container.» (PDF p. 4)

5. Montaje del perfil. K3s v1.33.5+k3s1, Debian 11.11, Overleaf CE 5.3.2 con modificaciones (configuración Kubernetes, ruta de creación de usuarios por lotes, sin límite de tasa, métricas de compilación a Telegraf, compilación LaTeX directa en el contenedor CLSI) (PDF p. 4).

6. Instrumento del perfil. «The energy data are collected using Kepler, which performs energy attribution based on CPU usage via Intel's RAPL. For this experiment, the energy consumption of the NFS server was excluded, as we are not able to attribute its consumption to a specific service.» (PDF p. 4)

7. Perfil. La compilación consume «approximately 30 times more than the Web service. The Web service consumes around 2 Wh, while all other services consume less than 1 Wh.» (PDF p. 4–5). «powering down individual services would yield negligible energy savings» y la compilación «accounts for roughly 90% of the total application energy use» (PDF p. 5). El valor en Wh de CLSI no se imprime en el texto.

8. Táctica. «Overleaf's fast mode activates the LaTeX draft option only for two specific packages: graphics and graphicx. This avoids image processing, a computationally intensive task, and replaces images with placeholders» (PDF p. 6).

9. Montaje del efecto. Cuatro nodos, «Each node hosts two replicas of the CLSI and web services»; los demás servicios sin réplica; Traefik con round-robin; 80, 140 y 500 usuarios, elegidos donde la tasa de peticiones de Taurus, Nova y Neowise, respectivamente, se estabiliza (PDF p. 6).

10. Instrumento del efecto. «power consumption was measured directly at the hardware level using physical wattmeters with a precision of 0.1 W. The wattmeters have a sampling frequency between 100 Hz and 50 Hz, depending on the model. The resulting data was resampled to a uniform interval of 240 ms» (PDF p. 6).

11. Significación. Pruebas t de Student por clúster y carga; diferencias significativas «across most cases», con excepciones Nova 500 y Taurus 500 por sobrecarga (PDF p. 6). Taurus falló con 500 usuarios «due to system overload (CPU and disk)»; Fig. 5 marca esa celda «Not exploitable» (PDF p. 6).

12. Efecto por petición. Nova «remains around 5%»; en Neowise y Taurus más usuarios dan más ahorro; «the fast mode saves roughly 15% of energy per request on both clusters» (PDF p. 6).

13. Rebote. «Figure 6 illustrates the comparison in energy consumption between full and fast compilation modes. The data reveals that energy is not consistently saved and in some cases, consumption actually increases.» (PDF p. 6). «we reduced the time required per compilation, which in turn led to a 4% to 29% increase in the number of compilations executed within a 30-minute period» (PDF p. 7).

14. Alcance del rebote según los autores. «Our experimentation represents a worst-case scenario where users perform as many compilations as possible within a time interval. In more realistic scenarios, the rebound effect could be less significant.» (PDF p. 7)

15. Trabajo futuro. «formalize design models that mix up» principios de degradación a nivel de aplicación (o de contenedor) con varios niveles de QoS y mecanismos para incentivar a los usuarios (PDF p. 7).

## Limitación declarada (el paper)

- Carga: «this synthetic workload may not accurately reflect real-world usage patterns»; proponen trazas de producción y pruebas con usuarios reales para dimensionar el rebote (PDF p. 7).
- Documentos: tres documentos de distinta longitud; más variedad reforzaría la generalización (PDF p. 7).
- Hardware: tres configuraciones; una gama más amplia validaría la robustez (PDF p. 7–8).
- Aislamiento de compilación: la Community Edition no tiene Sandboxed Compiles, que «could potentially affect compilation energy consumption» (PDF p. 8).
- Kepler: «While this tool provides practical energy estimation, its methodology has limitations. Specifically, it primarily relies on CPU usage metrics via RAPL and does not fully account for I/O operations, P-States, C-States, or shared resource contention.» (PDF p. 8)
- Fuera de la sección de limitaciones: NFS excluido del perfil por no poder atribuirse a un servicio (PDF p. 4); el rebote observado corresponde a un escenario de peor caso (PDF p. 7).

## Campos o subcampos no reportados

- Correspondencia del atributo con *greenability* u otra taxonomía verde.
- Carbono, SCI o intensidad de carbono como métrica propia.
- Fórmula o procedimiento para pasar de la potencia del vatímetro a energía por petición.
- Qué máquinas del experimento 2 cubren los vatímetros (nodos de Overleaf, master, NFS, generador).
- Valores numéricos de energía absoluta por compilación (J o Wh) en el experimento 2; solo se publican porcentajes.
- Valor en Wh de CLSI en el perfil (solo la figura y el «30 times» / «90%»).
- Umbral u otra condición observable que active la degradación en producción.
- Efecto sobre la calidad percibida o la latencia de compilación medida.
- Evaluación de las estrategias de mitigación del rebote.
- Energía de E/S, red o disco en el perfil por servicio (fuera del alcance de Kepler según el propio paper).

Un porcentaje de este paper no es un resultado de la tesis. El fast mode es una opción existente de Overleaf que se activa en ejecución; el perfil de Kepler es estimación por atribución de CPU. Nada de eso se convierte por sí solo en regla de refactorización.
