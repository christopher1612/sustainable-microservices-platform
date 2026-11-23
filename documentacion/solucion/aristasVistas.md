# Aristas vistas

Un recorrido, el 2026-10-24, con Colourful. `POST /orders` respondió 201. La consulta fue `GET /api/traces?service=orders` contra Jaeger. No se eligió un k. No se leyeron joules.

Servicios que aparecieron en el colector: `carts`, `orders`, `payment`, `shipping`. El front-end de Node no está. No se inventa su arista.

El lector, sobre esa traza, dio:

| Origen | Destino | Llamadas | Bytes |
|---|---|---:|---|
| orders | carts | 1 | no reportado |
| orders | payment | 1 | no reportado |
| orders | shipping | 1 | no reportado |
| orders | user | 3 | no reportado |

`peer.service` en estas spans de cliente repite a quien llama. El destino sale de `http.url`. Una span de servidor no nombra al llamador. La base y el broker no entran. La cola no aparece como arista de aplicación.

Esto no dispara R1–R4. No hay parte igual 1/n, porque no está el conjunto completo de aristas del front-end en esta traza, y no hay bytes para `r`. El costo de Jaeger queda para la corrida de control.

## Registro del front-end, aparte

No se mezcla con la tabla de arriba. Es una lectura del registro ya guardado del ensayo de las 17:03, no una corrida nueva. El lector solo toma las líneas que el proceso imprime como salida: `front-end` hacia `carts` 965, hacia `orders` 965 y hacia `user` 1930. Bytes: no reportado. No aparece una llamada impresa hacia `catalogue`. El access log `GET /catalogue` no cuenta. Estos conteos no son E y no evalúan `p`.
