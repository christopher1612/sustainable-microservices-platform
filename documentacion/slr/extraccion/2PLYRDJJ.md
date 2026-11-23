# Fila de extracción · `2PLYRDJJ`

**Estado:** extraída a texto completo el 2026-11-14; elegibilidad: incluido (CI1–CI5 se cumplen; el aporte declarado son dos métricas de energía por instancia de función y por petición; CE4 no se aplica porque la colocación por ILP es el instrumento del estudio y no su aporte; caso de frontera con CE4, ver «Elegibilidad»). Preguntas: P1, P2.

**Paper:** Klervie Toczé y Simin Nadjm-Tehrani, 2025. *Energy Metrics for Edge Microservice Request Placement Strategies.* ICPE 2025 según la lista maestra (DOI 10.1145/3676151.3719380). Vrije Universiteit Amsterdam y Linköping University (PDF p. 1).  
**PDF:** adjunto de Zotero `ZH8FA62C` (`/home/chris/Zotero/storage/ZH8FA62C/2PLYRDJJ.pdf`; 15 páginas, carta 612 × 792 pts; plantilla acmart 2024/05/27; metadatos: Title coincide, Author vacío). Es la versión de arXiv: sello lateral «arXiv:2503.09450v1 [cs.DC] 12 Mar 2025» y licencia CC BY 4.0 (PDF p. 1). La copia no imprime folios, ni el bloque «ACM Reference Format», ni la sede ICPE, ni el DOI 10.1145/3676151.3719380. Las citas usan la página PDF; no hay folio impreso con el que establecer correspondencia. La correspondencia con la versión publicada en ICPE no se verificó. PDF p. 1–11: cuerpo; p. 11–12: referencias; p. 12–15: apéndices A y B (figuras 7–15 y tabla 7). Capa de texto leída desde Zotero; ecuación 7 y tablas 2, 3 y 6 verificadas sobre la imagen de página. Interiores de las figuras: no leídos como cifra salvo lo que el cuerpo imprime. No se usó la web. No se infiere lo que el paper no escribe.

Fuente de la fila: `documentacion/slr/protocoloExtraccion.md`. Cribado: `documentacion/slr/ola1-A.md` WA06; primer cribado «operacional», lote 3 (`documentacion/slr/registro/decisionesPrimerCribado.csv`); segundo cribado «medición» (`documentacion/slr/segundoCribado/cribado2-ola1-A.md`).

## Elegibilidad a texto completo

- **CI1.** Artículo de conferencia: ICPE 2025, DOI 10.1145/3676151.3719380 (lista maestra). Texto completo localizable: la copia de Zotero es el preprint de arXiv v1, con el mismo título y autores (PDF p. 1). El PDF no declara la revisión por pares ni la sede.
- **CI2.** Inglés (PDF p. 1–15).
- **CI3.** El objeto son servicios con arquitectura de microservicios, definidos como grafo dirigido acíclico de funciones (microservicios) con flujos de datos, citando la definición de Lewis y Fowler (PDF p. 2). No hay un sistema de microservicios implementado ni un benchmark: el servicio evaluado es una cadena sintética de cuatro funciones con tamaños en MI y flujos en MB (tabla 3, PDF p. 6), ilustrada con una aplicación de realidad mixta (PDF p. 6). Se cumple en el sentido de que el modelo es explícitamente de microservicios y no una mención.
- **CI4.** Primera rama: «una métrica para estimar su valor a nivel de servicio o contenedor». El paper formula dos métricas de energía, global (*overall*) y marginal, para la ejecución de una instancia de función, y las agrega por petición (ec. 5–8, PDF p. 3–4). Primera contribución declarada: «We formulate two energy metrics leading to two energy-centric placement strategies» (PDF p. 1). La instancia de función es la unidad de despliegue; el software lo provee, por ejemplo, un contenedor dedicado (PDF p. 2).
- **CI5.** 2025 (lista maestra; sello de arXiv de marzo de 2025, PDF p. 1).
- **CE1.** No aplica: texto completo con método y evaluación (PDF p. 2–11).
- **CE2.** No aplica: no es solo infraestructura física; la decisión es de software (qué instancia ejecuta cada función de una petición, PDF p. 1–2).
- **CE3.** No aplica: no hay dominio de aplicación que domine. La infraestructura es un edge genérico con la topología de Abilene, escalada a un barrio de una ciudad (PDF p. 6); la realidad mixta es solo un ejemplo del servicio (PDF p. 6).
- **CE4.** Caso de frontera. A favor de excluir: el problema es la colocación de peticiones en una infraestructura edge (palabras clave «edge/fog computing», PDF p. 1). El paper no toma ninguna decisión sobre el diseño del microservicio: cuántas instancias desplegar y dónde «is out of the scope of this paper» (PDF p. 6; también PDF p. 1), y la cadena de funciones está fija (tabla 3, PDF p. 6). En contra, y es lo que decide: el aporte declarado es la métrica, no un algoritmo de colocación. El título habla de «Energy Metrics»; la pregunta es «whether the choice of energy metric results in different placement decisions» (PDF p. 1). La formulación TPP/ILP se presenta «As an aid in this investigation» (PDF p. 1) y se resuelve «as a tool to study the effect of different metrics» (PDF p. 11); para la práctica remiten a heurísticas (PDF p. 11). Por eso CE4, que excluye estudios cuyo aporte es placement, scheduling u orquestación, no se aplica: el estudio entra por la rama métrica de CI4. La colocación queda como contexto operacional. Esta decisión no se extiende sin más a otros estudios de colocación en edge del lote 3, cuyo aporte sea el algoritmo.
- **CE5.** No aplica: no es un mecanismo de seguridad.
- **CE6.** No aplica: la energía es el único objetivo de optimización (PDF p. 1, 3, 5).
- **CE7.** No aplica: no hay otro reporte del mismo estudio en el corpus. El artefacto en Zenodo (ref. [24], PDF p. 12) no es un estudio.

| Campo | Registro |
|---|---|
| Clave y DOI | `2PLYRDJJ`; 10.1145/3676151.3719380 (lista maestra y cribado WA06). La copia leída es arXiv:2503.09450v1 y no imprime ese DOI (PDF p. 1). Artefacto: Zenodo 10.5281/zenodo.14646315 (ref. [24], PDF p. 12) y repositorio GitLab de Linköping (nota 2, PDF p. 7). Financiación: CUGS y ELLIIT (PDF p. 11). |
| Atributo verde | Nombre del paper: *energy consumption*, en dos variantes métricas, *overall energy* y *marginal energy* (PDF p. 1, 3–4). También «energy-centric», «energy footprint of placement decisions» (PDF p. 3), «energy-efficient placement» (PDF p. 4) y «energy-saving microservice request placement decisions» (PDF p. 11). No lo define como atributo de calidad ni lo mapea a una taxonomía. Puede anclarse a consumo energético. Carbono, *greenability*, SCI: no reportados. |
| Métrica, unidad, fuente | Señal: energía en J por instancia de función y por petición. Enlace: E = P^IDLE·λ + P^DYN·λ (ec. 4, PDF p. 3). Dispositivo: E_φ = P^IDLE·λ_φ + P^DYN(u_φ)·λ_φ (ec. 5, PDF p. 3), con potencia dinámica lineal por tramos según Ahvar et al. y sus mediciones del servidor Parasilo (PDF p. 3; fig. 2, PDF p. 8). Global: E^O_φ = E_φ (ec. 6, PDF p. 4). Marginal: E^M_φ = E^O_φ si u_v = 0; P^DYN_v(u_φ − u_v)·λ_φ en otro caso (ec. 7, PDF p. 4). Petición: suma de transmisión y ejecución (ec. 8, PDF p. 4). Parámetros: 98 W en reposo, 143 W de potencia dinámica a plena carga, 16 núcleos, 500 MI/ms; enlace 1 W en reposo, 9 W dinámica, 500 MB/ms (tabla 2, PDF p. 6). Fuente: modelo analítico en simulación con ILP (Gurobi 11.0.3, PDF p. 7). «The energy values are taken from the measurements performed by Ahvar et al. [1]» (PDF p. 6): la única medición es la del trabajo citado. El paper llama a sus valores *metrics*, calculados con *energy models* en *simulations* (PDF p. 1, 3). No los llama *measurement* ni *estimation*. La potencia en reposo imputada es la del dispositivo completo, como peor caso; el reparto entre instancias queda fuera de alcance (PDF p. 3). |
| Clase | Mixta: medición y operacional. Medición: el aporte declarado es la definición y comparación de dos métricas de energía (PDF p. 1, 3–4). Operacional: cada métrica se asocia a una estrategia de colocación de peticiones sobre instancias ya desplegadas (PDF p. 3–4). No es arquitectónica: no cambia el diseño del servicio. No es plataforma: cómo se obtiene el estado del sistema queda fuera de alcance (PDF p. 2, 6). |
| Condición de activación | Vaga. El paper identifica cuándo la elección de métrica cambia la colocación, sin umbral de regla. Con la misma carga en todos los dispositivos, ambas métricas dan la misma colocación (fig. 3a, PDF p. 8–9). Con más heterogeneidad (σ de 10 a 30) y con más instancias por función (2, 4, 6), crecen las diferencias (PDF p. 8–9). La proporción de colocaciones distintas va de 0 % a 70 % según el nivel de carga (PDF p. 7). Una estrategia de dos niveles que combine ambas métricas «based on the current system state» es trabajo futuro (PDF p. 11). |
| Táctica y trade-off | Cambio propuesto: colocación de peticiones centrada en energía, con el plazo como restricción y la energía como único objetivo (PDF p. 1, 3, 5). Estrategia global: elegir los dispositivos de menor consumo total; en la práctica, más lejanos y menos cargados (PDF p. 3–4, 7). Estrategia marginal: favorecer la consolidación, «to avoid putting load on a device which is currently idle»; en la práctica, dispositivos más cargados y más cercanos (PDF p. 4, 7, 9). Costos reconocidos. Cada métrica empeora la otra: en una ejecución, 2240 J frente a 2289 J de energía global y 906 J frente a 850 J de marginal (tabla 5, PDF p. 8; texto, PDF p. 7). Tiempos de compleción próximos salvo con carga > 80 % (PDF p. 9). Delegar en otros dispositivos «has a cost in terms of networking, which also translates into energy consumption» (PDF p. 10). Resolver el ILP en línea «is not feasible as it takes too long to execute» frente al plazo de 100 ms (PDF p. 11). Con σ = 30, más colocaciones no factibles a carga alta (PDF p. 8). Un J o un porcentaje del paper no es un resultado de esta tesis. |
| Evidencia | Simulación con ILP. Topología de Abilene escalada; dispositivos y enlaces homogéneos (PDF p. 6). Servicio de 4 funciones (F1 20 MI, F2 200 MI, F3 200 MI, F4 20 MI), 5 flujos (250, 500, 750, 500, 250 MB) y plazo de 100 ms (tabla 3, PDF p. 6). Doce tipos de grupo, 40 ejecuciones por grupo y 10 560 ejecuciones en total (tabla 4, PDF p. 7–8). Portátil Surface Laptop 5, i7-1265U, 16 GB (PDF p. 7). Sin sistema real ni benchmark. Páginas PDF 1–15 leídas. |
| Limitación declarada | No hay sección de amenazas. Las limitaciones están dispersas: ver bloque abajo (PDF p. 1–3, 6, 8–11). |
| Sirve a | Límite de medición: hay que declarar qué energía se reporta. La métrica global incluye la potencia en reposo del dispositivo; la marginal solo el incremento, salvo cuando se activa un dispositivo sin uso; y la imputación del reposo a una instancia es un peor caso sin reparto (PDF p. 3–4). Capa operacional: colocación de peticiones y consolidación. Taxonomía: *energy consumption* sin anclar. No alimenta una regla de refactorización. |

## Evidencia (citas breves, páginas del PDF)

1. Objeto. «we investigate energy-centric request placement for services that use the microservice architecture, and specifically whether using different energy metrics for optimization leads to different placement strategies» (PDF p. 1).

2. Alcance. «for a given set of function instances already deployed in the edge infrastructure, which one(s) to select for executing a particular request». Desplegar instancias y cuántas «are related placement problems which are tackled by other works» (PDF p. 1). «where to place them and how many of them should be placed is out of the scope of this paper» (PDF p. 6).

3. Papel del ILP. «As an aid in this investigation, we formulate the microservice request placement problem as an instance of the Traveling Purchaser Problem (TPP)» (PDF p. 1). «solve the corresponding ILP as a tool to study the effect of different metrics» (PDF p. 11).

4. Contribuciones. Dos métricas que llevan a dos estrategias; formulación TPP/ILP con ambas como objetivo; análisis del efecto de las métricas bajo carga y otros parámetros (PDF p. 1–2).

5. Modelo de energía. Parte estática (reposo) y dinámica (procesar o transmitir), siguiendo a Baccarelli et al. y Ahvar et al. (PDF p. 3). «P^IDLE_v is the idle power of the *full* edge device. This corresponds to the worst case where only one function instance is deployed»; el reparto por *energy apportionment* queda fuera de alcance (PDF p. 3).

6. Definición de las métricas. Global: «how much the device will consume after placing the execution of f on top of what it is already executing». Marginal: «how much additional energy does the execution of function f consumes on the device» (PDF p. 3). Ec. 7: E^M_φ = E^O_φ si u_v = 0 (PDF p. 4). «if the static energy consumption represents an important part of the energy consumption, then an energy-efficient placement should favor the devices already in use instead of turning on new ones» (PDF p. 4).

7. Estrategias asociadas. Global: «inline with traditionally used energy consumption metrics». Marginal: «to favor load consolidation». «Load consolidation makes it possible to gather the load on a few devices and switch off the other ones» (PDF p. 4).

8. Parámetros. Tabla 2: 500 MI/ms, 16 núcleos, 98 W en reposo, 143 W de potencia dinámica a plena carga, 500 MB/ms, enlace 1 W / 9 W. Tabla 3: plazo de 100 ms, F1–F4 de 20/200/200/20 MI, flujos de 250/500/750/500/250 MB (PDF p. 6, verificadas sobre imagen). Valores de energía «taken from the measurements performed by Ahvar et al. [1]» (PDF p. 6).

9. Estado del sistema. Cómo se obtiene la información de dispositivos y enlaces «is out of the scope of this paper» (PDF p. 2). Cómo se obtiene y actualiza, «and how accurate it is», también (PDF p. 6).

10. Evaluación. Grupos de 40 ejecuciones; 12 tipos de grupo; «In total there are 10560 runs executed»; Gurobi 11.0.3; código en GitLab y artefacto en Zenodo (PDF p. 6–7).

11. Ejecución analizada (carga del 50 %, ejecución 12). Global 2,2 % menos de energía global (−49 J); marginal 6,6 % menos de energía marginal (−56 J); solo cambia la colocación de F2 (PDF p. 7). Tabla 5: 92 ms frente a 90 ms; 2240 J frente a 2289 J; 906 J frente a 850 J; tiempo del solver 220 ms frente a 70 ms (PDF p. 8).

12. Heterogeneidad. Con carga fija igual en todos los dispositivos, «the placement will always be the same». Con σ = 30 hay más colocaciones distintas y más no factibles a carga alta (PDF p. 8; fig. 3, PDF p. 9).

13. Disponibilidad de instancias. Tabla 6, percentiles 10 y 90 de la diferencia relativa cuando las colocaciones difieren. Global: 0,3–6,4 % (2 instancias), 0,1–12,0 % (4), 0,3–27,6 % (6). Marginal: 0,6–56,9 %, 0,5–65,0 %, 1,9–106,8 % (PDF p. 9, verificada sobre imagen). Con dispositivo de inicio aleatorio, tabla 7: global hasta 53,8 % y marginal hasta 180,9 % en el percentil 90 con 6 instancias (PDF p. 12).

14. Decisiones. La marginal elige dispositivos con mayor utilización previa (fig. 5, PDF p. 9–10). Tiempos de compleción próximos salvo con carga > 80 %; que la marginal favorezca dispositivos cercanos «needs to be investigated further» (PDF p. 9).

15. Co-ubicación completa. Cuando el dispositivo de inicio puede ejecutar todo, la mayoría de colocaciones coinciden. Con utilización 0 del dispositivo de inicio, la marginal ejecuta en otros dispositivos para no empezar a usarlo; eso tiene un costo de red que también es energía (PDF p. 10).

16. Conclusión. «optimizing using the two proposed energy metrics does lead to the envisioned placement strategies»; «Higher heterogeneity in the system load and number of available function instances are factors leading to different placement decisions» (PDF p. 11).

## Limitación declarada (el paper)

- No hay sección de amenazas a la validez.
- Obtención del estado del sistema, frecuencia y exactitud: fuera de alcance (PDF p. 2, 6).
- Potencia en reposo: se imputa la del dispositivo completo como peor caso; el reparto entre instancias queda fuera de alcance (PDF p. 3).
- Número y ubicación de las instancias de función: fuera de alcance (PDF p. 1, 6).
- Dispositivos y enlaces con las mismas características y el mismo perfil de energía (PDF p. 6).
- Desde §6.2, la utilización de enlaces es del 0 % y el estudio se centra en factores de los dispositivos (PDF p. 8).
- Pequeña escala para resolver de forma óptima. En la práctica, el ILP no es viable por el tiempo del solver frente al plazo de 100 ms; proponen heurísticas como tabú o colonia de hormigas (PDF p. 11).
- Que la marginal favorezca dispositivos cercanos requiere más investigación (PDF p. 9).
- Trabajo futuro: estrategia de dos niveles según el estado del sistema y estrategias rápidas de decisión (PDF p. 11).

## Campos o subcampos no reportados

- Medición propia de energía o potencia: no reportada (los parámetros proceden de Ahvar et al.).
- Herramienta de medición (RAPL, Kepler, medidor físico): no reportada.
- Energía por contenedor observada en ejecución: no reportada (la instancia de función es una entidad del modelo).
- Reparto de la potencia en reposo entre instancias: no reportado (fuera de alcance).
- Sistema de microservicios real o benchmark: no reportado.
- Número de nodos de la topología de Abilene: no impreso en el texto.
- Carbono, SCI, intensidad de carbono: no reportados.
- Táctica de diseño del microservicio (fusión, división, cambio de comunicación): no reportada.
- Umbral observable que active una estrategia u otra: no reportado (trabajo futuro, PDF p. 11).
- Validación en un sistema desplegado: no reportada.
- Revisión por pares, sede y DOI de la versión publicada: no impresos en la copia de arXiv.
- Correspondencia de páginas y contenido con la versión de ICPE: no verificada.

Un J o un porcentaje de este paper no es un resultado de la tesis. Las métricas global y marginal son definiciones de un modelo simulado. La colocación de peticiones es capa operacional y no se convierte en regla de refactorización.
