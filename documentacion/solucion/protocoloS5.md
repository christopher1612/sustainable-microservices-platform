# Protocolo S5: R5, caché de las lecturas del front-end a catalogue

**Estado: inscrito el 2026-11-16, antes de capturar.** Decisiones al inscribir: rigen los parámetros de E0 y la regla «pasos sin respuesta» de E1; el arnés prepara el Redis de sesiones y registra las cuentas al empezar y tras desplegar, antes de las comprobaciones del plan; Prometheus sigue a 0 réplicas (estado de captura tras E1) y la campaña no lo usa; una sola copia. Se inscribe después de E0, con los datos de E0 ya incorporados (abajo) y la huella del ConfigMap `front-end-cache`, que es el contenido de `plataforma/refactor/s5/cache.js` en `403806a`: sha256 `cdfe41bc16d4ff5bde39498410328e25ef163aa3869419cb18bc497874ae9d1e`. Hereda de E1 la regla de validez «pasos sin respuesta» (`protocoloE1.md` §5; `"regla_pasos_sin_respuesta": true` en el plan) y la preparación del Redis de sesiones antes de cualquier comprobación fuera del arnés. De S1 (`s1.md`): el grafo completo de una sola fuente y 7 peticiones a `user` por pedido en la referencia (4 del front-end y 3 de `orders`), con resolución temporal de 1 µs en el front-end, `user`, `catalogue` y `payment` y de 1 000 µs en los servicios Java.

**Parámetros de E0** (`e0.md`, `e0Resultados.json`): C = 45 viajes por segundo, L40 = 18 y L75 = 34; frecuencia de referencia 2 507 475 kHz (mediana de las ventanas de la parte C); umbral de fallos mayores del espacio de nombres 10; reposo previo de 30 s; reglas de reposo y de drenaje de E0 (`reglas_e0` en el plan: media del CPU de la copia en los últimos 25 s del reposo ≤ T, ningún segundo por encima de 0,25 núcleos, colas vacías al abrir y RabbitMQ ≤ 300 MiB; drenaje cuando los últimos 10 s tienen la cola registrada y vacía, media ≤ T y ningún segundo por encima de 0,25; T = máx(0,0407 + 0,05; 0,13) = 0,13 núcleos). Sustituyen a la regla de reposo de RabbitMQ en 5 s y al drenaje por debajo de 0,1 núcleos. Lo que se aparte de él durante la captura se informa como desviación. Rige el protocolo E0 (`protocoloE0.md`) en todo lo que este no cambia: entorno, reparto de CPU, generador, ventana, mediciones y reglas de validez.

**Condición previa:** ninguna imagen cambia (el módulo se monta por ConfigMap en la imagen original del front-end). Que el brazo de referencia (módulo cargado y apagado) se comporte como el sistema sin módulo se comprobó en la prueba previa (sección 10) y se repite antes de inscribir: `prueba.py viajes` en `ss-x` y en `ss-x-cache` con la caché apagada, y `prueba.py comparar`.

## 1. Pregunta, hipótesis y métricas

- **Pregunta:** ¿cuánto CPU y cuánta energía por pedido ahorra cachear en el proceso del front-end las lecturas que hace a `catalogue`, un proveedor de solo lectura cuyos datos no cambian (`documentacion/mejora/investigacion/10-sock-shop-campanas.md` §7.1)? Es el único caso real de R5 en Sock Shop.
- **Factor** (bandera en caliente, sección 2): caché apagada (`sin`) o encendida con τ = 60 s (`cache`).
- **Hipótesis inscritas**, sobre la métrica principal y con el signo predicho:
  - **H1, efecto de la caché** < 0: el CPU por pedido del espacio de nombres baja con la caché;
  - **H2, no inferioridad de la latencia**: la latencia p95 del viaje con caché no supera la de referencia en más del 5 %.
- **Métricas, en jerarquía** (cada una se contrasta solo si la anterior rechaza):
  1. **principal:** CPU-segundos del espacio de nombres por pedido completado en la ventana;
  2. energía del paquete por pedido (RAPL `package`);
  3. CPU-segundos del par `front-end` + `catalogue` por pedido (más `catalogue-db`, que la caché también descarga, como descriptivo).

  Las instrucciones por pedido (`perf_event_open` por cgroup) se informan junto a cada una; la **memoria del front-end** (`memory.current` de su cgroup al cierre y su máximo) se informa como compromiso.
- **Predicción de magnitud** (indicativa; informe 10 §7.1): `catalogue` + `catalogue-db` cuestan 2,32 ms por pedido (4,4 % del espacio de nombres en la campaña 3) y el front-end gasta además ~1–2 ms en las dos llamadas salientes; el ahorro esperado ronda el 6–9 % del espacio de nombres. La prueba previa (sección 10) confirma que la caché quita casi todas las lecturas: de 2,00 a 0,005 llamadas a `catalogue` por viaje.

## 2. Brazos y comprobaciones de manipulación

Una sola copia, `ss-x`, con la caché precargada (`plataforma/entorno/campana/ss-x-cache/`): el front-end arranca con `node -r /cache/cache.js server.js` y el módulo se monta desde el ConfigMap `front-end-cache`. El estado se fija con `POST /admin/brazo` y se lee con `GET /admin/estado` en el puerto 8090 del pod del front-end; el arnés lo fija y comprueba antes de cada ventana (`campana.fijar_banderas`).

| Brazo | `cache` | `tau_s` | Lecturas a `catalogue` por viaje (contadores de la caché y `/metrics` de `catalogue`) | Aciertos por viaje |
|---|---|---|---|---|
| `sin` | apagada | 60 | 2 | 0 |
| `cache` | encendida | 60 | ≈ 0 (unas 2 cada 60 s) | ≈ 2 |

- **Qué hace el módulo** (`plataforma/refactor/s5/cache.js`): envuelve la biblioteca `request` del front-end. Son candidatas las llamadas GET con retrollamada a `catalogue` (la lista `GET /catalogue` que sirve la página y la lectura `GET /catalogue/{id}` dentro de `POST /cart`), fuera de las imágenes, que se reenvían como flujo. Con la caché encendida, una candidata se busca por su clave de lectura (método y URL completa, con la consulta ordenada por nombre: la κ de `01-modelo-y-predicados.md` §1.1); un acierto responde desde memoria, en el siguiente tick y dentro del dominio activo, con el mismo código, cabeceras y cuerpo; un fallo llama a `catalogue` y guarda la respuesta 200 con caducidad fija desde el llenado (instante de respuesta + τ; un acierto no renueva la entrada), como la simulación de §1.4.4. Cambiar `cache` o `tau_s` vacía la caché. Apagada, las candidatas solo se cuentan.
- **Comprobación al inicio y al final** (pasos `comprobar-inicio` y `comprobar-fin`, `plataforma/refactor/s5/prueba.py comprobar`): para cada brazo, estado fijado y leído y tres viajes completos cuyas respuestas normalizadas deben coincidir con las del brazo `sin`; lecturas a `catalogue` por viaje contadas por la caché y por el `/metrics` de `catalogue` contra `manipulacion` del brazo (`sin`: 2 por viaje; `cache`: 0 desde el segundo viaje). Si falla al inicio, se aborta.
- **En cada ventana** (contadores estructurales del arnés, sección `contadores` de `s5.json`): el arnés lee antes de abrir y después de cerrar el estado de la caché, el `/metrics` de `catalogue` y las consultas `SELECT` de `catalogue-db`, y guarda su diferencia por pedido. La ventana es inválida (regla **manipulación**) si en `sin` hay algún acierto o las llamadas a `catalogue` por pedido se apartan de 2 en más de 0,05; si en `cache` los aciertos por pedido bajan de 1,9 o las llamadas a `catalogue` superan 0,05 por pedido; o si en cualquiera de los dos hay escrituras hacia `catalogue` o errores de la caché.
- **Prueba de aciertos** (paso `aciertos`, una vez tras la comprobación inicial, `prueba.py aciertos --tasa 20 --duracion 60 --tau 60`): 60 s con la caché apagada y el registro de lecturas encendido (distribución real de claves, instantes y huellas), y 60 s encendida. Se informa la tasa de acierto medida frente a la que da la simulación de la especificación (`operaciones.magnitudes.simular_cache`) sobre las lecturas de la primera fase, con τ/4, τ y 4τ.

## 3. Declaraciones que pide la especificación (R5, `02-catalogo.md` §2.5 y G5)

- **Declaración G5 para (`catalogue`, `GET /catalogue*` y `GET /tags`):** `{tolerancia_s: 60, clave_completa: verdadero}`.
  - *Tolerancia.* `catalogue` 0.3.5 no tiene rutas de escritura (`catalogue/transport.go`) y los datos son los nueve productos de `catalogue-db`, que no cambian durante la campaña: ningún valor de τ serviría un dato obsoleto. Se declara 60 s porque es la caducidad que una tienda aceptaría para precios y existencias (el informe 10 §7.1 señala el riesgo de que el TTL cambie la semántica de precios) y porque deja visibles los rellenos en ventanas de 180 s. La evidencia de que no hay escrituras es doble: el contador `escrituras_vistas` de la caché (llamadas no GET del front-end a `catalogue`) debe ser 0 en cada ventana, y en el grafo completo del censo de humo con el front-end trazado `catalogue` solo tiene como llamador al front-end (`documentacion/mejora/entorno/preparacion.md`); el censo de S1 lo confirma con su cobertura de llamadores.
  - *Clave completa.* Las respuestas de `catalogue` dependen solo de la ruta y de la consulta: el front-end no reenvía la sesión, las cookies ni cabeceras de usuario a `catalogue` (`front-end/helpers/index.js`, `api/cart/index.js`) y `catalogue` no lee cabeceras (`catalogue/transport.go`).
- **Huella de respuesta:** el registro de la caché guarda dos huellas sha256 por lectura: la del cuerpo tal cual y la de su forma canónica (claves ordenadas y listas de valores simples ordenadas). `catalogue` devuelve las etiquetas de cada producto en orden variable, así que con la huella tal cual δ ≈ 0,22–0,27 (supera ε_var = 1/20 y R5 no se satisfaría), y con la canónica δ = 0 (sección 10). El candidato de R5 se evalúa con la huella canónica y se declara así. En los censos con el trazado encendido, los spans cliente del *front-end* llevan las dos huellas (`http.response.hash`, del cuerpo tal cual, y `http.response.hash.canonico`, con la misma forma canónica que la caché, cuando la respuesta declara un `Content-Type` JSON; `frontend_trazas/trazas.js`); la recolección lee hoy solo la primera (`documentacion/mejora/entorno/captura.md`); la diferencia se informa porque muestra que una huella por bytes puede refutar la estabilidad de un recurso estable.
- **Instancia del consumidor:** el front-end tiene una réplica; la caché es por proceso (las entradas se pierden al reiniciar el pod, que la regla de reinicios ya invalida).
- **G4:** sin HPA, `ScaledObject` ni VPA en el espacio de nombres; las réplicas del front-end no varían (volcado de manifiestos al inicio y al final).
- **Postcondición:** llamadas `front-end → catalogue` por unidad funcional ≤ (1 − h_inter + δ_post) veces las previas. Con h_inter ≈ 0,998 medida en la prueba previa, el límite es ≈ 0,052 × 2 = 0,10 llamadas por viaje; lo observado fue 0,005. Se verifica en cada ventana con los contadores (regla de manipulación) y, tras la campaña, con un censo trazado (`ss-x-cache-obs`), en el que un acierto no produce span cliente y R5 deja de satisfacerse en el alcance.
- **Cardinalidad de las claves de la carga (`02-catalogo.md` §2.10):** las ventanas usan el viaje inscrito con el producto de cada llegada sorteado por una Zipf (s = 1) sobre los ocho productos de precio menor que 50 (de nueve; el pago rechaza importes altos), ordenados por id y con su rango sorteado con la semilla del plan (`claves` en `s5.json`, `generador_abierto.asignar_claves`); las cuentas siguen por turno. Son hasta **nueve claves de lectura** (la lista y ocho productos). Cada ventana registra la especificación, los productos y cuentas distintos usados, sus frecuencias y la huella de la asignación (`generator.keys`), y cada viaje su producto. Siguen fuera las lecturas que hace el navegador al pintar la categoría (`GET /catalogue?page=1&size=6&tags=`, `GET /catalogue/size?tags=`, `GET /tags`), porque el generador no ejecuta el JavaScript de la página. Con 20 viajes por segundo y τ = 60 s la h analítica sigue cerca de 1: la representatividad la limita un catálogo de nueve productos. Se informa así, junto a la sensibilidad de h a τ.

## 4. Diseño en bloques

- **Niveles:** L40 = 18 y L75 = 34 viajes por segundo (E0).
- **Bloque:** para cada nivel, dos ventanas contiguas, una por brazo, en orden AB o BA (secuencias de Williams de dos tratamientos asignadas por rondas barajadas con la semilla, `campana.plan_bloques`, diseño `williams`); el orden de los niveles dentro del bloque se baraja. Semilla **20261122**.
- **Calentamiento:** 900 s a 10 viajes por segundo repartidos entre los dos brazos tras desplegar. Al pasar de `sin` a `cache` la caché arranca vacía: los dos primeros fallos ocurren en el reposo de 30 s o en la rampa de 30 s anteriores a la ventana, no dentro de ella.
- **Bloques:** 12 (24 unidades de análisis bloque × nivel).
- **Parada inscrita:** 12 bloques; un bloque con alguna ventana inválida en un nivel se repite una vez al final. **Tope:** 6 h.
- **Duración estimada:** 48 ventanas × 4,43 min ≈ 3,5 h, más despliegue y calentamiento (0,3 h), las comprobaciones y la prueba de aciertos (0,2 h), la calibración (0,1 h) y la vuelta a `ss-x` (0,2 h): **≈ 4,3 h**.
- **Plan exacto:** `plataforma/entorno/campana/s5.json`.

## 5. Reglas de validez

Las de E0 (`protocoloE0.md` §5), salvo la de copia en espera (no hay segunda copia), más **banderas** (el estado leído de la caché no coincide con el del brazo) y **manipulación** (sección 2). Una unidad bloque × nivel entra en el análisis solo si sus dos ventanas son válidas.

## 6. Análisis (inscrito)

1. **Contraste por unidad:** log(y_cache / y_sin).
2. **Estimación:** Hodges–Lehmann sobre las unidades completas, con intervalo al 95 % por los promedios de Walsh, informado como porcentaje (e^x − 1).
3. **Prueba:** aleatorización por cambio de signo estratificada por nivel, unilateral (H1 < 0). H1 entra en la familia de Holm entre reglas y sistemas (`documentacion/mejora/04-evaluacion-experimental.md` §4.6); dentro de H1 rige la jerarquía de la sección 1.
4. **H2 (no inferioridad):** latencia p95 del viaje desde el instante programado, margen +5 %, por TOST unilateral al 95 % sobre el contraste logarítmico; equivalencia de la tasa lograda, margen ±2 %.
5. **Controles negativos (equivalencia, TOST al 90 %, margen ±2 %):** el CPU por pedido de `orders`, `user` y `carts`, que la caché no toca.
6. **Descriptivos:** contrastes por servicio (front-end, `catalogue`, `catalogue-db`), efecto por nivel (P3 de Xiao et al. no encontró efecto en carga baja), memoria del front-end por brazo y llamadas a `catalogue` por pedido por ventana.
7. **Sensibilidad (no inscrita como principal):** modelo log(y) ~ brazo + posición + bloque × nivel con todas las ventanas válidas, y el análisis sin el primer bloque.

## 7. Criterios de lectura

- **H1 rechaza:** R5 ahorra recursos en un caso real; se informa con la cardinalidad de claves registrada (hasta nueve) y la advertencia de la sección 3: el ahorro es el máximo posible para este sistema, no el de una carga variada.
- **H1 no rechaza:** se informa el intervalo; con 2,3 ms por pedido de `catalogue` y `catalogue-db` un efecto nulo indicaría que el costo de la caché en el front-end compensa lo que ahorra en el proveedor, y se mira el CPU del front-end por pedido.
- Un control negativo fuera de su margen indica efecto de fase o de memoria del front-end: se investiga antes de interpretar.

## 8. Criterios de aborto

- Antes de capturar: la comprobación inicial falla (manipulación o equivalencia funcional).
- Durante la captura: los de `campana.motivo_aborto`, las precondiciones que fallan antes de un bloque y el tope de horas.

## 9. Límites y pendientes

- **Pocas claves.** Véase la sección 3: la Zipf sobre los productos ya la hace el generador; las lecturas del navegador al pintar la categoría siguen sin reproducirse. La prueba de aciertos (`prueba.py aciertos`) usa su propia carga y no la distribución del plan; su tasa de acierto se compara con la simulación sobre las lecturas que registra, no con la de las ventanas.
- **Trazado.** El trazado del front-end (`frontend_trazas/trazas.js`) no lleva la huella de la respuesta (`http.response.hash`); la huella del candidato sale del registro de la caché, no de las trazas. Para que el motor evalúe R5 sobre spans hace falta añadir la etiqueta al trazado y que la relectura la lea como `huella_respuesta`; los dos están fuera de este cambio.
- **Fallos concurrentes.** La caché no agrupa fallos simultáneos de la misma clave; la simulación cuenta como acierto una lectura que empieza antes de que termine el llenado. Con 20 viajes por segundo la diferencia es de una o dos lecturas por relleno (sección 10: 3 fallos medidos frente a 3 simulados en 1 209 lecturas).
- **Huella canónica.** Ordenar las listas de valores simples es una decisión del caso (etiquetas sin orden semántico); se declara.

## 10. Prueba previa (2026-11-14, no confirmatoria)

En `ss-x` con `ss-x-cache` (turbo activo, sin carga de fondo; `plataforma/refactor/s5/`):

- **Módulo sin clúster, en la imagen del front-end** (Node 4.8 y `request` 2.81, `prueba_cache.js`): apagada, cada lectura llega al proveedor; encendida, la segunda lectura de la misma clave (también con la consulta reordenada y por `request.get`) no llega y devuelve el mismo código y cuerpo; la entrada caduca a τ; el acierto conserva el dominio activo; escrituras e imágenes pasan sin cachear; una bandera no admitida se rechaza con 400 sin cambiar nada; apagar vacía la caché.
- **Equivalencia del viaje:** tres viajes con la caché apagada y tres encendida dan respuestas normalizadas idénticas (incluido el pedido).
- **Lecturas por viaje:** apagada, 2,00 llamadas a `catalogue` por viaje por las dos cuentas independientes (contadores de la caché y `/metrics` de `catalogue`: una `GET catalogue` y una `GET catalogue_id`); encendida, 0 desde el segundo viaje, con 2 aciertos por viaje. Las consultas `SELECT` de `catalogue-db` bajaron de 3 a 1 por viaje en viajes sueltos (la que queda no es del viaje: son las sondas periódicas de `catalogue`).
- **Tasa de acierto, 10 viajes por segundo durante 60 s, 40 cuentas:** 1 209 lecturas candidatas, 2 claves distintas. Con τ = 60 s: h medida 0,9975 (3 fallos), h simulada 0,9975, h analítica 0,9983; con τ = 5 s: medida 0,9793, simulada 0,9801, analítica 0,9805. Sensibilidad simulada con τ = 15, 60 y 240 s: 0,9926, 0,9975 y 0,9983. δ con la huella tal cual: 0,22–0,27 (dos huellas distintas para la lista); con la canónica: 0.
- **Lecturas por viaje bajo carga:** apagada, 2,002 llamadas a `catalogue` por viaje (incluye el descubrimiento del producto del generador); encendida, 0,005.
- **Sin módulo frente a módulo apagado y encendido:** tres viajes en `ss-x` sin el módulo dan respuestas normalizadas idénticas a las de tres viajes con el módulo apagado (dos tandas) y a las de los tres primeros con la caché encendida; sin módulo, 2,00 llamadas a `catalogue` por viaje.
- **Paso de comprobación del plan:** `prueba.py comprobar --plan s5.json` terminó con 0 con los dos brazos (`sin`: 2, 2, 2 llamadas a `catalogue` por viaje; `cache`: 1, 0, 0, porque la lista ya estaba en caché por la lectura que hace la propia prueba para elegir el producto).
- **Contadores del arnés:** una lectura de los cuatro contadores de `s5.json` (`campana.leer_contadores`) devolvió los de la caché, las peticiones de `catalogue` por ruta y el `Com_select` de `catalogue-db` en 0,24 s, sin errores.
- **Memoria:** la caché guarda 2 entradas y 3 081 B de cuerpos. El RSS del front-end creció de 43 a 91 MB durante la primera fase de carga con la caché apagada (montón de V8 por la carga) y no cambió al encenderla (de 91,4 a 90,2 MB); la memoria añadida por la caché no se distingue del ruido del montón.

## 11. Captura (2026-11-17)

Resultados y desviaciones en `s5.md`. Lo que afecta al entorno se declara también aquí:

- **Kernel del anfitrión.** S5 entera se midió con **7.2.11-arch1-1**, el kernel con el que arrancó el anfitrión tras el reinicio que interrumpió S3 (`protocoloS3.md` §11). E0, E1, S1, S2 y la primera parte de S3 usaron 7.2.3-arch1-3. Los efectos de S5 son contrastes dentro de cada bloque, así que no comparan kernels. Las cifras absolutas, como los milisegundos de CPU por pedido, solo se comparan con las de E0–S2 con esa salvedad.
- **Ajustes de root.** Se restauraron tras el reinicio, antes de S3 reanudada, y las precondiciones se exigieron y pasaron antes de cada bloque de S5.
