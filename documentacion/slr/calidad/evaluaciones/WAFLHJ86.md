# Calidad · `WAFLHJ86` · primera evaluación

**Estudio:** Vali, Azizi, Shojafar y Buyya, 2025, *Energy-Efficient Resource Management in Microservices-Based Fog and Edge Computing: State-of-the-Art and Future Directions*
**PDF leído:** adjunto `KFXW8QBR` (`WAFLHJ86.pdf`), PDF pp. 1–39 (pp. 39–46, referencias; leídas la introducción y el método, §2, la estructura y las tablas de §3 y §4–5), versión preprint (arXiv 2512.04093v1, cabecera de PDF p. 1; la plantilla de ACM Comput. Surv. lleva volumen, número y DOI vacíos)
**Tipo:** R, porque es una revisión (*survey*) de 136 estudios
**Bloque M:** NA (tipo R)

**Elegibilidad:** se propone excluir por CE4 (ver `documentacion/slr/elegibilidad/incluidos-loteC.csv`). Esta ficha se conserva por si los autores no confirman la exclusión.

| Ítem | Respuesta | Valor | Evidencia (PDF p. N) |
|---|---|---:|---|
| G1 | Parcial | 0,5 | Objetivo genérico sin preguntas: «This paper presents a comprehensive survey of state-of-the-art resource management strategies in microservices-based fog and edge computing, focusing on energy-efficient solutions» (PDF p. 1) |
| G2 | Parcial | 0,5 | (2) IEEE Xplore, ACM DL, SpringerLink, ScienceDirect y Wiley (PDF p. 3); (3) enero de 2020 a diciembre de 2024 (PDF p. 3). Falta parte de (1): el tema está, pero no hay preguntas (PDF pp. 1–3) |
| G3 | Sí | 1 | Una revisión de clasificación (taxonomía por subdominio, técnica y dominio energético) es adecuada al objetivo de ofrecer un panorama del área (PDF pp. 3, 10) |
| G4 | Parcial | 0,5 | La clasificación de las Tablas 2–11 (PDF pp. 11–36) es dato propio, pero el hallazgo principal del resumen, «the lack of synergy among fundamental resource management components» (PDF p. 1), se apoya en la comparación con otras revisiones (Tabla 1, PDF p. 9) y en argumentación, no en un análisis de los primarios; las direcciones de §4 (PDF pp. 37–38) son argumentativas |
| G5 | No | 0 | §1, §2, §4 y §5 revisadas (PDF pp. 1–9, 37–39): no hay amenazas ni limitaciones de la revisión |
| G6 | Parcial | 0,5 | El resumen dice «over 136 studies (2020–2024)» (PDF p. 1); el método da «a final corpus of 136 studies» e incluye artículos de 2025 en acceso anticipado (PDF p. 3); en las tablas de primarios se identifican 134 referencias distintas (Tablas 2, 4, 6, 8 y 10, PDF pp. 11–34) |
| R1 | Parcial | 0,5 | Criterios explícitos pero vagos y aplicados de forma incoherente: se retienen estudios «explicitly addressing energy-aware objectives within microservices-based fog or edge architectures» y se excluyen duplicados, no ingleses y «short or non-peer-reviewed works» (PDF p. 3), pero entre los primarios hay colocación de máquinas virtuales en centros de datos (Omer et al., PDF p. 12) y selección de réplicas en *Data Grids* (Satar et al., PDF p. 33) |
| R2 | Parcial | 0,5 | Cinco bases distintas y ventana de búsqueda (PDF p. 3), pero la cadena solo se describe por un ejemplo («"fog" OR "edge" OR "MEC" with "microservice" and the corresponding management term», PDF p. 3) |
| R3 | No | 0 | No se evalúa la calidad de los primarios (método, PDF p. 3; §3, PDF pp. 10–36) |
| R4 | Sí | 1 | Tablas por subdominio con cada primario, año, objetivos, familia de algoritmo y entorno (Tablas 2, 4, 6, 8, 10) y otras con idea principal, dominio energético, ventajas e inconvenientes (Tablas 3, 5, 7, 9, 11) (PDF pp. 11–36) |
| R5 | Parcial | 0,5 | Esquema de clasificación declarado (cinco subdominios × cuatro familias de algoritmo × dominio energético, PDF pp. 10–11), sin pasos descritos de cómo se clasificó |

**Rigor (G + tipo):** 0,50 (5,5 / 11)
**Metrología (M):** NA
**Global:** 0,50 (5,5 / 11) → banda media

**Observaciones:**

- La banda está en el umbral (0,50). R4 se puntúa Sí porque las tablas identifican a los primarios con datos básicos; la diferencia entre 134 referencias identificadas y 136 declaradas se juzga en G6. Si los conciliadores leen R4 como Parcial, global 5,0/11 = 0,45 → baja.
- G1 y G2 comparten la falta de preguntas de investigación desde preguntas distintas (regla 5): G1, objetivo evaluable; G2, elemento (1) del contexto de una revisión.
- La búsqueda no contiene términos de energía; la energía se filtra en el cribado (PDF p. 3). No cambia R2.
