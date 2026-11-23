# Calidad · `SMADXT43` · primera evaluación

**Estudio:** Gazeau y Ledoux, 2026, *Feature Degradation for Frugality: A Case Study of Overleaf Application*
**PDF leído:** adjunto `952FMAH5` (`SMADXT43.pdf`), PDF pp. 1–8 (referencias omitidas), versión preprint (HAL hal-05576157v2, depositada el 30 de abril de 2026; cabecera de PDF p. 1). No es la versión del editor (ICSA-C 2026, doi:10.1109/ICSA-C68850.2026.00063)
**Tipo:** E, porque el resultado principal compara el modo de compilación completo y el rápido con la misma carga y el mismo entorno, en tres clústeres y tres niveles de carga (control experimental); la etiqueta «case study» no decide el tipo y el modo rápido es una función existente de Overleaf, no un artefacto propio
**Bloque M:** aplica (energía por servicio con Kepler y potencia de máquina con vatímetros)

| Ítem | Respuesta | Valor | Evidencia (PDF p. N) |
|---|---|---:|---|
| G1 | Sí | 1 | «to evaluate whether its “fast mode” could effectively reduce the application’s energy consumption» (PDF p. 2) y «to empirically determine whether enabling the fast compilation mode in Overleaf reduces the overall energy consumption» (PDF p. 6) |
| G2 | Sí | 1 | (1) Overleaf Community 5.3.2 con 12 servicios (PDF p. 4); (2) clústeres Taurus, Nova y Neowise de Grid’5000 con su hardware (Tabla I), Debian 11.11, K3s v1.33.5, Kepler v0.11.3 (PDF p. 4); (3) 40 usuarios en el perfilado y 80, 140 o 500 en la comparación (PDF pp. 4, 6) |
| G3 | Parcial | 0,5 | Diseño adecuado a las dos preguntas (perfilado por servicio, 10 corridas; comparación de modos con pruebas t, PDF pp. 4–6), pero no se puede repetir con lo impreso: no se dice cuántas corridas tiene el segundo experimento («Following the procedure of the first experiment», PDF p. 6) ni cómo se obtiene la energía por petición a partir de la potencia de las máquinas |
| G4 | Sí | 1 | El 90 % sale de la Fig. 2 (CLSI ≈ 60 Wh, web ≈ 2 Wh, el resto < 1 Wh, PDF p. 5); el 4–15 % por petición, de la Fig. 5 (PDF p. 6); el aumento de compilaciones (4–29 %) y la energía total, del texto y la Fig. 6 (PDF pp. 7–8). El llamamiento a la frugalidad se presenta como argumento, no como hallazgo |
| G5 | Sí | 1 | §VII: carga sintética, variedad de documentos y de hardware (validez externa) y limitaciones de Kepler (constructo) (PDF pp. 7–8) |
| G6 | Sí | 1 | «approximately 90%» y «by 4% to 15%» (resumen, PDF p. 2) = PDF pp. 5–7 |
| E1 | Sí | 1 | VI: modo de compilación (completo, rápido), clúster (3) y carga (80, 140, 500 usuarios); VD: energía por petición y energía total en 30 min (PDF pp. 6–8) |
| E2 | Sí | 1 | El modo estándar («standard (full) mode») es la referencia frente a la que se mide el ahorro (PDF pp. 6–7) |
| E3 | Sí | 1 | Calentamiento de 8 min y enfriamiento de 5 min por corrida (PDF pp. 4, 6); generador de carga en una máquina dedicada fuera del clúster (PDF pp. 4–5) |
| E4 | Sí | 1 | Overleaf Community Version 5.3.2 (PDF p. 4), elegido por ser de grado industrial, de microservicios y de código abierto (PDF pp. 2–3) |
| M1 | Parcial | 0,5 | Kepler v0.11.3 por servicio, tratado como estimación (PDF pp. 4, 8), y vatímetros Adecwatts Multivoies 1 y 2 con precisión de 0,1 W y muestreo de 50–100 Hz, tratados como medición (PDF p. 6); no se dice qué máquinas cubren los vatímetros en el segundo experimento |
| M2 | Parcial | 0,5 | Diagramas de caja por clúster y carga (Fig. 5, PDF p. 6) y por servicio (Fig. 2, PDF p. 5) con 10 corridas en el perfilado (PDF p. 4); en la comparación de modos no se dice cuántas corridas hay |
| M3 | Sí | 1 | Locust con 40 usuarios, ocho tareas equilibradas, espera aleatoria de 0,5–2 s y 60 min de carga (PDF p. 4); en la comparación, 80, 140 o 500 usuarios concurrentes y 30 min por modo (PDF p. 6) |
| M4 | Parcial | 0,5 | En el perfilado, un nodo dedicado solo a Overleaf con la monitorización en el maestro y el generador de carga fuera del clúster (PDF p. 4); en la comparación con vatímetros no se describe el aislamiento de las máquinas medidas ni se mide el reposo (PDF pp. 5–6) |
| M5 | Sí | 1 | Wh (Fig. 2) y energía por petición de compilación escrita junto a las cifras (resumen y Fig. 5, PDF pp. 2, 6) |
| M6 | Parcial | 0,5 | Pruebas t de Student entre modos por clúster y carga (PDF p. 6), sin tamaño de efecto |
| M7 | Sí | 1 | `https://doi.org/10.5281/zenodo.19219385` con el Overleaf modificado y el código experimental (PDF p. 4) |

**Rigor (G + tipo):** 0,95 (9,5 / 10)
**Metrología (M):** 0,71 (5,0 / 7)
**Global:** 0,85 (14,5 / 17) → banda alta

**Observaciones:**

- Tipo: si los conciliadores no aceptan que el segundo experimento tenga repeticiones (no se dicen), el estudio sería C. Se asigna E porque la frase «Following the procedure of the first experiment» remite a un procedimiento con 10 corridas y la Fig. 5 muestra distribuciones por condición.
- M1, M2 y M4 (valor menor Parcial; alternativos Sí): con las tres en Sí, global 16,0/17 = 0,94 → alta. La banda no cambia con ninguna alternativa.
- El «rebound effect» del estudio surge de una carga en la que los usuarios compilan tanto como pueden; los autores lo llaman «worst-case scenario» (PDF p. 7). Se anota para la síntesis.
