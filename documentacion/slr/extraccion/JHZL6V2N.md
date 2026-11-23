# Fila de extracción · `JHZL6V2N`

**Estado:** admitida por la dirección. Contrastados 150 W de RAPL frente a 250 W del vatímetro. El energy gate no tiene umbral. El abstract dice que los microservicios pueden bajar la energía y no lo evalúa. Es plataforma y límite de medición, no una regla.

**Paper:** Lange. *ENeRgy sustaInability COding, a practical use case.* APSEC 2024 (portada HAL).  
**PDF local:** `/home/chris/Zotero/storage/2X7TH86E/JHZL6V2N.pdf` (10 páginas; 1059587 bytes). PDF p. 1 = portada HAL (A4). El cuerpo ocupa PDF p. 2–10 (letter). Las citas usan la página del PDF, verificada con `pdftotext -f N -l N`. Folios IEEE del proceedings: no verificables (esta copia no los imprime). No se usó la web. No se infiere lo que el paper no escribe.

Fuente de la fila: `documentacion/slr/protocoloExtraccion.md`.

| Campo | Registro |
|---|---|
| Clave y DOI | `JHZL6V2N`. DOI 10.1109/APSEC65559.2024.00050 (tarea / lista maestra). El PDF no imprime ese DOI. La portada HAL imprime `⟨hal-04925890⟩` y «APSEC 2024 - 31th Asia-Pacific Software Engineering Conference, Dec 2024, Chongqing, China» (PDF p. 1). El cuerpo no vuelve a imprimir DOI ni HAL Id. |
| Atributo verde | El paper nombra *Green Computing* (index terms; PDF p. 2), *energy consumption*, *energy footprint*, *energy efficiency* y *energy usage*. El acrónimo ENRICO es «ENeRgy sustaInability COding» (PDF p. 2 y 4). Puede anclarse a eficiencia energética / consumo energético. No define un atributo de calidad verde ni lo mapea a una taxonomía. Greenability, SCI, intensidad de carbono medida, agua: no reportado. PUE aparece como contexto de centros de datos ajenos (PDF p. 2), no como métrica del experimento. Citas: Index Terms: «Green Computing, CI/CD, Energy, Code Analysis» (PDF p. 2); «evaluating the energy consumption of each feature» (PDF p. 2); «reduce the energy footprint» (PDF p. 2). |
| Métrica, unidad, fuente | Dos señales en el mismo nodo de cómputo: RAPL (CPU) y wattmeter físico (sistema). El paper llama *estimated measurements* a RAPL y *physical measurements* / *measure* al wattmeter (PDF p. 8–9). Wattmeter: enchufe inteligente, chip BL0942 + ESP8266, MQTT; «Voltage (V), Power (W), and Energy (kWh)»; muestreo «every 500 ms» (PDF p. 5). RAPL: «special CPU instructions» en el runner de Gitlab (PDF p. 4); «RAPL only estimates the power of the CPU» (PDF p. 8). Telegraf cada segundo hacia InfluxDB; también CPU, memoria, disco y red (PDF p. 4–5). Cómputo de un test: extrae datos entre tags start/stop; «tests are executed three times» (PDF p. 4). Unidades impresas en figuras: potencia `Power (w)` / `Power(w)` / `W pic` (Fig. 6, 9, 11; PDF p. 7–8); energía `Energy (w/h)` (Fig. 5; PDF p. 6) y `Watt/hour` (Fig. 10; PDF p. 8). El paper no define `w/h` ni la ventana de integración de esas figuras. Julios, SCI, carbono, agua, energía por petición o por contenedor: no reportado. Scaphandre y Greenspector aparecen en related work (PDF p. 3), no como instrumento del caso. Cifras de las barras de Fig. 4–10: no están en la capa de texto. |
| Clase | Plataforma. El aporte es ENRICO: un paso CI/CD (Gitlab) que mide energía de tests en un nodo dedicado y devuelve el resultado como comentario de merge request (PDF p. 2 y 4). El N-body es «a practical use case» / «a specific use case» de esa plataforma (PDF p. 2 y 9), no una revisión sistemática (la Sección II es related work). No entrega un catálogo de reglas. La frase «The ENRCIO platform is based on a microservices architecture» describe la herramienta (nodos de test + Telegraf; PDF p. 4), no el sujeto del experimento. |
| Condición de activación | Vaga. Nombra *energy gate*: «enforces a quality policy based on energy by answering one question: does my project not consume more resources?» (PDF p. 5) y *energy code smell* en merge/pull request (PDF p. 5). No hay umbral numérico, unidad, catálogo de smells ni disparo observado en el N-body. Los parámetros del experimento (100 pasos; 10 000 o 100 000 partículas; 1–48 hilos; tres repeticiones) no son condición de una táctica. Sonar queda en trabajo futuro (PDF p. 9). |
| Táctica y trade-off | Cambio propuesto: añadir un paso CI/CD de medición energética y comparar implementaciones (estructuras de datos Python, lenguaje, flags GCC, hilos, compilador nativo Java). El abstract afirma que «transitioning from a monolith to microservices can reduce energy consumption» (PDF p. 2); la introducción afirma lo contrario: «Using modern architecture like microservices, for instance, can increase the energy footprint» (PDF p. 2). Ninguna de las dos se evalúa: el caso es un N-body, no una migración. Costo que el paper reconoce: NumPy baja tiempo y energía total pero sube el pico de potencia (PDF p. 6); C es más rápido, Java nativo tiene menor pico, «running the code in JAVA is more efficient» en energía (PDF p. 7); SIMD se omite «to avoid adding complexity» (PDF p. 7); cambiar de framework «can be complex» (PDF p. 2); Javascript se abandona por lentitud y paralelismo complejo (PDF p. 8); hay que integrar «cognitive complexity» al elegir lenguaje (PDF p. 8). Una táctica operacional no se convierte en regla de refactorización. Un vatio o un `w/h` del paper no es un resultado de esta tesis. |
| Evidencia | Citas y páginas abajo. PDF p. 1–10 verificadas. Fig. 4–10 son gráficos: valores exactos de barras no verificables en la capa de texto. Table I (PDF p. 8) es *speedup*, no energía. |
| Limitación declarada | No hay sección de amenazas. El paper declara alcance inicial, Gitlab solamente, RAPL vs wattmeter y trabajo futuro. Ver bloque. |
| Sirve a | Capa operacional (paso CI/CD, tags, energy gate, comentario en Gitlab). Límite de medición (RAPL estima CPU y no corre en ARM; wattmeter mide el enchufe del nodo, GPUs incluidas; 150 W vs 250 W; unidad `w/h` indefinida). Taxonomía (*Green Computing*, *energy efficiency*, nombre *energy code smell* sin catálogo). No a regla de refactorización. |

## Evidencia (citas breves, páginas del PDF)

1. Objeto. «This paper introduces a use case of our energy analysis platform, named ENRICO (for ENeRgy sustaInability COding), which aims to analyze and provide feedback on the development process by evaluating the energy consumption of each feature.» (PDF p. 2). «This platform adds a step in the continuous integration and continuous development process (CI/CD).» (PDF p. 2).

2. Recomendaciones que el paper nombra, no el experimento. «These recommendations can pertain to code, frameworks, or languages. Sometimes, changing the application architecture and transitioning from a monolith to microservices can reduce energy consumption.» (PDF p. 2). En la introducción: «Using modern architecture like microservices, for instance, can increase the energy footprint of an application.» (PDF p. 2). Las dos frases se registran; no se reconcilian.

3. Medición de sistema frente a CPU. «Compare to existing methods which are focus on evaluating CPU energy, ENRICO measures the energy consumption of the whole system.» (PDF p. 3). RAPL: «these metrics are only available on Intel or AMD CPUs and cannot be used on ARM CPUs» (PDF p. 3).

4. Plataforma. «To avoid perturbation in the production environment, we monitor the energy in the development phase: these measurements are performed when unit tests are running (in the CI/CD process).» (PDF p. 4). Nodo con Gitlab runner, «monitored using RAPL and a physical wattmeter» (PDF p. 4). Wattmeter → MQTT/Mosquitto → Telegraf → InfluxDB (PDF p. 4). «The ENRCIO platform is based on a microservices architecture.» Datos «every second» (PDF p. 4). «only integrated with Gitlab» (PDF p. 4). Tests «executed three times»; energía «using RAPL data and wattmeter data»; resultado «sent to Gitlab as a comment» (PDF p. 4). «The energy is evaluated on the development of the same branch.» (PDF p. 4).

5. Energy smell y energy gate. «ENRICO introduce a new concept called "energy code smell" that identifies any potential energy-related issues introduced by the new code.» Análisis «during a merge request or a pull request» (PDF p. 5). «ENRICO also integrate an "energy gate" which enforces a quality policy based on energy by answering one question: does my project not consume more resources?» (PDF p. 5). Fig. 2–3 son Fibonacci en Python para mostrar el pipeline (PDF p. 5), no el N-body.

6. Banco. Cómputo: Intel Core i9-10920X @ 3.50 GHz, 12 núcleos / 24 hilos, 128 GB RAM, Debian 12, Docker 20.10.24, 500 GB NVMe, «3 Nvidia GPUs: RTX 4060 TI» (PDF p. 5). Métricas: «HP EliteDesk 800 G2» con el mismo i9-10920X, 64 GB RAM, 4 TB NVMe (PDF p. 5). Enchufe BL0942, V / W / kWh, 500 ms, MQTT (PDF p. 5). InfluxDB con retention `"none"` (PDF p. 5).

7. Caso N-body. Complejidad `O(n²)`, CPU-intensivo (PDF p. 6). Python: 100 pasos, 10 000 partículas (PDF p. 6). Cinco estructuras: V1.0, V1.1, V1.2, V1.3, V2.0 NumPy (PDF p. 6). «Python V1.1 improves performance slightly compared to Python V1.0. However, versions 1.2 and 1.3 significantly degrade the performance» (PDF p. 6). NumPy: «the execution time was reduced, but the power required to run the model was found to be more significant»; «The overall energy used is lower, and the time is also reduced, but the power peak is the most significant.» (PDF p. 6). Fig. 4 tiempo, Fig. 5 «Energy (w/h)», Fig. 6 pico de potencia (PDF p. 6–7). Valores de esas barras: no están en la capa de texto.

8. Lenguajes. Sin SIMD y sin paralelismo en la primera comparación (PDF p. 6). «The C version proves to be the fastest solution when using the correct compilation option (O2 in this case). The O3 version can potentially be faster, but the number of particles is too low» (PDF p. 7). «Javascript outperforms Python with numpy» a 10 000 partículas (PDF p. 7). SIMD omitido «to avoid adding complexity» (PDF p. 7).

9. Paralelismo C / Java / Java native. 100 pasos, 100 000 partículas; C con `-O3`; hilos 1, 2, 4, 8, 12, 16, 24, 30, 48 (PDF p. 7). «At 12 threads a ceiling have been reach» (PDF p. 7). Java native frente a C: «an average factor of 1.95 with a standard deviation of 0.02» en tiempo; «the Java native version is approximately twice as slow» (PDF p. 7). «the maximum power required for execution favors the Java native version» (PDF p. 7). «analyzing the energy required reveals that running the code in JAVA is more efficient (Figure 10)» (PDF p. 7). Criterio que el paper escribe: pico → Java native; tiempo → C; «readability and ease of maintenance» → Java (PDF p. 7).

10. Table I, *Speedup of C, Java and Java native* (PDF p. 8). No es energía. C Speedup: 1 → 1.00; 2 → 1.95; 4 → 3.89; 8 → 7.79; 12 → 11.30; 16 → 11.46; 24 → 11.46; 30 → 11.72; 48 → 11.68. Java Native Speedup C: 1 → 0.51; 12 → 5.77; 24–48 → 6.06.

11. RAPL frente a wattmeter, solo C. «the simulated measurements are not very accurate, especially as the number of threads increases. The difference between RAPL and the wattmeter becomes more significant with a higher number of threads.» (PDF p. 8). «Based on TDP (Thermal Design Power) of the processor, the theoretical value is 165W. The RAPL has a maximum value of 150W, while the wattmeter has a maximum value of 250W.» (PDF p. 8). «The wattmeter measures more power because it collects power from the entire system (This server is equipped of 3 GPUs), whereas RAPL only estimates the power of the CPU.» (PDF p. 8).

12. Cierre. «This paper shows the advantages of using Java or C compared to Python or Javascript based on the power consumption metric.» (PDF p. 9). «This paper shows the difference between physical measurements and estimated measurements (using RAPL).» (PDF p. 9). «For this specific kind of application, in most cases, the C implementation is the most suitable» según picos, complejidad y tiempo (PDF p. 9).

13. Fibonacci (Fig. 2–3) y Listing 1 son demostración de pipeline, no Table I. El N-body no es una aplicación de microservicios.

## Limitación declarada (el paper)

- Alcance: «This work is an initial phase of ENRICO» (PDF p. 9). «For this initial version, it is necessary to specify the end of the test» (PDF p. 4).
- Integración: «only integrated with Gitlab»; GitHub y Bitbucket quedan en «future works» (PDF p. 4).
- RAPL: no en ARM (PDF p. 3); estima solo CPU; diverge del wattmeter al subir hilos (PDF p. 8). Wattmeter incluye las 3 GPU del servidor (PDF p. 8).
- GPU como métrica de ENRICO: trabajo futuro (PDF p. 8–9). «ENRCIO will be able to estimate the power of each component with greater accuracy by employing memory-intensive algorithms and network-intensive computations» (PDF p. 8): no ejecutado.
- Sonar / *energy code smell* operativo: «ENRICO will integrate code smells from Sonar» (PDF p. 9). No hay catálogo en este paper.
- Modelo teórico «that estimates the overall system consumption based on code and RAPL metrics»: plan futuro (PDF p. 9).
- Javascript abandonado (PDF p. 8). SIMD no usado (PDF p. 7). O2 vs O3: partículas insuficientes (PDF p. 7).
- Amenazas a la validez, réplicas del N-body más allá de las tres corridas del CI, marca comercial del enchufe distinta de BL0942, definición de `w/h`: no reportado.

## Campos o subcampos no reportados

- DOI IEEE `10.1109/APSEC65559.2024.00050` impreso en el PDF.
- Folios del proceedings APSEC.
- Valores numéricos de las barras de Fig. 4–10 (solo ejes y captions en la capa de texto).
- Definición de la unidad `w/h` / `Watt/hour` y su relación con el `kWh` del enchufe.
- Greenability, SCI, intensidad de carbono, emisiones medidas y uso de agua.
- Energía por petición, por contenedor o por microservicio de una aplicación (el caso es N-body).
- Evaluación del paso monolito → microservicios (solo se nombra, con signo opuesto en abstract e introducción).
- Catálogo de *energy code smell*, umbral numérico de la *energy gate*, integración Sonar.
- Condición de activación explícita (métrica + umbral → táctica).
- Táctica de refactorización con nombre propio evaluada por los autores.
- Sección de amenazas a la validez.
- RAPL en ARM; NVML / métrica GPU en este experimento.
- Scaphandre o Greenspector como instrumento del caso (solo related work, PDF p. 3).

Un vatio, un `w/h` o un speedup de Table I no es un resultado de esta tesis. El paso CI/CD, la *energy gate* y el cambio de lenguaje no se copian como regla de refactorización.
