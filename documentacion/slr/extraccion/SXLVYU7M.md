# Fila de extracción (ligera, lote 3) · `SXLVYU7M`

**Estado:** leída a texto completo el 2026-11-14; elegibilidad: incluido, clase táctica operacional (escalado de réplicas, colocación y desplazamiento temporal de cargas según la intensidad de carbono entre regiones de nube; enmienda E4.3 b). Inclusión confirmada por los autores el 2026-11-18 (E2.3; `documentacion/slr/elegibilidad/confirmaciones.csv`). Preguntas: P2 (P1 débil).

**Paper:** Khanna, Negi, Sah, Dewangan y Londhe, 2025. *Carbon-Aware Microservices Scheduling: Machine Learning for Sustainable Cloud-Native Applications.* 2025 4th International Conference on Applied Artificial Intelligence and Computing (ICAAIC), 1501–1506. DOI 10.1109/ICAAIC64647.2025.11331008 (PDF p. 1).  
**PDF:** adjunto de Zotero `88QXQ7M3` (`SXLVYU7M.pdf`, 6 páginas, md5 `85f33fe4…`), versión del editor descargada de IEEE Xplore; el título coincide con el del registro. Folio impreso = PDF p. *n* + 1500. Ecuaciones (17)–(20) contrastadas sobre la imagen de la PDF p. 3. Las figuras 1–8 (PDF p. 4–6) no se leyeron como cifra: el cuerpo no imprime ningún valor.

| Campo | Registro |
|---|---|
| Qué propone | Tubería de tres modelos: un pronosticador TCN con atención de la intensidad de carbono regional y de la carga; un «oráculo» de colocación con GNN sobre el grafo de dependencias, que puntúa energía de cómputo, tráfico entre regiones, latencia y coste de salida; y un controlador MARL con restricciones «that operates online to scale, place, and time shift workloads» (PDF p. 2). Las acciones cubren «replica scaling, VPA hints, placement/migration choice, and time-shift of flexible jobs» (PDF p. 4). |
| Subtipo operacional | Desplazamiento por carbono (espacial entre regiones y temporal) y autoscaling de réplicas. |
| Fuente de la energía | Modelo. `Ê_comp(s, r) = κ_s · Σ λ̂ · PUE_r · η_r`, con `κ_s` «a service-specific compute intensity (J/request)» (ec. 17, PDF p. 3). El controlador se entrena «in a simulator built from real workload traces and power models» (PDF p. 2); la conclusión habla de «power model based on the real infrastructure» (PDF p. 6). Instrumento de medición: no reportado. |
| Comunicación y energía de red | Sí, como término del modelo: `Ê_net(s, r)` suma los bytes previstos entre servicios multiplicados por «energy/bit between regions» `ε_{r,r'}`, solo cuando `r ≠ r'` (ec. 18, PDF p. 3). Dentro de una región la energía de red vale cero. El oráculo produce además puntuaciones de co-ubicación para servicios muy acoplados (PDF p. 2). |
| Unidad funcional | Carbono por petición (Fig. 2, PDF p. 5); `κ_s` en J por petición (PDF p. 3). |
| Resultado principal | Sin cifra en el texto. El resumen y la conclusión afirman «significant emissions and energy savings when compared to the carbon ignorant auto scaling and human schedulers» (PDF p. 1) y «significant decreases in emissions and energy consumption» (PDF p. 6). Las figuras muestran frente de Pareto carbono–latencia, carbono por petición a lo largo de un día, error de pronóstico, calibración, colocación y ablación (PDF p. 4–6). |
| ¿Varía la carga? | Sí, según el texto: validación «under unseen scenarios including traffic bursts and carbon spikes» (PDF p. 2); «synthetic workloads that simulate real-world traffic» (PDF p. 6). No se describe el diseño de carga. |
| Artefactos | No reportados (ni código, ni trazas, ni configuración). |
| Preguntas | P2 (táctica operacional con carbono como objetivo). P1 débil: carbono por petición y J por petición como magnitudes del modelo, sin método de medición. |
| Relación con las reglas y guardas | Ninguna regla se evalúa. El modelo encarna la condición que el informe 03 asocia a R1 (I1): la energía de comunicación solo cuenta entre regiones y la co-ubicación la anula, sin tocar el código (ec. 18, PDF p. 3). Al no haber cifras ni montaje descrito, no sirve como evidencia a favor ni en contra; a lo sumo como ejemplo de cómo se modela. Para G4: un controlador así cambia el número de réplicas y su región en la ventana (PDF p. 4). |
| Límites | El paper no describe el montaje experimental (regiones, aplicación, número de servicios, duración, repeticiones) ni da valores numéricos en el texto. No se distingue qué partes se ejecutaron en Kubernetes sobre AWS («implemented across Kubernetes clusters that can be spread across several AWS regions», PDF p. 1) y cuáles en el simulador (PDF p. 2). Trabajo futuro declarado: «finer energy metering» (PDF p. 6). Sin sección de limitaciones. |

## No reportado

Montaje experimental; aplicación o benchmark; regiones usadas; fuente de la intensidad de carbono usada en el experimento (el texto nombra Electricity Maps y WattTime solo como ejemplos, PDF p. 2); instrumento de energía; valores numéricos de los resultados; repeticiones; artefactos.

Un porcentaje o una curva de este paper no es un resultado de la tesis. La táctica es operacional y no se convierte en regla de refactorización.
