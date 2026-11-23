# Calidad · `RPULKEBA` · primera evaluación

**Estudio:** Di Meglio y Starace, 2024, *Evaluating Performance and Resource Consumption of REST Frameworks and Execution Environments: Insights and Guidelines for Developers and Companies*
**PDF leído:** adjunto `ZE3FBEB9` (`RPULKEBA.pdf`), PDF pp. 1–20 (referencias omitidas), versión publicada (IEEE Access 12, doi:10.1109/ACCESS.2024.3489892, PDF p. 1)
**Tipo:** E, porque compara 12 configuraciones de *framework* y entorno de ejecución con la misma carga, el mismo servidor y tres repeticiones (control experimental); la canalización y la API de referencia son subproductos del experimento
**Bloque M:** aplica (energía de la máquina medida con PowerStat)

**Elegibilidad:** se propone excluir por CI3 (ver `documentacion/slr/elegibilidad/incluidos-loteC.csv`). Esta ficha se conserva por si los autores no confirman la exclusión.

| Ítem | Respuesta | Valor | Evidencia (PDF p. N) |
|---|---|---:|---|
| G1 | Sí | 1 | PDF p. 4: «RQ1: How do the REST API framework and execution environment affect performance? RQ2: How do the REST API framework and execution environment affect computational resources efficiency?» |
| G2 | Sí | 1 | (1) API de reservas deportivas con sus *endpoints* (PDF pp. 4–5, Tabla 1); (2) servidores AMD Ryzen 9 5900X, 64 GB, con *frameworks*, entornos y PostgreSQL con versión (PDF pp. 5, 7); (3) 250 usuarios concurrentes en cinco grupos (PDF p. 6) |
| G3 | Sí | 1 | Diseño de 12 configuraciones, carga y estrés con JMeter, canalización automatizada en cuatro pasos y tres repeticiones (PDF pp. 6–8); pruebas de hipótesis con Bonferroni y delta de Cliff (PDF pp. 14–15); paquete en Zenodo. Responde RQ1 y RQ2 |
| G4 | Parcial | 0,5 | Los hallazgos se apoyan en las Tablas 4–6 y las Figs. 4–9, pero hay cifras que el cuerpo contradice sin cambiar la conclusión: Django «both with 2.22 kWh» (PDF p. 13) frente a 77,8 kWh/año en la Tabla 6 (PDF p. 14); el ahorro «approximately 40 kWh» (PDF p. 13) frente a 125,8 − 77,8 = 48 kWh en la Tabla 6; «130% shorter» (PDF p. 9) |
| G5 | Sí | 1 | §V con amenazas a la validez interna y externa, siguiendo a Wohlin (PDF p. 18) |
| G6 | Sí | 1 | «significant differences in performance and computational resource consumption» (resumen, PDF p. 1): diferencias en las Tablas 4–6 y pruebas sobre CPU, memoria y energía (Figs. 7–9, PDF pp. 15–19) |
| E1 | Sí | 1 | VI: *framework* (5) y entorno de ejecución (2 o 3 por lenguaje), 12 configuraciones con versión (PDF p. 5, Tabla 2); VD de rendimiento y de recursos definidas (PDF pp. 6–7) |
| E2 | Parcial | 0,5 | Se separan entornos «traditional» y «emerging» (PDF p. 5), pero no se declara ninguno como referencia; las comparaciones son entre tratamientos (PDF pp. 9–18) |
| E3 | Sí | 1 | Servidores dedicados (PDF p. 7), servicios no esenciales desactivados (PDF p. 18), espera hasta que CPU y memoria se estabilicen antes de cada corrida (PDF p. 8) y generador de carga en otra máquina (PDF p. 8) |
| E4 | Parcial | 0,5 | El sistema bajo prueba es un prototipo industrial justificado por ser más complejo que las API de una sola ruta (PDF pp. 4, 18), sin nombre ni versión propia; las versiones impresas son las de los *frameworks* (tratamientos) (PDF p. 5) |
| M1 | Sí | 1 | PowerStat (PDF p. 7); alcance: «energy consumption of the machine running the REST API» (PDF p. 7); tratamiento: «we also measured» (PDF p. 7) |
| M2 | Parcial | 0,5 | Tres repeticiones por configuración (PDF p. 8); la Tabla 6 (PDF p. 14) da solo medias, la Fig. 6 (PDF p. 12) superpone las series de cada repetición y la única desviación típica de potencia es agregada sobre las dos configuraciones Python (PDF p. 11) |
| M3 | Sí | 1 | JMeter, cinco grupos de usuarios, rampa de 10 usuarios por minuto hasta 250 concurrentes y unos 10 min en pico (PDF p. 6, Fig. 1) |
| M4 | Sí | 1 | Reposo medido con cifra: experimento de 10 min sin carga (PDF p. 8) y columna «Idle workload» en Wh por configuración (Tabla 6, PDF p. 14) |
| M5 | No | 0 | Unidades mal usadas: «The energy consumption expressed in Watts» (PDF p. 7), «Energy consumption (in Watts)» (PDF pp. 11–12), «lowest average energy consumption of 8 Watts» (PDF p. 11). La unidad funcional sí se declara (JPO en J por petición, PDF p. 7) |
| M6 | Parcial | 0,5 | Mann–Whitney o t con Bonferroni y delta de Cliff sobre CPU, memoria y energía (PDF pp. 14–19); las diferencias de rendimiento de las conclusiones (Bun y Node frente a Java y Python, PyPy frente a CPython, PDF p. 18) se apoyan solo en medias |
| M7 | Sí | 1 | `https://zenodo.org/doi/10.5281/zenodo.12722084` (PDF p. 20) |

**Rigor (G + tipo):** 0,85 (8,5 / 10)
**Metrología (M):** 0,71 (5,0 / 7)
**Global:** 0,79 (13,5 / 17) → banda alta

**Observaciones:**

- E2 (valor menor Parcial; alternativo Sí, si los entornos tradicionales se leen como referencia declarada): global 14,0/17 = 0,82 → alta.
- M5: la unidad funcional (J por petición) está bien declarada, pero el ítem exige ambas cosas y el uso de «W» por energía es el ejemplo literal de No.
- Las pruebas de hipótesis se hacen sobre las series promediadas punto a punto entre repeticiones (PDF p. 14), lo que trata muestras de una serie temporal como observaciones independientes; el instrumento no lo penaliza en M6 y se anota para la síntesis.
- El microservicio aparece solo dos veces, como ejemplo de lo que permite REST (PDF p. 1); la aplicación es una API con un contenedor por implementación y otro de PostgreSQL (PDF pp. 5–6). De ahí la propuesta de exclusión por CI3.

## Normalización del 2026-11-14

Sección añadida después de la evaluación, al normalizar la aplicación del instrumento entre lotes (`../reglasDeAplicacion.md`). La tabla de ítems de arriba y su puntuación son el resultado original y no se modifican; aquí se da el resultado normalizado. Se informan siempre los dos.

| Ítem | Original | Normalizado | Regla | Evidencia o motivo |
|---|---|---|---|---|
| M6 | Parcial | Sí | R4 | Las diferencias de consumo de recursos (energía incluida) del resumen y la conclusión tienen prueba de hipótesis y delta de Cliff (Fig. 9, PDF pp. 18–19); las diferencias de rendimiento, que solo se apoyan en medias, no se juzgan en M6 |

**Rigor normalizado:** 0,85 (8,5 / 10)
**Metrología normalizada:** 0,79 (5,5 / 7)
**Global normalizado:** 0,82 (14,0 / 17) → banda alta (original: 0,79, banda alta)
