# Calidad · `ETCED4GD` · primera evaluación

**Estudio:** Canali, Di Modica, Faenza, Foschini, Lancellotti y Scotece, 2026, *OptiFog: A Framework to Optimize the Placement of Microservices in Fog Scenarios*
**PDF leído:** adjunto `PNZ7J4UG` (`ETCED4GD.pdf`), PDF pp. 1–12 (referencias omitidas), versión no determinable (cabecera de la plantilla genérica de IEEE «JOURNAL OF LATEX CLASS FILES, VOL. 14, NO. 8, AUGUST 2015» y nota de plantilla «Manuscript received April 19, 2005», sin DOI, aviso editorial ni cabecera de repositorio, PDF p. 1; referencia rota «Appendix??», PDF p. 8)
**Tipo:** P, porque el aporte principal es un artefacto propio: el marco OptiFog (perfilador, sonda, resolvedor de colocación, simulador y emulador) con su modelo de colocación
**Bloque M:** aplica (energía de los nodos fog con un modelo lineal en la utilización y comparación de potencia entre modelo, simulación y prototipo)

| Ítem | Respuesta | Valor | Evidencia (PDF p. N) |
|---|---|---:|---|
| G1 | Sí | 1 | «The goal of the experiment is not to prove that the solution found performs better than others. We rather aim to show that the QoS promised by the solution suggested by the analytical model is attainable in a real production environment» (PDF p. 9); además, mostrar que la solución se halla en un tiempo compatible con la dinámica fog (PDF p. 2) |
| G2 | Parcial | 0,5 | (1) Microservicios IoT en cuatro cadenas sobre una federación fog de dos centros con dos nodos cada uno (Tabla III, Fig. 3, PDF pp. 9–10); (3) seis microservicios, cuatro cadenas y cuatro nodos (PDF pp. 9–10). Falta (2): el equipo está identificado (DELL R7525 con AMD EPYC 7413, PDF p. 10), pero OMNeT++, Containernet, Docker y TORCH van sin versión (PDF pp. 8, 12) |
| G3 | Parcial | 0,5 | Contraste de una colocación entre modelo, simulación y emulación, y tiempos de los componentes sobre 50 ejecuciones (PDF pp. 10–11): adecuado para el objetivo, pero no repetible, porque no se informan la carga de la emulación (tasas o concurrencia), Pmin y Pmax, la cuota de CPU de los contenedores ni el número de semillas del simulador (PDF pp. 6, 8, 10) |
| G4 | Parcial | 0,5 | Los errores de tiempo de respuesta y los tiempos de cómputo se apoyan en la Fig. 5a y en cifras del texto (PDF pp. 10–11). Se apoyan solo en argumentación «provides guarantees on the expected QoS even when scaling to medium-to-large deployments» (PDF p. 11, sin despliegues de ese tamaño; remite a [36]) y «the experiment demonstrated that OptiFog can effectively handle the unpredictable dynamics» (PDF p. 12), con un escenario estático. Los datos del prototipo se toman «on a single Fog node» (PDF p. 11) y la Fig. 5b muestra barras de prototipo en F1 y F2 |
| G5 | Parcial | 0,5 | Párrafo de limitaciones en la conclusión: prueba de concepto a pequeña escala y componentes evaluados por separado, sin pruebas integradas (PDF p. 12); y de pasada, dinámicas de Docker que ni el modelo ni la simulación capturan (PDF p. 10) |
| G6 | Parcial | 0,5 | El resumen afirma que OptiFog da «the assurance that the resulting deployments will meet the targeted QoS requirements in real-world scenarios, specifically in terms of service execution time and energy consumption» (PDF p. 1). El cuerpo contrasta el tiempo de respuesta con la emulación (error del 10 % al 20 %, PDF p. 10); para la energía, la referencia es vmstat, que no da potencia, sin describir la conversión (PDF p. 11), y no hay escenario real (R5, prueba para parte de lo afirmado) |
| P1 | Sí | 1 | Arquitectura y componentes (Fig. 1, PDF pp. 4–5), modelo de rendimiento y de energía con su notación (Ecs. 1–12, Tabla II, PDF pp. 5–7), algoritmo genético con codificación, operadores y parámetros (PDF pp. 7, 10), entradas y salidas en JSON de resolvedor y simulador (PDF pp. 7–8), supuestos (llegadas de Poisson, energía lineal en la utilización) |
| P2 | Parcial | 0,5 | OptiFog es una herramienta de evaluación de colocaciones. El tiempo de respuesta del modelo y la simulación se contrasta con la emulación de los contenedores reales (Fig. 5a, PDF pp. 10–11); la potencia se contrasta con un «prototype» medido con vmstat, sin describir cómo se obtiene la potencia (Fig. 5b, PDF p. 11) |
| P3 | Parcial | 0,5 | Se compara el resolvedor genético con AMPL y K-Nitro (misma solución; 6,81 s frente a 79,5 s, PDF pp. 10–11), alternativa publicada para un componente; el marco no se compara con otra herramienta (solo la Tabla I cualitativa, PDF p. 2), y la evaluación declara no buscar comparación (PDF p. 9). Regla 4 |
| P4 | Parcial | 0,5 | Emulación con Containernet de microservicios reales en un servidor DELL R7525, con los parámetros de red y su fuente (estadísticas de GARR: 1 Gbps y 10,9 ms entre centros, 100 Mbps y 2 o 4 ms en los enlaces locales, PDF p. 10) |
| P5 | NA | — | La validación contrasta las predicciones de una sola colocación con su emulación; no hay ejecución de dos o más configuraciones con la misma carga (§VI, PDF pp. 9–11), así que no es un experimento comparativo |
| M1 | Parcial | 0,5 | Modelo lineal en la utilización entre Pmin y Pmax (Ec. 5, PDF p. 6), alcance de nodo fog, sin valores de los parámetros («can be obtained experimentally using the Emulator», PDF p. 6); para el prototipo se nombra vmstat (PDF p. 11), que no es una fuente de potencia; la medición de energía del perfilador «remains a manual process» sin instrumento (PDF p. 8) |
| M2 | No | 0 | La Fig. 5b no informa repeticiones ni dispersión de la potencia (PDF p. 11); el simulador declara «multiple runs … with different random number generator seeds» para un intervalo de confianza (PDF p. 8), sin número ni intervalo impreso para la potencia |
| M3 | Parcial | 0,5 | Generador nombrado (Apache ab en el perfilador y en el emulador, PDF pp. 8–9) y 50 peticiones consecutivas en el perfilado (PDF p. 10); para la emulación de la que sale la potencia no se dan tasa, concurrencia ni duración («while the workload was running», PDF p. 11) |
| M4 | Parcial | 0,5 | El reposo del modelo se declara como parámetro («Idle power consumption of Fog node f», Tabla II, PDF p. 6), sin valor ni justificación |
| M5 | No | 0 | Potencia en vatios rotulada «Power [w]» (Fig. 5b, PDF p. 11); no hay unidad funcional declarada y la carga bajo la que se obtiene no se describe (PDF pp. 10–11) |
| M6 | No | 0 | La conclusión afirma «a small discrepancy between the predicted QoS and the QoS observed in the testbed» (PDF p. 11), con la QoS definida como tiempo de respuesta y energía (PDF p. 5); la discrepancia de potencia de la Fig. 5b no se analiza ni se prueba (PDF p. 11) |
| M7 | Sí | 1 | `https://github.com/rlancellotti/GAFog`, `…/fogchains`, `…/omnet` y `https://gitlab.com/unibo-microservices` (notas 4–7, PDF pp. 8–9) |

**Rigor (G + tipo):** 0,60 (6,0 / 10)
**Metrología (M):** 0,36 (2,5 / 7)
**Global:** 0,50 (8,5 / 17) → banda media

**Observaciones:**

- G5 (valor menor Parcial; alternativo Sí, si el párrafo de la conclusión se acepta como amenazas de validez externa e interna reconocibles por su contenido): global 9,0/17 = 0,53 → media.
- P2 (valor menor Parcial; alternativo Sí, si basta el contraste del tiempo de respuesta con la emulación): global 9,0/17 = 0,53 → media.
- M2 (valor menor No; alternativo Parcial, si las semillas múltiples del simulador cuentan como repeticiones sin dispersión): global 9,0/17 = 0,53 → media.
- M5 (valor menor No; alternativo Parcial, si la unidad funcional se considera inferible del método): global 9,0/17 = 0,53 → media.
- M6 (valor menor No; alternativo NA, si la «small discrepancy» de la conclusión se lee solo como tiempo de respuesta según R4): global 8,5/16 = 0,53 → media.
- La puntuación global queda justo en el umbral de la banda media (8,5/17 = 0,50); ninguna alternativa anotada la baja, pero cualquier medio punto menos la llevaría a baja.
- P5: la validación no es una simulación pura (hay emulación), así que R1 no la cubre de forma literal; se resolvió NA por el propio texto del ítem, porque no se ejecutan dos configuraciones con la misma carga.
- La energía es de modelo con parámetros no informados, y la «potencia» del prototipo se toma con vmstat, que mide utilización. En la Fig. 5b, el prototipo se aparta a ojo del modelo y la simulación en ambos nodos activos (más alto en F1, más bajo en F2; cifras no impresas), y el texto no lo comenta (PDF p. 11). Se anota para la síntesis.
- Versión leída no publicada (manuscrito en plantilla genérica); en la sensibilidad se trata como preprint.
- Relación de línea: el algoritmo genético procede de un trabajo previo del mismo grupo [21] y la escalabilidad remite a [36] (PDF pp. 3, 7, 11); ninguno figura entre las fichas de extracción de la revisión.
