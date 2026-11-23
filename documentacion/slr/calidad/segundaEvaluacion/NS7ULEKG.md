# Calidad · `NS7ULEKG` · segunda evaluación

**Estudio:** Koufakis, Poetoehena, van Engers y Oprescu, 2026, «An Empirical Study of Energy Efficiency Monitoring for Container-Based Data Exchange Systems»
**PDF leído:** adjunto `GW5HX46P` (NS7ULEKG.pdf), pp. 1–8, versión publicada (GREENS '26, ACM, doi 10.1145/3786148.3788628)
**Tipo:** P, porque el aporte declarado es un pipeline propio de monitorización y diagnóstico de energía y dos optimizaciones derivadas de él (resumen y contribuciones, pp. 1–2), validadas frente a los arquetipos originales
**Bloque M:** aplica, porque informa energía propia en J (tablas 2 y 3, pp. 6–7)

| Ítem | Respuesta | Valor | Evidencia (PDF p. N) |
|---|---|---:|---|
| G1 | Parcial | 0,5 | Resumen (p. 1): «We address this challenge by investigating energy efficiency optimizations for data exchange archetypes»; contribuciones (p. 2) sin pregunta ni hipótesis ni propiedad que deba demostrar la validación |
| G2 | Parcial | 0,5 | (1) DYNAMOS, escenario Universidades de los Países Bajos (pp. 2, 4); (2) local con 32 GB y 12 núcleos, FABRIC con VM de 4 y 8 núcleos, Kubernetes con kubeadm (p. 6), sin versiones de plataforma ni de Kepler: falta la versión; (3) tres agentes (UvA, VU, SURF) y consulta con LIMIT 20000 (pp. 4, 6) |
| G3 | Parcial | 0,5 | §5 (p. 6): comparación de optimizaciones frente a la línea base en dos entornos con Mann-Whitney, adecuada; no se informa cuántas ejecuciones por condición ni versiones, y el pipeline no se valida (p. 8: validar las estimaciones queda como trabajo futuro) |
| G4 | Parcial | 0,5 | Caching y compresión se apoyan en tablas 2–3 (pp. 6–7); pero la RCA (p. 4) informa que sidecar y system_processes son los principales contribuyentes sin mostrar datos, y las causas raíz RC1–RC3 de «increased energy use» (p. 5) se derivan del tiempo de ejecución como proxy, justificado solo con una cita [28] |
| G5 | No | 0 | pp. 1–8: sin sección de amenazas; solo una mención a la agregación de Kepler por contenedor (p. 4) y trabajo futuro (p. 8), que no cuenta |
| G6 | No | 0 | Resumen (p. 1): «we design and implement two optimizations that demonstrate reductions in energy usage»; en el cuerpo la compresión no reduce la energía de forma significativa en ningún caso y la aumenta en DvTTP local (1174 → 1348 J, †) (tablas 2–3, pp. 6–7) |
| P1 | Sí | 1 | Pipeline: Kepler y Prometheus, preprocesado, BIRCH y RCD con la configuración de Floroiu et al., entrenamiento en reposo (pp. 3–4); optimizaciones: Redis por agente con TTL de 10 min, gzip en AMQ y gRPC por encima de 100 bytes (pp. 5–6) |
| P2 | Parcial | 0,5 | Las optimizaciones se validan con resultados (tablas 2–3), pero la propuesta principal es un pipeline de monitorización (un instrumento) y sus salidas (estimaciones de Kepler, causas raíz) no se contrastan con una referencia independiente (pp. 4, 8) |
| P3 | Parcial | 0,5 | «the optimizations are evaluated against their original counterparts» (p. 2): condición sin la propuesta, sin justificarla; el pipeline no se compara con otra herramienta |
| P4 | Sí | 1 | Sistema real (DYNAMOS) desplegado en una máquina local y en el banco FABRIC (p. 6) |
| P5 | No | 0 | Validación comparativa; §5 (p. 6): no se informa orden, calentamiento, enfriamiento ni aislamiento (solo se filtran anomalías con DBSCAN) |
| M1 | Parcial | 0,5 | Kepler nombrado (p. 3), tratado como estimación (p. 8, «validating energy estimates»); alcance solo como «container-level» (p. 3) sin decir qué contenedores suma la cifra de cada ejecución, ni qué modo de Kepler (modelo o contadores) se usó en cada entorno |
| M2 | Parcial | 0,5 | Media y desviación típica por condición (tablas 2–3, pp. 6–7), sin decir cuántas ejecuciones |
| M3 | Parcial | 0,5 | Se describe la petición (consulta SQL con LIMIT 20000, p. 4) y, para la RCA, 100 ciclos de siete peticiones (p. 4); para la evaluación no se informa generador, tasa ni número de peticiones |
| M4 | Parcial | 0,5 | Reposo observado sin cifra: la RCA se entrena con «measurements taken when DYNAMOS was idle» (p. 4) |
| M5 | Parcial | 0,5 | J y s correctos (tablas 2–3); la unidad funcional (energía por ejecución de arquetipo) se infiere del título de la tabla y del método, no se declara junto a las cifras |
| M6 | Parcial | 0,5 | Mann-Whitney con α = 0,05 (p. 6) sin tamaño de efecto |
| M7 | Sí | 1 | p. 6, nota 11: github.com/CollinPoetoehena/EnergyEfficiency_DYNAMOS; p. 1, nota 1: repositorio de DYNAMOS |

**Rigor (G + tipo):** 0,45 (5 / 11)
**Metrología (M):** 0,57 (4 / 7)
**Global:** 0,50 (9 / 18) → banda media

**Observaciones:**
- La global cae exactamente en el umbral de media (9/18 = 0,500).
- G5: dudé entre No y Parcial (la nota sobre la agregación por contenedor como limitación de pasada). Con Parcial, global 9,5/18 = 0,53, banda media.
- G6: dudé entre No y Parcial (la compresión reduce la energía en CtD, aunque sin significación). Con Parcial, 9,5/18 = 0,53, media.
- P2: dudé entre Parcial y Sí (si se toma como propuesta principal las optimizaciones). Con Sí, 9,5/18 = 0,53, media.
- M1: dudé entre Parcial y Sí. Con Sí, 9,5/18 = 0,53, media.
- M5: dudé entre Parcial y Sí («archetype execution» en el título de las tablas). Con Sí, 9,5/18 = 0,53, media.
- Tipo: podría leerse como E (compara configuraciones), pero manda P por el orden de la sección 4 al haber artefacto propio.
