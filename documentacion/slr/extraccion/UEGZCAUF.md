# Extracción · `UEGZCAUF`

**Estado:** admitida el 2026-10-18. Las citas de las páginas 1, 6 y 10 del PDF fueron contrastadas. No se reabre.

**Paper:** Anomaly Detection and Root Cause Analysis of Microservices Energy Consumption (Floroiu, Russo, Giamattei, Guerriero, Malavolta, Pietrantuono, 2024).  
**PDF:** 11 páginas, verificado con `pdftotext -f N -l N`. Folio IEEE 590–600 = PDF p. 1–11. Las citas usan la página PDF.

| Clave y DOI | Atributo verde | Métrica, unidad, fuente | Clase | Condición de activación | Táctica y trade-off | Evidencia | Limitación declarada | Sirve a |
|---|---|---|---|---|---|---|---|---|
| `UEGZCAUF` · 10.1109/ICWS62655.2024.00079 (PDF p. 1) | El paper nombra "energy consumption" y "energy efficiency" (PDF p. 1). No define un atributo de calidad verde ni lo mapea a una taxonomía. Sin correspondencia. | Señal de potencia de servicio/contenedor en µW, promedio en la ventana de scrape de Prometheus (5, 10, 30 o 60 s), con Scaphandre (PowercapRAPL); energía derivada como `Energy = PowerW · timewindow` (PDF p. 6). CPU, memoria y disco vía Prometheus, cAdvisor y node-exporter (PDF p. 5–6). El paper titula la sección "Energy measurement" y dice que Scaphandre "measures" (PDF p. 6); en amenazas dice que el método "may estimate" (PDF p. 10). Unidad de la energía derivada: no reportado. | Medición | Ausente. No hay táctica de diseño o de ejecución cuya aplicabilidad se condicione. El umbral experimental de anomalía (desviación respecto a la media del baseline ≥ desviación estándar; PDF p. 4–5) no es condición de una táctica. | Táctica de cambio de diseño o de ejecución: no reportado. Trade-off que el paper reconoce: granularidad del scrape frente al impacto de Prometheus en rendimiento y consumo (PDF p. 9). | PDF p. 1: "Scaphandre collects power consumption values used to compute energy consumption at the container level." PDF p. 6: "We extract relevant power consumption values (in microwatts, µW) of the services […] using Scaphandre"; "the data we collect from Scaphandre is an average over an amount of time measured in microwatts (µW)." PDF p. 9: "careful evaluation of the trade-off between data granularity and its impact on the target system's performance." Sistemas del experimento: Sock Shop y UNI-Cloud (PDF p. 3). | Las que escribe el paper en amenazas (PDF p. 10): sujetos "neither […] too huge or complicated", lo que "might affect how applicable the findings […] are"; Scaphandre "not verified using another software-based tool"; métricas de disco eliminadas por faltantes. | Límite de medición. No alimenta regla de refactorización. |

## Campos no reportados

- Correspondencia del atributo con una taxonomía verde.
- Unidad de la energía derivada (`Energy = PowerW · timewindow`; no nombra joule ni otra unidad).
- Táctica arquitectónica u operacional que cambie el diseño o la ejecución del microservicio.
- Condición de activación de una táctica.
- Verificación de Scaphandre con otra herramienta.
- Carbono o huella; métricas de disco (retiradas del análisis).
