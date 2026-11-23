# Calidad · `QTP7YREF` · segunda evaluación

**Estudio:** Kim, Kapenekakis, Thomsen, Ionescu, Albano y Jensen, 2026, «Green Architectural Reconstruction: Bridging the Gap Between Code Efficiency and Sustainable Design»
**PDF leído:** adjunto `3NIMTZJG` (QTP7YREF.pdf), pp. 1–6, versión publicada (ICSE-Companion '26, ACM, doi 10.1145/3774748.3795873); la p. 6 contiene las revisiones del congreso
**Tipo:** P, porque es un artículo de visión que propone un método propio (reconstrucción arquitectónica con LLM) sin validación; puntúa 0 en P2–P4 (sección 4)
**Bloque M:** aplica, porque afirma un efecto sobre las emisiones («can lead to significant reductions in operational carbon emissions», p. 4) sin cifras propias: M1–M6 puntúan 0

| Ítem | Respuesta | Valor | Evidencia (PDF p. N) |
|---|---|---:|---|
| G1 | Parcial | 0,5 | Resumen (p. 1): «This vision paper articulates the concept of Green Architectural Reconstruction» y «we propose an LLM-driven method»; objetivo genérico sin pregunta ni propiedad comprobable |
| G2 | No | 0 | (1) dominio: sistemas heredados y microservicios (pp. 1–2); (2) entorno: no se informa; (3) escala: «a large-scale legacy web service» (p. 3) sin cifras. Faltan dos |
| G3 | No | 0 | La introducción promete «empirical evidence that LLM-driven insights can surpass the “ceiling” of localized code optimizations» (p. 2) y no hay método descrito que la produzca; el caso industrial está en curso (pp. 3–4) |
| G4 | No | 0 | Los resultados son afirmaciones sin datos: «initial results suggest that Decomposed Prompting significantly improves the detection» (p. 2); «Preliminary results suggest that addressing architectural hotspots … can lead to significant reductions» (p. 4); «our initial conceptual validation … demonstrates the framework’s ability» (p. 4) |
| G5 | Parcial | 0,5 | §2.3 (p. 3): los LLM «cannot quantify the real energy savings or refactoring effort» y la contabilidad energética de los propios LLM «remains challenging»; limitaciones del método mencionadas de pasada, sin sección de amenazas |
| G6 | Sí | 1 | El resumen (p. 1) no hace afirmaciones cuantitativas ni de eficacia: «articulates», «we propose», «we explore», «We outline a research roadmap» |
| P1 | Parcial | 0,5 | Pipeline de tres fases (§2.1–2.3, pp. 2–3; fig. 1, p. 3) con entrada (código fuente) y salidas (vistas UML/C4, plan de refactorización); sin modelos, prompts ni supuestos que permitan reconstruirlo |
| P2 | No | 0 | Sin validación: el caso industrial está «currently conducting» y sus métricas se presentarán «in a future publication» (pp. 3–4) |
| P3 | No | 0 | Sin validación ni comparación (pp. 3–4) |
| P4 | No | 0 | Sin validación (pp. 3–4) |
| P5 | NA | — | No hay experimento comparativo |
| M1 | No | 0 | Sin cifra propia; RAPL y Kepler se nombran como plan de medición (p. 4) |
| M2 | No | 0 | Sin cifra propia (pp. 1–4) |
| M3 | No | 0 | Sin cifra propia (pp. 1–4) |
| M4 | No | 0 | Sin cifra propia; la línea base SCI es un plan (p. 4) |
| M5 | No | 0 | Sin cifra propia; los valores de la fig. 1 (3 kW, 3 kWh, −1,8 kW, p. 3) son ilustrativos y mezclan potencia y energía |
| M6 | No | 0 | Afirma una reducción (p. 4) sin análisis |
| M7 | No | 0 | Publicar el agente queda como trabajo futuro (p. 4) |

**Rigor (G + tipo):** 0,25 (2,5 / 10)
**Metrología (M):** 0,00 (0 / 7)
**Global:** 0,15 (2,5 / 17) → banda baja

**Observaciones:**
- G3: dudé entre No y Parcial (para articular una visión, la argumentación conceptual es adecuada; solo falla el objetivo de aportar evidencia empírica). Con Parcial, global 3/17 = 0,18, banda baja.
- Bloque M: se aplicó porque la p. 4 afirma resultados preliminares de reducción de emisiones. Si se considerase un artículo de visión que no afirma efectos, el bloque sería NA y la global 2,5/10 = 0,25, banda baja.
- El PDF registrado incluye las revisiones del congreso (p. 6); no se usaron para puntuar.
