# Piloto de la Campaña 2

2026-11-08. Piloto de la spec `odd/tasks/campana-2-atribucion.md` (D1–D12), sobre dos copias completas de Sock Shop en paralelo: `ss-a` (orders y user originales) y `ss-b` (R2). Es exploratorio y sus datos no entran en el análisis confirmatorio.

- **Corridas:** piloto de 17:30 a 19:21 UTC (censo, trazado, pausa, niveles, memoria y calibración) y repiloto de 19:26 a 21:05 UTC (un bloque ABBA por nivel, tras aplicar D5 y D11).
- **Arnés:** `plataforma/entorno/campana2.py`, con manifiestos en `plataforma/entorno/campana2/` (base exportada de `sock-shop`, componente común y overlays `ss-a`/`ss-b`). Análisis: `plataforma/entorno/analisis_campana2.py`.
- **Datos:** `pilotoCampana2.json` guarda las 46 ventanas (todos los intentos), el censo, la calibración, los números de la compuerta y el análisis pareado exploratorio. `pilotoCampana2Muestras.jsonl.gz` guarda las muestras de 1 Hz del anfitrión y el CPU de cada copia.
- **Resultado de la compuerta:** **falla la condición 7** (memoria). Las demás se cumplen con la configuración final. No se lanza la captura (ver «Compuerta D12»).

## Preparación

- **`sock-shop`:** se registraron sus réplicas (las 14 Deployments en 1) y se escaló a 0.
- **Copias:** `ss-a` y `ss-b` se desplegaron con la misma base. `kubectl diff -k` devuelve 0 contra cada overlay. Cada servicio y su par están en el mismo nodo: carts, catalogue-db, front-end, orders-db, payment, queue-master, session-db, user-db y user en `tesis-worker`; carts-db, catalogue, orders, rabbitmq y shipping en `tesis-worker2`.
- **Kepler:** fijado al digest `sha256:3dd1ba0b…` con `IfNotPresent`.
- **Anfitrión:**
  - `powerprofilesctl set performance`: EPP `performance`.
  - `no_turbo=1` y RAPL legible, con las firmas exactas del sudoers.
  - Frecuencia de los 12 hilos: 2,60 GHz.
  - Cargador: `Full` durante todo el piloto.
- **RabbitMQ en reposo:** 0,021–0,036 núcleos antes de cada ventana (92 lecturas, mediana 0,025).

## Censo con trazado encendido (D2)

150 pedidos por copia, aparte de la matriz, todos en HTTP 201:

| Copia | user | carts | payment | shipping | Censo |
|---|---|---|---|---|---|
| `ss-a` | 450 | 150 | 150 | 150 | coincide |
| `ss-b` | 150 | 150 | 150 | 150 | coincide |

Aislamiento (D1): en las 46 ventanas, los pedidos nuevos en `orders-db` de la copia activa igualan los HTTP 201 del generador, y la copia en espera suma 0. La ventana simultánea es la excepción prevista: allí las dos copias reciben carga y las dos cuentas coinciden con sus generadores.

## Trazado encendido frente a apagado (exploratorio)

10 usuarios, piloto con front-end a 300m. CPU por pedido en ms:

| | orders A | orders B | user A | user B | orders+user A | orders+user B | B − A en orders+user |
|---|---|---|---|---|---|---|---|
| Trazado encendido | 14,39 | 9,24 | 4,85 | 8,11 | 19,24 | 17,35 | −9,8 % |
| Trazado apagado | 5,89 | 4,49 | 4,99 | 8,21 | 10,88 | 12,70 | +16,7 % |

Con el trazado encendido, el costo de observar duplica con creces el CPU de orders, y R2 parece ahorrar en el par porque emite menos spans. Con el trazado apagado, el signo se invierte. Esto confirma el riesgo de S3 y justifica medir la matriz con el trazado apagado.

En la primera ventana con trazado, el pod de Jaeger terminó en `OOMKilled` (512 Mi en memoria). Las ventanas con trazado quedan solo como lectura.

## `pause_after_login` (D5)

20 usuarios, front-end a 300m, trazado apagado. Errores: 0 en las dos pausas.

| Pausa | Copia | Pedidos/s | p50 (s) | p95 (s) | orders+user (ms/pedido) |
|---|---|---|---|---|---|
| 1 s | A | 13,53 | 0,102 | 0,225 | 17,54 |
| 1 s | B | 13,30 | 0,104 | 0,235 | 17,47 |
| 0 s | A | 16,02 | 0,292 | 0,374 | 11,14 |
| 0 s | B | 15,92 | 0,292 | 0,377 | 13,11 |

Con 1 s de pausa, el CPU de fondo de las JVM se reparte entre menos pedidos y tapa la diferencia (orders+user B − A = −0,4 %). Con 0 s, la diferencia aparece (+17,6 %). Se propone **0 s**, que dio 0 % de errores.

## Codo de saturación y límites (D5)

- **Piloto, front-end a 300m:**
  - el throughput casi no crece: 15,2, 16,0 y 17,3 pedidos/s con 10, 20 y 40 usuarios;
  - front-end queda fijo en 0,300 núcleos, con 18–54 s estrangulados por cada 180 s, ya con 10 usuarios.
- **Recuperación prevista por D5:** el límite de front-end se subió a **1000m en las dos copias**, por igual (componente común).
- **Repiloto:**

| Usuarios | A pedidos/s | B pedidos/s | A p50 / p95 (s) | B p50 / p95 (s) |
|---|---|---|---|---|
| 10 | 42,5 | 37,7 | 0,037 / 0,080 | 0,070 / 0,154 |
| 20 | 46,0 | 38,1 | 0,075 / 0,156 | 0,247 / 0,414 |
| 40 | 45,7 | 38,7 | 0,140 / 0,292 | 0,599 / 0,853 |

- **Codo en A:** está entre 10 y 20 usuarios. Desde 20, `carts` llega a su límite de 300m (0,297 núcleos, 185–655 s estrangulados por ventana).
- **Codo en B:** ya está en 10 usuarios. El proxy de `user` llega a su límite de 300m (0,287–0,291 núcleos, 74 s estrangulados por ventana con 10 usuarios y unos 200 s con 20 y 40). Es efecto de R2: el `user` de B gasta más CPU por pedido y se satura antes.
- **Decisión pendiente:** la regla de D5 pide subir por igual los límites que saturan con 10 usuarios. Aplicada otra vez, subiría `user`, y quizá `carts`, en las dos copias, y exigiría otro repiloto. No se aplicó porque la compuerta ya falla por memoria (ver «Compuerta D12»).

## Regla del proxy (D11)

CPU por pedido, en ms, con el trazado apagado:

| Corrida | Usuarios | ΔCPU orders (B − A) | ΔCPU user (B − A) | ΔCPU_user / \|ΔCPU_orders\| | orders+user B − A |
|---|---|---|---|---|---|
| Piloto, proxy original | 10 | −1,40 | +3,22 | 230 % | +16,7 % |
| Piloto, proxy original | 20 | −1,51 | +3,48 | 230 % | +17,6 % |
| Piloto, proxy original | 40 | −1,73 | +3,70 | 214 % | +17,7 % |
| Repiloto, Transport compartido | 10 | −1,68 | +2,68 | 160 % | +9,1 % |
| Repiloto, Transport compartido | 20 | −1,69 | +2,76 | 163 % | +9,8 % |
| Repiloto, Transport compartido | 40 | −1,77 | +2,64 | 149 % | +7,8 % |

- **Primer piloto:** la regla dispara (ΔCPU_user ≥ 50 % de |ΔCPU_orders|). Se aplicó el cambio controlado único:
  - `http.Transport` compartido por el proxy inverso y las tres lecturas de checkout;
  - `MaxIdleConnsPerHost` = 64, mayor o igual que los 40 usuarios;
  - se activa con `POOL_IDLE_PER_HOST`; sin esa variable, el binario se comporta como antes.
- **Imagen:** `tesis-user-r2:0.4.7-pool`, construida con `construir.sh user-r2-pool`. En los nodos tiene el imageID `sha256:ce398a5c3a9b51661c3c81a9abd0ea991c15e286ae89d3f5244121abba98074a`; en Docker local, `sha256:4b002d53…`.
- **Repiloto:** el aumento de `user` baja de unos 3,4 a unos 2,7 ms por pedido, pero sigue ≥ 50 %. Según D11, la captura se haría igual con este proxy y se informaría el efecto neto tal cual.
- **Confusión del repiloto:** el repiloto cambió también el límite de front-end, así que su reducción no se atribuye solo al Transport.
- **Lectura del par:** en el par intervenido, R2 cuesta hoy un 8–10 % más de CPU por pedido. En el namespace completo, entre +1 % y +2,4 %.

## Calibración de α (D10)

Carga sintética de busybox (`yes`) en un pod de `tesis-worker2`: 60 s por punto, con 20 s de asentamiento.

| Núcleos sintéticos | CPU del anfitrión (núcleos) | Package (W) | Temperatura máx. (°C) |
|---|---|---|---|
| 0 (reposo) | 1,16 | 6,92 | 60 |
| 1 | 2,15 | 11,14 | 63 |
| 2 | 3,18 | 14,83 | 65 |
| 4 | 5,24 | 21,96 | 72 |
| 6 | 7,24 | 27,59 | 76 |

- **Ajuste lineal:** P = 3,66 W + 3,38 W/núcleo × núcleos, con R² = 0,995.
- **Término cuadrático:** c = −0,138, con IC 95 % por bootstrap de [−0,344, −0,036], que excluye 0.
- **Cambio de pendiente:** en el rango operativo (de 4,3 a 4,4 núcleos del anfitrión en el repiloto), y aun de 1 a 7 núcleos, la pendiente local cambia un 5,0 %, menos que el umbral inscrito del 10 %. Por la regla, **α se trata como lineal**.
- **Con las ventanas válidas añadidas:** α = 3,37 W/núcleo y R² = 0,982.
- **ΔE exploratorio del repiloto:** bootstrap conjunto de 10 000 réplicas. Con un solo bloque por nivel, el IC solo refleja la incertidumbre de α.

| Nivel | ΔE par (J/pedido) | IC 95 % | ΔE namespace (J/pedido) | IC 95 % |
|---|---|---|---|---|
| 10 | +0,0035 | [0,0032, 0,0041] | +0,0018 | [0,0017, 0,0022] |
| 20 | +0,0037 | [0,0034, 0,0043] | +0,0041 | [0,0037, 0,0048] |
| 40 | +0,0029 | [0,0027, 0,0034] | +0,0041 | [0,0037, 0,0047] |

- **Medidores directos:** RAPL package por pedido da B − A = +4,8 % a +8,6 %. Kepler da −5 % a −8 % en el namespace y en el par. Kepler discrepa en signo con RAPL y con los contadores de cgroup, así que se informa como lectura secundaria.

## Compuerta D12

| # | Condición | Medido | Resultado |
|---|---|---|---|
| 1 | Frecuencia dentro de ±5 % | Referencia de 2 530 MHz (media de `scaling_cur_freq`); ventanas entre 2 496 y 2 596 MHz; desvío máximo del 2,6 % | cumple |
| 2 | RabbitMQ en reposo < 0,05 núcleos en las dos copias | Máximo de 0,036 y mediana de 0,025 (92 lecturas) | cumple, con la desviación del límite de archivos (ver «Desviaciones») |
| 3 | Copia en espera ≤ 5 % de la activa | Repiloto: 1,8–2,2 %. Piloto con front-end a 300m: hasta 5,9 % (3 ventanas por encima de 5 %, con la copia activa en solo 0,8 núcleos) | cumple con la configuración final |
| 4 | 0 errores en los niveles elegidos | 0 errores en 267 319 viajes; `orders-db` coincide con el generador en las 46 ventanas | cumple |
| 5 | Drenaje en ≤ 120 s | Máximo de 21,7 s. La cola quedó en 0 y la copia bajo 0,1 núcleos desde la primera lectura, unos 11 s después del cierre (tras la consulta de Kepler) | cumple |
| 6 | Bloques necesarios en ≤ 10 h | 7 bloques por nivel (ver «Tamaño»). Con 2 niveles son 3,7 h y con 3 niveles, 5,6 h, con bloques de 15,9 min. Pero con la regla de memoria vigente, 39 de 42 ventanas son inválidas y se repiten: no se puede completar ningún bloque válido | no cumplible mientras falle la 7 |
| 7 | Sin presión de memoria con las dos copias arriba y la activa al nivel más alto | `MemAvailable` mínima de 4,97 GiB; con las dos copias a 40 usuarios a la vez, 5,47 GiB. Ningún `OOMKilled` ni reinicio en las ventanas sin trazado. Pero `pswpin`/`pswpout` crecen en **39 de 42** ventanas sin trazado: mediana de `pswpin` = 3 páginas y máximo de 58; máximo de `pswpout` = 4 481 páginas (17,5 MB) | **no cumple** |

Detalle de la condición 7:

- El intercambio no depende de la carga. Con las muestras de 1 Hz, la tasa dentro de las ventanas y fuera de ellas es la misma: 106 frente a 128 páginas/min en el piloto, y 3,2 frente a 2,5 en el repiloto.
- Ocurre también con las copias en reposo y con más de 6 GiB disponibles.
- Lo produce el reclamo de fondo del kernel:
  - `vm.swappiness` = 60;
  - la caché de páginas llena la RAM libre (unos 250 MB de `MemFree`);
  - hay unos 690 MB ya residentes en swap (`zram0` más el swap de disco).
- No es *thrashing*: el swap usado se mantiene en unos 690 MB.
- La regla inscrita («`pswpin` o `pswpout` crecen durante los 180 s») no distingue este reclamo de una presión real.
- Bajar `swappiness`, vaciar el swap o soltar la caché exige root, y el sudoers no lo cubre.

Como pide la spec, el agente se detiene aquí y no lanza la captura. Para seguir, el usuario tiene que decidir una de estas dos cosas:

- **Reformular el criterio de memoria:** por ejemplo, `MemAvailable` ≥ 1 GiB, sin `OOMKilled` ni reinicios, y swap I/O de la ventana no mayor que el de reposo inmediato ni que un umbral fijo, en vez de exigir cero páginas.
- **Habilitar una acción privilegiada:** ajustar `vm.swappiness` o hacer `swapoff`/`swapon` de `zram0` antes de la captura.

## Tamaño de la captura

- **Varianza entre ventanas:** la dispersión relativa de orders+user por pedido entre ventanas consecutivas de la misma condición es de 0,12–0,44 % (media de 0,27 %).
- **Varianza entre bloques:** la diferencia relativa entre bloques del repiloto es de +9,4 %, +10,0 % y +7,8 % (desvío de 1,1 % entre niveles).
- **SD de planificación:** se tomó una SD relativa de 2 %, que cubre la deriva de una noche con margen.
- **Cálculo:** cambio del 5 % en orders+user por pedido, potencia del 80 % y α de Holm en el peor caso (0,05/2 con dos niveles, 0,05/3 con tres). La aproximación normal dividida por la eficiencia del Wilcoxon (3/π) pide menos de 7 bloques. El mínimo exacto del Wilcoxon (2/2ⁿ ≤ α) pide **7 bloques por nivel**, tanto con dos como con tres niveles.
- **Duración:** un bloque dura 4 × 239 s = 15,9 min.

**Parámetros propuestos, condicionados a resolver la condición 7 y la saturación de `user` (D5):**

- **Niveles:** 10 y 20 usuarios. 40 queda pasado el codo de las dos copias. Si se suben los límites de `user` y `carts` por D5, el codo se vuelve a medir antes de inscribir.
- **`pause_after_login`:** 0 s.
- **Bloques:** 10 por nivel. Es más que el mínimo de 7 y deja holgura para repetir ventanas inválidas. Da 2 × 10 × 15,9 min = 5,3 h, más unos 10 min de calentamiento, dentro de 10 h.
- **Semilla:** 20261109 (distinta de la del repiloto, 20261108).
- **Proxy:** `tesis-user-r2:0.4.7-pool` con `POOL_IDLE_PER_HOST=64` (imageID `sha256:ce398a5c…`).
- **Front-end:** 1000m en las dos copias.
- **Frecuencia de referencia:** 2 530 MHz (media de `scaling_cur_freq` en el piloto).

## Desviaciones respecto de la spec

1. **RabbitMQ con límite de archivos (D4).** El contenedor heredaba `nofile` = 2 147 483 584. Con ese valor, `erl_child_setup` cierra descriptores uno a uno durante unos 20 min en cada proceso que lanza la VM de Erlang. Evidencia en `sock-shop`:
   - reiniciado a las 16:26, la VM arrancó a las 16:46;
   - a las 17:16, ni el puerto 5672 ni el 15672 respondían;
   - `erl_child_setup` llevaba 10 min de CPU continuo.

   Un reinicio no podía cumplir D4. En las dos copias se envolvió el arranque con `ulimit -n 65536 && exec docker-entrypoint.sh rabbitmq-server`: el mismo recurso que ya usa `catalogue-db` en este clúster y el valor que recomienda RabbitMQ. Con eso, el broker arranca en 1 s, `beam.smp` ocupa 88 MB (antes, 1,6 GB) y el reposo queda en unos 0,025 núcleos. No se puso límite de CPU.
2. **`imagePullPolicy: IfNotPresent`** en `carts-db`, `orders-db` y `rabbitmq` (antes `Always`), para que las copias usen las imágenes ya presentes en los nodos, las mismas que corre `sock-shop`.
3. **Gobernador.** Queda en `powersave`: es el gobernador de `intel_pstate` en modo activo, y cambiarlo exige escribir `scaling_governor` como root, cosa que el sudoers no cubre. Con EPP `performance` y `no_turbo=1`, los 12 hilos quedan en 2,60 GHz, que era el objetivo.
4. **Límite de front-end a 1000m en las dos copias.** Es la recuperación que D5 prevé ante saturación con 10 usuarios. Se declara.
5. **El repiloto cambió a la vez el proxy (D11) y el límite de front-end (D5).** La comparación del proxy original con front-end a 1000m no se midió.
6. **Lectura de `orders-db` y de la cola.** El drenaje empieza tras la consulta de Kepler, unos 10 s después del cierre. Por eso todos los drenajes miden unos 21,7 s: 10 s de espera más los 10 s de quietud exigidos.
7. **Ventanas con trazado a 10 usuarios** (no a 20), para limitar el riesgo de memoria de Jaeger. Aun así, Jaeger se reinició por memoria en una de ellas.
8. **Bloques ABBA del piloto.** Hubo uno por nivel (3 en total) en lugar de varios en un solo nivel. Cada ventana del repiloto sirvió para el codo, para D11 y para la varianza. La varianza dentro de cada condición sale de los dos intentos de cada ventana, que se repitieron por la regla de memoria.

## Estado al terminar

- **Copias:** `ss-a` y `ss-b` arriba, calientes y en reposo, con 14/14 pods cada una, el proxy `0.4.7-pool` y front-end a 1000m.
- **`sock-shop`:** escalado a 0. Réplicas registradas para restaurarlo: 1 en cada una de las 14 Deployments.
- **Anfitrión:** perfil `performance`, EPP `performance`, `no_turbo=1` y RAPL legible.
- **Procesos:** sin port-forwards ni procesos en segundo plano. El pod sintético `campana2-carga` fue borrado.

## Repiloto 2 (tras reformular la regla de memoria)

- **Fecha:** 2026-11-08, de 22:29 a 23:42 UTC. Un bloque ABBA por nivel (10, 20 y 40 usuarios), semilla 20261110.
- **Cambios previos:** regla de memoria relativa al reposo (aprobada por el usuario) y `user` y `carts` a 1000m en las dos copias (D5, segunda aplicación).
- **Datos:** `repiloto2Campana2.json` y `repiloto2Campana2Muestras.jsonl.gz`.
- **Validez:** 10 de 14 intentos son válidos. Los cuatro inválidos son de 40 usuarios, por intercambio por encima de la tolerancia (de 165 a 2 021 páginas, con un reposo de 0 a 8). En 10 y 20 usuarios las 8 ventanas son válidas.
- **Saturación:** el throughput es igual en las dos copias: unos 43,5 pedidos/s a 10 usuarios, 49 a 20 y 53 a 40. Con 1000m, ni `user` ni `carts` acumulan throttling. Ahora el throttling está en `orders` (límite de 500m), y es mayor en A (10–31 s por ventana) que en B (4–13 s).

Diferencia pareada B − A por pedido, con el trazado apagado (un bloque, exploratorio):

| Métrica | 10 usuarios | 20 usuarios |
|---|---|---|
| CPU `orders` | −25,5 % | −27,6 % |
| CPU `user` | +58,2 % | +56,5 % |
| CPU `orders` + `user` | +12,2 % | +10,2 % |
| CPU del namespace | +4,9 % | +4,2 % |
| RAPL package | +3,0 % | +3,0 % |
| Kepler, par | +2,6 % | +1,7 % |
| p50 de `POST /orders` | +1,4 % | +5,1 % |
| p95 de `POST /orders` | −7,3 % | −27,2 % |
| Throughput | −1,0 % | −0,9 % |

La compuerta D12 con los niveles 10 y 20 está en `protocoloCampana2.md`.
