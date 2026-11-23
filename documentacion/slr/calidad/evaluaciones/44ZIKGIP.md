# Calidad · `44ZIKGIP` · primera evaluación

**Estudio:** Dong, Huo, Zhang, Zhang, Hao, Hu y Chen, 2024, *Reinforcement Learning Based Edge Microservice Migration Strategy under Resource Constraints*
**PDF leído:** adjunto `6NNXBAA8` (`44ZIKGIP.pdf`), PDF pp. 1–9 (referencias omitidas), versión publicada (pie editorial de MoNeTeC 2024 con DOI 10.1109/MoNeTec60984.2024.10768109, PDF p. 1)
**Tipo:** P, porque el aporte es un algoritmo propio (MSM-T, TD3 con GRU y atención en la red actora) y un modelo de sistema de migración de microservicios
**Bloque M:** aplica (energía del sistema calculada con un modelo analítico de cómputo y de migración, ecs. 12–14)

| Ítem | Respuesta | Valor | Evidencia (PDF p. N) |
|---|---|---:|---|
| G1 | Parcial | 0,5 | Objetivo genérico: «we construct a microservice migration system architecture to solve this problem with the goal of minimizing latency and energy consumption» (PDF p. 1) y «minimize these two performance metrics as an optimization objective» (PDF p. 1); no hay preguntas ni la propiedad que debe demostrar la validación (§V, PDF p. 6) |
| G2 | Parcial | 0,5 | (1) Migración de microservicios entre servidores edge de microestaciones base (PDF pp. 2–3); (3) un usuario, cinco servidores edge, petición de 3,5 MB, microservicios de 5 a 10 GB (PDF p. 6). Falta (2): se da la configuración simulada (100 Mbps, 2 Gbps, 10 GHz, 100 GB, PDF p. 6), pero ni la herramienta de simulación con su versión ni el hardware (§V.A, PDF p. 6) |
| G3 | Parcial | 0,5 | Comparación con DDPG, TD3 y SAC en tres escenarios (recursos, tamaño de petición, velocidad del usuario) y análisis de la tasa de aprendizaje (PDF pp. 6–9): adecuada al objetivo, pero no repetible: faltan los valores de μ_com, μ_mig, ω1 y ω2 (PDF pp. 4–5), el número de tipos de microservicio K y la duración del paso Δt (PDF pp. 2–3, 6) |
| G4 | Parcial | 0,5 | Los hallazgos se apoyan en las Figs. 4–9 (PDF pp. 7–8) y las cifras de la conclusión son la media de las tres de los escenarios (latencia (21,31 + 18,63 + 15,17) / 3 = 18,37 %; energía (18,51 + 14,13 + 28,63) / 3 = 20,42 %, PDF pp. 8–9). El cuerpo se contradice en la unidad del factor del primer escenario: «2GB to 10GB» en el texto frente a «Edge cloud computing resources (GHz)» en el eje de las Figs. 4–5 y 10 GHz en la configuración (PDF pp. 6–8); no cambia la conclusión |
| G5 | No | 0 | Introducción, modelo, algoritmo, evaluación y conclusión (§I–VI, PDF pp. 1–9): no hay sección ni párrafo de amenazas o limitaciones; la conclusión no declara ninguna (PDF p. 9) |
| G6 | Sí | 1 | El resumen no da cifras y afirma que «our algorithm reduces user request latency and system energy consumption, while enhancing QoS compared to current approaches» (PDF p. 1); el cuerpo lo muestra frente a DDPG, TD3 y SAC (Figs. 4–9 y texto, PDF pp. 7–9). La QoS se lee como la combinación de latencia y energía que el artículo usa como objetivo (PDF pp. 2–3) |
| P1 | Sí | 1 | Modelo de sistema, de migración y de coste (ecs. 1–19), MDP con estado, acción y recompensa (ecs. 20–23) y Algoritmo 1 con entradas, salida y pasos (PDF pp. 2–7); supuestos explícitos (parámetros constantes en cada paso, migración solo entre servidores edge, PDF p. 3) |
| P2 | Sí | 1 | Simulación que pone a prueba el algoritmo con resultados de latencia y energía en tres escenarios (PDF pp. 6–9) |
| P3 | Sí | 1 | Comparación con algoritmos publicados: DDPG [24], TD3 [25] y SAC [26] (PDF p. 6) |
| P4 | No | 0 | Simulación con algunos valores (velocidades de red, 10 GHz, 100 GB, 3,5 MB, PDF p. 6) sin fuente citada ni calibración, y sin los coeficientes de energía μ_com y μ_mig (PDF p. 4) |
| P5 | NA | — | La validación es una simulación; no ejecuta el sistema en hardware (R1) (PDF p. 6) |
| M1 | Parcial | 0,5 | Modelo de energía de cómputo C_com = μ_com·(f_now)²·s·η y de migración C_mig proporcional a los datos migrados (ecs. 12–14, PDF p. 4), con alcance declarado («the energy consumption of the system mainly involves the energy consumption of the migration itself and the computing energy consumption of the request», PDF p. 4) y tratado como modelo; no se dan los valores de μ_com ni μ_mig (PDF pp. 4, 6) |
| M2 | No | 0 | Evaluación §V (PDF pp. 6–9): «the experiment is run 5000 times, and the results are averaged every ten times» (PDF p. 6) describe episodios de entrenamiento; para las comparaciones de las Figs. 4–9 solo se informa el valor al converger, sin número de repeticiones independientes ni dispersión (PDF pp. 7–8). El modelo no se declara determinista |
| M3 | Parcial | 0,5 | Carga simulada en parte: un usuario móvil con movimiento aleatorio, una petición de 3,5 MB (o de tamaño variable) y velocidades de 5 a 25 m/s, con 50 pasos por episodio (PDF pp. 3, 6, 8); falta la duración del paso Δt y el modelo de movilidad |
| M4 | No | 0 | El modelo de energía (ecs. 12–14, PDF p. 4) no tiene término de reposo ni potencia estática, y el texto no declara que no simule carga (§III.C y §V.A, PDF pp. 3–6) |
| M5 | No | 0 | Los ejes de energía de las Figs. 5, 7 y 9 rotulan «System energy» sin unidad (PDF p. 8) y el texto da solo porcentajes; no hay unidad funcional declarada (energía total del sistema, ec. 14, PDF p. 4) |
| M6 | No | 0 | La conclusión afirma «the total system energy consumption by 20.42%» (PDF p. 9) y el cuerpo da solo porcentajes medios (PDF pp. 8–9), sin prueba ni intervalo |
| M7 | No | 0 | Texto completo y conclusión (PDF pp. 1–9): no se enlaza código ni datos |

**Rigor (G + tipo):** 0,60 (6,0 / 10)
**Metrología (M):** 0,14 (1,0 / 7)
**Global:** 0,41 (7,0 / 17) → banda baja

**Observaciones:**

- G1 (valor menor Parcial; alternativo Sí, si «minimizing latency and energy consumption» frente a enfoques actuales se acepta como propiedad comprobable): global 7,5/17 = 0,44 → baja.
- M2 (valor menor No; alternativo Parcial, si los 5000 episodios promediados de diez en diez se aceptan como repeticiones sin dispersión): global 7,5/17 = 0,44 → baja. Con las dos alternativas, 8,0/17 = 0,47 → baja. La banda no cambia con ninguna alternativa.
- G6: «enhancing QoS» se juzgó con la lectura de que la QoS del artículo es la combinación de latencia y energía que optimiza (PDF pp. 2–3); no hay otra métrica de QoS en el cuerpo.
- Toda la energía es calculada con un modelo analítico cuyos coeficientes no se informan; no hay medición. Se anota para la síntesis.
- No se ve relación de autoría con otro estudio de la revisión en el texto leído.
