# Protocolo B5: R4 en Online Boutique (`recommendationservice` deja de descargar el catálogo)

**Estado: fuera del alcance (decisión de los autores del 2026-11-17, por plazo; enmienda de D1 en `documentacion/mejora/05-plan-de-accion.md`).** Queda como trabajo futuro: no se inscribe ni se captura en esta tesis, y el texto se conserva como borrador para quien la retome. Lo que sigue es el borrador tal como estaba. Se inscribe con un commit antes de capturar y después de B0, con los datos que hoy faltan: los identificadores de `tesis-ob-*:0.10.7-x` cargados en los nodos, los niveles L40 y L75 que fije B0, el efecto mínimo detectable, y la frecuencia de referencia y el umbral de fallos mayores de E0. Rigen E0, B0 y, en el diseño, las reglas de validez y el análisis, B2 (`protocoloB2.md`), salvo lo que se dice aquí. Lo que se aparte de él durante la captura se informa como desviación.

**Condición previa:** la de B4 (`protocoloB4.md`): las imágenes de `productcatalogservice` y `recommendationservice` con la bandera de B5 son nuevas, y la equivalencia de la bandera apagada se comprueba con ellas.

## 0. Situación del motor y decisión de diseño

`recommendationservice` pide a `productcatalogservice` el catálogo entero (`ListProducts`) en cada `ListRecommendations` y solo usa el identificador de cada producto. La respuesta mide **1 365 B** (censos de `ob-x` y `proto.Size` sobre el catálogo real), **83 B por debajo de `β_min` = 1 448 B**: R4 **no se emite** sobre `recommendationservice → productcatalogservice` (sección 3). No se cambia `β_min`.

Se elige **medir el tratamiento como caso en que el motor no emite, sin dosis de relleno**, por tres razones:

1. **Es el contraste que falta.** Las demás campañas miden lo que el motor emite; B5 mide una decisión negativa del umbral en un caso real y cercano a la frontera. Si el efecto queda dentro del margen de equivalencia, el silencio del motor estaba justificado; si no, `β_min` es demasiado alto para este sistema, y eso se informa sin reajustarlo.
2. **La dosis–respuesta de R4 ya está en S3.** El coeficiente por KiB y su equivalencia en la dosis cero se miden en Sock Shop con un relleno que solo viaja por la arista estudiada. En Online Boutique el relleno tendría que ir en el mensaje `Product`, que leen también el front-end (`ListProducts` de la portada, `GetProduct` y `GetProducts`) y `checkoutservice`: la dosis cargaría a la vez varias aristas y confundiría R4 en `recommendationservice` con el coste de todas las lecturas del catálogo, salvo que se añadiera un campo nuevo al proto y se regeneraran los cuatro servicios.
3. **Mantiene el caso real.** El valor de B5 es tratar el segundo sistema tal como es; con relleno sería un caso construido más, como S3.

Lo que se pierde: si el efecto es pequeño, B5 no da coeficiente de mecanismo propio. Por eso la hipótesis principal es de equivalencia y la de mecanismo se contrasta en el par de servicios afectado (sección 1).

## 1. Pregunta, hipótesis y métricas

- **Pregunta:** ¿cuánto CPU y energía por viaje ahorra que `recommendationservice` pida solo los identificadores (`ListProductIds`, 108 B) en lugar del catálogo completo (`ListProducts`, 1 365 B), y es ese efecto despreciable, como implica que el motor no emita R4?
- **Hipótesis inscritas:**
  - **H1, equivalencia** (`ids` frente a `ref`): |log(y_ids / y_ref)| < log(1,01) en la métrica principal (TOST al 90 %, el margen de E1). Es la predicción que se sigue de la no emisión;
  - **H2, mecanismo** (`ids` frente a `ref`): efecto < 0 en el CPU del par `recommendationservice` + `productcatalogservice` por viaje.
- **Métricas:** (1) CPU-segundos del espacio de nombres por viaje completado (H1); (2) energía del paquete por viaje (H1, informada con el mismo margen); (3) CPU-segundos del par por viaje (H2). Instrucciones por viaje junto a cada una.
- **Predicción de magnitud** (indicativa, no inscrita): 5 respuestas por viaje de 1 365 a 108 B son 6 285 B (6,1 KiB) menos por viaje. Con la pendiente de 10–15 µs por KiB y pedido del informe 10 §4.3 (Sock Shop, otra pila), unos 60–90 µs de CPU por viaje entre emisor, receptor y núcleo; la deserialización en Python (upb) puede hacerla mayor por byte en el receptor. La fracción del espacio de nombres que eso representa la dará B0.
- **Predicciones estructurales** (sección 10): las llamadas por viaje no cambian (89 en 14 aristas; `recommendationservice → productcatalogservice` 5); cambia el método: `ListProducts` 5 → 0 y `ListProductIds` 0 → 5 por viaje.

## 2. Brazos y comprobaciones de manipulación

Una sola copia, `ob-x`. Bandera en `recommendationservice` (punto de control en el puerto 8081, `POST /admin/brazo`, `GET /admin/estado`, `GET /admin/llamadas`); las de `frontend` y `checkoutservice`, todas apagadas y comprobadas en cada ventana.

| Brazo | `solo_ids` | Llamadas rec→pcat por viaje | Método | Bytes de respuesta rec←pcat por viaje |
|---|---|---|---|---|
| `ref` | apagada | 5 | `ListProducts` | 6 825 (5 × 1 365) |
| `ids` | encendida | 5 | `ListProductIds` | 540 (5 × 108) |

- **Qué hace la bandera** (`plataforma/refactor/boutique/fuentes/recommendationservice/tesis_recomendacion.py`, `fuentes/productcatalogservice/tesis_ids.go`, `genproto/demo.proto.patch`): `productcatalogservice` gana el método `ListProductIds(Empty) returns (ProductIds)`, que devuelve los identificadores de `ListProducts` en el mismo orden y del mismo análisis del catálogo (con `EXTRA_LATENCY`, si la hubiera, una vez por llamada). Con `solo_ids` encendida, `recommendationservice` llama a ese método en lugar de `ListProducts`; el resto de `ListRecommendations` (conjunto, filtro, `random.sample`) corre sobre la misma lista. `recommendationservice` no tiene stub generado para el método nuevo ni `protoc` en su imagen: el tipo de la respuesta se construye al arrancar con un descriptor de mismo número y tipo de campo (`repeated string ids = 1`), el mismo formato en el cable, y la llamada se hace con `channel.unary_unary` sobre el canal del servicio, de modo que el interceptor de OpenTelemetry y los ganchos de tamaños la ven como cualquier otra.
- **Por ventana:** contadores de llamadas de `frontend` y `checkoutservice` (los de B2, sin cambio) y de `recommendationservice` (`r_llamadas.por_rpc` de `b5.json`): `ListProducts` 5 y `ListProductIds` 0 por viaje en `ref`, al revés en `ids` (tolerancia ±0,25). Fuera de tolerancia o ilegibles, ventana inválida (regla «manipulación»).
- **Al inicio** (`censo-ref`, `censo-ids`, `equivalencia`): censos de 40 viajes con la predicción exigida, que en la variante `solo_ids` incluye el método de los spans cliente de `recommendationservice` (`comprobaciones.prediccion_metodos`); equivalencia funcional de los dos brazos (mismas páginas, importes, número de recomendaciones y total de pedido). Las recomendaciones son aleatorias en el servicio en los dos brazos: el clúster compara su número; la igualdad exacta con la misma semilla se comprueba en la construcción (sección 10). **Al final:** censo del brazo `ids`.

## 3. Declaraciones que pide la especificación (R4, `02-catalogo.md` §2.4)

- **Proyección declarada** (`plataforma/entorno/campana/declaraciones/online-boutique-ampliaciones.json`): consumidor `recommendationservice`, proveedor `productcatalogservice`, punto de acceso `hipstershop.ProductCatalogService/ListProducts`, dirección respuesta, `bytes_usados` = 108 B (el campo `id` de los nueve productos: 9 × 12 B; es el tamaño de la respuesta de `ListProductIds`). Origen: lectura de `recommendation_server.py` (solo `x.id`) y medida (`tesis_ids_test.go`, `evidencia/solo_ids_local.json`).
- **Estado del candidato antes** (2026-11-15, censo `ref` rediagnosticado con ese archivo; `plataforma/refactor/boutique/evidencia/motor_antes_ampliaciones.txt`): R4 **no emitida** sobre (`recommendationservice → productcatalogservice`, `ListProducts`, respuesta) por `β ≥ β_min`: 1 365 frente a 1 448, margen −83. Ninguna otra arista de Online Boutique se acerca más. Con la proyección declarada, `u_frac` sería 1 − 108/1 365 ≈ 0,92: el término que falla es solo el del tamaño.
- **Postcondición que tendría R4** (se comprueba aunque el motor no la emita, como control de la transformación): β_desp ≤ β_antes · (1 − u_frac) + `δ_post` · β_antes, con `δ_post` = 1/20: 108 ≤ 108 + 68 = 176 B; censo invariante (5 llamadas por viaje en la arista). Con `plataforma comparar` sobre (`censo-ref`, `censo-ids`) se espera «tratamiento fuera del motor», porque R4 no estaba emitida (no comprobado); la comprobación de bytes se hace con el resumen de los censos (`traza.por_metodo`, tamaños medios).
- **Efectos laterales declarados:** el método del span cambia (`ListProducts` → `ListProductIds`): la R5 que hoy se emite sobre `recommendationservice → productcatalogservice` `ListProducts` (`h_inter` = 199/200) pasa a otro punto de acceso, sin tolerancia declarada, y se abstendrá por `tolerancia_no_declarada`; no es un efecto del tratamiento sobre la repetición, que sigue igual.

## 4. Diseño en bloques

- **Niveles:** L40 y L75 (de B0; provisionalmente 20 y 35 viajes por segundo).
- **Bloque:** para cada nivel, dos ventanas contiguas en orden de Williams de dos tratamientos (AB o BA), asignado por rondas barajadas con la semilla **20261205**; el orden de los niveles dentro del bloque se baraja.
- **Bloques:** **16** (32 unidades bloque × nivel): más que B2 porque H1 es de equivalencia con margen estrecho. **Parada inscrita:** 16 bloques; reintento único de un bloque con alguna ventana inválida. **Tope:** 10 h.
- **Duración estimada:** 64 ventanas × 4,43 min ≈ 4,7 h más despliegues, dos censos con equivalencia, censo final, calibración y retirada: **≈ 5,6 h**. Plan exacto: `plataforma/entorno/campana/b5.json`.

## 5. Reglas de validez

Las de B2 (§5). Una unidad bloque × nivel entra en el análisis solo si sus dos ventanas son válidas.

## 6. Análisis (inscrito)

1. **Contraste por unidad:** d = log(y_ids / y_ref).
2. **H1:** se declara equivalencia si el intervalo al 90 % de Hodges–Lehmann de d (métrica principal) queda entero dentro de [log 0,99; log 1,01]. Se informa también con la energía.
3. **H2:** Hodges–Lehmann con intervalo al 95 % de d en el par; aleatorización por cambio de signo estratificada por nivel, unilateral (d < 0).
4. **Multiplicidad:** H1 y H2 responden a preguntas distintas y no se ajustan entre sí; H2 entra en la familia entre reglas y sistemas de `04-evaluacion-experimental.md` §4.6 como R4 en el segundo sistema.
5. **Controles negativos (TOST al 90 %, margen ±2 %):** CPU por viaje de `frontend`, `cartservice`, `currencyservice` y `checkoutservice`.
6. **No inferioridad:** latencia p95 del viaje, margen +5 %; tasa lograda, ±2 %.
7. **Descriptivo:** CPU por KiB evitado en el par (comparable en orden de magnitud con la pendiente de S3), por servicio y por nivel.

## 7. Criterios de lectura

- **H1 se cumple y H2 rechaza:** el mecanismo existe pero su efecto en el sistema es despreciable: el silencio del motor por debajo de `β_min` queda respaldado en un caso real.
- **H1 se cumple y H2 no rechaza:** efecto no detectable ni en el par; se informa el intervalo.
- **H1 no se cumple con el intervalo por debajo del margen:** el ahorro es mayor de lo que `β_min` supone para este sistema; se informa como evidencia contra el umbral, sin cambiarlo a posteriori.
- **H1 no se cumple con el intervalo por encima:** el tratamiento cuesta; se investiga (p. ej., el descriptor dinámico de Python) antes de leer H2.

## 8. Criterios de aborto

Los de B2 (§8), con el censo inicial y la equivalencia de los dos brazos de B5.

## 9. Límites y pendientes

- Imágenes construidas y cargadas en los nodos el 2026-11-15; censos cortos en `ob-x` (sección 10). Pendiente: los censos del arnés de este plan y un bloque de juguete con el contador `r_llamadas` por ventana; ninguno se ha ejecutado.
- El punto de control de `recommendationservice` es nuevo (hilo HTTP en el puerto 8081): su coste en reposo es un hilo bloqueado en `accept`; se lee una vez por ventana.
- El censo con trazado mide `rpc.response.size` en el lado cliente de `recommendationservice` (ganchos de Python): los 108 B del brazo tratado deben aparecer en `traza.por_metodo`.

## 10. Prueba previa (2026-11-15, no confirmatoria)

- **En `ob-x`** (overlay `ob-x-trazas`, `comprobaciones.py censo` de 25 viajes; `plataforma/refactor/boutique/evidencia/b4b5-base.json` y `b4b5-solo_ids.json`): con `solo_ids`, 89,0 llamadas por viaje en 14 aristas como en `base`; los spans cliente de `recommendationservice` dan `ListProductIds` 5,0 por viaje con respuesta media de **108 B** (en `base`, `ListProducts` 5,0 con **1 365 B**), petición de 0 B en los dos. Equivalencia funcional con `base` en los 25 viajes, sin diferencias (`evidencia/b4b5-equivalencia.json`). El contador del punto de control de `recommendationservice` acumuló 500 `ListProducts` y 125 `ListProductIds` en los cinco censos (`evidencia/b4b5-contadores.json`).

**Sin clúster:**

- **En la construcción de `productcatalogservice`** (`tesis_ids_test.go`, catálogo real): `ListProductIds` devuelve los identificadores de `ListProducts` en el mismo orden; respuestas de 1 365 B y 108 B (`proto.Size`).
- **En la construcción de `recommendationservice`** (`tesis_recomendacion_test.py`, `python -m unittest` en la imagen): 2 820 peticiones (todas las de 0 a 3 identificadores del catálogo con repetición y 2 000 aleatorias con repeticiones e identificadores desconocidos), cada una con la bandera apagada y encendida y la misma semilla de `random`: respuestas idénticas, con 2 820 llamadas a cada método; el punto de control rechaza valores inválidos con 400.
- **Con contenedores** (`plataforma/refactor/boutique/evidencia/solo_ids_local.py` y `.json`): las imágenes de `productcatalogservice` y `recommendationservice` en una red de docker; `ListProductIds` coincide con los identificadores de `ListProducts` del servicio real (1 365 y 108 B); 50 recomendaciones con la bandera apagada, encendida y apagada otra vez, las 150 válidas (cinco distintas, del catálogo, fuera de la petición), con 50 `ListProducts` y 0 `ListProductIds`, 0 y 50, y 50 y 0 en los contadores de cada fase.
