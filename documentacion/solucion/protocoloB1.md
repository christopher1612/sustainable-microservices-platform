# Protocolo B1: tamaños de mensaje gRPC y diagnóstico previo de Online Boutique

**Estado: inscrito el 2026-11-18, antes de capturar, en la cadena B-E1 → B1 → B2 → B3.** Imágenes de la tesis cargadas en los tres nodos el 2026-11-18T00:20:47Z (`plataforma/entorno/campana/imagenes-boutique.json`): `tesis-ob-checkoutservice:0.10.7-x` `sha256:2da5ac9ead7f13a3acf325436ef8ec2b9666886223c32cbd3eb28fcc86d1af17`; `tesis-ob-frontend:0.10.7-x` `sha256:5b4c35c1c5594adf935502809100c1317b912ec303e81486603fe8265cc523c5`; `tesis-ob-productcatalogservice:0.10.7-x` `sha256:60e7692f1afef6f65d67d4c89a7b6219029ad581e6a14b1647a27b7ce885171a`; `tesis-ob-recommendationservice:0.10.7-x` `sha256:fae4d64adcf56ba5c280678ba95830e3c4668af6f34e4617debe3916712a2f51`. Decidido antes de inscribir: B1 no toma los parámetros de E0 (frecuencia de referencia, umbral de fallos mayores). Sus reglas de validez son las de la sección 5, porque no mide CPU ni energía. El entorno es el de la serie B (`protocoloB0.md`, estado). Sin energía ni CPU: B1 es estructural. Lo que se aparte de él durante la captura se informa como desviación.

## 1. Pregunta, hipótesis y métricas

- **Pregunta:** con los tamaños de petición y respuesta medidos en cada llamada gRPC, ¿qué emite el motor sobre Online Boutique bajo el generador determinista, antes de tratar? En particular: ¿siguen disparando R1 y R2 sobre `frontend → productcatalogservice` (k = 4) y `frontend → currencyservice` (k = 2), y dispara R4 sobre `recommendationservice → productcatalogservice`, como predijo el informe 11 §3.0 con bytes estimados?
- **Predicciones inscritas** (de `contrafactual.py`, informe 11 §3.0, y del censo de la sección 10): p(f→pcat) = 33/89 ≈ 0,37 > 4/14 y p(f→curr) = 22/89 ≈ 0,25 > 2/14; R4 dispara sobre rec→pcat con r ≈ 0,41 (en llamadas pesa 5/89 ≈ 6 %; en bytes de respuesta, 5 × 1 365 B por viaje).
- **Métricas:** llamadas por viaje y por arista; tamaño medio de petición y de respuesta por método y por arista; respuestas distintas por método (huella `rpc.response.hash`); instancia que responde (`k8s.pod.name` en los spans servidor); resultado del motor por regla, arista y operación.

## 2. Instrumentación (lo que se mide y cómo)

- **Por qué hace falta:** otelgrpc ≥ v0.67.0 (Online Boutique usa v0.71.0) ya no registra tamaños ni con `WithMessageEvents`; la instrumentación de Python 0.60b1 tampoco (informe 11 §3.3).
- **Go** (`frontend`, `checkoutservice`, `productcatalogservice`): un `stats.Handler` que envuelve el de otelgrpc (`plataforma/refactor/boutique/fuentes/comun/tesis_observacion.go`). En cada llamada cuyo span se graba suma `Length` (tamaño sin comprimir, sin marco gRPC ni HTTP/2) de los mensajes de petición y de respuesta y, al llegar `*stats.End` y antes de que otelgrpc cierre el span, añade `rpc.request.size`, `rpc.response.size`, `rpc.request.hash` y `rpc.response.hash` (primeros 16 dígitos hexadecimales del SHA-256 de la serialización determinista del primer mensaje) y, en los spans servidor, `k8s.pod.name`. Con el trazado apagado no añade nada al contexto: solo cuenta la llamada para `/admin/llamadas` (un incremento atómico).
- **Python** (`recommendationservice`): `request_hook` y `response_hook` de `GrpcInstrumentorClient` con `ByteSize()` y la misma huella (`fuentes/recommendationservice/tesis_observacion.py`).
- **Quedan instrumentados:** los spans cliente de `frontend`, `checkoutservice` y `recommendationservice` (los tres únicos clientes del grafo de aplicación) y los spans servidor de `checkoutservice` y `productcatalogservice`. **No quedan instrumentados:** `currencyservice` y `paymentservice` (Node; solo servidores), `emailservice` (Python; solo servidor), `cartservice` (C#), `adservice` (Java) y `shippingservice` (Go), que no tienen trazado propio en v0.10.7. Ninguno es cliente de otro servicio de aplicación, así que todas las aristas del grafo tienen tamaños.
- **Prueba de la instrumentación:** `tesis_observacion_test.go` hace una llamada real por un servidor en memoria con los dos envoltorios y comprueba que los spans cliente y servidor llevan tamaños iguales a `proto.Size` de los mensajes, las mismas huellas en los dos lados y la instancia solo en el servidor; se ejecuta en cada construcción de la imagen.
- **Nombres:** atributos propios del proyecto (semconv v1.40 retiró los tamaños de RPC). La recolección los lee como tamaños de carga útil sin comprimir porque el archivo de declaraciones lo declara para los emisores (`tamanos` de `online-boutique.json`: `frontend`, `checkoutservice`, `productcatalogservice` y `recommendationservice`), y el lector heredado de aristas (`plataforma/dependencias/aristas.py`) los acepta como alias de `http.request.size` y `http.response.size`.

## 3. Declaraciones que pide la especificación

R4 exige tamaños completos (ahora disponibles en todas las aristas), la proyección o los campos que usa el receptor (`bytes_usados`) y una muestra de cuerpos. Para rec→pcat se declara: `recommendationservice` usa solo `id` de cada `Product` de `ListProductsResponse` (`recommendation_server.py:70-86`). R5 exige huella e instancia: las da la instrumentación; la declaración G5 de tolerancia a datos obsoletos no se hace en B1. Las demás, en `plataforma/entorno/campana/declaraciones/online-boutique.json` y `b-declaraciones.json`.

## 4. Diseño

- Copia `ob-x` con el componente de trazado (`plataforma/entorno/campana/ob-x-trazas`: Jaeger 1.22 en memoria y colector propios, exportación por Zipkin como en el diagnóstico previo), banderas apagadas.
- **Censo** (paso `censo` del arnés, `plataforma/entorno/censo_boutique.py`): 40 viajes a 2 viajes/s con llegadas uniformes, variante `base`, con la predicción exigida.
- **Diagnóstico:** seis celdas (2, 5 y 10 viajes por segundo × dos repeticiones), cada una un censo del arnés con 60 s de arranque que no cuentan, **300 viajes** en la meseta (150, 60 y 30 s) y una ventana de silencio trazada de 60 s (nivel `S0`), con el generador determinista en lugar del de Locust. Se fija el número de viajes y no la duración de la meseta porque a 10 viajes/s 300 s darían unas 28 000 trazas de `frontend` (9,5 por viaje, medido), por encima del límite de la consulta (5 000) y de la memoria de Jaeger (20 000 trazas, límite de 768 MiB). La consulta a Jaeger empieza un segundo antes de la meseta. Jaeger se reinicia entre celdas (paso `jaeger-*`) para vaciarlo.
- **Motor:** el paso `diagnostico` recolecta cada celda con su silencio (`plataforma recolectar arnes --censo diag-… --paso diag-…-silencio`) y la diagnostica (`plataforma diagnosticar`), con `online-boutique.json`.
- **Duración estimada:** ≈ 1,2 h. Plan: `plataforma/entorno/campana/b1.json`.

## 5. Reglas de validez

Una celda es válida si todos sus viajes se admiten, Jaeger no se reinicia (memoria), la cobertura de spans servidor de `productcatalogservice` frente a los spans cliente que lo llaman está en 1 ± 0,05, y todos los spans cliente de aplicación llevan tamaños. Si Jaeger cae por memoria más de dos veces, se acorta la meseta, no el muestreo (informe 11 §7.4).

## 6. Análisis (inscrito)

1. Motor de la plataforma sobre las seis celdas, con la versión inscrita del catálogo; resultado por regla, arista y operación.
2. Comparación con las predicciones de la sección 1 y con el diagnóstico con Locust (`segundoSistema.md`).
3. **Validación cruzada de tamaños:** Σ`rpc.response.size` de los spans cliente frente a los spans servidor de `productcatalogservice` en las mismas llamadas (deben ser iguales), y frente a la estimación por codificación del informe 11 (148,9 B por `Product`, 1 365 B por `ListProductsResponse`).

## 7. Criterios de lectura

Si R4 no dispara sobre rec→pcat con tamaños medidos, se informa con su r observado; la predicción era una estimación. Que k = 2 dispare sobre aristas cercanas a 2/n es una propiedad del predicado y se informa, no se corrige.

## 8. Criterios de aborto

El censo no reproduce 89 llamadas por viaje en 14 aristas; algún span cliente de aplicación sin tamaños; la cobertura servidor fuera de 1 ± 0,05 en más de una celda.

## 9. Límites y pendientes

- **Lector heredado:** `plataforma/dependencias/aristas.py` acepta `rpc.request.size` y `rpc.response.size` cuando faltan los atributos HTTP (sin cambio en ninguna instantánea, ni en las abstenciones publicadas de R4 sobre el diagnóstico con Locust, cuyos spans no traían tamaños).
- **Diagnóstico determinista:** lo hacen los censos del arnés (sección 4); `diagnostico_boutique.py`, el del diagnóstico con Locust, no cambia.
- **Lo que el censo de extremo a extremo ya mostró** (2026-11-15, 40 viajes, `documentacion/mejora/entorno/online-boutique.md`): R2 se emite en las aristas de catálogo y de divisas de `frontend` (`GET /product/{id}`, `GET /cart`, `POST /cart/checkout`, `GET /`) y de `checkoutservice` a catálogo, carrito y envíos; R1 sobre `frontend → currencyservice` (variante biblioteca, `ex` = 22/25, `sin_estado` declarado) queda abstenida por `evidencia_operacional` (G4) y R1 sobre `checkoutservice → currencyservice` por `propagacion_rota` (`orf` = 1, por el `context.TODO()` de abajo); R4 no se emite en ninguna arista: la mayor respuesta medida, `ListProducts` (1 365 B, igual a la estimación del informe 11), queda 83 B por debajo de `beta_min` = 1 448 B. La predicción de la sección 1 sobre R4 en rec→pcat no se cumple con tamaños medidos.
- `checkoutservice` rompe la propagación en `Convert` (`context.TODO()`, `main.go:360`): sus tres conversiones por pedido abren trazas propias. No cambia la cuenta por arista; sí la atribución por traza. Se deja igual (informe 11 §7.3).

## 10. Prueba previa (2026-11-15, no confirmatoria)

Censo de 20 viajes en `ob-x` con trazado (`plataforma/refactor/boutique/evidencia/base.json`): 89 llamadas por viaje en 14 aristas; todos los spans cliente con tamaños. Tamaños medios medidos por llamada: `GetProduct` 12 B de petición y 149–150 B de respuesta; `ListProducts` 0 y 1 365 B (igual a la estimación del informe 11); `Convert` 20 y 12,9 B; `GetSupportedCurrencies` 0 y 165 B; `ListRecommendations` 50 y 60 B; `GetCart` 38 y 35,6 B (frontend); `PlaceOrder` 159 y 208,8 B; `SendOrderConfirmation` 229,8 y 0 B. `GetProduct` de `frontend` tuvo 9 respuestas distintas en 640 llamadas; `ListProducts`, una sola en las 20 de `frontend` y una en las 100 de `recommendationservice`.

## 11. Desviaciones operativas de la captura (2026-11-18)

- **Primer intento detenido por la memoria de Jaeger (05:24).** Durante el calentamiento de 600 s a 5 viajes/s, Jaeger de `ob-x` se reinició por falta de memoria con el límite de 768 Mi del componente de trazado. En la celda `diag-D2-1` volvió a morir al responder la consulta de trazas, que terminó con una respuesta vacía. El censo de 40 viajes y la ventana de silencio de esa celda sí quedaron registrados, pero la celda no. El registro se apartó entero en `material-local/campanas/b1/abortado-2026-11-18/` y B1 se volvió a capturar desde el principio, con el mismo plan.
- **Límite de memoria de Jaeger de 768 Mi a 3 Gi** (`0e63a6a`), en el componente que comparten `ob-x-trazas` y los demás overlays con trazado. Es un límite, no una reserva: no cambia lo que mide B1 (cuentas, tamaños y estructura de las trazas). Tampoco el CPU de las campañas con trazado, porque el recolector de memoria de Go no depende del límite del contenedor.
