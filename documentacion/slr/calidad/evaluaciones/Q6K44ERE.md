# Calidad · `Q6K44ERE` · primera evaluación

**Estudio:** Rodriguez Sanchez, Giamattei, Guerriero, Pietrantuono y Malavolta, 2026, *Multivariate anomaly detection and root cause analysis of energy issues in microservice-based systems*
**PDF leído:** adjunto `A496WFJM` (`Q6K44ERE.pdf`; idéntico byte a byte a `UQ5NT63Z`), PDF pp. 1–23 (referencias omitidas), versión publicada (JSS 231 (2026) 112626, doi:10.1016/j.jss.2025.112626, PDF p. 1)
**Tipo:** E, porque compara cinco algoritmos de detección y cuatro de causa raíz, ajenos, bajo tratamientos cruzados con la misma carga, el mismo entorno y 30 repeticiones; no propone un artefacto propio (los conjuntos de datos son un subproducto)
**Bloque M:** aplica (energía por servicio obtenida con Scaphandre y convertida a julios)

| Ítem | Respuesta | Valor | Evidencia (PDF p. N) |
|---|---|---:|---|
| G1 | Sí | 1 | PDF p. 4: RQ1 «What is the effectiveness of AD algorithms in detecting energy consumption issues...?» y RQ2 sobre RCA, con métricas definidas (precisión, *recall*, F, P@k, AP@k) |
| G2 | Sí | 1 | (1) Sock Shop y Train Ticket (PDF p. 5, Tabla 1); (2) servidores Intel Xeon Silver 4208, 376 GB, Ubuntu 22.04.2 LTS, Docker 25.0.3 (PDF p. 8); (3) número de servicios y 100 o 1000 usuarios concurrentes (PDF pp. 5, 7) |
| G3 | Sí | 1 | Diseño cruzado con todas las combinaciones, orden aleatorio, 30 repeticiones y verdad de referencia con la regla de tres sigmas (PDF pp. 7–9); selección de algoritmos con requisitos explícitos (PDF p. 5); análisis de sensibilidad de hiperparámetros (PDF p. 11). Responde RQ1 y RQ2 |
| G4 | Parcial | 0,5 | Los hallazgos se apoyan en las Figs. 16–21 y en el texto (PDF pp. 13–17), pero el cuerpo se contradice en cifras que no cambian la conclusión: Train Ticket tiene «41 services» (PDF p. 2) y 59 en la Tabla 1 (PDF p. 5); el mejor tratamiento de Train Ticket es «Book Ticket» (PDF p. 14) y luego «Create Order» (PDF p. 15), escenario que es de Sock Shop |
| G5 | Sí | 1 | §9 con validez interna, externa, de constructo y de conclusión (PDF pp. 21–22) |
| G6 | Sí | 1 | F de iForest 0,59 y 0,634 (resumen, PDF p. 1) = 0,590 y 0,634 (PDF p. 15); mejor precisión con 1000 usuarios (PDF p. 13, Fig. 16); CIRCA en sistemas pequeños y RCD más escalable (PDF pp. 15–17) |
| E1 | Sí | 1 | VI: algoritmo (5 AD, 4 RCA), escenario (2), servicio estresado (2), carga (100, 1000) con niveles (PDF p. 7, Tabla 4); VD: precisión, *recall*, F, P@k, AP@k (PDF pp. 4, 8) |
| E2 | Parcial | 0,5 | Hay un tratamiento sin estrés («normal operations», PDF p. 7) que sirve para entrenar y fijar la verdad de referencia, pero los algoritmos se comparan entre sí sin un nivel declarado como referencia (PDF pp. 13–17) |
| E3 | Sí | 1 | Orden aleatorio, calentamiento de 3 min y enfriamiento de 2 min (PDF p. 9); Prometheus en un servidor dedicado aparte (PDF p. 8) |
| E4 | Parcial | 0,5 | Sock Shop y Train Ticket nombrados con enlace y justificados por complejidad y uso en investigación (PDF pp. 2, 5), sin versión, etiqueta ni commit (la Tabla 1 da solo el año de la última versión) |
| M1 | Sí | 1 | Scaphandre con el sensor PowercapRAPL (PDF p. 8); alcance: paquete de CPU y DRAM por contenedor o servicio (PDF pp. 2, 4); tratamiento: «results refer to the energy consumption domains as estimated by RAPL» (PDF p. 22) |
| M2 | Parcial | 0,5 | 30 repeticiones por combinación (PDF pp. 8–9); la dispersión de la energía se da agregada por sistema (Tabla 6, PDF p. 12) y como distribuciones por un solo factor (Figs. 12–15, PDF pp. 13–14), no por combinación de niveles |
| M3 | Sí | 1 | Locust con escenarios descritos, 100 o 1000 usuarios con rampa de 5 por segundo (PDF pp. 7–8) y 5 min de estrés por corrida (PDF p. 9) |
| M4 | Parcial | 0,5 | Reposo observado sin cifra («stabilize at idle levels», PDF p. 9) y una sola medida de aislamiento (monitorización en servidor aparte, PDF p. 8) |
| M5 | Parcial | 0,5 | Potencia en µW convertida a J con la Fórmula (3) (PDF p. 10) y energía en J (Tabla 6, PDF p. 12); la unidad de trabajo (intervalo de muestreo de 5 s) solo se infiere del método |
| M6 | No | 0 | Las diferencias del resumen y de las conclusiones (iForest frente a los demás, mejor precisión con 1000 usuarios, CIRCA frente a RCD) se apoyan solo en medias (Figs. 16–21, PDF pp. 13–17); no hay prueba estadística |
| M7 | Sí | 1 | Repositorio con conjuntos de datos e instrucciones: `https://github.com/uDEVOPS2020/Multivariate-AD-and-RCA-of-EnergyIssues-in-Microservice-based-Systems` (PDF p. 2, nota 6) |

**Rigor (G + tipo):** 0,85 (8,5 / 10)
**Metrología (M):** 0,64 (4,5 / 7)
**Global:** 0,76 (13,0 / 17) → banda alta

**Observaciones:**

- M6 (valor menor No; alternativo NA): las diferencias del resumen son de exactitud de algoritmos, no de energía entre condiciones. Se aplica el texto del ítem, que juzga las diferencias del resumen y de las conclusiones sin restringirlas a la energía. Con NA, global 13,0/16 = 0,81 → alta.
- E2 (valor menor Parcial; alternativo Sí, si el tratamiento sin estrés se lee como control): global 13,5/17 = 0,79 → alta.
- M7: la sección «Data availability» dice «Data will be made available on request» (PDF p. 23), en contradicción con el repositorio enlazado en la p. 2. Se puntúa por el enlace impreso (regla general 2).
- M5: la Tabla 6 da «Energy (J)» sin decir por qué unidad de trabajo; se infiere del método (Fórmula (3) con Δt = intervalo de muestreo de 5 s, y conjuntos de datos «over time», PDF pp. 9–11) que cada valor es la energía de un intervalo de muestreo. Por eso Parcial y no No; si los conciliadores no aceptan la inferencia, global 12,5/17 = 0,74 → media.
- Ninguna alternativa de la regla 3 cambia la banda.

## Normalización del 2026-11-14

Sección añadida después de la evaluación, al normalizar la aplicación del instrumento entre lotes (`../reglasDeAplicacion.md`). La tabla de ítems de arriba y su puntuación son el resultado original y no se modifican; aquí se da el resultado normalizado. Se informan siempre los dos.

| Ítem | Original | Normalizado | Regla | Evidencia o motivo |
|---|---|---|---|---|
| M6 | No | NA | R4 | Las diferencias del resumen y las conclusiones son de exactitud de los algoritmos (F, precisión), no de energía (ficha original, M6 y Observaciones) |

**Rigor normalizado:** 0,85 (8,5 / 10)
**Metrología normalizada:** 0,75 (4,5 / 6)
**Global normalizado:** 0,81 (13,0 / 16) → banda alta (original: 0,76, banda alta)
