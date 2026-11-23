# Conciliación de la primera y la segunda evaluación de calidad

Una entrada por discrepancia ítem a ítem de `acuerdo.md` §6. Los autores la resuelven por consenso con el PDF delante (instrumento §6.4) y anotan el valor conciliado (Sí, Parcial, No o NA) y el motivo. La puntuación que se usa en la síntesis es la conciliada donde la hay. Las páginas son las que cita cada ficha en la celda de evidencia; la cita completa está en `evaluaciones/<CLAVE>.md` y `segundaEvaluacion/<CLAVE>.md`.

Algunas discrepancias coinciden con una ambigüedad de aplicación que `reglasDeAplicacion.md` resuelve para todas las fichas (p. ej., P5 en validaciones sin ejecución física). Los autores adoptaron esas reglas el 2026-11-18, antes de conciliar (`reglasDeAplicacion.md` §5); donde una regla decide el ítem, el valor conciliado es el que da la regla.

**Conciliación del 2026-11-18.** Cada entrada se resolvió volviendo al PDF de Zotero (biblioteca de grupo `Tesis-Timbi-Chuqui`), sin dar por buena ninguna de las dos evaluaciones. Las páginas del motivo son del PDF. Cuando el valor conciliado difiere del de la primera evaluación (después de la normalización), la ficha `evaluaciones/<CLAVE>.md` lleva al final una sección «Conciliación del 2026-11-18» con el ítem, los dos valores, el conciliado y el motivo, y la puntuación conciliada; la tabla original de la ficha no se toca. `consolidar.py` aplica esa sección, comprueba que coincide con este archivo y escribe la puntuación definitiva en las columnas `*_def` de `resultados.csv`. El resumen de las 16 entradas y su efecto está al final.

## `2PLYRDJJ`

### 1. `2PLYRDJJ` · P5

- Primera evaluación: **NA** (sin página en la celda)
- Segunda evaluación: **No** (pp. 6–7)
- Valor conciliado: NA
- Motivo: Regla R1. La validación resuelve un ILP con Gurobi 11.0.3 (PDF p. 7) sobre un sistema modelado con valores tomados de mediciones ajenas (Tablas 2–3, PDF p. 6); las «40 runs» de cada grupo son escenarios de carga aleatorios («Each run corresponds to a different random load scenario», PDF p. 6), no corridas en hardware. P5 solo se aplica si la validación es un experimento comparativo, y P2 distingue simulación de experimento. La ficha de la segunda evaluación lleva el mismo cambio en su normalización.

## `57AIHYEQ`

### 2. `57AIHYEQ` · P2

- Primera evaluación: **Parcial** (p. 4)
- Segunda evaluación: **Sí** (pp. 3–4)
- Valor conciliado: Sí
- Motivo: El texto de Sí se cumple: hay una simulación que pone a prueba la propuesta frente a dos líneas base («we compared it against two baseline scenarios: Traditional Cloud and Edge + 5G. The experiments simulated workload deployments using container orchestration with and without carbon-aware scheduling, AI optimization, and edge offloading strategies», PDF p. 4) con resultados numéricos (50,4 % y 30,3 % menos energía, 25 ms, 310 kg CO₂ eq., 99,8 %; Figs. 2–5, PDF p. 4). Parcial es para demostraciones sin resultados medibles. Que la simulación no esté descrita ya lo puntúan G3 (No), P4 (No) y M3 (No); P2 solo pregunta si hay validación con resultados (regla 5).

## `9E5UI9BK`

### 3. `9E5UI9BK` · G4

- Primera evaluación: **No** (pp. 5–6; p. 6)
- Segunda evaluación: **Parcial** (p. 6; pp. 5–6)
- Valor conciliado: No
- Motivo: La contradicción no es solo de cifra (0,85 % frente al 85 %): es de hallazgo. Los resultados dicen que añadir pods de reserva «reduces RT but increases electrical usage» (PDF p. 5) y que el aumento «stabilizes around 52.62 W per Pod» (PDF p. 6; Fig. 4a, de 10 520 a 13 736 W); la conclusión dice «RT decreasing by 0.85% per additional Pod while electrical consumption remained stable» (PDF p. 6). El hallazgo energético de la conclusión es el contrario del de los resultados: columna No de G4 («el cuerpo se contradice en un hallazgo»).

### 4. `9E5UI9BK` · M1

- Primera evaluación: **Sí** (pp. 4–5; p. 5)
- Segunda evaluación: **Parcial** (p. 4; p. 5)
- Valor conciliado: Parcial
- Motivo: Fuente (Ec. 11, PDF p. 4), valores con fuente global (Tabla II, «[15–17]», PDF p. 5) y alcance (nodos de control y de trabajo, pods y creación de pods, PDF p. 4) están. Falta la tercera condición de Sí: ninguna sección trata la cifra como estimación; la única declaración la llama medición («Electrical consumption is measured in the steady state of the model», PDF p. 5). Caso fuera de columna con dos de tres condiciones: Parcial (regla 4), la misma lectura que `SGGNRE7P` («llama measurement a un cálculo»).

### 5. `9E5UI9BK` · M4

- Primera evaluación: **Parcial** (p. 5)
- Segunda evaluación: **No** (p. 5)
- Valor conciliado: No
- Motivo: Regla R3 aplicada a la Tabla II. La Ec. 11 usa ρn y σn como «the average power used by the CP (ρn) and WN (σn) nodes» (PDF p. 4) y la Tabla II les da 170 W (PDF p. 5); el texto no presenta ese valor como reposo ni como potencia estática o de base, sino como potencia media del nodo. Una potencia constante por nodo que el texto no presenta como reposo no es el reposo del modelo (R3), así que no hay reposo declarado: No.

## `DC4ZMY4T`

### 6. `DC4ZMY4T` · G6

- Primera evaluación: **Sí** (p. 1; p. 4; p. 7)
- Segunda evaluación: **Parcial** (p. 1; p. 4; p. 7)
- Valor conciliado: Parcial
- Motivo: El resumen afirma «can lead to 100 times less resource utilisation» (PDF p. 1, repetido en p. 2); el cuerpo da el factor 100 solo para la memoria y en reposo, al comparar las imágenes de Docker: «Redis uses 100 times less memory, 10 times less disk space and 5 times less CPU than Kafka when the systems are idle» (PDF p. 4). Es una discrepancia de valor (100 frente a 10 y 5) que no cambia la conclusión cualitativa; el 8 %, el 15 % y el aumento despreciable en la nube sí están en la Tabla 3 (PDF p. 7). Columna Parcial.

### 7. `DC4ZMY4T` · P3

- Primera evaluación: **Sí** (p. 5)
- Segunda evaluación: **Parcial** (p. 5)
- Valor conciliado: Sí
- Motivo: La línea base es la condición sin la propuesta y está justificada por el objetivo que el método declara: «To measure the impact of Energy and Speed that our framework adds to a DNN-based OD operation […] we compare the framework results against the baseline values of the DDN model execution without our framework» (§4.2, PDF p. 5). Medir lo que añade el marco exige compararlo con el modelo sin el marco; es la misma lectura que se aplicó a las líneas base que aíslan el efecto medido (`G8UK2MG7`, sin trazado frente a con trazado; `KGNC2NVS`, la misma optimización sin el objetivo de potencia). Columna Sí («incluida la condición sin la propuesta»).

## `LPH2JHA6`

### 8. `LPH2JHA6` · G3

- Primera evaluación: **Parcial** (pp. 4–5; p. 3; p. 8)
- Segunda evaluación: **Sí** (pp. 4–5; p. 5)
- Valor conciliado: Parcial
- Motivo: RQ3 es una pregunta de moderación: «we focused on examining how the request frequency moderates the potential impact of different granularity levels on the QAs. We wanted to understand if the impact of one granularity level changes according to the request workload» (PDF p. 3). El análisis de RQ3 es una regresión lineal con siete variables binarias de efectos principales (is_gran_fine, is_gran_medium, is_req_120 … is_req_400, is_train; PDF p. 8, Tabla IX), sin términos de interacción, de modo que no puede responder si el efecto de la granularidad cambia con la carga; el texto no contiene ninguna prueba de interacción. El diseño factorial con repeticiones responde RQ1 y RQ2. Adecuado para parte de las preguntas: Parcial.

### 9. `LPH2JHA6` · M4

- Primera evaluación: **Sí** (p. 5)
- Segunda evaluación: **Parcial** (p. 5)
- Valor conciliado: Parcial
- Motivo: Una sola medida de aislamiento concreta: «we identified and shut down any non-essential processes running on the experiment server» (PDF p. 5). Que el servidor sea del Green Lab, «specifically designed for energy efficiency experiments» (PDF p. 5), describe la infraestructura, no que la máquina estuviera dedicada o reservada al experimento: el texto no lo dice (a diferencia de `PADJYJWH`, que sí declara las máquinas reservadas, PDF p. 10), y se juzga lo informado (regla 2). El reposo se observó sin cifra («we monitored the idle experiment environment for a while», PDF p. 5). Las dos cosas son condiciones de Parcial; ninguna de Sí.

## `NS7ULEKG`

### 10. `NS7ULEKG` · P3

- Primera evaluación: **Sí** (pp. 2, 6)
- Segunda evaluación: **Parcial** (p. 2)
- Valor conciliado: Parcial
- Motivo: Las optimizaciones se comparan con la condición sin ellas («the optimizations are evaluated against their original counterparts», PDF p. 2; «we compare the original data exchange archetypes with their optimized counterparts», PDF p. 6), sin que el texto justifique esa elección como línea base; y la canalización de monitorización, que es la propuesta principal y una herramienta de evaluación, no se compara con otra herramienta (Kepler frente a Scaphandre se discute con literatura, PDF p. 3). Columna Parcial («comparación con la condición sin la propuesta, sin justificarla»).

### 11. `NS7ULEKG` · M1

- Primera evaluación: **Sí** (pp. 2–3; p. 8)
- Segunda evaluación: **Parcial** (p. 3; p. 8)
- Valor conciliado: Parcial
- Motivo: Fuente y tratamiento están: Kepler (PDF p. 3) y su cifra como estimación («validating energy estimates obtained on the deployed pipeline versus actually measured energy consumption at machine level», PDF p. 8). Falta el alcance de la cifra que se informa: Kepler se presenta como herramienta de nivel de contenedor (PDF p. 3), pero las Tablas 2 y 3 dan «Energy (J)» por ejecución de arquetipo (PDF pp. 6–7) sin decir qué contenedores o nodos suma; además, el estudio explica que en VM Kepler estima con modelos preentrenados y en metal desnudo usa contadores (PDF p. 3, Fig. 3) y despliega FABRIC sobre VM (PDF p. 6), sin decir qué modo dio la cifra en el entorno local. Falta el alcance: Parcial.

### 12. `NS7ULEKG` · M5

- Primera evaluación: **Sí** (pp. 6–7)
- Segunda evaluación: **Parcial** (sin página en la celda)
- Valor conciliado: Sí
- Motivo: J y s correctos, y la unidad de trabajo está escrita junto a las cifras: el pie de las Tablas 2 y 3 es «Energy-efficient Compute to Data Archetype execution» y «Energy-efficient Data via TTP Archetype execution», con «Energy (J)» y «Duration (s)» como media y desviación por ejecución (PDF pp. 6–7; p. ej., 7,598 s y 1003,871 J). La unidad funcional no hay que inferirla del método: la da el pie de la tabla que contiene las cifras.

## `PADJYJWH`

### 13. `PADJYJWH` · G4

- Primera evaluación: **Parcial** (pp. 6–9; p. 9; p. 7; p. 6)
- Segunda evaluación: **No** (pp. 6–7; p. 9)
- Valor conciliado: No
- Motivo: La contradicción es de hallazgo, no de cifra. Los resultados dicen que T3 «significantly increases response time when the load was low» (PDF p. 6; +25,9 %, d = 1,679, Tabla III, PDF p. 7), y ese 25,9 % es el máximo que da el resumen (PDF p. 1). La discusión presenta como «Another important result of our study» que T3 «consistently improved both quality attributes for all load levels […] the response time improvement was the largest for low loads» (PDF p. 9): el signo del efecto de T3 en carga baja es el contrario. Que la conclusión general siga en pie con P3 no lo convierte en una cifra: columna No de G4 («el cuerpo se contradice en un hallazgo»), la misma lectura que la entrada 3. Con Parcial la banda sería la misma (alta).

### 14. `PADJYJWH` · M6

- Primera evaluación: **Parcial** (pp. 6–8; p. 1)
- Segunda evaluación: **Sí** (pp. 6–8)
- Valor conciliado: Parcial
- Motivo: Con R4, M6 juzga solo las diferencias de energía del resumen y de la conclusión. Cada diferencia de energía frente a la línea base tiene prueba t con corrección de Holm-Bonferroni y d de Cohen (PDF p. 5; Tablas II–IV, PDF pp. 6–8). Pero el resumen afirma además una diferencia entre diferencias: «Request load moderated the effectiveness of reducing energy consumption» (PDF p. 1), que se apoya en el patrón de significancias por nivel de carga, sin una prueba de interacción (no hay ninguna en el texto). La moderación es una diferencia de energía entre condiciones sin análisis propio: Parcial.

## `QTP7YREF`

### 15. `QTP7YREF` · G3

- Primera evaluación: **Parcial** (p. 2; pp. 3–4)
- Segunda evaluación: **No** (p. 2; pp. 3–4)
- Valor conciliado: No
- Motivo: Es un «vision paper» (PDF p. 1) sin método propio: la propuesta se describe (P1), pero el estudio no declara ningún procedimiento con el que responder a lo que promete, «providing empirical evidence that LLM-driven insights can surpass the “ceiling” of localized code optimizations» (PDF p. 2), y la conclusión afirma que una «initial conceptual validation […] demonstrates the framework’s ability to identify meaningful architectural hotspots» (PDF p. 4) con un caso industrial que sigue «ongoing» y sin datos (PDF p. 3). Columna No («inadecuado […] o no descrito»), la misma lectura que se aplicó a los otros artículos de visión o posición evaluados con el instrumento (`6N7IZBJ6`, incluido, e `IDP3X2UU`, con exclusión propuesta).

## `SGGNRE7P`

### 16. `SGGNRE7P` · G6

- Primera evaluación: **Sí** (p. 1; pp. 4–6; p. 5)
- Segunda evaluación: **Parcial** (p. 1; pp. 4–6)
- Valor conciliado: No
- Motivo: Regla R5. «to demonstrate the effectiveness of DRACeo» (PDF p. 1) es una afirmación de eficacia de un simulador, y el cuerpo solo muestra que ejecuta dos algoritmos y produce métricas, sin contrastar sus salidas con una referencia independiente (PDF pp. 4–6; P2 Parcial en las dos evaluaciones). La afirmación no está en el cuerpo: No. Las dos fichas ya llevan ese valor en su normalización, así que la conciliación no añade ningún cambio.

## Resumen

| # | Clave | Ítem | 1.ª | 2.ª | Conciliado | Cambia la ficha de 1.ª |
|---:|---|---|---|---|---|---|
| 1 | `2PLYRDJJ` | P5 | NA | No | NA | no |
| 2 | `57AIHYEQ` | P2 | Parcial | Sí | Sí | sí |
| 3 | `9E5UI9BK` | G4 | No | Parcial | No | no |
| 4 | `9E5UI9BK` | M1 | Sí | Parcial | Parcial | sí |
| 5 | `9E5UI9BK` | M4 | Parcial | No | No | sí |
| 6 | `DC4ZMY4T` | G6 | Sí | Parcial | Parcial | sí |
| 7 | `DC4ZMY4T` | P3 | Sí | Parcial | Sí | no |
| 8 | `LPH2JHA6` | G3 | Parcial | Sí | Parcial | no |
| 9 | `LPH2JHA6` | M4 | Sí | Parcial | Parcial | sí |
| 10 | `NS7ULEKG` | P3 | Sí | Parcial | Parcial | sí |
| 11 | `NS7ULEKG` | M1 | Sí | Parcial | Parcial | sí |
| 12 | `NS7ULEKG` | M5 | Sí | Parcial | Sí | no |
| 13 | `PADJYJWH` | G4 | Parcial | No | No | sí |
| 14 | `PADJYJWH` | M6 | Parcial | Sí | Parcial | no |
| 15 | `QTP7YREF` | G3 | Parcial | No | No | sí |
| 16 | `SGGNRE7P` | G6 | Sí | Parcial | No (R5) | no (ya en la normalización) |

El valor conciliado coincide con el de la primera evaluación en 6 entradas, con el de la segunda en 9 y con ninguno de los dos en 1 (la 16, por R5). Cambian 9 ítems en 7 fichas de primera evaluación; todos menos uno (`57AIHYEQ` P2) bajan.

**Efecto en las puntuaciones** (global de la primera evaluación normalizada → conciliada):

| Clave | Antes | Conciliada | Banda |
|---|---:|---:|---|
| `57AIHYEQ` | 0,19 (3,5/18) | 0,22 (4,0/18) | baja (sin cambio) |
| `9E5UI9BK` | 0,35 (6,0/17) | 0,29 (5,0/17) | baja (sin cambio) |
| `DC4ZMY4T` | 0,47 (8,5/18) | 0,44 (8,0/18) | baja (sin cambio) |
| `LPH2JHA6` | 0,76 (13,0/17) | 0,74 (12,5/17) | **alta → media** |
| `NS7ULEKG` | 0,58 (10,5/18) | 0,53 (9,5/18) | media (sin cambio) |
| `PADJYJWH` | 0,82 (14,0/17) | 0,79 (13,5/17) | alta (sin cambio) |
| `QTP7YREF` | 0,18 (3,0/17) | 0,15 (2,5/17) | baja (sin cambio) |

`LPH2JHA6` era el único estudio de la muestra que estaba en el borde de banda a la baja (`resumen.md` §3): cada evaluación dio el valor alto en uno de los dos ítems discrepantes (G3 la segunda, M4 la primera), y con los dos conciliados en Parcial queda en 0,735, a medio punto de la banda alta. Su banda es la única de la revisión que cambia con la conciliación.
