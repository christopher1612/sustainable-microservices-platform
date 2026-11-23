# Protocolo B4: R5 en Online Boutique (caché de lecturas en el front-end)

**Estado: fuera del alcance (decisión de los autores del 2026-11-17, por plazo; enmienda de D1 en `documentacion/mejora/05-plan-de-accion.md`).** Queda como trabajo futuro: no se inscribe ni se captura en esta tesis, y el texto se conserva como borrador para quien la retome. Lo que sigue es el borrador tal como estaba. Se inscribe con un commit antes de capturar y después de B0, con los datos que hoy faltan: los identificadores de `tesis-ob-*:0.10.7-x` cargados en los nodos (los de B4 y B5 cambian `frontend`, `productcatalogservice` y `recommendationservice` respecto de B2), los niveles L40 y L75 que fije B0, el efecto mínimo detectable, y la frecuencia de referencia y el umbral de fallos mayores de E0. Rigen E0 (`protocoloE0.md`) y B0 (`protocoloB0.md`) en todo lo que este no cambia; el diseño, las reglas de validez y el análisis son los de B2 (`protocoloB2.md`) salvo lo que se dice aquí. Lo que se aparte de él durante la captura se informa como desviación.

**Condición previa:** que la bandera apagada equivalga a la imagen original. La imagen de `frontend` con las banderas de caché es nueva: la comprobación de B-E1 (`protocoloBE1.md`) vale para ella solo si se repite con estas imágenes o si se declara que las banderas de caché apagadas no tocan el camino de B2 (sección 10: con las banderas apagadas las llamadas y las páginas son las de upstream, comprobado sin clúster).

## 1. Pregunta, hipótesis y métricas

- **Pregunta:** ¿cuánto CPU y energía por viaje ahorra que el front-end guarde en proceso, durante 300 s, las respuestas de las lecturas estables que repite: el catálogo (`ListProducts`, `GetProduct`) y, como en la táctica P3 de Xiao, Gao y Bogner (2025), la lista de divisas (`GetSupportedCurrencies`)? Es la réplica de P3 con diseño pareado por bandera en una sola copia.
- **Hipótesis inscritas**, con el signo predicho:
  - **H1** (`catalogo` frente a `ref`): efecto < 0 en la métrica principal; es la R5 que el motor emite sobre `frontend → productcatalogservice` (sección 3);
  - **H2** (`xiao` frente a `ref`): efecto < 0; es P3 completa (catálogo y lista de divisas).
- **Métricas, en jerarquía** (cada una se contrasta solo si la anterior rechaza): (1) CPU-segundos del espacio de nombres por viaje completado; (2) energía del paquete por viaje (RAPL `package`); (3) CPU-segundos del par por viaje: `frontend` + `productcatalogservice` para H1, más `currencyservice` para H2. Instrucciones por viaje junto a cada una. Se informa por separado el cambio de CPU de `frontend` (la caché añade una búsqueda con cerrojo por lectura) y el de los proveedores.
- **Predicciones estructurales** (sección 10, sin clúster; los censos las exigen): en estado caliente, `frontend → productcatalogservice` pasa de 33 llamadas por viaje a 0 en los dos brazos tratados, y `frontend → currencyservice` de 22 a 16 en `xiao` (las 6 `GetSupportedCurrencies`; las 16 `Convert` siguen). En todo el sistema, de 89 a 56 llamadas por viaje con `catalogo` y a 50 con `xiao`, y de 14 a 13 aristas. Las predicciones de efecto son de llamadas, no de CPU ni de energía.

## 2. Brazos y comprobaciones de manipulación

Una sola copia, `ob-x`, con las imágenes con bandera. Banderas en `frontend` (puerto 8080) y `checkoutservice` (8081), `POST /admin/brazo` y `GET /admin/estado`, sin reiniciar; el arnés las fija y comprueba antes de cada ventana. Todas las demás banderas (`lote`, `divisas_en_proceso`) apagadas.

| Brazo | `cache_catalogo` | `cache_divisas` | Llamadas por viaje | Aristas | f→pcat | f→curr | Aciertos de la caché por viaje |
|---|---|---|---|---|---|---|---|
| `ref` | apagada | apagada | 89 | 14 | 33 | 22 | 0 |
| `catalogo` | encendida | apagada | 56 | 13 | 0 | 22 | 33 (32 `GetProduct`, 1 `ListProducts`) |
| `xiao` | encendida | encendida | 50 | 13 | 0 | 16 | 39 (y 6 `GetSupportedCurrencies`) |

En los tres brazos `cache_ttl_s` = 300 y `cache_max` = 64.

- **Qué hace la caché** (`plataforma/refactor/boutique/fuentes/frontend/tesis_cache.go`): con `cache_catalogo`, las respuestas de `ListProducts` y de `GetProduct(id)` se guardan en un mapa en proceso con su instante; una lectura posterior de la misma clave antes de 300 s se sirve del mapa sin llamada. Con `cache_divisas`, lo mismo con la lista de códigos de `GetSupportedCurrencies` (antes del filtro de divisas admitidas del front-end). `Convert` y el carrito no se cachean nunca. Solo se guardan respuestas correctas; una clave nueva más allá de 64 entradas desaloja la más antigua; dos peticiones que fallan a la vez la misma clave llaman las dos al proveedor (sin coalescencia, como P3). Cualquier `POST /admin/brazo` que nombre una clave de caché vacía la caché: cada ventana empieza en frío sea cual sea el brazo anterior, y la rampa de 30 s la calienta (las entradas de la rampa no caducan dentro de los 180 s medidos). Con `lote` encendido, que B4 no usa, los identificadores de un `GetProducts` se buscan uno a uno y solo los que faltan se piden.
- **Diferencias con P3:** P3 cachea las mismas tres lecturas (`currencies`, `products`, `product_{id}`) con caducidad de cinco minutos, en un mapa sin tope y en una compilación aparte del front-end (otra versión de Go y otra imagen base); aquí el tope de 64 entradas no se alcanza (10 claves de catálogo y 1 de divisas), y la caché va en la misma imagen que el brazo de referencia, conmutada por bandera.
- **Por ventana:** contadores de llamadas cliente de `frontend` y `checkoutservice` (`GET /admin/llamadas`) y de la caché (`GET /admin/estado`, contador `f_cache` de `b4.json`) por viaje, con los valores de la tabla (tolerancia ±0,25 en las llamadas, ±0,5 en los aciertos, fallos a lo sumo 0,25 por viaje). Fuera de tolerancia o ilegibles, la ventana es inválida (regla «manipulación»).
- **Al inicio** (pasos `trazas`, `censo-ref`, `censo-catalogo`, `censo-xiao` y `equivalencia`): con trazado, un censo de 40 viajes en cada brazo con la predicción exigida (`comprobaciones.prediccion`, variantes `base`, `cache` y `cache_xiao`). Como fijar la bandera vacía la caché, cada clave falla una vez al empezar el censo: la predicción de `frontend → productcatalogservice` es la del estado caliente (0) con tolerancia de 0,5 llamadas por viaje (10 claves en 40 viajes son 0,25), y la de `frontend → currencyservice` en `xiao`, 16 con tolerancia 0,1. Equivalencia funcional (`comprobaciones.py censo` de 18 viajes por brazo y `comprobaciones.py equivalencia`): mismas páginas (estado, título, importes en orden, número de enlaces a productos) y mismo total de pedido en los tres brazos. Si falla, se aborta. **Al final** (`trazas-fin`, `censo-fin`): censo del brazo `xiao`; si falla, se informa y no se analiza hasta diagnosticarlo.
- **Pedidos por ventana:** la regla «pedidos» del perfil de Online Boutique (`protocoloB0.md` §5).

## 3. Declaraciones que pide la especificación (R5, `02-catalogo.md`)

- **Tolerancia a datos obsoletos (G5)** en `plataforma/entorno/campana/declaraciones/online-boutique-ampliaciones.json` (archivo completo en formato del motor, aparte del del sistema para no cambiar los diagnósticos de B0–B3): `productcatalogservice` en `GetProduct` y `ListProducts`, y `currencyservice` en `GetSupportedCurrencies`, con τ = 300 s y clave completa. Lo que la sostiene: el catálogo se lee de `products.json`, un archivo de la imagen, al arrancar; `parseCatalog` solo lo relee si `reloadCatalog` está activo, lo que solo ocurre al recibir `SIGUSR1`, y nada lo envía en `ob-x`; ningún método escribe el catálogo. La lista de divisas son las claves de `currency_conversion.json`, leído con `require()` (la declaración `sin_estado` de `currencyservice` y el oráculo de B3). Durante una ventana una respuesta de hasta 300 s es idéntica a la actual. La refutarían un despliegue que enviara `SIGUSR1` o montara otro catálogo, o respuestas distintas a la misma petición (`rpc.request.hash` igual y `rpc.response.hash` distinto). No se declara tolerancia para `Convert`, el carrito, los anuncios, las recomendaciones ni la cotización.
- **Lo que emite el motor antes** (2026-11-15; censo `ref` de 40 viajes de `documentacion/mejora/entorno/online-boutique.md` §2, rediagnosticado con el archivo de ampliaciones y el volcado de manifiestos de una ventana del bloque de juguete, que da una réplica por despliegue; salida en `plataforma/refactor/boutique/evidencia/motor_antes_ampliaciones.txt`): R5 **emitida** en cinco candidatos, con `delta` = 0 y `W` = 0: `frontend → productcatalogservice` `GetProduct` (`h_inter` = 1271/1280) y `ListProducts` (39/40), `frontend → currencyservice` `GetSupportedCurrencies` (239/240), `recommendationservice → productcatalogservice` `ListProducts` (199/200) y `checkoutservice → productcatalogservice` `GetProduct` (71/80). Sin el volcado de manifiestos (censo solo) las cinco se abstienen por `instancia_del_consumidor`: los spans de los consumidores no llevan la instancia y sin manifiestos no consta que haya una réplica. B4 trata las dos primeras (`catalogo`) o las tres primeras (`xiao`); las otras dos quedan fuera porque P3 solo cachea en el front-end.
- **Postcondición esperada:** en las lecturas tratadas, el consumidor deja de repetir la lectura: en estado caliente no hay llamadas del front-end a esos puntos de acceso, y en un censo de 40 viajes quedan a lo sumo los fallos en frío (una lectura por clave, `h_inter` = 0). Al rediagnosticar, las R5 tratadas dejan de emitirse; las de `recommendationservice` y `checkoutservice` siguen emitidas. Las aristas ajenas conservan su `R_t` por transacción. Se comprueba después de capturar con `plataforma comparar` sobre (`censo-ref`, `censo-catalogo`) y (`censo-ref`, `censo-xiao`), recolectados con `--paso` de una ventana de cada brazo para que la observación tenga los manifiestos (como el lazo de B2). No verificado aún en el clúster.
- **Efectos laterales declarados:** memoria del front-end (a lo sumo 64 entradas); la latencia de la primera lectura de cada clave tras vaciar la caché no cambia; una respuesta servida puede tener hasta 300 s, sin consecuencia mientras el catálogo y la tabla no cambien.

## 4. Diseño en bloques

- **Niveles:** L40 y L75 (de B0; provisionalmente 20 y 35 viajes por segundo).
- **Bloque:** para cada nivel, tres ventanas contiguas, una por brazo, en secuencias de Williams de tres tratamientos, asignadas por rondas barajadas con la semilla **20261204**; el orden de los niveles dentro del bloque se baraja.
- **Calentamiento:** 900 s a 10 viajes por segundo repartidos entre los brazos tras desplegar.
- **Bloques:** 12 (24 unidades bloque × nivel). **Parada inscrita:** 12 bloques; un bloque con alguna ventana inválida se repite una vez al final. **Tope:** 10 h.
- **Duración estimada:** igual que B2: 72 ventanas × 4,43 min ≈ 5,3 h más despliegues, censos, equivalencia, calibración y retirada: **≈ 6,4 h**. Plan exacto: `plataforma/entorno/campana/b4.json`.

## 5. Reglas de validez

Las de B2 (§5). Una unidad bloque × nivel entra en el análisis solo si sus tres ventanas son válidas.

## 6. Análisis (inscrito)

El de B2 (§6) con H1 = log(y_catalogo / y_ref) y H2 = log(y_xiao / y_ref): Hodges–Lehmann con intervalo al 95 %, aleatorización por cambio de signo estratificada por nivel y unilateral, Holm entre H1 y H2 y jerarquía de métricas dentro de cada una. H1 entra en la familia entre reglas y sistemas de `04-evaluacion-experimental.md` §4.6 (R5 en el segundo sistema).

- **Controles negativos (TOST al 90 %, margen ±2 %):** CPU por viaje de `cartservice`, `adservice`, `shippingservice` y `checkoutservice`; `currencyservice` con `catalogo`.
- **No inferioridad:** latencia p95 del viaje, margen +5 %; equivalencia de la tasa lograda, margen ±2 %.
- **Descriptivo:** log(y_xiao / y_catalogo) (lo que añade cachear la lista de divisas), CPU por lectura evitada, balance `frontend` frente a proveedores, aciertos y fallos por ventana.

## 7. Criterios de lectura

- H1 o H2 rechazan y el CPU de `frontend` no sube más que lo que bajan los proveedores: optimización neta.
- No rechazan: se informa el intervalo frente al efecto mínimo detectable de B0; con 33 lecturas menos por viaje, un efecto nulo acota el coste de una lectura gRPC local del catálogo frente al trabajo de renderizado.
- La comparación con Xiao et al. es solo de signo y orden de magnitud: miden potencia del nodo sin unidad funcional, en otra compilación y con otro generador (informe 11 §4).

## 8. Criterios de aborto

Los de B2 (§8), con el censo inicial y la equivalencia de los tres brazos de B4.

## 9. Límites y pendientes

- Imágenes construidas el 2026-11-15 (`plataforma/refactor/boutique/imagenes.jsonl`) y cargadas en los nodos ese día; censos cortos en `ob-x` con `comprobaciones.py` (sección 10). Pendiente: los censos del arnés de este plan (`censo-catalogo`, `censo-xiao`, con el perfil de Online Boutique) y un bloque de juguete con los contadores `f_cache` por ventana; ninguno se ha ejecutado.
- La caché es por proceso: con una réplica de `frontend` (la de todas las campañas) no hay incoherencia entre réplicas.
- El paso `censo` con `--solo-censo` no lleva manifiestos: el diagnóstico solo del censo deja R5 abstenida por `instancia_del_consumidor` (sección 3); el lazo se hace con una ventana de cada brazo.

## 10. Prueba previa (2026-11-15, no confirmatoria)

**En `ob-x`** (overlay `ob-x-trazas`, una réplica, `comprobaciones.py censo` de 25 viajes por variante, uno tras otro; `plataforma/refactor/boutique/evidencia/b4b5-*.json`):

| Variante | Llamadas por viaje (trazas) | f→pcat | f→curr | Errores frente a la predicción |
|---|---|---|---|---|
| `base` | 89,0 | 33,0 | 22,0 | ninguno (una primera pasada tras desplegar dio `frontend → adservice` 2,96: un `GetAds` que agotó sus 100 ms con `adservice` recién arrancado; repetida, 3,0) |
| `cache` | 56,4 | 0,4 | 22,0 | ninguno |
| `cache_xiao` | 50,44 | 0,4 | 16,04 | ninguno |

Los 0,4 restantes son los fallos en frío: 10 claves en 25 viajes. Contadores de la caché tras los dos censos con caché (50 viajes): `GetProduct` 1 582 aciertos y 18 fallos (32 lecturas por viaje), `ListProducts` 48 y 2, `GetSupportedCurrencies` 149 y 1 (6 por viaje en `cache_xiao`), ningún desalojo ni expiración (`evidencia/b4b5-contadores.json`). **Equivalencia funcional:** `cache` y `cache_xiao` frente a `base`, 25 viajes cada una, sin ninguna diferencia en páginas, importes, enlaces ni total de pedido (`evidencia/b4b5-equivalencia.json`).

**Sin clúster:**

- **En la construcción de la imagen** (`go test -run Tesis`; `tesis_cache_test.go`): el viaje declarado contra los manejadores reales de `frontend` con servicios simulados, dos veces seguidas con la caché encendida, en cinco combinaciones (`cache_catalogo`, `cache_divisas`, ambas, y las dos primeras con `lote`): las 16 páginas son idénticas byte a byte a las del front-end sin tratar. En el primer viaje (frío), `GetProduct` 7 y `ListProducts` 1 (una llamada por clave distinta); en el segundo (caliente), ninguna llamada a `productcatalogservice` y, con `cache_divisas`, ninguna `GetSupportedCurrencies` (6 en el viaje sin caché); las demás llamadas, iguales (`CurrencyService/Convert` 16, `CartService` 7, `RecommendationService` 5, `AdService` 3, `ShippingService` 2, `CheckoutService` 1). Con `lote` y caché fría, `GetProduct` 1 y `GetProducts` 2.
- **Caducidad y tope** (reloj simulado): una entrada de 11 s con TTL de 10 s falla y cuenta como expirada; la tercera clave con tope 2 desaloja la más antigua; los contadores lo reflejan.
- **Punto de control:** valores inválidos (`cache_ttl_s` 0, `cache_max` 2,5 o 0, booleano como texto, clave desconocida) se rechazan con 400 sin cambiar nada; un cambio vacía la caché.
- **Banderas apagadas:** el viaje de B2 (`tesis_viaje_test.go`) sigue dando 73 llamadas de `frontend` por viaje y las mismas páginas en las cuatro combinaciones de `lote` y `divisas_en_proceso`.
