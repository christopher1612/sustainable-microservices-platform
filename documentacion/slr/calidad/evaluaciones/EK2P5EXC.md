# Calidad · `EK2P5EXC` · primera evaluación

**Estudio:** Olariu, Haivas y Alboaie, 2025. *Sustainable Cloud Migration: An Analysis of Environmental Impacts and Strategic Optimizations.* Procedia Computer Science 270 (KES 2025).
**PDF leído:** adjunto `ZXZUUTDU` (`EK2P5EXC.pdf`), PDF pp. 1–10, versión publicada (aviso de Elsevier y DOI 10.1016/j.procs.2025.09.461 impresos en PDF p. 1)
**Tipo:** E, porque compara pares de tratamientos (versiones de biblioteca, estructuras de datos, ORM frente a SQL, índices, SQL frente a NoSQL, caché, Flask frente a Django, monolito frente a microservicios; Tabla 1, PDF p. 3) sin proponer un artefacto propio.
**Bloque M:** aplica: informa emisiones propias en kg CO2 estimadas con CodeCarbon (Tablas 2–12, PDF pp. 4–9).

| Ítem | Respuesta | Valor | Evidencia (PDF p. N) |
|---|---|---:|---|
| G1 | Sí | 1 | El objetivo general es genérico («This paper explores the sustainability implications of transitioning from on-premises infrastructure to cloud-based solutions», PDF p. 1), pero la Tabla 1 (PDF p. 3) declara un objetivo evaluable por experimento (p. ej., «To assess the impact of upgrading software libraries on performance and emissions»). |
| G2 | Parcial | 0,5 | Sistema: cada experimento se describe (PDF pp. 4–9); el de arquitectura tiene tres API, proveedor de identidad y pasarela (Fig. 6, PDF p. 9). Escala: 25.000 elementos, 1.000 usuarios con 100 pedidos (PDF pp. 4–5), tres servicios (PDF p. 9). Entorno: «Intel Core i7-4720HQ… 12GB RAM» (PDF p. 3), sin sistema operativo ni versión de ninguna pieza de software (tampoco de las versiones «old» y «new» de Pandas, PDF p. 4). Falta el elemento (2). |
| G3 | Parcial | 0,5 | Las comparaciones por pares pueden responder los objetivos de la Tabla 1, pero no el objetivo general: ningún experimento compara infraestructura local con nube (todos corren en un portátil, PDF p. 3). No es repetible: no da versiones, ni número de ejecuciones, ni la carga de las pruebas de carga (PDF pp. 8–9), y el monolito y los microservicios difieren también en hilos de trabajo («Monolith (20 worker threads)» frente a «Microservices (35 worker threads)», Tabla 12, PDF p. 9). |
| G4 | Parcial | 0,5 | Los resultados por experimento se apoyan en las Tablas 2–12 (PDF pp. 4–9). Otros hallazgos solo tienen argumentación o datos ajenos: que los proveedores avanzan hacia la neutralidad (informes de los proveedores, PDF p. 2), que la migración a la nube «provides substantial environmental benefits» (PDF p. 10) y que los microservicios «may not always be more efficient than monolithic architectures» (PDF p. 10), cuando el único dato propio dice «microservices are more efficient and environmentally friendly» (PDF p. 9). |
| G5 | Parcial | 0,5 | §4 «Limitations of the study» (PDF p. 9): «Applying these findings to a real-world project is essential to achieving more accurate and actionable results». Un solo tipo (externa), formulado como trabajo pendiente. |
| G6 | No | 0 | El resumen (PDF p. 1) afirma que adoptar «right-sizing resources, limiting test environments» mejora el balance ambiental: el cuerpo no lo estudia (PDF pp. 4–10). También da reducciones «between 88% and 99%» por mejoras de código; el 88 % no está en ninguna tabla (Tabla 2: −99,40 %, PDF p. 4). |
| E1 | Sí | 1 | Un factor de dos niveles por experimento (Tabla 1, PDF p. 3) y tres variables dependientes: «Duration (sec)», «Emissions (kg CO2)», «Emissions Rate (kg/s)» (Tablas 2–12, PDF pp. 4–9). |
| E2 | Sí | 1 | Cada tabla toma la primera fila como referencia y da «Improvements» respecto de ella (p. ej., «Using old version», «Without index», «Monolith», Tablas 2, 8 y 12, PDF pp. 4, 6, 9). |
| E3 | No | 0 | Metodología (PDF pp. 2–3) y casos (PDF pp. 4–9): no se informa orden, calentamiento, enfriamiento, aislamiento ni máquina dedicada. |
| E4 | No | 0 | El sistema de microservicios es propio, sin nombre ni justificación (PDF p. 9); Pandas sin versión (PDF p. 4). |
| M1 | Parcial | 0,5 | Fuente: CodeCarbon con Intel Power Gadget, «47 TDP was added to the library» (PDF p. 3), y la intensidad de carbono «per cloud region or country» (PDF p. 2), sin decir cuál. No dice qué cubre la cifra (CPU, RAM, máquina). Lo trata como medición («To be able to measure the effect and emissions», PDF p. 2). |
| M2 | No | 0 | Un valor por tratamiento en cada tabla (PDF pp. 4–9); no se informan repeticiones ni dispersión. |
| M3 | Parcial | 0,5 | Las entradas de las pruebas de código están descritas (25.000 elementos, consultas de las Tablas 5 y 7, PDF pp. 4–6). Las pruebas de carga (Flask/Django, monolito/microservicios) solo nombran el generador: «a bash script to execute serial or parallel curls or a specific tool like Apache JMeter» (PDF p. 8), sin tasa, usuarios ni duración. |
| M4 | No | 0 | PDF pp. 2–9: no se mide reposo ni se informa aislamiento. |
| M5 | Parcial | 0,5 | kg CO2 y kg/s (Tablas 2–12, PDF pp. 4–9), unidades correctas para emisiones; no informa energía. La unidad funcional (una ejecución de la tarea o de la prueba) solo se infiere. |
| M6 | No | 0 | Las diferencias del resumen y las conclusiones son porcentajes entre valores únicos (PDF pp. 1, 10). |
| M7 | No | 0 | PDF pp. 1–10: no hay enlace a código ni datos. |

**Rigor (G + tipo):** 0,50 (5,0 / 10)
**Metrología (M):** 0,21 (1,5 / 7)
**Global:** 0,38 (6,5 / 17) → banda baja

**Observaciones:**

Valores menores elegidos por duda (regla 3):

- G2: hardware nombrado sin sistema operativo ni versiones de software; el elemento (2) se trata como ausente. Valor alternativo Sí: global 7,0/17 = 0,41, banda baja.

Lecturas anotadas (no son dudas de valor):

- Tipo: como en otros benchmarks sin repeticiones, se asigna E por comparar tratamientos sin artefacto propio; la falta de repeticiones se puntúa en M2 y en G3 (regla 5).
- G1: se juzga con los objetivos por experimento de la Tabla 1, que son explícitos; el objetivo general es genérico y no coincide con lo que se mide (eso se juzga en G3).
- E1: los niveles de Pandas («old version», «new version», PDF p. 4) no se identifican, pero los demás factores sí; se da Sí al conjunto.
- Para la síntesis: solo §3.8 (PDF p. 9) trata microservicios, con hilos de trabajo distintos entre condiciones y una sola ejecución.

## Normalización del 2026-11-14

Sección añadida después de la evaluación, al normalizar la aplicación del instrumento entre lotes (`../reglasDeAplicacion.md`). La tabla de ítems de arriba y su puntuación son el resultado original y no se modifican; aquí se da el resultado normalizado. Se informan siempre los dos.

| Ítem | Original | Normalizado | Regla | Evidencia o motivo |
|---|---|---|---|---|
| TIPO | E | C | R6 | Un valor por tratamiento en cada tabla y ninguna repetición informada (Metodología y casos, PDF pp. 3–9); sin repeticiones no hay control experimental (instrumento §4) y, sin artefacto propio, el tipo es C |
| E1 | Sí | NA | R6 | Bloque E sustituido por el bloque C |
| E2 | Sí | NA | R6 | Bloque E sustituido por el bloque C |
| E3 | No | NA | R6 | Bloque E sustituido por el bloque C |
| E4 | No | NA | R6 | Bloque E sustituido por el bloque C |
| C1 | — | Parcial | R6 | Cada experimento se describe por el aspecto que aborda («Each experiment targets a specific aspect of cloud computing», PDF p. 4); se dice que PostgreSQL y MongoDB son muy usados (PDF pp. 5, 7), pero no por qué esos casos representan una migración a la nube |
| C2 | — | Parcial | R6 | Fuente e instrumento: CodeCarbon con Intel Power Gadget y TDP de 47 W en un i7-4720HQ (PDF p. 3); no se informa el período ni la duración de la recogida, salvo la duración medida de cada tarea (PDF pp. 4–9) |
| C3 | — | Parcial | R6 | Las conclusiones por técnica remiten a las Tablas 2–12 (PDF pp. 4–9), pero la de que los microservicios «may not always be more efficient than monolithic architectures» (PDF p. 10) no tiene datos y contradice la Tabla 12 (PDF p. 9), y las recomendaciones de dimensionamiento del resumen no se estudian |
| C4 | — | Parcial | R6 | La sección de limitaciones dice que aplicar los resultados a un proyecto real es necesario (PDF p. 9) sin concretar qué se traslada; las consideraciones finales generalizan a la migración a la nube (PDF p. 10). Valor alternativo No si se pesa la generalización |

**Rigor normalizado:** 0,50 (5,0 / 10)
**Metrología normalizada:** 0,21 (1,5 / 7)
**Global normalizado:** 0,38 (6,5 / 17) → banda baja (original: 0,38, banda baja)
