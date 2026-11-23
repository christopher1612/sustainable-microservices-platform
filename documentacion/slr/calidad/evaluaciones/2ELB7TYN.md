# Calidad · `2ELB7TYN` · primera evaluación

**Estudio:** Alvarez Valera, Dalmau, Roose, Larracoechea y Herzog (2022), *PISCO: A smart simulator to deploy energy saving methods in microservices based networks*, 18th International Conference on Intelligent Environments (IE).
**PDF leído:** adjunto `5UENBJDG` (`2ELB7TYN.pdf`), PDF pp. 1–5 (p. 1 = portada HAL; cuerpo pp. 2–5), versión preprint (copia HAL `hal-03778726v1`; la portada cita el DOI de la sede, el cuerpo no lleva aviso editorial).
**Tipo:** P, porque el aporte principal es un simulador propio (PISCO) y la validación es una demostración con un algoritmo ingenuo, no una comparación con control experimental.
**Bloque M:** aplica: el simulador calcula potencia y energía con una fórmula de potencia (`P = CV²F`, PDF p. 4) e informa cifras propias (97,8 W; 0,0036 kWh, PDF p. 5).

| Ítem | Respuesta | Valor | Evidencia (PDF p. N) |
|---|---|---:|---|
| G1 | Parcial | 0,5 | PDF p. 2: «we present PISCO: A simulator that allows facing this challenge»; PDF p. 4: «The objective here, is to validate that we can deploy any type of energy saving scheduling approach and then, perform its analysis in terms of QoS». Objetivo de herramienta que permite X, sin propiedad comprobable que la validación deba demostrar. |
| G2 | Parcial | 0,5 | (1) Dominio: microservicios sobre dispositivos heterogéneos (PDF p. 3). (3) Escala: 5 dispositivos y 4 microservicios con sus demandas (PDF pp. 4–5). (2) Entorno: no se da versión del simulador ni el equipo en que corre; la configuración simulada solo en parte (capacidades de los dispositivos en la Fig. 1, sin valores de C, V, F). Falta un elemento. |
| G3 | Parcial | 0,5 | PDF pp. 4–5: una ejecución de un algoritmo descentralizado ingenuo con umbral «arbitrarily threshold» no especificado; sin valores de C, V, F ni de la heurística de QoS por defecto. Adecuado para mostrar que la herramienta ejecuta un algoritmo, pero no repetible con lo impreso. |
| G4 | Parcial | 0,5 | Las cifras del ensayo (43,8 s, 148 movimientos, 7400 MB, 0,0036 kWh, PDF p. 5) salen del cuerpo. La conclusión «capable of deploying and managing any type of network» (PDF p. 5) se apoya solo en argumentación; la «inverse relation between QoS and energy consumption» (PDF p. 5) sale de una única corrida. |
| G5 | No | 0 | Resultados y conclusiones (PDF pp. 4–5): no se discuten amenazas ni limitaciones; solo trabajo futuro («we are improving the scalability of PISCO», PDF p. 5), que no cuenta. |
| G6 | Parcial | 0,5 | El resumen promete «calculation of energy saved» y «to demonstrate the effectiveness of PISCO» (PDF p. 2). El cuerpo muestra una ejecución con consumo, no ahorro (PDF p. 5). La eficacia se reduce a que la herramienta ejecuta un algoritmo. |
| P1 | Sí | 1 | PDF pp. 3–4: entidades (dispositivo, microservicio, conexión, aplicación, centro de operaciones), entradas (CPU en GHz, RAM en MB, red en Mb/s, disco en MB/s, batería), salidas (tiempo, operaciones, datos, energía, carga; PDF p. 4, punto 12) y supuestos («RAM consumption is independent of its load»; «assuming that M is the only current process», PDF p. 4). |
| P2 | Parcial | 0,5 | PDF pp. 4–5: herramienta de evaluación (simulador) ejecutada en un escenario, sin contrastar sus salidas con una referencia independiente. |
| P3 | No | 0 | PDF pp. 4–5: no compara con otro simulador ni con otra herramienta. |
| P4 | No | 0 | PDF p. 4: se cita la ecuación `P = CV²F` [10], pero no se informan los valores de C, V y F usados; el umbral es «arbitrarily» (PDF p. 5). |
| P5 | NA | — | La validación no es un experimento comparativo (una sola configuración del algoritmo). |
| M1 | Parcial | 0,5 | PDF p. 4: modelo `P = CV²F` con fuente citada [10] y alcance por dispositivo y por microservicio, pero sin valores de los parámetros. |
| M2 | No | 0 | PDF p. 5: una sola ejecución («this approach has no end»); no se declara determinista ni se informan semillas. |
| M3 | Parcial | 0,5 | PDF p. 5: carga simulada con las demandas de cada microservicio ([CPU, RAM, red, disco, tamaño]) y duración 43,8 s; sin generador ni perfil temporal de peticiones. |
| M4 | No | 0 | PDF p. 4: el modelo no declara consumo en reposo; solo que la RAM no depende de la carga. |
| M5 | Parcial | 0,5 | PDF p. 5: energía en kWh (0,0036 kWh por la búsqueda de la solución; 0,000016 kWh para D4) y potencia en W, pero la potencia se presenta como «lowest possible consumption (i.e. 97,8 watts)»; la unidad funcional se infiere de la ejecución. |
| M6 | No | 0 | PDF p. 5: la relación inversa QoS–consumo y el despliegue «ideal» se apoyan solo en valores de una corrida. |
| M7 | No | 0 | PDF p. 5: solo un vídeo de demostración (`https://youtu.be/ihb4qrex5Is`); no hay enlace a código ni a datos. |

**Rigor (G + tipo):** 0,40 (4,0 / 10)
**Metrología (M):** 0,21 (1,5 / 7)
**Global:** 0,32 (5,5 / 17) → banda baja

**Observaciones:**
- Elegibilidad: propuesto como duplicado (CE7) de `SGGNRE7P` (DRACeo). El texto del ensayo es idéntico al de DRACeo (PDF de `SGGNRE7P`, pp. 4–5) y DRACeo es el informe más completo. Si los autores confirman el duplicado, esta ficha no entra en la síntesis; se conserva como registro.
- Versión: la copia HAL lleva el DOI de la sede en la portada (§6.5 diría «publicada») y cabecera de repositorio (§6.5 diría «preprint»). Se anota preprint porque el cuerpo no lleva aviso editorial; no cambia la puntuación.
- G6: duda entre Parcial y Sí; se elige Parcial (regla 3). Con Sí, global 0,35 (6,0 / 17), banda baja.
- M5: duda entre Parcial y Sí (el kWh lleva su unidad de trabajo; el «consumption» en vatios es ambiguo); se elige Parcial. Con Sí, global 0,35, banda baja.
- M6: duda entre No y NA (si la comparación inicial/final del despliegue no se toma como diferencia entre condiciones); se elige No. Con NA, global 0,34 (5,5 / 16), banda baja.
- M7: un vídeo de demostración no es código, datos ni paquete de replicación.

## Normalización del 2026-11-14

Sección añadida después de la evaluación, al normalizar la aplicación del instrumento entre lotes (`../reglasDeAplicacion.md`). La tabla de ítems de arriba y su puntuación son el resultado original y no se modifican; aquí se da el resultado normalizado. Se informan siempre los dos.

| Ítem | Original | Normalizado | Regla | Evidencia o motivo |
|---|---|---|---|---|
| G6 | Parcial | No | R5 | «to demonstrate the effectiveness of PISCO» (PDF p. 2) es una afirmación de eficacia de un simulador; el cuerpo muestra una ejecución sin contrastar sus salidas con una referencia (PDF p. 5) |

**Rigor normalizado:** 0,35 (3,5 / 10)
**Metrología normalizada:** 0,21 (1,5 / 7)
**Global normalizado:** 0,29 (5,0 / 17) → banda baja (original: 0,32, banda baja)
