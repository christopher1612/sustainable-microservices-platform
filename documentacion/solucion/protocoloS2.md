# Protocolo S2: descomposición de R2 en agregación y lectura descartada

**Estado: inscrito el 2026-11-16, antes de capturar.** Decisiones al inscribir: rigen los parámetros de E0 y la regla «pasos sin respuesta» de E1; el arnés prepara el Redis de sesiones y registra las cuentas al empezar y tras desplegar, antes de las comprobaciones del plan; Prometheus sigue a 0 réplicas (estado de captura tras E1) y la campaña no lo usa; una sola copia. Se inscribe después de E0 y E1, con los datos de E0 y E1 ya incorporados. **E1 dio equivalencia** (`e1.md`): CPU del espacio de nombres por pedido B/A − 1 = −0,33 %, IC 90 % [−0,45 %; −0,15 %], margen ±1 %, 18 bloques; la medición por bandera en una sola copia queda permitida (`protocoloE1.md` §7). Imágenes: las de E1, `tesis-orders-x:0.4.7` `sha256:1f9bfaba852ac81a18146eed5dadccb2e753a46fa2b73a72d3e026dc9fe6a660` y `tesis-user-x:0.4.7` `sha256:de87f9773ccfc0998ae79c15af6234d13b04ff0749440658cb5db5d0f0a943ec`; si se reconstruyen, E1 no las cubre y hay que repetir la comprobación. Advertencia de E1 que se declara: con las banderas por defecto, `orders` gasta un 4,9 % menos de CPU por pedido que en la imagen original (secundaria fuera de margen) y el par un 2,2 % menos, con las mismas instrucciones; los efectos de esta campaña se miden frente a su brazo de referencia con banderas, no frente a la imagen original. Hereda de E1 la regla de validez «pasos sin respuesta» (`protocoloE1.md` §5; `"regla_pasos_sin_respuesta": true` en el plan) y la preparación del Redis de sesiones antes de cualquier comprobación fuera del arnés. De S1 (`s1.md`): el grafo completo de una sola fuente y 7 peticiones a `user` por pedido en la referencia (4 del front-end y 3 de `orders`), con resolución temporal de 1 µs en el front-end, `user`, `catalogue` y `payment` y de 1 000 µs en los servicios Java.

**Parámetros de E0** (`e0.md`, `e0Resultados.json`): C = 45 viajes por segundo, L40 = 18 y L75 = 34; frecuencia de referencia 2 507 475 kHz (mediana de las ventanas de la parte C); umbral de fallos mayores del espacio de nombres 10; reposo previo de 30 s; reglas de reposo y de drenaje de E0 (`reglas_e0` en el plan: media del CPU de la copia en los últimos 25 s del reposo ≤ T, ningún segundo por encima de 0,25 núcleos, colas vacías al abrir y RabbitMQ ≤ 300 MiB; drenaje cuando los últimos 10 s tienen la cola registrada y vacía, media ≤ T y ningún segundo por encima de 0,25; T = máx(0,0407 + 0,05; 0,13) = 0,13 núcleos). Sustituyen a la regla de reposo de RabbitMQ en 5 s y al drenaje por debajo de 0,1 núcleos. Lo que se aparte de él durante la captura se informa como desviación. Rige el protocolo E0 (`protocoloE0.md`) en todo lo que este no cambia: entorno, reparto de CPU, generador, ventana, mediciones y reglas de validez.

**Condición previa:** E1 declara equivalencia entre la imagen con banderas en su valor por defecto y la imagen original. Sin ella, S2 no se captura por bandera y vuelve al diseño de dos copias con rotaciones.

## 1. Pregunta, hipótesis y métricas

- **Pregunta:** del ahorro que la campaña 3 atribuyó a R2 nativo (−19,1 % del CPU del par por pedido a 10 usuarios), ¿cuánto se debe a la agregación de las tres lecturas de `orders` a `user` y cuánto a que la lectura agregada no repite la carga de direcciones y tarjetas que `user` hace y descarta (`documentacion/mejora/investigacion/10-sock-shop-campanas.md` §3.3 y §6.3)? S2 sirve además como repetición confirmatoria del efecto de R2 con la metrología nueva.
- **Factores** (banderas en caliente, sección 2): agregación (A: apagada / encendida) y lectura descartada (L: encendida = comportamiento original / apagada = corregida).
- **Hipótesis inscritas**, sobre la métrica principal y con el signo predicho:
  - **H1, efecto principal de la agregación** < 0;
  - **H2, efecto principal de la corrección de la lectura descartada** < 0;
  - **H3, interacción** > 0 en escala logarítmica (subaditividad): la agregación ya evita las dos consultas descartadas de la lectura de `orders`, de modo que con agregación la corrección solo ahorra las cuatro del front-end;
  - **H4, efecto simple de la agregación** (brazo `r2` frente a `ref`) < 0: es la repetición de R2 nativo.
- **Métricas, en jerarquía** (cada una se contrasta solo si la anterior rechaza para esa hipótesis):
  1. **principal:** CPU-segundos del espacio de nombres por pedido completado en la ventana (`cpu.stat` de cada pod en los bordes exactos de los 180 s);
  2. energía del paquete por pedido (RAPL `package`);
  3. CPU-segundos del par `orders` + `user` por pedido.
  
  Las **instrucciones por pedido** del espacio de nombres y del par (`perf_event_open` por cgroup) se informan junto a cada una como lectura independiente de la frecuencia, con su intervalo; no forman parte de la jerarquía.
- **Predicciones de magnitud** (indicativas, no inscritas como umbrales; informe 10 §3.1 y §6.3): por viaje, la corrección quita 6 de 17 consultas a `user-db` y la agregación 2 peticiones de `orders` y 2 consultas; en la campaña 3 la agregación nativa bajó el CPU del par unos 2,3 ms por pedido (≈ 4 % del espacio de nombres) y la corrección rondaría 0,7 ms en `user-db` más la decodificación en `user` (≈ 1–2 %).

## 2. Brazos y comprobaciones de manipulación

Una sola copia, `ss-x`, con las imágenes con bandera (`plataforma/entorno/campana/ss-x-banderas/`). Las banderas se fijan con `POST /admin/brazo` y se leen con `GET /admin/estado` en cada pod (puerto 8080 en `orders`, 80 en `user`), sin reiniciar; el arnés las fija y comprueba antes de cada ventana (`campana.fijar_banderas`).

| Brazo | `orders` | `user` | Peticiones a `user` por pedido directo | Consultas a `user-db` por pedido directo (clientes, direcciones, tarjetas) | Bytes de cuerpo que recibe `orders` por pedido |
|---|---|---|---|---|---|
| `ref` | `agregacion` apagada, `proyeccion` apagada | `lectura_descartada` encendida, `proyeccion` apagada, `relleno_kib` 0 | 3 | 1, 2, 2 | 874 |
| `ld` | igual que `ref` | `lectura_descartada` apagada | 3 | 1, 1, 1 | 874 |
| `r2` | `agregacion` encendida | igual que `ref` | 1 | 1, 1, 1 | 356 |
| `r2ld` | `agregacion` encendida | `lectura_descartada` apagada | 1 | 1, 1, 1 | 356 |

- **Qué hace cada bandera** (`plataforma/refactor/x/`): con `agregacion` encendida, `orders` hace una sola lectura `GET /customers/{id}/checkout?addressId=…&cardId=…`, que `user` compone con tres búsquedas por identificador en su almacén, sin salto HTTP y sin cargar las listas de direcciones y tarjetas (igual que `tesis-user-r2n`). Con `lectura_descartada` apagada, `GET /customers/{id}` y `GET /login` no cargan las direcciones y tarjetas del cliente, que esas respuestas no serializan; las lecturas `/customers/{id}/addresses` y `/cards` no cambian.
- **Por viaje completo** (4 peticiones del front-end más las de `orders`): 7, 7, 5 y 5 peticiones a `user`; consultas a `user-db` 5:6:6, 5:3:3, 5:5:5 y 5:3:3.
- **Comprobación al inicio y al final** (pasos `comprobar-inicio` y `comprobar-fin` del plan, `plataforma/refactor/x/banderas.py comprobar`): para cada brazo, banderas fijadas y leídas; un viaje completo cuyas respuestas y pedido guardado deben coincidir con los del brazo `ref` salvo identificadores y fechas; la comprobación de la campaña 3 con un cliente de tres direcciones y tres tarjetas (el pedido debe llevar la segunda dirección y la tercera tarjeta); y 20 pedidos directos a `orders` en los que las peticiones a `user` (`request_duration_seconds_count` de su `/metrics`, por ruta), las consultas a `user-db` (`top` de MongoDB, por colección) y los bytes de cuerpo de las respuestas a las mismas peticiones que hace `orders` deben coincidir exactamente con los de la tabla (declarados en `manipulacion` de cada brazo de `s2.json`). Si falla al inicio, se aborta; si falla al final, se informa y no se analiza hasta diagnosticarlo.
- **En cada ventana:** el estado leído de cada pod debe coincidir con el del brazo (regla de validez «banderas»), y los contadores estructurales que declara `s2.json` (`contadores`: peticiones a `user` por ruta y en total, de su `/metrics`, y consultas a `user-db` por colección, del `top` de MongoDB) se leen justo antes de abrir y justo después de cerrar. Su diferencia por pedido, con el denominador ajustado al intervalo real entre lecturas, debe valer lo que declara el brazo (`contadores_esperados`: 7 o 5 peticiones a `user` y 5:6:6, 5:3:3, 5:5:5 o 5:3:3 consultas, con tolerancia ±0,25); si no, o si una lectura falla, la ventana es inválida (regla «manipulación»).
- **Lo que registra cada ventana** (además de las diferencias por servicio de siempre; detalle en `documentacion/mejora/entorno/captura.md`): lecturas por pod en la apertura y en el cierre de `cpu.stat` completo (`nr_periods`, `nr_throttled`, `throttled_usec`), de la memoria (con muestras de `memory.current` cada 5 s) y de instrucciones, ciclos y ciclos de referencia con `time_enabled` y `time_running`; nodo, uid, cgroup y límite de CPU de cada pod; RAPL con `energy_uj` en los dos bordes y `max_energy_range_uj`; volcados de `kubectl get deploy,pods,nodes[,hpa] -o json` al abrir y al cerrar, con su SHA-256; SHA-256 del registro del generador y la distribución de claves usada. La cabecera guarda el estado del anfitrión y el resultado completo de las precondiciones.

## 3. Declaraciones que pide la especificación (R2, `02-catalogo.md` §2.2)

- **Condición de realización:** el proveedor compone la respuesta agregada desde su almacén sin repetir el trabajo que la agregación sustituye. La lectura compuesta hace las mismas tres búsquedas por identificador que las tres lecturas originales provocan y ninguna carga de atributos (`plataforma/refactor/x/user-src/api/checkout.go`).
- **Postcondición:** `m_desp = 1` sobre (`POST /orders`, `orders → user`). Se verifica con los pedidos directos: todos devuelven 201, cada pedido necesita al menos una lectura de `user` y el total es una por pedido, luego cada transacción hace exactamente una. Las demás aristas no cambian: el front-end sigue haciendo 4 peticiones a `user` por viaje, y el pedido guardado y la petición a `payment` son idénticos a los de la referencia.
- **Efectos laterales declarados:** la respuesta agregada pesa 356 B frente a 874 B de las tres respuestas. A diferencia de `tesis-orders-r2n`, `orders-x` borra los identificadores que trae la lectura agregada antes de usarlos, porque el lector HAL original nunca los asigna: así el cuerpo hacia `payment` y el pedido guardado quedan iguales byte a byte a los del camino de tres lecturas (con `tesis-orders-r2n` el cuerpo hacia `payment` crecía 66 B, `contratoPayment.md`).
- **Campos que usa `orders`:** del cliente, `firstName`, `lastName` y `username` (el identificador sale del enlace `self`); de la dirección, `number`, `street`, `city`, `postcode` y `country`; de la tarjeta, `longNum`, `expires` y `ccv` (`OrdersController.CUSTOMER_FIELDS`, `ADDRESS_FIELDS`, `CARD_FIELDS`). En S2 la proyección está apagada en todos los brazos.
- **Estado esperado del candidato (V2, `07-validacion-prevista.md` §7.2):** R2 `emitida` sobre (`POST /orders`, `orders → user`) antes; después de tratar, `M_t = 1 < m_min` y el predicado deja de cumplirse (lazo cerrado). La observación posterior con trazas puede hacerse con `ss-x-banderas-obs` (`tesis-orders-x-obs`, construida pero no desplegada aún).

## 4. Diseño en bloques

- **Niveles:** L40 = 18 y L75 = 34 viajes por segundo (E0).
- **Bloque:** para cada nivel, cuatro ventanas contiguas, una por brazo, en una secuencia de Williams de cuatro tratamientos (cada brazo precede a cada otro una vez); el orden de los niveles dentro del bloque se baraja. Las cuatro secuencias se asignan por rondas barajadas con la semilla (`campana.plan_bloques`, diseño `williams`): en 12 bloques cada secuencia aparece tres veces. Semilla **20261118**.
- **Calentamiento:** 900 s a 10 viajes por segundo repartidos entre los cuatro brazos tras desplegar, porque el JIT de `orders` tarda unos 15 min. Entre ventanas no hace falta recalentar: los brazos alternan cada pocos minutos y las dos rutas de `orders` quedan calientes; el reposo y la rampa de cada ventana absorben el cambio.
- **Bloques:** 12 (24 unidades de análisis bloque × nivel). El mínimo para Holm entre las hipótesis de las campañas S es 8.
- **Parada inscrita:** 12 bloques. Un bloque con alguna ventana inválida en un nivel se repite una vez al final, con un número de bloque nuevo y `retry_of`. No se añaden bloques por el resultado. **Tope:** 10 h.
- **Duración estimada:** 96 ventanas × 4,43 min ≈ 7,1 h, más despliegue y calentamiento (0,3 h), las dos comprobaciones (0,2 h), la calibración (0,1 h) y la vuelta de `ss-x` a sus imágenes de referencia (0,1 h): **≈ 7,8 h**. Cada reintento suma ≈ 0,6 h.
- **Plan exacto:** `plataforma/entorno/campana/s2.json`.

## 5. Reglas de validez

Las de E0 (`protocoloE0.md` §5), con el umbral de fallos mayores y la frecuencia de referencia de E0, salvo la de copia en espera (no hay segunda copia), más la regla **banderas**: el estado leído de algún pod no coincide con el del brazo. Una unidad bloque × nivel entra en el análisis solo si sus cuatro ventanas son válidas.

## 6. Análisis (inscrito)

1. **Contrastes por unidad** (bloque × nivel), con y_b el valor de la métrica del brazo b en la unidad:
   - agregación: ½ [log(y_r2 / y_ref) + log(y_r2ld / y_ld)];
   - corrección: ½ [log(y_ld / y_ref) + log(y_r2ld / y_r2)];
   - interacción: log y_r2ld − log y_r2 − log y_ld + log y_ref;
   - efecto simple de la agregación: log(y_r2 / y_ref).
2. **Estimación:** estimador de Hodges–Lehmann de cada contraste sobre las unidades completas, con su intervalo al 95 % por los promedios de Walsh; se informa como porcentaje (e^x − 1).
3. **Prueba:** de aleatorización por cambio de signo de los contrastes de las unidades, estratificada por nivel (el estadístico es la suma de los contrastes de los dos niveles; los signos se cambian por unidad), unilateral en la dirección predicha para H1, H2 y H4 y bilateral para H3.
4. **Multiplicidad:** Holm entre H1–H4 con α = 0,05 sobre la métrica principal; dentro de cada hipótesis, la jerarquía de la sección 1 (energía solo si rechaza la principal, par solo si rechaza la energía). H4 entra además en la familia entre reglas y sistemas que fija `documentacion/mejora/04-evaluacion-experimental.md` §4.6.
5. **Controles negativos (equivalencia, TOST al 90 %, margen ±2 %):** el CPU por pedido del front-end no cambia con la agregación ni con la corrección (su código no cambia); el de `orders` no cambia con la corrección.
6. **No inferioridad:** latencia p95 del viaje desde el instante programado, margen +5 %, para cada brazo frente a `ref`; equivalencia de la tasa lograda, margen ±2 %.
7. **Descomposición descriptiva:** contrastes por servicio (`orders`, `user`, `user-db`, front-end), fracción del efecto de `r2ld` frente a `ref` atribuible a cada factor, y efectos por nivel.
8. **Sensibilidad (no inscrita como principal):** modelo con todas las ventanas válidas, log(y) ~ brazo + posición + bloque × nivel, y el análisis sin el primer bloque.

## 7. Criterios de lectura

- **H1 y H2 rechazan:** las dos partes contribuyen; se informa qué fracción del ahorro de `r2ld` aporta cada una y si la agregación conserva un efecto propio con la corrección hecha (efecto de `r2ld` frente a `ld`).
- **H1 no rechaza y H2 sí:** el ahorro atribuido a R2 se explicaría por la corrección de un desperdicio del proveedor; la conclusión principal de la tesis sobre R2 se reformula.
- **H3:** una interacción positiva confirma que los dos factores comparten las dos consultas de la lectura de `orders`; su ausencia se informa con su intervalo.
- Un control negativo fuera de su margen indica una bandera que hace más de lo que declara: se investiga antes de interpretar el factor afectado.

## 8. Criterios de aborto

- Antes de capturar: E1 sin equivalencia; la comprobación inicial falla (manipulación o equivalencia funcional).
- Durante la captura: los de `campana.motivo_aborto` (generador que no cumple la regla de emisión de `protocoloE0.md` §5, razón 11, enmienda 1, en dos ventanas seguidas, más del 20 % de ventanas inválidas tras ocho, menos del 70 % de bloques completos a mitad del plan), las precondiciones que fallan antes de un bloque y el tope de horas (este último detiene sin error y se analizan las unidades completas).

## 9. Límites y pendientes

- La manipulación se comprueba por estado y por estructura en cada ventana (contadores de la sección 2) y, con los pedidos directos y la equivalencia funcional, al inicio y al final. Las lecturas de los contadores caen fuera de los bordes de CPU (la previa termina poco antes de abrir y la posterior empieza al cerrar), así que cubren algo más que la ventana: el arnés escala los pedidos al intervalo entre lecturas (`campana.normalizacion`). La lectura del `top` de `user-db` con `kubectl exec` consume CPU en el nodo de `user-db` fuera de la ventana medida; se declara.
- Los bytes de cuerpo se miden repitiendo las peticiones de `orders` desde el nodo; los bytes transmitidos por la interfaz del pod de `user` los corroboran solo entre brazos con la misma lectura descartada, porque incluyen sus consultas a `user-db`.

## 10. Prueba previa (2026-11-14, no confirmatoria)

En `ss-x` con las imágenes de referencia y después con las imágenes con bandera (turbo activo, sin carga de fondo, cuenta carga-01; `plataforma/refactor/x/banderas.py`):

- **Referencia frente a banderas por defecto:** las respuestas del viaje completo, el pedido guardado y el de un pedido directo son idénticos salvo identificadores, fechas y el orden de las etiquetas del catálogo (que `catalogue` devuelve en orden variable); 7 peticiones a `user` y 5:6:6 consultas por viaje, 3 peticiones y 1:2:2 consultas por pedido directo y 874 B de cuerpo en los dos casos.
- **Factorial:** 7, 7, 5 y 5 peticiones por viaje y 3, 3, 1 y 1 por pedido directo; consultas por viaje 5:6:6, 5:3:3, 5:5:5 y 5:3:3; por pedido directo 1:2:2, 1:1:1, 1:1:1 y 1:1:1; 874, 874, 356 y 356 B. Coinciden con las predicciones de la sección 2.
- **Equivalencia funcional:** las 64 combinaciones de las cinco banderas dan un viaje y un pedido guardado idénticos a los de la referencia; las 169 peticiones a `payment` que `orders` registró en los últimos tres minutos de las pruebas (con las 64 combinaciones y la conmutación dentro) son idénticas; la comprobación de tres direcciones y tres tarjetas pasa con las cuatro combinaciones de banderas de `orders`.
- **Conmutación:** cada cambio de bandera surtió efecto en la petición siguiente (una lectura agregada o tres; una consulta a `user-db` o tres en `GET /customers/{id}`) y `GET /admin/estado` devolvió el estado vigente; una bandera desconocida o un valor no admitido se rechazan con 400 sin cambiar nada. Ningún pod se reinició.
- **Paso de comprobación del plan:** `banderas.py comprobar --plan s2.json` terminó con 0 con los cuatro brazos.
