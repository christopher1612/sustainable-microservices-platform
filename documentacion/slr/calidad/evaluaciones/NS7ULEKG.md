# Calidad · `NS7ULEKG` · primera evaluación

**Estudio:** Koufakis, Poetoehena, van Engers y Oprescu, 2026, *An Empirical Study of Energy Efficiency Monitoring for Container-Based Data Exchange Systems*
**PDF leído:** adjunto `GW5HX46P` (`NS7ULEKG.pdf`), PDF pp. 1–8 completas, versión publicada (GREENS ’26, doi:10.1145/3786148.3788628, PDF p. 1)
**Tipo:** P, porque el aporte principal es una canalización propia de monitorización y diagnóstico energético aplicada a DYNAMOS, con dos optimizaciones derivadas; la validación es un experimento comparativo, por lo que puntúa P5
**Bloque M:** aplica (energía por contenedor con Kepler)

| Ítem | Respuesta | Valor | Evidencia (PDF p. N) |
|---|---|---:|---|
| G1 | Parcial | 0,5 | Objetivo genérico sin preguntas: «We address this challenge by investigating energy efficiency optimizations for data exchange archetypes» y presentar una canalización (PDF p. 1); la propiedad que debe mostrar la evaluación (menos energía que el original) solo se infiere («the optimizations are evaluated against their original counterparts», PDF p. 2) |
| G2 | Parcial | 0,5 | (1) DYNAMOS con el escenario de universidades y tres agentes (PDF pp. 4, 6); (3) consulta SQL sobre los conjuntos de dos universidades (PDF p. 4). Falta (2): máquina local «with 32GB RAM and 12 CPU cores» y VM de FABRIC con 4 u 8 núcleos y Kubeadm, sin modelo de CPU ni versiones de sistema, Kubernetes o Kepler (PDF p. 6) |
| G3 | Parcial | 0,5 | Diseño adecuado (diagnóstico con BIRCH y RCD, optimizaciones, comparación con Mann–Whitney, PDF pp. 3–6), pero sin detalle para repetirlo: no se dice cuántas ejecuciones tiene cada condición de la evaluación y el análisis completo se remite a una tesis («Full analysis is available in [20]», PDF p. 6) |
| G4 | Parcial | 0,5 | Las comparaciones se apoyan en las Tablas 2–3 (PDF pp. 6–7), pero las causas raíz RC1–RC3 salen del tiempo de ejecución usado como sustituto de la energía con un argumento ajeno («faster systems tend to be more energy-efficient», PDF p. 4), y el propio estudio muestra después una correlación tiempo–energía moderada o baja (τ = 0,553 y 0,222, PDF p. 7) |
| G5 | No | 0 | §1–6 revisadas (PDF pp. 1–8): no hay amenazas ni limitaciones; contrastar Kepler con mediciones aparece como trabajo futuro (PDF p. 8), que no cuenta |
| G6 | No | 0 | El resumen afirma «two optimizations that demonstrate reductions in energy usage» (PDF p. 1); la compresión no reduce la energía de forma significativa en ningún caso y la aumenta en DvTTP local (1348,4 frente a 1174,3 J, marcada †) y en FABRIC (4079,9 frente a 4071,1 J) (Tablas 2–3, PDF pp. 6–7) |
| P1 | Sí | 1 | Canalización Kepler–Prometheus–BIRCH–RCD con la configuración de Floroiu et al., preprocesado y datos de entrenamiento en reposo (PDF pp. 3–4); caché Redis por agente con TTL de 10 min y gzip sobre AMQ y gRPC por encima de 100 bytes (PDF pp. 5–6) |
| P2 | Parcial | 0,5 | Las optimizaciones se ponen a prueba con resultados (PDF pp. 6–7), pero la canalización, que es herramienta de evaluación, se ejecuta sin contrastar sus salidas: las estimaciones de Kepler no se comparan con mediciones (PDF p. 8) |
| P3 | Sí | 1 | Línea base explícita: los arquetipos originales frente a sus versiones optimizadas, en local y en FABRIC (PDF pp. 2, 6) |
| P4 | Sí | 1 | DYNAMOS desplegado en una máquina local y en el testbed FABRIC (PDF p. 6) |
| P5 | No | 0 | No se informa ningún control de E3 (orden, calentamiento, enfriamiento, aislamiento, máquina dedicada); el filtrado de atípicos con DBSCAN (PDF p. 6) no es uno de ellos |
| M1 | Sí | 1 | Kepler (eBPF, contadores y modelos entrenados) por contenedor (PDF pp. 2–3); tratado como estimación («validating energy estimates ... versus actually measured energy consumption», PDF p. 8) |
| M2 | Parcial | 0,5 | Media y desviación típica por condición (Tablas 2–3, PDF pp. 6–7), sin decir cuántas ejecuciones hay |
| M3 | Parcial | 0,5 | Consulta SQL y arquetipos descritos (PDF p. 4) y 100 ciclos de siete peticiones para el diagnóstico (PDF p. 4); para la evaluación no se dan número de peticiones, tasa ni duración |
| M4 | Parcial | 0,5 | Se registra el sistema en reposo para entrenar el RCA (PDF p. 4), pero sin cifra ni descuento; no se informan medidas de aislamiento |
| M5 | Sí | 1 | Energía en J por ejecución de arquetipo, junto a la duración en s (Tablas 2–3, PDF pp. 6–7) |
| M6 | Parcial | 0,5 | Mann–Whitney U con α = 0,05 (PDF p. 6), sin tamaño de efecto |
| M7 | Sí | 1 | `github.com/CollinPoetoehena/EnergyEfficiency_DYNAMOS` (PDF p. 6) y `github.com/Jorrit05/DYNAMOS` (PDF p. 1) |

**Rigor (G + tipo):** 0,50 (5,5 / 11)
**Metrología (M):** 0,71 (5,0 / 7)
**Global:** 0,58 (10,5 / 18) → banda media

**Observaciones:**

- P2 (valor menor Parcial; alternativo Sí, si solo se juzgan las optimizaciones): global 11,0/18 = 0,61 → media. La banda no cambia con ninguna alternativa.
- Los valores de Kepler son estimaciones y en FABRIC, sobre VM, proceden de modelos entrenados (PDF p. 3); la caché reduce la energía a una fracción del original en todos los casos (13,2 frente a 1003,9 J en CtD local), lo que también refleja que evita ejecutar la consulta.

## Conciliación del 2026-11-18

Sección añadida después de la conciliación de la primera y la segunda evaluación (`../conciliacion.md`, instrumento §6.4). La tabla de ítems de arriba y su puntuación son el resultado de la primera evaluación tal como se escribió y no se modifican. Aquí van solo los ítems en los que el valor conciliado difiere del de esta ficha; las entradas en las que se mantuvo el de esta ficha están en `../conciliacion.md`. La puntuación conciliada es la definitiva y la que usa la síntesis.

| Ítem | Primera | Segunda | Conciliado | Motivo |
|---|---|---|---|---|
| P3 | Sí | Parcial | Parcial | Las optimizaciones se comparan con los arquetipos originales sin justificar esa línea base (PDF pp. 2, 6), y la canalización no se compara con otra herramienta (PDF p. 3); conciliación, entrada 10 |
| M1 | Sí | Parcial | Parcial | Kepler y su cifra como estimación están (PDF pp. 3, 8), pero no qué suma la «Energy (J)» por ejecución de las Tablas 2–3 (PDF pp. 6–7) ni qué modo de Kepler la dio en local (PDF p. 3): falta el alcance; conciliación, entrada 11 |

**Rigor conciliado:** 0,45 (5,0 / 11)
**Metrología conciliada:** 0,64 (4,5 / 7)
**Global conciliado:** 0,53 (9,5 / 18) → banda media (antes: 0,58, banda media)
