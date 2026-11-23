# Fila de extracción · `RPULKEBA`

**Estado:** admitida por la dirección. Contrastados el DOI, PowerStat, ~9 Wh frente a ~14 Wh, y 40 kWh / 23 kg CO₂. El 2,22 kWh de Django no se reconcilia con esas cifras. El sujeto es una API REST, no un sistema de microservicios. RAPL solo aparece en el título de una referencia. No es una regla.

**Paper:** Di Meglio y Starace, 2024. *Evaluating Performance and Resource Consumption of REST Frameworks and Execution Environments: Insights and Guidelines for Developers and Companies.*  
**PDF local:** `/home/chris/Zotero/storage/ZE3FBEB9/RPULKEBA.pdf` (21 páginas; capa de texto leída con `pdftotext -f N -l N`). Folios impresos 161649–161669. Las páginas citadas son las del PDF (1–21). Las celdas de las Tablas 1–6 y los puntos de las Figuras 4–9 no se pueden verificar: la capa de texto solo trae títulos y pies. No se usó la web. No se infiere lo que el paper no escribe.

Fuente de la fila: `documentacion/slr/protocoloExtraccion.md`.

| Campo | Registro |
|---|---|
| Clave y DOI | `RPULKEBA`. DOI 10.1109/ACCESS.2024.3489892, impreso en el PDF (PDF p. 1). |
| Atributo verde | El paper nombra *energy efficiency*, *energy consumption*, *green-computing* / *green computing* y *sustainable computing*. Index terms: «green computing», «sustainable computing» (PDF p. 1). Puede anclarse a eficiencia energética / computación verde. Calcula CO₂ con un factor de red, no lo mide. Greenability, SCI, intensidad de carbono medida u otro atributo verde distinto: no reportado. Citas: «environmental sustainability and from the perspective of green-computing» (PDF p. 2); «improving both energy efficiency and overall performance» (PDF p. 4); «support sustainability» (PDF p. 19). |
| Métrica, unidad, fuente | Señal energética: potencia instantánea de la máquina que hospeda la API, «expressed in Watts […] at 5-second intervals» (PDF p. 7). Agregados: «total energy consumed by the machine in kilowatt-hours (KWh)» y «carbon dioxide (CO2) emissions (in kilos)» horarios y anuales (PDF p. 7). Idle: «Watt-hours (Wh) per hour» (PDF p. 13). Carga: Wh horarios, kWh anuales, PPW y JPO (PDF p. 7 y 13). PPW = «Number of served requests / Energy Consumption (in Wh)»; JPO = «Energy Consumption (in Joules) / Number of served requests» (PDF p. 7). CO₂: «energy consumption in kilowatt-hours and the overall emission factor for electricity production of 480g/kWh» (PDF p. 7). Herramienta: «a tool called PowerStat [56]» (PDF p. 7). El cuerpo llama a esto *measured* / *measured the instantaneous and overtime energy consumption* (PDF p. 7 y 17). No lo llama estimación. El cuerpo no nombra RAPL. El título de [56] sí: «Using the Battery Stats or the Intel RAPL Interface» (PDF p. 21); no se infiere cuál de las dos usó. CPU (%) y RAM (GB) con JMeter PerfMon a 1 s (PDF p. 7). Carga con Apache JMeter (PDF p. 6). Energía por endpoint, servicio, contenedor o petición (salvo JPO agregado): no reportada. Celdas de Table 6: no verificables en capa de texto. |
| Clase | Medición. Benchmark controlado de 12 configuraciones (5 frameworks × entornos tradicionales y emergentes) sobre una API REST industrial. No propone plataforma, catálogo de reglas ni revisión sistemática. Las «guidelines» del título son recomendaciones de selección tecnológica, no un artefacto. |
| Condición de activación | Vaga. Recomiendan Express en Node/Bun si se busca compromiso energía–rendimiento, y Django en PyPy si se prioriza minimizar energía y emisiones (PDF p. 14 y 18). No dan umbral observable (smell, métrica de código, corte numérico) que active una refactorización. |
| Táctica y trade-off | Táctica o patrón de refactorización con nombre propio: no reportada. El tratamiento es instanciar la misma API en Express, Nest, Django, Spring Boot y Micronaut, con Node, Bun, GraalVM, OpenJDK, CPython y PyPy (PDF p. 2 y 5). Costo que el paper reconoce: Bun «improved performance at the expense of less efficient management of computational resources» (PDF p. 18); Django es el de menor energía y el de peor rendimiento (PDF p. 11 y 14); GraalVM empeora Express/Nest frente a Node/Bun y, en Java, a veces gasta menos que OpenJDK (PDF p. 11 y 13); Spring satura memoria (12,5 GB OpenJDK; 15,3 GB GraalVM) (PDF p. 13). Una táctica operacional (réplicas, placement, scaling) no se ensaya. Un kWh o un porcentaje del paper no es un resultado de esta tesis. |
| Evidencia | 12 configuraciones, load + stress + idle, 3 repeticiones (PDF p. 5 y 8). Citas y páginas abajo. Un Wh, un kWh o un kg de CO₂ del paper no es un resultado de esta tesis. |
| Limitación declarada | Amenazas, PDF p. 18–19. Ver bloque. |
| Sirve a | Taxonomía (atributo *energy efficiency* / *green computing* ligado a la pareja framework–runtime). Límite de medición (PowerStat a nivel de máquina, W/Wh/kWh, CO₂ por factor 480 g/kWh, sin contabilidad por endpoint). No a regla. No a capa operacional. |

## Evidencia (citas breves, páginas del PDF)

1. Objeto. «we conducted a comprehensive benchmark study using a prototype REST API application provided by an industry partner […] five different REST API frameworks across three popular programming languages […] twelve distinct configurations.» (PDF p. 1). RQ1: «How do the REST API framework and execution environment affect performance?» RQ2: «How do the REST API framework and execution environment affect computational resources efficiency?» (PDF p. 4). RQ2 incluye «CPU, memory, and energy consumption» (PDF p. 4).

2. SUT. Prototipo industrial: «information system designed to manage sports clubs and sports field bookings» (PDF p. 4). Un API REST con autenticación, no un sistema de microservicios. Persistencia: «PostgreSQL relational database (version 15.1)» y ORM; Docker Compose (PDF p. 5–6). Memoria tope: «up to 16GB of memory» (PDF p. 8).

3. Configuraciones (prosa; Table 2 no está en capa de texto). Express v.4.16.1, Nest v.9.0.0, Django v.4.2.2, Spring Boot v.3.0.0, Micronaut v.3.9.3. Node.js v.19.5.0, GraalVM v.22.3.2 CE, Bun v.1.0, OpenJDK v.17.0, CPython v.3.10, PyPy v.3.9 (PDF p. 5).

4. Carga. Load: 5 grupos, de 10 a 50 usuarios/grupo (pico 250) durante ~10 min (PDF p. 6). Stress: parte de 250 y sube 50/grupo cada minuto hasta TTF medio > 30 s por 60 s o tasa de fallo > 50 % por 10 s (PDF p. 6). Idle: pipeline sin workload, «energy consumption metrics for 10 minutes» (PDF p. 8). Tres repeticiones (PDF p. 8).

5. Infraestructura. API: «12-core AMD Ryzen 9 5900X […] 64 GB of RAM, and a 1 TB SSD» (PDF p. 7). Generador: «Intel(R) Core(TM) i9-9940X CPU, 64 GB of RAM, and a 1 TB SSD» (PDF p. 8). Arranque cuando CPU y memoria caen «between 30% and 40%» (PDF p. 8).

6. Medición energética. «leveraging a tool called PowerStat [56], we also measured the instantaneous and overtime energy consumption of the machine running the REST API.» (PDF p. 7). «The energy consumption expressed in Watts of the machine at 5-second intervals.» (PDF p. 7). «CO2 emissions were calculated based on the energy consumption in kilowatt-hours and the overall emission factor for electricity production of 480g/kWh [57].» (PDF p. 7).

7. Energía en carga (prosa; Table 6 no verificable). «approximately 9 Wh on average during the load test for the most efficient Django-CPython configuration against the 14 Wh on average achieved by the least efficient Micronaut-OpenJDK configuration» (PDF p. 13). Proyección anual: «saving approximately 40 kWh of energy and 23 kg of CO2 emissions per year» (PDF p. 13). Django-CPython y Django-PyPy: «perfect parity […] both with 2.22 kWh» (PDF p. 13); emisiones anuales «identical […] 37.3 kg of CO2» (PDF p. 14). Esa cifra 2,22 kWh no se puede cruzar con las celdas de Table 6 ni con ~9 Wh horarios: se registra, no se reconcilia.

8. Java y JS en kWh/CO₂ (prosa). Micronaut: GraalVM «21% less than OpenJDK (103,7 KWh vs 125,8 KWh)» y «49,8 kg vs 60,4 kg» (PDF p. 13–14). Spring Boot energía: GraalVM «slightly (only 3%) more efficient than OpenJDK (117 KWh vs 120,9 KWh)» (PDF p. 13); CO₂: «GraalVM is slightly better (3%) (58 kg vs 56,2 kg)» (PDF p. 14). Esas dos frases de Spring no ordenan los números igual; se registran, no se elige la conveniente. Express/Nest: GraalVM «7% lower consumption on average than Bun and Node» (PDF p. 13).

9. PPW / JPO (prosa). Micronaut: GraalVM PPW 9246 vs OpenJDK 7923; JPO 0.39 vs 0.45. Spring Boot: OpenJDK PPW 12076 vs GraalVM 11654; JPO 0.30 vs 0.31. Express/Nest GraalVM: PPW «15463, 7566» y JPO «0.23, 0.48». Django: PyPy PPW 8687 y JPO 0.41 frente a CPython 5203 y 0.69 (PDF p. 13).

10. Idle (prosa). Spring Boot GraalVM y OpenJDK «5.3 Wh»; Micronaut GraalVM «5.0 Wh vs 4.4 Wh» OpenJDK; Express GraalVM 4.4 Wh, Node 4.7 Wh, Bun 5.6 Wh; Django «5.2 Wh vs 5.3 Wh». «no substantial difference in energy consumption among the various configurations during idle workloads» (PDF p. 13).

11. CPU / memoria (no verde, contexto del trade-off). Django-CPython / PyPy: CPU media 19.3 % y 20.1 %, «lowest average energy consumption of 8 Watts» (PDF p. 11). Micronaut ~73 % CPU; Spring «saturated the CPU almost immediately […] 99% average CPU load» (PDF p. 11–12). Memoria: Python ~3 GB; Micronaut ~5 GB; Spring-OpenJDK 12.5 GB; Spring-GraalVM 15.3 GB (PDF p. 13).

12. Rendimiento (no verde; Table 4 no verificable). Express-Bun: 2.3 s, throughput 101.16; Express-Node 2.41 s / 96.12; Django-CPython 17.79 s / 12.73, «2% error in requests»; Django-PyPy 10.97 s / 21.23, 19286 vs 11550 requests (PDF p. 9–10). Stress: Express Bun/Node mayor TTF; Django el menor; PyPy «23% improvement over CPython in terms of TTF»; Spring GraalVM «14% improvement in Time-to-Failure» frente a OpenJDK (PDF p. 9–10). Celdas de Table 4 y Table 5: no verificables.

13. Recomendación. «Express on Node/Bun appear to offer the best compromise for overall energy efficiency, environmental impact, and good performance […]. […] Django on PyPy is an excellent choice due to its lower energy consumption and emissions.» (PDF p. 14). Conclusión: «the choice of framework and environment significantly impacts performance and resource usage» (PDF p. 19).

## Limitación declarada (el paper)

- Interna: mismo servidor Linux y Docker; servicios no esenciales desactivados; API «entirely self-contained»; tests solo si CPU/memoria están en rango; repeticiones. Amenaza: «possible presence of programming errors in the REST API implementations»; mitigan con pruebas funcionales automáticas y revisión manual de los dos autores (PDF p. 18).
- Externa: el sujeto «may not be representative of all industrial REST API projects»; workloads sintéticos «may not be able to fully capture the complexity and variability of real-world environments»; resultados «time-sensitive» porque lenguajes, frameworks y runtimes evolucionan (PDF p. 18–19).
- Constructo: no hay subsección con ese nombre. No declaran amenaza sobre PowerStat, RAPL ni el factor 480 g/kWh.
- Trabajo futuro: más lenguajes/frameworks; coste de hosting en nube; «energy consumption at a finer-grained scale» por componente (consultas, request handling, serialización); APIs memory/I/O/CPU-intensive (PDF p. 19–20).

## Campos o subcampos no reportados

- Celdas de las Tablas 1–6 y valores puntuales de las Figuras 4–9 (no están en la capa de texto).
- Atributo verde distinto de *energy efficiency* / *energy consumption* / *green computing* / *sustainable computing* (greenability, SCI, agua, intensidad de carbono medida).
- RAPL, medidor físico de enchufe, o marca/modelo de PowerStat en el cuerpo del método.
- Si PowerStat usó battery stats o RAPL en el Ryzen 9 5900X.
- Cómo convierten W cada 5 s a Wh, kWh y J (fórmula de integración: no reportada).
- Qué columna o ventana es el «2.22 kWh» de Django (PDF p. 13).
- Energía por endpoint, contenedor, servicio o petición (JPO es agregado de máquina).
- Condición de activación explícita de una regla (umbral observable → refactorización).
- Táctica o patrón de refactorización con nombre propio.
- Plataforma que una la observación en ejecución con una recomendación de diseño.
- Scaling horizontal, réplicas o *placement* multi-nodo.
- El sujeto no es un sistema de microservicios; el paper solo nombra microservicios como caso de uso de REST (PDF p. 1).
- El paper no llama estimación a PowerStat.

Un Wh, un kWh, un kg de CO₂ o un porcentaje de este paper no es un resultado de la tesis. La pareja framework–runtime es el tratamiento experimental, no una regla de refactorización.
