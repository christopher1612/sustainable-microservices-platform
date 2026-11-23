# Fila de extracción · `LPH2JHA6`

**Estado:** admitida el 2026-10-18. Contrastados 461 J (13 %) y la frase de estimación por software. No es una regla de merge o split.

**Paper:** Zhao, De Matteis y Bogner, 2025. *How Does Microservice Granularity Impact Energy Consumption and Performance? A Controlled Experiment.*  
**PDF local:** `/home/chris/Zotero/storage/W4PNICZC/LPH2JHA6.pdf` (12 páginas; capa de texto leída con `pdftotext`). Las páginas citadas son las del PDF (coinciden con el pie 2–12). No se usó la web. No se infiere lo que el paper no escribe.

Fuente de la fila: `documentacion/slr/protocoloExtraccion.md`.

| Campo | Registro |
|---|---|
| Clave y DOI | `LPH2JHA6`; 10.1109/ICSA65012.2025.00018 |
| Atributo verde | Nombre del paper: *energy consumption*, tratado como quality attribute junto a *performance*. Puede anclarse a consumo energético. Greenability, carbon intensity, software carbon u otro atributo verde: no reportado. |
| Métrica, unidad, fuente | Señal energética: consumo del sistema *E* en julios (J), a partir de la potencia media *P* en vatios (W) con *E = P × Δt* (PDF p. 5). Herramienta: PowerStat sobre Intel RAPL (CPU y DRAM), en la máquina del experimento, no por servicio ni por contenedor (PDF p. 5 y 10). Table III llama a la energía «Measured with Powerstat» (PDF p. 4). En amenazas el paper la reclasifica: «software-based estimation tools rather than precise measurements» (PDF p. 10). Tiempo de respuesta en ms con Locust: no es métrica verde. WSIC (operaciones de interfaz, peso 1) guía la granularidad, no mide energía (PDF p. 3–4). |
| Clase | Medición. El aporte es un experimento controlado sobre un factor de diseño (granularidad). No propone plataforma ni catálogo de reglas. |
| Condición de activación | Vaga. Nombran escala del sistema, frecuencia de peticiones y ausencia de scaling horizontal como contexto de los takeaways (PDF p. 9–10). No dan un umbral de activación de regla. |
| Táctica y trade-off | Táctica nombrada como patrón o regla de refactorización: no reportada. El tratamiento experimental es crear tres niveles «by merging or splitting services (coarse, medium, and fine)» (PDF p. 1). El paper resume: más servicios, más energía; una descomposición sobrecargada puede gastar más que una fine-grained (PDF p. 9 y 11). Costo reconocido: «we did not identify substantial trade-offs between energy consumption and response time» sin scaling horizontal (PDF p. 9); un trade-off con réplicas «was out of scope for this study» (PDF p. 10). |
| Evidencia | Experimento controlado, 2 sistemas × 3 granularidades × 5 frecuencias, 10 repeticiones × 3 corridas (PDF p. 4). Citas y páginas abajo. |
| Limitación declarada | Ver bloque de amenazas (PDF p. 10–11). |
| Sirve a | Límite de medición (RAPL/Powerstat como estimación a nivel de máquina). Taxonomía del atributo *energy consumption* ligado a granularidad. No a regla. No a capa operacional. |

## Evidencia (citas breves, páginas del PDF)

1. Objetivo. «We therefore aim to analyze the relationship between microservice granularity and two critical QAs in microservice-based systems: energy consumption and performance.» (PDF p. 1)

2. Tratamiento. «For each system, we created three levels of granularity by merging or splitting services (coarse, medium, and fine) and then exposed them to five levels of request frequency.» (PDF p. 1)

3. Resultado de energía y latencia en el sistema grande. «in the large system, fine granularity consumed on average 461 J more energy (13%) and added 5.2 ms to response time (14%) compared to coarse granularity» (PDF p. 1). En el cuerpo, Train Ticket: coarse 3.53 kJ, medium 4.48 kJ, fine 3.99 kJ (PDF p. 6). Pet Clinic: 3.25 kJ (coarse) a 3.38 kJ (fine), «an increase of 4%» (PDF p. 6).

4. Carga. «moving from 40 to 400 requests / s resulting in 651 J higher energy consumption (23%) and 41.2 ms longer response times (98%)» (PDF p. 1). Regresión: `is_req_400` 650.94 J y 41.18 ms (PDF p. 8).

5. Sistemas y niveles. Train Ticket original: 40 servicios; Pet Clinic: 4. Ajustados: Train Ticket 40 / 20 / 10; Pet Clinic 4 / 2 / 1. Fine 5–8 operaciones, medium 8–15, coarse 15–31 por servicio, vía WSIC (PDF p. 3–4, Tablas I–II).

6. Medición. «dependent variables are energy consumption of the system in joules (J) and response time in milliseconds (ms)» (PDF p. 4). «We used PowerStat to measure the energy consumption of the machine using the Intel RAPL (Running Average Power Limit) interface» (PDF p. 5). «PowerStat outputs the average power P measured in watts (W) during a period Δt. We then calculated the energy consumption E in J using the formula E = P × Δt.» (PDF p. 5). Carga con Locust; frecuencias 40, 120, 200, 320 y 400 requests/s; techo porque Train Ticket fallaba sobre 400 (PDF p. 4). Infraestructura: Green Lab VU Amsterdam, Intel Xeon Silver 4208, Docker Compose (PDF p. 5).

7. Takeaways y trade-off. «In general, allocating the same functionality over more services will consume more energy.» «But: bad decompositions with overloaded services can consume more energy than fine-grained ones.» «Without horizontal scaling, energy consumption and response time are not in a trade-off relation.» (PDF p. 9). «we did not identify substantial trade-offs between energy consumption and response time, i.e., reducing energy consumption via fewer services did not automatically lead to significantly increased response times.» (PDF p. 9)

8. Conclusión. «granularity significantly impacts energy consumption, with more services generally meaning higher energy use.» «this pattern could be broken through suboptimal service decomposition with overloaded individual services» (PDF p. 11).

La apertura de la PDF p. 5 está corrupta en la capa de texto («tis experiment had two primary components…»). Los párrafos de PowerStat, RAPL y Docker Compose de esa misma página sí se leyeron.

## Limitación declarada (el paper)

- Constructo: Powerstat/RAPL «includes both CPU and DRAM power»; PowerTop daba «about 800 J less»; «software-based estimation tools rather than precise measurements and cannot match the accuracy of hardware-based tools like Watts Up Pro»; confían en comparaciones relativas, no en absolutos (PDF p. 10).
- Constructo: WSIC «may not fully capture all aspects of service granularity»; SLOC «could potentially yield different results» (PDF p. 10).
- Interna: corridas no consecutivas variaban; tras apagar el servidor bajaba la energía; mitigaron con tres repeticiones (PDF p. 10).
- Externa: solo dos sistemas open-source de reserva/booking; «may not be fully representative, especially for systems from industry»; otros dominios «might have different architectural needs» (PDF p. 10).
- Externa: Locust «requests are sent by a few simulated users at regular intervals. This does not fully capture the complexity and variability of real-world traffic patterns.» (PDF p. 10)
- Alcance: «horizontal scaling to accommodate much higher request loads, which was out of scope for this study» (PDF p. 10).

## Campos o subcampos no reportados

- Atributo verde distinto de *energy consumption* (carbon intensity, greenability, software carbon): no reportado.
- Energía a nivel de servicio o de contenedor: no reportada (miden la máquina).
- Condición de activación explícita de una regla (umbral observable → refactorización): no reportada.
- Táctica o patrón de refactorización con nombre propio: no reportada.
- Plataforma o herramienta que una la observación en ejecución con una recomendación de diseño: no reportada.
- Trade-off energía–rendimiento con scaling horizontal o réplicas: no reportado (fuera de alcance).
- Medición con instrumento hardware: no reportada.

Un porcentaje de este paper no es un resultado de la tesis. La granularidad aquí es factor experimental, no regla de refactorización.
