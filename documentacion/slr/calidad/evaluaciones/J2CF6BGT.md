# Calidad · `J2CF6BGT` · primera evaluación

**Estudio:** Switzer, Marcano, Kastner y Pannuto, 2023. *Junkyard Computing: Repurposing Discarded Smartphones to Minimize Carbon.*
**PDF leído:** adjunto `7CDUFBEU` (`J2CF6BGT.pdf`), PDF pp. 1–13, versión preprint (arXiv 2110.06870v2; Zotero registra DOI 10.1145/3575693.3575710, que el PDF no imprime)
**Tipo:** P, porque los aportes principales son artefactos propios: la métrica Computational Carbon Intensity (CCI) y el diseño y prototipo de un cloudlet de teléfonos reutilizados (contribuciones 1–4, PDF pp. 1–2).
**Bloque M:** aplica: informa potencia medida en W (Tabla 2, PDF p. 4; PDF p. 11) y carbono calculado por operación y por petición (Figs. 2, 5, 9; PDF pp. 5, 8, 11).

| Ítem | Respuesta | Valor | Evidencia (PDF p. N) |
|---|---|---:|---|
| G1 | Sí | 1 | Preguntas explícitas y evaluables (PDF p. 1): «when are there carbon savings to be had by scavenging devices from the "junkyard?"»; «Can a smartphone meet the performance provided by purpose-built cloud servers? … We put this idea to the test». |
| G2 | Parcial | 0,5 | Sistema: HotelReservation y SocialNetwork de DeathStarBench (PDF p. 10). Escala: diez Pixel 3A, hasta 4.500 QPS (PDF pp. 10–11; Fig. 7). Entorno: Pixel 3A con Ubuntu Touch modificado y Docker Swarm, instancias AWS C5 (PDF p. 10), sin versión de Ubuntu Touch, Docker ni del benchmark. Elemento (2) incompleto. |
| G3 | Parcial | 0,5 | El modelo CCI con microbenchmarks (§3) y el prototipo frente a EC2 (§6) responden a las dos preguntas (PDF pp. 3–11). No es repetible con el texto: no informa número de corridas ni duración de las pruebas de potencia, y la comparación con EC2 no es simétrica (el cliente corre en la misma máquina AWS «to eliminate the network latency», mientras los teléfonos van por WiFi, PDF p. 10; la potencia de EC2 es una estimación de un conjunto público, PDF p. 11). |
| G4 | Parcial | 0,5 | La ventaja en CO2 por petición (18,9×, 9,8×, 12,6×, PDF p. 11) se calcula con la potencia propia del Pixel y con potencia y carbono de fabricación de EC2 tomados de un conjunto ajeno [21] (PDF p. 11). La conclusión «scavenging unwanted equipment shows excellent potential for building economic and carbon-efficient systems» (PDF p. 11) y el análisis a escala de centro de datos (Tabla 4, «Theoretical», PDF p. 9) se apoyan en extrapolación. |
| G5 | Parcial | 0,5 | Párrafo «Assumptions and limitations» (PDF p. 5): CCI no cuenta trabajo humano ni transporte, supone C_M = 0, no capta otros reúsos; faltan datos de carbono incorporado fiables (PDF p. 5); la potencia de EC2 no es accesible (PDF p. 11). Predomina un tipo (constructo de la métrica). |
| G6 | Sí | 1 | El resumen (PDF p. 1) no da cifras; la afirmación de que los teléfonos alcanzan lo que piden los microservicios está en la Fig. 1 (PDF p. 2) y en §6 (Fig. 7, PDF p. 10). |
| P1 | Sí | 1 | CCI definida con sus términos C_M, C_C, C_N, entradas (potencia, throughput, LCA, intensidad de red), salidas (CO2e por operación) y supuestos (escala lineal con la CPU, C_M = 0 para reutilizados) (Eqs. 1–15, PDF pp. 4–9); topología, refrigeración y carga inteligente del cloudlet (§4, PDF pp. 6–7). |
| P2 | Parcial | 0,5 | El cloudlet se pone a prueba con DeathStarBench y resultados (Figs. 7–9, PDF pp. 10–11), pero la métrica CCI, que es una herramienta de evaluación, no se contrasta con ninguna referencia independiente (PDF pp. 4–11). |
| P3 | Sí | 1 | Línea base explícita y justificada: PowerEdge R740, «a modern server for which Dell has published a full LCA» (PDF p. 3), e instancias EC2 de rendimiento similar (PDF p. 10). |
| P4 | Sí | 1 | DeathStarBench desplegado en diez Pixel 3A físicos (PDF p. 10). |
| P5 | Parcial | 0,5 | La validación compara el cloudlet con EC2 y los dispositivos entre sí. Un control: aislamiento en la prueba de potencia («We turn off WiFi and Bluetooth… We turn off the phone screens», PDF p. 3). No se informa orden, calentamiento ni máquina dedicada. |
| M1 | Parcial | 0,5 | Fuentes por su clase: «a USB power meter», «a plug-through power meter» y la interfaz HPE iLO (PDF p. 3); alcance: el dispositivo entero, entre el aparato y la fuente (PDF p. 3); medición para los dispositivos y «rough estimates» para EC2 (PDF p. 11). Sin modelo del medidor. |
| M2 | No | 0 | La Tabla 2 (PDF p. 4) y la potencia del Pixel en el cloudlet (PDF p. 11) son valores únicos; no se informan repeticiones. La desviación típica de la carga inteligente (Fig. 4, PDF p. 8) es entre días de un mes, no entre corridas. |
| M3 | Parcial | 0,5 | Prueba de CPU con `yes` y `cpulimit` por niveles de uso (PDF p. 3); DeathStarBench a 3.000 y 3.500 QPS en ventanas de 120 s para la Fig. 8 (PDF p. 11). La carga con la que se midieron los 1,7 W del Pixel («while hosting the hotel reservation system», PDF p. 11) y la duración de la prueba de CPU no se dan. |
| M4 | Sí | 1 | Reposo medido con cifra: P_idle por dispositivo en la Tabla 2 (p. ej., 0,8 W el Pixel 3A, 201 W el PowerEdge; PDF p. 4). |
| M5 | Sí | 1 | W, kJ y gCO2/kWh bien usados; unidades funcionales escritas: mgCO2/gflop, mgCO2/Mpixel, mgCO2/MTE (Figs. 2, 5; PDF pp. 5, 8) y «CO2 per query» (PDF p. 11). |
| M6 | No | 0 | Las diferencias del resumen y la conclusión (más eficiente en carbono, 18,9× etc., PDF p. 11) se apoyan en valores puntuales de un modelo, sin análisis estadístico. |
| M7 | No | 0 | PDF pp. 1–13: no enlaza código ni datos propios; el único repositorio citado es el de DeathStarBench (ref. [13]). |

**Rigor (G + tipo):** 0,73 (8,0 / 11)
**Metrología (M):** 0,43 (3,0 / 7)
**Global:** 0,61 (11,0 / 18) → banda media

**Observaciones:**

Valores menores elegidos por duda (regla 3):

- G2: hardware y plataformas nombradas sin versiones; el elemento (2) se trata como ausente. Valor alternativo Sí: global 11,5/18 = 0,64, banda media.
- G5: el párrafo de supuestos y limitaciones podría leerse como de dos tipos (constructo de la métrica y exactitud de los datos de entrada). Valor alternativo Sí: global 11,5/18 = 0,64, banda media.
- P2: si se toma el cloudlet como la propuesta principal, su prueba con DeathStarBench daría Sí: global 11,5/18 = 0,64, banda media.
- P5: los intervalos sin peticiones entre cargas de la Fig. 8 (PDF p. 11) podrían leerse como enfriamiento. Valor alternativo Sí: global 11,5/18 = 0,64, banda media.

Lecturas anotadas (no son dudas de valor):

- La decisión de elegibilidad propone excluirlo por no cumplir CI3 (`documentacion/slr/elegibilidad/incluidos-loteB.csv`): el objeto es la reutilización de hardware; los microservicios son la carga de prueba de §6. Si los autores lo confirman, esta ficha queda solo como registro.
- Las cuatro alternativas juntas darían 13,0/18 = 0,72, banda media. Ninguna cambia la banda.
