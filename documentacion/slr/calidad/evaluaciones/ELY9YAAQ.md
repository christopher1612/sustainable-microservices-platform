# Calidad · `ELY9YAAQ` · primera evaluación

**Estudio:** Courageux-Sudan, Orgerie y Quinson, 2024. *Studying the end-to-end performance, energy consumption and carbon footprint of fog applications.* ISCC 2024.
**PDF leído:** adjunto `JAQUDU7H` (`ELY9YAAQ.pdf`), PDF pp. 1–8 (p. 1 portada HAL, cuerpo pp. 2–8), versión preprint (HAL hal-04581677v1; Zotero registra DOI 10.1109/ISCC61673.2024.10733735, que el PDF no imprime)
**Tipo:** P, porque el aporte principal es una metodología de modelado de extremo a extremo que combina modelos validados en SimGrid para obtener rendimiento, energía y emisiones de aplicaciones de microservicios en el fog (PDF pp. 2, 4–6).
**Bloque M:** aplica: el modelo calcula energía (kJ) y emisiones (tCO2e) con valores de potencia en W (Tablas III, V–VII, PDF pp. 5–7).

| Ítem | Respuesta | Valor | Evidencia (PDF p. N) |
|---|---|---:|---|
| G1 | Parcial | 0,5 | Contribuciones listadas (PDF p. 2): revisar modelos, «Comparing the predictions from four simulation frameworks against real-world network measurements», «Combining validated models to simulate fog applications… in order to compare microservices deployment strategies». La comparación de simuladores es evaluable, pero para la propuesta no se dice qué propiedad comprobable debe demostrar la validación («This use-case illustrates the effectiveness of our approach», PDF p. 2). |
| G2 | Sí | 1 | Sistema: aplicación de vigilancia de cuatro servicios (Fig. 1, Tabla IV, PDF pp. 5–6). Entorno: SimGrid v3.32 y demás simuladores con versión (PDF p. 3) y configuración simulada (Tabla III, PDF p. 5; PDF p. 6). Escala: un centro de datos de 64 servidores y 14 micro-centros de 64 Raspberry Pi, clientes con 1–5 peticiones/s durante 230 s (PDF p. 6). |
| G3 | Parcial | 0,5 | El diseño responde a los objetivos (comparación con mediciones reales en §III, PDF pp. 3–4; caso de uso en §V, PDF pp. 6–7) y publica código y parámetros (PDF pp. 3, 6). La comparación con la realidad es cualitativa (diagramas de Gantt de la Tabla II, PDF p. 4), sin error cuantificado ni número de repeticiones de las mediciones reales, y la simulación no se declara determinista ni informa semillas. |
| G4 | Parcial | 0,5 | Se apoyan en datos: SimGrid coincide con la realidad (Tabla II, PDF p. 4); la red pesa menos del 10 % (Tabla VI, PDF p. 7: 63,6/944,6 kJ). Solo argumentación: «Lower ρ values can invert this trend» (PDF p. 6), «Data-intensive applications… leading to lower energy values» (PDF p. 7) y «improving the PUE of fogs could allow consequent energy gains» (PDF p. 8), sin simulaciones que lo muestren. Además, el texto da «198% increase» y «increases by 200%» (PDF p. 6) donde la Tabla V da 331→657 ms (+98 %) y 74→148 ms (+100 %): cifra contradicha que no cambia la conclusión. |
| G5 | No | 0 | §III.C discute las limitaciones de iFogSim y YAFS, no las propias (PDF p. 4). La conclusión solo da trabajo futuro (ACV, PDF p. 8). Revisadas PDF pp. 2–8: no se discuten amenazas ni limitaciones del estudio. |
| G6 | Sí | 1 | El resumen (PDF p. 2) afirma que compara la exactitud de los simuladores (§III y Tabla II, PDF pp. 3–4) y que el caso de uso muestra la eficacia del enfoque para estudiar desde latencias hasta emisiones (Tablas V–VII y Fig. 2, PDF pp. 6–7). No da cifras. |
| P1 | Sí | 1 | Modelos de infraestructura, red, aplicación (DAG con cola, ejecución y reenvío) y energía (lineal entre P_idle y P_max, PUE, factor de emisión) descritos con entradas (C_req, size_req, ρ, colocación), salidas (latencias, kJ, tCO2e) y supuestos (PDF pp. 4–6). |
| P2 | Parcial | 0,5 | Herramienta de evaluación. Contrasta con mediciones reales en Grid'5000 solo los tiempos de red y de ejecución (§III, PDF pp. 3–4); las salidas de energía y emisiones no se contrastan en el estudio, que remite a validaciones publicadas («validated against real-world measurements», PDF p. 5). |
| P3 | Sí | 1 | Compara SimGrid con ns-3, YAFS e iFogSim frente a las mismas mediciones reales (§III, Tabla II, PDF pp. 3–4): herramienta frente a herramienta. |
| P4 | Parcial | 0,5 | Simulación que informa los valores de sus parámetros con su fuente (Tabla III, columna «source», PDF p. 5). |
| P5 | NA | — | La validación de la propuesta es un caso de uso simulado y una comparación de predicciones con mediciones, no un experimento comparativo con ejecución física de tratamientos (PDF pp. 3–7). |
| M1 | Sí | 1 | Modelo con valores y fuentes de sus parámetros (Tabla III, PDF p. 5), alcance por componente (hosts, interfaces, routers, usuarios; Tablas V–VI, PDF p. 7) y declarado como estimación («we estimate the energy consumption of an application», PDF p. 5). |
| M2 | No | 0 | No se declara determinista ni se informan semillas o repeticiones; las Tablas V–VII y la Fig. 2 (PDF p. 7) dan un valor por escenario. |
| M3 | Sí | 1 | Carga simulada: cuatro clientes por punto de acceso, «between 1 and 5 requests per second for 230 seconds», coste por servicio y tamaño de petición (PDF p. 6; Tabla IV). |
| M4 | Sí | 1 | El reposo del modelo se declara con valor y fuente: [P_idle, P_max] de la nube [94,75, 178,88] W, fog y usuarios [2,28, 6,82] W, con referencias (Tabla III, PDF p. 5). |
| M5 | Parcial | 0,5 | kJ, W y tCO2e usados correctamente (Tablas III, V–VII, PDF pp. 5, 7). La Tabla VII declara su ventana («extrapolated for a year», PDF p. 7), pero la energía de las Tablas V y VI corresponde a la corrida del escenario, que solo se infiere del método. |
| M6 | No | 0 | Las diferencias de la conclusión (colocación, red, país; PDF pp. 7–8) se apoyan en valores únicos por escenario. |
| M7 | Sí | 1 | https://github.com/klementc/end-to-end-fog-reproducibility (PDF pp. 3, 6). |

**Rigor (G + tipo):** 0,65 (6,5 / 10)
**Metrología (M):** 0,64 (4,5 / 7)
**Global:** 0,65 (11,0 / 17) → banda media

**Observaciones:**

Valores menores elegidos por duda (regla 3):

- G3: con el código y los parámetros publicados, el diseño podría juzgarse reproducible; se elige Parcial por la comparación cualitativa y la falta de repeticiones. Valor alternativo Sí: global 11,5/17 = 0,68, banda media.

Lecturas anotadas (no son dudas de valor):

- P5: se trata como NA porque los controles de E3 (orden, calentamiento, enfriamiento, aislamiento) se refieren a corridas físicas comparadas; el caso de uso es una simulación. Si se aplicara, sería No: global 11,0/18 = 0,61, banda media.
- P3: la comparación con otras herramientas se hace sobre los tiempos que predicen, no sobre la energía; se acepta como Sí porque la columna pide comparar herramienta con herramienta.
- Ninguna alternativa cambia la banda.

## Normalización del 2026-11-14

Sección añadida después de la evaluación, al normalizar la aplicación del instrumento entre lotes (`../reglasDeAplicacion.md`). La tabla de ítems de arriba y su puntuación son el resultado original y no se modifican; aquí se da el resultado normalizado. Se informan siempre los dos.

| Ítem | Original | Normalizado | Regla | Evidencia o motivo |
|---|---|---|---|---|
| G6 | Sí | Parcial | R5 | «Through a use-case, we demonstrate the effectiveness of our approach in investigating fog environments, from examining application latencies to greenhouse gas emissions» (PDF p. 2): el cuerpo contrasta con mediciones los tiempos de red y ejecución (PDF pp. 3–4), no la energía ni las emisiones (PDF p. 5). Eficacia mostrada para parte de lo afirmado: regla 4 |

**Rigor normalizado:** 0,60 (6,0 / 10)
**Metrología normalizada:** 0,64 (4,5 / 7)
**Global normalizado:** 0,62 (10,5 / 17) → banda media (original: 0,65, banda media)
