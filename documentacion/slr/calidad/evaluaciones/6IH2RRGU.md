# Calidad · `6IH2RRGU` · primera evaluación

**Estudio:** Perdigão Batista, Chabridon y Conan (2025), *Energy-efficient Microservice-based Software Architectures in Cloud Environments*, IEEE 22nd International Conference on Software Architecture Companion (ICSA-C).
**PDF leído:** adjunto `EUWUEMQN` (`6IH2RRGU.pdf`), PDF pp. 1–7 (p. 1 = portada HAL; cuerpo pp. 2–7), versión preprint (copia HAL `hal-05253178v1`; la portada cita el DOI de la sede, el cuerpo no lleva aviso editorial).
**Tipo:** P, porque el aporte principal es un enfoque y unas herramientas propias (extensión de las fases M, A y K de MAPE-K con métricas de energía) y su validación inicial es un experimento comparativo (escenario 1).
**Bloque M:** aplica: informa energía propia en J por microservicio medida con Scaphandre (Tabla I, PDF p. 6).

| Ítem | Respuesta | Valor | Evidencia (PDF p. N) |
|---|---|---:|---|
| G1 | Sí | 1 | PDF pp. 4–5: RQ1–RQ3 y RO1–RO3 explícitas; el escenario 1 dice qué debe mostrar: «the goal is to evaluate the accuracy of energy consumption estimation by comparing energy consumption estimations in Joules during isolated and simultaneous executions of user profiles» (PDF p. 5). |
| G2 | Sí | 1 | PDF p. 6: TeaStore v1.4.2 con seis microservicios; nodo Taurus de Grid'5000 (2 × Xeon E5-2630, 24 hilos, 32 GiB), Debian 11 (kernel 5.10.0-28), Docker 27.3.1, Scaphandre 1.0.0, Locust 2.29.1; carga de 1 a 1000 iteraciones con 100 usuarios. |
| G3 | Parcial | 0,5 | PDF p. 5: «As of now, only the Experimental Scenario 1 that is presented in Section IV is implemented and executed». El diseño responde a parte de RQ1; RQ2 y RQ3 quedan sin método ejecutado. |
| G4 | Sí | 1 | PDF p. 6: «the energy consumption for the sum of the two isolated user profiles tends to be lower than the simultaneous execution, especially as i grows» se apoya en la Tabla I (40 594 frente a 43 189 J con i = 10; 4 070 097 frente a 4 223 264 J con i = 1000). La conclusión está matizada («might fall short», PDF p. 7). |
| G5 | No | 0 | PDF pp. 5–7: no hay amenazas ni limitaciones del estudio; «experimentation should be continued to assess preliminary results» (PDF p. 6) es trabajo futuro. |
| G6 | Parcial | 0,5 | Resumen (PDF p. 2): «Contributions include runtime monitoring tooling, energy-aware distributed tracing, and reconfiguration strategies, with initial results validated using the TeaStore benchmark». El cuerpo dice que la trazabilidad y la reconfiguración son trabajo por hacer y que solo el escenario 1 se ejecutó (PDF p. 5). Discrepancia que no cambia el resultado del escenario 1. |
| P1 | Parcial | 0,5 | PDF pp. 4–5: el enfoque se describe a alto nivel (ampliar M, A y K de MAPE-K; casos de uso ilustrativos); sin entradas, salidas ni supuestos de las herramientas. |
| P2 | Parcial | 0,5 | PDF pp. 5–6: el experimento mide energía por microservicio con resultados, pero pone a prueba el problema (límite de la estimación por perfiles aislados), no las herramientas propuestas. Caso fuera de columna; regla 4: se cumple una condición de Sí (experimento con resultados). |
| P3 | Parcial | 0,5 | PDF pp. 4–6: compara la suma de perfiles aislados con la ejecución simultánea, motivada por el caso de uso 1; no compara la propuesta con una alternativa publicada ni con una línea base de la propuesta. |
| P4 | Sí | 1 | PDF p. 6: TeaStore desplegado en hardware real de Grid'5000. |
| P5 | Parcial | 0,5 | PDF p. 6: «executed 30 times with a warm-up phase of 30 seconds». Una medida (calentamiento); no se informa orden, enfriamiento, aislamiento ni máquina dedicada. |
| M1 | Sí | 1 | PDF p. 6: Scaphandre v1.0.0; alcance: «Scaphandre reports power consumption at the process level», por microservicio en contenedor Docker y para la aplicación sumando; lo trata como medición («The power consumption for each business process is measured», PDF p. 5). |
| M2 | Parcial | 0,5 | PDF p. 6: 30 ejecuciones por condición, pero la Tabla I da la energía acumulada de las 30 sin dispersión. |
| M3 | Sí | 1 | PDF p. 6: Locust 2.29.1, 100 usuarios simultáneos y 10 hilos, peticiones por ejecución (p. ej., 2600 con i = 10) y duración por ejecución (Tabla I). |
| M4 | Sí | 1 | PDF p. 6: energía residual medida con cifra y descontada: «EActive = 443238 J − 421.9 J = 442816.1 J». |
| M5 | Sí | 1 | PDF p. 6: energía en J junto a las peticiones por ejecución y la duración en la misma fila de la Tabla I; acumulada en 30 ejecuciones, declarado en el texto. |
| M6 | No | 0 | PDF pp. 6–7: la diferencia entre aislados y simultáneos se apoya solo en los valores de la Tabla I. |
| M7 | Parcial | 0,5 | PDF p. 6: «we are able to share our tooling and raw measurements», sin enlace. |

**Rigor (G + tipo):** 0,64 (7,0 / 11)
**Metrología (M):** 0,71 (5,0 / 7)
**Global:** 0,67 (12,0 / 18) → banda media

**Observaciones:**
- P2: duda entre Parcial y Sí; se elige Parcial. Con Sí, global 0,69 (12,5 / 18), banda media.
- P3: duda entre Parcial y Sí (la estimación por perfiles aislados es la alternativa que el trabajo critica); se elige Parcial. Con Sí, global 0,69, banda media.
- Con i = 1 la suma de aislados (3037 J) supera a la simultánea (3026 J) (Tabla I, PDF p. 6); el texto lo recoge con «tends to».
- La energía residual (421,9 J) se informa para una sola condición; no se aclara si es por ejecución o acumulada en 30, como la total.
- Versión: la copia HAL lleva el DOI de la sede en la portada y cabecera de repositorio; se anota preprint, como en `2ELB7TYN`.
- Misma línea y grupo que `AJBUF7FZ` (SAMOVAR, Télécom SudParis; TeaStore en Grid'5000 con Scaphandre): a efectos de §7.3 cuentan como uno.

## Normalización del 2026-11-14

Sección añadida después de la evaluación, al normalizar la aplicación del instrumento entre lotes (`../reglasDeAplicacion.md`). La tabla de ítems de arriba y su puntuación son el resultado original y no se modifican; aquí se da el resultado normalizado. Se informan siempre los dos.

| Ítem | Original | Normalizado | Regla | Evidencia o motivo |
|---|---|---|---|---|
| G6 | Parcial | No | R5 | «with initial results validated using the TeaStore benchmark» (PDF p. 2): el experimento pone a prueba el problema, no las herramientas propuestas (ficha original, P2), y la trazabilidad y la reconfiguración están sin hacer (PDF p. 5) |

**Rigor normalizado:** 0,59 (6,5 / 11)
**Metrología normalizada:** 0,71 (5,0 / 7)
**Global normalizado:** 0,64 (11,5 / 18) → banda media (original: 0,67, banda media)
