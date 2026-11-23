# Calidad · `57AIHYEQ` · primera evaluación

**Estudio:** Nunavath, Marannan, Bikshapathi, Mirzayev y Sottarov (2025), *Sustainable Cloud-Native Infrastructure: AI, Edge, and 5G*, International Conference on Sustainability, Innovation & Technology (ICSIT).
**PDF leído:** adjunto `4S2JSRVM` (`57AIHYEQ.pdf`), PDF pp. 1–5, versión publicada (pie de IEEE con DOI 10.1109/ICSIT65336.2025.11294470, PDF p. 1).
**Tipo:** P, porque el aporte principal es un modelo propio (SCALE, cinco pilares) y se valida con una comparación frente a dos escenarios de referencia.
**Bloque M:** aplica: informa cifras propias de energía en kWh y de carbono en kg CO₂ eq. (Figs. 2 y 4, PDF p. 4).

| Ítem | Respuesta | Valor | Evidencia (PDF p. N) |
|---|---|---:|---|
| G1 | Parcial | 0,5 | PDF p. 1: «the SCALE … model is presented as a background tool to the resolution of the burning problems of sustainability»; PDF p. 4: «To evaluate the effectiveness of the proposed SCALE model». Objetivo genérico, sin pregunta ni hipótesis. |
| G2 | No | 0 | (1) Infraestructura cloud-native con IA, edge y 5G (PDF pp. 1–3). (2) Entorno: no se dice qué simulador ni qué plataforma. (3) Escala: no se informa número de servicios ni carga (PDF p. 4). Faltan dos elementos. |
| G3 | No | 0 | PDF p. 4: «The experiments simulated workload deployments using container orchestration with and without carbon-aware scheduling, AI optimization, and edge offloading strategies». No se describe cómo se simuló ni cómo se implementó SCALE. Diseño no descrito. |
| G4 | Parcial | 0,5 | Energía, latencia, carbono y disponibilidad salen de las Figs. 2–5 (PDF p. 4). La conclusión sobre «intelligent enough, ethical enough, and green enough» sistemas (PDF p. 4) y el impacto en ciudades inteligentes y regulación (PDF p. 3) se apoyan solo en argumentación. |
| G5 | No | 0 | PDF pp. 1–4: no hay amenazas ni limitaciones. |
| G6 | Sí | 1 | Resumen (PDF p. 1): ahorros «substantial» de energía y carbono y mejor rendimiento y disponibilidad. En el cuerpo: 50,4 % y 30,3 % de reducción de energía (PDF p. 4; la Fig. 2 da ≈1250, ≈890 y ≈620 kWh, 620/1250 = 0,496 y 620/890 = 0,697), 310 kg CO₂ eq., 25 ms frente a 135 ms y 99,8 %. |
| P1 | Parcial | 0,5 | PDF pp. 2–3: cinco pilares y Fig. 1 descritos en alto nivel; sin entradas, salidas ni supuestos. |
| P2 | Parcial | 0,5 | PDF p. 4: hay cifras, pero de una simulación no descrita; no se puede ver qué parte de SCALE se puso a prueba. |
| P3 | Parcial | 0,5 | PDF p. 4: «we compared it against two baseline scenarios: Traditional Cloud and Edge + 5G», sin definir ni justificar esas líneas base. |
| P4 | No | 0 | PDF p. 4: simulación sin valores ni fuente de sus parámetros. |
| P5 | No | 0 | PDF p. 4: experimento comparativo sin ninguna medida de control de factores de confusión. |
| M1 | No | 0 | PDF p. 4: «The following metrics were measured: i) Energy Consumption (kWh)…», sin fuente, modelo ni alcance. |
| M2 | No | 0 | PDF p. 4: un valor por escenario, sin repeticiones ni dispersión. |
| M3 | No | 0 | PDF p. 4: «simulated workload deployments», sin generador, perfil ni duración. |
| M4 | No | 0 | PDF p. 4: no se trata el consumo en reposo. |
| M5 | No | 0 | PDF p. 4: kWh y kg CO₂ eq. son unidades correctas, pero no hay unidad funcional ni periodo. |
| M6 | No | 0 | PDF p. 4: las diferencias (50,4 %, 30,3 %) son solo porcentajes. |
| M7 | No | 0 | PDF pp. 1–5: no hay enlace a código ni a datos. |

**Rigor (G + tipo):** 0,32 (3,5 / 11)
**Metrología (M):** 0,00 (0,0 / 7)
**Global:** 0,19 (3,5 / 18) → banda baja

**Observaciones:**
- P2: duda entre Parcial y Sí (hay resultados numéricos, pero de una simulación no descrita); se elige Parcial (regla 3). Con Sí, global 0,22 (4,0 / 18), banda baja.
- Elegibilidad: incluido; el objeto es una infraestructura cloud-native en la que la arquitectura de microservicios es uno de cinco pilares (frontera con CI3, anotada en `incluidos-loteA.csv`).
- Las Figs. 2 y 3 usan línea para tres escenarios categóricos; los valores de la Fig. 2 se leen en la página, no están impresos.

## Conciliación del 2026-11-18

Sección añadida después de la conciliación de la primera y la segunda evaluación (`../conciliacion.md`, instrumento §6.4). La tabla de ítems de arriba y su puntuación son el resultado de la primera evaluación tal como se escribió y no se modifican. Aquí van solo los ítems en los que el valor conciliado difiere del de esta ficha; las entradas en las que se mantuvo el de esta ficha están en `../conciliacion.md`. La puntuación conciliada es la definitiva y la que usa la síntesis.

| Ítem | Primera | Segunda | Conciliado | Motivo |
|---|---|---|---|---|
| P2 | Parcial | Sí | Sí | Hay una simulación que pone a prueba la propuesta frente a dos líneas base («with and without carbon-aware scheduling, AI optimization, and edge offloading strategies») con resultados numéricos (Figs. 2–5, PDF p. 4). Que no esté descrita lo puntúan G3, P4 y M3 (regla 5); conciliación, entrada 2 |

**Rigor conciliado:** 0,36 (4,0 / 11)
**Metrología conciliada:** 0,00 (0,0 / 7)
**Global conciliado:** 0,22 (4,0 / 18) → banda baja (antes: 0,19, banda baja)
