# Calidad · `KEFHR37J` · primera evaluación

**Estudio:** Saboor, Mahmood, Omar, Hassan, Shah y Ahmadian, 2021, *Enabling rank-based distribution of microservices among containers for green cloud computing environment*
**PDF leído:** adjunto `2A8IH7HP` (`KEFHR37J.pdf`), PDF pp. 1–13 (referencias omitidas), versión publicada (Peer-to-Peer Networking and Applications, doi:10.1007/s12083-021-01218-y y aviso de copyright de Springer Nature, PDF p. 1; publicación en línea sin volumen ni folios)
**Tipo:** P, porque el aporte es un método propio (MicroRanker: rango de microservicios por intensidad de interacción y reparto entre centros de datos según su índice de energía verde)
**Bloque M:** aplica (energía y carbono calculados en un simulador propio con un modelo de potencia de servidor y de refrigeración)

| Ítem | Respuesta | Valor | Evidencia (PDF p. N) |
|---|---|---:|---|
| G1 | Parcial | 0,5 | Objetivos genéricos: «propose and evaluated the potential of implementing microservice ranking and orchestration schema» y tres «core objectives» (definir el esquema, minimizar el tráfico, asignar por rango para la energía verde) (PDF p. 2); sin preguntas ni propiedad que deba demostrar la validación |
| G2 | Parcial | 0,5 | (1) Aplicación web en nube con centros de datos geodistribuidos (PDF pp. 5–6); (3) hasta 100 microservicios, uno por contenedor, doce horas de llamadas y cuatro ubicaciones (PDF pp. 11–12). Falta (2): el simulador se nombra con su plataforma («Java EE 8 Platform, along with PostgreSQL 9.2», PDF p. 10), pero no la configuración simulada (número de servidores, P_idle, P_max, CoP, matriz de retardos) (PDF pp. 6–7, 10–13) |
| G3 | Parcial | 0,5 | Comparación de reparto por rango, por rango tras DevOps y aleatorio en simulación (PDF pp. 10–13): adecuada a los objetivos, pero no repetible: no se dan los parámetros del modelo de potencia ni de refrigeración, el número de servidores, el cálculo del carbono a partir de la cuota renovable ni el número de corridas (PDF pp. 6–7, 10–12) |
| G4 | Parcial | 0,5 | Energía, carbono y tiempo de respuesta se apoyan en las Figs. 9–11 con sus cuartiles (PDF pp. 11–13), pero la conclusión afirma que el reparto «also increased the green energy usage» (PDF p. 13) sin ninguna cifra de uso de energía renovable en el cuerpo (solo se infiere del carbono); además, el eje de la Fig. 10 rotula «kgCO2e/kWh» cifras que el texto da en kg (PDF p. 12) |
| G5 | Parcial | 0,5 | Una sola limitación, de validez externa y en la conclusión: «As the proposed system was tested using a custom built data sets, thus the rank-based distribution strategy needs to be tested using real cloud traces» (PDF p. 13) |
| G6 | Sí | 1 | Las cifras del resumen (81,6–87,7 frente a 88,9–95,7 kWh; 5,92–33,31 frente a 17,2–47,35 kg; 29–142 frente a 106–217 ms, PDF p. 1) son los mínimos y máximos impresos en el cuerpo (PDF pp. 11–13); el mecanismo («higher utilization of renewable energy») es el criterio del Algoritmo 1 (PDF p. 8) |
| P1 | Sí | 1 | Modelo de sistema y de potencia (ecs. 1–6, PDF pp. 6–7), método de rango con ejemplo numérico (ecs. 7–10, Figs. 3–4, PDF pp. 7–8), Algoritmos 1–3 con entradas y salidas (PDF pp. 8, 10) y supuestos («Norm 1» a «Norm 3», PDF p. 4) |
| P2 | Sí | 1 | Simulación que pone a prueba el reparto con resultados de energía, carbono y tiempo de respuesta (PDF pp. 10–13) |
| P3 | Parcial | 0,5 | Compara con el reparto aleatorio, la condición sin la propuesta, que se justifica solo como el enfoque habitual: «This is the standard approach followed when no distribution optimization technique is in place» (PDF pp. 9–10); no se compara con ninguna alternativa publicada |
| P4 | No | 0 | Simulación que no informa los valores de P_idle, P_max ni CoP del modelo (ecs. 5–6, PDF p. 7; §5, PDF p. 10); solo las cuotas renovables llevan valor y fuente (BP, PDF p. 12) |
| P5 | NA | — | La validación es una simulación en un entorno propio; no ejecuta el sistema en hardware (R1) (PDF p. 10) |
| M1 | Parcial | 0,5 | Modelo lineal de potencia del servidor entre P_idle y P_max más refrigeración con CoP (ecs. 5–6, PDF p. 7), tratado como estimación («the estimated power consumption of the server», PDF p. 7), alcance declarado (máquinas, refrigeración y red, PDF p. 6); sin valores de los parámetros |
| M2 | Parcial | 0,5 | Diagramas de caja con mínimo, cuartiles y máximo por condición (Figs. 9–11, PDF pp. 12–13), sin decir cuántas corridas («The number of experiments were set to evaluate the three test condition», PDF p. 10; «at any given time», PDF p. 11) |
| M3 | Parcial | 0,5 | Traza propia de «twelve hours of microservice calls» para hasta cien microservicios (PDF p. 11); sin tasa, número de usuarios ni concurrencia |
| M4 | Parcial | 0,5 | El modelo declara el reposo (P_idle en la ec. 5, PDF p. 7) sin dar su valor ni justificarlo |
| M5 | No | 0 | La energía va en kWh y el carbono en kg en el texto (PDF pp. 11–13), pero el eje de la Fig. 10 rotula esas cifras como «kgCO2e/kWh» (PDF p. 12) y la energía se da «at any given time» sin ventana ni unidad funcional declarada (PDF pp. 11–12) |
| M6 | No | 0 | El resumen y la conclusión afirman menos energía y «significantly» menos carbono (PDF pp. 1, 13); solo hay mínimos, cuartiles y máximos, sin prueba ni intervalo (PDF pp. 11–13) |
| M7 | No | 0 | Texto completo (PDF pp. 1–13): no se enlaza código ni datos; los datos son «custom built» (PDF p. 13) |

**Rigor (G + tipo):** 0,60 (6,0 / 10)
**Metrología (M):** 0,29 (2,0 / 7)
**Global:** 0,47 (8,0 / 17) → banda baja

**Observaciones:**

- P3 (valor menor Parcial; alternativo Sí, si «the standard approach followed when no distribution optimization technique is in place» se acepta como justificación de la línea base): global 8,5/17 = 0,50 → media.
- M5 (valor menor No; alternativo Parcial, si el rótulo de la Fig. 10 se toma como errata y la ventana de doce horas como unidad funcional inferible): global 8,5/17 = 0,50 → media. Con las dos alternativas, 9,0/17 = 0,53 → media. La banda cambia con cualquiera de las dos.
- El método describe pools de microservicios desplegados «on their respective container» (PDF p. 2), mientras la «Norm 1» y el montaje fijan un microservicio por contenedor (PDF pp. 4, 11); es una incoherencia de descripción, no de cifras, y no se puntuó aparte.
- Toda la energía y el carbono son simulados con un modelo sin valores de parámetros; no hay medición. Se anota para la síntesis.
- Relación de autoría: mismo primer autor y grupo (Saboor, Hassan y Shah, Universiti Teknologi PETRONAS) que `LDK3MY44`, que cita este estudio como su evaluación de energía y carbono. Cuentan como una sola línea en la confianza por hallazgo.
