# Calidad · `57AIHYEQ` · segunda evaluación

**Estudio:** Nunavath, Marannan, Mirzayev, Siddagoni Bikshapathi y Sottarov, 2025, «Sustainable Cloud-Native Infrastructure: AI, Edge, and 5G»
**PDF leído:** adjunto `4S2JSRVM` (57AIHYEQ.pdf), pp. 1–5, versión publicada (ICSIT 2025, IEEE, DOI 10.1109/ICSIT65336.2025.11294470)
**Tipo:** P, porque el aporte es un modelo propio (SCALE, «proposed theoretical model», p. 2) con una comparación simulada
**Bloque M:** aplica, porque informa cifras propias de energía (kWh) y carbono (kg CO₂ eq.) (fig. 2 y fig. 4, p. 4)

| Ítem | Respuesta | Valor | Evidencia (PDF p. N) |
|---|---|---:|---|
| G1 | Parcial | 0,5 | Resumen (p. 1): «the concept of SCALE … model is presented as a background tool to the resolution of the burning problems of sustainability»; objetivo genérico, sin pregunta ni propiedad que deba demostrar la validación |
| G2 | No | 0 | (1) dominio: nube nativa con IA, borde y 5G (pp. 1–3). (2) entorno: solo «simulated workload deployments using container orchestration» (p. 4), sin herramienta, versión ni configuración. (3) escala: no se informa número de servicios ni carga. Faltan dos |
| G3 | No | 0 | §IV (pp. 3–4): el método se reduce a una frase («The experiments simulated workload deployments … with and without carbon-aware scheduling, AI optimization, and edge offloading strategies»); no se describe simulador, carga, parámetros ni corridas |
| G4 | Parcial | 0,5 | Las cifras de §4.1 (p. 4) se leen en figs. 2–5 (≈1250, ≈890, ≈620 kWh: 620/1250 → 50,4 %, 620/890 → 30,3 %). La conclusión (p. 4) añade afirmaciones sin datos («summarized the best practices in the prior studies», «intelligent enough, ethical enough, and green enough») y §3.1.2 (p. 3) atribuye impactos sin datos propios |
| G5 | No | 0 | pp. 1–4 completas: no se discuten amenazas ni limitaciones |
| G6 | Sí | 1 | Resumen (p. 1): ahorros sustanciales de energía y carbono y mejor rendimiento y disponibilidad; están en el cuerpo (figs. 2–5, p. 4). Sin cifras en el resumen |
| P1 | Parcial | 0,5 | §III (pp. 2–3): cinco pilares descritos en prosa y diagrama (fig. 1); sin entradas, salidas ni supuestos |
| P2 | Sí | 1 | §IV (pp. 3–4): «simulated workload deployments», con resultados en figs. 2–5 |
| P3 | Parcial | 0,5 | p. 4: «we compared it against two baseline scenarios: Traditional Cloud and Edge + 5G»; condiciones sin la propuesta, sin justificar su elección ni su configuración |
| P4 | No | 0 | Simulación que no informa valores ni fuente de sus parámetros (p. 4) |
| P5 | No | 0 | La validación es una comparación de tres escenarios; p. 4: ningún control de confusión informado |
| M1 | No | 0 | p. 4: no se nombra simulador, modelo ni fuente de la cifra de energía o de carbono |
| M2 | No | 0 | p. 4: un valor por escenario, sin repeticiones ni dispersión |
| M3 | No | 0 | p. 4: no se describe generador, perfil ni duración de la carga simulada |
| M4 | No | 0 | p. 4: no se trata el reposo ni el aislamiento |
| M5 | No | 0 | kWh y kg CO₂ eq. correctos (figs. 2 y 4, p. 4), pero sin unidad funcional ni período: no se sabe a qué trabajo corresponden 620 kWh |
| M6 | No | 0 | Diferencias del resumen y de la conclusión apoyadas solo en porcentajes (p. 4) |
| M7 | No | 0 | pp. 1–5: sin enlace a código, datos ni paquete |

**Rigor (G + tipo):** 0,36 (4 / 11)
**Metrología (M):** 0,00 (0 / 7)
**Global:** 0,22 (4 / 18) → banda baja

**Observaciones:**
- G3: dudé entre No (diseño no descrito) y Parcial (comparación adecuada sin detalle para repetirla). Con Parcial, global 4,5/18 = 0,25, banda baja.
- P5: se aplicó porque la validación compara la propuesta con dos escenarios; con NA, global 4/17 = 0,24, banda baja.
- P2: se puntuó Sí porque el texto informa una simulación con resultados (regla 2), aunque nada de esa simulación es verificable; el defecto se recoge en G3, P4 y M1–M4.
