# Protocolo E0: piloto del entorno de nueva generación

**Estado: inscrito el 2026-11-15, antes de capturar.** Decisiones al inscribir: la reducción de la pila de monitoreo de la sección 2 se aplica (prevista en el plan de mejora, que pide capturar con la pila mínima) y se revierte al terminar; la revisión de las reglas de reposo y de drenaje de la parte E se ejecuta como está escrita; RAPL registra solo las zonas `package` y `core`, las únicas legibles, y las ilegibles quedan listadas en el registro. Lo que se aparte de él durante la captura se informa como desviación. Los datos de E0 no entran en ningún análisis confirmatorio: E0 fija los parámetros que después inscriben E1 y las campañas de Sock Shop (capacidad y niveles, frecuencia de referencia, umbral de fallos mayores, duración del reposo) y comprueba que el entorno nuevo mide lo que dice medir.

## 1. Preguntas

1. **Entorno:** con el generador abierto confinado a su núcleo, ¿se sostienen las tasas pedidas, se cumple el reparto de CPU, se leen los contadores de rendimiento y la memoria por ventana, y quedan menos del 5 % de ventanas inválidas con la regla de memoria v2?
2. **Capacidad:** ¿cuántos viajes por segundo sostiene la copia de referencia con el anfitrión en el estado inscrito (turbo apagado)? De ahí salen los niveles del 40 % y del 75 %.
3. **Ruido nulo:** con dos brazos idénticos, ¿cuánto varía la diferencia por bloque de cada métrica nueva (CPU del espacio de nombres por pedido, RAPL, instrucciones y ciclos por pedido, latencia desde el instante programado)?
4. **Reposo:** ¿cuánto consume la copia sin carga y cuánto varía entre ventanas de reposo? Lo necesitan R3 (S4) y el diseño de las ventanas.
5. **Reproducción:** ¿se reproduce el efecto de R2 nativo de la campaña 3 (−19,1 % en el CPU del par a 10 usuarios) en el entorno confinado, con el arnés anterior en lazo cerrado y con el nuevo en lazo abierto?

## 2. Entorno

- **Clúster:** `kind-tesis`, tres nodos (`tesis-control-plane`, `tesis-worker`, `tesis-worker2`), Kubernetes 1.29.0.
- **Copia medida (partes A a C):** `ss-x`, overlay `plataforma/entorno/campana/ss-x/`. Comparte la base y el componente de la campaña 2 (mismos nodos por servicio, `front-end`, `user` y `carts` a 1000m, RabbitMQ con `ulimit -n 65536`, trazado apagado) y corre las imágenes de referencia de la campaña 3 (`tesis-orders-ref:0.4.7`, `tesis-user-ref:0.4.7`). NodePort 30103. `kubectl kustomize` de `ss-x` es idéntico al de `campana3/ss-a` salvo el nombre del espacio de nombres y el NodePort.
- **`sock-shop`:** escalado a 0 durante la captura y restaurado al final. Su RabbitMQ ya lleva el parche de descriptores (`plataforma/entorno/saneamiento/rabbitmq-descriptores.yaml`): en reposo pasó de 1 659 MiB a 130 MiB y de 0,052 a 0,028 núcleos.
- **Pila de monitoreo:** reducida durante la captura, porque Kepler queda fuera de los resultados y RAPL y los cgroups se leen sin Prometheus:
  - `kubectl -n monitoring patch prometheus k8s --type merge -p '{"spec":{"replicas":1}}'`
  - `kubectl -n monitoring patch alertmanager main --type merge -p '{"spec":{"replicas":0}}'`
  - `kubectl -n monitoring scale deploy grafana blackbox-exporter kube-state-metrics prometheus-adapter --replicas=0`
  - Kepler: `kubectl -n kepler patch ds kepler --type merge -p '{"spec":{"template":{"spec":{"nodeSelector":{"tesis/sin-kepler":"si"}}}}}'` (ningún nodo lleva esa etiqueta; se revierte quitando el `nodeSelector`).
  - Jaeger se mantiene, en reposo, para los censos. Con `prometheus-adapter` a 0, `kubectl top` deja de responder; el arnés no lo usa.
  - Se revierte con las mismas órdenes y los valores previos (2 réplicas de Prometheus, 3 de Alertmanager, 1 de cada Deployment y 2 de `prometheus-adapter`).
- **Reparto de CPU** (`plataforma/entorno/confinamiento.py`), por núcleos físicos completos: nodos kind en las CPU 1-4 y 7-10 (`docker update --cpuset-cpus`), generador en 5 y 11, arnés en 0 y 6. Se aplica antes de empezar (`confinamiento.py aplicar`), se verifica en cada ventana y se revierte al final (`confinamiento.py revertir`).
- **Anfitrión** (comprobado por `precondiciones.py`, perfil `campana`, antes de cada bloque; si falla, no se mide):
  - RAPL legible, `kernel.perf_event_paranoid=-1`, `vm.swappiness=1` (ajustes hechos por el dueño del equipo; no sobreviven a un reinicio). Hoy solo son legibles `intel-rapl:0` (package) y `intel-rapl:0:0` (core); para registrar también uncore y dram, como en las campañas 2 y 3, hace falta `sudo chmod a+r /sys/class/powercap/intel-rapl:0:1/energy_uj /sys/class/powercap/intel-rapl:0:2/energy_uj`. Sin ese ajuste el arnés registra package y core y lista las zonas ilegibles;
  - perfil `performance` y EPP `performance` (`powerprofilesctl set performance`);
  - `no_turbo=1` (`echo 1 | sudo tee /sys/devices/system/cpu/intel_pstate/no_turbo`), como en las campañas 2 y 3;
  - batería `Full` o `Not charging` con el cargador conectado;
  - temperatura del paquete ≤ 70 °C al empezar cada bloque;
  - `MemAvailable` ≥ 6 GiB, PSI de memoria `some avg60` ≤ 0,10 y sin lectura desde el intercambio;
  - sin procesos ajenos al clúster por encima de 0,25 núcleos ni más de 0,5 núcleos en total (navegador, editor y Zotero cerrados).
- **Suspensión:** bloqueada con `systemd-inhibit` (el arnés se reejecuta bajo él).

## 3. Carga y ventana

- **Generador:** `plataforma/entorno/generador_abierto.py`, carga abierta con llegadas de Poisson a tasa constante, sorteadas antes de cada ventana con una semilla derivada del identificador de la ventana. Cada llegada es el viaje de compra inscrito (`recorrido.viaje_registrado` sin la pausa tras el inicio de sesión), con conexión persistente durante el viaje y la cuenta `carga-NN` que le toca por turno. Cuentas: max(40, 2 × tasa) por copia. La latencia del viaje se mide desde el instante programado.
- **Ventana** (`plataforma/entorno/campana.py`): 30 s de reposo (sus últimos 5 s miden el CPU de RabbitMQ), 30 s de rampa, 180 s medidos y drenaje (cola `shipping-task` vacía y CPU de la copia por debajo de 0,1 núcleos durante 10 s, con un máximo de 120 s). Los contadores se leen en los bordes exactos de los 180 s.
- **Por ventana se registra:** CPU de cgroups por pod, por servicio y por nodo; RAPL `package` y sus subzonas; CPU del anfitrión por grupo del reparto; instrucciones, ciclos y ciclos de referencia por pod con `perf_event_open` en modo cgroup, con su razón de programación; `memory.stat`, `memory.current`, eventos y PSI por pod y por nodo, y del anfitrión `MemAvailable`, `pswpin`, `pswpout`, `pgmajfault` y PSI; el resumen del generador (tasa pedida y lograda, retraso de arranque, latencias) y su registro por viaje y por petición; las imágenes de la copia.
- **Lecturas en los dos bordes** (bloque `lecturas` de cada fila; `documentacion/mejora/entorno/captura.md`): por pod, `cpu.stat` completo (`usage_usec`, `nr_periods`, `nr_throttled`, `throttled_usec`, …), la memoria y los contadores (escalados y crudos, con `time_enabled` y `time_running`) en la apertura y en el cierre, muestras de `memory.current` cada 5 s, y el nodo, el uid, el cgroup, la clase QoS y el límite de CPU del pod; RAPL con `energy_uj` en los dos bordes y `max_energy_range_uj` por dominio. Además, un volcado de `kubectl get deploy,pods,nodes[,hpa] -o json` al abrir (antes del reposo) y otro al cerrar (tras el drenaje), con su SHA-256, y el SHA-256 del registro del generador. La cabecera del registro guarda el estado del anfitrión (`perf_event_paranoid`, `swappiness`, `nmi_watchdog`, núcleo, modelo de CPU, turbo, gobernador, EPP, perfil de energía, cpuset de cada nodo y afinidad del arnés) y cada comprobación de precondiciones completa en un archivo con su huella.

## 4. Partes

**0. Preparación del anfitrión y de la pila (antes de A, 20 min, sin medir).** Tres pasos explícitos, cada uno con su comprobación y su reversión:

1. *Turbo desactivado y niveles fijados con él.* `echo 1 | sudo tee /sys/devices/system/cpu/intel_pstate/no_turbo` y `powerprofilesctl set performance`. Las precondiciones (perfil `campana`) exigen `no_turbo=1` y EPP `performance` antes de cada bloque, y cada fila lo registra (`host.no_turbo`; la cabecera, `meta.anfitrion`). La capacidad C y los niveles L40 y L75 se fijan **solo** con la escalera de la parte A capturada con `no_turbo=1`: la capacidad indicativa del humo (C ≈ 50 viajes/s con turbo) no se usa. Si alguna ventana de A registra `no_turbo` distinto de 1, la escalera se repite entera. Se revierte con `echo 0 | sudo tee …/no_turbo` al terminar E0, si los autores lo quieren.
2. *Reducción de la pila de monitoreo.* Antes de reducirla se guarda su estado: `kubectl -n monitoring get prometheus,alertmanager,deploy -o json > material-local/campanas/e0/monitoreo-antes.json` y `kubectl -n kepler get ds kepler -o json > material-local/campanas/e0/kepler-antes.json`. Se escala a cero lo que E0 no usa (las órdenes de la sección 2: Alertmanager, Grafana, `blackbox-exporter`, `kube-state-metrics`, `prometheus-adapter` y Kepler con un `nodeSelector` que ningún nodo cumple) y Prometheus queda en 1 réplica; Jaeger se mantiene. Se comprueba con `kubectl get pods -n monitoring -n kepler` (solo `prometheus-k8s-0` y los `node-exporter`) y con el reposo de B. Se revierte con las mismas órdenes y los valores guardados (2 réplicas de Prometheus, 3 de Alertmanager, 1 de cada Deployment y 2 de `prometheus-adapter`; `kubectl -n kepler patch ds kepler --type json -p '[{"op":"remove","path":"/spec/template/spec/nodeSelector/tesis~1sin-kepler"}]'`) y se comprueba que `kubectl get` coincide con el archivo guardado salvo `status`.
3. *Confinamiento* (`confinamiento.py aplicar`) y `sock-shop` a 0; las dos cosas se revierten al final.

**A. Capacidad (30 min).** Escalera ascendente de tasas en `ss-x`, una ventana por tasa (rampa de 30 s, 60 s medidos): 20, 30, 40, 50, 60, 70, 80 y 90 viajes/s, hasta la primera que falle. Una tasa **pasa** si el generador cumple la regla de emisión de la razón 11 de la sección 5 (todas las llegadas programadas en la ventana emitidas, retraso de arranque p99 ≤ 50 ms y al menos el 97 % de ellas admitidas), no hay viajes con error y la latencia p95 del viaje es ≤ 1 s; la razón lograda/pedida se registra y se informa, y no decide (enmienda 1, sección 11; antes decía: «si la razón lograda/pedida es ≥ 0,97, el retraso de arranque p99 es ≤ 50 ms, no hay viajes con error y la latencia p95 del viaje es ≤ 1 s»). Entre la última que pasa y la primera que falla se refina con pasos de 5 viajes/s. **Capacidad C** = la mayor tasa que pasa. **Niveles:** L40 = 0,40 · C y L75 = 0,75 · C, redondeados a 0,5 viajes/s. Plan: `plataforma/entorno/campana/e0-capacidad.json`.

**B. Reposo (1 h).** Seis ventanas de reposo de 10 min en `ss-x` sin carga (paso `reposo`): CPU por hora de la copia y de cada nodo, RAPL `package`, PSI. Se informan la media y la desviación típica entre ventanas.

**C. Dos brazos idénticos (≈ 1,2 h).** Dos bloques ABBA por nivel (L40 y L75) con los brazos A y B en la misma copia y sin banderas, semilla **20261115**. Da la distribución de la diferencia nula por bloque de cada métrica.

**D. Réplica de la campaña 3 (≈ 1,3 h).** `ss-x` se escala a 0 y se despliegan `ss-a` y `ss-b` con `campana3.py desplegar` (referencia en `ss-a`, R2 nativo en `ss-b`), con el mismo reparto de CPU:
1. un bloque ABBA a 10 usuarios con el arnés de la campaña 3 sin cambios (`campana3.py capturar --params plataforma/entorno/campana/e0-campana3.json`, 900 s de calentamiento por copia), ejecutado bajo `taskset -c 5,11` para que su generador en lazo cerrado quede en el núcleo del generador;
2. un bloque ABBA con el arnés nuevo, brazos por imagen (`ss-a`, `ss-b`) y carga abierta a L40 (`plataforma/entorno/campana/e0-replica-c3.json`).
Al terminar, `campana3.py retirar` y `ss-x` vuelve a su escala.

**E. Revisión de las reglas de reposo de RabbitMQ y de drenaje (sin tiempo propio: se calcula sobre las ventanas de A, B y C, más una prueba provocada de 10 min).** Las dos reglas invalidaron ventanas de humo sin ningún problema real, así que E0 las calcula en paralelo con las propuestas y decide cuál se inscribe para E1 y las campañas S.

- *Lo que mostró el humo* (16 ventanas en `ss-x`: `material-local/tmp/entorno/humo-bloque.json`, `humo-capacidad.json` y `material-local/tmp/s4s5/humo-s4/humo.json`, con sus muestras de 1 Hz; turbo activo, paquete por encima de 90 °C): la regla de RabbitMQ (5 s antes de abrir, umbral 0,05 núcleos) invalidó 8 de 16 ventanas con valores de 0,016 a 0,065 núcleos; en el paso de reposo RabbitMQ gastó 0,048 núcleos (el 58 % de la copia), lo mismo o más que bajo carga (0,028–0,056), así que su CPU en reposo es ruido de fondo y no trabajo residual. La de drenaje (cola vacía y copia por debajo de 0,1 núcleos durante 10 s) invalidó 1 de 16 (`humo-bloque`, ventana 3: cola en 0 durante los 90 s, media de 10 s entre 0,082 y 0,095 núcleos, picos de 1 s de hasta 0,18) y alargó otras cuatro esperas a 21–75 s con la cola vacía. La copia en reposo tiene dos regímenes (unos 0,03–0,05 y unos 0,08–0,10 núcleos); sobre 598 muestras de reposo, la media móvil de 10 s llega a 0,114 (p99 0,106) y la de 25 s a 0,101 (p99 0,099), y una muestra de 1 s a 0,178. Ninguna de las nueve invalidaciones coincidió con cola, memoria de RabbitMQ distinta (102–103 MiB en las 16) ni otra anomalía. En sentido contrario, una ventana de la escalera abrió tras un reposo con la copia a 1,6–2,3 núcleos en sus primeros segundos y la regla de 5 s no lo vio.
- *Regla de reposo propuesta* (sustituye a la de RabbitMQ): con `ref` = media de CPU de la copia en el paso de reposo de la parte B, la ventana es válida si la media de la copia en los últimos 25 s del reposo previo (un solo par de lecturas de cgroup) es ≤ T = máx(`ref` + 0,05; 0,13) núcleos, ninguna muestra de 1 s pasa de 0,25 núcleos y las colas de drenaje están en 0 al abrir. Se añade una guarda del parche de descriptores, que la regla vieja no distinguía por CPU (sin parche 0,052 núcleos y 1 659 MiB; con parche 0,048–0,055 núcleos y 95–130 MiB): `memory.current` de `rabbitmq` ≤ 300 MiB al abrir.
- *Regla de drenaje propuesta:* cada segundo tras el cierre, la suma de las colas en 0 durante los últimos 10 s, la media de CPU de la copia en esos 10 s ≤ T y ningún segundo por encima de 0,25 núcleos; máximo 120 s. El tope por segundo evita aceptar un pico real (una ventana de humo tuvo 0,97 núcleos en un segundo con media de 10 s de 0,13).
- *Efecto en el humo:* la regla de reposo propuesta invalida 1 de 16 (el reposo contaminado), frente a 8; la de drenaje, 0 de 16 (drenan en 10–11 s), frente a 1. Reaplicada sobre las muestras de 1 Hz, la regla vieja de drenaje contradice su propio resultado registrado en 3 ventanas: con este ruido depende del azar.
- *En E0:* el arnés registra ya en cada fila las muestras y los contadores necesarios para calcular las dos reglas propuestas sin volver a medir (`lecturas`, muestras de 1 Hz con el CPU de la copia, historia del drenaje). Se calculan las dos versiones de cada regla en todas las ventanas de A, B y C, y se recalculan las constantes con el reposo de B y el turbo apagado (la forma se mantiene: `ref` + 0,05 con suelo, media de 25 s antes de abrir, media de 10 s en el drenaje y tope de 0,25 por segundo). **Prueba provocada** (10 min, al final de C, fuera del análisis): a L40, `queue-master` se escala a 0 durante 60 s y vuelve a 1 al cerrar la ventana; las dos reglas de drenaje deben invalidar esa ventana o esperar hasta vaciar la cola. Ninguna prueba de humo tuvo una cola atascada, así que hoy no está comprobado que alguna de las dos reglas la detecte.
- *Decisión inscrita:* se adopta la regla propuesta si invalida a lo sumo el 5 % de las ventanas de C y detecta la prueba provocada; si no, se mantiene la vieja con 60 s de reposo y se declara.

**Tope:** 5 h. Partes A, B y C con el plan `plataforma/entorno/campana/e0.json`; D con los dos planes citados.

## 5. Reglas de validez

Las de `campana.razones_ventana`:

1. cargador desconectado durante la ventana, o `no_turbo` o EPP distintos de los inscritos;
2. temperatura del paquete por encima de 90 °C;
3. frecuencia media a más del 5 % de la referencia (desde la parte C, con la referencia que fije la parte A);
4. **memoria v2** (`memoria_cgroup.razones_memoria`): PSI `full` del anfitrión o de algún pod medido por encima del 1 % de la ventana, `pswpin` del anfitrión por encima de 256 páginas, `MemAvailable` por debajo de 1 GiB, algún `oom_kill` nuevo en un pod medido o en un nodo, o fallos mayores del espacio de nombres por encima del umbral (en E0 no hay umbral: se informan);
5. RabbitMQ por encima de 0,05 núcleos en los 5 s previos a abrir (regla vigente; E0 calcula en paralelo la regla de reposo propuesta en la parte E y decide cuál se inscribe);
6. copia en espera por encima del 5 % de la activa (solo en D);
7. drenaje no alcanzado en 120 s (ídem, con la regla de drenaje propuesta en la parte E);
8. reinicios, `OOMKilled` o pods que desaparecen;
9. pedidos nuevos en `orders-db` distintos de los HTTP 201 del generador;
10. algún viaje no admitido;
11. **generador:** abortado; o alguna llegada programada en la ventana sin emitir; o retraso de arranque p99 > 50 ms; o menos del 97 % de las llegadas programadas en la ventana admitidas (regla de emisión, `generator.regla_emision`, con `"regla_generador": "emision"` en los planes). La razón lograda/pedida y la probabilidad del sorteo se registran y se informan, y no deciden (enmienda 1, sección 11; antes decía: «abortado, o razón lograda/pedida < 0,97, o retraso de arranque p99 > 50 ms»);
12. **confinamiento:** cpuset de algún nodo o pod fuera de las CPU de los nodos, o afinidad del generador o del arnés fuera de las suyas.

La regla de intercambio de las campañas 2 y 3 se calcula también, de forma retrospectiva y descriptiva, con las muestras de 1 Hz, para informar cuántas ventanas habría invalidado.

## 6. Qué fija E0 (salidas que se inscriben en E1 y en las campañas S)

- **C, L40 y L75.**
- **Frecuencia de referencia:** la mediana de la frecuencia media de las ventanas válidas de la parte C.
- **Umbral de fallos mayores** de la regla de memoria: máx(10, 3 × el máximo de `pgmajfault` del espacio de nombres en las ventanas válidas de C).
- **Reglas de reposo y de drenaje** (parte E): la propuesta con sus constantes recalculadas, o la vigente con 60 s de reposo.
- **Reposo previo:** 30 s si la regla de reposo que se inscriba pasa en al menos el 95 % de las ventanas de C; si no, 60 s.
- **Desviación típica nula por bloque** de cada métrica (parte C) y su uso para revisar el número de bloques de las campañas S (se planifican 12 por regla y sistema; el mínimo para Holm entre seis hipótesis es 8).
- **Costo del reposo** por hora (parte B) para el diseño de S4.

## 7. Criterios de aborto y de revisión

Durante la captura, los de `campana.motivo_aborto`: el generador no cumple la regla de emisión de la razón 11 en dos ventanas seguidas (enmienda 1, sección 11; antes decía «el generador no sostiene la tasa en dos ventanas seguidas», con la razón lograda/pedida), más del 20 % de ventanas inválidas tras ocho, o precondiciones que fallan. Antes de inscribir E1 se revisa el entorno si:

- más del 5 % de las ventanas de C son inválidas;
- hay algún OOM o reinicio;
- el generador no sostiene L75 (con la regla de emisión de la razón 11; enmienda 1);
- la razón de programación de los contadores baja de 0,99 en alguna ventana (multiplexado);
- el confinamiento falla en alguna ventana;
- en D.1, el efecto de R2 nativo en el CPU del par queda fuera de [−25 %, −13 %] (la campaña 3 dio −19,1 %, con desviación típica de 0,62 puntos entre bloques): se investiga antes de seguir.

## 8. Análisis

Descriptivo. Por métrica: diferencias por bloque de C con su media y desviación típica, por nivel; tasa de ventanas inválidas por regla; reposo por ventana; en D, el efecto relativo del bloque en lazo cerrado y en lazo abierto frente al de la campaña 3. Los registros tienen la forma de las campañas 2 y 3, de modo que `analisis_campana3.window_metrics` y `block_differences` se aplican sin cambios a C y a D.

## 9. Desviaciones ya conocidas respecto de las campañas 2 y 3

- Carga abierta a tasa constante en lugar de usuarios en lazo cerrado (salvo D.1).
- Regla de memoria v2 en lugar de la regla de intercambio relativa al reposo.
- Reposo previo de 30 s en lugar de 60 s.
- Kepler fuera de la medición.
- Generador confinado a un núcleo propio y nodos kind confinados a cuatro núcleos: la capacidad no es comparable con la de las campañas anteriores, que usaban los seis.

## 10. Prueba de humo previa (2026-11-14, no confirmatoria)

Hecha con el entorno de este protocolo salvo el estado del anfitrión (turbo activo, EPP `balance_performance`, escritorio abierto) y con la pila de monitoreo completa. Sus datos no entran en E0.

- **Generador:** contra `ss-x` y confinado a las CPU 5 y 11, 20 viajes/s con 0,063 núcleos y 40 viajes/s con 0,12 núcleos, retraso de arranque p99 de 1,3 y 4,4 ms, sin errores. La escalera del arnés sostuvo 30, 40, 50 y 60 viajes/s (razón lograda/pedida entre 0,99 y 1,04, retraso p99 ≤ 1,3 ms) y abortó a 70 y 80 por atraso de más de 1 s.
- **Capacidad indicativa:** latencia p95 del viaje de 0,25, 0,24, 0,48 y 1,49 s a 30, 40, 50 y 60 viajes/s; con el criterio de la parte A, C ≈ 50 viajes/s, L40 ≈ 20 y L75 ≈ 37,5. Con el turbo apagado la capacidad será menor; por eso la fija la parte A y no esta prueba.
- **Temperatura:** con el turbo activo el paquete ronda 92 °C (mediana de 60 lecturas en 12 s) con solo un 14 % de CPU ocupado, y todas las ventanas de la escalera superaron los 90 °C de la regla 2. Es la razón más fuerte para capturar con `no_turbo=1`; si con el turbo apagado el paquete no baja de 70 °C en reposo, hay que revisar la refrigeración antes de E0.
- **RabbitMQ en reposo:** con 15 s de reposo la regla 5 falló en todas las ventanas (0,052–0,056 núcleos), y con 30 s falló también en alguna; el broker consume a ráfagas y una muestra de 5 s es ruidosa. La parte C decide entre 30 y 60 s de reposo (sección 6).
- **Contadores y memoria:** razón de programación 1,0 en todas las ventanas; instrucciones por pedido del espacio de nombres de 0,08–0,09·10⁹ con CPI de 2,0–2,2; ninguna ventana inválida por memoria (PSI `full` del anfitrión ≤ 3,7 ms por ventana, `pswpin` ≤ 2 páginas).
- **Confinamiento:** cumplido en todas las ventanas; los núcleos del generador mostraron 0,17–0,42 núcleos ocupados con el generador gastando 0,08–0,18: el resto es el escritorio, que no se puede confinar sin root.
- **Bloque de juguete:** un bloque ABBA de dos brazos idénticos en `ss-x` a 20 viajes/s (ventanas de 60 s, umbral de temperatura relajado y declarado en el plan `humo-bloque.json`) se completó con todas las mediciones por ventana. Una ventana válida; dos inválidas por la regla de RabbitMQ (0,062 y 0,052 núcleos) y una por drenaje (el CPU de la copia osciló entre 0,04 y 0,18 núcleos durante 90 s con la cola vacía). La diferencia nula del bloque, leída con `analisis_campana3.block_differences` sobre el registro nuevo, fue de +1,8 % en el CPU del espacio de nombres, −0,1 % en el del par y −4,5 % en RAPL `package`: con el turbo activo y el paquete por encima de 90 °C, RAPL no sirve para efectos pequeños, otra razón para `no_turbo=1`. La regla de drenaje y la de RabbitMQ se revisan con la parte C.

## 11. Enmienda 1 (2026-11-15, anterior a toda captura)

Hecha antes de capturar ningún dato de E0 ni de ninguna campaña nueva.

- **Qué cambia.** La regla de validez del generador: la razón 11 de la sección 5, el criterio de «pasa» de la escalera de capacidad de la parte A (sección 4) y el criterio de aborto «dos ventanas seguidas» de la sección 7 (y, con él, el criterio de revisión «el generador no sostiene L75») deciden con la regla de emisión en lugar de la razón lograda/pedida. Una ventana cumple la regla de emisión si el generador emitió todas las llegadas programadas con instante en la ventana, su retraso de arranque p99 es ≤ 50 ms (la misma cota de antes) y al menos el 97 % de esas mismas llegadas fueron admitidas, terminen cuando terminen. Los planes `e0.json`, `e0-capacidad.json` y `e0-replica-c3.json` lo declaran con `"regla_generador": "emision"`; sin esa clave el arnés decide con la regla anterior, de modo que los registros y planes previos se comportan igual. Cada fila guarda qué regla decidió (`generator.regla_decide`).
- **Por qué.** Las llegadas son un proceso de Poisson sorteado de antemano, y la regla anterior compara los viajes terminados en la ventana con la media `λT`: invalida la ventana cuando el sorteo dio menos del 97 % de esa media aunque el generador emita cada llegada a su hora y el sistema conteste todas. `documentacion/mejora/entorno/regla-generador.md` lo calcula de forma exacta: en las ventanas de 60 s de la parte A fallarían por puro sorteo el 14,6 % de las ventanas a 20 viajes/s, el 9,9 % a 30, el 6,9 % a 40, el 4,9 % a 50 y el 3,5 % a 60, y aunque la capacidad real superara 70 viajes/s la escalera se detendría antes con una probabilidad del 36 %, con C, L40 y L75 subestimados. En las ventanas de 180 s la probabilidad de invalidar una ventana por azar es del 3,48 % a 20 viajes/s y del 1,32 % a 30. La regla de emisión no depende del número de llegadas sorteadas (su probabilidad de invalidar por azar es cero) y sigue detectando un generador que se queda atrás (llegadas sin emitir, retraso y aborto por atraso de más de 1 s) y un sistema que no atiende (menos del 97 % de las llegadas admitidas, y la latencia p95 de la parte A).
- **Lo que se mantiene.** La regla anterior se sigue calculando en cada ventana (`generator.sustained`, con la razón lograda/pedida y el retraso p99) y se informa. La parte E informa con `plataforma/entorno/reglas_e0.py`, para las ventanas de A, B y C, cuántas ventanas invalida cada regla, si el criterio de aborto habría saltado con cada una y la capacidad C que da la escalera con cada una. Nada más del protocolo cambia.
