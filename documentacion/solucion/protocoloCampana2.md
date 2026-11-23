# Protocolo de la Campaña 2: atribución del efecto de R2

Este protocolo se inscribe y se versiona **antes** de la captura. Fija el tratamiento, la carga, las reglas de validez, el análisis y los criterios de lectura. Lo que se aparte de él durante la captura se informa como desviación. Los datos del piloto (`pilotoCampana2.*`) y del repiloto 2 no entran en el análisis confirmatorio.

## 1. Pregunta y métrica principal

- **Pregunta:** ¿cambia R2 el costo de procesar un pedido en Sock Shop cuando se elimina el sesgo del trazado y la deriva del anfitrión?
- **Métrica principal:** CPU-segundos de `orders` + `user` por pedido completado en la ventana (el par intervenido por R2), leídos de `cpu.stat` de cada pod en los bordes exactos de la ventana.
- **Hipótesis nula, por nivel:** la mediana de la diferencia pareada B − A es 0. Prueba bilateral.
- **Niveles:** 10 y 20 usuarios concurrentes.

## 2. Tratamiento

Dos copias completas de Sock Shop que corren a la vez en el mismo clúster y solo difieren en R2:

| Copia | Namespace | NodePort | orders | user |
|---|---|---|---|---|
| A (original) | `ss-a` | 30101 | `weaveworksdemos/orders:0.4.7` (`sha256:b622e40e8343…`) | `weaveworksdemos/user:0.4.7` (`sha256:2ffccc332963…`) |
| B (R2) | `ss-b` | 30102 | `tesis-orders-r2:0.4.7` (`sha256:459e356ef4d1…`) | `tesis-user-r2:0.4.7-pool` (`sha256:ce398a5c3a9b…`), con `POOL_IDLE_PER_HOST=64` |

- El proxy de B usa un `http.Transport` compartido con 64 conexiones ociosas por host. Es el cambio único que exige la regla D11 tras el piloto, donde el proxy original llevaba el aumento de `user` al 214–230 % de la baja de `orders`.
- Con el proxy corregido, la razón sigue por encima del 50 % (149–163 % en el repiloto). Por la regla D11, la captura se hace igual y el efecto neto se informa tal cual.
- **Manifiestos:** `plataforma/entorno/campana2/`, con una base común, un componente compartido y los overlays `ss-a` y `ss-b`.
- **Ubicación:** cada servicio y su gemelo están fijados al mismo nodo por `nodeSelector`.
- **Límites de CPU, iguales en las dos copias:**
  - `front-end`, `user` y `carts`: 1000m. Es la regla D5 aplicada dos veces, porque esos tres servicios saturaban a 300m.
  - `orders`: 500m.
  - `queue-master` y `shipping`: 300m.
  - `payment` y `catalogue`: 200m.
  - RabbitMQ y las bases de datos: sin límite.
- **Trazado:** apagado en la matriz (`-Dspring.zipkin.enabled=false` en los servicios Java y `payment` sin `ZIPKIN`).
- **RabbitMQ:** arranca con `ulimit -n 65536`; sin ese ajuste, el broker no queda en reposo.
- **Kepler:** fijado por digest (`sha256:3dd1ba0b6ae8…`) con `IfNotPresent`. Es una lectura secundaria.
- **Namespace original:** `sock-shop` permanece escalado a 0 durante la captura y se restaura al final.

## 3. Estado del anfitrión

- Intel i7-9750H con el cargador conectado.
- Perfil `performance`, EPP `performance` y turbo apagado (`no_turbo=1`). Con esto, los 12 hilos quedan en 2,6 GHz. Los valores absolutos no representan la operación con turbo.
- RAPL legible y suspensión bloqueada con `systemd-inhibit`.
- Un muestreador a 1 Hz registra:
  - estado del cargador, EPP, `no_turbo` y frecuencias;
  - `x86_pkg_temp`;
  - CPU del anfitrión y de los nodos kind;
  - RAPL;
  - `MemAvailable` y `pswpin`/`pswpout`.
- Frecuencia de referencia: 2 530 MHz (mediana de las ventanas del piloto).

## 4. Carga y ventana

- **Cuentas:** 40 cuentas aisladas por copia (`carga-01` a `carga-40`).
- **Usuarios:** en lazo cerrado con `pause_after_login = 0`, porque con la pausa de 1 s el tiempo ocioso ocultaba la diferencia.
- **Secuencia de cada ventana:**
  1. Reposo de 60 s con las dos copias quietas. Sirve de referencia de intercambio, y sus últimos 5 s miden el CPU de RabbitMQ en reposo.
  2. Rampa de 30 s, sin contar.
  3. 180 s medidos.
  4. Lectura de Kepler 5 s después del cierre.
  5. Drenaje: cola `shipping-task` en 0 mensajes y CPU de la copia por debajo de 0,1 núcleos durante 10 s, con un máximo de 120 s.
  6. Conteo de `orders-db` en las dos copias.
- **Calentamiento:** 120 s por copia a 10 usuarios antes de los bloques.

## 5. Diseño en bloques

- **10 bloques por nivel**, con los niveles 10 y 20. El mínimo para que el Wilcoxon exacto pueda alcanzar α tras Holm es 7; los bloques de más dan holgura para las ventanas inválidas.
- **Orden de un bloque:** cuatro ventanas contiguas de un nivel, en orden ABBA o BAAB sorteado.
- **Orden de los niveles:** en cada ronda el orden se baraja.
- **Semilla:** **20261109** (`plan_blocks` en `campana2.py`).
- **Plan exacto:** `plataforma/entorno/campana2/captura.json`. Tiene cinco partes:
  1. censo con el trazado encendido (A y B);
  2. trazado apagado y calentamiento;
  3. los 20 bloques;
  4. calibración sintética de 0, 1, 2, 4 y 6 núcleos durante 60 s cada uno;
  5. un segundo censo y el trazado apagado.
- **Duración estimada:** unas 7,2 h (bloques de ~19,6 min).
- **Tope:** 10 h. Si se alcanza, se analizan los bloques completos hasta ese momento.

## 6. Reglas de validez (inscritas)

Una ventana es inválida si se cumple cualquiera de estas condiciones:

1. **Cargador y estado del CPU:** se desconecta el cargador, o cambian `no_turbo` o el EPP.
2. **Temperatura:** supera 90 °C.
3. **Frecuencia:** la media se aparta más de 5 % de la referencia.
4. **RabbitMQ en reposo:** alguna copia supera 0,05 núcleos antes de abrir la ventana.
5. **Copia en espera:** consume más del 5 % del CPU de la copia activa.
6. **Drenaje:** no se cumple en 120 s.
7. **Errores:** algún viaje no es admitido.
8. **Conteo de pedidos:** los pedidos nuevos en `orders-db` de la copia activa difieren de los HTTP 201 del generador, o la copia en espera registra pedidos.
9. **Memoria**, con la regla reformulada tras el piloto y aprobada por el usuario el 2026-11-08:
   - el intercambio de los 180 s (`pswpin` + `pswpout`) supera el menor de dos valores: máx(3 × la tasa de los 60 s de reposo previos × 180 s, 90 páginas) o 25 600 páginas (100 MiB);
   - o `MemAvailable` baja de 1 GiB;
   - o algún pod de `ss-a`, `ss-b`, `kepler`, `monitoring` o `jaeger` termina en `OOMKilled`, se reinicia o desaparece.

La regla original exigía cero páginas de intercambio. En el piloto invalidaba 39 de 42 ventanas, porque el kernel intercambia en segundo plano al mismo ritmo con y sin carga. La tolerancia de 3× y el piso evitan rechazar ventanas por ese ruido de fondo. Con estos umbrales, el repiloto 2 rechazó solo ventanas de 40 usuarios.

- **Repetición:** una ventana inválida se repite una sola vez.
- **Bloques completos:** un bloque entra en el análisis solo si sus dos ventanas A y sus dos ventanas B son válidas. Los bloques incompletos se cuentan y se informan.

## 7. Análisis (inscrito)

El análisis se hace con `plataforma/entorno/analisis_campana2.py`, con 10 000 réplicas de bootstrap y semilla 20261109.

**Análisis principal:**
1. Por bloque, se calcula la diferencia pareada B − A entre las medias de las dos ventanas de cada copia.
2. Se aplica Wilcoxon de rangos con signo, exacto y bilateral.
3. Se informa el estimador de Hodges–Lehmann con su IC 95 % (promedios de Walsh) y el efecto relativo a la mediana de A.
4. Holm corrige entre los dos niveles. La métrica principal es `cpu_pair`, con α = 0,05.

**Métricas secundarias:** se informan todas, sin elegir niveles ni ventanas:
- CPU por pedido de `orders`, `user`, el namespace activo, `carts`, `rabbitmq` y la copia en espera;
- throttling;
- RAPL de package y dram por pedido;
- Kepler de `orders`, `user`, el par y el namespace;
- latencia de `POST /orders` (p50 y p95);
- latencia del viaje (p50);
- throughput.

**Energía (D10):**
- **Calibración:** se ajusta P = P0 + α · núcleos con la potencia de package de RAPL frente al CPU del anfitrión. Los puntos son las ventanas válidas más la calibración sintética.
- **Diagnóstico del ajuste:** se informan R² y la prueba de no linealidad. α se considera no lineal si el IC bootstrap del término cuadrático excluye 0 y la pendiente local cambia más del 10 % entre niveles; en ese caso se usa la pendiente local de cada nivel.
- **ΔE por pedido:** α · ΔCPU por pedido, en dos alcances: el par `orders + user` y el namespace activo completo. El IC sale de un bootstrap conjunto (bloques para ΔCPU, puntos para α), con percentiles.
- **Lectura directa:** la diferencia pareada de RAPL también se informa. Si discrepa de la modelada, se informan las dos.

**Recálculo sin clúster:** `plataforma/entorno/recalcular_campana2.py` reproduce las tablas desde `campana2.json` y termina con salida 0.

## 8. Criterios de lectura

- **Si se rechaza la nula en un nivel (p de Holm < 0,05):** el signo y el IC de Hodges–Lehmann dicen si R2 reduce o aumenta el costo del par. El resultado se informa en cualquiera de los dos sentidos.
- **Si no se rechaza:** se informa el IC como cota del efecto posible, no como ausencia de efecto.
- **Energía:** la energía atribuible se expresa como ΔE con su IC en los dos alcances; no se afirma ahorro si el IC incluye 0.
- **Valor de referencia del piloto:** el repiloto 2, exploratorio y con un bloque por nivel, dio:
  - orders+user B − A de +12,2 % (10 usuarios) y +10,2 % (20 usuarios);
  - `orders` −26 % y `user` +57 %;
  - namespace +4–5 %;
  - p95 de `POST /orders` −7 % y −27 %;
  - throughput igual.
- **Censos:** los de inicio y fin deben dar 450/150/150/150 en A y 150/150/150/150 en B. Si un censo no coincide, se informa y la matriz se lee con esa salvedad.

## 9. Niveles y compuerta

**Niveles elegidos:** 10 y 20 usuarios. El nivel de 40 queda fuera por tres razones:
1. Pasa el codo: de 20 a 40 usuarios el throughput crece solo 8 % (49 → 53 pedidos/s) mientras la concurrencia se duplica.
2. Es el único nivel donde aparece presión de memoria: las cuatro ventanas inválidas del repiloto 2 son de 40 usuarios.
3. Tres niveles no caben en 10 h.

**Compuerta D12 en el repiloto 2 (14 intentos, niveles 10/20/40):**

| # | Condición | Medido en 10 y 20 usuarios | Resultado |
|---|---|---|---|
| 1 | Frecuencia ±5 % | 2 597–2 600 MHz frente a 2 530 (2,8 %) | cumple |
| 2 | RabbitMQ en reposo < 0,05 núcleos | máximo 0,028 | cumple |
| 3 | Copia en espera ≤ 5 % | 1,6–1,9 % | cumple |
| 4 | 0 errores | 0 | cumple |
| 5 | Drenaje ≤ 120 s | 21,7 s | cumple |
| 6 | Bloques en ≤ 10 h | 2 × 10 × 19,6 min ≈ 6,5 h, más censos y calibración ≈ 7,2 h | cumple |
| 7 | Sin presión de memoria al nivel más alto elegido | 20 usuarios: 4/4 válidas; `MemAvailable` ≥ 4,56 GiB; sin `OOMKilled` ni reinicios | cumple |

## 10. Desviaciones respecto de la spec ya declaradas

Las desviaciones del piloto están en `pilotoCampana2.md`:
- el gobernador sigue en `powersave`, con EPP `performance`;
- `IfNotPresent` en `carts-db`, `orders-db` y `rabbitmq`;
- el drenaje empieza después de la lectura de Kepler.

A ellas se suman dos de esta campaña:
- la regla de memoria reformulada (sección 6);
- el reposo de 60 s antes de cada ventana, que alarga los bloques de 15,9 a ~19,6 min.
