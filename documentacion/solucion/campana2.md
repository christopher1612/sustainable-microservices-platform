# Campaña 2: resultados

La captura se hizo según `protocoloCampana2.md`, inscrito y versionado antes de empezar.

- **Datos:**
  - `campana2.json`: todas las ventanas e intentos, los censos y la calibración.
  - `campana2Muestras.jsonl.gz`: las muestras de 1 Hz del anfitrión.
  - `campana2Resultados.json`: el análisis inscrito, con 10 000 réplicas de bootstrap y semilla 20261109.
- **Recálculo sin clúster:** `python3 plataforma/entorno/recalcular_campana2.py` reproduce `campana2Resultados.json` desde `campana2.json` y termina con salida 0.

## 1. Ejecución y validez

- **Horario:** del 2026-11-08 a las 23:45 UTC al 2026-11-09 a las 07:58 UTC (8,2 h). Plan: `plataforma/entorno/campana2/captura.json`.
- **Intentos:** 95 en total; 72 válidos y 23 inválidos. Los 23 inválidos lo son por la regla de memoria (intercambio por encima de la tolerancia): 17 a 20 usuarios y 6 a 10 usuarios. Ninguna otra regla invalidó ventanas.
- **Bloques completos** (dos ventanas A y dos B válidas):
  - 10 usuarios: 8 de 10 (faltan los bloques 2 y 9);
  - 20 usuarios: 5 de 10 (faltan 2, 5, 6, 7 y 9).
- **Ventanas válidas:** las otras reglas se cumplieron con margen:

| Control | Valor |
|---|---|
| Frecuencia media | 2 594–2 600 MHz (referencia 2 530; desvío ≤ 2,8 %) |
| Temperatura máxima | 73 °C |
| `MemAvailable` mínima | 4,0 GiB |
| Copia en espera | ≤ 2,1 % del CPU de la activa |
| Drenaje | ≤ 23,8 s |
| RabbitMQ en reposo | ≤ 0,031 núcleos |
| Errores | 0 en 919 459 viajes (todos los intentos) |
| `orders-db` | pedidos nuevos = HTTP 201 del generador en la copia activa; 0 en la de espera |

## 2. Resultado principal

CPU de `orders` + `user` por pedido, B (R2) − A (original), con el trazado apagado:

| Usuarios | Bloques | A (mediana) | B (mediana) | Hodges–Lehmann | Relativo, IC 95 % | Wilcoxon exacto | p de Holm |
|---|---|---|---|---|---|---|---|
| 10 | 8 | 10,79 ms | 12,53 ms | +1,74 ms [+1,66; +1,78] | **+16,1 % [+15,4 %; +16,5 %]** | p = 0,0078 (8 de 8 positivos) | **0,016** |
| 20 | 5 | 11,07 ms | 12,68 ms | +1,53 ms (sin IC) | +13,8 % | p = 0,125 | 0,125 |

- **10 usuarios:** se rechaza la hipótesis nula. R2 **aumenta** el costo de CPU del par intervenido en un 16 % por pedido. Los 8 bloques dan entre +14,6 % y +16,8 %.
- **20 usuarios:** con 5 bloques, el Wilcoxon exacto no puede bajar de p = 0,0625 aunque todos los bloques den el mismo signo, así que no hay prueba confirmatoria. El protocolo pedía 7 bloques como mínimo, y se perdieron por la regla de memoria. Los bloques 3, 4, 8 y 10 dan entre +13,1 % y +15,3 %. El bloque 1 da −7,7 %, porque su primera ventana A llegó con la JVM de `orders` aún en frío tras el reinicio que exige el cambio de trazado: 6 357 pedidos frente a unos 8 800 en las demás ventanas, y 14,8 ms por pedido. La ventana es válida según las reglas inscritas y se mantiene. Sin ese bloque (lectura de sensibilidad, no inscrita) los 4 restantes son positivos, pero n = 4 tampoco permite probar.

## 3. Descomposición y métricas secundarias (10 usuarios, 8 bloques)

Las medianas de A y B son de las medias por bloque, la unidad del análisis (las de la sección 2 también). Solo la métrica principal tiene prueba confirmatoria con Holm; las p de esta tabla son del Wilcoxon exacto sin corregir y se leen como descriptivas. Con 8 bloques, el IC de Hodges–Lehmann tiene una confianza exacta del 96,1 %.

| Métrica por pedido | A (mediana) | B (mediana) | B − A relativo, IC 95 % | p |
|---|---|---|---|---|
| CPU `orders` | 5,81 ms | 4,65 ms | −19,6 % [−20,7; −18,9] | 0,0078 |
| CPU `user` | 4,98 ms | 7,85 ms | +57,7 % [+57,5; +58,0] | 0,0078 |
| CPU del namespace activo | 52,36 ms | 55,12 ms | +5,2 % [+4,7; +5,5] | 0,0078 |
| CPU `carts` | | | +0,4 % [−0,2; +1,0] | 0,25 |
| CPU `rabbitmq` | | | +1,6 % [+0,6; +2,3] | 0,016 |
| Throttling del namespace | | | −19,8 % [−29,2; −11,2] | 0,0078 |
| RAPL package | 0,419 J | 0,430 J | +2,4 % [+1,2; +3,3] | 0,0078 |
| RAPL dram | 0,0419 J | 0,0433 J | +3,1 % [+1,8; +3,9] | 0,0078 |
| Kepler, par `orders` + `user` | 0,0542 J | 0,0578 J | +6,4 % [+5,3; +7,6] | 0,0078 |
| Kepler, namespace | | | +3,1 % [+1,3; +4,5] | 0,016 |
| Latencia p50 de `POST /orders` | 35,5 ms | 38,0 ms | +7,0 % [+4,9; +8,5] | 0,0078 |
| Latencia p95 de `POST /orders` | 59,8 ms | 58,2 ms | −2,5 % [−3,8; −1,7] | 0,0078 |
| Latencia p50 del viaje | | | +5,2 % [+2,6; +6,8] | 0,0078 |
| Throughput | 43,6 /s | 43,2 /s | −0,8 % [−1,1; −0,4] | 0,0078 |

A 20 usuarios (5 bloques, sin IC ni prueba) las direcciones se repiten:
- CPU de `orders`: −22,3 %;
- CPU de `user`: +56,6 %;
- CPU del namespace: +4,7 %;
- RAPL package: +2,7 %;
- latencia p95 de `POST /orders`: −22,5 % (100 frente a 130 ms);
- throughput: −1,4 %.

## 4. Energía (D10)

- **Calibración:** P = 4,00 W + **3,03 W/núcleo** · núcleos del anfitrión.
  - **Puntos:** 77 en total, de los cuales 72 son ventanas válidas y 5 son de carga sintética: 0, 1, 2, 4 y 6 núcleos sobre un reposo de 1,18 núcleos.
  - **Ajuste:** R² = 0,959.
  - **Linealidad:** el término cuadrático tiene un IC 95 % de [−0,29; +0,40], que incluye 0, y la pendiente local cambia un 1,5 % entre niveles. α se trata como lineal.
- **ΔE modelado por pedido** (α · ΔCPU, bootstrap conjunto de 10 000 réplicas):

| Usuarios | Par `orders` + `user` | Namespace activo |
|---|---|---|
| 10 | **+5,3 mJ [+4,2; +5,9]** | **+8,2 mJ [+6,6; +9,2]** |
| 20 (5 bloques) | +4,6 mJ [+0,5; +5,3] | +7,3 mJ [+1,4; +8,6] |

- **Lectura directa de RAPL a 10 usuarios:** +10,0 mJ por pedido (Hodges–Lehmann, IC [+5,0; +13,8] mJ; +2,4 %).
  - **Relación con lo modelado:** el punto de la lectura directa queda unos 2 mJ por encima del ΔE modelado del namespace, pero los dos IC se solapan. La lectura directa incluye además lo que el modelo por CPU no ve (uncore, memoria y el trabajo del anfitrión fuera de los pods).
  - **Coincidencias:** las dos lecturas tienen el mismo signo, y sus IC excluyen 0.
  - **Corrección (2026-11-09):** una versión anterior de esta sección daba +12 mJ, restando las medianas por ventana (0,433 − 0,421 J), y leía la diferencia con lo modelado como discrepancia. El estimador inscrito es el de Hodges–Lehmann sobre los bloques.
- **Kepler:** coincide en signo con RAPL y con el CPU (+6,4 % en el par). En el piloto, con el proxy original y `user` saturado, había dado el signo opuesto.

## 5. Lectura

Con el trazado apagado, dos copias aisladas en paralelo, bloques pareados y el anfitrión fijado, el efecto de R2 es atribuible y tiene signo y magnitud:

1. **R2 hace lo que promete en el servicio refactorizado.**
   - `orders` gasta un 20 % menos de CPU por pedido.
   - Su throttling baja un 20 %.
   - Con el trazado encendido, `orders` pasa de 450 a 150 llamadas a `user` por cada 150 pedidos (ver la sección 6).
2. **El trabajo se traslada a `user`, y el traslado cuesta más de lo que ahorra.**
   - En esta implementación, la lectura agregada de R2 la sirve un proxy dentro del pod de `user`, que hace tres lecturas HTTP locales al proceso original.
   - Conteo por pedido (`checkout/main.go`, censo del front-end): en A, `/user` atiende 5 peticiones (3 de `orders` y 2 del front-end). En B, `/user` atiende las mismas 5 y el proxy suma 3 entrantes (2 del front-end y 1 agregada de `orders`) y 5 salientes. El pod pasa de atender 5 a 8 peticiones; la proporción (+60 %) es del mismo orden que el +58 % de CPU, pero no lo explica por sí sola, porque el costo por petición del proxy no es el de `/user`.
   - Ese salto adicional hace que `user` gaste un 58 % más.
   - El balance del par es +16 % de CPU por pedido, y el del namespace completo, +5 %.
3. **Energía.**
   - R2 no ahorra energía en esta implementación: añade unos 5 mJ por pedido en el par y unos 8 mJ en el namespace (10 mJ en la lectura directa del procesador).
   - Eso es del 2 al 3 % de la energía del procesador por pedido. El efecto es pequeño, pero medible y con intervalos que excluyen 0.
4. **Latencia.**
   - A 10 usuarios, la mediana sube un 7 % (un salto más) y la cola baja un 2,5 %.
   - A 20 usuarios, la cola baja un 22 %, sin prueba confirmatoria.

La conclusión atribuible es esta: **R2 reduce el acoplamiento y el costo del servicio que se refactoriza, pero, implementado como un proxy sobre el servicio original, desplaza y aumenta el costo total**. El diseño que ahorraría energía es el que sirve la lectura agregada sin el salto local, es decir, leyendo directamente de la base de `user`. En la spec se declaró fuera de alcance, por el riesgo de recompilar las dependencias vendorizadas de `user`. Las cifras de esta campaña acotan cuánto debería ahorrar esa variante respecto del proxy: más de 1,74 ms de CPU por pedido para que el par empate con la referencia, y 2,87 ms (todo el aumento de `user`) para conservar íntegro el ahorro de `orders`. Es una condición necesaria, no un resultado: la variante no se midió. (Una versión anterior decía «más de 2,9 ms … para compensar»; ese es el segundo umbral, no el de empate.)

## 6. Censos con el trazado encendido (D2)

Son 150 pedidos por copia, fuera de la matriz:

| Censo | Copia | HTTP 201 | `user` | `carts` | `payment` | `shipping` | Resultado |
|---|---|---|---|---|---|---|---|
| Inicio | A | 8 | 450 | 150 | 150 | 150 | llamadas correctas; admisión fallida |
| Inicio | B | 150 | — | — | — | — | sin trazas en Jaeger |
| Final | A | 0 | 450 | 150 | 150 | 150 | llamadas correctas; admisión fallida |
| Final | B | 150 | 150 | 150 | 150 | 150 | coincide |

- **Causa:** el plan de captura no incluyó el calentamiento de 120 s con el trazado encendido que el piloto hacía antes del censo. Cambiar el trazado reinicia los servicios Java. La copia A, con la JVM fría y el trazado encendido, no respondió a tiempo a los `POST /orders`, aunque los pedidos se crearon y sus llamadas quedaron registradas. El calentamiento de la copia A después del reinicio también tuvo 284 errores en 2 010 viajes; ese calentamiento no se mide. Es una desviación del plan y no afecta a la matriz, que se midió con las JVM calientes y 0 errores.
- **Censo suplementario:** terminada la captura (2026-11-09, de 08:02 a 08:10 UTC), se repitió el censo con el procedimiento del piloto: trazado encendido, 120 s de calentamiento por copia y luego el censo. Datos: `campana2CensoSuplementario.json`.

| Censo | Copia | HTTP 201 | `user` | `carts` | `payment` | `shipping` | Resultado |
|---|---|---|---|---|---|---|---|
| Suplementario | A | 150 | 450 | 150 | 150 | 150 | coincide |
| Suplementario | B | 150 | 150 | 150 | 150 | 150 | coincide |

  Con el calentamiento, las dos copias admiten los 150 pedidos y reproducen la estructura esperada: R2 reduce las llamadas de `orders` a `user` de 450 a 150. En el calentamiento de A hubo 417 errores en 1 644 viajes durante los primeros segundos tras el reinicio, lo que confirma la causa de los censos fallidos.

## 7. Desviaciones respecto del protocolo

1. **Censos sin calentamiento previo** (sección 6).
2. **Bloques incompletos a 20 usuarios:** solo 5 bloques completos, por debajo del mínimo de 7 previsto, por las invalidaciones de memoria. Ese nivel se informa sin prueba confirmatoria.
3. **Primera ventana del nivel de 20 usuarios en frío:** el bloque 1 se mantiene, como manda el protocolo, y se declara.
4. **Duración:** 8,2 h, más que la estimación de 7,2 h, por las 23 repeticiones. Quedó dentro del tope de 10 h.
