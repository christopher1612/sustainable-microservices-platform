# Calidad · `LPH2JHA6` · primera evaluación

**Estudio:** Zhao, De Matteis y Bogner, 2025. *How Does Microservice Granularity Impact Energy Consumption and Performance? A Controlled Experiment.* ICSA 2025.
**PDF leído:** adjunto `W4PNICZC` (`LPH2JHA6.pdf`), PDF pp. 1–12, versión preprint (arXiv 2502.00482v2; Zotero registra DOI 10.1109/ICSA65012.2025.00018, que el PDF no imprime)
**Tipo:** E, porque compara tres niveles de granularidad construidos como tratamiento sobre dos sistemas existentes, con cinco niveles de carga, diez repeticiones y tres iteraciones (PDF pp. 3–5); las versiones de distinta granularidad no son un artefacto propio (sección 4).
**Bloque M:** aplica: informa energía propia en J (Tablas V y IX, Figs. 3 y 5; PDF pp. 6–8).

| Ítem | Respuesta | Valor | Evidencia (PDF p. N) |
|---|---|---:|---|
| G1 | Sí | 1 | Objetivo GQM y RQ1–RQ3 explícitas, con hipótesis nulas para RQ1 y RQ2 (PDF pp. 2, 4). |
| G2 | Sí | 1 | Sistemas: Train Ticket y Pet Clinic (PDF p. 3). Entorno: servidor del Green Lab, «Debian GNU/Linux 11… Intel Xeon Silver 4208… 378 GB», Docker Compose (PDF p. 5). Escala: 10, 20 y 40 servicios en Train Ticket, 1, 2 y 4 en Pet Clinic (Tabla II), 40–400 peticiones/s (Tabla IV, PDF p. 4). |
| G3 | Parcial | 0,5 | El factorial completo con repeticiones y paquete de replicación (PDF pp. 4–5) responde RQ1 y RQ2. RQ3 pregunta cómo la carga modera el efecto de la granularidad («if the impact of one granularity level changes according to the request workload», PDF p. 3), pero el modelo de regresión solo tiene efectos principales binarios, sin términos de interacción (PDF p. 8; Tabla IX): la moderación solo se describe con barras (Figs. 5–6). Adecuado para parte de las preguntas. |
| G4 | Parcial | 0,5 | Los hallazgos se apoyan en las Tablas V–IX (PDF pp. 6–8). El cuerpo se contradice en cifras que no cambian la conclusión: dice que en Pet Clinic «fine and medium granularity tended to have lower response times than the coarse» (PDF p. 9), y la Tabla VII da 76,44 ms para medium frente a 76,38 ms para coarse (PDF p. 7); da «the largest effect size being d = 0.035» (PDF p. 9) cuando la Tabla VIII tiene 0,040 (PDF p. 7). La explicación de los picos de medium por servicios sobrecargados («The reason is very likely…», PDF p. 9) es argumentación. |
| G5 | Sí | 1 | §VI «Threats to validity» con validez de constructo, interna, externa y de conclusión (PDF p. 10). |
| G6 | Parcial | 0,5 | 461 J y 13 % = 3988,30 − 3527,14 J (Tabla V, PDF p. 6); 5,2 ms y 14 % = 43,66 − 38,44 ms (Tabla VII, PDF p. 7); 651 J y 23 % = 650,94/2816,11 (Tabla IX, PDF p. 8). El «41.2 ms longer response times (98%)» del resumen (PDF p. 1) da 41,18/42,44 = 97,0 % con la Tabla IX: discrepancia menor que no cambia la conclusión. |
| E1 | Sí | 1 | Independientes con niveles: granularidad (coarse, medium, fine), sistema y frecuencia (40, 120, 200, 320, 400 peticiones/s); dependientes: energía (J) y tiempo de respuesta (ms) (Tablas III–IV, PDF p. 4). |
| E2 | Sí | 1 | Nivel base declarado del modelo: «The constant term (2816.11 J) represents the baseline energy consumption for Pet Clinic with coarse granularity and 40 requests / s» (PDF p. 8); la versión fina es la original (PDF p. 3). |
| E3 | Sí | 1 | Enfriamiento: «a 30-second buffer period was allocated to allow the server to cooldown» (PDF p. 4); aislamiento: «we identified and shut down any non-essential processes» (PDF p. 5); máquina dedicada del Green Lab (PDF p. 5). |
| E4 | Parcial | 0,5 | Sistemas nombrados y justificados con criterios de inclusión y exclusión (PDF p. 3), sin versión: solo enlaces a GitHub sin etiqueta ni commit (notas 3–4, PDF p. 3). |
| M1 | Parcial | 0,5 | PowerStat sobre RAPL (PDF p. 5), declarado como estimación («software-based estimation tools rather than precise measurements», PDF p. 10). El alcance cambia entre secciones: «the energy consumption of the machine» (PDF p. 5) frente a «it includes both CPU and DRAM power» (PDF p. 10). |
| M2 | Parcial | 0,5 | Diez repeticiones por configuración y tres iteraciones (PDF p. 4). La dispersión se da por sistema y granularidad agregando las cinco frecuencias (Tabla V, Fig. 3, PDF p. 6); por combinación con la frecuencia solo hay medias (Figs. 5–6, PDF pp. 7–8). |
| M3 | Sí | 1 | Locust, cinco frecuencias de 40 a 400 peticiones/s y ventana de envío de 120 s (Fig. 1 y Tabla IV, PDF pp. 4–5). |
| M4 | Sí | 1 | Dos medidas de aislamiento: procesos no esenciales detenidos y servidor del Green Lab «specifically designed for energy efficiency experiments» (PDF p. 5); además se observó el reposo, sin cifra (PDF p. 5). |
| M5 | Parcial | 0,5 | J y W bien usados (E = P × Δt, PDF p. 5). La unidad funcional (una prueba de ventana fija, 11 lecturas de 10 s) solo se infiere del método (PDF p. 5); las tablas dan «energy consumption (J)» sin unidad de trabajo. |
| M6 | Parcial | 0,5 | Granularidad: Mann-Whitney con Holm-Bonferroni y Cliff's d (Tabla VI, PDF p. 6). Carga: coeficientes de regresión con p-valor (Tabla IX, PDF p. 8). La relación «complex» entre granularidad, escala y carga del resumen y la conclusión (PDF pp. 1, 10) se apoya en medias por configuración, sin prueba. |
| M7 | Sí | 1 | https://doi.org/10.5281/zenodo.14697375 (PDF p. 5). |

**Rigor (G + tipo):** 0,80 (8,0 / 10)
**Metrología (M):** 0,71 (5,0 / 7)
**Global:** 0,76 (13,0 / 17) → banda alta

**Observaciones:**

Valores menores elegidos por duda (regla 3):

- M1: «the machine» (PDF p. 5) podría leerse como imprecisión que la p. 10 aclara. Valor alternativo Sí: global 13,5/17 = 0,79, banda alta.

Lecturas anotadas (no son dudas de valor):

- La banda alta queda a 0,015 del umbral (13,0/17 = 0,765). Cualquier ítem medio punto más bajo la llevaría a media (12,5/17 = 0,74); conviene llevarlo al análisis de sensibilidad.
- El texto también llama «variance in average energy consumption» al R² del modelo de tiempo de respuesta (PDF p. 8): errata de redacción, no se puntúa aparte.

## Conciliación del 2026-11-18

Sección añadida después de la conciliación de la primera y la segunda evaluación (`../conciliacion.md`, instrumento §6.4). La tabla de ítems de arriba y su puntuación son el resultado de la primera evaluación tal como se escribió y no se modifican. Aquí van solo los ítems en los que el valor conciliado difiere del de esta ficha; las entradas en las que se mantuvo el de esta ficha están en `../conciliacion.md`. La puntuación conciliada es la definitiva y la que usa la síntesis.

| Ítem | Primera | Segunda | Conciliado | Motivo |
|---|---|---|---|---|
| M4 | Sí | Parcial | Parcial | Una sola medida de aislamiento informada (procesos no esenciales detenidos, PDF p. 5); que el servidor sea del Green Lab no dice que estuviera dedicado o reservado, y el reposo se observó sin cifra (PDF p. 5): condiciones de Parcial; conciliación, entrada 9 |

**Rigor conciliado:** 0,80 (8,0 / 10)
**Metrología conciliada:** 0,64 (4,5 / 7)
**Global conciliado:** 0,74 (12,5 / 17) → banda media (antes: 0,76, banda alta)
