# Calidad · `LMZZLYG5` · primera evaluación

**Estudio:** Yang, Zhou, Qi, Shi, Meng y Zhang, 2025, *Dependency-Aware Online Microservice Re-Scheduling for Adaptive Resources Co-Optimization in Edge Networks*
**PDF leído:** adjunto `A657XSX8` (`LMZZLYG5.pdf`), PDF pp. 1–18 (referencias omitidas), versión publicada (IEEE Transactions on Services Computing 18(6), DOI 10.1109/TSC.2025.3625558 y aviso de copyright de IEEE, PDF p. 1)
**Tipo:** P, porque el aporte es un método propio (DOMS: detección adaptativa del desequilibrio, grafo de dependencias entre métricas y reprogramación en varios pasos con D3QN)
**Bloque M:** aplica (energía por petición calculada con un modelo de cómputo y de comunicación, ecs. 17–21)

| Ítem | Respuesta | Valor | Evidencia (PDF p. N) |
|---|---|---:|---|
| G1 | Parcial | 0,5 | Objetivo genérico de co-optimizar el uso de recursos heterogéneos, con los retos C1–C3 y las contribuciones (PDF p. 2) y el objetivo del modelo «balanced utilization of heterogeneous resources» (PDF p. 7); sin preguntas ni la propiedad que debe demostrar la evaluación (§VII, PDF p. 11) |
| G2 | Sí | 1 | (1) Reprogramación de microservicios en redes edge sobre los conjuntos RBT y STB (PDF p. 12); (2) i5-12400F, Windows 11, Python 3.8, PyTorch 2.0.1 y CUDA 11.8 (PDF p. 11) con la configuración simulada (frecuencias, potencias, ruido, ciclos, topología, PDF p. 12); (3) 16 nodos y 70 usuarios, 1400 nodos y 1600 usuarios, de 3 a 13 microservicios por petición (PDF p. 12) |
| G3 | Parcial | 0,5 | Comparación con cinco alternativas publicadas, ablación, sensibilidad y escenarios de topología, tipo de microservicio, carga y movilidad (PDF pp. 13–18): adecuada, pero no repetible: faltan α y β, el ancho de banda CN, el radio de cobertura, los volúmenes de datos, L_max y E_max, ε, ES y Φ (PDF pp. 6–7, 11–12) y el número de corridas |
| G4 | Parcial | 0,5 | Los hallazgos se apoyan en las Tablas III–IV y las Figs. 3–7 (PDF pp. 13–17), pero el cuerpo se contradice en la fila de DOMS sobre el mismo conjunto RBT: 0,53 s, 0,17 J, 0,94 y 94,79 rps en la Tabla III (PDF p. 13) frente a 0,49 s, 0,15 J, 0,93 y 93,65 rps en la Tabla IV (PDF p. 14); no cambia la conclusión |
| G5 | Parcial | 0,5 | No hay sección de amenazas; la discusión del escenario móvil reconoce de pasada una limitación: «Due to the lack of mobility migration considerations, DOMS cannot migrate microservices in time … the performance is slightly worse than other comparison approaches» (PDF p. 18) |
| G6 | Parcial | 0,5 | El resumen da mejoras «of at least 1.85%, 6.45%, 0.56%, and 3.18%» (PDF p. 1, repetidas en la conclusión, PDF p. 18); el cuerpo da 1,85 %, 10,53 %, 1,05 % y 3,22 % frente a JOA y JCOLB-A3C (PDF p. 14), que salen de la Tabla III (p. ej., (0,19 − 0,17) / 0,19 = 10,53 %, PDF p. 13); 6,45 %, 0,56 % y 3,18 % no están impresos ni se obtienen de cifras impresas. Discrepancia de valor que no cambia la conclusión |
| P1 | Sí | 1 | Seis modelos del sistema y problema de mochila múltiple (ecs. 1–23, PDF pp. 4–7), Algoritmos 1–3 con entradas y salidas (PDF pp. 8, 10, 12), espacio de estados, acciones y recompensa (ecs. 34–39, PDF pp. 10–11) y parámetros de la red (PDF p. 11) |
| P2 | Sí | 1 | Simulación que pone a prueba el método con resultados en dos conjuntos de datos (PDF pp. 13–18) |
| P3 | Sí | 1 | Comparación con alternativas publicadas: JOA [3], QSRFP [4], QL [5], DRLIS [11] y JCOLB-A3C [27] (PDF p. 13) |
| P4 | No | 0 | Simulación con valores de los parámetros (1–4 GHz, 0,3 W, −174 dBm/Hz, 0,6 y 0,002, 1M–15M ciclos, PDF p. 12), pero sin fuente citada ni calibración para ellos; solo las posiciones de nodos y usuarios vienen de conjuntos públicos (PDF p. 12) |
| P5 | NA | — | La validación es una simulación ejecutada en un ordenador; no ejecuta el sistema en hardware (R1) (PDF pp. 11–12) |
| M1 | Parcial | 0,5 | Modelo de energía de cómputo con potencia activa e inactiva y de comunicación por potencia de transmisión y latencia (ecs. 17–21, PDF p. 6), alcance por petición en los nodos edge (PDF p. 12), tratado como modelo; valores dados (0,3 W, 0,6 y 0,002 sin unidad, PDF p. 12) sin fuente |
| M2 | No | 0 | Evaluación §VII (PDF pp. 11–18): no se informan repeticiones ni semillas, y las Tablas III–IV y las Figs. 4–7 dan un solo valor por condición, sin dispersión (PDF pp. 13–17). El modelo no se declara determinista (R3) |
| M3 | Parcial | 0,5 | Carga simulada en parte: usuarios y peticiones (70 o 1600 usuarios; 600 a 1600 peticiones), carga de STB por tiempo de acceso, grafos de llamadas de 3 a 13 microservicios y ciclos de 1M a 15M (PDF pp. 12, 17); sin tasa ni duración de la simulación |
| M4 | Parcial | 0,5 | El reposo del modelo se declara (potencia inactiva CPP^i en la ec. 17, PDF p. 6; valor 0,002, PDF p. 12) sin unidad ni justificación |
| M5 | Parcial | 0,5 | Energía en J con unidad funcional declarada («the average energy consumed by edge nodes to process a single user request», PDF p. 12; Tabla III, PDF p. 13), pero las potencias activa e inactiva van sin unidad (PDF p. 12) y los ejes de energía de las Figs. 4–7 no la llevan (PDF pp. 16–17) (regla 4) |
| M6 | No | 0 | El resumen y la conclusión afirman mejoras de energía «of at least … 6.45%» (PDF pp. 1, 18); solo hay porcentajes sobre valores únicos, sin prueba ni intervalo (PDF pp. 13–17) |
| M7 | Parcial | 0,5 | Se enlazan los conjuntos de datos públicos de entrada (notas al pie con sus URL, PDF p. 12), pero no el código ni los grafos de llamadas generados |

**Rigor (G + tipo):** 0,65 (6,5 / 10)
**Metrología (M):** 0,36 (2,5 / 7)
**Global:** 0,53 (9,0 / 17) → banda media

**Observaciones:**

- G1 (valor menor Parcial; alternativo Sí, si la co-optimización con restricciones de latencia y energía se acepta como propiedad comprobable): global 9,5/17 = 0,56 → media.
- P4 (valor menor No; alternativo Parcial, si la frase de que los rangos de los parámetros se fijaron «based on the experience of existing related works [3], [11], [26]», PDF p. 11, se acepta como fuente de los parámetros de simulación): global 9,5/17 = 0,56 → media.
- M5 (valor menor Parcial; alternativo Sí, si se juzgan solo las cifras de energía informadas y no las unidades de los parámetros): global 9,5/17 = 0,56 → media. Con las tres alternativas, 10,5/17 = 0,62 → media. La banda no cambia con ninguna.
- M7: se leyó «enlaza solo una parte» como el caso de enlazar los datos públicos de entrada sin código. Con la lectura más estricta (los datos de entrada de terceros no son artefactos del estudio, No), la global sería 8,5/17 = 0,50 → media; la banda no cambia.
- Toda la energía es calculada con un modelo de cómputo y radio en simulación; no hay medición. Se anota para la síntesis.
- Relación con otros estudios: es la versión de revista del método DOMS de `RLKRDDYE` (ICWS 2025, sin texto, marcado como duplicado CE7 en la extracción). El PDF cita como trabajo previo del grupo el método MRS (ref. [6], Yang, Zhou et al., ACM TAAS 2025, PDF pp. 2, 18), que en la búsqueda suplementaria es BS121, excluido por CE4.
- Elegibilidad: la extracción anota la frontera con CE4 (red edge de estaciones base de un solo nivel), resuelta por la aclaración E4.3-bis; la lectura no añade nada nuevo a esa frontera.
