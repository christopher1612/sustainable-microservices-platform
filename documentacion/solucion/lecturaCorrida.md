# Lectura de una corrida

2026-10-24, un recorrido, Colourful, `POST /orders` 201. Las dos fuentes se leyeron de esa misma ventana. No se suman. No se eligió un k. No se leyeron joules.

Las trazas de Jaeger se pidieron a `orders`, `carts`, `shipping` y `payment`, y se dejó una sola copia por `traceID` antes de leer. Sin eso, la misma span se contaría varias veces.

| Origen | Fuente | Destino | Llamadas | Bytes |
|---|---|---|---:|---|
| orders | jaeger | carts | 1 | no reportado |
| orders | jaeger | payment | 1 | no reportado |
| orders | jaeger | shipping | 1 | no reportado |
| orders | jaeger | user | 3 | no reportado |
| front-end | registro-front | carts | 1 | no reportado |
| front-end | registro-front | orders | 1 | no reportado |
| front-end | registro-front | user | 2 | no reportado |

El front-end no está en Jaeger. Jaeger no está en el registro del front-end. `catalogue` no aparece en ninguna de las dos. El access log `GET /catalogue` no se contó. La cola no aparece como arista de aplicación.

Esto no es E para evaluar `p` o `r`. Es la lectura consolidada de una corrida, con el origen escrito en cada fila.
