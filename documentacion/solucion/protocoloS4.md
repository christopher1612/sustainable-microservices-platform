# Protocolo S4: R3 sobre el caso construido «estado del envío»

**Estado: inscrito el 2026-11-17, antes de capturar.** Decisiones al inscribir: 8 bloques en lugar de 12 (decisión de los autores previa a la captura, sección 4) y la regla de reposo y de drenaje de E0 con la referencia propia de esta copia, medida el 2026-11-17 (sección 11): `ref_nucleos` = 0,0536 núcleos, umbral T = máx(ref + 0,05; 0,13) = 0,1300. `s4.json` lleva `"reglas_e0": {"ref_nucleos": 0.0536}` y ya no su drenaje propio. Se prevé que la captura no quepa en un solo lugar: puede detenerse entre ventanas y reanudarse con el mismo registro; en cada arranque el arnés vuelve a exigir las precondiciones, prepara el Redis de sesiones, asegura las cuentas y anota el anfitrión (`meta.arranques`), y el tope de horas cuenta desde cada arranque. La α (W por núcleo) queda decidida: la de la calibración de la propia campaña (paso `cal` de `s4.json`), como fija §6.5, con su intervalo propagado; las calibraciones de E1 y S2 se informan como contraste. De E0 toma el nivel L40 = 18 viajes por segundo, la frecuencia de referencia (2 507 475 kHz) y el umbral de fallos mayores (10). La regla de frecuencia no se aplica a las ventanas del nivel de reposo (`"frecuencia_sin_carga": false` en `estado_esperado`): sin carga, la frecuencia media del anfitrión queda un 10–11 % por debajo de la referencia de E0, medida con carga (`s1.md` §4). Imagen `tesis-envio:1.0`: `sha256:30d0ca3206f6dc2b223774d302d5af5ec1451ea4f65e6fbaaa61e6ce27473bca` en los tres nodos. Lo que se aparte de él durante la captura se informa como desviación. Rige el protocolo E0 (`protocoloE0.md`) en todo lo que este no cambia: entorno, reparto de CPU, generador, ventana, mediciones y reglas de validez. Hereda de E1 la regla de validez «pasos sin respuesta» (`protocoloE1.md` §5; `"regla_pasos_sin_respuesta": true` en el plan) y la preparación del Redis de sesiones antes de cualquier comprobación fuera del arnés.

**S4 es un caso construido y se declara así.** Sock Shop no contiene sondeo periódico entre servicios de aplicación (`documentacion/mejora/investigacion/10-sock-shop-campanas.md` §5.1). R3 se evalúa sobre un espécimen que añade al flujo de compra un estado de envío, consultado por sondeo o notificado por la cola existente. El espécimen reutiliza anclajes del código original (la cola `shipping-task` que `shipping` llena con un mensaje por pedido, el papel de consumidor de despacho de `queue-master`, cuyo manejador no hace nada, y la consulta de estado de envío que `shipping` expone como esqueleto), pero el patrón de sondeo se introdujo para el experimento. Sus resultados informan el mecanismo y el punto de cruce de la regla, no la prevalencia del antipatrón.

## 1. Pregunta, hipótesis y métricas

- **Pregunta:** ¿cuánto CPU cuesta cada sondeo de un punto de consulta de estado cuando no hay cambios, cuánto cuesta el consumidor avisado por la cola en reposo, y qué pasa bajo carga, cuando cada sondeo trae muchos cambios y el aviso cuesta un mensaje por cambio (punto de cruce λ* ≈ c_sondeo · f / c_aviso, `02-catalogo.md` §2.3)?
- **Factor** (banderas en caliente, sección 2): modo del consumidor, aviso o sondeo con periodo T ∈ {1000, 200, 50} ms (f ∈ {1, 5, 20} Hz). 1 Hz es el rango realista; 5 y 20 Hz son supra-realistas y sirven para la pendiente y para tener señal; se declara así.
- **Niveles:** reposo (ventana sin carga) y L40 = 18 viajes por segundo (E0).
- **Hipótesis inscritas**, sobre la métrica principal:
  - **H1, costo del sondeo en reposo:** la pendiente del CPU por segundo del espacio de nombres frente a f es positiva;
  - **H2, aviso frente a sondeo realista en reposo:** el CPU por segundo del espacio de nombres con aviso es menor que con T = 1000 ms;
  - **H3, bajo carga** (bilateral): el CPU por pedido del espacio de nombres con aviso difiere del de T = 1000 ms. El signo no se predice: el informe 10 §5.3 anticipa que el aviso cuesta más bajo carga (un mensaje y una actualización por pedido frente a un sondeo por segundo que trae unos 20 cambios), y la prueba previa mostró el par `envios` + `seguimiento` más barato con aviso a 5 viajes por segundo (sección 10), pero sin el costo de `rabbitmq`.
- **Métricas, en jerarquía** (cada una se contrasta solo si la anterior rechaza):
  1. **principal:** CPU-segundos del espacio de nombres por segundo (reposo) o por pedido completado (L40);
  2. energía: en L40, RAPL `package` por pedido; en reposo, **modelada** como α · ΔCPU (no se contrasta con RAPL; RAPL se informa como descriptivo, sección 9);
  3. CPU del par `seguimiento` + `envios`, y de `rabbitmq`, que soporta los avisos.
- **Estimaciones de mecanismo** (se informan con intervalo, no son hipótesis): costo por sondeo en reposo (pendiente del CPU del par frente a f, en CPU-ms por sondeo); costo por cambio con aviso bajo carga (par + `rabbitmq`); punto de cruce λ* con los dos costos medidos; retraso con que el consumidor conoce cada despacho (obsolescencia) por modo.
- **Predicciones de magnitud** (indicativas): unos 0,7 ms de CPU del par por sondeo (prueba previa; el informe 10 preveía 1,2–1,5 ms para servicios Java); en reposo el par pasa de ~0,0005 núcleos con aviso a ~0,002 con 1 Hz y ~0,015 con 20 Hz, es decir, ΔP modelada de unos 5 mW a 1 Hz y 45 mW a 20 Hz con α = 3,08 W por núcleo (la de la campaña 3, a recalibrar en E0). Retraso esperado: ~T/2 con sondeo, ~1 ms con aviso.

## 2. Brazos y comprobaciones de manipulación

Una sola copia, `ss-x`, con el caso construido (`plataforma/entorno/campana/ss-x-s4/`, componente `plataforma/refactor/s4/`): `envios` y `seguimiento` (imagen `tesis-envio:1.0`) y `queue-master` en cero réplicas, porque `envios` ocupa su papel de consumidor de `shipping-task`.

- **`envios`** (el proveedor `v` de R3): consume `shipping-task` y registra cada envío como despachado (demora 0), con número de secuencia; expone `GET /envios/estado?desde=N` (los cambios posteriores a N y el último número) y `GET /envios/{id}`; con `modo` aviso publica además cada cambio en el exchange fanout `envios-estado` de RabbitMQ.
- **`seguimiento`** (el consumidor `u`): con sondeo, `GET /envios/estado?desde=<cursor>` cada `periodo_ms`, haya cambios o no (sondeo de un feed a tasa constante, por una conexión HTTP persistente); con aviso, sin temporizador, consume la cola `seguimiento-avisos` ligada a `envios-estado` (la cola existe en los dos modos y en sondeo queda vacía). Aplica cada cambio una vez y mide su retraso (instante de aplicación menos instante de despacho; los contenedores comparten el reloj del anfitrión). Al pasar a aviso hace una consulta de reconciliación.
- Las banderas se fijan con `POST /admin/brazo` y se leen con `GET /admin/estado` en el puerto 8080 de cada pod; el arnés las fija y comprueba antes de cada ventana.

| Brazo | `modo` | `periodo_ms` | Sondeos por segundo | Avisos por pedido (L40) | Cambios aplicados por pedido (L40) |
|---|---|---|---|---|---|
| `aviso` | aviso | — | 0 | 1 | 1 |
| `s1000` | sondeo | 1000 | 1 | 0 | 1 |
| `s200` | sondeo | 200 | 5 | 0 | 1 |
| `s50` | sondeo | 50 | 20 | 0 | 1 |

- **Comprobación al inicio y al final** (pasos `comprobar-inicio` y `comprobar-fin`, `plataforma/refactor/s4/prueba.py comprobar`): para cada brazo, banderas fijadas y leídas; silencio de 30 s en el que los sondeos por segundo deben ser 1000/T ± 5 % (0 con aviso, con 0 consultas servidas por `envios`) y las consultas servidas deben coincidir con los sondeos; y una carga corta (2 viajes por segundo, 15 s) tras la que cada pedido debe haber llegado al consumidor exactamente una vez (pedidos 201 = mensajes consumidos = cambios = cambios aplicados, cursor = último), sin sondeos en el brazo de aviso. Si falla al inicio, se aborta.
- **En cada ventana** (contadores estructurales del arnés, `contadores` de `s4.json`): el arnés lee el estado de `seguimiento` y de `envios` antes de abrir y después de cerrar y guarda su diferencia. La ventana es inválida (regla **manipulación**) si los sondeos o las consultas por segundo se apartan de 1000/T en más del 5 %, si hay algún sondeo o consulta con aviso, algún aviso con sondeo, algún duplicado o error de consulta, o, en L40, si los cambios aplicados o los mensajes consumidos por pedido se apartan de 1 en más de 0,05 o los avisos por pedido (brazo `aviso`) también. El retraso medio por ventana sale de la diferencia de `retraso_suma_ms` entre `cambios_aplicados`, con el histograma acumulado por cubetas.

## 3. Declaraciones que pide la especificación (R3, `02-catalogo.md` §2.3 y G4)

- **Alcance:** (`seguimiento`, `envios`, `GET /envios/estado`). Es un punto de acceso de aplicación, distinto de la ruta de salud (`/salud`, sonda de disponibilidad cada 10 s) y de la telemetría. El predicado se evalúa **por punto de acceso**, no por arista: `seguimiento → envios` solo lleva este punto, así que aquí coinciden, pero se declara la clave por la corrección de `01-modelo-y-predicados.md` §1.4.5.
- **Observabilidad:** cada sondeo es un span CLIENT de `seguimiento` con `http.method`, `http.url` (con la consulta), `http.status_code`, tamaños, `http.response.hash` (sha256 del cuerpo: huella de tipo hash) y `host.name` (instancia); cada consulta servida, un span SERVER de `envios`. Los avisos llevan spans PRODUCER (`envios`) y CONSUMER (`seguimiento`) enlazados por cabeceras B3 en el mensaje. Las trazas se encienden solo en los censos (bandera `trazas`); las ventanas de medición van sin trazas.
- **Ventana de silencio:** el censo estructural (`prueba.py censo`) usa meseta con carga y silencio de 60 s (= D_s,min). φ_nc se calcula comparando cada respuesta con la anterior del alcance (la URL cambia con el cursor; la «misma lectura» es la consulta del alcance).
- **Lo que registra cada ventana** (además de las diferencias por servicio; detalle en `documentacion/mejora/entorno/captura.md`): lecturas por pod en la apertura y en el cierre de `cpu.stat` completo (`nr_periods`, `nr_throttled`, `throttled_usec`), de la memoria (con muestras de `memory.current` cada 5 s) y de instrucciones, ciclos y ciclos de referencia con `time_enabled` y `time_running`; nodo, uid, cgroup y límite de CPU de cada pod; RAPL con `energy_uj` en los dos bordes y `max_energy_range_uj`; volcados de `kubectl get deploy,pods,nodes[,hpa] -o json` al abrir y al cerrar, con su SHA-256; SHA-256 del registro del generador y la distribución de claves usada. La cabecera guarda el estado del anfitrión y el resultado completo de las precondiciones. Las ventanas sin carga del brazo de reposo llevan el estado real del trazado (`tracing`), que hasta ahora se escribía siempre falso; van sin trazas, como las demás ventanas de medición. Los volcados de manifiestos de apertura y cierre dan a G4 la evidencia de que `queue-master` sigue en cero réplicas y `envios` y `seguimiento` en una durante cada ventana.
- **G4 (política operacional):** no hay HPA, `ScaledObject` ni VPA en el espacio de nombres, las réplicas no varían (volcado de manifiestos al inicio y al final) y el patrón del alcance no es operacional: es sondeo de aplicación. Declaración: `{operacional: falso}`. Las sondas de disponibilidad (`/salud`) quedan fuera del alcance.
- **Postcondición:** con aviso, n_s = 0 en el alcance (prueba previa: n_m = n_s = 0, el alcance deja de existir). La arista de aviso es visible en las trazas como spans PRODUCER/CONSUMER, pero **no para el motor**: `dependencias/aristas.py` excluye `rabbitmq` y solo construye aristas desde spans cliente HTTP; la intervención declara que la arista de aviso no es visible en E.
- **Política de entrega:** cola y exchange no durables y confirmación automática, como `shipping-task` en upstream. Un aviso perdido (reinicio del broker) se recupera con la consulta de reconciliación al pasar a aviso, no durante una ventana; la regla de reinicios invalida la ventana si el broker se reinicia.
- **Diferencias con el diseño del informe 10 §5.2**, que proponía cambiar `queue-master`, `shipping` y `orders` (Java): el consumidor es un servicio nuevo (`seguimiento`) en lugar de `orders`, y `envios` sustituye a `queue-master` en lugar de cambiar `queue-master` y `shipping`. Así ninguna imagen de upstream cambia (la equivalencia de E1 no se toca) y la composición del espacio de nombres es la misma en los cuatro brazos. Consecuencia: el espacio de nombres de S4 tiene un pod Java menos y dos Python más que el de las demás campañas; los valores absolutos del espacio de nombres no se comparan entre campañas.

## 4. Diseño en bloques

- **Bloque:** para cada nivel, cuatro ventanas contiguas, una por brazo, en una secuencia de Williams de cuatro tratamientos; el orden de los niveles dentro del bloque se baraja; las cuatro secuencias se asignan por rondas barajadas con la semilla (`campana.plan_bloques`, diseño `williams`). Semilla **20261121**.
- **Ventana de reposo** (nivel `reposo`, `sin_carga` en el plan): 30 s de reposo con las banderas ya fijadas más 30 s sin carga en lugar de la rampa, 180 s medidos, mismas lecturas y reglas que una ventana con carga.
- **Ventana con carga:** la de E0 (reposo 30 s, rampa 30 s, 180 s medidos).
- **Calentamiento:** 900 s a 10 viajes por segundo repartidos entre los cuatro brazos tras desplegar.
- **Bloques:** 8 (8 unidades de reposo y 8 de carga), dos rondas completas de las cuatro secuencias de Williams. El borrador fijaba 12; la reducción es una decisión de los autores del 2026-11-17, tomada antes de inscribir y de capturar (abajo).
- **Parada inscrita:** 8 bloques; un bloque con alguna ventana inválida en un nivel se repite una vez al final. **Tope:** 10 h.
- **Drenaje:** colas `shipping-task` y `seguimiento-avisos` vacías y la regla de drenaje de E0 (`e0.md`, parte E) con la referencia propia de S4 (T = 0,1300 núcleos; sección 11). El borrador usaba un umbral propio de 0,15 núcleos, que se retira al inscribir.
- **Duración estimada:** 64 ventanas (32 de reposo de ~4,25 min y 32 con carga de 4,43 min) ≈ 4,6 h, más despliegue y calentamiento (0,3 h), las dos comprobaciones (0,3 h), la calibración (0,1 h) y la vuelta a `ss-x` (0,1 h): **≈ 5,4 h**. Cada repetición de bloque suma unos 0,6 h.
- **Decisión previa a la captura (2026-11-17): de 12 a 8 bloques.** Por plazo, los autores reducen a 2/3 los bloques de las campañas aún no inscritas; S4 lo estaba en borrador y no se había capturado ninguna ventana confirmatoria, así que la decisión no depende de ningún resultado de S4. Justificación de potencia:
  - En las campañas ya capturadas con este diseño la precisión sobra frente a los efectos esperados: en S2 (22 unidades) el IC 95 % de H1 en el espacio de nombres tiene un semiancho de unos 0,15 puntos frente a un efecto de −4,2 % (`s2Resultados.json`), y en S3 (12 unidades) el de su H1 es del mismo orden (`s3Resultados.json`). Con 8 unidades el semiancho crece en torno a √(12/8) ≈ 1,22 veces.
  - Con 8 unidades la prueba exacta por cambio de signo sigue pudiendo rechazar bajo Holm: el menor p alcanzable es 1/256 ≈ 0,004 unilateral (H1, H2) y 2/256 ≈ 0,008 bilateral (H3), ambos por debajo del nivel más exigente de Holm entre tres hipótesis (0,05/3 ≈ 0,017).
  - H1 es una pendiente por unidad sobre cuatro frecuencias y su señal en el par (≈ 0,7 ms por sondeo en la prueba previa, de 0,0005 a 0,015 núcleos entre aviso y 20 Hz) es grande frente al ruido del par. H2 ya tenía poca potencia en el espacio de nombres con 12 bloques por el ruido de `rabbitmq` (sección 9); con 8 tiene menos, y un no rechazo se lee como indica la sección 7.
  - Las unidades se mantienen equilibradas: 8 bloques son dos rondas completas de las cuatro secuencias de Williams en cada nivel.
- **Plan exacto:** `plataforma/entorno/campana/s4.json`.

## 5. Reglas de validez

Las de E0 (`protocoloE0.md` §5), salvo la de copia en espera, con el drenaje de la sección 4, más **banderas** y **manipulación** (sección 2). Rige la regla de reposo de la copia de E0 (`e0.md`, parte E) con la referencia propia de S4, 0,0536 núcleos (sección 11); la regla anterior de RabbitMQ deja de aplicarse. Una unidad bloque × nivel entra en el análisis solo si sus cuatro ventanas son válidas.

## 6. Análisis (inscrito)

1. **H1:** por unidad de reposo, pendiente de Theil–Sen del CPU por segundo del espacio de nombres frente a f ∈ {0, 1, 5, 20} Hz (aviso como f = 0); prueba de aleatorización por cambio de signo de las pendientes, unilateral (> 0). El costo por sondeo es esa pendiente (CPU-s por sondeo), con intervalo al 95 % por bootstrap de las unidades; se estima igual con el par y con `rabbitmq` por separado.
2. **H2:** por unidad de reposo, log(y_aviso / y_s1000); Hodges–Lehmann con intervalo de Walsh; aleatorización por cambio de signo, unilateral (< 0).
3. **H3:** por unidad con carga, log(y_aviso / y_s1000) del CPU por pedido; Hodges–Lehmann e intervalo; aleatorización bilateral.
4. **Multiplicidad:** Holm entre H1–H3 con α = 0,05 sobre la métrica principal; dentro de cada hipótesis, la jerarquía de la sección 1. H1 entra en la familia entre reglas y sistemas de `documentacion/mejora/04-evaluacion-experimental.md` §4.6.
5. **Energía en reposo:** ΔP = α · ΔCPU con la α de la calibración de la campaña (paso `cal`) y su intervalo propagado; RAPL en reposo se informa como descriptivo y no se contrasta.
6. **Punto de cruce:** c_sondeo (CPU por sondeo en reposo, del punto 1) y c_aviso (CPU por cambio con aviso bajo carga menos el reposo del aviso, par + `rabbitmq`); λ* = c_sondeo · f / c_aviso para cada f, con intervalo por bootstrap conjunto de las unidades. Se informa también el contraste directo de H3 en L40 frente a la predicción de λ*.
7. **Obsolescencia:** retraso medio y cuantiles por cubeta por brazo en L40, como compromiso de la regla (esperado ~T/2 con sondeo, ~1 ms con aviso).
8. **Descriptivos:** contrastes por servicio, contrastes de s200 y s50 frente a aviso en los dos niveles, sondeos sin cambio por segundo, y la sensibilidad sin el primer bloque.

## 7. Criterios de lectura

- **H1 rechaza:** el sondeo en reposo tiene un costo medible por sondeo; la cifra de mecanismo es la pendiente. Si solo el par la muestra (el espacio de nombres no rechaza), se informa como costo del mecanismo, no como efecto en el sistema.
- **H2 no rechaza:** con 1 Hz el ahorro en reposo es menor que el ruido del espacio de nombres (dominado por `rabbitmq`); se informa la energía modelada como cota y se dice explícitamente que es modelada.
- **H3:** el signo y λ* dicen si el aviso conviene bajo la carga del caso. Si el aviso cuesta más con carga, R3 conviene solo por debajo de λ*; esa es la condición que la regla debe declarar.
- Un brazo con manipulación fallida en varias ventanas (sondeos fuera de tasa, avisos perdidos) se investiga antes de interpretar.

## 8. Criterios de aborto

- Antes de capturar: la comprobación inicial falla; el drenaje no cierra en 120 s en el piloto.
- Durante la captura: los de `campana.motivo_aborto`, equivalencia funcional rota (cambios aplicados por pedido fuera de 1 ± 0,05 en dos ventanas seguidas de un mismo brazo), las precondiciones y el tope de horas.

## 9. Límites y pendientes

- **Caso construido.** Véase el inicio. El costo por sondeo es el de un cliente y un servidor HTTP de la biblioteca estándar de Python con una conexión persistente, no el de Spring; vale como mecanismo, no como magnitud de Sock Shop.
- **Energía en reposo.** RAPL no la resuelve: el efecto a 1 Hz (unos 5 mW modelados) está muy por debajo del efecto mínimo detectable de RAPL con 10 bloques (unos 0,14 W, informe 10 §5.3; con 8, unos 0,16 W); la energía en reposo se informa modelada a partir del CPU. Quizá 20 Hz dé alguna señal descriptiva.
- **Ruido de `rabbitmq` en reposo.** En la prueba previa el CPU de `rabbitmq` en reposo varió entre 0,020 y 0,047 núcleos entre ventanas de 45 s, del orden del efecto de 20 Hz y 20 veces el de 1 Hz en el par: H2 tiene poca potencia en el espacio de nombres.
- **Motor.** La arista de aviso no es visible para el motor (sección 3); el predicado de R3 sí puede evaluarse por punto de acceso con los spans CLIENT de `seguimiento`, pero la relectura de la plataforma aún no lee `http.response.hash` como huella (fuera de este cambio).
- **Composición del espacio de nombres:** véase la sección 3.

## 10. Prueba previa (2026-11-14, no confirmatoria)

En `ss-x` con `ss-x-s4` (turbo activo, sin carga de fondo; `plataforma/refactor/s4/prueba.py`):

- **Silencio** (30 s sin carga): aviso, 0 sondeos y 0 consultas servidas; T = 1000 ms, 0,994 sondeos por segundo; T = 200 ms, 4,978 por segundo; T = 50 ms pasó la comprobación del plan (20 por segundo ± 5 %).
- **Equivalencia funcional** (2 viajes por segundo durante 15 s, 34 pedidos por modo): en los tres modos probados los 34 pedidos llegaron al consumidor una sola vez (34 mensajes consumidos, 34 cambios, 34 aplicados, 0 duplicados); con aviso, 34 avisos y 0 sondeos. Retraso medio: aviso 0,82 ms (p50 0,74 ms, p95 1,07 ms); T = 1000 ms, 576 ms; T = 200 ms, 97 ms (cerca de T/2).
- **Predicado de R3 sobre las trazas** (2 viajes por segundo, meseta de 31 s y silencio de 60 s): con T = 1000 ms, n_m = 31, n_s = 60, λ_m = 0,998 y λ_s = 1,000 por segundo, q̂ = 1,002, φ_nc 0,03 en la meseta y 0,98 en el silencio, coeficiente de variación de los intervalos 0,0001: R3 se satisface. Con aviso, n_m = n_s = 0 (el alcance no existe: postcondición) y 58 spans PRODUCER y 58 CONSUMER, todos enlazados.
- **Reposo** (ventanas de 45 s tras 15 s de asentamiento, solo para dimensionar): CPU del par `envios` + `seguimiento` 0,00045 núcleos con aviso, 0,0020 con 1 Hz, 0,0032 con 5 Hz y 0,0149 con 20 Hz; pendiente de 1 a 20 Hz ≈ 0,68 ms por sondeo (≈ 0,78 de 5 a 20 Hz). `rabbitmq`: 0,025, 0,047, 0,020 y 0,024 núcleos; espacio de nombres: 0,040, 0,076, 0,035 y 0,054. El ruido de `rabbitmq` domina el espacio de nombres. En el humo del arnés (ventanas de 30 s) el par en reposo dio 0,0085 núcleos con 5 Hz y 0,0010 con aviso, el doble o el triple que en la prueba anterior: la variabilidad entre ventanas cortas es grande.
- **Arnés** (humo de un bloque con aviso y T = 200 ms, ventanas de 30 s, nivel de 5 viajes por segundo): los contadores por ventana dieron 5,00 sondeos por segundo en reposo y con carga con T = 200 ms, 0 con aviso, y 0,98–1,01 cambios aplicados y avisos por pedido; ninguna ventana se invalidó por manipulación. Bajo carga, el par gastó 0,27–0,28 CPU-s por ventana con T = 200 ms y 0,15–0,16 con aviso (sin contar `rabbitmq`). La primera versión normalizaba por la duración de la ventana y no por el intervalo entre lecturas, y daba 5,6 sondeos por segundo; se corrigió antes de este resultado.
- **Paso de comprobación del plan:** `prueba.py comprobar --plan s4.json` terminó sin fallos con los cuatro brazos.

## 11. Preparación antes de inscribir

1. **Referencia de reposo** (`plataforma/entorno/campana/s4-referencia-reposo.json`, no confirmatoria; unos 50 min):
   - Se despliega `ss-x-s4` y se calienta 300 s a 10 viajes por segundo.
   - Cada brazo (aviso, sondeo a 1 000, 200 y 50 ms) mide una ventana sin carga de 180 s con sus banderas, en dos rondas de orden inverso. Rigen la regla anterior de reposo y de drenaje y la exención de frecuencia en las ventanas sin carga.
   - Al terminar, la copia vuelve a `ss-x`.
   - Fija `ref_nucleos` de S4: el máximo, entre brazos, de la mediana del CPU de la copia en sus dos ventanas. T = máx(ref + 0,05; 0,13) admite así el consumo propio del sondeo más rápido y sigue detectando un reposo contaminado de 0,05 núcleos más.
   - Con ese valor, `s4.json` pasa a `"reglas_e0": {"ref_nucleos": …}`, se elimina su drenaje propio (`drenaje_nucleos` 0,15) y el protocolo se inscribe.
   - Si algún brazo diera un reposo inestable (diferencia entre rondas mayor que 0,02 núcleos), se informa y se decide antes de inscribir.
   - **Resultado (2026-11-17, kernel 7.2.11-arch1-1):** CPU de la copia en reposo, mediana por brazo en núcleos: aviso 0,0399 (rondas 0,0400, 0,0398); s1000 0,0400 (rondas 0,0407, 0,0393); s200 0,0433 (rondas 0,0442, 0,0424); s50 0,0536 (rondas 0,0540, 0,0531). Las ocho ventanas fueron válidas y ningún brazo pasó de 0,02 núcleos entre rondas. `ref_nucleos` = 0,0536; T = 0,1300. Cálculo: `plataforma/entorno/referencia_reposo_s4.py`; registro anonimizado `s4ReferenciaReposoRegistro.json.gz` y resultado `s4ReferenciaReposo.json`.
2. **α:** sin preparación propia (estado, arriba).
3. **Cuentas y sesiones:** el arnés prepara el Redis de sesiones y asegura las cuentas en cada arranque, también al reanudar con el mismo registro (por ejemplo, tras detener la captura entre ventanas o tras un reinicio), y anota cada arranque en `meta.arranques`.


## 12. Desviación durante la captura: tolerancia de la regla de frecuencia

- **Qué pasó (2026-11-17).** El primer arranque abortó tras el bloque 1 por el criterio general (25 % de ventanas inválidas tras ocho; máximo 20 %). Las dos inválidas fueron ventanas de L40 de los brazos s200 y s1000, con la frecuencia media del anfitrión un 5,9 % y un 7,1 % por debajo de la referencia de E0 (tolerancia 5 %). La temperatura máxima fue de 55–56 °C y `no_turbo` y `epp` se mantuvieron: no hubo estrangulamiento ni cambio de gobernador.
- **Causa.** La frecuencia media del anfitrión sigue a su ocupación: con `no_turbo` y la política `performance`, los núcleos ociosos bajan de frecuencia. En S4 los brazos difieren en CPU por diseño (el sondeo a 1 000 ms gasta menos que a 50 ms: 166,7 frente a 177,4 s de CPU en sus ventanas de L40), y la copia `ss-x-s4` tiene menos carga que la de E0. Ya en S2 la mediana a L40 quedó un 3,0 % por debajo y el percentil 10 un 5,0 %. Con la tolerancia de 5 %, la regla invalidaría sobre todo las ventanas de los brazos que ahorran CPU, es decir, dependería del propio efecto que S4 mide.
- **Cambio.** Para S4 la tolerancia de la regla de frecuencia pasa a 10 % (`"tolerancia_frecuencia": 0.10` en `estado_esperado`), por debajo de la caída que produce el reposo completo (10–11 %, `s1.md` §4). Siguen vigentes las reglas de temperatura, `no_turbo` y `epp`, que son las que detectan un estrangulamiento o un cambio de gobernador. El resto del protocolo no cambia.
- **Registro.** El cambio altera la huella del plan, así que la captura se reinicia con un registro nuevo. El registro abortado (bloque 1) se conserva fuera del análisis, sin usarse para ninguna estimación.
