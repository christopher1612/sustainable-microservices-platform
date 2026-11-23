# Calidad · `IZT7XDB9` · primera evaluación

**Estudio:** Lennick, Azim y Liscano, 2021. *A Microservice-Based Architecture for Performance and Energy Benchmarking of Docker-Host Linux Distributions on Internet-of-Things Devices.* IEEE ICIT 2021.
**PDF leído:** adjunto `M36G3E7W` (`IZT7XDB9.pdf`), PDF pp. 1–7, versión publicada (cabecera IEEE con DOI 10.1109/ICIT46573.2021.9453517, PDF p. 1; copia descargada de IEEE Xplore)
**Tipo:** P, porque el aporte declarado es un artefacto propio, la arquitectura de benchmarking y su metodología (PDF p. 1: «an easily reproducible benchmarking architecture… an easily reproducible testing methodology…»); la comparación de cuatro distribuciones es su demostración.
**Bloque M:** aplica: informa corriente media medida (mA) como «energy metrics» por distribución (Figs. 4b, 6, 7b, 8b, 9b, 11; PDF pp. 5–6).

| Ítem | Respuesta | Valor | Evidencia (PDF p. N) |
|---|---|---:|---|
| G1 | Parcial | 0,5 | «we present a microservice-based architecture for performance analysis and energy consumption of Internet-of-Things "Docker host" Linux distributions» (PDF p. 1); «This is exploratory work to validate the feasibility of the benchmarking architecture» (PDF p. 2). Presenta una herramienta que permite X, sin propiedad comprobable para la validación. |
| G2 | Sí | 1 | Sistema: BalenaOS, HypriotOS, RancherOS y Raspbian Lite en Raspberry Pi 3 B+ (PDF pp. 2–3). Entorno: hardware detallado y monitorización en «Kubernetes on Ubuntu 18.04» con MicroK8s, benchmarks con versión (SysBench 1.0.11, NPB3.3-OMP, STREAM 5.10, IOzone 3.487, bucketbench v0.4.0) (PDF pp. 3–4). Escala: tamaños A y S de NPB, archivos de 10 y 100 MB, hasta 4 hilos y 40 contenedores (PDF pp. 4–6). |
| G3 | Parcial | 0,5 | La implementación y la comparación de cuatro distribuciones (PDF pp. 2–6) muestran la factibilidad, con versiones y commits impresos. La reproducibilidad que se declara como aporte («easily reproducible», PDF p. 1) no se pone a prueba, y la energía se mide agregada por conjuntos de benchmarks («this set of benchmarks is treated as one unit», PDF p. 4), lo que no permite atribuirla a cada prueba. Adecuado para parte de los objetivos. |
| G4 | Parcial | 0,5 | Las comparaciones remiten a las Figs. 4–11 (PDF pp. 5–6). Explicaciones y conclusiones apoyadas solo en argumentación: que HypriotOS y Raspbian rinden mejor «due to the fact they remain more "in line" with Docker» (PDF p. 7), que HypriotOS «is more optimized for the hardware» (PDF p. 6), y la causa de los resultados de RancherOS («may be explained by misconfiguration or some other error», PDF p. 4). |
| G5 | Parcial | 0,5 | Limitaciones repartidas de pasada en los resultados, sin párrafo propio: posible error de configuración de RancherOS (PDF p. 4), «there may be an issue with energy metric timing correlation» (PDF p. 5), energía de bucketbench agregada (PDF p. 6), Raspberry Pi «may not be a "typical" embedded or edge device» (PDF p. 2). |
| G6 | Sí | 1 | El resumen (PDF p. 1) no da cifras: describe la arquitectura, la comparación de las cuatro distribuciones (PDF pp. 4–6) y el código publicado (refs. [13]–[15], PDF p. 7). |
| P1 | Sí | 1 | Arquitectura en Figs. 1–2 (PDF pp. 2–3); entradas (benchmarks en contenedores), salidas (métricas en InfluxDB y Grafana), supuestos (distribución como «black box», contenedores transitorios, marcas de inicio y fin; PDF pp. 2–4). |
| P2 | Parcial | 0,5 | Herramienta de evaluación ejecutada sobre cuatro distribuciones (PDF pp. 4–6). Las lecturas de los INA219 se calibran entre dispositivos (Tabla I, PDF p. 4) pero no se contrastan con un medidor de referencia independiente. |
| P3 | No | 0 | No compara la arquitectura con otra herramienta de benchmarking; los trabajos relacionados solo se citan (PDF pp. 1–2). |
| P4 | Sí | 1 | Distribuciones reales en Raspberry Pi 3 B+ físicas (PDF p. 3, Fig. 3). |
| P5 | Parcial | 0,5 | La demostración compara cuatro distribuciones con los mismos benchmarks. Un control: aislamiento de procesos ajenos (Bluetooth y WiFi desactivados, PDF p. 2; despliegue por scripts «To avoid any other significant sources of overhead (ie., orchestration agents)», PDF p. 3). No se informa orden, calentamiento ni enfriamiento. |
| M1 | Sí | 1 | Instrumento físico nombrado: sensores INA219 leídos por un Arduino Uno Rev3 (PDF p. 3); alcance: el cable de alimentación de cada Raspberry Pi, es decir, el dispositivo entero (PDF pp. 2–3); tratado como medición («to measure the current and power draws», PDF p. 3). |
| M2 | Parcial | 0,5 | «Benchmarks were left running for 24 hours, that resulted in 22 runs. For energy metrics and benchmark duration, the last four runs are used and averaged» (PDF p. 4). Las figuras muestran solo medias, sin dispersión (PDF pp. 5–6); la desviación típica solo se da para la calibración (PDF p. 4). |
| M3 | Sí | 1 | Carga definida por los benchmarks con sus parámetros: tamaños A y S de NPB, IOzone con `-s 10240 -r 8` y `-s 102400 -r 32`, bucketbench con hasta 4 hilos y 10 o 3 iteraciones (PDF pp. 4–6). |
| M4 | Sí | 1 | Reposo medido con cifra: Tabla I, «idle (mA)» 391–400 mA por dispositivo (PDF p. 4). |
| M5 | No | 0 | Las «energy metrics» son corriente media en mA (Figs. 4b, 6, 7b, 8b, 9b, 11; PDF pp. 5–6), sin energía en J o Wh ni potencia en W: magnitud mal usada para energía. |
| M6 | No | 0 | Las diferencias de la conclusión («HypriotOS and RaspbianOS performed best», PDF p. 7; BalenaOS con más energía, PDF p. 6) se apoyan en medias; el margen de 2,2 % de la calibración (PDF p. 4) no es una prueba. |
| M7 | Sí | 1 | Repositorios en GitHub con commit (refs. [13]–[15], PDF p. 7). |

**Rigor (G + tipo):** 0,64 (7,0 / 11)
**Metrología (M):** 0,64 (4,5 / 7)
**Global:** 0,64 (11,5 / 18) → banda media

**Observaciones:**

Valores menores elegidos por duda (regla 3):

- P5: usar solo las cuatro últimas de 22 corridas (PDF p. 4) podría leerse como calentamiento, y los dispositivos dedicados a cada distribución como máquina dedicada; no se declaran como controles. Valor alternativo Sí: global 12,0/18 = 0,67, banda media.

Lecturas anotadas (no son dudas de valor):

- La decisión de elegibilidad propone excluirlo por no cumplir CI3 (`documentacion/slr/elegibilidad/incluidos-loteB.csv`): los microservicios son la infraestructura del banco de pruebas, no el objeto estudiado. Si los autores lo confirman, esta ficha queda solo como registro.
- Ninguna alternativa cambia la banda.
