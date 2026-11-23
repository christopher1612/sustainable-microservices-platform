# Calidad · `Y2HZD6TC` · primera evaluación

**Estudio:** Tartari, Daci y Kajo Meçe, 2026, *Predicting the Power Impact of Scheduling Decisions in Kubernetes Using Fine-Grained Monitoring and XGBoost*
**PDF leído:** adjunto `8CWZCKTZ` (`Y2HZD6TC.pdf`), PDF pp. 1–29 (referencias omitidas), versión publicada (IJITIS 9(3), doi:10.15157/IJITIS.2026.9.3.1942-1971, PDF p. 1)
**Tipo:** P, porque el aporte principal es un modelo predictivo propio (XGBoost con variables de contexto de episodio) validado contra la potencia medida
**Bloque M:** aplica (potencia del servidor medida con HPE iLO)

| Ítem | Respuesta | Valor | Evidencia (PDF p. N) |
|---|---|---:|---|
| G1 | Sí | 1 | Hipótesis comprobables con su prueba: H1 (las variables de episodio mejoran la predicción, por ablación), H2 (correlación de los pesos de interferencia con FDR), H3 (XGBoost frente a modelos base con t pareada y dz de Cohen) (PDF p. 6) |
| G2 | Sí | 1 | (1) ffmpeg y CloudSuite (data-caching, in-memory analytics) (PDF p. 8); (2) HPE ProLiant DL380 Gen10, KVM, Kubernetes v1.31.3, Ubuntu 24.04.1 LTS (PDF p. 6); (3) un maestro y cinco nodos de trabajo, 81 escenarios con episodios de 2 a 18 pods (PDF pp. 7, 10) |
| G3 | Sí | 1 | Catálogo de escenarios, 10 repeticiones más 4, orden aleatorio, ventanas de métricas, partición por episodio, rejilla de hiperparámetros y pruebas de H1–H3 descritas (PDF pp. 9–13, 22–26) |
| G4 | Parcial | 0,5 | R², MAE y la ablación se apoyan en las Tablas 6–7 y el texto (PDF pp. 23–26), pero «This finding provides strong experimental evidence that NUMA-aware scheduling is a crucial way for server power reduction» (PDF p. 18) sale de distribuciones descriptivas por topología en las que la topología no se aísla de la mezcla de cargas, y el «3.4-fold higher mean power impact» de la conclusión (PDF p. 28) no se obtiene de cifras impresas (la media de la topología 0 no se da; las medianas, 11,89 / 3,8, dan 3,1) |
| G5 | Parcial | 0,5 | Limitaciones de un solo tipo (validez externa): un único servidor físico y diversidad de cargas limitada (PDF p. 28) |
| G6 | Sí | 1 | «The model achieved an (R2) score of 93.2%» (PDF p. 1) = R² de prueba 93,2 % (PDF p. 24) |
| P1 | Sí | 1 | Variables, objetivo (ΔPower), definición formal de las variables de episodio (Ecs. 1–7), particiones, rejilla e hiperparámetros elegidos (PDF pp. 14–15, 21–23) |
| P2 | Sí | 1 | El modelo, herramienta de evaluación, se contrasta con la potencia medida por iLO en un conjunto de prueba con episodios no vistos (R² 93,2 %, MAE 3,23 W) (PDF pp. 22–24) |
| P3 | Sí | 1 | Comparación con Ridge, árbol de decisión y bosque aleatorio, justificados por su complejidad (PDF pp. 21–22, Tablas 6–7) |
| P4 | Sí | 1 | Servidor físico con clúster Kubernetes en VM y aplicaciones reales (PDF pp. 6–8) |
| P5 | NA | — | La validación compara modelos sobre el mismo conjunto de datos con validación cruzada; no es un experimento comparativo con corridas por condición |
| M1 | Sí | 1 | «Server power consumption was monitored through the integrated Intelligent Platform Management Interface (iLO)» (PDF p. 8), exportado con Redfish (PDF p. 11); alcance: servidor; tratamiento: «server-level power measurements obtained through HPE iLO» (PDF p. 27) |
| M2 | Parcial | 0,5 | 10 repeticiones (más 4) de los 81 escenarios (PDF pp. 10–11); la dispersión se da como distribuciones de ΔPower por tipo de aplicación y por topología (Figs. 6–7, PDF pp. 17–18), que agrupan escenarios distintos, no por escenario repetido |
| M3 | Parcial | 0,5 | La carga son los escenarios de pods de la Tabla 3 (PDF p. 10) y las aplicaciones de la p. 8, sin la duración de cada pod en el texto ni la entrada de cada aplicación |
| M4 | Sí | 1 | La potencia previa a cada colocación se mide en una ventana fija de 60 s y se descuenta: el objetivo es la diferencia entre la potencia media durante la vida del pod y esa línea base (PDF pp. 12, 22) |
| M5 | Sí | 1 | Potencia en W usada correctamente y unidad de trabajo escrita: ΔPower por evento de colocación de pod (PDF pp. 3, 22) |
| M6 | Parcial | 0,5 | XGBoost frente a los modelos base con t pareada y dz de Cohen (Tabla 7, PDF pp. 25–26); la ablación de H1 (94 % frente a 72 %, PDF p. 26) y el «3.4-fold» por topología (PDF p. 28) se apoyan solo en medias |
| M7 | No | 0 | «Data is contained within the article» (PDF p. 29); no hay enlace a datos ni código |

**Rigor (G + tipo):** 0,90 (9,0 / 10)
**Metrología (M):** 0,64 (4,5 / 7)
**Global:** 0,79 (13,5 / 17) → banda alta

**Observaciones:**

- P5: se trata como NA. Si se considera que la recogida de datos (81 escenarios, orden aleatorio y 10 s de enfriamiento, PDF pp. 9–10) forma parte de la validación, P5 = Sí y global 14,5/18 = 0,81 → alta.
- M2 (valor menor Parcial; alternativo Sí, si la topología se toma como condición comparada): global 14,0/17 = 0,82 → alta.
- M4: la línea base descontada no es el reposo de la máquina, sino el estado del clúster antes de cada colocación; se acepta como «descontado» porque aísla el efecto del pod. Con Parcial, global 13,0/17 = 0,76 → alta. La banda no cambia con ninguna alternativa.
- Las aplicaciones ffmpeg son contenedores de un solo servicio; los microservicios están en CloudSuite (PDF p. 8). Se anota en la elegibilidad.
