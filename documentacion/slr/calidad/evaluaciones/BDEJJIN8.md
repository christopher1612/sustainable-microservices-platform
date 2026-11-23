# Calidad · `BDEJJIN8` · primera evaluación

**Estudio:** Yu, Liu y Fang, 2022, *Online Microservice Orchestration for IoT via Multiobjective Deep Reinforcement Learning*
**PDF leído:** adjunto `7SAANZAU` (`BDEJJIN8.pdf`), PDF pp. 1–12 (referencias omitidas), versión publicada (IEEE Internet of Things Journal 9(18), doi:10.1109/JIOT.2022.3155598 y aviso de copyright de IEEE, PDF p. 1)
**Tipo:** P, porque el aporte principal es un algoritmo propio (MOTION, aprendizaje por refuerzo profundo multiobjetivo para orquestar microservicios) validado por simulación
**Bloque M:** aplica (coste energético estático con un modelo lineal de potencia por servidor y costes dinámicos normalizados; el estudio afirma reducir el consumo de energía)

| Ítem | Respuesta | Valor | Evidencia (PDF p. N) |
|---|---|---:|---|
| G1 | Parcial | 0,5 | Objetivo genérico: «We aim to reduce long-term energy consumption and service time jointly» y aprender las políticas de Pareto en un solo modelo (PDF p. 2); la evaluación busca «evaluate the performance» (PDF p. 8), sin pregunta ni hipótesis que diga qué debe demostrar la validación |
| G2 | Parcial | 0,5 | (1) Orquestación de cadenas de microservicios IoT en una nube de servidores homogéneos (PDF pp. 2, 8); (3) 10 servidores, 6 microservicios, 8 cadenas y trazas de Alibaba de 2018 (PDF p. 8). Falta (2): el equipo está identificado (i9 9900k y RTX 2080Ti, PDF p. 8), pero el simulador no se nombra y ninguna capa de la plataforma (sistema operativo, entorno de aprendizaje, MOEA framework) lleva versión (PDF pp. 8–10) |
| G3 | Parcial | 0,5 | Comparación con siete alternativas mediante métrica C, recompensas acumuladas y series de tiempo de servicio y costes (PDF pp. 8–11), adecuada al objetivo; no repetible: no se dan Pidle, Pmax ni los costes φs, φh y φv (PDF pp. 4–5, 8), y hay una sola ejecución por algoritmo |
| G4 | Parcial | 0,5 | La superioridad de MOTION se apoya en la Tabla III y las Figs. 3–6 (PDF pp. 9–10). Se apoya solo en argumentación «our MOTION can reach similar observations with a large variety of parameter values considered» (PDF p. 8), sin datos; el resumen de §IV-C («better and stable … static costs», PDF p. 11) convive con «the reward distribution of operation costs achieved by MO-DDPG floats more steadily than MOTION» (PDF p. 11) |
| G5 | Parcial | 0,5 | No hay sección de amenazas. Menciones de pasada: los parámetros «depends highly on the implementation … Different parameter values may lead to different results» (PDF p. 8); retardo igual entre instancias y modelo M/M/1 «may be not realistic», dentro de la conclusión y el trabajo futuro (PDF pp. 11–12) |
| G6 | Parcial | 0,5 | «our proposed algorithm presents significant performance results than the state of the art» (PDF p. 1): el cuerpo compara con alternativas publicadas (Tabla III, Fig. 6, PDF pp. 9–10), pero sin prueba que respalde «significant» y con la salvedad «outperforms other compared algorithms in most cases» (PDF p. 11) |
| P1 | Sí | 1 | Modelo del sistema y de costes (Ecs. 1–16), problema biobjetivo con restricciones, MOMDP con espacios de acción y estado y recompensas, pseudocódigo, arquitectura de las redes e hiperparámetros; supuestos explícitos (servidores homogéneos, solo CPU, M/M/1) (PDF pp. 2–8) |
| P2 | Sí | 1 | Simulación guiada por trazas que pone a prueba el algoritmo con resultados (PDF pp. 8–11); la propuesta es un algoritmo de decisión, no una herramienta de evaluación |
| P3 | Sí | 1 | Comparación con alternativas publicadas o adaptadas de publicaciones: MNDQN-Greedy y MNDQN-Chev [46], MO-DDPG, MO-SARSA, NSGA-II y SMPSO, además de dos voraces (PDF pp. 8–10) |
| P4 | No | 0 | Simulación sin despliegue. Informa parte de los parámetros (Tabla II generada con una lognormal según el rango de [18], tasas con μ = 400 y σ = 800, 24 000 ciclos por servidor, PDF p. 8), pero no los del modelo de energía (Pidle, Pmax) ni los costes dinámicos (PDF pp. 4–5); no se cumple ninguna condición de Sí (regla 4) |
| P5 | NA | — | La validación es una simulación guiada por trazas, sin ejecución en hardware (R1) |
| M1 | Parcial | 0,5 | Modelo lineal de potencia por servidor citado de [31] (Ec. 13, PDF pp. 4–5), alcance de servidor, tratado como formulación del modelo; un modelo sin valores de parámetros |
| M2 | No | 0 | Una sola serie por algoritmo y preferencia en la comparación de costes (Fig. 6, PDF p. 10); no se informan semillas ni repeticiones (§IV, PDF pp. 8–11); las bandas de las Figs. 4–5 son de recompensas de entrenamiento y no se explican |
| M3 | Sí | 1 | Traza de clúster de Alibaba de 2018, 10 min de tareas por instante, tasas por cadena con lognormal (μ = 400, σ = 800), entrenamiento con el primer día y comparación sobre 77 instantes del segundo (PDF pp. 8–9) |
| M4 | Parcial | 0,5 | El reposo del modelo se declara («Pidle is the static power rate for maintaining its host system and Docker daemon», PDF p. 5), sin valor ni justificación |
| M5 | No | 0 | Ninguna cifra en J, Wh o W: los costes se presentan normalizados y adimensionales (Ecs. 12, 15 y 16, PDF pp. 4–5; Fig. 6, PDF p. 10), sin unidad funcional |
| M6 | No | 0 | El resumen afirma «significant performance results» sobre un problema cuyos objetivos son energía y tiempo de servicio (PDF p. 1), y la conclusión que MOTION «outperforms» a las alternativas (PDF p. 11); solo hay métrica C y comparación visual de series, sin prueba ni intervalo (PDF pp. 9–11) |
| M7 | No | 0 | Solo se enlazan material de terceros: las trazas de Alibaba y una implementación de DDPG (notas 1 y 2, PDF p. 8); no hay enlace al código de MOTION, a los parámetros generados ni a los resultados |

**Rigor (G + tipo):** 0,60 (6,0 / 10)
**Metrología (M):** 0,29 (2,0 / 7)
**Global:** 0,47 (8,0 / 17) → banda baja

**Observaciones:**

- G1 (valor menor Parcial; alternativo Sí, si el objetivo biobjetivo y el aprendizaje del frente de Pareto se aceptan como propiedad comprobable): global 8,5/17 = 0,50 → media.
- G6 (valor menor Parcial; alternativo Sí, si «significant» se lee como valoración y no como afirmación estadística): global 8,5/17 = 0,50 → media.
- P4 (valor menor No; alternativo Parcial, si basta con que la simulación informe los parámetros de carga y de recursos aunque falten los de energía): global 8,5/17 = 0,50 → media.
- M6 (valor menor No; alternativo NA, si «significant performance results» y «outperforms» no se leen como diferencias de energía según R4): global 8,0/16 = 0,50 → media.
- M7 (valor menor No; alternativo Parcial, si el enlace a la traza de entrada cuenta como parte de los artefactos): global 8,5/17 = 0,50 → media.
- Cinco alternativas, cada una por separado, llevan el estudio al umbral de la banda media (0,50); la banda baja es frágil y conviene tenerlo en cuenta en el análisis de sensibilidad.
- Caso no previsto con exactitud: el estudio afirma un efecto sobre la energía y solo presenta costes normalizados derivados del modelo de potencia (Fig. 6c y 6f, PDF p. 10). Se trató como cifra propia normalizada y se juzgó cada ítem M por su texto. Con la lectura alternativa («afirma el efecto sin cifra propia», M1–M6 = 0), la global sería 6,0/17 = 0,35 → baja.
- Toda la energía es de un modelo simulado sin valores de parámetros publicados; no hay medición ni magnitud física. Se anota para la síntesis.
- No se encontró relación de autoría con otros estudios de la revisión; el trabajo previo de los autores [4] (PDF p. 11) no figura entre las fichas de extracción.
