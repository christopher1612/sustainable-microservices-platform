# Fila de extracción · `Y2HZD6TC`

**Estado:** admitida por la dirección. Contrastados el R² de prueba 93,2 %, el MAE 3,23 W y «server power measured» vía HPE iLO / Redfish. El 3,4-fold de cross-socket no se reconcilia con las medianas 3,8 W y 11,89 W. iLO mide potencia del servidor físico, no energía en J. No es una regla. Un W o un R² del paper no es un resultado de esta tesis. El plan de un scheduler RL no se copia.

**Paper:** *Predicting the Power Impact of Scheduling Decisions in Kubernetes Using Fine-Grained Monitoring and XGBoost* (Megi Tartari, Genti Daci, Elinda Kajo Meçe, 2026). Computer Engineering Department, Polytechnic University of Tirana. *International Journal of Innovative Technology and Interdisciplinary Sciences*, Volume 9, Issue 3. Received: 07.06.2026; Revised: 09.07.2026; Accepted: 04.09.2026. CC BY 4.0.  
**PDF:** `/home/chris/Zotero/storage/8CWZCKTZ/Y2HZD6TC.pdf` (30 páginas; `pdfinfo`: A4 595,32 × 841,92 pts; Author `tultech`; Creator Microsoft® Word 2016; Producer ilovepdf.com; sin campo Title). Folio impreso 1942–1971 = PDF p. 1–30 (PDF p. *n* = folio 1941+*n*). Las citas usan la página PDF. Capa de texto leída con `pdftotext -layout`. Fig. 1: XML libvirt. Fig. 2: arquitectura. Fig. 3: scrape jobs. Fig. 4: ventanas. Fig. 5–11: distribuciones / SHAP / curvas; interiores no leídos como cifra salvo lo que el cuerpo o las tablas imprimen. No se usó la web. No se infiere lo que el paper no escribe.

Fuente de la fila: `documentacion/slr/protocoloExtraccion.md`. Cribado: `documentacion/slr/listaMaestra118.md` (Medición); `documentacion/slr/ola3-B.md` W3B27.

| Campo | Registro |
|---|---|
| Clave y DOI | `Y2HZD6TC` · 10.15157/IJITIS.2026.9.3.1942-1971 (PDF p. 1: «DOI: https://doi.org/10.15157/IJITIS.2026.9.3.1942-1971»; ISSN 2613-7305; Volume 9, Issue 3; «https://journals.tultech.eu/index.php/ijitis»). CC BY 4.0 (PDF p. 1). Financiación: no reportada. |
| Atributo verde | El paper nombra *energy consumption*, *energy-efficient* / *energy-efficient resource management*, *environmental footprint*, *sustainable* / *energy-efficient cloud data centre operations*, *Power Consumption* y *power-aware* / *energy-aware pod placement*. Keywords: «Kubernetes; Scheduler; Microservice Affinity; Interference; Power Consumption; Monitoring; Prometheus» (PDF p. 1). No define un atributo de calidad verde ni lo mapea a una taxonomía. Puede anclarse a consumo / potencia / eficiencia energética de colocación. Sin correspondencia. *Greenability*, SCI, agua: no reportado. Carbono propio: no medido (el 7 % eléctrico y el 2 % de CO₂ son cita Shaw et al. [1], PDF p. 2). Citas: «increased their energy consumption and environmental footprint, highlighting the need for more energy-efficient resource management» (PDF p. 1); «support more sustainable and energy-efficient cloud data centre operations» (PDF p. 1); «inefficient power consumption» (PDF p. 2); «minimizing environmental impact» (PDF p. 2); «energy efficiency and environmental sustainability as primary optimization goals» en related work (PDF p. 3). |
| Métrica, unidad, fuente | Señal verde publicada: variación de potencia del servidor, unidad **W**. Objetivo: `power_watts_diff` / `power_power_watts_diff` / ΔPower = media de potencia durante el ciclo de vida del pod nuevo menos la potencia baseline previa, «expressed in Watts» (PDF p. 21–22). Instrumento: HPE iLO vía IPMI/Redfish. «Server power consumption was monitored through the integrated Intelligent Platform Management Interface (iLO)» (PDF p. 8); scrape job `hpe-redfish` «to export power reading from the iLO», intervalo 15 s (PDF p. 11); Prometheus 10 s para métricas de clúster/nodo/carga (PDF p. 11); query step 10 s y media sobre el intervalo del pod (PDF p. 12). Baseline: ventana fija 60 s antes del placement; las muestras iLO «during» se alinean al lifecycle del pod (PDF p. 12). El paper llama *measurement* / *measured* / *readings* a iLO y *predict* / *prediction* al modelo: «server-level power measurements obtained through HPE iLO» (PDF p. 27); «mean server power measured» (PDF p. 22); «predict cluster power consumption» (PDF p. 1). No llama *estimation* ni *estimate* a iLO. RAPL, Scaphandre, Kepler, PowerAPI, medidor de enchufe, julios, kWh, SCI, CO₂ propio: no reportados como instrumento o valor. Otras señales, no verdes: cAdvisor (contenedor), Node Exporter, Intel PCM (L2/L3, DRAM, UPI, C0, frecuencia), Linux PSI, métricas de aplicación (PDF p. 8, 13). |
| Clase | Medición. Experimento controlado + dataset de 4 978 placements + regresión XGBoost (y baselines Ridge / árbol / Random Forest) para predecir ΔPower. El marco de monitoreo es infraestructura del experimento, no una plataforma nueva. El related work no es una SLR. No entrega un catálogo de reglas de refactorización. El cribado ya la clasificó como medición; no se reabre. |
| Condición de activación | Explícita en el montaje, ausente como táctica verde de producción. 81 escenarios de colocación (Tabla 3); topologías 0 = same node, 1 = same socket different node, 2 = across sockets (PDF p. 9, 22); cooldown 10 s entre escenarios (PDF p. 9); 10 repeticiones aleatorizadas más 4 extra para ampliar C0-state residency de {0,03–0,44} a {0,03–0,726} (PDF p. 10–11). No hay smell, métrica estática ni regla «si potencia > X, refactorizar». «thermal headroom threshold» aparece como explicación SHAP de `power_watts_baseline`, sin cifra (PDF p. 21). El scheduler RL «energy-aware» es trabajo futuro (PDF p. 1, 28). |
| Táctica y trade-off | Táctica de refactorización de microservicios: no reportada. Cambio que el paper propone: predecir ΔPower de un placement con XGBoost usando métricas pre-scheduling y *episode-context features* (interferencia, afinidad, topología) (PDF p. 1, 14, 27). Hallazgo que formula, no una regla de código: «NUMA-aware scheduling is a crucial way for server power reduction in a Kubernetes cluster» (PDF p. 18). Integrar el modelo en un scheduler RL: futuro (PDF p. 28). Costo / trade-off que el paper reconoce: topología 2 mediana 11,89 W y media 16,69 W frente a topología 0 mediana 3,8 W y rango {−24; +30 W} (PDF p. 17–18); «Cross-socket placement was associated with a 3.4-fold higher mean power impact than same-node placement» (PDF p. 28); interferencia de disco r = +0,460 y de cache r = +0,392 frente a capacidad de memoria r = −0,182 (PDF p. 18–20); ~28–31 % de placements con ΔPower negativo hasta −32,5 W por stalls DRAM/page-fault (PDF p. 16); quitar 19 features de episodio baja R² de 94 % a 72 % y sube MAE de 3,5 W a 7,2 W (PDF p. 26). Un W o un R² del paper no es un resultado de esta tesis. |
| Evidencia | Un servidor HPE ProLiant DL380 Gen10, dual-socket, 8 núcleos/socket con HT, 192 GB RAM; KVM; Kubernetes v1.31.3, 1 master + 5 workers Ubuntu 24.04.1 LTS (Tabla 1, PDF p. 6–7). Cargas: ffmpeg ultrafast/medium; CloudSuite data-caching (dc-server, dc-warmup, dc-throughput) e in-memory analytics (spark-worker, inmemory-job) (PDF p. 8). 81 escenarios × 10 (+4) repeticiones; 70 filas eliminadas; 4 978 muestras; 202 features crudas → 73 (17 metadatos + 55 predictores) (PDF p. 12, 21–22). XGBoost test R² 93,2 %, MAE 3,23 W, RMSE 4,26 W (PDF p. 1, 24). Páginas PDF 1–30 verificadas. Folio 1942–1971. Interiores de Fig. 5–11: no verificables como cifra más allá del cuerpo. |
| Limitación declarada | El paper las escribe en la conclusión, no en una sección *Threats to Validity* (PDF p. 28). Infraestructura: «a single physical server hosting a Kubernetes cluster with one control-plane node and five worker nodes»; «may not generalize directly to larger or geographically distributed data-center environments». Workloads: «the diversity of workloads and application configurations remains limited relative to production environments». Futuro: más aplicaciones, patrones de llegada, tamaños de clúster y hardware; integrar XGBoost en un scheduler RL (PDF p. 28). Filtrado: 70 filas por iLO/Prometheus ausente o ≥80 % de features faltantes (PDF p. 12). Datos: «Data is contained within the article» (PDF p. 29). |
| Sirve a | Límite de medición (iLO/Redfish a potencia del servidor físico en W; scrape 10 s / 15 s; baseline 60 s; el paper dice *measured* y *predict*, no *estimate* para iLO; un servidor pese a «cluster power»; sin RAPL, sin enchufe, sin J/kWh, sin carbono). Capa operacional (scheduler Kubernetes, topología NUMA, afinidad, interferencia, PSI/PCM). Taxonomía: nombra *energy-efficient* / *power consumption* sin anclarlos. No alimenta regla de refactorización. |

## Evidencia (citas breves, páginas del PDF)

1. Objeto. «This study investigates the impact of Kubernetes scheduling decisions on cluster power consumption.» «an XGBoost model was developed to predict cluster power consumption associated with pod placement based on pre-scheduling system-state metrics.» «The model achieved an (R2) score of 93.2%». Futuro: «a customized Kubernetes scheduler based on reinforcement learning» (PDF p. 1).

2. Identificadores. DOI `10.15157/IJITIS.2026.9.3.1942-1971`; ISSN 2613-7305; Volume 9, Issue 3; Received 07.06.2026 / Revised 09.07.2026 / Accepted 04.09.2026; CC BY 4.0; autores Tartari, Daci, Kajo Meçe; `megi.tartari@fti.edu.al` (PDF p. 1). Folio 1942–1971.

3. Motivación energética y CO₂ citado. «Cloud data centres consume substantial amounts of energy, resulting in a considerable environmental footprint due to their associated CO₂ emissions.» Shaw et al.: «approximately 7% of global electricity in 2022» y «2% of global CO₂ emissions» (PDF p. 2). Eso no es medición propia.

4. Aportes. Marco de monitoreo fino; 81 escenarios de interferencia / afinidad / topología; dataset «4978 samples»; análisis a nivel de escenario; EDA y SHAP sobre ΔPower; XGBoost vs baselines con R² «93%» en la lista de aportes (PDF p. 2–3). Abstract y test: 93,2 % (PDF p. 1, 24).

5. Hipótesis. H1: episode-context mejora la predicción. H2: interference-weight vs `power_power_watts_diff` con FDR. H3: XGBoost mejor que Ridge, Decision Tree y Random Forest (PDF p. 6).

6. Testbed. «HPE ProLiant DL380 Gen10 server with a dual-socket NUMA architecture, each socket providing eight physical cores with Hyper-Threading enabled […] and 192 GB of RAM.» KVM; Kubernetes «v1.31.3»; «one master node and five heterogeneous worker nodes, running Ubuntu 24.04.1 LTS» (PDF p. 6). Tabla 1: Master 4 vCPU / 16 GB / socket 0; W1 4/32/0; W2 8/32/0; W3 4/8/1; W4 4/16/1; W5 8/64/1 (PDF p. 7). Pinning libvirt `cputune/vcpupin`, `vcpu placement='static'`, `numatune <memory mode='strict'>` (PDF p. 7).

7. Aplicaciones. «ffmpeg with ultrafast preset and ffmpeg with medium preset»; «data-caching and in-memory analytics workloads from the CloudSuite benchmark suite.» Data-caching: «data caching server, the warmup job and the throughput job». In-memory: «spark worker and in memory job» (PDF p. 8).

8. Monitoreo. Prometheus + Grafana; cAdvisor; Node Exporter DaemonSet; Intel PCM; «Server power consumption was monitored through the integrated Intelligent Platform Management Interface (iLO)»; Metrics Server y exporters de aplicación (PDF p. 8). Prometheus scrape 10 s; jobs iLO (`hpe-redfish`) y PCM a 15 s (PDF p. 11).

9. Fases. 1ª: profiling aislado Burstable, CPU/memoria/disco/red. 2ª: presión L2/L3 y memory bandwidth. 3ª: 81 escenarios; «a 10 s cooldown interval»; sin CPU limits «to avoid enabling CFS throttle» (PDF p. 8–9). Tabla 2, ejemplos: ffmpeg-fast 4604,75 millicores / 0,628 GB / dram_diff 5821720355; ffmpeg-med 6737,046 / 0,6812; dc-server 1251,5941 / 4,19255 (PDF p. 9). Unidades de `dram_diff` y de miss rate: no impresas.

10. Dataset. 81 escenarios «repeated ten times»; orden aleatorio por Prometheus, Grafana, Flannel, kube-proxy y Ceph de fondo y «thermal carry-over»; 4 repeticiones extra para C0 {0.03–0.726} (PDF p. 10–11). 70 filas fuera (iLO/Prometheus o ≥80 % missing) → «4,978 samples and 202 features» (PDF p. 12). Pre-scheduling: 73 features, solo baseline (PDF p. 13). Modelo: 17 metadatos + 55 en X + target (PDF p. 21–22).

11. Episode context. Vector de intensidad 0/1/2 en CPU, cache, memory-bandwidth, memory-capacity, disk, network; 0 se sustituye por 0,2; pesos de interferencia ecs. (1)–(7) (PDF p. 14–15). Contadores de colocación y de afinidad (PDF p. 15).

12. ΔPower observado. Masa central 0–20 W; meseta 40–60 W; «Approximately 28–31% of placement events produce a negative ΔPower, extending to −32.5 W»; colas «below −20 W and above 50 W» (PDF p. 16). Topología 0: rango {−24; +30 W}, mediana 3,8 W. Topología 1: mediana 5,26 W. Topología 2: mediana 11,89 W, media 16,69 W, cola «beyond 65 W» (PDF p. 17–18).

13. Interferencia vs ΔPower (prosa y Tabla 5, PDF p. 18–20). Disco r = +0,460 (tabla 0,46), CI {0,438, 0,481}, media de ~6 W a 45–58 W. Cache r = +0,392 (tabla 0,39). Memory bandwidth r = +0,169 (tabla 0,17), media ~+12 W. Red r = +0,120 (tabla 0,12). CPU r = +0,089 (tabla 0,09). Memory capacity r = −0,182 (tabla −0,18). Todos p < 0,001 tras FDR.

14. SHAP. «power_watts_baseline is the most impactful feature (mean |SHAP| ≈ 5.2 W), followed by episode_size at around 4.6 W» (PDF p. 20). Sigue disk interference, `p1_network_rx_bytes_per_sec`, `scenario_topology`; también `avg_cfreq_baseline`, `dram_baseline`, `upi_traffic_baseline` (PDF p. 21). «thermal headroom threshold»: sin cifra (PDF p. 21).

15. Modelo. Split 80:20 con `GroupShuffleSplit` / `GroupKFold` por `episode_id` (PDF p. 22–23). XGBoost: max_depth 5, colsample 0,6, min_child_weight 3, reg_alpha 1, reg_lambda 1, subsample 0,9; n_estimators techo 1000, early_stopping 50, lr 0,05, seed 42 (PDF p. 23). CV: R² 0,9415 ± 0,0044, MAE 3,4975 W ± 0,1576, RMSE 4,6574 W ± 0,2739; mediana 639 árboles (PDF p. 23–24, Tabla 6). Test: R² 93,2 %, MAE 3,23 W, RMSE 4,26 W (PDF p. 24). ΔR² train–test XGBoost 0,063; Ridge 0,061; RF 0,089; árbol 0,128 (PDF p. 24–25). Tabla 7: reducción MAE vs Ridge 1,92 W, vs árbol 1,51 W, vs RF 0,60 W; p < 0,001 (PDF p. 25–26).

16. Ablación H1. Full 55 features R² «94%»; sin 19 episode-context (36 features) R² «72%», «decrease of 22 %»; MAE 3,5 W → 7,2 W; RMSE 4,7 W → 10,1 W (PDF p. 26). Conclusión: «approximately 22-percentage-point reduction in (R2) relative to the 93.2%» (PDF p. 27).

17. Test de baselines (solo conclusión). Ridge 80,4 %, Decision Tree 81,2 %, Random Forest 88,5 % de R² en hold-out (PDF p. 28). CV en Tabla 6: Ridge 0,8645; árbol 0,8747; RF 0,9177 (PDF p. 24).

18. 3,4-fold. «Cross-socket placement was associated with a 3.4-fold higher mean power impact than same-node placement, coinciding with increased inter-socket UPI traffic» (PDF p. 28). El cuerpo da mediana 3,8 W (topo 0) y media 16,69 W (topo 2); no imprime la media de topo 0 ni la cuenta 3,4.

19. Datos. «Data is contained within the article.» Conflicto de interés: no. «Both authors have read and agreed» con tres autores en la cabecera (PDF p. 29). Repositorio: no reportado.

## Limitación declarada (el paper)

- No hay sección *Threats to Validity*.
- Conclusión (PDF p. 28): un solo servidor físico, 1 control-plane + 5 workers; no generaliza a centros grandes o geográficamente distribuidos; diversidad de workloads «limited relative to production environments»; pide más aplicaciones, arrival patterns, tamaños de clúster y hardware.
- Construcción del dataset (PDF p. 12): 70 filas fuera por lecturas iLO/Prometheus faltantes o ≥80 % de features ausentes; «temporary Prometheus service, HPE iLO interface unavailability».
- Cooldown 10 s y aleatorización para residuales y «thermal carry-over» (PDF p. 9–11); no las etiqueta como amenaza.
- «Data is contained within the article» (PDF p. 29): el dataset de 4 978 filas no se imprime como tabla.
- Trabajo futuro: scheduler RL que use la predicción de potencia (PDF p. 1, 28).

## Campos o subcampos no reportados

- Correspondencia del atributo con *greenability* u otra taxonomía verde.
- Financiación.
- Carbono, SCI, intensidad de carbono o agua como métrica propia (el 7 % / 2 % CO₂ es cita [1], PDF p. 2).
- Energía en J o kWh; energía por petición, por pod o por episodio (publica W y ΔPower).
- RAPL, Scaphandre, Kepler, PowerAPI o medidor físico de enchufe como instrumento.
- Potencia por VM/nodo worker (iLO es del servidor físico; el paper habla de «cluster power consumption»).
- Unidad de `dram_diff` y de L3 miss rate en Tabla 2.
- Cifra del «thermal headroom threshold».
- Media de ΔPower en topología 0, necesaria para verificar el «3.4-fold» (PDF p. 28).
- Conciliación de R² 93 % (aportes, PDF p. 3), 93,2 % (abstract/test, PDF p. 1 y 24), 94,15 % (CV, PDF p. 23) y 94 % (ablación, PDF p. 26) con la ablación «relative to the 93.2%» (PDF p. 27).
- Conciliación de `power_watts_diff` (PDF p. 21) con `power_power_watts_diff` (PDF p. 6, 22).
- Conciliación de «6 episode’s composition […] features» con los cinco nombres listados (PDF p. 26).
- Sección de amenazas a la validez.
- Repositorio o dataset descargable (declara que los datos están en el artículo).
- Umbral, smell o métrica de código que dispare una refactorización o un scheduler en producción.
- Táctica de diseño de microservicios con nombre de catálogo (BFF, split/merge, etc.) como tratamiento; los tratamientos son colocaciones NUMA/interferencia.
- Trade-off medido con mantenibilidad o carbono propio.
- Alturas internas de Fig. 5–11 no impresas en el cuerpo.
- Cómo se reconcilia «Both authors» (PDF p. 29) con tres autores.

Un watt o un R² de este paper no es un resultado de la tesis. iLO mide potencia del servidor; XGBoost predice ΔPower; el scheduler RL no está construido. Nada de eso se convierte en regla de refactorización.
