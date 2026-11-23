# Calidad · `LUA9TF6L` · primera evaluación

**Estudio:** Dinga, Malavolta, Giamattei, Guerriero y Pietrantuono, 2023. *An Empirical Evaluation of the Energy and Performance Overhead of Monitoring Tools on Docker-Based Systems.* ICSOC 2023, LNCS 14419.
**PDF leído:** adjunto `6EG7N36A` (`LUA9TF6L.pdf`), PDF pp. 1–16, versión publicada (aviso de Springer y DOI 10.1007/978-3-031-48421-6_13 impresos en PDF p. 1)
**Tipo:** E, porque compara cuatro herramientas de monitorización y una línea base sin herramienta sobre el mismo sistema, con diseño factorial, diez repeticiones y orden aleatorio (PDF pp. 6–7), sin proponer un artefacto propio.
**Bloque M:** aplica: informa energía propia medida en J (Figs. 1–2, Tablas 3–5; PDF pp. 8–11).

| Ítem | Respuesta | Valor | Evidencia (PDF p. N) |
|---|---|---:|---|
| G1 | Sí | 1 | Objetivo GQM, RQ1 y RQ2 e hipótesis nulas explícitas (PDF pp. 1–2, 5–6). |
| G2 | Sí | 1 | Sistema: TrainTicket, 41 microservicios (PDF p. 5). Entorno: «Intel(R) Xeon(R) CPU E3-1231 v3… 32 GB RAM, running Ubuntu Server 18.04», Docker Compose V2 (PDF pp. 6–7). Escala: 10, 20 y 40 usuarios virtuales y ejecuciones de al menos 10 min (Tabla 2, PDF pp. 7–8). |
| G3 | Sí | 1 | Factorial 5 × 3 × 3 con 39 combinaciones, diez repeticiones en orden aleatorio, bloques por frecuencia y carga y pruebas no paramétricas (PDF pp. 6–10), con paquete de replicación (PDF p. 2): responde RQ1 y RQ2 y se puede repetir. |
| G4 | Sí | 1 | Los cuatro resultados remiten a datos y pruebas propias: Tablas 3–5 y Figs. 1–2 para la energía (PDF pp. 8–11), Fig. 3 y Tabla 6 para el rendimiento (PDF pp. 11–13), Tabla 7 para la correlación (PDF p. 14). |
| G5 | Sí | 1 | §6 «Threats to Validity» con validez interna, externa y de constructo (PDF pp. 14–15). |
| G6 | Sí | 1 | El resumen no da cifras; las condiciones, las diferencias entre herramientas y la relación entre energía y rendimiento que anuncia (PDF p. 1) están en los resultados 1–4 (PDF pp. 11–14). |
| E1 | Sí | 1 | Independientes con niveles: herramienta (línea base, ELK, Netdata, Prometheus, Zipkin), frecuencia (1/5/10 s o 100/50/25 %) y carga (10/20/40 usuarios); dependientes: energía en J y cinco métricas de rendimiento (PDF p. 6; Tabla 2, PDF p. 7). |
| E2 | Sí | 1 | «the baseline, where we run the TTS deployed without any monitoring tool» (PDF p. 6); cada herramienta se compara con ella (Tabla 4, PDF p. 10). |
| E3 | Sí | 1 | Orden aleatorio («repeated 10 times and in randomized execution order», PDF p. 7), enfriamiento («3 min idle time between consecutive runs», PDF p. 7), máquina dedicada («fully dedicated to this experiment», PDF p. 7) y orquestación en máquinas aparte (PDF p. 7). |
| E4 | Parcial | 0,5 | TrainTicket nombrado y justificado («representative for industrial multi-container Docker applications», PDF p. 5), sin versión: solo el enlace a GitHub (nota 4, PDF p. 5). Las herramientas se identifican por fechas de publicación, no por la versión usada (Tabla 1, PDF p. 4). |
| M1 | Sí | 1 | Instrumento físico nombrado, «Watts Up Pro power meter», alcance de máquina y tratado como medición física (PDF pp. 3, 7). |
| M2 | Sí | 1 | Diez repeticiones por combinación (PDF p. 7) y cajas por herramienta en cada bloque de frecuencia y carga (Fig. 2, PDF p. 9). |
| M3 | Sí | 1 | Guion de K6 con 34 scripts, 10/20/40 usuarios virtuales y ejecuciones de al menos 10 min, unas 34,5 iteraciones por usuario (PDF p. 8). |
| M4 | Parcial | 0,5 | Una medida de aislamiento: servidor dedicado, con la orquestación y la medición en «two further separate machines to avoid bias» (PDF p. 7), que forma parte de la misma medida. No se detienen procesos ajenos ni se mide el reposo; la línea base sin herramienta (PDF p. 6) es una condición de comparación, no un reposo (PDF pp. 6–8). |
| M5 | Sí | 1 | W muestreados cada segundo e integrados a J (PDF p. 7); unidad funcional declarada: «total energy consumed (Joules) by TTS during a load test» (PDF p. 6). |
| M6 | Sí | 1 | Kruskal-Wallis con η² por bloque (Tabla 3, PDF p. 10), Wilcoxon con corrección B-H y Cliff's δ frente a la línea base (Tabla 4, PDF p. 10) y Dunn entre herramientas (Tabla 5, PDF p. 11). |
| M7 | Sí | 1 | https://github.com/S2-group/icsoc-2023-energy-perf-monitoring-docker-rep-pkg (PDF p. 2). |

**Rigor (G + tipo):** 0,95 (9,5 / 10)
**Metrología (M):** 0,93 (6,5 / 7)
**Global:** 0,94 (16,0 / 17) → banda alta

**Observaciones:**

Valores menores elegidos por duda (regla 3):

- M4: si apartar la orquestación y la medición a otras máquinas se contara como segunda medida de aislamiento, M4 sería Sí: global 16,5/17 = 0,97, banda alta. Se cuenta como parte de «máquina dedicada», igual que en las demás fichas del lote.

Lecturas anotadas (no son dudas de valor):

- M1: la variable dependiente se define como energía «consumed… by TTS» (PDF p. 6), pero el medidor está en la máquina (PDF pp. 3, 7); se lee como descripción de la actividad medida, no como un segundo alcance, porque el estudio dice dos veces que mide «at machine level».
- La afirmación de que la carga alta «exacerbates the difference between the tools» (resultado 1, PDF p. 11) se apoya en la comparación por bloques sin prueba de interacción; no está en el resumen ni en la conclusión, por eso no resta en M6.
