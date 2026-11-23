# Calidad · `ZDJ9Z26V` · primera evaluación

**Estudio:** Alzahrani y Tang, 2024, *Energy-Aware Microservice-Based SaaS Deployment in a Cloud Data Center Using Hybrid Particle Swarm Optimization*
**PDF leído:** adjunto `7WCEQUB5` (`ZDJ9Z26V.pdf`), PDF pp. 1–15 (referencias omitidas, PDF pp. 15–16), versión publicada (IEEE Access 12, doi:10.1109/ACCESS.2024.3462894 y fechas de recepción y publicación, PDF p. 1)
**Tipo:** P, porque el aporte es un algoritmo propio (PSO híbrido con optimizador local) para colocar los microservicios de un SaaS en los servidores de un centro de datos
**Bloque M:** aplica (incremento de energía de servidores y dispositivos de red calculado con un modelo lineal en CloudSim)

| Ítem | Respuesta | Valor | Evidencia (PDF p. N) |
|---|---|---:|---|
| G1 | Sí | 1 | Objetivo: «minimizing the increase in energy consumption across compute servers and network devices caused by the deployment» (PDF p. 5); los experimentos dicen qué deben mostrar: «evaluate the proposed HPSO in terms of energy savings, execution time, and scalability» frente al GA (PDF pp. 11–12), con hipótesis nula de la prueba t (PDF p. 13) |
| G2 | Sí | 1 | (1) Despliegue de SaaS de microservicios en un centro de datos centralizado (PDF p. 5); (2) «Java was used to implement the HPSO in CloudSim-3.3.3» en un i7-8700 con 16 GB (PDF p. 13), con la configuración simulada: *fat tree* de 1 Gbps con 16 pods y Tablas 3–4 (PDF pp. 11–12); (3) 5 a 50 microservicios con 500 servidores y 100 a 1000 servidores con 25 microservicios (PDF pp. 11–12) |
| G3 | Parcial | 0,5 | Dos conjuntos de experimentos, 30 repeticiones, prueba t pareada y parámetros en la Tabla 5 (PDF pp. 11–13): adecuado a los objetivos. Para repetirlo faltan los pesos w1 y w2 de la función de aptitud (ec. 11, PDF p. 9), la carga inicial de los servidores y las unidades de los requisitos («a randomly generated number between 15 and 30», PDF p. 13) |
| G4 | No | 0 | La conclusión afirma que el HPSO lo hizo «more efficiently in terms of execution time» (PDF p. 15), y el cuerpo dice lo contrario: «While the GA demonstrates a shorter overall execution time» (PDF p. 13), «Although the GA has a lower overall execution time» (PDF p. 15), Figs. 4 y 6 (PDF pp. 13, 15). Los hallazgos de energía sí se apoyan en las Tablas 6 y 8 (PDF pp. 12, 14) |
| G5 | No | 0 | Secciones I–VI (PDF pp. 1–15): no hay amenazas ni limitaciones; la conclusión solo da trabajo futuro (seguridad, privacidad, calidad de servicio, PDF p. 15) |
| G6 | Sí | 1 | «the HPSO can further reduce the increase in energy consumption by 3.68% compared to GA» (PDF p. 1) = problema 6 de la Tabla 6: (3097,852 − 2983,810) / 3097,852 = 3,68 % (PDF p. 12). Es el máximo del intervalo 0,78–3,68 % (PDF p. 13), con el mismo valor |
| P1 | Sí | 1 | Modelo del centro de datos y del SaaS, modelo de energía (ecs. 1–5), restricciones (ecs. 6–8), codificación de partículas, operadores, actualización (ecs. 16–20) y Algoritmos 1–3 con entradas y salidas, supuestos (parte estática de red excluida) y parámetros (Tabla 5) (PDF pp. 5–11) |
| P2 | Sí | 1 | Simulación que pone a prueba el HPSO con resultados de energía, tiempo y escalabilidad (Tablas 6–9, Figs. 3–6, PDF pp. 12–15) |
| P3 | Sí | 1 | Alternativa publicada y justificada: «compared its performance with that of the GA proposed in [6], as the GA is the only available benchmark approach» (PDF p. 11) |
| P4 | No | 0 | «Evaluation of the proposed approaches takes place in a simulated environment» (PDF p. 11); informa los valores de potencia de servidores y conmutadores (Tablas 3–4, PDF p. 11), pero no su fuente: ni cita ni calibración (PDF pp. 11–12) |
| P5 | NA | — | R1: la validación es una simulación en CloudSim (PDF pp. 11, 13); no hay ejecución en hardware a la que apliquen los controles de E3 |
| M1 | Parcial | 0,5 | Modelo lineal de servidor (ecs. 1–2) y de dispositivo de red (ecs. 3–4) con sus valores (Tablas 3–4, PDF pp. 6, 11); alcance: incremento dinámico en servidores y dispositivos de red, sin la parte estática de red (PDF p. 6); tratado como modelo en simulación (PDF pp. 6, 11). Falta la fuente de los valores |
| M2 | Parcial | 0,5 | «Since both algorithms are stochastic, each experiment was reproduced 30 times» (PDF p. 13); por condición solo mejor, peor y media (Tablas 6 y 8, PDF pp. 12, 14), sin desviación típica, IC, cuartiles ni diagrama de caja |
| M3 | Parcial | 0,5 | Carga simulada generada con un programa Java: dependencias aleatorias, CPU 15–30, disco 15–30, RAM 1,0–3,0 y 30–100 Mbps por dependencia (PDF pp. 12–13); no se describe la carga previa de los servidores ni hay duración o tasa |
| M4 | Parcial | 0,5 | Reposo del modelo declarado: e_min «the minimal energy consumption of si while it is idle» (PDF p. 9), de 210 a 525 W (Tabla 3, PDF p. 11), sin fuente; la parte estática de red se excluye porque «remains constant regardless of the increase in data rate» (PDF p. 6) |
| M5 | No | 0 | La energía se rotula en vatios: «Energy Increase in Servers (w)», «Total Energy Increase (w)» (Tablas 6 y 8, PDF pp. 12, 14) y «Average Total Energy Increase (w)» (Figs. 3 y 5, PDF pp. 12, 14) |
| M6 | Parcial | 0,5 | La diferencia de energía del resumen y la conclusión (3,68 % frente al GA, PDF pp. 1, 15) tiene prueba t pareada por problema con sus valores p (Tablas 7 y 9, PDF pp. 12, 15), sin tamaño de efecto |
| M7 | No | 0 | No hay enlace a código ni datos (PDF pp. 1–15) |

**Rigor (G + tipo):** 0,65 (6,5 / 10)
**Metrología (M):** 0,36 (2,5 / 7)
**Global:** 0,53 (9,0 / 17) → banda media

**Observaciones:**

- G3 (valor menor Parcial; alternativo Sí, si los datos que faltan no impiden repetirlo): global 9,5/17 = 0,56 → media.
- G4 (valor menor No; alternativo Parcial, si la afirmación sobre el tiempo de ejecución se toma como hallazgo secundario que no cambia la conclusión de energía): global 9,5/17 = 0,56 → media.
- M2 (valor menor Parcial; alternativo Sí, si el mejor y el peor de 30 corridas cuentan como dispersión): global 9,5/17 = 0,56 → media.
- M4 (valor menor Parcial; alternativo Sí, si la exclusión justificada de la parte estática basta como justificación del reposo): global 9,5/17 = 0,56 → media.
- M6 (valor menor Parcial; alternativo Sí, si la diferencia porcentual entre medias se acepta como tamaño de efecto): global 9,5/17 = 0,56 → media. La banda no cambia con ninguna alternativa, ni con todas a la vez (11,5/17 = 0,68).
- Toda la energía es calculada con un modelo lineal en simulación; no hay medición. Se anota para la síntesis.
- La escalabilidad se afirma por un crecimiento lineal del tiempo de ejecución, aunque la Fig. 6 pasa de unos 21 s a 40,26 s entre 900 y 1000 servidores (PDF p. 15); el texto lo llama «almost linearly». Se anota; no cambia G4.
- Relación de línea: el GA de comparación es de los mismos autores (Alzahrani y Tang, IEEE CLOUD 2023, referencia [6], PDF p. 15), que figura en la búsqueda suplementaria de esta revisión como candidato BS055 («identificado, no recuperado»). Si se incluyera, contaría con este estudio como una sola línea.
