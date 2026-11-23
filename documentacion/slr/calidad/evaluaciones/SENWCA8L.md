# Calidad · `SENWCA8L` · primera evaluación

**Estudio:** Wang, Liu, Ding, Hu, Peng y Hu, 2025, *Energy-Delay-Aware Joint Microservice Deployment and Request Routing With DVFS in Edge: A Reinforcement Learning Approach*
**PDF leído:** adjunto `FC8MDJ2H` (`SENWCA8L.pdf`), PDF pp. 1–14 (referencias y biografías omitidas, pp. 14–16), versión publicada (IEEE Transactions on Computers 74(5), doi:10.1109/TC.2025.3535826, «Date of publication 29 January 2025», PDF p. 1)
**Tipo:** P, porque el aporte son dos algoritmos propios (DA-RSPPO para despliegue y enrutamiento en pico, EA-DFS con DVFS en valle) sobre un modelo de colas multiinstancia propio
**Bloque M:** aplica (energía calculada con un modelo de energía básica más energía de proceso dependiente de la frecuencia, y afirmación de ahorro de energía)

| Ítem | Respuesta | Valor | Evidencia (PDF p. N) |
|---|---|---:|---|
| G1 | Parcial | 0,5 | «this paper aims to minimize delay and energy in edge by jointly optimizing microservice deployment and request routing based on multi-instance modeling, fine-grained orchestration, and dynamic adaptation» (PDF p. 2): objetivo genérico; las contribuciones describen los algoritmos sin la propiedad que debe mostrar la validación (PDF p. 2) |
| G2 | Parcial | 0,5 | (1) Microservicios en servidores edge, con datos muestreados de las trazas de Alibaba 2021 y 2022 (PDF p. 10); (3) 10 servidores de 20 núcleos, 40 cadenas de longitud 4–6 (PDF p. 10). Falta (2): «two high-performance servers, each equipped with dual i9 CPUs, dual 4090 GPUs, and 128 GB of memory» sin modelo de CPU ni ninguna capa de plataforma con versión; Gurobi sin versión (PDF pp. 9–10) |
| G3 | Parcial | 0,5 | Simulación dirigida por trazas que compara con RSDQL, AP y Holu en pico y valle variando cadenas, longitud y servidores, 200 experimentos (PDF pp. 10–11): adecuada al objetivo, pero no repetible: no se imprimen β_v, el conjunto de frecuencias F_v, las capacidades de proceso ni los retardos entre servidores (PDF pp. 4–11) |
| G4 | Parcial | 0,5 | Los hallazgos se apoyan en las Figs. 7–13 (PDF pp. 12–14), pero una cifra contradice su figura: se atribuyen a la Fig. 9(a) mejoras de retardo de «22.8% (Holu), 32.5% (RSDQL), and 51.6% (AP)» (PDF p. 12), y en esa figura RSDQL queda por debajo de Holu en todas las longitudes y a menos de un 10 % aproximadamente de la propuesta; la conclusión (la propuesta tiene el menor retardo) no cambia |
| G5 | No | 0 | Evaluación §VI y conclusión §VII (PDF pp. 10–14): no se discuten amenazas ni limitaciones; solo trabajo futuro (ráfagas, despliegue dinámico, seguridad, PDF p. 14). Las simplificaciones del modelo se enuncian como supuestos («For simplicity», PDF p. 9; retardo intraservidor «not considered», PDF p. 4) |
| G6 | Parcial | 0,5 | «our approaches significantly outperform baseline algorithms in both delay and energy consumption» (PDF p. 1) = Figs. 7–12 (PDF pp. 12–13). «Our queuing network model enables accurate end-to-end time analysis» (PDF p. 1) es una afirmación de validez del modelo que el cuerpo no contrasta con ninguna referencia (PDF pp. 4–14): la prueba cubre parte de lo afirmado (R5) |
| P1 | Sí | 1 | Modelos de servidores, despliegue, enrutamiento, retardo y energía (ecs. 1–25, PDF pp. 4–9), estados, acciones y recompensa (PDF p. 7), Algoritmos 1 y 2 con entradas y salidas (PDF pp. 9–10), hiperparámetros (Tabla III, PDF p. 11); supuestos: servidores sin fallos y un núcleo por instancia (PDF p. 4), colas M/M/C con llegadas de Poisson (PDF p. 6) |
| P2 | Sí | 1 | Simulación que pone a prueba los dos algoritmos con resultados de retardo, energía, coste de despliegue y tiempo de ejecución (Figs. 7–13, PDF pp. 12–14) |
| P3 | Sí | 1 | Compara con RSDQL [11], AP [31] y Holu [22], publicadas (PDF p. 10) |
| P4 | No | 0 | Simulación que informa servidores, núcleos, cadenas y tasas, y la energía básica con fuente («85/MJ [3]», PDF p. 9), pero no imprime β_v ni las frecuencias de CPU del modelo (PDF pp. 9–11). Caso entre columnas: regla 4 (no se cumple ninguna condición de Sí) |
| P5 | NA | — | R1: «extensive trace-driven simulations» (PDF p. 10); no se ejecuta el sistema en hardware |
| M1 | Parcial | 0,5 | Modelo W_p = β_v·U_v·f_i² más W_b por servidor, sumado a la red (ecs. 22–23, PDF p. 9), tratado como modelo; W_b con valor y fuente, β_v sin valor (PDF p. 9) |
| M2 | Parcial | 0,5 | «the presented results represent the averages across 200 sets of independent experiments» (PDF p. 10; PDF p. 11); dispersión solo en los diagramas de caja de valle (Figs. 8, 10 y 12, PDF pp. 12–13), sin decir qué recogen; en pico solo medias (Figs. 7, 9 y 11, PDF pp. 12–13) |
| M3 | Parcial | 0,5 | Trazas de Alibaba (PDF p. 10), tasa media de llegada 10 en pico y [4, 8] en cinco franjas de valle, 40 cadenas (PDF pp. 10–11); no se informa la duración simulada |
| M4 | Parcial | 0,5 | El reposo del modelo se declara (W_b, «the energy consumed by the edge server in an idle state», PDF p. 5) con valor y cita, pero como simplificación: «For simplicity, this paper considers basic energy consumption as 85/MJ [3]» (PDF p. 9) |
| M5 | No | 0 | La energía de las figuras va en MJ (PDF pp. 12–13), pero la energía básica se escribe «85/MJ» (PDF p. 9) y no hay unidad funcional: la energía total de la red (ec. 23) no se refiere a un período, una petición ni una ventana declarados (PDF pp. 9–11) |
| M6 | No | 0 | Las diferencias de energía del resumen y la conclusión se apoyan en porcentajes sobre medias («energy consumption gains of 12.6% (Holu), 14.6% (RSDQL), and 21.8% (AP)», PDF p. 13) y en diagramas de caja sin prueba |
| M7 | No | 0 | No se enlaza código ni datos propios (PDF pp. 1–14); solo se cita el repositorio público de trazas de Alibaba (ref. [3], PDF p. 14) |

**Rigor (G + tipo):** 0,55 (5,5 / 10)
**Metrología (M):** 0,29 (2,0 / 7)
**Global:** 0,44 (7,5 / 17) → banda baja

**Observaciones:**

- G5 (valor menor No; alternativo Parcial, si los supuestos «for simplicity» se leen como limitaciones mencionadas de pasada): global 8,0/17 = 0,47 → baja.
- G6 (valor menor Parcial; alternativo Sí, si «accurate end-to-end time analysis» se lee como descripción del modelo y no como afirmación de validez): global 8,0/17 = 0,47 → baja. R5 no dice si una afirmación de precisión de un modelo propio que forma parte de la propuesta es una afirmación de validez; se resolvió aplicando R5 por analogía, la lectura conservadora.
- P4 (valor menor No; alternativo Parcial, si basta con informar parte de los parámetros con su fuente): global 8,0/17 = 0,47 → baja.
- M4 (valor menor Parcial; alternativo Sí, si el valor con cita basta como justificación pese a presentarse como simplificación): global 8,0/17 = 0,47 → baja.
- M5 (valor menor No; alternativo Parcial, si la unidad funcional se infiere del método como energía del escenario simulado): global 8,0/17 = 0,47 → baja.
- M7 (valor menor No; alternativo Parcial, si el enlace a las trazas de entrada cuenta como enlace a una parte de los datos): global 8,0/17 = 0,47 → baja.
- Con las seis alternativas a la vez, global 10,5/17 = 0,62 → media. Ninguna alternativa sola cambia la banda.
- G4: la discrepancia de la Fig. 9(a) se obtiene leyendo la figura, con precisión aproximada; el orden entre Holu y RSDQL no depende de esa precisión.
- Toda la energía es calculada con un modelo dentro de una simulación; no hay medición. Se anota para la síntesis.
- Relación de autoría y línea: mismo grupo (Huazhong University of Science and Technology; Hu, Peng) y mismo primer autor que `NWDYEGS9`, que lo cita; `R3BKH983` también lo cita. Comparten el modelo de colas de Jackson multiinstancia y las trazas de Alibaba. A efectos de §7.3 cuentan como una sola línea.
