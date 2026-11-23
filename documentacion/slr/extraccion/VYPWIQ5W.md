# Extracción a texto completo · `VYPWIQ5W`

**Estado:** admitida. Contrastados en el PDF el medidor físico frente a RAPL, `82` frente a `77 w/h` y el paso de `86` a `80 w/h` (7 %). La unidad `w/h` no está definida. El 7 % no es un resultado de la tesis. El scaling no es una regla.

**Paper:** Berry, Castelltort, Lange, Teriihoania, Tibermacine y Trubiani, 2024. *Is it Worth Migrating a Monolith to Microservices? An Experience Report on Performance, Availability and Energy Usage.*  
**PDF local:** `/home/chris/Zotero/storage/8GRKVKIS/VYPWIQ5W.pdf` (11 páginas; capa de texto leída con `pdftotext`). Las páginas citadas son las del PDF (1–11). El PDF no imprime el DOI IEEE ni folios de proceedings; esas páginas no se pueden verificar en esta copia. No se usó la web. No se infiere lo que el paper no escribe.

Fuente de la fila: `documentacion/slr/protocoloExtraccion.md`.

| Campo | Registro |
|---|---|
| Clave y DOI | `VYPWIQ5W`. DOI 10.1109/ICWS62655.2024.00112 (lista maestra / Zotero). El PDF no imprime ese DOI. |
| Atributo verde | El paper nombra *energy efficiency* como quality attribute junto a performance y availability (PDF p. 1). También usa *energy usage* (título, index terms, RQ3) y *energy consumption* (método y amenazas). Puede anclarse a consumo energético / eficiencia energética. Greenability, carbon intensity, software carbon u otro atributo verde: no reportado. |
| Métrica, unidad, fuente | Señal energética: *energy usage* / *energy consumption* / *power consumption* del servidor que hospeda la app. Unidad impresa: `w/h` (Table III, PDF p. 8). El paper no define esa unidad ni el intervalo de integración. Herramienta: «a physical power meter, which instruments the server that runs the application» (PDF p. 5); «Power consumption is measured by a physical power-meter» (PDF p. 8). El paper llama a esto *measurement* / *physical measures* y lo contrapone a RAPL: «This measurement is more reliable than the measure given by the CPU (using RAPL). The CPU measurement uses a specific instruction set to simulate the CPU’s consumption» (PDF p. 5); «physical measures of energy consumption (as estimations of this measure given by CPUs are controversial)» (PDF p. 9). No publican cifras RAPL. CPU y memoria con Telegraf y Grafana en un servidor de monitoreo aparte (PDF p. 5). Carga con Gatling. Energía por servicio, contenedor o petición: no reportada (miden el servidor). |
| Clase | Mixta. Informe de experiencia sobre migración arquitectónica (monolito → MSA) y sobre scaling horizontal de réplicas, con medición de carga, disponibilidad, rendimiento y energía. No propone plataforma ni catálogo de reglas. |
| Condición de activación | Vaga. Dan carga experimental (200 VUs/s; PDF p. 4–5), degradación del monolito original «when we reach around 30 simultaneous users» (PDF p. 3) y la lección «the migration is worthwhile only when the user requests saturate the monolith» (PDF p. 10). Comparan réplicas «equivalent in terms of availability and performance» y «a few replicas» frente a configuraciones óptimas (PDF p. 7–9). No hay umbral observable de código ni regla de disparo. |
| Táctica y trade-off | Cambio: migrar el monolito a MSA con *hybrid pattern*, descomposición funcional, *strangler pattern*, un *Exercise MS* worker (master/worker) para el grading, API gateway y *Leftover MS*; comunicación REST/HTTP vía gateway; base de datos Postgres compartida, no *database-per-microservice* (PDF p. 3). Scaling: réplicas del monolito detrás de HAProxy (`Naked MON`, `MON × 1` … `MON × 12`) y de servicios MSA (`MSA-X-Y`, más `MSA-2-4-4` con gateway duplicado) (PDF p. 5). Costo que el paper reconoce: overhead de procesos e IPC/red (PDF p. 1); sin réplicas, MSA gasta más energía y más CPU que el monolito (PDF p. 1 y 9); «the monolith that instead enjoys a lower energy consumption, besides sparing the migration’s effort» (PDF p. 10); replicar solo el servicio más lento no basta (Amdahl; PDF p. 7); el gateway no replicado se vuelve cuello de botella (PDF p. 7); partir la BD al inicio «would have implied more inter-service communication» (PDF p. 3). Un porcentaje del paper no es resultado de esta tesis. El scaling y el HAProxy no se copian como regla de refactorización. |
| Evidencia | Load tests, 10 runs por configuración, escenario R de 10 requests, ramp-up a 200 VUs/s en 60 s y carga sostenida 60 s; ~990K–1.7M requests por run (PDF p. 4–6). App de auto-grading Unix (Node/Python/Postgres, Docker Compose), servidor Intel Core i9-10920X, 12 núcleos / 24 hilos, 128 GB RAM (PDF p. 1–2 y 4). Citas y Table III abajo. |
| Limitación declarada | Amenazas, PDF p. 9. Ver bloque. |
| Sirve a | Taxonomía (atributo *energy usage* / *energy efficiency* ligado a migración y a réplicas). Límite de medición (medidor físico de servidor, unidad `w/h`, RAPL descartado como estimación). Capa operacional (scaling horizontal, HAProxy, réplicas). No a regla. |

## Evidencia (citas breves, páginas del PDF)

1. Atributo. «use performance, availability and energy efficiency as quality attributes to shed light on such an architectural transition.» (PDF p. 1). Index terms: «energy usage» (PDF p. 1). RQ3: «How resource (system and energy) usage evolves throughout application configurations?» (PDF p. 2).

2. Hallazgo energético del abstract. «vii) when not replicating services, MSA consumes more energy than the monolithic architecture, whereas when scaling up, the MSA version is more efficient than the replicated monolith» (PDF p. 1).

3. Medición. «Energy consumption is obtained using a physical power meter, which instruments the server that runs the application. This measurement is more reliable than the measure given by the CPU (using RAPL). The CPU measurement uses a specific instruction set to simulate the CPU’s consumption, while a physical device uses an electronic component to monitor power.» (PDF p. 5). «Power consumption is measured by a physical power-meter.» (PDF p. 8). En construct validity: «we also report the physical measures of energy consumption (as estimations of this measure given by CPUs are controversial)» (PDF p. 9).

4. Table III, *Energy usage (w/h)* (PDF p. 8): Naked MON 60; MON × 8 82; MON × 12 86; MSA-1-1 70; MSA-1-4 77; MSA-2-4-4 80. Memoria (%): 0.99 / 1.34 / 1.76 frente a 1.87 / 1.38 / 1.07.

5. Comparación a paridad de disponibilidad. Configuraciones con RAC 100 % y failure rate 0 %: «MON × 8 and MSA-1.4» → «82 vs 77 w/h in terms of energy usage» (PDF p. 9; el resto del paper escribe `MSA-1-4`). Mejores configs: «MON × 12 and MSA-2-4-4» → «7% less energy usage, from 86 to 80 w/h, but a 40% decrease in memory usage, from 1.76% to 1.07%» (PDF p. 9).

6. RQ3. «The monolith outperforms MS version in energy usage when using a few replicas. The situation is reversed when reaching optimal configurations regarding availability and performance (response time).» (PDF p. 9). «at some level (between 4 and 8 replicas), the MS version of the app outperforms the monolith, because it reaches a good balance between CPU and memory usage.» (PDF p. 8).

7. Conclusión. «(ii) the migration is worthwhile only when the user requests saturate the monolith that instead enjoys a lower energy consumption, besides sparing the migration’s effort» (PDF p. 10). «the service replication strategy has a significant impact on performance, availability, and energy usage.» (PDF p. 10).

8. Carga y réplicas. 200 VUs/s es «a highly stressful situation» frente a un Req-SPS cada 411 s en uso real (PDF p. 5). Sin réplicas, MSA-1-1 supera al monolito en disponibilidad/rendimiento (RAC 94.08 % vs 52.93 % Naked MON / 70.22 % MON × 1) (PDF p. 6, Table I). El beneficio «mostly arises from adding an intermediate routing layer (the API gateway)» (PDF p. 6). MSA llega a comportamiento óptimo con menos réplicas que el monolito (PDF p. 7).

## Limitación declarada (el paper)

- Constructo: las métricas «may not cover all aspects of availability and performance»; mitigan con Gatling y Prometheus/Grafana; reportan medidas físicas de energía porque las estimaciones de CPU «are controversial» (PDF p. 9).
- Constructo / despliegue: app centralizada en un solo servidor; en infraestructura distribuida «part of the results would be different» (PDF p. 9).
- Interna: no instanciaron *database-per-microservice*; la BD podría ser cuello de botella; en logs del contenedor «we did not notice any connection refusal or server crash» (PDF p. 9).
- Externa: «our experimental results consider one application, we do not have clues on the generalization of the findings» (PDF p. 9).
- Conclusión: app dockerizada, «slight instability»; 10 runs y valores promedio; lo más difícil fue «collect measures on OS resource usage, and particularly delimiting the monitoring time periods» (PDF p. 9).

## Campos o subcampos no reportados

- DOI IEEE y folios del proceedings en el cuerpo del PDF.
- Atributo verde distinto de *energy efficiency* / *energy usage* / *energy consumption* (carbon intensity, greenability, software carbon, SCI, agua).
- Definición de la unidad `w/h`, marca del medidor, intervalo de muestreo y ventana temporal de Table III.
- Cifras RAPL (solo las descartan).
- Energía por microservicio, contenedor o petición.
- Condición de activación explícita de una regla (umbral de código o smell → refactorización).
- Táctica o patrón de refactorización con efecto energético como regla del catálogo.
- Plataforma que una la observación en ejecución con una recomendación de diseño.
- Medición energética fuera del servidor único on-premise.
- Combinación con message broker o file storage dedicado (trabajo futuro, PDF p. 10).

Un porcentaje de este paper no es un resultado de la tesis. La migración y el número de réplicas son el tratamiento experimental, no una regla de refactorización.
