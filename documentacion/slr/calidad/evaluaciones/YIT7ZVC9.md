# Calidad · `YIT7ZVC9` · primera evaluación

**Estudio:** Perdigão Batista, Barros, Batista, Chabridon y Conan, 2025, *Achieving Energy Efficiency in Microservice-Based Cloud Applications: A Systematic Study*
**PDF leído:** adjunto `R34HBTEN` (`YIT7ZVC9.pdf`), PDF pp. 1–19 (referencias generales omitidas; leída la lista S1–S25), versión preprint (HAL hal-05253474v1, depositada el 7 de octubre de 2025; cabecera de PDF p. 1)
**Tipo:** R, porque es una revisión sistemática de 25 estudios
**Bloque M:** NA (tipo R)

| Ítem | Respuesta | Valor | Evidencia (PDF p. N) |
|---|---|---:|---|
| G1 | Sí | 1 | Objetivo y RQ1–RQ3 explícitos (estrategias, experimentación, mecanismos de medición) con su justificación (PDF pp. 4–5) |
| G2 | Sí | 1 | (1) Tema y preguntas (PDF pp. 4–5); (2) ACM DL, IEEE Xplore, Scopus, SpringerLink (PDF p. 5); (3) «until the end of 2024» (PDF p. 5) |
| G3 | Sí | 1 | Una revisión sistemática siguiendo a Kitchenham es adecuada a preguntas de panorama sobre estrategias, experimentación y medición (PDF p. 4) |
| G4 | Parcial | 0,5 | Los hallazgos salen de la clasificación y los recuentos (Fig. 2; 20 estudios con medición lógica, 4 física y 1 sin medición = 25, PDF pp. 12–13), pero el cuerpo se contradice en cifras que no cambian la conclusión: Design-Time Sustainability tiene dos estudios en el texto (S22, S16, PDF p. 9) y seis en la Fig. 2 (PDF p. 13); S17 aparece como ejemplo de configuración detallada (PDF p. 11) y en la Fig. 2 en reproducibilidad media, con S16 como único estudio alto; «Dynamic Adaptation ... the most prevalent» (PDF p. 10) con 6 estudios, empatada con otras dos categorías (Fig. 2) |
| G5 | Sí | 1 | §6 con validez externa, de selección y de datos (sin literatura gris, sin bola de nieve, bases no exhaustivas) (PDF p. 15) |
| G6 | Sí | 1 | «25 studies were selected» (PDF p. 2) = 25 estudios (PDF pp. 6, 17–19); no hay otras afirmaciones cuantitativas |
| R1 | Parcial | 0,5 | Criterios de inclusión y exclusión explícitos (Tabla 1, PDF p. 6) pero vagos («It focuses on power efficiency») y con la regla «met at least one IC» (PDF p. 5); entran estudios de microarquitectura de estados de reposo de CPU (S4, S5, S25, PDF pp. 18–19) pese a EC1 «does not concern software architectures» |
| R2 | Sí | 1 | Cadena completa (PDF p. 5), cuatro bases distintas y fecha («until the end of 2024») (PDF p. 5); recuentos por base en la Fig. 1 (PDF p. 6) |
| R3 | Parcial | 0,5 | Solo se evalúa la reproducibilidad con tres niveles definidos (alta, media, baja) y resultado por estudio (PDF p. 11, Fig. 2 en p. 13); no hay evaluación de la calidad del diseño ni de la medición |
| R4 | Sí | 1 | Lista S1–S25 con autores, título, sede y año (PDF pp. 17–19) y asignación de cada estudio a estrategia, mecanismo de medición y reproducibilidad (Fig. 2, PDF p. 13) |
| R5 | Parcial | 0,5 | La síntesis se infiere («Quantitative and qualitative analysis», Fig. 1, PDF p. 6; categorías tomadas de [1], PDF p. 13) sin nombrar un método ni describir sus pasos |

**Rigor (G + tipo):** 0,82 (9,0 / 11)
**Metrología (M):** NA
**Global:** 0,82 (9,0 / 11) → banda alta

**Observaciones:**

- R3 (valor menor Parcial; alternativo Sí, si la escala de reproducibilidad se acepta como instrumento de calidad): global 9,5/11 = 0,86 → alta. La banda no cambia con ninguna alternativa.
- La cadena excluye «edge» y «fog» y exige «evaluation» (PDF p. 5); IEEE Xplore devuelve 3 resultados (PDF p. 6). Limita la cobertura, pero R2 se cumple según su regla.
- El texto remite a «Table 2» para los criterios, que están en la Tabla 1 (PDF pp. 5–6).
- `T7P48XJA` (de este lote) es su primario S1 (PDF p. 17): en la síntesis no suman como evidencia independiente (instrumento §7.4).
