# Calidad · `SXLVYU7M` · primera evaluación

**Estudio:** Khanna, Negi, Sah, Dewangan y Londhe, 2025, *Carbon-Aware Microservices Scheduling: Machine Learning for Sustainable Cloud-Native Applications*
**PDF leído:** adjunto `88QXQ7M3` (`SXLVYU7M.pdf`), PDF pp. 1–6 (referencias omitidas), versión publicada (ICAAIC 2025, pie de IEEE con doi:10.1109/ICAAIC64647.2025.11331008, PDF p. 1)
**Tipo:** P, porque el aporte es un artefacto propio: una tubería de tres modelos (pronosticador TCN con atención, oráculo de colocación con GNN y controlador MARL con restricciones)
**Bloque M:** aplica (afirma ahorros de energía y de emisiones y las figuras dan energía en kWh y emisiones en kg CO2e calculadas con modelos de potencia)

| Ítem | Respuesta | Valor | Evidencia (PDF p. N) |
|---|---|---:|---|
| G1 | Parcial | 0,5 | «The goal is to reduce carbon emissions and maintain service reliability across the distributed cloud environments» (PDF p. 1): objetivo genérico, sin pregunta ni hipótesis ni propiedad que deba demostrar la validación |
| G2 | No | 0 | Solo el dominio («Kubernetes clusters that can be spread across several AWS regions», PDF p. 1). Propuesta §II, resultados §III y conclusión §IV (PDF pp. 2–6): no se nombra aplicación, regiones, hardware, simulador ni versión alguna, ni el número de servicios o el tamaño de la carga |
| G3 | Parcial | 0,5 | Validación por etapas descrita en un párrafo: el controlador «is trained in a simulator built from real workload traces and power models, and then validated under unseen scenarios including traffic bursts and carbon spikes» (PDF p. 2); comparación con líneas base y ablación (Figs. 1, 5–8, PDF pp. 4–6). Sin trazas, simulador, regiones, número de corridas ni hiperparámetros: no se puede repetir |
| G4 | Parcial | 0,5 | Los hallazgos comparativos se apoyan en las Figs. 1–8 (PDF pp. 4–6), sin cifras en el texto; «The Kubernetes clusters deployed on the AWS regions show the feasibility of this pipeline» (PDF p. 6) no se apoya en ningún dato del cuerpo, que no describe ese despliegue |
| G5 | No | 0 | Introducción, §II, §III y §IV (PDF pp. 1–6): no hay amenazas ni limitaciones; la conclusión solo da trabajo futuro («finer energy metering», PDF p. 6) |
| G6 | Parcial | 0,5 | El resumen afirma «significant emissions and energy savings when compared to the carbon ignorant auto scaling and human schedulers» (PDF p. 1). El cuerpo muestra emisiones frente a «Carbon-Unaware Autoscaling» y «Carbon-Greedy Heuristic» (Fig. 1, PDF p. 4) y energía en kWh frente a «Baseline» (Fig. 8, PDF p. 6); la energía frente a la heurística y los planificadores humanos no aparecen. Se muestra parte de lo afirmado (regla 4) |
| P1 | Sí | 1 | Los tres modelos con sus ecuaciones (1)–(II.39), entradas (rasgos de servicios, aristas y regiones), salidas (probabilidades de colocación, acciones «replica scaling, VPA hints, placement/migration choice, and time-shift of flexible jobs») y restricciones (máscaras de factibilidad, relajación lagrangiana) (PDF pp. 2–4) |
| P2 | Sí | 1 | Resultados de la propuesta frente a líneas base y ablación: frente de Pareto, carbono por petición, error de pronóstico, latencia, violaciones y coste (Figs. 1–8, PDF pp. 4–6) |
| P3 | Parcial | 0,5 | Compara con «Carbon-Unaware Autoscaling», «Carbon-Greedy Heuristic», ARIMA, colocación heurística y aleatoria y RL sin restricciones (Figs. 1, 3, 5, 7, 8, PDF pp. 4–6), sin describirlas ni justificarlas; la única publicada (ARIMA, Fig. 3, PDF p. 5) compara solo el pronosticador |
| P4 | No | 0 | Simulador «built from real workload traces and power models» (PDF p. 2) sin valores ni fuente de los parámetros; el despliegue en AWS solo se afirma en el resumen y la conclusión (PDF pp. 1, 6), sin descripción en el cuerpo |
| P5 | No | 0 | R1: el PDF no establece si hubo ejecución (simulador en PDF p. 2; Kubernetes en AWS en PDF pp. 1, 6), así que se puntúa. §II–§III (PDF pp. 2–6): ningún control de E3 informado |
| M1 | Parcial | 0,5 | «power models» (PDF p. 2) y, en el oráculo, «κs is a service-specific compute intensity (J/request), ηr is a region energy factor» con energía por bit entre regiones (ecs. 17–18, PDF p. 3): alcance por servicio y región más red entre regiones, tratado como modelo; el simulador no se nombra y no se da ningún valor de parámetro |
| M2 | No | 0 | Figs. 1, 2 y 8 (PDF pp. 4–6) y texto (PDF pp. 2–6): no se informan repeticiones ni dispersión de energía o emisiones; el modelo no se declara determinista |
| M3 | Parcial | 0,5 | «real workload traces» (PDF p. 2), «synthetic workloads that simulate real-world traffic» (PDF p. 6), un día completo en la Fig. 2 y tráfico entre regiones de 50 a 300 MB/s en la Fig. 5 (PDF p. 5); no se nombran la traza ni el generador ni la tasa |
| M4 | No | 0 | El modelo de cómputo (ec. 17, PDF p. 3) no tiene término de reposo y no se declara ningún consumo en reposo (PDF pp. 2–6) |
| M5 | Parcial | 0,5 | «Energy (kWh)» y emisiones en «kg CO2e» (Fig. 8, PDF p. 6) y «Carbon per 1000 requests (kg CO2e)» (Fig. 2, PDF p. 5): unidades correctas; la unidad de trabajo acompaña al carbono, pero la energía de la Fig. 8 es un total sin ventana ni carga declaradas |
| M6 | No | 0 | Las diferencias de energía y emisiones del resumen y la conclusión («significant decreases in emissions and energy consumption», PDF p. 6) se apoyan solo en figuras, sin prueba ni intervalo (PDF pp. 4–6) |
| M7 | No | 0 | No hay enlace a código, datos ni configuración (PDF pp. 1–6) |

**Rigor (G + tipo):** 0,41 (4,5 / 11)
**Metrología (M):** 0,21 (1,5 / 7)
**Global:** 0,33 (6,0 / 18) → banda baja

**Observaciones:**

- P3 (valor menor Parcial; alternativo Sí, si ARIMA se acepta como alternativa publicada aunque solo compare el pronosticador): global 6,5/18 = 0,36 → baja.
- M5 (valor menor Parcial; alternativo Sí, si basta la unidad de trabajo escrita para el carbono): global 6,5/18 = 0,36 → baja. La banda no cambia con ninguna alternativa, ni con todas a la vez (7,0/18 = 0,39).
- Toda la energía y el carbono salen de modelos de potencia dentro de un simulador que no se describe; no hay medición. El cuerpo no imprime ninguna cifra en el texto: los valores solo se leen en las figuras. Se anota para la síntesis.
- Caso no previsto con claridad: P5 depende de si hubo ejecución, y el PDF dice a la vez que el controlador se valida en un simulador (PDF p. 2) y que la tubería se implementa en Kubernetes sobre AWS (PDF pp. 1, 6). Se aplica la parte de R1 para un PDF que no permite saber si hubo ejecución: P5 se puntúa.
- No se ve relación de autoría ni de línea con otro estudio de la revisión.
