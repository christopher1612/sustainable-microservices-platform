# Calidad · `QTP7YREF` · primera evaluación

**Estudio:** Kim, Kapenekakis, Thomsen, Ionescu, Albano y Jensen, 2026, *Green Architectural Reconstruction: Bridging the Gap between Code Efficiency and Sustainable Design*
**PDF leído:** adjunto `3NIMTZJG` (`QTP7YREF.pdf`), PDF pp. 1–6 (pp. 5–6, referencias), versión publicada (ICSE-Companion ’26, doi:10.1145/3774748.3795873, PDF p. 1)
**Tipo:** P, porque el aporte es un método propio (canal de reconstrucción arquitectónica con LLM) presentado como «vision paper» sin validación (sección 4: los artículos de visión puntúan 0 en P2–P4)
**Bloque M:** aplica (afirma un efecto sobre las emisiones sin cifra propia: M1–M6 = 0)

| Ítem | Respuesta | Valor | Evidencia (PDF p. N) |
|---|---|---:|---|
| G1 | Parcial | 0,5 | Objetivo genérico: «we propose an LLM-driven method to reverse-engineer legacy software architectures and support architectural reasoning» y «outline a research roadmap» (PDF p. 1); no dice qué propiedad comprobable debe demostrar la validación |
| G2 | No | 0 | Solo el dominio (sistemas heredados; servicio web industrial en Kubernetes, PDF pp. 3–4); no hay entorno con versión ni escala (PDF pp. 1–4) |
| G3 | Parcial | 0,5 | Adecuado para articular la visión y la hoja de ruta, pero promete «providing empirical evidence that LLM-driven insights can surpass the “ceiling”» (PDF p. 2) y no hay método que lo pueda responder; la validación industrial está «ongoing» (PDF pp. 3–4) |
| G4 | No | 0 | Los hallazgos son afirmaciones sin datos: «initial results suggest that Decomposed Prompting significantly improves the detection» (PDF p. 2), «Preliminary results suggest ... significant reductions in operational carbon emissions» (PDF p. 4), «our initial conceptual validation ... demonstrates the framework’s ability» (PDF p. 4) |
| G5 | Parcial | 0,5 | Limitaciones de un solo tipo y de pasada: el LLM «cannot quantify the real energy savings or refactoring effort» y la contabilidad energética del LLM «remains challenging» (PDF p. 3); no hay sección de amenazas |
| G6 | Sí | 1 | El resumen no hace afirmaciones cuantitativas ni de eficacia sobre resultados propios: describe la propuesta y la hoja de ruta (PDF p. 1) |
| P1 | Parcial | 0,5 | Tres fases descritas a alto nivel con entradas (código, grafo de llamadas, perfiles de energía) y salidas (UML o C4, lista de antipatrones, plan) (PDF pp. 2–3), sin modelo de lenguaje, *prompts* ni supuestos que permitan reconstruirlo |
| P2 | No | 0 | Artículo de visión; la validación es un caso industrial en curso sin resultados («We plan to present the metrics, energy deltas ... in a future publication», PDF p. 4) |
| P3 | No | 0 | Sin validación, no hay comparación |
| P4 | No | 0 | Sin validación |
| P5 | NA | — | No hay experimento comparativo |
| M1 | No | 0 | Afirma un efecto sin cifra propia (PDF p. 4); RAPL y Kepler se nombran como medición prevista, sin resultados |
| M2 | No | 0 | Ídem |
| M3 | No | 0 | Ídem |
| M4 | No | 0 | Ídem |
| M5 | No | 0 | Ídem; el «−1.8 kW» de la Fig. 1 (PDF p. 3) es una ilustración, no una cifra |
| M6 | No | 0 | Ídem |
| M7 | No | 0 | No hay enlace; publicar la herramienta es trabajo futuro («Open Source the Agent», PDF p. 4) |

**Rigor (G + tipo):** 0,30 (3,0 / 10)
**Metrología (M):** 0,00 (0,0 / 7)
**Global:** 0,18 (3,0 / 17) → banda baja

**Observaciones:**

- Bloque M: se aplica porque el estudio afirma «significant reductions in operational carbon emissions» (PDF p. 4) sin cifra propia; si se considerara NA, global 3,0/10 = 0,30 → baja. La banda no depende de ninguna duda.
- G5: las limitaciones citadas son de la propuesta (lo que el LLM no puede medir), no amenazas a la validez de un resultado; se les da Parcial por ser de un solo tipo.

## Conciliación del 2026-11-18

Sección añadida después de la conciliación de la primera y la segunda evaluación (`../conciliacion.md`, instrumento §6.4). La tabla de ítems de arriba y su puntuación son el resultado de la primera evaluación tal como se escribió y no se modifican. Aquí van solo los ítems en los que el valor conciliado difiere del de esta ficha; las entradas en las que se mantuvo el de esta ficha están en `../conciliacion.md`. La puntuación conciliada es la definitiva y la que usa la síntesis.

| Ítem | Primera | Segunda | Conciliado | Motivo |
|---|---|---|---|---|
| G3 | Parcial | No | No | Artículo de visión sin método propio: no declara procedimiento para la evidencia empírica que promete (PDF p. 2) ni para la «initial conceptual validation» que afirma la conclusión (PDF p. 4), con el caso industrial «ongoing» (PDF p. 3): no descrito; conciliación, entrada 15 |

**Rigor conciliado:** 0,25 (2,5 / 10)
**Metrología conciliada:** 0,00 (0,0 / 7)
**Global conciliado:** 0,15 (2,5 / 17) → banda baja (antes: 0,18, banda baja)
