# Calidad · `2PLYRDJJ` · primera evaluación

**Estudio:** Toczé y Nadjm-Tehrani, 2025, *Energy Metrics for Edge Microservice Request Placement Strategies*
**PDF leído:** adjunto `ZH8FA62C` (`2PLYRDJJ.pdf`), PDF pp. 1–11 y apéndices (pp. 12–15; referencias omitidas), versión preprint (arXiv 2503.09450v1, cabecera de PDF p. 1). No es la versión de ICPE
**Tipo:** P, porque el aporte son dos métricas de energía propias y una formulación ILP del problema de colocación de peticiones
**Bloque M:** aplica (energía calculada con un modelo estático más dinámico por dispositivo y enlace)

| Ítem | Respuesta | Valor | Evidencia (PDF p. N) |
|---|---|---:|---|
| G1 | Sí | 1 | «Our goal is to investigate whether the choice of energy metric results in different placement decisions and if so, what are the characteristics of the difference obtained and which factors influence it» (PDF p. 1): propiedad comprobable de la evaluación |
| G2 | Sí | 1 | (1) Colocación de peticiones de un servicio de cuatro funciones en una red edge con la topología de Abilene (PDF p. 6); (2) Surface Laptop 5 con i7-1265U, 16 GB y Gurobi 11.0.3, con la configuración simulada en las Tablas 2–3 (PDF pp. 6–7); (3) 2, 4 o 6 instancias por función y 10 560 ejecuciones (PDF pp. 6–7) |
| G3 | Sí | 1 | Grupos de 40 ejecuciones por nivel de carga y objetivo, doce tipos de grupo que varían heterogeneidad, instancias y dispositivo de entrada (Tabla 4, PDF pp. 6–8); solución óptima con ILP; código y resultados publicados (PDF p. 7) |
| G4 | Sí | 1 | Los hallazgos se apoyan en las Figs. 1, 3–6 y la Tabla 6 (PDF pp. 7–10) y en los apéndices (Figs. 7–15, PDF pp. 13–15); la diferencia con la sugerencia de la p. 9 («Marginal may favor closer devices ... needs to be investigated further») se resuelve en la p. 10 y la conclusión sigue a esta última |
| G5 | Parcial | 0,5 | No hay sección de amenazas; la discusión menciona de pasada limitaciones del enfoque (escala pequeña, tiempo del solucionador frente al plazo de 100 ms) (PDF p. 11) |
| G6 | Sí | 1 | «Our simulations show that using different energy metrics indeed results in different request placements» (PDF p. 1) = Figs. 1, 3 y 4 (PDF pp. 7–10) |
| P1 | Sí | 1 | Modelo de sistema, modelos de energía (Ecs. 4–8), métricas, formulación ILP completa con su notación y supuestos (PDF pp. 2–6, Tabla 1) |
| P2 | Sí | 1 | Simulación que pone a prueba las dos estrategias con resultados (PDF pp. 7–10); las métricas son objetivos de decisión, no un instrumento de medición que haya que contrastar |
| P3 | Parcial | 0,5 | Compara las dos métricas propuestas entre sí; la «overall» se presenta como la métrica tradicional («inline with traditionally used energy consumption metrics», PDF p. 4), pero no se compara con una colocación sin objetivo energético ni con un enfoque publicado |
| P4 | Parcial | 0,5 | Simulación con los valores de los parámetros y su fuente: potencias de reposo y dinámica tomadas de las mediciones de Ahvar et al. (Tabla 2 y Fig. 2, PDF pp. 3, 6, 8) |
| P5 | NA | — | La comparación es entre soluciones de un ILP sobre escenarios de carga aleatorios; no hay corridas físicas a las que apliquen los controles de E3 (mismo criterio que `KGNC2NVS`) |
| M1 | Sí | 1 | Modelo estático más dinámico con el perfil por tramos del servidor Parasilo (Ahvar et al.) y sus valores (98 W en reposo, 143 W a plena carga; enlaces 1 W y 9 W) (PDF pp. 3, 6, 8); alcance: dispositivo y enlace por función e instancia; tratado como modelo («we model the energy consumed», PDF p. 3) |
| M2 | Sí | 1 | 40 ejecuciones con carga aleatoria por condición (PDF pp. 6–7) y distribuciones por nivel de carga y disponibilidad (violines de las Figs. 7–8, PDF p. 13; percentiles en la Tabla 6, PDF p. 9) |
| M3 | Sí | 1 | Carga simulada definida: niveles de utilización por dispositivo y enlace con N(media, 10 o 30), una petición por ejecución con sus características (Tabla 3) (PDF pp. 6–8) |
| M4 | Sí | 1 | El reposo del modelo se declara (98 W por dispositivo, 1 W por enlace) y se justifica con las mediciones de Ahvar et al. (PDF pp. 3, 6) |
| M5 | Sí | 1 | J y W usados correctamente, con la unidad de trabajo escrita: energía por petición de servicio (Tabla 5, PDF p. 8; §3.3, PDF p. 4) |
| M6 | No | 0 | Las diferencias del resumen y la conclusión (más colocaciones distintas con más heterogeneidad y más instancias) se apoyan solo en recuentos y percentiles (PDF pp. 8–10) |
| M7 | Sí | 1 | `https://gitlab.liu.se/ida-rtslab/public-code/2024_energy-aware_placement` y artefacto en Zenodo (PDF p. 7) |

**Rigor (G + tipo):** 0,85 (8,5 / 10)
**Metrología (M):** 0,86 (6,0 / 7)
**Global:** 0,85 (14,5 / 17) → banda alta

**Observaciones:**

- P3 (valor menor Parcial; alternativo Sí, si la métrica «overall» se acepta como línea base justificada): global 15,0/17 = 0,88 → alta. La banda no cambia con ninguna alternativa.
- Toda la energía es calculada con un modelo; la puntuación metrológica alta refleja que el modelo declara sus valores y su fuente (lecturas para modelos de M1–M4), no que haya medición. Se anota para la síntesis.
- El estudio no trata autoscaling ni réplicas: asigna cada petición a instancias ya desplegadas (PDF p. 1).

## Normalización del 2026-11-14

Sección añadida después de la evaluación, al normalizar la aplicación del instrumento entre lotes (`../reglasDeAplicacion.md`). La tabla de ítems de arriba y su puntuación son el resultado original y no se modifican; aquí se da el resultado normalizado. Se informan siempre los dos.

| Ítem | Original | Normalizado | Regla | Evidencia o motivo |
|---|---|---|---|---|
| M6 | No | NA | R4 | El resumen y la conclusión afirman diferencias de decisiones de colocación entre métricas (PDF pp. 1, 11), no diferencias de energía entre condiciones |

**Rigor normalizado:** 0,85 (8,5 / 10)
**Metrología normalizada:** 1,00 (6,0 / 6)
**Global normalizado:** 0,91 (14,5 / 16) → banda alta (original: 0,85, banda alta)
