# Calidad · `LPH2JHA6` · segunda evaluación

**Estudio:** Zhao, De Matteis y Bogner, 2025, «How Does Microservice Granularity Impact Energy Consumption and Performance? A Controlled Experiment»
**PDF leído:** adjunto `W4PNICZC` (LPH2JHA6.pdf), pp. 1–12, versión preprint (arXiv:2502.00482v2)
**Tipo:** E, porque compara tratamientos (tres granularidades × cinco frecuencias × dos sistemas) con control experimental y diez repeticiones; las variantes de granularidad son tratamientos, no un artefacto propio (sección 4)
**Bloque M:** aplica, porque informa energía medida en J (tablas V y IX)

| Ítem | Respuesta | Valor | Evidencia (PDF p. N) |
|---|---|---:|---|
| G1 | Sí | 1 | p. 2: objetivo GQM y RQ1–RQ3 explícitas; p. 4: hipótesis nulas H0 para RQ1 y RQ2 |
| G2 | Sí | 1 | (1) Train Ticket y Pet Clinic (p. 3); (2) servidor Green Lab, Xeon Silver 4208, 378 GB, Debian GNU/Linux 11, Docker Compose; cliente M1 Pro con macOS 13.4 (p. 5); (3) 1–40 servicios por versión y 40–400 peticiones/s (p. 4, tablas II y IV) |
| G3 | Sí | 1 | pp. 4–5: diseño factorial completo (30 configuraciones), 10 repeticiones de 2 min 30 s, tres pasadas en días distintos, pruebas no paramétricas y regresión; paquete de replicación (p. 5). Responde a RQ1–RQ3 |
| G4 | Parcial | 0,5 | Hallazgos apoyados en tablas V–IX (pp. 6–8), pero el cuerpo se contradice en cifras que no cambian la conclusión: la discusión (p. 9) dice que en Pet Clinic «fine and medium granularity tended to have lower response times than the coarse-grained» y que el mayor efecto es d = 0,035, mientras la tabla VII (p. 7) da medium 76,44 ms > coarse 76,38 ms y la tabla VIII da 0,040; el R² del modelo de tiempo de respuesta se rotula como varianza de energía (p. 8) |
| G5 | Sí | 1 | §VI (p. 10): validez de constructo (PowerStat/RAPL, WSIC), interna (variación entre corridas), externa (dos sistemas, Locust) y de conclusión |
| G6 | Parcial | 0,5 | Resumen (p. 1): 461 J (13 %) = 3988,30 − 3527,14, 461/3527 = 13,1 % (tabla V, p. 6); 5,2 ms (14 %) = 43,66 − 38,44, 5,22/38,44 = 13,6 % (tabla VII); 651 J (23 %) = 650,94/2816,11 = 23,1 % (tabla IX, p. 8). Pero «41.2 ms longer response times (98%)»: 41,18/42,44 = 97,0 %, diferencia mayor que el redondeo |
| E1 | Sí | 1 | p. 4, tablas III y IV: granularidad (coarse, medium, fine), sistema (2) y frecuencia (5 niveles); dependientes: energía en J y tiempo de respuesta en ms |
| E2 | Sí | 1 | Nivel base declarado en el modelo: «The constant term (42.44 ms) represents the baseline response time for Pet Clinic with coarse granularity and 40 requests / s» (p. 8); las versiones originales son las finas (p. 3) |
| E3 | Sí | 1 | Enfriamiento de 30 s entre corridas (p. 4) y procesos no esenciales detenidos en el servidor (p. 5) |
| E4 | Parcial | 0,5 | Sistemas nombrados y justificados con criterios de inclusión y exclusión (p. 3), pero solo con enlace a GitHub sin versión, etiqueta ni commit (p. 3, notas 3–4) |
| M1 | Parcial | 0,5 | PowerStat sobre RAPL (p. 5), tratado como estimación por software en amenazas (p. 10); alcance incompatible entre secciones: «measure the energy consumption of the machine» (p. 5) frente a «it includes both CPU and DRAM power» (p. 10) |
| M2 | Parcial | 0,5 | 10 repeticiones × 3 pasadas (p. 4); dispersión por granularidad y sistema (tabla V, fig. 3, p. 6), pero las combinaciones granularidad × frecuencia que se comparan (fig. 5, p. 7: 3900 y 5300 J en medium a 320 y 400 peticiones/s) solo se dan como medias |
| M3 | Sí | 1 | Locust, 40/120/200/320/400 peticiones/s, ventana de envío de 120 s más 30 s de pausa (p. 4, fig. 1) |
| M4 | Parcial | 0,5 | Una medida de aislamiento concreta (procesos no esenciales detenidos, p. 5); reposo observado sin cifra («we monitored the idle experiment environment for a while», p. 5) |
| M5 | Parcial | 0,5 | J para energía y W para potencia, E = P × Δt (p. 5); la unidad de trabajo (energía por corrida, 11 lecturas de 10 s) solo se infiere del método, no se escribe junto a las cifras (tabla V, p. 6) |
| M6 | Parcial | 0,5 | Mann-Whitney con Holm-Bonferroni y d de Cliff para las diferencias de granularidad (tablas VI y VIII, pp. 6–7) y regresión para la carga (tabla IX, p. 8); pero la conclusión (p. 10) afirma que una descomposición sobrecargada «would consume more energy than a more fine-grained decomposition», apoyado solo en medias por condición (fig. 5, p. 7), mientras fine frente a medium no es significativo (tabla VI) |
| M7 | Sí | 1 | p. 5, nota 8, y p. 10, nota 9: paquete de replicación en Zenodo (doi 10.5281/zenodo.14697375) |

**Rigor (G + tipo):** 0,85 (8,5 / 10)
**Metrología (M):** 0,64 (4,5 / 7)
**Global:** 0,76 (13 / 17) → banda alta

**Observaciones:**
- M1: dudé entre Parcial y Sí («the machine» puede leerse como nombre genérico del dominio RAPL). Con Sí, global 13,5/17 = 0,79, banda alta.
- M2: dudé entre Parcial y Sí (la dispersión por granularidad es la de las comparaciones principales). Con Sí, 13,5/17 = 0,79, alta.
- M4: dudé entre Parcial y Sí (el servidor del Green Lab «specifically designed for energy efficiency experiments», p. 5, podría contar como máquina dedicada). Con Sí, 13,5/17 = 0,79, alta.
- La banda global está a 0,015 del umbral de alta; con los tres valores alternativos sube a 14,5/17 = 0,85.
