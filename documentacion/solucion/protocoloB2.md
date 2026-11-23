# Protocolo B2: R2 por lotes en Online Boutique (`GetProducts`)

**Estado: inscrito el 2026-11-18, antes de capturar, en la cadena B-E1 → B1 → B2 → B3.** Datos incorporados:

- **Niveles de B0** (`b0Resultados.json`): capacidad de trabajo C = 30 viajes/s; L40 = 12,5 y L75 = 22,5 viajes/s.
- **Efecto mínimo detectable** con 16 unidades (B0 §6.2): 0,12 % del CPU del espacio de nombres por viaje.
- **Criterio de aborto de B0 §8: se cumple.** El semiancho del IC 95 % del A/A en una copia es 0,11 %, frente al 50 % de la reducción esperada, 13,5 % (89 → 65 llamadas por viaje). *Decidido antes de inscribir:* la reducción esperada se toma en llamadas, como la define el informe 11 §7.4, porque este protocolo no predice el CPU (sección 1). El criterio se cumpliría también con cualquier reducción del CPU de al menos 0,22 %.
- **Condición previa, B-E1:** equivalencia con el criterio inscrito (TOST ±1 %). HL +0,51 %, IC 90 % [−0,05 %; +0,76 %], 9 bloques; calculado por la cadena (`plataforma/entorno/inscribir_b.py`) sobre el registro de B-E1. B2 se mide por bandera en `ob-x`.
- **Parámetros de E0:** frecuencia de referencia 2 507 475 kHz y umbral de fallos mayores 10.
- *Decidido antes de inscribir:* tolerancia de frecuencia del 15 %, no del 10 % de la serie B (`protocoloB0.md`). Con carga baja la frecuencia media sigue a la ocupación de la CPU: en B0 queda entre un 6 % y un 9 % bajo la referencia a 20 viajes/s y un 9,9 % a 10 viajes/s; en B-E1, a 12,5 viajes/s, entre un 6 % y un 11,4 % en los dos brazos, y la regla del 10 % invalidó ventanas L40 sin anomalía del anfitrión (`protocoloBE1.md` §10). Un brazo con menos CPU por viaje bajaría más la frecuencia, de modo que con el 10 % la regla invalidaría ventanas según el tratamiento. El 15 % sigue detectando el estrangulamiento térmico y los cambios de estado del procesador.
- **Entorno:** Sock Shop (`sock-shop` y `ss-x`) a cero y Prometheus a 0 réplicas, comprobados por el plan; kernel 7.2.11-arch1-1; imágenes cargadas en los tres nodos el 2026-11-18T00:20:47Z (`plataforma/entorno/campana/imagenes-boutique.json`): `tesis-ob-checkoutservice:0.10.7-x` `sha256:2da5ac9ead7f13a3acf325436ef8ec2b9666886223c32cbd3eb28fcc86d1af17`; `tesis-ob-frontend:0.10.7-x` `sha256:5b4c35c1c5594adf935502809100c1317b912ec303e81486603fe8265cc523c5`; `tesis-ob-productcatalogservice:0.10.7-x` `sha256:60e7692f1afef6f65d67d4c89a7b6219029ad581e6a14b1647a27b7ce885171a`; `tesis-ob-recommendationservice:0.10.7-x` `sha256:fae4d64adcf56ba5c280678ba95830e3c4668af6f34e4617debe3916712a2f51`.

Rigen E0 (`protocoloE0.md`) y B0 (`protocoloB0.md`) en todo lo que este no cambia. Lo que se aparte de él durante la captura se informa como desviación.

**Condición previa:** que la bandera apagada equivalga a la imagen original. Hoy está comprobada estructural y funcionalmente (sección 10); la equivalencia en recursos frente a las imágenes de referencia `tesis-ob-*:0.10.7-ref` (construidas) sigue el criterio de E1 y se decide antes de inscribir. Sin ella, B2 vuelve al diseño de dos copias con rotaciones.

## 1. Pregunta, hipótesis y métricas

- **Pregunta:** ¿cuánto CPU y energía por viaje ahorra sustituir las lecturas una a una del catálogo (`GetProduct` por elemento) por una lectura por lotes compuesta en el proveedor (`GetProducts(ids)`), sin cambiar servicios ni despliegue? Es la realización R2-lote que el motor emite sobre `frontend → productcatalogservice` (k = 4) y la alternativa a R1 sobre la misma familia de aristas (B3).
- **Hipótesis inscritas**, con el signo predicho:
  - **H1** (`lote` frente a `ref`): efecto < 0 en la métrica principal;
  - **H2, contraste secundario** (`divisas` frente a `ref`): la conversión de divisas en proceso con `currencyservice` desplegado y sin llamadas (la parte dinámica de R1 de B3) tiene efecto < 0. No sustituye a B3: no incluye el ahorro estático del pod retirado.
- **Métricas, en jerarquía** (cada una se contrasta solo si la anterior rechaza): (1) CPU-segundos del espacio de nombres por viaje completado; (2) energía del paquete por viaje (RAPL `package`); (3) CPU-segundos del par por viaje: `frontend` + `productcatalogservice` (+ `checkoutservice`, que también agrega) para H1; `frontend` + `checkoutservice` + `currencyservice` para H2. Instrucciones por viaje junto a cada una. El veredicto de balance distingue optimización neta de desplazamiento: se informa el cambio de CPU de `productcatalogservice` por separado.
- **Predicciones estructurales** (informe 11 §3.1 y §5.1; comprobadas en la sección 10): con el lote, 89 → 65 llamadas por viaje; `frontend → productcatalogservice` 33 → 10 y `checkoutservice → productcatalogservice` 2 → 1; las demás aristas iguales. Con las divisas en proceso, 89 → 64 y 14 → 12 aristas. Las predicciones de efecto son de llamadas, no de CPU ni de energía.

## 2. Brazos y comprobaciones de manipulación

Una sola copia, `ob-x` (`plataforma/entorno/campana/ob-x`), con las imágenes con bandera. Banderas en `frontend` (puerto 8080) y `checkoutservice` (8081), `POST /admin/brazo` y `GET /admin/estado`, sin reiniciar; el arnés las fija y comprueba antes de cada ventana.

| Brazo | `lote` | `divisas_en_proceso` | Llamadas por viaje | Aristas | f→pcat | co→pcat | f→curr | co→curr |
|---|---|---|---|---|---|---|---|---|
| `ref` | apagada | apagada | 89 | 14 | 33 | 2 | 22 | 3 |
| `lote` | encendida | apagada | 65 | 14 | 10 | 1 | 22 | 3 |
| `divisas` | apagada | encendida | 64 | 12 | 33 | 2 | 0 | 0 |

- **Qué hace `lote`** (`plataforma/refactor/boutique/`): en la página de producto, `GetProduct` del producto principal y un `GetProducts` con todos los recomendados (se piden los cinco y se muestran cuatro, como upstream; pedir solo cuatro sería otro cambio, la variante TB′ del informe 11); en el carrito, un `GetProducts` con los artículos y los recomendados juntos, tras la cotización del envío; en el pedido, un `GetProducts` con los recomendados; en `checkoutservice`, un `GetProducts` con los artículos. Con la lista vacía no hay llamada (upstream tampoco hace ninguna). `productcatalogservice` resuelve el lote recorriendo su catálogo en memoria una vez por identificador, la misma búsqueda de `GetProduct`, conservando orden y repeticiones; `NotFound` si falta alguno.
- **Por ventana:** contadores de llamadas cliente de `frontend` y `checkoutservice` (`GET /admin/llamadas`, `contadores` de `b2.json`) por viaje, con los valores de la tabla por servicio de destino (tolerancia ±0,25). Fuera de tolerancia o ilegibles, la ventana es inválida (regla «manipulación»).
- **Al inicio** (pasos `trazas`, `censo-ref`, `censo-lote`, `censo-divisas` y `equivalencia`): con trazado, un censo del arnés de 40 viajes en cada brazo (`censo_boutique.py`, con la predicción exigida): llamadas por viaje y por arista según las trazas y según los contadores iguales a la tabla, todos los viajes admitidos; y equivalencia funcional (`comprobaciones.py censo` de 18 viajes por brazo y `comprobaciones.py equivalencia`): en los tres brazos, mismas páginas (estado, título, importes en orden y número de enlaces a productos) y mismo total de pedido para los mismos productos y divisa. Si falla, se aborta. Los censos quedan en el registro con su volcado de Jaeger: cada pareja (`censo-ref`, `censo-lote`) y (`censo-ref`, `censo-divisas`) se recolecta y pasa por `plataforma comparar` para comprobar la postcondición de R2 en datos reales. **Al final** (`trazas-fin`, `censo-fin`): censo del brazo `lote`; si falla, se informa y no se analiza hasta diagnosticarlo.
- **Pedidos por ventana:** el contador de `SendOrderConfirmation` de `checkoutservice` debe crecer tanto como los viajes admitidos por el generador (regla «pedidos» del perfil de Online Boutique, `protocoloB0.md` §5).

## 3. Declaraciones que pide la especificación (R2, `02-catalogo.md` §2.2)

- **Condición de realización:** el proveedor compone la respuesta agregada desde su almacén sin repetir el trabajo que la agregación sustituye (`fuentes/productcatalogservice/tesis_lote.go`; misma búsqueda por identificador, `EXTRA_LATENCY` una vez por llamada).
- **Postcondición, `m_desp`:** `GET /product/{id}` 2 (el principal y el lote de recomendaciones; R2 seguirá emitiéndose como composición de dos llamadas y el informe lo mostrará); `GET /cart` 1; `POST /cart/checkout` 1 en `frontend` y 1 en `checkoutservice`; `GET /` 1 (`ListProducts`, sin cambio); `POST /cart` 1 (`GetProduct`, sin cambio). Las aristas ajenas a `u → productcatalogservice` conservan su `R_t` por transacción (sección 10).
- **Efectos laterales declarados:** las respuestas de `productcatalogservice` crecen (medido: `GetProducts` de `frontend` 67 B de petición y 850 B de respuesta de media; de `checkoutservice`, 24 y 305 B); en el carrito, el orden de las llamadas cambia (el lote va después de `GetQuote`); un fallo de `GetProducts` hace fallar el carrito, mientras que upstream solo lo hacía con los artículos y toleraba el fallo de las recomendaciones: es la pérdida de la semántica de fallo parcial que R2 declara.
- **Calificadores:** variante lote; clase temporal secuencial (concurrencia máxima 1 en todas las trazas, informe 11 §1.3); sin escrituras entre las llamadas agregadas.
- **Activaciones:** observables (los spans cliente de `frontend` enlazan con su span servidor); no hace falta `activacion_unica`. Declaraciones en `plataforma/entorno/campana/b-declaraciones.json`.

## 4. Diseño en bloques

- **Niveles:** L40 = 12,5 y L75 = 22,5 viajes por segundo (rodilla de B0).
- **Bloque:** para cada nivel, tres ventanas contiguas, una por brazo, en secuencias de Williams de tres tratamientos (dos cuadrados), asignadas por rondas barajadas con la semilla **20261207** (antes 20261203; véase la decisión previa a la captura, abajo); el orden de los niveles dentro del bloque se baraja.
- **Calentamiento:** 900 s a 10 viajes por segundo repartidos entre los brazos tras desplegar.
- **Bloques:** 8 (16 unidades bloque × nivel). **Parada inscrita:** 8 bloques; un bloque con alguna ventana inválida se repite una vez al final. **Tope:** 10 h.
- **Duración estimada:** 48 ventanas × 4,43 min ≈ 3,5 h, más el despliegue con trazado y los tres censos con la equivalencia (0,3 h), el despliegue sin trazado con 900 s de calentamiento (0,3 h), el censo final (0,2 h), calibración y retirada (0,1 h): **≈ 4,6 h**. Plan exacto: `plataforma/entorno/campana/b2.json`.
- **Decisión previa a la captura (2026-11-17): de 12 a 8 bloques.** Por plazo, los autores reducen a 2/3 los bloques de las campañas aún no inscritas; B2 está en borrador y no tiene ninguna ventana capturada, así que la decisión no depende de sus datos. Justificación de potencia:
  - En Sock Shop la precisión de este diseño sobra frente a efectos de este orden: en S2 (22 unidades) el IC 95 % de H1 en el espacio de nombres tiene un semiancho de unos 0,15 puntos frente a un efecto de −4,2 % (`s2Resultados.json`). Con 16 unidades el semiancho crece en torno a √(24/16) ≈ 1,22 veces si el ruido de Online Boutique es parecido; el criterio de B0 (§8 de `protocoloB0.md`) sigue decidiendo antes de capturar si la precisión basta, ahora con 16 unidades en lugar de 24.
  - Con 16 unidades la prueba exacta por cambio de signo alcanza p mínimos de 1/65 536, muy por debajo del nivel de Holm entre H1 y H2 (0,025).
  - **Equilibrio.** Con tres brazos el diseño de Williams usa seis secuencias (dos cuadrados latinos); 8 bloques son una ronda completa y dos secuencias de la segunda. Para que esas dos no desequilibren las posiciones, la semilla pasa a ser la primera desde 20261206 (la 20261204 y la 20261205 son de B4 y B5) cuya segunda ronda empieza por dos secuencias del mismo cuadrado: 20261207 (secuencias 3 y 4). Así cada brazo ocupa cada posición 2 o 3 veces por nivel; con 20261203 el brazo `ref` habría ido primero 4 de 8 veces. Es una restricción del sorteo fijada sin datos. La sensibilidad de §6.8 ajusta por posición.

## 5. Reglas de validez

Las de B0 (§5): las de E0 aplicables a este sistema más banderas, manipulación y estrangulamiento (`nr_throttled` > 0 en algún pod). Una unidad bloque × nivel entra en el análisis solo si sus tres ventanas son válidas.

## 6. Análisis (inscrito)

1. **Contraste por unidad:** log(y_lote / y_ref) para H1 y log(y_divisas / y_ref) para H2.
2. **Estimación:** Hodges–Lehmann con intervalo al 95 % por los promedios de Walsh; se informa como porcentaje (e^x − 1).
3. **Prueba:** aleatorización por cambio de signo estratificada por nivel, unilateral en la dirección predicha.
4. **Multiplicidad:** Holm entre H1 y H2 con α = 0,05 sobre la métrica principal; dentro de cada hipótesis, la jerarquía de la sección 1. H1 entra además en la familia entre reglas y sistemas de `04-evaluacion-experimental.md` §4.6.
5. **Controles negativos (TOST al 90 %, margen ±2 %):** CPU por viaje de `cartservice`, `adservice` y `shippingservice` (su trabajo no cambia con ningún brazo); `currencyservice` con `lote`.
6. **No inferioridad:** latencia p95 del viaje, margen +5 %; equivalencia de la tasa lograda, margen ±2 %. Latencia por paso, descriptiva (la página de producto y el carrito deberían bajar: las llamadas eran secuenciales).
7. **Descriptivo:** CPU por viaje de cada servicio, balance `frontend` frente a `productcatalogservice`, efecto por nivel, CPU por llamada eliminada.
8. **Sensibilidad (no principal):** log(y) ~ brazo + posición + bloque × nivel con todas las ventanas válidas; sin el primer bloque.

## 7. Criterios de lectura

- H1 rechaza y el CPU de `productcatalogservice` no sube más que lo que baja el de `frontend`: optimización neta. Si sube más, desplazamiento: se informa como tal, aunque el espacio de nombres baje.
- H1 no rechaza: se informa el intervalo frente al efecto mínimo detectable de B0; con 24 llamadas menos por viaje, un efecto nulo dice que el coste por llamada gRPC local es pequeño frente al trabajo de renderizado, y acota la lectura del resultado de Sock Shop.
- La comparación con Xiao et al. es solo de signo y orden de magnitud: su *Request Bundle* agrupa peticiones del cliente al frontend, no llamadas internas, y su métrica es potencia del nodo sin unidad funcional (informe 11 §4).

## 8. Criterios de aborto

- Antes de capturar: el criterio de B0 para B2 (la mitad del IC95 de la diferencia A/A supera el 50 % de la reducción esperada); el censo inicial o la equivalencia funcional fallan tras dos correcciones (se abandona el tratamiento).
- Durante la captura: los de `campana.motivo_aborto`; `nr_throttled` > 0 persistente sin límites; memoria fuera de la regla en más del 20 % de las ventanas; el tope de horas.

## 9. Límites y pendientes

- **Arnés:** ejecuta el plan con el perfil de Online Boutique (`protocoloB0.md` §9); el paso `desplegar` retira Jaeger y el colector al volver del censo (poda). Un bloque de juguete de este plan (ventanas de un minuto, 5 y 10 viajes/s, llegadas uniformes) se completó en `ob-x` el 2026-11-15 con sus seis ventanas válidas y los contadores de cada brazo en su valor (`frontend → productcatalogservice` 10,0 en `lote` y 33,0–33,1 en los otros; `frontend → currencyservice` 0 en `divisas`) (`documentacion/mejora/entorno/online-boutique.md`).
- **Lazo cerrado con los censos de extremo a extremo** (2026-11-15, 40 viajes por brazo): `plataforma comparar` sobre (`ref`, `lote`) da la postcondición de R2 **cumplida** en las cuatro tratadas (`M_t` de `frontend → productcatalogservice` 6 → 2 en `GET /product/{id}`, 6–7 → 1 en `GET /cart`, 5 → 1 en `POST /cart/checkout`; `checkoutservice → productcatalogservice` 2 → 1), con las demás aristas iguales cuando las otras tratadas se declaran laterales entre sí (`--lateral`); al rediagnosticar dejan de emitirse tres de las cuatro (la de la página de producto sigue con `m` = 2, como declara `m_desp`).
- El brazo `divisas` mide la parte dinámica de R1 con el pod de `currencyservice` vivo y ocioso: no es B3.
- Las recomendaciones y los anuncios son aleatorios en todos los brazos; la equivalencia compara su número, no su identidad.

## 10. Prueba previa (2026-11-15, no confirmatoria)

En `ob-x` con trazado (`plataforma/refactor/boutique/evidencia/`), 20 viajes por variante:

- **Llamadas por viaje** (trazas / contadores sin rec→pcat): `ref` 89 / 84 en 14 aristas; `lote` 65 / 60 en 14; `divisas` 64 / 59 en 12; `lote` y `divisas` a la vez, 40 / 35 en 12. Por arista, exactamente las de la tabla de la sección 2.
- **Equivalencia funcional:** las cinco variantes (incluido el brazo sin `currencyservice` de B3) dan las mismas páginas, importes y total de pedido en los 20 viajes.
- **Sin clúster** (en cada construcción de las imágenes): `GetProducts(ids)[i]` igual a `GetProduct(ids[i])` (`proto.Equal`) para todas las secuencias con repetición de longitud 0 a 3 de los nueve identificadores y 2 000 secuencias aleatorias de longitud 4 a 12, con el mismo error `NotFound`; el viaje completo contra los manejadores reales de `frontend` con servicios simulados da 73 → 50 llamadas de `frontend` con el lote y páginas idénticas byte a byte en las cuatro combinaciones de banderas; `PlaceOrder` da 11 → 10 llamadas de `checkoutservice` y el mismo pedido.
