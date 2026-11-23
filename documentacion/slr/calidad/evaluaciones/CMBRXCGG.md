# Calidad · `CMBRXCGG` · primera evaluación

**Estudio:** Arzo, Scotece, Bassoli, Devetsikiotis, Foschini y Fitzek (2024), *Softwarized and containerized microservices-based network management analysis with MSN*, Computer Networks 254, 110750.
**PDF leído:** adjunto `NPN8JWPA` (`CMBRXCGG.pdf`), PDF pp. 1–12 (cuerpo pp. 1–10), versión publicada (Elsevier, acceso abierto CC BY, doi:10.1016/j.comnet.2024.110750, PDF p. 1).
**Tipo:** P, porque el aporte principal es una formulación matemática propia de extremo a extremo (latencia, rendimiento, recursos y energía de microservicios en contenedores), evaluada sobre el marco MSN de los mismos autores.
**Bloque M:** aplica: formula la potencia (Ec. 21–23, PDF p. 7) e informa potencia propia por proceso medida con Scaphandre (Tabla 3, PDF p. 10; Fig. 9, PDF p. 11).

| Ítem | Respuesta | Valor | Evidencia (PDF p. N) |
|---|---|---:|---|
| G1 | Parcial | 0,5 | PDF p. 2: contribuciones («comprehensive mathematical model for containerized microservices…»; «performance evaluation of the proposed mathematical [model] using the MSN framework»); no dicen qué propiedad comprobable (p. ej., exactitud del modelo) debe demostrar la evaluación. |
| G2 | Sí | 1 | (1) Controlador SDN descompuesto en microservicios (MSN; PDF p. 8). (2) Entorno: «32-cores AMD Opteron(TM) 2.3-GHz PC with 32-GB RAM» y Docker 20.10.17 (PDF p. 7). (3) Escala: cadena de tres microservicios en Mininet con 10 hosts y 5 switches (PDF p. 8). |
| G3 | Parcial | 0,5 | PDF pp. 7–9: los experimentos miden latencia, rendimiento y potencia de despliegues con y sin Docker, pero no calculan las predicciones del modelo para compararlas con lo medido (salvo la tendencia lineal de los contenedores anidados, PDF p. 8). Adecuado para parte de los objetivos. |
| G4 | Parcial | 0,5 | Las cifras de latencia y potencia salen de las Tablas 2–3 y Figs. 4–9 (PDF pp. 8–11). «The theoretical modeling based on hypergraphs makes it more accurate in representing the characteristics and the behavior than the revised state-of-the-art» (PDF p. 10) se apoya solo en argumentación. |
| G5 | No | 0 | PDF pp. 7–10: solo una delimitación de alcance («The study of placement considering power consumption is beyond the scope of this work», PDF p. 7); no hay amenazas ni limitaciones. |
| G6 | No | 0 | Resumen (PDF p. 1): «The final result validates the presented mathematical modeling of the system's dynamic behavior». El cuerpo no compara las salidas del modelo con las mediciones (PDF pp. 7–10); la formulación de energía (Ec. 21–23) no se evalúa. |
| P1 | Sí | 1 | PDF pp. 3–7: hipergrafo multicapa (Fig. 1), ecuaciones de servicio, llegada, latencia, rendimiento y potencia (Ec. 1–24) con sus variables, y supuestos de planificación («Suppose the workload is scheduled in the same data center as they arrived», PDF p. 6). |
| P2 | Parcial | 0,5 | PDF pp. 7–10: el modelo (herramienta de evaluación) no se contrasta con una referencia independiente; los experimentos miden el sistema, no el error del modelo. |
| P3 | No | 0 | PDF pp. 7–10: no se compara el modelo con otro modelo o herramienta. |
| P4 | Sí | 1 | PDF pp. 7–8: MSN desplegado en una máquina física con Docker (red emulada con Mininet). |
| P5 | No | 0 | PDF pp. 8–9: comparación con y sin Docker (y puente frente a host) sin medidas de control de factores de confusión. |
| M1 | Parcial | 0,5 | PDF p. 9: Scaphandre, «which allows calculating the electrical power consumption of software services», con alcance por proceso (Tabla 3); no declara si lo trata como medición o estimación. La Ec. 21 (PDF p. 7) no lleva valores de parámetros. |
| M2 | No | 0 | PDF p. 9: una sola ejecución de unos 30 s por condición; sin repeticiones. |
| M3 | Parcial | 0,5 | PDF p. 9: carga `pingall` sobre la red de Mininet (10 hosts, 5 switches) durante «around 30 s»; sin tasa ni concurrencia. |
| M4 | No | 0 | PDF pp. 9–11: no se mide ni se descuenta el reposo (la Fig. 9 muestra unos 11 W iniciales que el texto no comenta). |
| M5 | No | 0 | PDF pp. 9–11: «Comparison of peak energy consumption per process» con valores en W (Tabla 3) y «energy consumption» en el pie de la Fig. 9, cuyo eje es «Power Consumption (W)». Vatios usados por energía; sin unidad funcional. |
| M6 | No | 0 | PDF p. 9: «the non-dockerized version of the MSN consumes around 10% less than the dockerized version», solo con valores de pico (27,85 frente a 30,37 W). |
| M7 | No | 0 | PDF pp. 8–11: enlaces solo a herramientas de terceros (sfnt-pingpong, imágenes de Docker, Apache ab); «No data was used for the research described in the article» (PDF p. 11). |

**Rigor (G + tipo):** 0,45 (5,0 / 11)
**Metrología (M):** 0,14 (1,0 / 7)
**Global:** 0,33 (6,0 / 18) → banda baja

**Observaciones:**
- G6: duda entre No y Parcial (la linealidad de los contenedores anidados es un contraste débil del modelo de latencia); se elige No (regla 3). Con Parcial, global 0,36 (6,5 / 18), banda baja.
- El «around 10% less» corresponde a 27,85/30,37 = 0,917 (8,3 % menos) en potencia de pico, no a energía (PDF p. 10).
- El MSN es un marco previo de los mismos autores [15]; aquí se usa como banco de pruebas.
