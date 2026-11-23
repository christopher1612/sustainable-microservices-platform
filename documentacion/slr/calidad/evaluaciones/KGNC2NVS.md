# Calidad · `KGNC2NVS` · primera evaluación

**Estudio:** Cortellessa, Di Pompeo y Tucci, 2024, *Exploring Sustainable Alternatives for the Deployment of Microservices Architectures in the Cloud*
**PDF leído:** adjunto `EQE7W273` (`KGNC2NVS.pdf`), PDF pp. 1–11 (referencias omitidas), versión publicada (ICSA 2024, doi:10.1109/ICSA59870.2024.00012, PDF p. 1)
**Tipo:** P, porque el aporte es un método propio (búsqueda con NSGA-II sobre acciones de refactorización con un objetivo de potencia)
**Bloque M:** aplica (potencia estimada con un modelo por nodo y por tipo de petición)

| Ítem | Respuesta | Valor | Evidencia (PDF p. N) |
|---|---|---:|---|
| G1 | Sí | 1 | RQ1 (impacto del objetivo de sostenibilidad en rendimiento y coste), RQ2 (reparto de potencia y coste por tipo de petición) y RQ3 (cambio de las soluciones al añadir la potencia), con su justificación (PDF p. 3) |
| G2 | Parcial | 0,5 | (1) Train Ticket con 40 microservicios y tres escenarios (PDF p. 3); (3) escala de 40 servicios. Falta (2): la configuración simulada está (tipos de instancia EC2 con factor de velocidad, potencia y coste, Tabla I, PDF p. 4), pero no el resolvedor LQN ni la herramienta con su versión (PDF pp. 2–4) |
| G3 | Sí | 1 | Comparación entre optimización sin y con objetivo de potencia, 31 ejecuciones por escenario, parámetros del algoritmo, pruebas de Mann–Whitney, Hodges–Lehmann y delta de Cliff (PDF pp. 4–6); modelos UML y LQN en Zenodo (PDF p. 3). Responde RQ1–RQ3 |
| G4 | Sí | 1 | Los hallazgos de RQ1–RQ3 se apoyan en las Figs. 2–5 y las Tablas II–IV (PDF pp. 5–9); los recuentos casan (13 × 4 = 52 y 68 × 4 = 272 acciones en la Tabla IV). La fusión de microservicios se presenta como perspectiva («could also identify opportunities», PDF p. 11) |
| G5 | Sí | 1 | §VIII con validez de constructo, interna, externa y de conclusión (PDF p. 10) |
| G6 | Sí | 1 | El resumen solo afirma que «The results demonstrate the potential of our approach through a comprehensive assessment of the Train Ticket case study» (PDF p. 1), que es lo que presenta el cuerpo (PDF pp. 4–9) |
| P1 | Sí | 1 | Objetivos con sus fórmulas (potencia, tiempo de respuesta, complejidad, coste), catálogo de cinco acciones con sus pre y poscondiciones, UML con MARTE a LQN, parámetros de NSGA-II (16 individuos, 200 generaciones, 0,8 y 0,2) (PDF pp. 2–4) |
| P2 | Sí | 1 | Experimento computacional que pone a prueba el método con resultados (frentes de Pareto, distribuciones, PSP) (PDF pp. 4–9) |
| P3 | Sí | 1 | Línea base explícita y justificada: la misma optimización sin el objetivo de potencia, con la potencia calculada después para comparar (PDF p. 4) |
| P4 | Parcial | 0,5 | Modelo LQN con valores de parámetros y su fuente: demandas medidas en una instancia de Train Ticket, PassMark, conjunto de datos de huella de carbono de EC2 y precios de EC2 (PDF pp. 3–4, Tabla I); no se despliegan las alternativas |
| P5 | NA | — | La comparación es entre ejecuciones de un algoritmo sobre un modelo; no hay corridas físicas a las que apliquen los controles de E3 |
| M1 | Parcial | 0,5 | Modelo de Xu y Jian con potencia máxima por instancia y su fuente (Tabla I y nota 3, PDF pp. 2, 4), tratado como estimación («we estimate the power consumption», PDF p. 2), alcance por nodo y por tipo de petición (PDF pp. 2, 7); falta el valor del factor de reposo k («we have estimated the k factor», PDF p. 4) |
| M2 | Sí | 1 | 31 ejecuciones por escenario (PDF p. 4) y distribuciones con medianas e intercuartiles por condición (Fig. 3, PDF p. 6); el algoritmo es estocástico |
| M3 | Parcial | 0,5 | Escenarios simulados nombrados (Login, Update user details, Rebook a ticket, PDF p. 3), sin la población de usuarios, la tasa ni el tiempo de reflexión del modelo LQN |
| M4 | Parcial | 0,5 | El reposo del modelo se declara (k · powermax) y se atribuye a un conjunto de datos, sin dar su valor (PDF pp. 2, 4) |
| M5 | Parcial | 0,5 | Potencia en W usada correctamente (Tablas I–III); la unidad de trabajo (régimen estacionario con una carga que no se imprime) solo se infiere del método; la potencia por tipo de petición (Tabla III, PDF p. 8) es un reparto, no una unidad funcional declarada |
| M6 | Sí | 1 | Las diferencias del resumen y las conclusiones (tiempo de respuesta afectado, coste no) se apoyan en Mann–Whitney, Hodges–Lehmann y delta de Cliff (Tabla II, PDF pp. 6–7) |
| M7 | Sí | 1 | `https://zenodo.org/doi/10.5281/zenodo.10246197` con modelos UML y LQN (PDF p. 3) |

**Rigor (G + tipo):** 0,90 (9,0 / 10)
**Metrología (M):** 0,71 (5,0 / 7)
**Global:** 0,82 (14,0 / 17) → banda alta

**Observaciones:**

- M4 (valor menor Parcial; alternativo Sí, si la fuente del factor basta como justificación): global 14,5/17 = 0,85 → alta.
- P5: tratado como NA con el mismo criterio que `Y2HZD6TC` (comparación computacional). La banda no cambia con ninguna alternativa.
- Toda la potencia es estimada con un modelo analítico sobre un modelo de rendimiento; ninguna alternativa se despliega ni se mide (PDF pp. 3–4). La puntuación alta refleja la calidad del diseño computacional, no la de una medición; se anota para la síntesis.

## Normalización del 2026-11-14

Sección añadida después de la evaluación, al normalizar la aplicación del instrumento entre lotes (`../reglasDeAplicacion.md`). La tabla de ítems de arriba y su puntuación son el resultado original y no se modifican; aquí se da el resultado normalizado. Se informan siempre los dos.

| Ítem | Original | Normalizado | Regla | Evidencia o motivo |
|---|---|---|---|---|
| M6 | Sí | NA | R4 | Las diferencias de la conclusión son de tiempo de respuesta y de coste («significantly impact system response time», «negligible effects on deployment costs», PDF p. 11); ninguna es de potencia |

**Rigor normalizado:** 0,90 (9,0 / 10)
**Metrología normalizada:** 0,67 (4,0 / 6)
**Global normalizado:** 0,81 (13,0 / 16) → banda alta (original: 0,82, banda alta)
