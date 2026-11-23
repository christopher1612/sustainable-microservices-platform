# Calidad · `G8UK2MG7` · primera evaluación

**Estudio:** Perdigão Batista, Conan y Chabridon, 2026. *Spanergy: Energy-aware Distributed Tracing for Microservices.* IEEE CCGrid 2026.
**PDF leído:** adjunto `V8BAIXKW` (`G8UK2MG7.pdf`), PDF pp. 1–11, versión preprint (manuscrito aceptado en arXiv 2607.24902v1: «Accepted version; version of record in Proc. IEEE CCGrid 2026, pp. 276–286, DOI: 10.1109/CCGrid68966.2026.00036», PDF p. 1)
**Tipo:** P, porque el aporte principal es un artefacto propio, Spanergy, que atribuye energía a los spans de las trazas (PDF p. 1: «This paper presents Spanergy…»); el experimento S0/S1/S2 es su validación.
**Bloque M:** aplica: informa energía propia en J por corrida y por petición (PDF pp. 7–9).

| Ítem | Respuesta | Valor | Evidencia (PDF p. N) |
|---|---|---:|---|
| G1 | Sí | 1 | RQ1–RQ3 explícitas (PDF pp. 2–3) y propiedades comprobables de la validación: «quantify overhead and to validate conservation and coverage properties» (PDF p. 1), hipótesis H0,01 y H0,A (PDF p. 7). |
| G2 | Parcial | 0,5 | Sistema: OpenTelemetry Demo, etiqueta 2.1.3 (PDF p. 3, nota 2). Escala: unos quince servicios (Fig. 2, PDF p. 3) y 6.410 peticiones por corrida (PDF p. 6). Entorno: nodos Taurus de Grid'5000, «Dell PowerEdge R720… Intel Xeon E5-2630… 32 GiB», Docker Compose (PDF pp. 5–6), sin versión del sistema operativo, de Docker ni de Scaphandre. Elemento (2) incompleto. |
| G3 | Parcial | 0,5 | El protocolo de 60 corridas con hipótesis y análisis declarados (PDF pp. 5–7) responde a RQ1, RQ2 y al sobrecoste. RQ3 pregunta si el catálogo sirve para decidir «with respect to generalising energy profiles estimated from a reference user journey to other journeys» (PDF p. 3), y el diseño usa un solo recorrido sin transferirlo a otros ni consultar a ninguna parte interesada (PDF pp. 6, 8). Adecuado para parte de las preguntas. |
| G4 | Parcial | 0,5 | Los sobrecostes, el catálogo y el reparto LCP/ECP se apoyan en datos con IC (PDF pp. 7–8). La utilidad para decidir («Operators can prioritise optimisation… Architects can compare interaction alternatives», PDF p. 8; «supporting concrete energy bottleneck detection, optimisation, and debugging decisions», PDF p. 10) se apoya en argumentación; el ejemplo de la «dark energy» viene de «earlier experiments» fuera de la campaña (PDF p. 9). La comprobación de conservación anunciada (r_us, PDF p. 6) no se informa con cifras en los resultados (PDF pp. 7–9). |
| G5 | Sí | 1 | §V-G «Threats to validity» con validez interna, de constructo, externa y de conclusión estadística rotuladas (PDF pp. 9–10). |
| G6 | Sí | 1 | 59,1 % = «relative overhead of 0.591» (PDF p. 7); 15,2 % = «0.152 of the S0 baseline» (PDF p. 8); coste incremental menor que el del trazado: S = −77,0 J con cota superior −73,5 J (PDF p. 8); energía fuera del camino crítico: ≈14 % (PDF p. 8). |
| P1 | Sí | 1 | Arquitectura (Fig. 3, PDF p. 4), entradas (trazas y series de potencia por microservicio), salidas (trazas enriquecidas, catálogo), supuestos (misma época, potencia constante por tramo, reparto a partes iguales) y algoritmo en cinco pasos (PDF pp. 4–5). |
| P2 | Parcial | 0,5 | Herramienta de evaluación ejecutada en 30 corridas (PDF pp. 7–8). El contraste con referencias independientes es una correlación temporal con el host y un medidor de pared en una corrida representativa (r entre 0,32 y 0,68, Figs. 6–7, PDF p. 7); la energía atribuida a cada petición no se contrasta con un valor de referencia. |
| P3 | Sí | 1 | Línea base explícita y justificada: S0 sin trazado y S1 con trazado; el sobrecoste del trazado es el umbral de aceptabilidad (PDF pp. 5–7). |
| P4 | Sí | 1 | OpenTelemetry Demo desplegado en nodos físicos de Grid'5000 (PDF pp. 3, 5–6). |
| P5 | Sí | 1 | La validación es comparativa (S0, S1, S2). Controles: «each run includes warmup and cool-down intervals»; «Each run reserves one node and starts from a clean operating system image» (PDF pp. 5–6). |
| M1 | Sí | 1 | Scaphandre, «which estimates per-process CPU power from Linux powercap/RAPL energy counters and /proc CPU-time accounting», agregado por servicio (PDF p. 6); alcance: potencia de CPU a escala de servicio (PDF pp. 4, 6). |
| M2 | Sí | 1 | 30 corridas por escenario (PDF p. 6) con IC del 95 % por escenario y por endpoint (PDF pp. 7–8). |
| M3 | Parcial | 0,5 | Locust con «a fixed total of 6,410 requests» y secuencia determinista (PDF p. 6), carga cerrada sin tasa ni concurrencia impresas: «The exact request mix and sequencing are specified by the load generator artefact released with the reproduction package» (PDF p. 6). |
| M4 | Parcial | 0,5 | No resta el reposo («without subtracting a per-service idle baseline», PDF pp. 9–10). Aislamiento: nodo reservado por corrida (PDF p. 5); la imagen limpia del sistema (PDF p. 6) no equivale a detener procesos ajenos durante la medición. |
| M5 | Sí | 1 | J y W bien usados (Eq. 1, PDF p. 6); unidades funcionales escritas: «0.390 J per request» (PDF p. 8) y energía total por corrida con carga fija (PDF pp. 6–7). |
| M6 | Parcial | 0,5 | S0 frente a S1: Welch, IC, Hedges g y Cliff's δ (PDF p. 7). La aceptabilidad de Spanergy solo tiene IC unilateral (PDF p. 8), y las diferencias entre endpoints y la fracción fuera del camino crítico, solo IC (PDF p. 8). |
| M7 | Sí | 1 | https://zenodo.org/records/18677258 (PDF p. 5). |

**Rigor (G + tipo):** 0,82 (9,0 / 11)
**Metrología (M):** 0,79 (5,5 / 7)
**Global:** 0,81 (14,5 / 18) → banda alta

**Observaciones:**

Valores menores elegidos por duda (regla 3):

- G2: entorno con hardware y Docker Compose, sin versiones de software. Valor alternativo Sí: global 15,0/18 = 0,83, banda alta.
- P2: la correlación con el medidor de pared y el host podría contarse como contraste con una referencia independiente. Valor alternativo Sí: global 15,0/18 = 0,83, banda alta.
- M4: si la imagen limpia se contara como segunda medida de aislamiento, M4 sería Sí: global 15,0/18 = 0,83, banda alta.

Lecturas anotadas (no son dudas de valor):

- P5: las 30 corridas S0 se hicieron todas antes que las 30 combinadas (PDF p. 6), así que el escenario queda confundido con el tiempo; los autores lo reconocen («unobserved drift across time», PDF p. 10). P5 es Sí porque cumple dos controles de la lista; el orden no alternado no resta en la regla.
- Ninguna alternativa cambia la banda.
