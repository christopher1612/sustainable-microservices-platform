# Calidad · `9E5UI9BK` · segunda evaluación

**Estudio:** Fé, Silva, Soares, Silva, Choi, Mei, Rego, Nguyen, Lee y Min, 2024, «Resilient and Efficient Microservices: Stochastic Modeling and Quantification of Energy Consumption and Recovery Times»
**PDF leído:** adjunto `VBIF5UGG` (9E5UI9BK.pdf), pp. 1–6, versión publicada (GLOBECOM 2024, IEEE, DOI 10.1109/GLOBECOM52923.2024.10901098)
**Tipo:** P, porque el aporte es un modelo GSPN propio (p. 1, contribución i) usado como herramienta de evaluación
**Bloque M:** aplica, porque el modelo calcula potencia eléctrica (ec. 11, p. 4; tabla II, p. 5)

| Ítem | Respuesta | Valor | Evidencia (PDF p. N) |
|---|---|---:|---|
| G1 | Parcial | 0,5 | pp. 1–2: «This study proposes a model-based approach to optimize recovery times and reduce energy use» y cinco contribuciones; no dice qué propiedad comprobable debe demostrar la validación del modelo |
| G2 | Parcial | 0,5 | (1) Kubernetes en varios centros de datos (pp. 2, 5); (2) herramienta Mercury nombrada sin versión, configuración simulada en tabla II (p. 5): falta la versión; (3) 3 CD × 14 nodos, 150 pods (p. 5) |
| G3 | Parcial | 0,5 | Modelo y análisis de sensibilidad descritos con detalle (pp. 2–5, ecs. 1–13, tabla II, variación del 25 %), adecuados para cuantificar con el modelo; no pueden sostener la contribución iv, «empirical evidence supporting specific architectural and operational adjustments» (p. 2), porque el modelo no se contrasta con un sistema |
| G4 | Parcial | 0,5 | La conclusión (p. 6) dice «RT decreasing by 0.85% per additional Pod while electrical consumption remained stable»; el cuerpo (pp. 5–6) da 0,014 h/pod hasta 21 pods y 0,002 h/pod después, «an 85% reduction efficiency», y un aumento de ≈52,62 W por pod (fig. 4a: 10 520 → 13 736 W). Error de cifra que no cambia la conclusión cualitativa (más pods de reserva, menos RT) |
| G5 | No | 0 | pp. 1–6: sin amenazas ni limitaciones; la conclusión (p. 6) solo enumera trabajo futuro |
| G6 | Sí | 1 | Resumen (p. 1) sin cifras; «We identify critical architectural elements and define intervals that yield significant improvements» se corresponde con figs. 3–4 (pp. 5–6) |
| P1 | Sí | 1 | Estructura de la GSPN (fig. 2, p. 4; tabla I, p. 3), ecuaciones de capacidad, guardas y métricas (ecs. 1–12, pp. 3–4), parámetros de entrada (tabla II, p. 5), salidas (RT por MTTA, potencia en estado estacionario) |
| P2 | Parcial | 0,5 | Herramienta de evaluación ejecutada (pp. 5–6) sin contrastar sus salidas con una referencia independiente |
| P3 | No | 0 | pp. 5–6: no se compara con otra herramienta ni modelo; la variación de K es un análisis de configuración |
| P4 | Parcial | 0,5 | Modelo con valores de parámetros y fuentes citadas: «adhering to the system parameters listed in Table II [15–17]» (p. 5) |
| P5 | NA | — | La validación no es un experimento comparativo (análisis de sensibilidad y barrido de K, p. 5) |
| M1 | Parcial | 0,5 | Modelo (ec. 11, p. 4) con valores y fuente (tabla II, p. 5) y alcance (nodos CP y WN, pods y creación de pods); pero llama a la salida del modelo medición: «Electrical consumption is measured in the steady state of the model» (p. 5) sin declarar que es una estimación |
| M2 | No | 0 | El modelo no se declara determinista; no se informan repeticiones ni semillas (pp. 4–6) |
| M3 | No | 0 | No se ejecuta ni simula carga de peticiones (el modelo representa fallos y pods); no se declara que no haya carga (pp. 4–5) |
| M4 | No | 0 | La potencia de nodo (170 W) se cita (tabla II, p. 5) pero no se declara como consumo en reposo ni se justifica como tal |
| M5 | No | 0 | Las cifras son potencia en W (fig. 3b, fig. 4a), pero se presentan como «energy consumption» y «electrical consumption» (título, resumen p. 1, p. 5) sin energía en J o Wh; no hay unidad funcional declarada |
| M6 | No | 0 | Diferencias entre configuraciones (más pods, menos RT, más potencia; pp. 5–6) solo con valores del modelo |
| M7 | No | 0 | pp. 1–6: sin enlace al modelo ni a los datos |

**Rigor (G + tipo):** 0,50 (5 / 10)
**Metrología (M):** 0,07 (0,5 / 7)
**Global:** 0,32 (5,5 / 17) → banda baja

**Observaciones:**
- G3: dudé entre Parcial y Sí. Con Sí, global 6/17 = 0,35, banda baja.
- M1: dudé entre Parcial y Sí («measured in the steady state of the model»). Con Sí, global 6/17 = 0,35, banda baja.
- M2: un GSPN resuelto por análisis numérico suele ser determinista, pero el estudio no lo declara; con NA, global 5,5/16 = 0,34, banda baja.
- M3 y M4: el modelo no tiene carga de peticiones, pero el estudio no lo declara, condición del NA. Con NA en ambos, global 5,5/15 = 0,37, banda baja. M4 con Parcial: 6/17 = 0,35, baja.
- M5: dudé entre No y Parcial (las cifras están rotuladas como potencia). Con Parcial, global 6/17 = 0,35, banda baja.
- G4: la frase «electrical consumption remained stable» admite la lectura «el incremento por pod se mantuvo estable»; con esa lectura la discrepancia es solo de cifra y se puntuó Parcial.
