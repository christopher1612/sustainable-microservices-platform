# V2: precisión por resultado

Recuento de 07 §7.2 sobre las campañas del alcance (S2–S5, B2 y B3; B4 y B5 quedaron fuera del alcance el 2026-11-17).
Se responde una pregunta: de los candidatos que el motor emite y que recibieron tratamiento, ¿cuántos mejoran la métrica principal más
allá del margen de su protocolo, sin empeorar la latencia de cola?

- **Métrica principal:** tiempo de CPU del espacio de nombres por unidad funcional, efecto Hodges–Lehmann con su intervalo al 95 %
  tal como lo da cada informe.
- **Margen:** el de equivalencia del CPU por unidad funcional que inscribe cada protocolo:
  - ±0,5 % en S3 (H1);
  - ±2 % en S2, S5, B2 y B3 (controles negativos);
  - S4 no inscribe ninguno, y se exige el intervalo por debajo de cero.
- **Cuándo mejora:** cuando el intervalo entero queda por debajo de −margen; una estimación puntual más allá del margen no basta.
- **Latencia:** no inferioridad de la p95 del viaje con margen +5 %, la de cada protocolo.

Con siete casos se informa cada uno y el recuento, no una tasa con pretensión de generalidad.

## 1. Candidatos emitidos y tratados

| Caso | Campaña | Regla y alcance | Estado antes de tratar | Efecto en el CPU del espacio de nombres [IC 95 %] | Margen | Latencia p95 | ¿Mejora? |
|---|---|---|---|---|---|---|---|
| 1 | S2 | R2, `POST /orders`, `orders → user` (agregación sola) | `emitida` (m̃ = 3) | −4,73 % [−4,90; −4,59] | ±2 % | no inferior | **sí** |
| 2 | S3 | R4, `orders → user`, relleno de 4 KiB | `emitida` | −0,29 % [−0,49; +0,003] | ±0,5 % | no inferior | no |
| 3 | S3 | R4, ídem, 16 KiB | `emitida` | −0,53 % [−0,72; −0,31] | ±0,5 % | no inferior | no (frontera) |
| 4 | S3 | R4, ídem, 64 KiB | `emitida` | −1,63 % [−1,85; −1,46] | ±0,5 % | no inferior | **sí** |
| 5 | S4 | R3, caso construido, sondeo de 1 Hz → aviso | `emitida` (V1, sondeo de 1 s) | reposo −0,57 % [−2,14; +1,27]; con carga +1,88 % [+1,76; +1,99] | — | — | no |
| 6 | S5 | R5, las dos lecturas de `front-end → catalogue` | `emitida` con la tolerancia de 60 s que declaró S5; `abstenida` sin ella | −9,35 % [−9,51; −9,18] | ±2 % | −14,4 % | **sí** |
| 7 | B2 | R2, las cuatro sobre `u → productcatalogservice`, tratadas juntas | `emitida` | −14,79 % [−15,07; −14,57] | ±2 % | −12,6 % | **sí** |

**Recuento: 4 de 7 casos mejoran más allá del margen sin empeorar la latencia.**

- **R2:** 2 de 2.
- **R5:** 1 de 1, con la tolerancia declarada.
- **R4:**
  - 1 de 3, con el mayor relleno;
  - 16 KiB queda en la frontera: la estimación supera el margen y el intervalo no;
  - con 4 KiB el efecto no se distingue de cero, aunque el motor ya emite R4 (`β_min` = 1 448 B).
- **R3:** 0 de 1.
  - **En reposo:** el aviso no se distingue de un sondeo por segundo en el espacio de nombres, aunque reduce a menos de la mitad el CPU del par.
  - **Con carga:** cuesta más que el sondeo, como anticipaba el protocolo, porque los cambios superan el punto de cruce (0,47 por segundo).

**Fuentes:** `s2.md` §3–§5, `s3.md` §3, `s4.md`, `s5.md` §3, `b2.md` §3 y §5. Los efectos son los de la tesis (capítulo 5, tablas de cada campaña).

**Lectura:**
- **Lo que falla, falla en la magnitud, no en la detección.** Los candidatos que no mejoran son:
  - R4 con dosis pequeñas, donde `β_min` deja emitir una dosis cuyo ahorro esta campaña no resuelve;
  - R3 con una frecuencia de cambios por encima de su cruce, un compromiso que la ficha de R3 declara.
- **En ningún caso el tratamiento de un candidato emitido empeoró el CPU del espacio de nombres en reposo ni la latencia.**
- **La correlación de rangos entre `W` y el efecto** (exploratoria en 07 §7.2) no se calcula. Los siete casos vienen de cinco
  campañas con unidades funcionales, sistemas y niveles distintos, y la prioridad se abstiene en las campañas sin tres ventanas de
  diagnóstico.

## 2. Tratamientos sin emisión (aparte; no cuentan para la precisión)

| Campaña | Tratamiento | Estado del motor | Efecto [IC 95 %] | Lectura |
|---|---|---|---|---|
| S3 | R4, relleno de 0 KiB (la carga útil real) | `no_emitida` (β = 389 B < `β_min`) | −0,009 % [IC 90 %: −0,158; +0,143], equivalente con ±0,5 % | La no emisión es correcta: no hay efecto que perder. |
| B2 | Divisas en proceso, con `currencyservice` desplegado (parte dinámica de R1) | R1 `abstenida` (sin saturación observada ni evidencia operacional) | −25,53 % [−25,81; −25,26] | Efecto real que el motor no emite mientras falte la declaración. |
| B3 | R1 como biblioteca, `currencyservice` retirado | R1 `abstenida` (ídem) | con carga −25,62 % [−26,05; −25,16]; en reposo −2,49 % [−5,11; +0,83]; memoria en reposo −8,17 % | Ídem; en reposo, el ahorro de CPU no supera el margen y el de memoria sí. |

Los dos mayores efectos de la evaluación están en tratamientos que el motor no emitió. No es un fallo de detección: sobre esas aristas
R1 se abstiene, como define el catálogo, porque no se observa saturación y nadie declara la evidencia operacional que la sustituye
(requisitos `saturacion_no_observada` y `evidencia_operacional` en B1). Lo que el recuento muestra es el precio de esa prudencia: mientras falten las declaraciones, el catálogo se
pierde el efecto de R1, y también el de R5 sin la tolerancia declarada (caso 6).
