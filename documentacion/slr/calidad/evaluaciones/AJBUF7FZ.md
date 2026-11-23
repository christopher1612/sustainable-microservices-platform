# Calidad · `AJBUF7FZ` · primera evaluación

**Estudio:** De Medeiros, Muñante, Chabridon, Perdigão Batista y Conan (2025), *Adaptable Teastore with Energy Consumption Awareness: A Case Study*, First Workshop on Adaptable Cloud Architectures, EPTCS 438, pp. 100–122.
**PDF leído:** adjunto `DJU59P5Z` (`AJBUF7FZ.pdf`), PDF pp. 1–23 (cuerpo pp. 1–22), versión publicada (EPTCS 438, doi:10.4204/EPTCS.438.6, licencia CC BY, PDF p. 1).
**Tipo:** P, porque el aporte principal es una herramienta propia (EnCoMSAS) y la extensión de Adaptable TeaStore que la usa; la validación es un experimento comparativo con 30 repeticiones. La etiqueta «case study» de los autores no decide el tipo.
**Bloque M:** aplica: informa energía propia en J por variante y por microservicio (Tablas 7–10, PDF pp. 14–20).

| Ítem | Respuesta | Valor | Evidencia (PDF p. N) |
|---|---|---:|---|
| G1 | Sí | 1 | PDF p. 6: «The goal of the study is to validate the effectiveness of EnCoMSAS to monitor energy consumption at design- and run-time»; RQ1–RQ4 e hipótesis explícitas. |
| G2 | Parcial | 0,5 | (1) Adaptable TeaStore, seis microservicios, servicio de recomendación (PDF pp. 3–4). (3) Escala: carga Medium, 30 iteraciones de 100 s (PDF pp. 7–8). (2) Entorno: hardware de cinco clústeres de Grid'5000 (Tabla 1, PDF p. 9), pero sin versión de sistema operativo, Docker ni Scaphandre. Falta un elemento. |
| G3 | Sí | 1 | PDF pp. 6–9: protocolo descrito (calentamiento de 20 s, 100 s de medición, 30 repeticiones, limpieza del entorno, mismos nodos por escenario), pruebas estadísticas nombradas y datos en Zenodo; responde a RQ1–RQ4. |
| G4 | Parcial | 0,5 | Los hallazgos sobre variantes y clústeres se apoyan en las Tablas 7–10. Pero el cuerpo se contradice en una cifra que no cambia la conclusión: «relative standard deviations show that the fluctuations of the values are small (i.e., less than 1)» (PDF p. 8) frente a RSEC de 1,78 (Tabla 8, PDF p. 17) y 1,47 (Tabla 9, PDF p. 19); y «SlopeOne saves 49% in the Chifflot cluster» (PDF p. 15) frente a −50 en la Tabla 7 (PDF p. 14). |
| G5 | Sí | 1 | PDF p. 20, sección 6: amenazas internas, de constructo y externas, rotuladas. |
| G6 | Parcial | 0,5 | Resumen (PDF p. 1): «The observed correlation between CPU usage and energy consumption collected by EnCoMSAS provides evidence supporting the validity of the collected energy measurements». El cuerpo advierte que «the observed energy consumption may be partially reflective of CPU usage by design, and not an entirely independent metric» (PDF p. 12). Las demás afirmaciones del resumen están en el cuerpo. |
| P1 | Sí | 1 | PDF pp. 4–6: arquitectura (Fig. 3), clases, entradas (nombre de la aplicación, PID de contenedores), salidas (energía por intervalo), cálculo (`E = Σ (Pi + Pi+1)/2 · δt`) y supuestos (intervalo mínimo de 2 s). |
| P2 | Parcial | 0,5 | PDF pp. 9–13: la herramienta de evaluación se ejecuta, pero su validación (RQ1) es la correlación con la CPU, que el propio texto reconoce no independiente (PDF p. 12); no hay referencia independiente. |
| P3 | No | 0 | PDF p. 5: «We conducted the same set of experiments using PowerAPI. However, given the similarity of the results reported by both tools [11], we chose to proceed with Scaphandre»; no se muestran resultados de la otra herramienta. |
| P4 | Sí | 1 | PDF pp. 8–9: TeaStore en nodos físicos de cinco clústeres de Grid'5000. |
| P5 | Parcial | 0,5 | PDF pp. 7–8: calentamiento de 20 s antes de cada medición; la limpieza del entorno de Grid'5000 tras cada ejecución no es por sí una medida de aislamiento ni de enfriamiento declarada. Una medida. |
| M1 | Sí | 1 | PDF p. 5: Scaphandre, alcance por proceso filtrado a los PID de los contenedores; PDF p. 3: los medidores software «estimate energy consumption through mathematical models» y PDF p. 12: «energy consumption was estimated using Scaphandre». |
| M2 | Sí | 1 | PDF pp. 8, 14, 17, 19: 30 iteraciones por condición y desviación típica relativa por condición (RSEC en las Tablas 7, 8 y 9). |
| M3 | Parcial | 0,5 | PDF pp. 7–9: generador (HttpLoadGenerator de TeaStore), perfil nombrado («Medium workload») y duración (100 s); la tasa de la carga Medium no se imprime (solo el pico de 1000 peticiones en paralelo del calentamiento). |
| M4 | Parcial | 0,5 | PDF pp. 8–9: no se mide el reposo; aislamiento con una sola medida (cada escenario siempre en el mismo nodo; limpieza del entorno tras cada ejecución). |
| M5 | Parcial | 0,5 | PDF pp. 8 y 14–19: energía en J correcta; la ventana fija de 100 s está en el método («collects the energy consumed… during 100 seconds», PDF p. 8), no junto a las cifras de las tablas. Unidad funcional inferible del método. |
| M6 | Parcial | 0,5 | PDF pp. 14–20: prueba de Wilcoxon-Mann-Whitney con valor p para cada diferencia y diferencia porcentual (%DEC); no se informa un tamaño de efecto estandarizado. |
| M7 | Sí | 1 | PDF p. 9: «All raw data collected in the experiments can be accessed at Zenodo (https://doi.org/10.5281/zenodo.17122074)». |

**Rigor (G + tipo):** 0,68 (7,5 / 11)
**Metrología (M):** 0,71 (5,0 / 7)
**Global:** 0,69 (12,5 / 18) → banda media

**Observaciones:**
- G6: duda entre Parcial y Sí; se elige Parcial (regla 3). Con Sí, global 0,72 (13,0 / 18), banda media.
- P5: duda entre Parcial y Sí (si la limpieza del entorno cuenta como aislamiento de procesos ajenos); se elige Parcial. Con Sí, global 0,72, banda media.
- M5: duda entre Parcial y Sí (la ventana está declarada, pero no junto a las cifras); se elige Parcial. Con Sí, global 0,72, banda media.
- M6: duda entre Parcial y Sí (si la diferencia porcentual cuenta como tamaño de efecto); se elige Parcial. Con Sí, global 0,72, banda media. Dos cualesquiera de estas cuatro alternativas juntas darían 0,75, banda alta: se informa para la sensibilidad.
- M1: el texto llama a la misma fuente «virtual machine's resource usage» (PDF p. 12) y dice que Scaphandre mide «all processes running on the virtual machine» (PDF p. 18), aunque los nodos de Grid'5000 son físicos; el alcance de las cifras (proceso o contenedor) no cambia.
- El texto confirma no normalidad con Shapiro (PDF p. 8) y aplica después correlación de Pearson.
- Las Figs. 6 y 9 cubren 50 s, aunque la ventana declarada es de 100 s (PDF pp. 8, 12 y 19).
- Misma línea y grupo que `6IH2RRGU`: a efectos de §7.3 cuentan como uno.

## Normalización del 2026-11-14

Sección añadida después de la evaluación, al normalizar la aplicación del instrumento entre lotes (`../reglasDeAplicacion.md`). La tabla de ítems de arriba y su puntuación son el resultado original y no se modifican; aquí se da el resultado normalizado. Se informan siempre los dos.

| Ítem | Original | Normalizado | Regla | Evidencia o motivo |
|---|---|---|---|---|
| G6 | Parcial | No | R5 | La afirmación de validez de las mediciones de EnCoMSAS (PDF p. 1) no tiene en el cuerpo un contraste con una referencia independiente, y el propio cuerpo advierte que la correlación con la CPU no es independiente (PDF p. 12) |

**Rigor normalizado:** 0,64 (7,0 / 11)
**Metrología normalizada:** 0,71 (5,0 / 7)
**Global normalizado:** 0,67 (12,0 / 18) → banda media (original: 0,69, banda media)
