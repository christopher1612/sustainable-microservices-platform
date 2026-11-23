# Protocolo S3: R4 nativo con dosis–respuesta

**Estado: inscrito el 2026-11-16, antes de capturar.** Decisiones al inscribir: rigen los parámetros de E0 y la regla «pasos sin respuesta» de E1; el arnés prepara el Redis de sesiones y registra las cuentas al empezar y tras desplegar, antes de las comprobaciones del plan; Prometheus sigue a 0 réplicas (estado de captura tras E1) y la campaña no lo usa; una sola copia. Se inscribe después de E0 y E1, con los datos de E0 y E1 ya incorporados. **E1 dio equivalencia** (`e1.md`): CPU del espacio de nombres por pedido B/A − 1 = −0,33 %, IC 90 % [−0,45 %; −0,15 %], margen ±1 %, 18 bloques; la medición por bandera en una sola copia queda permitida (`protocoloE1.md` §7). Imágenes: las de E1, `tesis-orders-x:0.4.7` `sha256:1f9bfaba852ac81a18146eed5dadccb2e753a46fa2b73a72d3e026dc9fe6a660` y `tesis-user-x:0.4.7` `sha256:de87f9773ccfc0998ae79c15af6234d13b04ff0749440658cb5db5d0f0a943ec`; si se reconstruyen, E1 no las cubre y hay que repetir la comprobación. Advertencia de E1 que se declara: con las banderas por defecto, `orders` gasta un 4,9 % menos de CPU por pedido que en la imagen original (secundaria fuera de margen) y el par un 2,2 % menos, con las mismas instrucciones; los efectos de esta campaña se miden frente a su brazo de referencia con banderas, no frente a la imagen original. Hereda de E1 la regla de validez «pasos sin respuesta» (`protocoloE1.md` §5; `"regla_pasos_sin_respuesta": true` en el plan) y la preparación del Redis de sesiones antes de cualquier comprobación fuera del arnés. De S1 (`s1.md`): el grafo completo de una sola fuente y 7 peticiones a `user` por pedido en la referencia (4 del front-end y 3 de `orders`), con resolución temporal de 1 µs en el front-end, `user`, `catalogue` y `payment` y de 1 000 µs en los servicios Java.

**Parámetros de E0** (`e0.md`, `e0Resultados.json`): C = 45 viajes por segundo, L40 = 18 y L75 = 34; frecuencia de referencia 2 507 475 kHz (mediana de las ventanas de la parte C); umbral de fallos mayores del espacio de nombres 10; reposo previo de 30 s; reglas de reposo y de drenaje de E0 (`reglas_e0` en el plan: media del CPU de la copia en los últimos 25 s del reposo ≤ T, ningún segundo por encima de 0,25 núcleos, colas vacías al abrir y RabbitMQ ≤ 300 MiB; drenaje cuando los últimos 10 s tienen la cola registrada y vacía, media ≤ T y ningún segundo por encima de 0,25; T = máx(0,0407 + 0,05; 0,13) = 0,13 núcleos). Sustituyen a la regla de reposo de RabbitMQ en 5 s y al drenaje por debajo de 0,1 núcleos. Lo que se aparte de él durante la captura se informa como desviación. Rige el protocolo E0 (`protocoloE0.md`) en todo lo que este no cambia: entorno, reparto de CPU, generador, ventana, mediciones y reglas de validez.

**Condición previa:** E1 declara equivalencia entre la imagen con banderas en su valor por defecto y la imagen original. Sin ella, S3 no se captura por bandera.

## 1. Pregunta, hipótesis y métricas

- **Pregunta:** ¿cuánto CPU y cuánta energía por pedido cuesta transferir en `orders → user` datos que `orders` no usa, y cuánto ahorra R4 (que `user` devuelva solo los campos que `orders` declara)? Con la carga útil real el ahorro esperado es del 0,1 al 0,4 % del CPU del par, por debajo de lo detectable (`documentacion/mejora/investigacion/10-sock-shop-campanas.md` §4.3): por eso se mide con una dosis de relleno, que da un coeficiente de mecanismo, y con una prueba de equivalencia en la dosis cero, que es el caso real.
- **Factores** (banderas en caliente, sección 2): relleno en la respuesta del cliente a `orders`, S ∈ {0, 4, 16, 64} KiB; proyección apagada (c) o encendida (p).
- **Hipótesis inscritas**, sobre la métrica principal:
  - **H1, equivalencia en la dosis cero:** |log(y_p0 / y_c0)| < log(1,005), es decir, la proyección con la carga útil real no cambia el CPU por pedido del espacio de nombres en más de ±0,5 %;
  - **H2, mecanismo:** la pendiente de log(y_pS / y_cS) frente a los KiB que la proyección deja de transferir por pedido es negativa;
  - **H3, contrastes por dosis:** para S = 4, 16 y 64 KiB, log(y_pS / y_cS) < 0.
- **Métricas, en jerarquía** (cada una se contrasta solo si la anterior rechaza para esa hipótesis; en H1, la equivalencia se informa en las tres):
  1. **principal:** CPU-segundos del espacio de nombres por pedido completado en la ventana;
  2. energía del paquete por pedido (RAPL `package`);
  3. CPU-segundos del par `orders` + `user` por pedido.
  
  Las **instrucciones por pedido** del espacio de nombres y del par se informan junto a cada una como lectura independiente de la frecuencia.
- **Predicción de magnitud** (indicativa, no inscrita; informe 10 §4.3): pendiente total de unos 10–15 µs por KiB y por pedido entre productor, consumidor y núcleo; con 16 KiB, 0,16–0,24 ms (1,5–2,2 % del par); con 64 KiB, 0,6–1 ms (6–9 %). Jackson no se midió y Go 1.7 es más lento que la versión del banco de pruebas.

## 2. Brazos y comprobaciones de manipulación

Una sola copia, `ss-x`, con las imágenes con bandera (`plataforma/entorno/campana/ss-x-banderas/`). Las banderas se fijan con `POST /admin/brazo` y se leen con `GET /admin/estado` en cada pod (puerto 8080 en `orders`, 80 en `user`), sin reiniciar; el arnés las fija y comprueba antes de cada ventana. En los ocho brazos la agregación está apagada y la lectura descartada se conserva (comportamiento original), de modo que el contraste aísla el contrato y no se confunde con S2.

| Brazo | `proyeccion` (en `orders` y en `user`) | `relleno_kib` | Bytes de cuerpo que recibe `orders` por pedido | Bytes que la proyección deja de transferir |
|---|---|---|---|---|
| `c0` / `p0` | apagada / encendida | 0 | 874 / 428 | 446 B (0,44 KiB) |
| `c4` / `p4` | apagada / encendida | 4 | 4 983 / 428 | 4 555 B (4,45 KiB) |
| `c16` / `p16` | apagada / encendida | 16 | 17 271 / 428 | 16 843 B (16,45 KiB) |
| `c64` / `p64` | apagada / encendida | 64 | 66 423 / 428 | 65 995 B (64,45 KiB) |

- **Qué hace cada bandera** (`plataforma/refactor/x/`): con `proyeccion` encendida en `orders`, sus tres lecturas llevan `?campos=` con los campos que usa (sección 3); con `proyeccion` encendida en `user`, este responde a `GET /customers/{id}`, `/addresses/{id}` y `/cards/{id}` con esos campos y el enlace `self`, escritos directamente en un búfer, sin serializar el documento completo ni usar mapas. Con `relleno_kib` = S > 0, la respuesta del cliente a `orders` lleva al final el campo `relleno` con S × 1024 bytes deterministas (a–z en ciclo, sin escapes): son 13 + 1024·S bytes más. El relleno solo se añade a las lecturas del cliente que hace `orders`, reconocidas por la cabecera `Accept: application/hal+json` de su lector HAL; el front-end, que no envía `Accept`, recibe siempre el documento original. Así la dosis queda en la arista estudiada y la carga del front-end es la misma en todos los brazos. Con la proyección encendida el relleno no se transfiere.
- **Llamadas y consultas:** 3 peticiones a `user` y 1:2:2 consultas a `user-db` por pedido directo en los ocho brazos (censo invariante, como pide la postcondición de R4).
- **Comprobación al inicio y al final** (pasos `comprobar-inicio` y `comprobar-fin` de `s3.json`, `plataforma/refactor/x/banderas.py comprobar`): para cada brazo, banderas fijadas y leídas; un viaje completo cuyas respuestas y pedido guardado deben coincidir con los del brazo `c0` salvo identificadores y fechas; la comprobación de tres direcciones y tres tarjetas; y 20 pedidos directos con las peticiones a `user`, las consultas a `user-db` y los bytes de cuerpo de las respuestas a las mismas peticiones que hace `orders`, que deben coincidir exactamente con la tabla (`manipulacion` de cada brazo). Si falla al inicio, se aborta; si falla al final, se informa y no se analiza hasta diagnosticarlo.
- **En cada ventana:** regla de validez «banderas» y contadores estructurales leídos antes de abrir y después de cerrar (`contadores` de `s3.json`: peticiones a `user`, consultas a `user-db` por colección y bytes transmitidos por la interfaz del pod de `user`, `user_tx`), con los valores por pedido que declara cada brazo (`contadores_esperados`: 7 peticiones, 5:6:6 consultas y, con la proyección apagada, al menos el cuerpo de la dosis); fuera de tolerancia o con una lectura fallida, la ventana es inválida (regla «manipulación»).
- **Lo que registra cada ventana** (además de las diferencias por servicio de siempre; detalle en `documentacion/mejora/entorno/captura.md`): lecturas por pod en la apertura y en el cierre de `cpu.stat` completo (`nr_periods`, `nr_throttled`, `throttled_usec`), de la memoria (con muestras de `memory.current` cada 5 s) y de instrucciones, ciclos y ciclos de referencia con `time_enabled` y `time_running`; nodo, uid, cgroup y límite de CPU de cada pod; RAPL con `energy_uj` en los dos bordes y `max_energy_range_uj`; volcados de `kubectl get deploy,pods,nodes[,hpa] -o json` al abrir y al cerrar, con su SHA-256; SHA-256 del registro del generador y la distribución de claves usada. La cabecera guarda el estado del anfitrión y el resultado completo de las precondiciones.

## 3. Declaraciones que pide la especificación (R4, `02-catalogo.md` §2.4)

- **Proyección declarada** (`plataforma/entorno/campana/s3/proyeccion.json`, con el formato de `proyecciones` de `05-modelo-de-datos.md`): consumidor `orders`, proveedor `user`, dirección respuesta.

  | Punto de acceso | Campos que usa `orders` | Cuerpos de la muestra | β (med⁺) | b_proy | u_frac |
  |---|---|---|---|---|---|
  | `GET /customers/{id}` | `firstName`, `lastName`, `username` | 30 | 389 B | 136 B | 0,650 |
  | `GET /addresses/{id}` | `number`, `street`, `city`, `postcode`, `country` | 30 | 259 B | 159 B | 0,386 |
  | `GET /cards/{id}` | `longNum`, `expires`, `ccv` | 30 | 226 B | 133 B | 0,412 |

  La identidad de cada recurso viaja en `_links.self.href`, del que el lector HAL de `orders` toma el identificador; el campo `id` del cuerpo no se usa (el lector HAL nunca lo asigna y el pedido guardado lo lleva nulo). Los campos usados se leen del código: son los que `orders` guarda en el pedido y envía a `payment` (`entities/Customer`, `Address`, `Card`; las listas `addresses` y `cards` del cliente no llegan nunca de `user`). **Muestra:** `s3/proyeccion-muestra.jsonl`, 90 cuerpos de las cuentas carga-01 a carga-30 con relleno 0, sha256 `3293ec066772…` (completo en `proyeccion.json`); `S_min` = 30 por punto de acceso.
- **Campo de relleno:** `relleno`, declarado no usado por `orders` (su lector ignora las propiedades desconocidas). Es una dosis artificial; la dosis cero es la carga útil real.
- **Estado esperado del candidato (V1 y V2, `07-validacion-prevista.md`):** con S = 0, R4 `no_emitida` en los tres puntos de acceso, porque β < `β_min` = 1 448 B. Con S ≥ 4 KiB, `emitida` sobre `GET /customers/{id}` (β = 4 498 B con 4 KiB, u_frac ≈ 0,97) y `no_emitida` en dirección y tarjeta.
- **Postcondición:** con la proyección encendida, β_desp ≤ β_antes · (1 − u_frac) + `δ_post` · β_antes con `δ_post` = 1/20: 136 ≤ 156, 159 ≤ 172 y 133 ≤ 144 B; el censo de llamadas no cambia (3 por pedido en todos los brazos); los tamaños son de carga útil sin comprimir. Se verifica en las comprobaciones de inicio y final; un censo con trazado y tamaños por arista puede hacerse con `ss-x-banderas-obs` (`tesis-orders-x-obs`, construida, no desplegada aún).
- **Bytes y julios:** los bytes no se convierten en julios con coeficientes de literatura (`02-catalogo.md` §2.4); la conversión es la pendiente medida en este sistema.

## 4. Diseño en bloques

- **Nivel:** solo L40 = 18 viajes por segundo (E0). Con ocho brazos, dos niveles duplicarían la captura, y la campaña 3 dio el mismo efecto relativo de R2 en sus dos niveles.
- **Bloque:** ocho ventanas contiguas, una por brazo, en una secuencia de Williams de ocho tratamientos (cada brazo precede a cada otro una vez). Las ocho secuencias se asignan por rondas barajadas con la semilla (`campana.plan_bloques`, diseño `williams`). Cada bloque contiene las cuatro dosis con y sin proyección, de modo que la pendiente y la equivalencia se estiman dentro de cada bloque. Semilla **20261119**.
- **Calentamiento:** 900 s a 10 viajes por segundo repartidos entre los ocho brazos tras desplegar. Entre ventanas no se recalienta: el relleno y la proyección cambian con cada ventana y todas las rutas se recorren cada pocos minutos; el reposo y la rampa de cada ventana absorben el cambio.
- **Bloques:** 12, con 12 contrastes por dosis. Los ocho primeros completan un cuadrado de Williams; los cuatro siguientes usan cuatro de las ocho secuencias, de modo que el equilibrio del arrastre de primer orden es exacto solo en los ocho primeros (se informa la sensibilidad sin los cuatro últimos).
- **Parada inscrita:** 12 bloques. Un bloque con alguna ventana inválida se repite una vez al final, con un número de bloque nuevo y `retry_of`. No se añaden bloques por el resultado. **Tope:** 10 h.
- **Duración estimada:** 96 ventanas × 4,43 min ≈ 7,1 h, más despliegue y calentamiento (0,3 h), las dos comprobaciones de ocho brazos (0,3 h), la calibración (0,1 h) y la vuelta de `ss-x` a sus imágenes de referencia (0,1 h): **≈ 7,8 h**. Cada reintento suma ≈ 0,6 h.
- **Plan exacto:** `plataforma/entorno/campana/s3.json`.

## 5. Reglas de validez

Las de E0 (`protocoloE0.md` §5), con el umbral de fallos mayores y la frecuencia de referencia de E0, salvo la de copia en espera, más la regla **banderas**. Un bloque entra en el análisis solo si sus ocho ventanas son válidas.

## 6. Análisis (inscrito)

1. **Contrastes por bloque:** d_S = log(y_pS / y_cS) para S = 0, 4, 16 y 64; x_S = KiB que la proyección deja de transferir por pedido (0,436; 4,448; 16,448; 64,448).
2. **H1 (TOST, margen ±0,5 %):** se declara equivalencia si el intervalo al 90 % de Hodges–Lehmann de d_0 sobre los bloques completos queda entero dentro de [log 0,995; log 1,005]. Se informa también con el par, con margen ±1 %.
3. **H2 (pendiente):** por bloque, la pendiente de mínimos cuadrados de d_S frente a x_S; estimador de Hodges–Lehmann de las pendientes de los bloques con su intervalo al 95 %; prueba de aleatorización por cambio de signo de las pendientes, unilateral (pendiente < 0). Se convierte a tiempo de CPU por KiB y pedido multiplicando por la media de y_c0 del bloque, y a energía por KiB con la misma operación sobre RAPL.
4. **H3:** prueba de aleatorización por cambio de signo de d_4, d_16 y d_64, unilateral, con Holm entre las tres.
5. **Jerarquía:** dentro de cada hipótesis, energía solo si rechaza la principal y par solo si rechaza la energía. H2 entra además en la familia entre reglas y sistemas de `documentacion/mejora/04-evaluacion-experimental.md` §4.6.
6. **Costo de transportar el relleno (secundario):** pendiente de log(y_cS / y_c0) frente a la dosis, con el mismo método; es el costo de serializar, transferir y leer un campo no usado.
7. **Control negativo (equivalencia, TOST al 90 %, margen ±1 %):** log(y_pS / y_p0) para S = 4, 16 y 64; con la proyección encendida los bytes transferidos son los mismos en todas las dosis.
8. **No inferioridad:** latencia p95 del viaje desde el instante programado, margen +5 %, para cada brazo frente a `c0`; equivalencia de la tasa lograda, margen ±2 %.
9. **Descomposición descriptiva:** pendientes por servicio (`user`, `orders`, espacio de nombres) y de RAPL; linealidad (residuos de la pendiente por dosis).
10. **Sensibilidad (no inscrita como principal):** Theil–Sen sobre las diferencias de todos los bloques; modelo con todas las ventanas válidas, log(y) ~ brazo + posición + bloque; análisis con los ocho primeros bloques (cuadrado de Williams completo).

## 7. Criterios de lectura

- **H1 se cumple:** con la carga útil real, R4 en esta arista tiene un efecto acotado por el margen; se informa la cota, no un ahorro.
- **H1 no se cumple con el intervalo fuera del margen:** la proyección con la carga útil real cuesta o ahorra más de lo previsto; se investiga (p. ej., costo fijo de la ruta proyectada) antes de leer H2.
- **H2 rechaza:** el coeficiente por KiB es la evidencia de mecanismo y la conversión bytes → CPU → energía medida en este sistema. Si no rechaza con S = 64 KiB visible en bytes, se sospecha de la bandera (criterio de aborto previo).
- Un control negativo fuera de su margen indica arrastre entre ventanas o una ruta proyectada que depende de la dosis: se investiga antes de interpretar la pendiente.

## 8. Criterios de aborto

- Antes de capturar: E1 sin equivalencia; la comprobación inicial falla.
- Durante la captura: los de `campana.motivo_aborto`, las precondiciones que fallan antes de un bloque y el tope de horas (este último detiene sin error y se analizan los bloques completos).

## 9. Límites y pendientes

- La manipulación se comprueba por estado y por estructura en cada ventana y, con los pedidos directos, al inicio y al final (véase `protocoloS2.md` §9).
- En los censos con `ss-x-banderas-obs`, los spans cliente de `orders` llevan `http.request.size`, `http.response.size` (cuerpo tal como llega, sin descomprimir: `SimpleClientHttpRequestFactory` no descomprime y `user` no comprime), `http.response.hash`, `http.response.content_encoding` y `k8s.pod.name`, así que R4 sobre `orders → user` ya no se abstiene por tamaños incompletos (`documentacion/mejora/entorno/captura.md`).
- El relleno se reconoce por la cabecera `Accept` del lector HAL de `orders`: es una decisión de diseño de la dosis, no un comportamiento de Sock Shop, y se declara.
- Con 64 KiB por respuesta a 20 pedidos por segundo se transfieren unos 1,3 MB/s dentro del anfitrión; no se espera saturación, pero la latencia p95 de ese brazo se informa aparte.

## 10. Prueba previa (2026-11-14, no confirmatoria)

En `ss-x` con las imágenes con bandera (turbo activo, sin carga de fondo, cuenta carga-01; `plataforma/refactor/x/banderas.py`):

- **Bytes de cuerpo por pedido** que recibe `orders` (cliente + dirección + tarjeta): 874, 4 983, 17 271 y 66 423 B con la proyección apagada y S = 0, 4, 16 y 64; 428 B con la proyección encendida en las cuatro dosis (136 + 159 + 133). La proyección por proxy (`tesis-user-r4`) dio 425 B por pedido en el censo de `coberturaR1R4.md`: la diferencia son los tres saltos de línea finales del codificador de `user`. Los bytes transmitidos por la interfaz del pod de `user` por pedido directo, descontado el reposo, fueron 2 712, 6 870, 19 184 y 68 489 B con la proyección apagada y 2 190–2 289 B con ella encendida.
- **El front-end no recibe relleno ni proyección:** con relleno de 64 KiB y proyección encendida, sus lecturas de `/customers/{id}`, `/address` y `/card` pesan 389, 258 y 17 B, igual que por defecto.
- **Censo invariante:** 3 peticiones a `user` y 1:2:2 consultas a `user-db` por pedido directo en los ocho brazos.
- **Equivalencia y conmutación:** las mismas de `protocoloS2.md` §10 (64 combinaciones idénticas a la referencia; cada cambio de relleno surte efecto en la petición siguiente: 65 938, 389, 4 498, 16 786 y 389 B al pasar por 64, 0, 4, 16 y 0 KiB).
- **Paso de comprobación del plan:** `banderas.py comprobar --plan s3.json` terminó con 0 con los ocho brazos.

## 11. Captura (2026-11-16 y 2026-11-17)

Resultados y desviaciones en `s3.md`. Lo que afecta al entorno se declara también aquí:

- **Kernel del anfitrión.** El corte de luz detuvo la captura antes del bloque 8 (precondición de batería), y al reiniciar el equipo cambió el kernel. Los bloques 1 a 7 se midieron con **7.2.3-arch1-3**, el kernel de E0, E1, S1 y S2. Los bloques 8 a 12 y las repeticiones 19 y 20, con **7.2.11-arch1-1**. El 7.2.3 ya no está instalado.
- **Ajustes de root.** El reinicio deshizo los que exige el perfil de precondiciones: RAPL legible, `perf_event_paranoid`, `swappiness` y `no_turbo`. El dueño del equipo los restauró antes de reanudar, y las precondiciones se exigieron y pasaron antes de cada bloque.
- **Sensibilidad.** El análisis por kernel (`s3.md` §5, `s3Resultados.json`, `sensibilidad.kernel_7_2_3` y `kernel_7_2_11`) da la misma pendiente de H2 con los dos kernels (−2,44 y −2,45·10⁻⁴ por KiB). Ninguna conclusión cambia.
