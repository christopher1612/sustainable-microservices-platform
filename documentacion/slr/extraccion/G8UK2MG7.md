# Fila de extracción · `G8UK2MG7`

**Estado:** admitida por la dirección. Contrastados el 59,1 % de tracing, el 15,2 % de post-proceso y 0,390 J en checkout. Scaphandre estima la potencia del proceso; la atribución al span también es estimación. No es una regla. Esos porcentajes no son un resultado de la tesis.

**Paper:** Batista, Conan y Chabridon, 2026. *Spanergy: Energy-aware Distributed Tracing for Microservices.*  
**PDF local:** `/home/chris/Zotero/storage/V8BAIXKW/G8UK2MG7.pdf` (11 páginas; `pdfinfo`: letter, `arXiv GenPDF`; cabecera `arXiv:2607.24902v1 [cs.DC] 27 Jul 2026`). El pie IEEE dice «Accepted version; version of record in Proc. IEEE CCGrid 2026, pp. 276–286» (PDF p. 1). Las citas usan la página PDF (1–11). Las páginas del proceedings 276–286 no se pueden verificar en esta copia. Capa de texto leída con `pdftotext -layout`. Fig. 1–12: diagramas o capturas; no se leyeron cifras internas de imagen salvo las que el cuerpo imprime. No se usó la web. No se infiere lo que el paper no escribe.

Fuente de la fila: `documentacion/slr/protocoloExtraccion.md`.

| Campo | Registro |
|---|---|
| Clave y DOI | `G8UK2MG7` · 10.1109/CCGrid68966.2026.00036 (PDF p. 1: «DOI: 10.1109/CCGrid68966.2026.00036»). También «© 2026 IEEE» y «Accepted version» (PDF p. 1). Identificador arXiv en cabecera: `2607.24902v1`. |
| Atributo verde | El paper nombra *energy consumption*, *energy cost*, *Energy Efficiency*, *Sustainable Computing* y *energy-aware* tracing. Ancla a eficiencia energética / consumo energético como señal de observabilidad, no a una taxonomía de calidad verde. Carbono y GEI aparecen como contexto citado ([1]–[3]), no como métrica propia. *Greenability*, SCI, agua: no reportado. Citas: «observe their energy consumption» (PDF p. 1); «energy cost of individual end-user requests» (PDF p. 1); Index Terms: «Energy Efficiency, Sustainable Computing» (PDF p. 1); «energy from being treated as a first-class observability concern» (PDF p. 1). |
| Métrica, unidad, fuente | Señal verde: potencia CPU por microservicio en **W** y energía en **J**. Herramienta: Scaphandre sobre Linux powercap/RAPL y `/proc` (PDF p. 4 y 6). Integración trapezoidal *Eus* (ec. 1); total de corrida *Etot* = suma de *Eus* (ec. 2) (PDF p. 6). El paper llama *measured* a la energía de servicio («attributes measured energy consumption to request segments», PDF p. 1; «measured microservice energy», PDF p. 6) y *estimate*/*estimation* a la atribución a spans y a Scaphandre («energy estimates to spans», PDF p. 4; «Scaphandre, which estimates per-process CPU power», PDF p. 6; «request-level energy estimation», PDF p. 10). Validación: ratio de conservación *rus* = *Eus^attr* / *Eus*; marca *rus* > 1,01; reporta 1 − *rus* como energía no cubierta (PDF p. 6). Catálogo por endpoint en J/petición (PDF p. 8). Otras señales, no verdes: latencia y throughput con Locust; CPU/memoria; volumen de spans (PDF p. 6). Intervalo mediano de muestreo ~2,12 s frente a spans con mediana ~27 ms y P90 ~171 ms (PDF p. 6). Medidor de enchufe: el cuerpo nombra «wall meter» / *Ewall(t)* en correlaciones (PDF p. 7); modelo y unidad de ese medidor: no reportados. |
| Clase | Mixta (plataforma + medición). Aporte: prototipo Spanergy (post-proceso offline que enriquece trazas OpenTelemetry) y experimento controlado S0/S1/S2 sobre otel-demo. No es revisión. No formula un catálogo de reglas de diseño. |
| Condición de activación | Vaga. No hay smell, umbral de código ni regla «si X entonces refactorizar». El estudio fija escenarios S0 (sin tracing), S1 (OTel) y S2 (OTel + Spanergy) (PDF p. 6). En motivación, «if a span has positive latency slack, it can be migrated to a more energy-efficient processor without affecting end-to-end latency» (PDF p. 3), sin cifrar la holgura. Dark energy: desajuste «container-level energy is high, yet the traced-span energy remains low» y CPU «close to 100% utilisation» en product-catalog (PDF p. 9). Transferencia del catálogo a otros journeys: «a natural next step» (PDF p. 11), no una condición operativa. |
| Táctica y trade-off | Táctica de refactorización de microservicios: no reportada. Cambio propuesto: correlacionar potencia por microservicio con trazas y atribuir energía a spans con *fair-share* / sweep-line; publicar catálogo por endpoint y caminos LCP vs ECP (PDF p. 1, 4–5). Incidente operacional: subir el límite de memoria del contenedor «from 20 MB to 80 MB» y el de Go «from 16 MB to 64 MB» (PDF p. 9). Costo que el paper reconoce: habilitar tracing «increased total experiment energy by 59.1%» y el post-proceso «added 15.2% of the baseline energy» (PDF p. 1); en conclusión, 15,2 % de S0 ≈ «roughly 8.7% of the total S2 energy» (PDF p. 10). Trade-off futuro muestreo vs cobertura (PDF p. 10). Equal-share vs intensidad heterogénea de spans concurrentes (PDF p. 9). Un J o un porcentaje del paper no es un resultado de esta tesis. Spanergy no se copia como regla. |
| Evidencia | Experimento: Grid’5000 Lyon, clúster Taurus, un nodo Dell PowerEdge R720, Xeon E5-2630 Sandy Bridge 2,30 GHz, 2 CPU × 6 núcleos, 32 GiB; otel-demo (sin LLM ni Product Reviews) con Docker Compose; Locust, 6 410 peticiones fijas; 60 corridas (30 S0 + 30 combinadas S1/S2) (PDF p. 3, 5–6). Citas y páginas abajo. Páginas PDF 1–11 verificadas. Folio CCGrid 276–286: no verificable aquí. Cifras internas de Fig. 6–12 no leídas como imagen. |
| Limitación declarada | Amenazas, PDF p. 9–10. Ver bloque. |
| Sirve a | Límite de medición (Scaphandre/RAPL a CPU de proceso; atribución *estimate* con equal-share; muestreo ~2,12 s vs spans sub-segundo; sin restar idle; sin carbono). Capa operacional (observabilidad, dark energy, catálogo por API). Taxonomía informal: energía como concern de tracing (LCP vs ECP). No alimenta regla de refactorización. |

## Evidencia (citas breves, páginas del PDF)

1. Objetivo. «This paper presents Spanergy, an energy-aware distributed tracing approach that correlates per-microservice power measurements with traces and that attributes measured energy consumption to request segments, i.e. trace spans.» (PDF p. 1)

2. Overhead. «Enabling OpenTelemetry tracing increased total experiment energy by 59.1% relative to the uninstrumented baseline, and Spanergy post-processing added 15.2% of the baseline energy.» (PDF p. 1). Cuerpo: incremento medio S0→S1 «103.5 J» (IC 95 % [99.4, 107.6] J), overhead relativo 0,591 (PDF p. 7); post-proceso 0,152 de S0 (IC [0.143, 0.161]); *S* = −77.0 J (PDF p. 8). Conclusión: 15,2 % de S0 ≈ «roughly 8.7% of the total S2 energy» (PDF p. 10).

3. LCP vs ECP. «Spanergy also reveals that a non-negligible fraction of request energy comes from spans outside the latency-critical path.» (PDF p. 1). Jaccard medio LCP∩ECP 0,872 (PDF p. 8). LCP ∩ ECP: 75,3 % de la energía de spans; ECP-only: 13,9 %; «approximately 14% of request energy outside the latency-critical chain» (PDF p. 8–9). Ejemplo ilustrativo de ECP: 250 mJ (PDF p. 5).

4. Catálogo. «POST /api/checkout exhibits a mean of 0.390 J per request (95% CI [0.360, 0.417])», `GET /api/recommendations` 0,0657 J, `POST /api/cart` 0,0355 J (PDF p. 8).

5. Medición y atribución. «the current implementation relies on Scaphandre to collect CPU power at process scope» (PDF p. 4). «Scaphandre, which estimates per-process CPU power from Linux powercap/RAPL energy counters and /proc CPU-time accounting» (PDF p. 6). «assign non-negative energy estimates to spans such that (i) the sum equals power integrated over intervals with concurrent spans; (ii) overlap never multiplies energy; (iii) concurrent spans share instantaneous energy equally» (PDF p. 4). Conservación: «flags microservices with rus > 1.01» (PDF p. 6).

6. Protocolo. 30 corridas S0 y 30 combinadas; S1 = energía de Phase 1; S2 = Phase 1 + post-proceso Phase 2 (PDF p. 6). Carga: «fixed total of 6,410 requests» (PDF p. 6). Correlaciones de un run representativo: host vs servicios *r* = 0,73; traza vs agregado *r* = 0,68; traza vs host *r* = 0,60; wall meter *r* ∈ [0.32, 0.61] (PDF p. 7).

7. Dark energy. product-catalog: media de campaña 12,2 J de contenedor vs 0,193 J atribuidos a spans; configuración oficial previa ≈ 121,8 J; mitigación de memoria 20 MB → 80 MB y Go 16 MB → 64 MB (PDF p. 9).

8. Uso declarado del catálogo. «Operators can prioritise optimisation on high-joule endpoints. Architects can compare interaction alternatives under joule budgets.» (PDF p. 8). Conclusión: «energy-aware service-level objectives and carbon-conscious scheduling» como casos de uso, no como medición (PDF p. 11).

## Limitación declarada (el paper)

- Interna: desalineación temporal entre muestreo de potencia, spans y peticiones; jitter; fallback de una sola muestra; mapeo microservicio–PID; actividad de fondo en contenedores (PDF p. 9).
- Constructo: cobertura de trazas; este estudio «does not apply any sampling» (PDF p. 9); equal-share con spans de intensidad heterogénea; «allocates raw service-scope CPU power […] without subtracting a per-service idle baseline» (PDF p. 9–10).
- Externa: un script Locust, una configuración de tracing, un tipo de clúster; «Overhead magnitudes and catalogue values may change under different request mixes, scaling regimes, or tracing configurations» (PDF p. 10).
- Escalabilidad: atribuye solo a spans retenidos; muestreo futuro vs costo de telemetría (PDF p. 10).
- Alcance: otel-demo sin LLM ni Product Reviews «because setting up an underlying LLM model or connecting to an external platform could confound energy measurements» (PDF p. 3). Trabajo futuro: muestreo, «broaden telemetry scope beyond CPU power» (PDF p. 11); transferencia de perfiles a otros journeys (PDF p. 11).

## Campos o subcampos no reportados

- Correspondencia del atributo con *greenability* u otra taxonomía verde.
- Carbono, SCI, agua o intensidad de carbono como métrica propia (GEI/TWh solo citados en la introducción, PDF p. 1; «carbon-conscious scheduling» es caso de uso, PDF p. 11).
- Modelo, marca o unidad del *wall meter*.
- Energía de DRAM, GPU, red o disco (solo CPU de Scaphandre/RAPL).
- Resta de baseline idle por servicio.
- Umbral explícito, smell o métrica estática que dispare una refactorización.
- Táctica o patrón de diseño de microservicios con nombre propio (BFF, split/merge, etc.).
- Combinación de cambios de código como tratamiento experimental (salvo el ajuste de memoria del incidente dark energy).
- Páginas 276–286 del proceedings CCGrid en esta copia arXiv.
- Cifras internas de Fig. 6–12 no impresas en el cuerpo.

Un porcentaje o un julio de este paper no es un resultado de la tesis. La atribución a spans es estimación sobre potencia de servicio; no se convierte en regla de merge o split.
