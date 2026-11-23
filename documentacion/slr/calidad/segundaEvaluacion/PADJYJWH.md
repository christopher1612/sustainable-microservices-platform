# Calidad · `PADJYJWH` · segunda evaluación

**Estudio:** Xiao, Gao y Bogner, 2025, «On the Effectiveness of Microservices Tactics and Patterns to Reduce Energy Consumption: An Experimental Study on Trade-Offs»
**PDF leído:** adjunto `UV2C9QG6` (PADJYJWH.pdf), pp. 1–12, versión preprint (arXiv:2501.14402v3)
**Tipo:** E, porque compara seis técnicas ajenas (tácticas y patrones) frente a una línea base con diseño factorial, orden aleatorio y 30 repeticiones; el orquestador Midori es instrumental y no es el aporte declarado (sección 4)
**Bloque M:** aplica, porque informa energía medida en J (fig. 3, tabla II)

| Ítem | Respuesta | Valor | Evidencia (PDF p. N) |
|---|---|---:|---|
| G1 | Sí | 1 | p. 2: RQ1 (eficacia para reducir energía) y RQ2 (impacto en rendimiento y mantenibilidad); p. 5: hipótesis nulas |
| G2 | Parcial | 0,5 | (1) Online Boutique, 10 servicios en 5 lenguajes (pp. 3–4); (2) clúster Green Lab, Xeon Silver 4208, 395 GB (pp. 3–4), Kubernetes, Scaphandre y Locust sin versión ni sistema operativo: falta la plataforma con su versión; (3) 10 servicios y cargas de 60/120/180 (p. 4) |
| G3 | Sí | 1 | p. 5: diseño factorial (7 versiones × 3 cargas), 30 repeticiones en orden aleatorio, prueba t con Holm-Bonferroni y d de Cohen; artefactos en Zenodo (p. 2). Responde a RQ1 y RQ2 |
| G4 | No | 0 | El cuerpo se contradice en un hallazgo: los resultados dicen que T3 «significantly increases response time when the load was low» (+25,9 %, d = 1,679; tabla III, pp. 6–7) y la discusión afirma que T3 «consistently improved both quality attributes for all load levels … the response time improvement was the largest for low loads» (p. 9) |
| G5 | Sí | 1 | §VI (p. 10): validez de constructo (Scaphandre, Sigrid), interna (fluctuaciones del servidor, uso compartido del clúster, temperatura) y externa (implementaciones, un solo sistema) |
| G6 | Parcial | 0,5 | Resumen (p. 1): «up to 5.6%» = T3 medium (tabla II, p. 6) y «up to 25.9%» = T3 low (tabla III) cuadran; «decreased it by up to 72.5%» frente a −81,5 % de P3 medium en la tabla III (p. 7); «Two techniques increased the throughput, by 1.9% and 34.0%» frente a tres técnicas con aumento significativo (T3 hasta 2,6 %, P1 1,1 %, P3 hasta 34,0 %; tabla IV, p. 8). Discrepancias que no cambian la conclusión |
| E1 | Sí | 1 | p. 4: técnica (7 niveles: línea base, T1–T3, P1–P3) y carga (low, medium, high); dependientes: energía en J, tiempo de respuesta, rendimiento y cinco subcaracterísticas de mantenibilidad (pp. 4–5) |
| E2 | Sí | 1 | Línea base sin modificar declarada como grupo de control (pp. 2, 4–5) |
| E3 | Sí | 1 | p. 5: secuencia aleatoria de las 21 configuraciones, reposo de 1 minuto entre corridas para enfriar y procesos innecesarios detenidos |
| E4 | Parcial | 0,5 | Online Boutique nombrado y justificado con criterios (mantenido, popular, ejecutable localmente, diverso, de tamaño manejable; p. 3), con enlace a GitHub sin versión, etiqueta ni commit (p. 3, nota 7) |
| M1 | Parcial | 0,5 | Scaphandre sobre RAPL (p. 4), tratado como medición; no se dice qué cubre la cifra (paquete, host, nodos del clúster o pods) |
| M2 | Sí | 1 | 30 repeticiones por configuración (p. 5) y diagramas de caja por técnica y carga (fig. 3, p. 6) |
| M3 | Sí | 1 | Locust, límite de usuarios 60/120/180 alcanzado en 30 s con tasa de generación constante y 30 s estables, corrida de 60 s (pp. 4–5, fig. 2) |
| M4 | Sí | 1 | Dos medidas de aislamiento: procesos innecesarios detenidos (p. 5) y máquinas no compartidas durante el experimento gracias a un calendario de reserva (p. 10) |
| M5 | Sí | 1 | Energía en J por intervalo de 1 s escrito junto a las cifras: «The median values for the measured 1-second intervals of all treatments are in the range of 21 to 23 J» (p. 5) |
| M6 | Sí | 1 | Prueba t unilateral con corrección de Holm-Bonferroni y d de Cohen por cada diferencia de energía y rendimiento (tablas II–IV, pp. 6–8) |
| M7 | Sí | 1 | p. 2, nota 2, y p. 10, nota 15: doi 10.5281/zenodo.12730144 |

**Rigor (G + tipo):** 0,75 (7,5 / 10)
**Metrología (M):** 0,93 (6,5 / 7)
**Global:** 0,82 (14 / 17) → banda alta

**Observaciones:**
- G4: dudé entre No y Parcial (la contradicción afecta a un ejemplo de la discusión; la conclusión general, que algunas técnicas reducen energía sin perder rendimiento, se sostiene con P3). Con Parcial, global 14,5/17 = 0,85, banda alta.
- M6: las diferencias de mantenibilidad (tabla V) no se prueban, pero el estudio explica que Sigrid da una sola puntuación por versión (p. 5); se juzgaron las diferencias de energía y rendimiento.
- M5: un intervalo fijo de 1 s se aceptó como «ventana fija»; nótese que J por segundo equivale a potencia media en W.
