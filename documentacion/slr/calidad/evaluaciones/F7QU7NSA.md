# Calidad · `F7QU7NSA` · primera evaluación

**Estudio:** Yuan, Wang, Fu y Shi, 2025, *GIRP: Energy-Efficient QoS-Oriented Microservice Resource Provisioning via Multi-Objective Multi-Task Reinforcement Learning*
**PDF leído:** adjunto `W7EQAC89` (`F7QU7NSA.pdf`), PDF pp. 1–14 (referencias omitidas; biografías en p. 15), versión publicada (IEEE Transactions on Mobile Computing 24(7), DOI 10.1109/TMC.2025.3547339 y aviso de copyright de IEEE, PDF p. 1)
**Tipo:** P, porque el aporte es un marco propio (GIRP) con un algoritmo de aprendizaje por refuerzo multitarea (DDPG con MMoE) para asignar núcleos, réplicas y servidor
**Bloque M:** aplica (potencia de servidor calculada con un modelo lineal en la utilización de CPU y la potencia nominal, ec. 4)

| Ítem | Respuesta | Valor | Evidencia (PDF p. N) |
|---|---|---:|---|
| G1 | Parcial | 0,5 | Objetivo genérico: «Our principal objective is to strike an optimal balance between end-to-end latency and power consumption» (PDF p. 2) y, para la evaluación, «demonstrate the effectiveness of our proposed GIRP method in improving system energy efficiency while simultaneously meeting the latency requirements» (PDF p. 10); sin preguntas ni hipótesis |
| G2 | Sí | 1 | (1) DeathStarBench, Hotel Reservation y Social Network (PDF p. 10); (2) tres servidores de dos zócalos con Xeon Gold 6240 y E5-2690 v4, Rocky 9.1 con kernel 5.14 y Docker Swarm (PDF p. 10); (3) 16 y 25 microservicios, de 1000 a 3000 usuarios (PDF pp. 10–11) |
| G3 | Parcial | 0,5 | Comparación con AWS, Sinan, Firm y una base DDPG en asignación, y con Wen, Average y Random en planificación, con cinco niveles de usuarios (PDF pp. 10–12); se dan hiperparámetros (Tabla IV, PDF p. 10) y redes (PDF p. 9), pero no la duración de cada ensayo, el número de muestras por condición, el entrenamiento previo ni cómo se reimplementaron Sinan y Firm; sin código (PDF pp. 10–13) |
| G4 | Parcial | 0,5 | Las comparaciones se apoyan en las Figs. 7–11 (PDF pp. 11–13), pero las cifras del resumen («approximately 52% resource savings and a 43% reduction in PC», PDF p. 1) no se presentan ni se obtienen de las del cuerpo (63,6 % y 47,1 % frente a AWS; 41,8 % y 40,9 % frente a Wen; 33,1 % y 26,1 % de media; «more than 41.5%» de potencia, PDF pp. 11–13). Mismo defecto que G6, juzgado aquí desde el apoyo de los hallazgos (regla 5) |
| G5 | Parcial | 0,5 | Párrafo «Limitations» (PDF p. 14): convergencia lenta del método sin modelo, estabilidad del entrenamiento y escalabilidad a más servicios y servidores; limitaciones del método, casi todas de validez externa; no discute que la potencia es un modelo |
| G6 | Parcial | 0,5 | El resumen da 52 % de recursos y 43 % de potencia frente a «Sinan, Firm, and heuristic-based algorithms» (PDF p. 1); el cuerpo muestra ahorros de recursos y de potencia en la misma dirección con otros valores (hasta 63,6 %, 54,6 %, 47,1 %, 40,9 %; «more than 41.5% in average power consumption compared to the benchmarks» de planificación, PDF pp. 11–13), sin una operación que dé 52 % ni 43 % frente a Sinan y Firm. Discrepancia de valor que no cambia la conclusión |
| P1 | Sí | 1 | Arquitectura en cinco módulos (Fig. 5, PDF p. 6), problema dual con restricciones (ecs. 1–8, PDF p. 5), RA (asignación) y SA (planificación) con estado, acción, recompensa, redes y valores de α y β (PDF pp. 8–9), Algoritmo 1 (PDF p. 8); supuesto de un servidor por microservicio (PDF p. 5) |
| P2 | Sí | 1 | Experimento en un clúster con resultados de probabilidad de cumplir la QoS, potencia, núcleos y réplicas (PDF pp. 10–13) |
| P3 | Sí | 1 | Comparación con alternativas publicadas: AWS [18], Sinan [15], Firm [16] y Wen [19] (PDF pp. 10–12) |
| P4 | Sí | 1 | DeathStarBench desplegado en tres servidores físicos con Docker Swarm (PDF p. 10) |
| P5 | No | 0 | La validación ejecuta las configuraciones con la misma carga, pero §VI.A (PDF p. 10) no informa orden, calentamiento, enfriamiento ni aislamiento; el generador de carga está en el nodo maestro del propio clúster («The load generator is stationed on the master node of our cluster», PDF p. 10) |
| M1 | Parcial | 0,5 | Modelo E_j = (μ_CPU + ξ)·P^R_j·δ (ec. 4, PDF p. 5) con potencia nominal de 165 y 130 y ξ = 10 % fijado sin fuente (PDF p. 10), alcance declarado (parte de la potencia del servidor que depende de la CPU, sin ventiladores, memoria ni disco, PDF p. 5) y tratado como modelo (§III.A, PDF pp. 4–5); las potencias del estudio previo de la Fig. 4 (W, PDF p. 4) no declaran fuente (regla 4) |
| M2 | No | 0 | «for each application, we conducted five experiments with an increasing number of emulated users» (PDF pp. 10–11) corresponde a los cinco niveles de usuarios de las Figs. 7–10 (1000 a 3000, PDF pp. 11–12); no se informan repeticiones por nivel ni dispersión de la potencia (solo distribuciones de latencia en la Fig. 11, PDF p. 13) |
| M3 | Parcial | 0,5 | Generador wrk2, llegadas exponenciales de media 1 petición/s por usuario, 1000 a 3000 usuarios y ciclos de δ = 30 s (PDF pp. 10–11); no se da la duración de cada ensayo ni el número de ciclos |
| M4 | No | 0 | El modelo excluye las partes fijas de la potencia («except for the fixed parts of PC (e.g., consumed by fans, memory, and disk actions)», PDF p. 5) y ξ se presenta como «operating system overhead» (PDF pp. 5, 10), no como reposo (R3); no hay reposo medido ni aislamiento (PDF pp. 4–5, 10) |
| M5 | No | 0 | Potencia nominal en unidad de energía: «165 Wh and 130 Wh» (PDF p. 10); los ejes de potencia de las Figs. 7–10 no llevan unidad (PDF pp. 11–12); no hay unidad funcional (potencia media por esquema y nivel de usuarios) |
| M6 | No | 0 | El resumen afirma «a 43% reduction in PC» y la conclusión que GIRP supera a las alternativas en potencia (PDF pp. 1, 14); solo hay medias y porcentajes, sin prueba ni intervalo (PDF pp. 11–13) |
| M7 | No | 0 | Texto completo (PDF pp. 1–14): no se enlaza código ni datos |

**Rigor (G + tipo):** 0,68 (7,5 / 11)
**Metrología (M):** 0,14 (1,0 / 7)
**Global:** 0,47 (8,5 / 18) → banda baja

**Observaciones:**

- La banda es sensible: cada una de las alternativas siguientes, sola, lleva la global a 9,0/18 = 0,50 → media.
- G1 (valor menor Parcial; alternativo Sí, si «improving system energy efficiency while simultaneously meeting the latency requirements» se acepta como propiedad comprobable): 0,50 → media.
- G4 (valor menor Parcial; alternativo Sí, si las cifras del resumen se juzgan solo en G6): 0,50 → media.
- M1 (valor menor Parcial; alternativo Sí, si la Fig. 4 se trata como estudio previo fuera de la cifra evaluada): 0,50 → media.
- M2 (valor menor No; alternativo Parcial, si los «five experiments» se leen como cinco repeticiones sin dispersión): 0,50 → media.
- M3 (valor menor Parcial; alternativo Sí, si δ = 30 s se acepta como duración): 0,50 → media.
- M4 (valor menor No; alternativo Parcial, si la exclusión de las partes fijas se lee como reposo del modelo declarado sin justificar): 0,50 → media. Con todas las alternativas, 11,5/18 = 0,64 → media.
- G6: el instrumento no prevé el caso de un valor del resumen que no se obtiene de ninguna cifra del cuerpo pero va en la misma dirección que varias; se puntuó Parcial (discrepancia de valor) y no No, porque el cuerpo sí muestra el resultado afirmado.
- La potencia es calculada con un modelo a partir de la utilización de CPU que da el monitor de Docker, no medida, aunque el sistema se ejecuta en hardware real (PDF pp. 5–6, 10). La metrología baja refleja además unidades mal usadas y la falta de repeticiones. Se anota para la síntesis.
- No se ve relación de autoría con otro estudio de la revisión en el texto leído.
