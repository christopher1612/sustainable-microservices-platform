# Calidad · `2PLYRDJJ` · segunda evaluación

**Estudio:** Toczé y Nadjm-Tehrani, 2025, «Energy Metrics for Edge Microservice Request Placement Strategies»
**PDF leído:** adjunto `ZH8FA62C` (2PLYRDJJ.pdf), pp. 1–15, versión preprint (arXiv:2503.09450v1)
**Tipo:** P, porque el aporte declarado son dos métricas de energía y una formulación ILP propia del problema de colocación (PDF pp. 1–2, «contributions»), validadas por simulación; las dos métricas son variantes de la propia propuesta, no tratamientos de un sistema ajeno
**Bloque M:** aplica, porque el modelo calcula energía con valores de potencia (ecs. 4–7, tabla 2)

| Ítem | Respuesta | Valor | Evidencia (PDF p. N) |
|---|---|---:|---|
| G1 | Sí | 1 | p. 1: «Our goal is to investigate whether the choice of energy metric results in different placement decisions and if so, what are the characteristics of the difference obtained and which factors influence it»; propiedad comprobable para la validación |
| G2 | Sí | 1 | (1) colocación de peticiones de microservicios en el borde, servicio de realidad mixta (pp. 2, 6); (2) Gurobi 11.0.3 en Surface Laptop 5, i7-1265U, 16 GB, y configuración simulada en tablas 2–3 (pp. 6–7); (3) topología Abilene, 4 funciones, 2–6 instancias por función, 10 560 corridas (pp. 6–7) |
| G3 | Sí | 1 | pp. 6–8, §5 y tabla 4: grupos de 40 escenarios aleatorios por nivel de carga y objetivo, doce tipos de grupo; código y resultados publicados (p. 7, nota 2). El diseño responde a la pregunta (¿cambian las colocaciones según la métrica?) |
| G4 | Sí | 1 | Los hallazgos del resumen y de la conclusión (p. 11) se apoyan en figs. 1, 3, 4, 5 y tabla 6 (pp. 7–10). Cifras de la tabla 5 (p. 8) cuadran con el texto (p. 7): 2289 − 2240 = 49 J, 49/2240 = 2,2 %; 906 − 850 = 56 J, 56/850 = 6,6 %. La lectura de §6.4 (Marginal favorece dispositivos cercanos) se matiza en §6.5.2 y la conclusión sigue a §6.5.2 |
| G5 | Parcial | 0,5 | Discusión, pp. 10–11: escala pequeña elegida a propósito y ILP no aplicable en la práctica por tiempo de resolución; p. 9: «it has to be further investigated whether this is also the case in general». No hay sección de amenazas; solo limitaciones de alcance y aplicabilidad |
| G6 | Sí | 1 | Resumen (p. 1): «Our simulations show that using different energy metrics indeed results in different request placements»; fig. 1 (p. 7) y figs. 3–4 (pp. 9–10) lo muestran. Sin cifras en el resumen |
| P1 | Sí | 1 | pp. 2–5: modelo del sistema, supuestos (§2.4, p. 2), variables de decisión, función objetivo y restricciones 9–24 (pp. 4–6), entradas en tablas 2–3 (p. 6), salida = colocación |
| P2 | Sí | 1 | pp. 6–10: simulación de 10 560 corridas con resultados (figs. 1, 3–6, tabla 6). La propuesta es una estrategia de colocación, no una herramienta de evaluación |
| P3 | Parcial | 0,5 | Se comparan las dos métricas propias (Overall frente a Marginal); la Overall se presenta como la forma tradicional (p. 4, «inline with traditionally used energy consumption metrics») pero no se compara con una alternativa publicada ni con colocación por latencia |
| P4 | Parcial | 0,5 | Simulación con valores de parámetros y su fuente: tabla 2 (p. 6) y «The energy values are taken from the measurements performed by Ahvar et al. [1]» (p. 6) |
| P5 | No | 0 | La validación compara dos configuraciones con los mismos escenarios y 40 repeticiones. §5 (pp. 6–7): no se informa orden, calentamiento, enfriamiento ni aislamiento |
| M1 | Sí | 1 | Modelo con valores y fuente (tabla 2, Ahvar et al., perfil Parasilo, fig. 2, p. 8); alcance: dispositivo completo (estático + dinámico) y enlace (NIC de ambos extremos) (p. 3); se presenta como modelo («we model the energy consumed», p. 3) |
| M2 | Sí | 1 | No se declara determinista: 40 escenarios aleatorios por condición (p. 7); dispersión por condición en percentiles 10/90 (tabla 6, p. 9) y diagramas de violín por nivel de carga e instancias (apéndice A.1, p. 13) |
| M3 | Sí | 1 | Carga simulada: utilización de dispositivos y enlaces extraída de N(media 0–100, DE 10 o 30) (pp. 6, 8); una petición por corrida con tamaños y plazo de la tabla 3 (p. 6) |
| M4 | Sí | 1 | Potencia en reposo declarada (98 W, tabla 2) y justificada con mediciones de Ahvar et al.; p. 3 explica que se toma el reposo del dispositivo entero como peor caso |
| M5 | Sí | 1 | J para energía, W para potencia (tablas 2 y 5); unidad funcional declarada: energía por petición colocada (§3.3, p. 4; tabla 5) |
| M6 | No | 0 | Las diferencias del resumen y de la conclusión (más colocaciones distintas con más heterogeneidad e instancias) se apoyan en recuentos y percentiles (figs. 3–4, tabla 6, pp. 9–10); sin prueba de hipótesis ni IC |
| M7 | Sí | 1 | p. 7, nota 2: repositorio en gitlab.liu.se y artefacto en Zenodo [24] con código y resultados |

**Rigor (G + tipo):** 0,77 (8,5 / 11)
**Metrología (M):** 0,86 (6 / 7)
**Global:** 0,81 (14,5 / 18) → banda alta

**Observaciones:**
- P3: dudé entre Parcial y Sí (la Overall como línea base tradicional justificada). Con Sí, global 15/18 = 0,83, banda alta.
- P5: se aplicó porque la validación es una comparación de dos configuraciones con repeticiones; los controles de E3 (calentamiento, enfriamiento, aislamiento) tienen poco sentido en un ILP. Con NA, global 14,5/17 = 0,85, banda alta.
- M6: el estudio no afirma una diferencia de energía entre condiciones como resultado principal sino una diferencia de decisiones; se juzgó igualmente porque la conclusión afirma diferencias entre condiciones de carga e instancias.

## Normalización del 2026-11-14

Sección añadida el 2026-11-18, al adoptar los autores las reglas de aplicación (`../reglasDeAplicacion.md`, §5). La tabla de ítems de arriba y su puntuación son el resultado de la segunda evaluación tal como se escribió, sobre el que se calculó el acuerdo (`../acuerdo.md`), y no se modifican; aquí se da el resultado normalizado. Se informan siempre los dos.

| Ítem | Original | Normalizado | Regla | Evidencia o motivo |
|---|---|---|---|---|
| P5 | No | NA | R1 | La validación resuelve un ILP con Gurobi sobre un sistema modelado (Tablas 2–3); cada «run» es un escenario de carga aleatorio («Each run corresponds to a different random load scenario», PDF p. 6): no hay ejecución en hardware a la que apliquen los controles de E3 |
| M6 | No | NA | R4 | El resumen y la conclusión afirman diferencias de decisiones de colocación entre métricas (PDF pp. 1, 11), no diferencias de energía entre condiciones; la propia ficha lo anota en Observaciones |

**Rigor normalizado:** 0,85 (8,5 / 10)
**Metrología normalizada:** 1,00 (6,0 / 6)
**Global normalizado:** 0,91 (14,5 / 16) → banda alta (original: 0,81, banda alta)
