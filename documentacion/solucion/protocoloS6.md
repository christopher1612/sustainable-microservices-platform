# Protocolo S6: R2 × R4 en Sock Shop, factorial con relleno

**Estado: fuera del alcance (decisión de los autores del 2026-11-17, por plazo; enmienda de D1 en `documentacion/mejora/05-plan-de-accion.md`).** Queda como trabajo futuro: no se inscribe ni se captura en esta tesis, y el texto se conserva como borrador para quien la retome. Lo que sigue es el borrador tal como estaba. Se inscribe con un commit antes de capturar y después de E0, E1, S2 y S3, con los datos que hoy faltan: los digests de `tesis-orders-x` y `tesis-user-x` (las dos cambian para S6, sección 2), los niveles L40 y L75 y la frecuencia de referencia que fije E0, el umbral de fallos mayores de la regla de memoria y el veredicto de E1. Rige el protocolo E0 (`protocoloE0.md`) en todo lo que este no cambia; las comprobaciones, el registro por ventana y las reglas de validez son los de S2 y S3 (`protocoloS2.md`, `protocoloS3.md`). Lo que se aparte de él durante la captura se informa como desviación.

**Condición previa:** E1 declara equivalencia entre la imagen con banderas en su valor por defecto y la imagen original. El cambio de S6 solo actúa con `agregacion`, `proyeccion` y `relleno_kib` > 0 a la vez, combinación que E1 no usa.

## 1. Pregunta, hipótesis y métricas

- **Pregunta:** cuando una arista tiene a la vez lecturas repetidas que R2 agrega y datos no usados que R4 deja de transferir, ¿se suman los ahorros de las dos reglas? En `orders → user`, R2 (lectura agregada) quita dos peticiones por pedido y R4 (proyección) quita el campo de relleno que `orders` no usa. Con la carga útil real el efecto de R4 es inferior a lo detectable (S3, H1); por eso el factorial se hace con un relleno de 16 KiB, la dosis intermedia de S3.
- **Factores** (banderas en caliente): agregación (A: apagada / encendida) y proyección (P: apagada / encendida), con `relleno_kib` = 16 y la lectura descartada conservada (comportamiento original) en los cuatro brazos, como en S3; así `ref16` y `p16` son las celdas `c16` y `p16` de S3, y `a16` es el brazo `r2` de S2 con relleno.
- **Hipótesis inscritas**, sobre la métrica principal y con el signo predicho:
  - **H1, efecto principal de la agregación** < 0;
  - **H2, efecto principal de la proyección** < 0;
  - **H3, aditividad** (equivalencia de la interacción en escala logarítmica, TOST al 90 % con margen ±1 %): (y_ap16 · y_ref16) / (y_a16 · y_p16) dentro de [0,99; 1,01]. Es la pregunta de la campaña: «los efectos se suman» se lee como «el efecto relativo de cada regla no depende de la otra»;
  - **H4, efecto conjunto** (`ap16` frente a `ref16`) < 0.
- **Métricas, en jerarquía**: (1) CPU-segundos del espacio de nombres por pedido completado; (2) energía del paquete por pedido (RAPL `package`); (3) CPU-segundos del par `orders` + `user` por pedido. Instrucciones por pedido junto a cada una.
- **Predicción** (indicativa, no inscrita): en bytes los efectos casi se suman, porque el relleno viaja una vez por pedido con y sin agregación (sección 2): la proyección quita 16 843 B sin agregar y 16 397 B agregando, y la agregación quita 518 B sin proyectar y 72 B proyectando. Con la pendiente de S3, la interacción en CPU sería pequeña frente al margen; un resultado no aditivo apuntaría a un coste que depende de la ruta (p. ej., la lectura agregada serializa el relleno por otro camino).

## 2. Brazos, bytes por celda y comprobaciones de manipulación

Una sola copia, `ss-x`, con las imágenes con bandera (`plataforma/entorno/campana/ss-x-banderas/`); banderas con `POST /admin/brazo` y `GET /admin/estado` en cada pod (puerto 8080 en `orders`, 80 en `user`).

| Brazo | `agregacion` | `proyeccion` (en `orders` y en `user`) | Peticiones a `user` por pedido directo | Consultas a `user-db` por pedido directo | Bytes de cuerpo que recibe `orders` por pedido | Por viaje (front-end incluido): peticiones, consultas |
|---|---|---|---|---|---|---|
| `ref16` | apagada | apagada | 3 | 1, 2, 2 | 17 271 = 874 + 13 + 16 384 | 7; 5, 6, 6 |
| `p16` | apagada | encendida | 3 | 1, 2, 2 | 428 | 7; 5, 6, 6 |
| `a16` | encendida | apagada | 1 | 1, 1, 1 | 16 753 = 356 + 13 + 16 384 | 5; 5, 5, 5 |
| `ap16` | encendida | encendida | 1 | 1, 1, 1 | 356 | 5; 5, 5, 5 |

- **El relleno en la lectura agregada.** La lectura agregada de `tesis-user-x` (`GET /customers/{id}/checkout`) ya llevaba el campo `relleno` en el cliente cuando `relleno_kib` > 0, con los mismos 13 + 1 024·S bytes que la lectura separada `GET /customers/{id}` que hace `orders` (`plataforma/refactor/x/user-src/api/checkout.go`, desde la primera imagen con banderas): las celdas sin proyección son comparables sin cambios. Medido con la imagen anterior en `ss-x` (2026-11-14, `banderas.py estructura`): 356 B sin relleno y 16 753 B con 16 KiB en la agregada; 874 B y 17 271 B en las tres separadas. **Lo que S6 añade** es R4 sobre la lectura agregada: con `proyeccion` encendida, `orders-x` pide la lectura agregada con `&campos=firstName,lastName,username` y `user-x`, con su `proyeccion` encendida, responde sin el relleno (el cliente agregado ya lleva solo los campos que `orders` usa). Sin `campos` o con la proyección de `user` apagada, el relleno sigue. Las direcciones y tarjetas de la lectura agregada no se proyectan: son los documentos completos, como en S2, y su parte no usada es pequeña (la agregada sin relleno, 356 B, ya es menor que las tres proyectadas, 428 B).
- **Bytes por viaje:** el front-end no recibe relleno ni proyección (S3, sección 2), así que la diferencia por viaje es la de la tabla.
- **Comprobación al inicio y al final** (`comprobar-inicio`, `comprobar-fin` de `s6.json`, `banderas.py comprobar`): la de S2 y S3 para cada brazo: banderas fijadas y leídas, viaje completo con respuestas y pedido guardado iguales a los de `ref16` salvo identificadores y fechas, comprobación de tres direcciones y tres tarjetas, y 20 pedidos directos con las peticiones a `user`, las consultas a `user-db` y los bytes de cuerpo de las respuestas a las mismas peticiones que hace `orders` (la agregada con `&campos=` cuando el brazo proyecta), que deben coincidir exactamente con la tabla (`manipulacion`).
- **En cada ventana:** regla «banderas» y los contadores de S3 (`user_peticiones`, `user_peticiones_total`, `user_db`, `user_tx`) con los valores por pedido de la última columna y, sin proyección, `user_tx` al menos el cuerpo de la celda (regla «manipulación»).

## 3. Declaraciones que pide la especificación

- **R2** (`02-catalogo.md` §2.2): las de S2 §3 (condición de realización, `m_desp = 1` sobre (`POST /orders`, `orders → user`), efectos laterales). Con relleno, la respuesta agregada pesa 16 753 B frente a 17 271 B de las tres.
- **R4** (`02-catalogo.md` §2.4): la proyección declarada de S3 (`plataforma/entorno/campana/s3/proyeccion.json`) para las lecturas separadas; para la agregada, el campo usado del cliente son los tres de S3 y el relleno se declara no usado. Estado esperado del candidato con 16 KiB: R4 `emitida` sobre `GET /customers/{id}` (β = 16 786 B) y, en los brazos agregados, la lectura agregada es otro punto de acceso (`GET /customers/{id}/checkout`) sin proyección declarada: R4 se abstendría en él con `proyeccion_no_declarada`. Se declara antes de capturar si la observación con trazas de S6 ha de evaluarlo (pendiente).
- **Postcondiciones:** R2, una lectura por pedido (pedidos directos); R4, los bytes de la tabla (pedidos directos y `user_tx`).

## 4. Diseño en bloques

- **Niveles:** L40 y L75 (de E0; provisionalmente 20 y 37,5 viajes por segundo), como S2.
- **Bloque:** para cada nivel, cuatro ventanas contiguas en una secuencia de Williams de cuatro tratamientos, asignadas por rondas barajadas con la semilla **20261125**; el orden de los niveles dentro del bloque se baraja.
- **Calentamiento:** 900 s a 10 viajes por segundo repartidos entre los brazos (JIT de `orders`).
- **Bloques:** 12 (24 unidades bloque × nivel). **Parada inscrita:** 12 bloques; reintento único de un bloque con alguna ventana inválida. **Tope:** 10 h.
- **Duración estimada:** 96 ventanas × 4,43 min ≈ 7,1 h, más despliegue y calentamiento (0,3 h), dos comprobaciones (0,2 h), calibración (0,1 h) y vuelta de `ss-x` a sus imágenes de referencia (0,1 h): **≈ 7,8 h**. Plan exacto: `plataforma/entorno/campana/s6.json`.

## 5. Reglas de validez

Las de S2 (§5). Una unidad bloque × nivel entra en el análisis solo si sus cuatro ventanas son válidas.

## 6. Análisis (inscrito)

1. **Contrastes por unidad** (log): A = ½[log(y_a16/y_ref16) + log(y_ap16/y_p16)]; P = ½[log(y_p16/y_ref16) + log(y_ap16/y_a16)]; I = log(y_ap16/y_a16) − log(y_p16/y_ref16); C = log(y_ap16/y_ref16).
2. **H1, H2, H4:** Hodges–Lehmann con intervalo al 95 %, aleatorización por cambio de signo estratificada por nivel, unilateral; Holm entre H1, H2 y H4 con α = 0,05.
3. **H3:** equivalencia de I con TOST al 90 % y margen ±log(1,01); se informa además I en CPU absoluto por pedido (diferencia de diferencias), que es la lectura directa de «se suman».
4. **Jerarquía:** dentro de cada hipótesis, energía solo si rechaza la principal y par solo si rechaza la energía.
5. **No inferioridad:** latencia p95 del viaje, margen +5 %, para cada brazo frente a `ref16`; tasa lograda, ±2 %.
6. **Descriptivo:** efectos por servicio, por nivel, y CPU por KiB evitado en cada nivel de agregación (comparable con la pendiente de S3).

## 7. Criterios de lectura

- **H3 se cumple:** las dos reglas son independientes en esta arista; el motor puede ordenarlas por separado.
- **H3 no se cumple:** el efecto de una depende de la otra; se informa el signo (subaditivo: la segunda regla ahorra menos tras la primera) y la cota, y se anota como límite de la priorización independiente.

## 8. Criterios de aborto

Los de S2 (§8).

## 9. Límites y pendientes

- **Imágenes:** `tesis-orders-x` y `tesis-user-x` reconstruidas el 2026-11-15 con el cambio de S6 (`plataforma/refactor/construir.sh orders-x user-x`) y cargadas en los nodos ese día; `ss-x` quedó después con sus imágenes de referencia. Pendiente: inscribir sus digests y repetir la comprobación del plan justo antes de capturar.
- El relleno se reconoce en la lectura separada por la cabecera `Accept` del lector HAL y en la agregada por la ruta (solo `orders` la usa): es una decisión de diseño de la dosis (S3 §9).

## 10. Prueba previa (2026-11-15, no confirmatoria)

- **En `ss-x`** con `ss-x-banderas` y las imágenes nuevas, el paso de comprobación del plan (`banderas.py comprobar --plan plataforma/entorno/campana/s6.json`; `plataforma/refactor/x/evidencia/s6-comprobar.json`) terminó con 0 en los cuatro brazos: peticiones a `user` por pedido directo 3, 3, 1 y 1; consultas a `user-db` 1:2:2, 1:2:2, 1:1:1 y 1:1:1; bytes de cuerpo que recibe `orders` **17 271, 428, 16 753 y 356 B**, exactamente los de la tabla; bytes transmitidos por la interfaz del pod de `user` por pedido, descontado el reposo, 19 271, 2 245, 17 855 y 1 313 B (el último confirma que `orders-x` pide la lectura agregada con `campos` y que el relleno no viaja); viaje completo y pedido guardado iguales a los de `ref16` y comprobación de tres direcciones y tres tarjetas correcta en los cuatro.
- **Con contenedores** (`plataforma/refactor/x/evidencia/s6-local.sh` y `.txt`; `tesis-user-x` con `user-db` 0.3.0): con 16 KiB, la lectura agregada pesa 16 777 B sin y con `campos` mientras la proyección de `user` está apagada, y 380 B con la proyección encendida y `campos` (16 397 B menos: 13 + 16 384); la lectura separada del cliente, 16 786 B y 136 B proyectada.

- **En la construcción de `tesis-user-x`** (`go test -run X ./api/`, `TestXCheckoutRelleno`): con 16 KiB, la lectura agregada lleva 16 384 B de relleno con y sin `campos` mientras la proyección de `user` está apagada; con la proyección encendida, 16 384 B sin `campos` y 0 con `campos`; con relleno 0, ninguno. La respuesta agregada codificada crece exactamente 13 + 1 024·S bytes con S = 4, 16 y 64.
