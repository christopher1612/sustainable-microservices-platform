# Calidad · `NWDYEGS9` · primera evaluación

**Estudio:** Wang, Wen, Ge, Hu, Xu, Peng, Cai y Xiong, 2025, *Energy–Latency-Aware Microservice Orchestration in Edge Computing via Node Ranking Matrix and Proportional Routing*
**PDF leído:** adjunto `QA9VFUV2` (`NWDYEGS9.pdf`), PDF pp. 1–12 (referencias y biografías omitidas, pp. 12–14), versión publicada (IEEE Internet of Things Journal 12(23), doi:10.1109/JIOT.2025.3615211, «Date of publication 29 September 2025», PDF p. 1)
**Tipo:** P, porque el aporte es un algoritmo propio (NRMA: despliegue por matriz de rango de nodos más enrutamiento proporcional) sobre un modelo de colas multiinstancia propio
**Bloque M:** aplica (energía calculada con un modelo de reposo más proceso lineal en la utilización de CPU, y afirmación de ahorro de energía)

| Ítem | Respuesta | Valor | Evidencia (PDF p. N) |
|---|---|---:|---|
| G1 | Parcial | 0,5 | «this article aims to minimize service latency and network energy consumption through multi-instance modeling and fine-grained orchestration» (PDF p. 2): objetivo genérico sin pregunta ni hipótesis; la propiedad que debe mostrar la validación solo aparece como resultado anunciado en la contribución 3 («outstanding performance in three aspects», PDF p. 3) |
| G2 | Parcial | 0,5 | (1) Red MEC con microservicios y parámetros extraídos de las trazas de Alibaba 2021 y 2022 (PDF p. 10); (3) diez nodos de 20 núcleos, 40 peticiones de tres a cinco microservicios (PDF p. 10). Falta (2): no se nombra la herramienta de simulación, su versión ni la máquina que la ejecuta (§V, PDF pp. 10–12) |
| G3 | Parcial | 0,5 | Simulación que compara NRMA con DRS, BFD y Greedy variando peticiones, tasa, longitud de cadena y nodos, 200 ejecuciones (PDF pp. 10–11): adecuada al objetivo, pero no repetible: no se imprimen las potencias del modelo (W_server, W_port, W_p^idle, W_p^max), las capacidades de proceso por microservicio ni la herramienta (PDF pp. 6, 10) |
| G4 | Parcial | 0,5 | Las reducciones de latencia y energía se apoyan en las Figs. 4–7 (PDF pp. 9, 11). La conclusión afirma que el método «reduces cross-node communication frequency» y está «significantly enhancing microservice reusability» (PDF p. 12), y la contribución 3 anuncia mejora en «instance processing efficiency» (PDF p. 3), sin ninguna métrica de esas magnitudes en §V (PDF pp. 10–12) |
| G5 | No | 0 | Evaluación §V y conclusión §VI (PDF pp. 10–12): no se discuten amenazas ni limitaciones; la única mención del alcance del modelo de energía es trabajo futuro («we will refine the energy model to separately capture network interface, memory, and IoT-specific hardware energy», PDF p. 12) |
| G6 | Parcial | 0,5 | «the proposed method is significantly better than the baseline algorithms in terms of latency and energy consumption» (PDF p. 1) = Figs. 4–7 (PDF pp. 9, 11). «multi-instance modeling to enable precise end-to-end latency analysis» (PDF p. 1) es una afirmación de validez del modelo que el cuerpo no contrasta con ninguna referencia (PDF pp. 5–12): la prueba cubre parte de lo afirmado (R5) |
| P1 | Sí | 1 | Modelo de red, de colas M/M/C y de energía (ecs. 1–20, PDF pp. 5–6), Algoritmos 1 y 2 con entradas y salidas, puntuación de rango (ec. 21) y estrategias de sustitución (PDF pp. 7–8); supuestos: un núcleo por instancia, llegadas de Poisson, nodo más cercano, latencia entre nodos de 2 ms (PDF p. 5); pesos (0,6; 0,4) (PDF p. 10) |
| P2 | Sí | 1 | Simulación que pone a prueba el algoritmo con resultados de latencia, energía, función combinada y tiempo de ejecución (Figs. 4–8, PDF pp. 9, 11–12) |
| P3 | Sí | 1 | Compara con DRS [8] y BFD [34], publicadas, y con un Greedy descrito (PDF p. 10) |
| P4 | No | 0 | Simulación que informa topología, núcleos, peticiones y tasas, y remite a las trazas de Alibaba como fuente («process the data to extract the information», PDF p. 10), pero no imprime los valores de los parámetros de energía ni de las capacidades de proceso (PDF pp. 6, 10). Caso entre columnas: regla 4 (no se cumple ninguna condición de Sí) |
| P5 | NA | — | R1: la validación son «simulation experiments» sobre el modelo (PDF p. 10); no se ejecuta el sistema en hardware |
| M1 | Parcial | 0,5 | Modelo de reposo por servidor y enlace más proceso lineal entre W_p^idle y W_p^max (ecs. 14–18, PDF p. 6), alcance servidor edge y enlaces, sumado a la red (ec. 18, PDF p. 6), tratado como modelo («integrate an energy model to quantify overall network consumption», PDF p. 1); sin valores de los parámetros |
| M2 | Parcial | 0,5 | «we report the average results of over 200 independent experiments» (PDF p. 10); las Figs. 4–7 solo muestran medias, sin dispersión (PDF pp. 9, 11) |
| M3 | Parcial | 0,5 | Carga simulada: 40 peticiones por defecto (20–100), llegadas de Poisson con tasa 4–6 (3–7), cadenas de tres a cinco microservicios (PDF pp. 10–11), parámetros tomados de las trazas de Alibaba (PDF p. 10); no se informa la duración simulada |
| M4 | Parcial | 0,5 | El reposo del modelo se declara (W_server «in watts», «independent of the number of requests», y W_p^idle «at 0% CPU utilization», PDF p. 6) con citas a las ecuaciones [29]–[31], sin valor ni justificación del valor |
| M5 | No | 0 | Unidades mal usadas: la «standby energy consumption W_server (in watts)» y la suma W_sta llamada «total power consumption» (PDF p. 6); los ejes de energía de las Figs. 4–7 no llevan unidad (PDF pp. 9, 11); sin unidad funcional (energía total de la red, ec. 18) |
| M6 | No | 0 | El resumen afirma menos energía que las líneas base (PDF p. 1) y el cuerpo da porcentajes («energy savings of 36.5%, 36.5%, and 36.9%», PDF p. 11) sobre medias, sin prueba ni intervalo |
| M7 | No | 0 | No se enlaza código ni datos propios (PDF pp. 1–12); solo se cita el repositorio público de trazas de Alibaba (ref. [3], PDF p. 12) |

**Rigor (G + tipo):** 0,55 (5,5 / 10)
**Metrología (M):** 0,29 (2,0 / 7)
**Global:** 0,44 (7,5 / 17) → banda baja

**Observaciones:**

- G1 (valor menor Parcial; alternativo Sí, si la contribución 3 se acepta como propiedad comprobable de la validación): global 8,0/17 = 0,47 → baja.
- G5 (valor menor No; alternativo Parcial, si la frase de trabajo futuro sobre el alcance del modelo de energía se lee como limitación mencionada de pasada): global 8,0/17 = 0,47 → baja.
- G6 (valor menor Parcial; alternativo Sí, si «precise end-to-end latency analysis» se lee como descripción de la granularidad del modelo y no como afirmación de validez): global 8,0/17 = 0,47 → baja. R5 no dice si una afirmación de precisión de un modelo propio que forma parte de la propuesta (no de una herramienta de evaluación) es una afirmación de validez; se resolvió aplicando R5 por analogía, la lectura conservadora.
- P4 (valor menor No; alternativo Parcial, si basta con informar parte de los parámetros y citar las trazas como fuente): global 8,0/17 = 0,47 → baja.
- M7 (valor menor No; alternativo Parcial, si el enlace a las trazas de entrada cuenta como enlace a una parte de los datos): global 8,0/17 = 0,47 → baja.
- Con las cinco alternativas a la vez, global 10,0/17 = 0,59 → media. Ninguna alternativa sola cambia la banda.
- Toda la energía es calculada con un modelo dentro de una simulación; no hay medición. La metrología baja refleja además que el modelo no imprime sus parámetros. Se anota para la síntesis.
- Relación de autoría y línea: mismo grupo (Huazhong University of Science and Technology; Hu, Peng) que `SENWCA8L` y `R3BKH983`, con el mismo primer autor que `SENWCA8L`, al que cita (ref. [28], PDF p. 13); comparten el modelo de colas de Jackson multiinstancia y las trazas de Alibaba. A efectos de §7.3 cuentan como una sola línea.
