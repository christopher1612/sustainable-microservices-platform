# Calidad · `UEGZCAUF` · primera evaluación

**Estudio:** Floroiu, Russo, Giamattei, Guerriero, Malavolta y Pietrantuono, 2024, *Anomaly Detection and Root Cause Analysis of Microservices Energy Consumption*
**PDF leído:** adjunto `6EICHE2A` (`UEGZCAUF.pdf`), PDF pp. 1–10 (referencias omitidas), versión publicada (ICWS 2024, doi:10.1109/ICWS62655.2024.00079, PDF p. 1)
**Tipo:** E, porque compara cinco algoritmos de detección y tres de causa raíz, ajenos, bajo tratamientos cruzados con la misma carga, el mismo servidor y 10 repeticiones; no propone un artefacto propio
**Bloque M:** aplica (la energía por contenedor, obtenida con Scaphandre, es el dato que analizan los algoritmos), con la salvedad de la Observación 1

| Ítem | Respuesta | Valor | Evidencia (PDF p. N) |
|---|---|---:|---|
| G1 | Sí | 1 | PDF p. 2: RQ1 y RQ2 sobre la eficacia de los algoritmos de AD y RCA con datos de energía, y RQ3 sobre el intervalo de muestreo de Prometheus, con métricas definidas (Fig. 1) |
| G2 | Sí | 1 | (1) Sock Shop y UNI-Cloud (PDF p. 3, Tabla I); (2) Intel Xeon Silver 4208, 376 GB, Ubuntu 22.04.2 LTS, Docker 24.0.2 (PDF p. 5); (3) 100, 500 o 1000 usuarios (PDF p. 4) |
| G3 | Sí | 1 | Diseño cruzado con todas las combinaciones, orden aleatorio por repetición, 10 repeticiones, verdad de referencia definida (PDF pp. 4–5); responde RQ1–RQ3 |
| G4 | No | 0 | El cuerpo se contradice en un hallazgo: «Variations in stress load levels do not exert discernible impacts on outcomes ... The same holds for user load levels» y, a continuación, «we have observed a significant improvement in Precision and Recall when comparing low to high user loads under unchanged conditions» (PDF p. 8). Además, la conclusión «Proper parameters tuning has a substantial impact on algorithms effectiveness» (PDF p. 10) se apoya solo en una conjetura («A plausible explanation ... lies in their sensitivity to hyperparameters», PDF p. 8): el umbral no se varió |
| G5 | Sí | 1 | §VIII con validez interna, externa, de constructo y de conclusión (PDF p. 10) |
| G6 | No | 0 | El resumen afirma «We found that the effectiveness of AD algorithms is strongly influenced by anomaly thresholds» (PDF p. 1); el cuerpo no varía el umbral ni muestra ese efecto (PDF pp. 3, 6–8). Las cifras de precisión sí coinciden (61,5 % y 75 %, PDF p. 6) |
| E1 | Sí | 1 | VI: algoritmo (5 AD, 3 RCA), intervalo de muestreo (5, 10, 30, 60 s) y covariables con niveles (Tabla II: servicio, estrés 50/90 %, carga baja/media/alta, escenario) (PDF pp. 3–4); VD: precisión, *recall*, F ajustados, PR@k, AP@k, MAP (PDF pp. 2–4) |
| E2 | Parcial | 0,5 | El tratamiento sin estrés («Normal operations») fija la verdad de referencia y la ventana de 5 s se llama «baseline time window» (PDF pp. 4–6), pero los algoritmos, factor principal, se comparan entre sí sin referencia declarada |
| E3 | Sí | 1 | Orden aleatorio, calentamiento de 3 min y enfriamiento de 2 min (PDF p. 5); comprobación de ausencia de procesos que consumen recursos (PDF p. 10) |
| E4 | Parcial | 0,5 | Sock Shop (enlace) y UNI-Cloud (sistema industrial, solo «a part of the UNI-Cloud system», PDF p. 3) nombrados y justificados (PDF pp. 1, 3), sin versión, etiqueta ni commit |
| M1 | Parcial | 0,5 | Scaphandre con el sensor PowercapRAPL, potencia por proceso o contenedor (PDF pp. 1, 6); el alcance de los dominios no se fija («in some cases, the consumption of the DRAM controller», PDF p. 6) y lo llama medición («effectively measures», PDF p. 6) y estimación («may estimate», PDF p. 10) sin aclararlo |
| M2 | Parcial | 0,5 | 10 repeticiones por combinación (PDF p. 5), sin dispersión de la energía: solo se dan desviaciones de las métricas de los algoritmos (Tabla III, PDF p. 6) |
| M3 | Sí | 1 | Locust, escenarios descritos, 100/500/1000 usuarios con rampa del 10 % por segundo y 5 min de estrés por tratamiento (PDF pp. 4–5) |
| M4 | Parcial | 0,5 | Una medida de aislamiento («ensured the absence of resource-intensive processes», PDF p. 10) y reposo observado sin cifra («stabilize at idle levels», PDF p. 5); el gobernador de frecuencia es dinámico (PDF p. 5) |
| M5 | No | 0 | Las conversiones son correctas (µW a W y energía = potencia × ventana, Ecs. 7–8, PDF p. 6), pero no se imprime ninguna cifra de energía (PDF pp. 5–10) |
| M6 | No | 0 | Las diferencias del resumen y de las conclusiones (BIRCH, KNN y SVM frente al resto; RCD y MicroRCA frente a ϵ-diagnosis; 5 s frente a ventanas mayores) se apoyan solo en medias y rangos (Tablas III–VI, PDF pp. 6–7); la «statistical analysis» citada en la validez de conclusión (PDF p. 10) no existe |
| M7 | Sí | 1 | Paquete de replicación: `https://github.com/uDEVOPS2020/Anomaly-Detection-and-Root-CauseAnalysis-of-Microservices-Energy-Consumption` (PDF p. 2, nota 10) |

**Rigor (G + tipo):** 0,70 (7,0 / 10)
**Metrología (M):** 0,50 (3,5 / 7)
**Global:** 0,62 (10,5 / 17) → banda media

**Observaciones:**

1. Bloque M: el estudio mide energía y la usa como dato, pero no imprime ninguna cifra de energía ni afirma un efecto sobre ella. El instrumento no prevé este caso (la regla de «M1–M6 = 0» es para quien afirma un efecto sin cifra). Se puntúa cada ítem por lo que el PDF describe del proceso de medición. Alternativas: M1–M6 = 0, global 8,0/17 = 0,47 → baja; bloque NA, global 7,0/10 = 0,70 → media.
2. G4 (valor menor No; alternativo Parcial, si la contradicción sobre la carga se considera ajena a los hallazgos del resumen y las conclusiones): global 11,0/17 = 0,65 → media.
3. E2 (valor menor Parcial; alternativo Sí, por la «baseline time window» de RQ3): global 11,0/17 = 0,65 → media.
4. G4 y G6 penalizan la afirmación sobre el umbral desde preguntas distintas (regla 5): G4, hallazgo apoyado solo en argumentación; G6, resultado del resumen que el cuerpo no muestra.
5. Relación con `Q6K44ERE`: es la versión preliminar que aquel extiende (Q6K44ERE PDF p. 2). No es duplicado (otro sistema industrial, otros algoritmos, 10 repeticiones frente a 30 y otra ejecución), pero en la síntesis cuentan como una sola línea (instrumento §7.3).

## Normalización del 2026-11-14

Sección añadida después de la evaluación, al normalizar la aplicación del instrumento entre lotes (`../reglasDeAplicacion.md`). La tabla de ítems de arriba y su puntuación son el resultado original y no se modifican; aquí se da el resultado normalizado. Se informan siempre los dos.

| Ítem | Original | Normalizado | Regla | Evidencia o motivo |
|---|---|---|---|---|
| M6 | No | NA | R4 | Las diferencias del resumen y las conclusiones son de exactitud de los algoritmos y de la ventana temporal; el estudio no imprime cifras de energía ni afirma diferencias de energía (ficha original, M6 y Observación 1) |

**Rigor normalizado:** 0,70 (7,0 / 10)
**Metrología normalizada:** 0,58 (3,5 / 6)
**Global normalizado:** 0,66 (10,5 / 16) → banda media (original: 0,62, banda media)
