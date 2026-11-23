# Calidad · `BQVSGLUX` · primera evaluación

**Estudio:** Hussain, Muslim y Recker (2025), *Understanding the Energy Observability of Microservice Applications in edge-cloud environments*, IEEE 11th International Conference on Edge Computing and Scalable Cloud (EdgeCom).
**PDF leído:** adjunto `59F8QUEF` (`BQVSGLUX.pdf`), PDF pp. 1–6, versión publicada (pie de IEEE con DOI 10.1109/EdgeCom66327.2025.00020, PDF p. 1).
**Tipo:** E, porque el aporte principal es la evaluación experimental de una herramienta ajena (Kepler) comparando configuraciones de clúster con la misma carga, con repeticiones, y frente a perf y PowerAPI; el banco de pruebas y el modelo de RQ3 son aportes secundarios.
**Bloque M:** aplica: informa potencia y energía propias por nodo y por contenedor (Tabla II, PDF p. 3; Figs. 2–7, PDF pp. 4–5).

| Ítem | Respuesta | Valor | Evidencia (PDF p. N) |
|---|---|---:|---|
| G1 | Sí | 1 | PDF p. 2: RQ1 (cómo observar la energía con soluciones existentes), RQ2 (con qué exactitud mide Kepler en contenedores de prueba y en microservicios) y RQ3 (modelo de energía a partir de Kepler), explícitas. |
| G2 | Sí | 1 | (1) stress-ng y la red social de DeathStarBench, 27 microservicios (PDF p. 3). (2) Entorno: servidor Xeon Platinum 8358 de 128 núcleos y 512 GB, KVM/QEMU/Libvirt, Ubuntu 22.04.1 LTS, CRI-O, Kepler 0.9.0 (PDF pp. 3 y 6). (3) Escala: VM de 8, 16 y 24 núcleos, clústeres de 1, 2 y 3 nodos, cargas de la Tabla III (PDF pp. 3, 5). |
| G3 | Parcial | 0,5 | PDF pp. 3–5: el diseño responde a RQ1 y a la exactitud por nodo de RQ2, pero la exactitud por contenedor no tiene referencia independiente (solo perf y PowerAPI, también basados en RAPL); la tasa de peticiones de wrk2 no se imprime. Adecuado para parte de las preguntas. |
| G4 | No | 0 | El cuerpo se contradice en el hallazgo principal: «Kepler… is able to produce accurate results at cluster- but not individual-container levels» (PDF p. 6) frente a «revealed Kepler's strengths in providing fine-grained energy data for containers and pods, but also highlighted its limitations in accurately measuring host-level metrics» (conclusión, PDF p. 6). |
| G5 | Parcial | 0,5 | PDF p. 6: «the generated data is not statistically robust enough to support a definitive conclusion»; inexactitudes de RAPL. Mención de pasada, de un solo tipo (conclusión). |
| G6 | Sí | 1 | Resumen (PDF p. 1): Kepler «does not consistently produce satisfactory power usage metrics for container power attribution and exhibits significant limitations in several of its node power measurement strategies»; el cuerpo lo sostiene (Tabla II y Fig. 7, PDF pp. 3, 5; respuesta a RQ2, PDF pp. 5–6). Sin cifras en el resumen. |
| E1 | Sí | 1 | PDF pp. 3, 5: factores con niveles (configuración: BM 12C, VM 8C, 16C, 24C, clúster de 2 nodos; carga: stress-ng con 8/16/24 núcleos y diez ensayos de la Tabla III; herramienta: Kepler, perf, PowerAPI) y variables dependientes (potencia de núcleo, de plataforma y total; energía por contenedor). |
| E2 | Sí | 1 | PDF pp. 3, 5: reposo frente a carga (Tabla II) y perf declarado como referencia, «a valuable source of near-ground-truth power data at the CPU domain level» (PDF p. 5). |
| E3 | Sí | 1 | PDF p. 3: enfriamiento entre corridas («we let the system sleep for 5 minutes before running the test load again») y aislamiento («when all other VMs in the modules are turned off»). Dos medidas. |
| E4 | Parcial | 0,5 | PDF pp. 2–3, 6: Kepler, objeto evaluado, con versión (release 0.9.0) y justificación (estado del arte, proyecto CNCF); la carga DeathStarBench se nombra con enlace pero sin versión ni commit. |
| M1 | Sí | 1 | PDF pp. 2, 5: Kepler (RAPL y eBPF, modelo de razón de potencia), perf (RAPL) y PowerAPI (SmartWatts); alcance por contenedor y por nodo (Tabla I); declarado como estimación («Kepler, a state-of-the-art energy estimation tool», PDF p. 1; «RAPL offers package-level and core-level energy consumption estimates», PDF p. 5). |
| M2 | Parcial | 0,5 | PDF p. 3: tres ciclos de 15 min con stress-ng, promediados en la Tabla II sin dispersión. |
| M3 | Parcial | 0,5 | PDF p. 3: stress-ng con orden, núcleos y `--timeout 5m` (completo); para la red social, wrk2 con «varying parameters, i.e. HTTP connections and request rate» y 300 s por iteración, sin los valores de conexiones ni tasa (la Tabla III da porcentajes de CPU). |
| M4 | Sí | 1 | PDF p. 3, Tabla II: potencia en reposo medida con cifra para cada configuración. |
| M5 | No | 0 | PDF p. 3: «the sum of container energy (≈ 433W) is more than the total node energy» y «the energy consumption of module should be in the range of 1.2kW». Vatios usados por energía. |
| M6 | No | 0 | PDF pp. 3–6: las diferencias entre Kepler y las otras herramientas y entre configuraciones se apoyan en valores y en coeficientes de Pearson (0,934, 0,936, 0,909), sin prueba de las diferencias. |
| M7 | No | 0 | PDF pp. 1–6: solo enlaces a herramientas de terceros (wrk2, DeathStarBench, CRI-O, cAdvisor); no hay código ni datos propios. |

**Rigor (G + tipo):** 0,75 (7,5 / 10)
**Metrología (M):** 0,43 (3,0 / 7)
**Global:** 0,62 (10,5 / 17) → banda media

**Observaciones:**
- Tipo: duda entre E y P (el banco de pruebas y el modelo KWOK de RQ3 son artefactos propios). Se asigna E porque el aporte principal declarado es la evaluación de Kepler (título, resumen y RQ2).
- E4: duda entre Parcial y Sí (según se tome como sistema bajo prueba a Kepler, con versión, o a DeathStarBench, sin ella); se elige Parcial (regla 3). Con Sí, global 0,65 (11,0 / 17), banda media.
- G4: con Parcial, global 0,65 (11,0 / 17), banda media.
- El «shelly meter» de PDF p. 3 se usa una vez para contrastar el consumo de todo el módulo (≈1,2 kW); no se informa su modelo ni cifras por condición.
- El modelo de RQ3 (KWOK en Containerlab, PDF pp. 4–6) no se valida frente a cargas reales.
