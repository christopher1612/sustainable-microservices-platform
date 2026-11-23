# Factibilidad de un segundo sistema con n > 4

2026-11-07. Sonda de factibilidad, no diagnóstico inscrito. Sin energía. No se eligió ningún `k` y no se corrió el motor sobre estas capturas.

## Pregunta

Sock Shop tiene n = 4 y la arista `orders → user` cae en la frontera k/n = 2/4. ¿Existe un segundo sistema de referencia que produzca, en el mismo clúster kind y con el mismo Jaeger 1.22, un grafo trazado de aplicación con n > 4 que la plataforma pueda leer?

## Candidatos desplegados

| | Online Boutique | TeaStore |
|---|---|---|
| Versión | `v0.10.7` (publicada 2026-09-18) | `v1.4.2` (2022-08-17) |
| Manifiesto | `release/kubernetes-manifests.yaml` del tag | `examples/kubernetes/teastore-clusterip.yaml` del tag |
| SHA-256 del manifiesto descargado | `ae3c20181c051048e6a5cae51fa530681affa4043ba60ae95d4f39e1262f2744` | — |
| Puente de trazas | otelcol-contrib 0.160.0 (OTLP → Zipkin) | otelcol-contrib 0.160.0 (receptor jaeger thrift_http → Zipkin) |
| Carga | loadgenerator, USERS=2 | bucle curl, 115 iteraciones (200/302) |
| Ventana | 341 s, 985 trazas | 247 s, 888 trazas |
| Servicios con spans | frontend, checkout, productcatalog, currency, payment, email, recommendation | webui, auth, persistence, image, recommender |
| Servicios sin spans | cart (C#), ad (Java), shipping: el propio código de la versión dice que el trazado no está implementado; las llamadas hacia ellos sí se ven como spans cliente del llamador | registry |
| Aristas de aplicación | **n = 14** | n = 5 |
| Bytes por arista | ninguno en spans gRPC | ninguno |
| Lector actual (`aristas.py`) | 0 aristas: no hay `http.url`, `peer.service` ni `net.peer.name` | 0 aristas |

Receta en `plataforma/entorno/segundo_sistema/` (kustomization, colector, carga y el script de la sonda). El manifiesto de la aplicación no se versiona: se descarga del tag y se comprueba con su SHA-256. Trazas crudas comprimidas: `factibilidadBoutiqueTrazas.json.gz` y `factibilidadTeaStoreTrazas.json.gz`.

## Online Boutique

Destino de cada span cliente: el servicio gRPC de `rpc.service` (Python) o la parte de `rpc.method` antes de `/` (Go), último segmento en minúsculas. `hipstershop.CartService` da `cartservice`, el nombre del Service de Kubernetes. Sin ambigüedad en los nueve servicios. Los exportadores trazan su propia llamada `TraceService/Export` (201 spans): hay que excluirla, como hoy se excluyen `zipkin` y `jaeger`.

| Arista | Llamadas en 341 s |
|---|---|
| frontend → productcatalogservice | 730 |
| frontend → currencyservice | 483 |
| frontend → cartservice | 147 |
| frontend → recommendationservice | 116 |
| frontend → adservice | 103 |
| frontend → shippingservice | 31 |
| frontend → checkoutservice | 3 |
| recommendationservice → productcatalogservice | 115 |
| checkoutservice → currencyservice | 8 |
| checkoutservice → cartservice | 6 |
| checkoutservice → shippingservice | 6 |
| checkoutservice → productcatalogservice | 5 |
| checkoutservice → paymentservice | 3 |
| checkoutservice → emailservice | 3 |

Con n = 14, k/n vale 0,143, 0,286 y 0,571. Solo como lectura aritmética de esta sonda (1 759 llamadas): `frontend → productcatalogservice` tiene 0,415 y queda lejos de cualquier frontera; `frontend → currencyservice` tiene 0,275, cerca de 0,286. No es un resultado: el perfil de carga no estaba inscrito y la mezcla del loadgenerator es aleatoria.

Conectividad: los servicios Node escriben spans servidor sin referencia al padre (0 de 494), así que hay trazas con varias raíces. Derivar aristas por padre-hijo encuentra 6; derivarlas por `rpc.method` encuentra las 14. El lector ya trabaja con spans cliente, que es lo que sirve aquí.

## TeaStore

Cada servicio escribe una span por petición entrante, llamada `op`, mal etiquetada como `span.kind=client`, sin URL, método ni bytes. Las llamadas salientes no crean span. Las aristas solo se obtienen del par padre-hijo entre procesos. El grafo es una estrella alrededor de webui con una arista más (`auth → persistence`); n = 5 y k = 8 es inalcanzable. Depende de un error de etiquetado en una versión sin mantenimiento.

## Cambio que necesitaría el lector para Boutique

Cuando las etiquetas HTTP no dan destino, usar `rpc.service` o `rpc.method.split("/")[0]`, último segmento, en minúsculas; añadir `traceservice` a los nombres excluidos. Pruebas: una span estilo Go y otra estilo Python llegan al mismo destino; `TraceService/Export` se descarta; las entradas de Sock Shop dan exactamente la misma salida; `bytes` queda en `None` sin etiquetas de tamaño, de modo que R4 se abstiene.

## Riesgos

- Sin bytes por arista: en el segundo sistema R4 se abstiene. Obtenerlos exigiría reconstruir imágenes con instrumentación de tamaño de mensaje gRPC; no se verificó.
- Las aristas de checkout son raras a 2 usuarios (3 a 8 llamadas en 341 s): un protocolo con ventana por número de pedidos, como en Sock Shop, las haría estables.
- Mezcla aleatoria del loadgenerator y recomendaciones aleatorias: las cuentas varían entre corridas.
- Memoria: unos 2,5 GiB de límites para Boutique. Reproducción en unos 15 minutos.
- Tres servicios sin trazado propio: sus llamadas salientes (por ejemplo, cart → redis, que es base de datos y no entra en E) no se ven.

## Lectura

Boutique es factible con un cambio pequeño y comprobable en el lector, y da un grafo de dos niveles con n = 14, lejos de la frontera de Sock Shop. TeaStore no aporta lo suficiente (n = 5, sin destinos explícitos). Ninguno da bytes. Estado de los namespaces `boutique` y `teastore`: todas las réplicas en cero, sin borrar.
