# Campaña 3: resultados

La captura se hizo según `protocoloCampana3.md`, inscrito y versionado antes de empezar. Compara la referencia (A) con R2 realizado de forma nativa en el binario `/user` (B), con intercambio de copias a mitad de los bloques de cada nivel.

- **Datos:**
  - `campana3.json`: todas las ventanas e intentos, los censos, la equivalencia, el intercambio y la calibración.
  - `campana3Muestras.jsonl.gz`: las muestras de 1 Hz del anfitrión.
  - `campana3Resultados.json`: el análisis inscrito, con 10 000 réplicas de bootstrap y semilla 20261112, más la sensibilidad no inscrita de la sección 3.
- **Recálculo sin clúster:** `python3 plataforma/entorno/recalcular_campana3.py` reproduce `campana3Resultados.json` desde `campana3.json` y termina con salida 0.

## 1. Ejecución y validez

- **Horario:** 2026-11-10, de 03:38 a 13:17 UTC (9,6 h), dentro del tope de 10 h. Plan: `plataforma/entorno/campana3/captura.json`.
- **Intercambio:** se aplicó a las 08:19 UTC, tras el bloque 5 de los dos niveles. Siguieron 900 s de calentamiento por copia (0 errores en 36 043 y 36 880 viajes), y los bloques 6 a 10 empezaron a las 08:54.
- **Intentos:** 99 en total; 69 válidos y 30 inválidos. Los 30 inválidos lo son por la regla de memoria (intercambio por encima de la tolerancia): 12 a 10 usuarios y 18 a 20 usuarios. Ninguna otra regla invalidó ventanas.
- **Ventanas perdidas** (inválidas también en su repetición): 11 de 80, 4 a 10 usuarios y 7 a 20 usuarios.
- **Bloques completos** (dos ventanas A y dos B válidas):
  - 10 usuarios: 7 de 10 (faltan los bloques 3, 6 y 7); quedan fuera del contraste 8 ventanas válidas de esos bloques;
  - 20 usuarios: 7 de 10 (faltan 3, 6 y 7); quedan fuera 5 ventanas válidas.

  Los bloques perdidos coinciden en número porque los dos niveles se intercalan en el tiempo (L20-b3 sigue a L10-b3), y la presión de memoria del anfitrión llega por episodios.
- **Ventanas válidas:** las otras reglas se cumplieron con margen:

| Control | Valor |
|---|---|
| Frecuencia media | 2 595–2 600 MHz (referencia 2 530; desvío ≤ 2,8 %) |
| Temperatura máxima | 70 °C |
| `MemAvailable` mínima | 4,2 GiB |
| Copia en espera | ≤ 2,0 % del CPU de la activa |
| Drenaje | ≤ 26,0 s |
| RabbitMQ en reposo | ≤ 0,035 núcleos |
| Errores | 0 en 970 291 viajes (todos los intentos) |
| `orders-db` | pedidos nuevos = HTTP 201 del generador en la copia activa; 0 en la de espera |
| Reinicios y pods ausentes | ninguno |

## 2. Resultado principal

CPU de `orders` + `user` por pedido, B (R2 nativo) − A (referencia), con el trazado apagado:

| Usuarios | Bloques | A (mediana) | B (mediana) | Hodges–Lehmann | Relativo, IC 95 % | Wilcoxon exacto | p de Holm |
|---|---|---|---|---|---|---|---|
| 10 | 7 | 10,78 ms | 8,77 ms | −2,06 ms [−2,14; −1,99] | **−19,1 % [−19,8 %; −18,5 %]** | p = 0,016 (7 de 7 negativos) | **0,031** |
| 20 | 7 | 11,03 ms | 8,98 ms | −2,07 ms [−2,16; −1,97] | **−18,8 % [−19,6 %; −17,9 %]** | p = 0,016 (7 de 7 negativos) | **0,031** |

- **Los dos niveles rechazan la hipótesis nula** con Holm. R2 nativo **reduce** el CPU del par intervenido en un 19 % por pedido. Con 7 bloques, p = 0,016 es el mínimo que admite el Wilcoxon exacto bilateral, y el IC de Hodges–Lehmann tiene una confianza exacta del 95,3 %.
- **Dispersión entre bloques:** de −19,5 % a −18,3 % a 10 usuarios, y de −19,2 % a −17,7 % a 20 usuarios.
- **Predicción inscrita:** se cumple en signo («B reduce el CPU del par»). La prueba era bilateral.

### Efecto de copia (intercambio)

Mediana de la diferencia del par en cada fase. Es descriptivo y no entra en la prueba:

| Usuarios | Fase inicial (B en `ss-b`) | Tras el intercambio (B en `ss-a`) | Efecto de copia c | c / efecto |
|---|---|---|---|---|
| 10 | −19,4 % (4 bloques) | −18,6 % (3 bloques) | −0,05 ms | 2,6 % |
| 20 | −19,1 % (4 bloques) | −17,9 % (3 bloques) | −0,08 ms | 3,6 % |

El efecto se mantiene con las imágenes en cualquiera de las dos copias. La asimetría entre copias es del orden del 3 % del efecto, menor que la dispersión entre bloques.

## 3. Sensibilidad a las ventanas perdidas (no inscrita)

B perdió más ventanas que A por la regla de memoria. Este análisis no estaba inscrito: se agregó al ver los datos, para descartar que la regla sesgue el contraste. Está en `campana3Resultados.json` bajo la clave `sensitivity`, con la marca `"inscribed": false`.

- **Invalidación por brazo:**
  - intentos inválidos: A 10 de 47, B 20 de 52 (Fisher exacto bilateral, p = 0,081);
  - ventanas perdidas: A 3 de 40, B 8 de 40 (p = 0,19).
  
  La diferencia no es significativa, pero apunta en un sentido. La regla mide la paginación del anfitrión entero, no la de un pod.
- **Contraste con todos los bloques:** si se toma como válido el último intento de cada ventana, entran los 10 bloques de cada nivel:
  - 10 usuarios: −18,7 % [−19,3; −18,1], 10 de 10 negativos, p = 0,002;
  - 20 usuarios: −18,5 % [−19,2; −17,7], 10 de 10 negativos, p = 0,002.
- **Valores de las ventanas perdidas:** su CPU del par por pedido es el mismo que el de las válidas de su brazo (B: 8,86 frente a 8,77 ms a 10 usuarios y 8,99 frente a 9,02 ms a 20; A: 11,02 frente a 11,03 ms a 20).

Las ventanas que descarta la regla no cambian el resultado: el efecto con todos los bloques difiere del inscrito en menos de medio punto porcentual.

## 4. Descomposición y métricas secundarias

Las medianas de A y B son de las medias por bloque, la unidad del análisis. Solo la métrica principal tiene prueba confirmatoria con Holm. Las p de esta tabla son del Wilcoxon exacto sin corregir y se leen como descriptivas. Con 7 bloques, p = 0,016 es el mínimo posible.

| Métrica por pedido | A (mediana) | B (mediana) | B − A a 10 usuarios, IC 95 % | p | B − A a 20 usuarios, IC 95 % | p |
|---|---|---|---|---|---|---|
| CPU `orders` | 5,81 ms | 4,51 ms | −23,2 % [−24,6; −21,8] | 0,016 | −22,8 % [−24,4; −20,9] | 0,016 |
| CPU `user` | 4,98 ms | 4,26 ms | −14,3 % [−14,5; −14,1] | 0,016 | −14,2 % [−14,5; −13,8] | 0,016 |
| CPU `user-db` | 1,96 ms | 1,69 ms | −13,8 % [−14,3; −13,5] | 0,016 | −13,6 % [−14,2; −13,1] | 0,016 |
| CPU `front-end` | 21,10 ms | 20,96 ms | −0,6 % [−1,5; +0,3] | 0,30 | −0,5 % [−1,3; −0,03] | 0,047 |
| CPU del namespace activo | 52,20 ms | 49,60 ms | −5,1 % [−5,2; −4,9] | 0,016 | −5,1 % [−5,4; −4,9] | 0,016 |
| CPU `carts` | | | −1,5 % [−3,2; +0,4] | 0,22 | −1,5 % [−3,9; +1,3] | 0,22 |
| CPU `rabbitmq` | | | −1,2 % [−1,8; +0,2] | 0,11 | −1,5 % [−3,0; −0,2] | 0,016 |
| Throttling del namespace | | | −34,6 % [−49,6; −19,7] | 0,016 | −32,3 % [−68,2; −20,7] | 0,016 |
| RAPL package | 0,425 J | 0,416 J | −2,1 % [−2,5; −1,7] | 0,016 | −2,2 % [−2,9; −1,7] | 0,016 |
| RAPL dram | 0,0417 J | 0,0408 J | −2,3 % [−2,9; −1,9] | 0,016 | −2,6 % [−3,2; −2,1] | 0,016 |
| Kepler, par `orders` + `user` | 0,0549 J | 0,0441 J | −19,7 % [−21,2; −18,6] | 0,016 | −19,5 % [−20,8; −18,4] | 0,016 |
| Kepler, namespace | | | −6,2 % [−7,0; −5,1] | 0,016 | −6,0 % [−6,7; −5,2] | 0,016 |
| Latencia p50 de `POST /orders` | 35,5 ms | 34,0 ms | −3,5 % [−5,6; −0,7] | 0,047 | −3,4 % [−5,4; −1,8] | 0,016 |
| Latencia p95 de `POST /orders` | 58,0 ms | 54,0 ms | −6,7 % [−9,1; −4,7] | 0,016 | −10,3 % [−27,7; −5,4] | 0,016 |
| Latencia p50 del viaje | | | −1,1 % [−4,4; +3,3] | 0,69 | −2,8 % [−4,7; −1,1] | 0,016 |
| Throughput | 43,6 /s | 44,0 /s | +0,9 % [+0,2; +1,4] | 0,047 | +0,7 % [+0,1; +1,4] | 0,031 |

Las medianas de A y B de la tabla son las de 10 usuarios. A 20 usuarios, la latencia p95 de `POST /orders` pasa de 107,5 a 97,0 ms.

### Mecanismo: consultas a `user-db` por pedido

Terminada la captura (13:20–13:35 UTC, fuera de la matriz), se activó el perfilador de Mongo (nivel 2) en las dos `user-db` durante un calentamiento de 120 s por copia, con 10 usuarios y el trazado apagado. Es un diagnóstico y no se mide energía.

| Colección | A (referencia), lecturas por viaje | B (R2 nativo), lecturas por viaje | B − A |
|---|---|---|---|
| `customers` | 4,30 | 4,21 | −0,09 |
| `addresses` | 5,16 | 4,21 | −0,95 |
| `cards` | 5,16 | 4,21 | −0,95 |
| Total | 14,63 | 12,63 | −2,00 (−13,7 %) |

- **Causa en el código de upstream** (`user` 0.4.7):
  - `GET /customers/{id}` (`api/endpoints.go`, `MakeUserGetEndpoint`) llama a `db.GetUserAttributes`, que lee todas las direcciones y todas las tarjetas del cliente con dos consultas `$in` (`db/mongodb/mongodb.go`).
  - Por eso, en A, las tres lecturas de `orders` (cliente, dirección y tarjeta) hacen cinco consultas: cliente, direcciones del cliente, tarjetas del cliente, dirección y tarjeta.
  - En B, el endpoint nativo hace tres: cliente, dirección y tarjeta por ID.
- **Conteo HTTP en `user`:** en A atiende 5 peticiones por pedido (3 de `orders` y 2 del front-end); en B atiende 3 (1 agregada de `orders` y 2 del front-end).
  *Nota de corrección (2026-11-16, S1, `s1.md`):* el front-end hace 4 peticiones a `user` por pedido, no 2. Los tres censos de S1 contaron 7 peticiones por pedido en la referencia (4 del front-end y 3 de `orders`) por tres vías independientes: spans cliente, spans servidor y `/metrics` de `user`. Con R2 son 5 (4 y 1): «5 → 3 (−40 %)» se lee «7 → 5 (−29 %)». La conclusión de la campaña no cambia: el contraste y su resultado no dependen de esa cuenta.
- **Proporciones:** el −13,7 % de consultas totales coincide con el −13,8 % de CPU de `user-db`. El −14 % de CPU de `user` es menor que la reducción de peticiones (−40 %), porque el costo fijo por petición es solo una parte del CPU de `user`.

## 5. Energía

- **Calibración:** P = 4,26 W + **3,08 W/núcleo** · núcleos del anfitrión.
  - **Puntos:** 74 en total: 69 ventanas válidas y 5 de carga sintética (0, 1, 2, 4 y 6 núcleos).
  - **Ajuste:** R² = 0,956.
  - **Linealidad:** el término cuadrático tiene un IC 95 % de [−0,31; +0,67], que incluye 0, y la pendiente local cambia un 2,1 % entre niveles. α se trata como lineal.
- **ΔE modelado por pedido** (α · ΔCPU, bootstrap conjunto de 10 000 réplicas):

| Usuarios | Par `orders` + `user` | Namespace activo |
|---|---|---|
| 10 | **−6,3 mJ [−7,2; −4,9]** | **−8,2 mJ [−9,3; −6,4]** |
| 20 | **−6,4 mJ [−7,2; −5,0]** | **−8,1 mJ [−9,3; −6,3]** |

- **Lectura directa de RAPL** (Hodges–Lehmann sobre los bloques):
  - 10 usuarios: −9,0 mJ por pedido [−10,8; −7,3] (−2,1 %);
  - 20 usuarios: −8,8 mJ [−11,5; −6,7] (−2,2 %).
  
  El punto de la lectura directa queda menos de 1 mJ por debajo del ΔE modelado del namespace, y los IC se solapan. Las dos lecturas tienen el mismo signo, y sus IC excluyen 0.
- **Kepler:** coincide en signo y orden con el CPU (−19,7 % en el par).

## 6. Censos y equivalencia funcional

**Censos con el trazado encendido.** Son 150 pedidos por copia, fuera de la matriz, cada uno precedido de 120 s de calentamiento con el trazado encendido:

| Censo | Brazo (copia) | HTTP 201 | `user` | `carts` | `payment` | `shipping` | Resultado |
|---|---|---|---|---|---|---|---|
| Inicio | A (`ss-a`) | 150 | 450 | 150 | 150 | 150 | coincide |
| Inicio | B (`ss-b`) | 150 | 150 | 150 | 150 | 150 | coincide |
| Final | A (`ss-b`) | 150 | 450 | 150 | 150 | 150 | coincide |
| Final | B (`ss-a`) | 150 | 150 | 150 | 150 | 150 | coincide |

- R2 nativo reduce las llamadas de `orders` a `user` de 450 a 150 por cada 150 pedidos, en las dos copias.
- Las cuatro admisiones pasaron limpias a la primera. Los calentamientos tras cada cambio de trazado tuvieron errores en los primeros segundos, con las JVM frías:
  - antes del censo inicial de A, 576 en 1 895 viajes;
  - antes del censo final de B, 500 en 2 410 viajes.

  Esos calentamientos no se miden.

**Equivalencia funcional.** En cada brazo y en cada fase se crea un cliente con tres direcciones y tres tarjetas, y se envía un pedido que nombra la segunda dirección y la tercera tarjeta:

| Fase | A | B |
|---|---|---|
| Inicial | `ss-a`: guarda «Calle 2» y …003 | `ss-b`: guarda «Calle 2» y …003 |
| Tras el intercambio | `ss-b`: guarda «Calle 2» y …003 | `ss-a`: guarda «Calle 2» y …003 |

Los cuatro pedidos guardan la dirección y la tarjeta elegidas, no las primeras, y en los cuatro casos bastó un intento.

## 7. Lectura y contraste con el proxy (campaña 2)

Con el trazado apagado, dos copias aisladas en paralelo, bloques pareados, intercambio de copias y el anfitrión fijado, el efecto de R2 nativo es atribuible y tiene signo y magnitud:

1. **R2 hace lo que promete en el servicio refactorizado.** `orders` gasta un 23 % menos de CPU por pedido, el throttling del namespace baja un tercio, y con el trazado encendido pasa de 450 a 150 llamadas a `user` por cada 150 pedidos.
2. **El proveedor no absorbe el ahorro: también ahorra.**
   - `user` gasta un 14 % menos, porque atiende 3 peticiones por pedido en vez de 5.
   - `user-db` gasta un 14 % menos, porque recibe 3 consultas por pedido en vez de 5 (sección 4).
   - El balance del par es −19 %, y el del namespace completo, −5 %.
3. **Energía.** R2 nativo ahorra unos 6 mJ por pedido en el par y unos 8 mJ en el namespace (9 mJ en la lectura directa del procesador). Es el 2 % de la energía del procesador por pedido: pequeño, pero medible y con intervalos que excluyen 0.
4. **Latencia y throughput.** La mediana de `POST /orders` baja un 3,5 %, la cola un 7–10 %, y el throughput sube un 0,7–0,9 %.

**Contraste con la campaña 2.** Cada efecto es relativo a su propia referencia, a 10 usuarios. Es una comparación entre campañas, no una prueba conjunta:

| Métrica por pedido | Campaña 2: R2 con proxy | Campaña 3: R2 nativo |
|---|---|---|
| CPU `orders` | −19,6 % | −23,2 % |
| CPU `user` | +57,7 % | −14,3 % |
| **CPU del par** | **+16,1 %** | **−19,1 %** |
| CPU del namespace | +5,2 % | −5,1 % |
| RAPL package | +2,4 % | −2,1 % |
| ΔE del par | +5,3 mJ | −6,3 mJ |
| ΔE del namespace | +8,2 mJ | −8,2 mJ |
| Latencia p50 de `POST /orders` | +7,0 % | −3,5 % |
| Throughput | −0,8 % | +0,9 % |

- **Las dos referencias son comparables.** La referencia de esta campaña está recompilada con la misma cadena que la imagen oficial, y reproduce los costos de la referencia de la campaña 2 (imagen oficial) a 10 usuarios:
  - `orders`: 5,81 frente a 5,81 ms;
  - `user`: 4,98 frente a 4,98 ms;
  - par: 10,78 frente a 10,79 ms;
  - namespace: 52,20 frente a 52,36 ms.
- **Lo que cambia entre las dos campañas es el diseño, no la regla.** R2 aplicado en el consumidor da en los dos casos el mismo ahorro en `orders`. El signo del balance lo decide cómo se sirve la lectura agregada en el proveedor:
  - con el proxy, cada lectura agregada añade un salto HTTP local, y las tres lecturas originales siguen ocurriendo;
  - leyendo directamente de `user-db`, desaparecen dos peticiones y dos consultas por pedido.
- **El umbral de la campaña 2 se cumple.** La campaña 2 cifró cuánto debía ahorrar una variante sin salto local para que el par empatara con la referencia: más de 1,74 ms de CPU por pedido respecto del proxy. Contra la referencia, R2 nativo queda 2,06 ms por debajo; contra el proxy, en torno a 3,8 ms. Esta última cifra combina dos campañas y es solo orientativa.

La conclusión atribuible es esta: **R2 reduce el costo del servicio que se refactoriza en las dos realizaciones. Que el sistema ahorre depende de que el proveedor sirva la lectura agregada sin repetir el trabajo que reemplaza.** Realizado de forma nativa, el ahorro del consumidor se suma al del proveedor y el balance neto es negativo en CPU y en energía. Realizado como un proxy, el trabajo se desplaza al proveedor y el balance es positivo.

## 8. Desviaciones respecto del protocolo

1. **Premisa del mecanismo.** La sección 1 del protocolo dice que la lectura agregada hace en Mongo «los mismos tres `find` por ID que las tres lecturas de A». No es así: en A, `GET /customers/{id}` añade dos consultas `$in` (direcciones y tarjetas del cliente), así que A hace cinco consultas por pedido y B tres. La predicción inscrita y la prueba no dependen de esa premisa, y el protocolo no se modifica. La corrección está en la sección 4.
2. **Sensibilidad no inscrita** (sección 3). Se agregó al ver la asimetría de ventanas perdidas entre brazos. No reemplaza el resultado inscrito.
3. **Diagnóstico con el perfilador de Mongo** después de la captura (sección 4). Queda fuera de la matriz y de la energía.
4. **Bloques completos:** 7 de 10 por nivel, por las invalidaciones de memoria. Es justo el mínimo con el que el Wilcoxon exacto bilateral puede rechazar con Holm entre dos niveles.
5. **Monitoreo sin cambios.** El piloto evaluó bajar a una réplica el stack de monitoreo para aliviar la memoria, pero no se aplicó (`pilotoCampana3.md`). La captura corrió con el mismo entorno que la campaña 2.
6. **Costo absoluto de las imágenes recompiladas.** En el piloto, `orders` recompilado gastaba más que la imagen oficial porque su JIT seguía frío. Con 900 s de calentamiento, la referencia recompilada reproduce los costos de la oficial (sección 7). La reserva del piloto queda resuelta.
7. **Errores en calentamientos no medidos** tras los cambios de trazado y en el primer calentamiento de 900 s de A (1 853 errores en 34 003 viajes, en los primeros minutos). Ninguno afecta a la matriz, que tuvo 0 errores.
