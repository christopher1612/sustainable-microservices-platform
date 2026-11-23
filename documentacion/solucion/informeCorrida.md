# Informe de una corrida

2026-10-24. Un recorrido. Colourful, a 18. `POST /orders` respondió 201. Las fuentes se leyeron en esa ventana y no se sumaron. No se eligió un k. Los julios no se copian.

## Aristas

| Origen | Fuente | Destino | Llamadas | Bytes |
|---|---|---|---:|---|
| front-end | registro-front | carts | 1 | no reportado |
| front-end | registro-front | orders | 1 | no reportado |
| front-end | registro-front | user | 2 | no reportado |
| orders | jaeger | carts | 1 | no reportado |
| orders | jaeger | payment | 1 | no reportado |
| orders | jaeger | shipping | 1 | no reportado |
| orders | jaeger | user | 3 | no reportado |

`catalogue` no aparece. El access log no se contó.

## Pod y energía

Prometheus devolvió CPU y bytes por segundo de 14 pods. Esos números no se copian y no son una arista.

Kepler devolvió 56 filas, zonas `core`, `dram`, `package` y `uncore`. No se sumaron. No se atribuyen a una llamada.

## Recomendación

Silencio. Motivos: `grafo_incompleto` y `fuentes_distintas`. Hueco: no se emite regla. Ningún k elegido. No hay recomendación de refactorización.
