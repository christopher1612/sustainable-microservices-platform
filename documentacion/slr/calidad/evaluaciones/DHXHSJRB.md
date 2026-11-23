# Calidad · `DHXHSJRB` · primera evaluación

**Estudio:** Aneggi, Li y Janes, 2026. *PPTAMη: Energy Aware CI/CD Pipeline for Container Based Applications.*
**PDF leído:** adjunto `D2ME92E8` (`DHXHSJRB.pdf`), PDF pp. 1–4, versión preprint (arXiv 2602.12081v1; Zotero registra SANER-C 2026, DOI 10.1109/SANER-C67878.2026.00035, que el PDF no imprime)
**Tipo:** P, porque el aporte principal es un artefacto propio, el pipeline PPTAMη (PDF p. 1: «We present PPTAMη, an automated pipeline…»); los cuatro commits de la API JWT son el ejemplo de validación, no el aporte.
**Bloque M:** aplica: informa energía propia en J (Tabla III, PDF p. 3) y potencia en W (Fig. 3, PDF p. 3).

| Ítem | Respuesta | Valor | Evidencia (PDF p. N) |
|---|---|---:|---|
| G1 | Parcial | 0,5 | PDF p. 1: «We present PPTAMη, an automated pipeline that integrates power and energy measurement into GitLab CI…» y tres aspectos (medición integrada, metodología, análisis longitudinal). Es «presentar una herramienta que permite X»: no dice qué propiedad comprobable debe demostrar la validación (el PoC solo «demonstrating the feasibility», PDF p. 1). |
| G2 | Parcial | 0,5 | Sistema: API JWT propia con cuatro commits (PDF p. 3). Escala: «ten concurrent users executing three login operations for 100 seconds» (PDF p. 3). Entorno: hardware nombrado («Lenovo X1 Yoga 3rd Gen with an Intel Core i5-8250U», PDF p. 3) y plataforma (Docker Swarm, GitLab, PDF p. 2) sin versión de ninguna pieza de software ni sistema operativo. Falta el elemento (2) completo. |
| G3 | Parcial | 0,5 | El PoC sirve para mostrar factibilidad (PDF p. 3), con carga, calentamiento («after a ten-second warm-up») y hardware descritos y paquete de replicación (PDF p. 3, ref. [8]). No informa cuántas corridas se hicieron por versión, aunque la herramienta las admite («number of repetitions», PDF p. 2), y el objetivo de «repeatable, statistically valid experiments» (PDF p. 2) no se pone a prueba: adecuado solo para parte del objetivo. |
| G4 | Parcial | 0,5 | Las diferencias entre versiones se apoyan en la Tabla III y la Fig. 3 (PDF p. 3; p. ej., CPU 1.381,91 J en v3 frente a 1.290,71 J en v4). La afirmación de que la herramienta permite experimentos «statistically valid» (PDF p. 2) y de que «supports early detection of energy regressions» (PDF p. 4) se apoyan solo en argumentación: el estudio no hace ninguna comparación estadística. |
| G5 | Parcial | 0,5 | No hay sección de amenazas. En «Future work» (PDF p. 4): «The current prototype has been validated on a single benchmark API and requires a careful setup…» y la duda sobre la representatividad de la carga. Limitación de un solo tipo (externa), mencionada de pasada dentro del trabajo futuro. |
| G6 | Sí | 1 | El resumen (PDF p. 1) no hace afirmaciones cuantitativas; describe capacidades (hacer visible la energía, comparar versiones) que el cuerpo muestra en la Tabla III y la Fig. 3 (PDF p. 3). |
| P1 | Sí | 1 | Arquitectura en Fig. 2 y Tabla II (PDF pp. 2–3); entradas: Dockerfiles, carpeta de diseño, plan de prueba (PDF p. 2); salidas: métricas de la Tabla I (PDF p. 2); supuestos: sistema contenedorizado y testbed bare-metal (PDF p. 2). |
| P2 | Parcial | 0,5 | La propuesta es una herramienta de evaluación (pipeline de medición). Se ejecuta en el PoC (PDF p. 3), pero sus salidas no se contrastan con una referencia independiente (p. ej., un medidor físico). Sección III revisada (PDF p. 3). |
| P3 | No | 0 | No se compara con otra herramienta (Green Metrics Tool, Kruglov et al. se citan solo en trabajo relacionado, PDF pp. 1, 4). Secciones III–IV, PDF pp. 3–4. |
| P4 | No | 0 | Hardware real (portátil bare-metal, PDF p. 3), pero el sistema es «a container based API that we designed» con código ineficiente introducido a propósito (PDF p. 3): sistema de juguete. |
| P5 | Sí | 1 | La validación compara cuatro versiones con la misma carga (PDF p. 3). Controles: calentamiento («after a ten-second warm-up», PDF p. 3) y máquina dedicada («on a dedicated testbed», PDF p. 3; «dedicated testbed machine», PDF p. 2). |
| M1 | Parcial | 0,5 | Fuente nombrada: PowerJoular sobre RAPL para la CPU y perf para la DRAM (Tablas I y II, PDF pp. 2–3). Alcance incompatible entre secciones: la Tabla I (PDF p. 2) marca la potencia de CPU de PowerJoular como de contenedor, y el texto dice «CPU package and DRAM power at host level» (PDF p. 3); la Tabla III no dice cuál de los dos da sus J. Además, la llama «power measurements» (PDF p. 2) y, de PowerJoular, dice que estima («use RAPL to estimate power at process and container level», PDF p. 4). |
| M2 | No | 0 | Sección III (PDF p. 3): no se informa el número de corridas por versión. Las cajas de la Fig. 3 son la «Distribution across trimmed window», es decir, muestras de un intervalo, no repeticiones. |
| M3 | Sí | 1 | Generador Locust (PDF p. 2), «ten concurrent users executing three login operations for 100 seconds» (PDF p. 3). |
| M4 | Parcial | 0,5 | No mide ni descuenta el reposo (PDF pp. 2–3). Una medida de aislamiento: testbed dedicado, separado de la máquina driver que genera la carga (PDF pp. 2–3). |
| M5 | Parcial | 0,5 | J para energía y W para potencia (Tabla III y Fig. 3, PDF p. 3). La unidad funcional (una corrida de 100 s por versión) solo se infiere del método; la «energy per request» se menciona pero no se informa (PDF p. 3). |
| M6 | No | 0 | Las diferencias que afirma (RS256 con más potencia; menos energía de v3 a v4, PDF pp. 3–4) se apoyan solo en valores de la Tabla III y en cajas sin prueba. |
| M7 | Sí | 1 | «The complete replication package… available at [8]», https://doi.org/10.5281/zenodo.17985442 (PDF pp. 3–4). |

**Rigor (G + tipo):** 0,55 (6,0 / 11)
**Metrología (M):** 0,50 (3,5 / 7)
**Global:** 0,53 (9,5 / 18) → banda media

**Observaciones:**

Valores menores elegidos por duda (regla 3):

- G2: el hardware está nombrado y la plataforma también, pero sin versión; se trata el elemento (2) como incompleto, y por tanto ausente. Valor alternativo Sí: global 10,0/18 = 0,56, banda media.
- P4: hardware real y sistema propio de juguete; se aplica la columna No en lugar de la regla 4. Valor alternativo Parcial: global 10,0/18 = 0,56, banda media.

Lecturas anotadas (no son dudas de valor):

- P5: se aplica porque el PoC compara cuatro versiones con la misma carga. Si se considerase una demostración y no un experimento comparativo, P5 sería NA: global 8,5/17 = 0,50, banda media (en el umbral).
- M5: la Tabla I (PDF p. 2) llama «DRAM power consumption» a un contador acumulado en µJ; se lee como el uso coloquial de «power consumption» para energía (la tabla lo marca como acumulativo), no como unidad mal usada.
- Ninguna alternativa cambia la banda.
