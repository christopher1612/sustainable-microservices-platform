# Calidad · `9E5UI9BK` · primera evaluación

**Estudio:** Fé, Silva, Mei, Rego, Soares, Silva, Choi, Nguyen, Lee y Min (2024), *Resilient and Efficient Microservices: Stochastic Modeling and Quantification of Energy Consumption and Recovery Times*, IEEE Global Communications Conference (GLOBECOM).
**PDF leído:** adjunto `VBIF5UGG` (`9E5UI9BK.pdf`), PDF pp. 1–6, versión publicada (pie de IEEE con DOI 10.1109/GLOBECOM52923.2024.10901098, PDF p. 1).
**Tipo:** P, porque el aporte principal es un modelo GSPN propio y su validación es la ejecución numérica del modelo con análisis de sensibilidad.
**Bloque M:** aplica: el modelo calcula potencia eléctrica del sistema (Ec. 11, PDF p. 4; valores en W en la Fig. 4a, PDF p. 6).

| Ítem | Respuesta | Valor | Evidencia (PDF p. N) |
|---|---|---:|---|
| G1 | Parcial | 0,5 | PDF pp. 1–2: contribuciones (i)–(v) («Development of a GSPN Model for Predictive Simulation», «Execution of a Detailed Sensitivity Analysis»…); no dicen qué propiedad comprobable debe demostrar la validación del modelo. |
| G2 | Parcial | 0,5 | (1) Microservicios en Kubernetes en tres centros de datos (PDF pp. 2, 5). (3) Escala: 3 centros × 14 nodos, 150 pods (PDF p. 5). (2) Entorno: herramienta Mercury [18] sin versión (PDF p. 5); la configuración simulada está en la Tabla II. Falta la versión. |
| G3 | Parcial | 0,5 | PDF pp. 2–5: el modelo y el análisis de sensibilidad responden a (i)–(iii); (iv) promete «empirical evidence supporting specific architectural and operational adjustments» y (v) «combine theoretical models with practical evaluations» (PDF p. 2), que el diseño no incluye. |
| G4 | No | 0 | El cuerpo se contradice en el hallazgo energético: los resultados dicen que añadir pods de reserva «reduces RT but increases electrical usage» y que la potencia adicional «stabilizes around 52.62 W per Pod» (PDF pp. 5–6); la conclusión dice «RT decreasing by 0.85% per additional Pod while electrical consumption remained stable» (PDF p. 6), frente al «85% reduction efficiency» de los resultados. |
| G5 | No | 0 | PDF pp. 1–6: no hay amenazas ni limitaciones; la conclusión solo enumera trabajo futuro (PDF p. 6). |
| G6 | Sí | 1 | Resumen (PDF p. 1) sin cifras: el modelo cuantifica tiempos de recuperación y consumo e identifica elementos críticos e intervalos; el cuerpo lo muestra (Figs. 3–4 y el intervalo de 21 pods, PDF pp. 5–6). |
| P1 | Sí | 1 | PDF pp. 2–5: GSPN (Fig. 2) con transiciones (Tabla I), guardas y ecuaciones (Ec. 1–12), parámetros (Tabla II) y supuestos sobre la reasignación de pods por Kubernetes tras un desastre. |
| P2 | Parcial | 0,5 | PDF pp. 5–6: el modelo (herramienta de evaluación) se ejecuta sin contrastar sus salidas con una referencia independiente. |
| P3 | No | 0 | PDF pp. 5–6: no se compara con otro modelo ni herramienta. |
| P4 | Parcial | 0,5 | PDF p. 5: «adhering to the system parameters listed in Table II [15±17]»; valores de MTTF, MTTR y potencia (α = 23,09 W; ρ, σ = 170 W; β = 0,01–0,02 W) con fuente citada. Simulación con valores y fuente. |
| P5 | NA | — | La validación es un análisis numérico del modelo, no un experimento comparativo con corridas. |
| M1 | Sí | 1 | PDF pp. 4–5: Ec. 11 con alcance de sistema (plano de control, nodos de trabajo, pods y arranque de pods), valores y fuente (Tabla II, [15–17]); tratada como salida del modelo («Electrical consumption is measured in the steady state of the model», PDF p. 5). |
| M2 | No | 0 | PDF pp. 2–5: el modelo no se declara determinista; no hay semillas ni repeticiones. |
| M3 | No | 0 | PDF pp. 3–5: no se simula carga de peticiones; no se declara que solo se modele energía sin carga. |
| M4 | Parcial | 0,5 | PDF p. 5, Tabla II: potencia media por nodo de 170 W (ρ, σ) declarada como base, con la cita global de la tabla pero sin justificar ese valor. |
| M5 | No | 0 | PDF pp. 1, 4–6: el título y el resumen hablan de «Energy Consumption» y las cifras son solo de potencia en W («Power (W)», Fig. 4a; «S. index − Power Consumption (W)», Fig. 3b). Vatios usados por energía; sin unidad funcional. |
| M6 | No | 0 | PDF pp. 5–6: las diferencias entre configuraciones (pods de reserva, k = 0 frente a k = 12) son solo valores. |
| M7 | No | 0 | PDF pp. 1–6: no hay enlace al modelo ni a los datos. |

**Rigor (G + tipo):** 0,45 (4,5 / 10)
**Metrología (M):** 0,21 (1,5 / 7)
**Global:** 0,35 (6,0 / 17) → banda baja

**Observaciones:**
- G4: duda entre No y Parcial (la frase de la conclusión puede querer decir que el incremento por pod es estable); se elige No (regla 3). Con Parcial, global 0,38 (6,5 / 17), banda baja.
- M2: tratado como estocástico porque no se declara determinista (como en `44ALZ2L7`). Con NA, global 0,38 (6,0 / 16), banda baja.
- M3 y M4: con M3 NA, M4 también sería NA; global 0,37 (5,5 / 15), banda baja.
- El incremento de 52,62 W por pod no coincide con α = 23,09 W por pod de la Tabla II; el texto no lo explica.
- Misma línea y grupo que `44ALZ2L7`: a efectos de §7.3 cuentan como uno.

## Conciliación del 2026-11-18

Sección añadida después de la conciliación de la primera y la segunda evaluación (`../conciliacion.md`, instrumento §6.4). La tabla de ítems de arriba y su puntuación son el resultado de la primera evaluación tal como se escribió y no se modifican. Aquí van solo los ítems en los que el valor conciliado difiere del de esta ficha; las entradas en las que se mantuvo el de esta ficha están en `../conciliacion.md`. La puntuación conciliada es la definitiva y la que usa la síntesis.

| Ítem | Primera | Segunda | Conciliado | Motivo |
|---|---|---|---|---|
| M1 | Sí | Parcial | Parcial | Fuente, valores y alcance están (Ec. 11, PDF p. 4; Tabla II, PDF p. 5), pero ninguna sección trata la cifra como estimación y la única declaración la llama medición («Electrical consumption is measured in the steady state of the model», PDF p. 5): regla 4; conciliación, entrada 4 |
| M4 | Parcial | No | No | ρn y σn son «the average power used by the CP (ρn) and WN (σn) nodes» (PDF p. 4), 170 W en la Tabla II (PDF p. 5); el texto no los presenta como reposo ni como potencia de base, así que no hay reposo del modelo declarado (R3); conciliación, entrada 5 |

**Rigor conciliado:** 0,45 (4,5 / 10)
**Metrología conciliada:** 0,07 (0,5 / 7)
**Global conciliado:** 0,29 (5,0 / 17) → banda baja (antes: 0,35, banda baja)
