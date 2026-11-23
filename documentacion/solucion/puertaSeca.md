# Puerta en seco y lectura de aristas

2026-10-28. Sin lectura de Kepler ni de Prometheus. El registro numérico está en `puertaSeca.json`. El tratamiento inscrito, R2, no se aplicó.

## Puerta

Cinco recorridos de un usuario, todos admitidos. Después, treinta, todos admitidos. Cada pedido admitido tiene `POST /orders` en 201 y un `id` en el cuerpo. Ningún carrito falló en esas dos ventanas.

## Un usuario

Treinta de treinta. El grafo Java del recorrido queda declarado completo. Faltan cero destinos. No está truncado. `n` es 4. El registro del front-end no entra en ese `n`.

| Origen | Fuente | Destino | Llamadas | Fracción | Bytes |
|---|---|---|---:|---:|---|
| jaeger | orders | carts | 30 | 30/180 | no reportado |
| jaeger | orders | payment | 30 | 30/180 | no reportado |
| jaeger | orders | shipping | 30 | 30/180 | no reportado |
| jaeger | orders | user | 90 | 90/180 | no reportado |

La parte igual es 1/4. El corte de `k = 2` es 2/4. La arista mayor, orders → user, está en 1/2. La regla pide estrictamente por encima. No lo supera. `k = 4` y `k = 8` tampoco. Los tres quedan informados. Ninguno queda elegido.

No se emite R1 ni R2. R4 no dispara: no hay bytes de arista. R3 no dispara: no hay ventana de silencio. El silencio de este punto es el resultado del comercio bajo los parámetros inscritos. No se baja `k`.

El registro del front-end, en la misma ventana, cuenta 31 llamadas a carts y a orders, y 62 a user. No se suman a las 30 y 90 de Jaeger. La diferencia de una llamada no se investiga como arista ni se usa de denominador.

## Cinco y diez usuarios

Esos puntos quedan bloqueados. No hay grafo y no hay `k`.

Cinco usuarios: 29 de 30. El fallo es `POST /cart` en 500, cuerpo `Unable to add to cart. Status code: 500`, latencia 0,9 s.

Diez usuarios: 27 de 30. Dos fallos iguales del carrito. El tercero es `POST /orders` en 406, cuerpo `Payment declined: amount exceeds 100.00`, latencia 0,32 s. El pago de esta aplicación rechaza un importe mayor de 100. Los recorridos entran con el mismo usuario. A esa concurrencia el carrito deja de ser un recorrido aislado: o no acepta el alta, o el importe pasa el corte. No se reintentó la ventana para conseguir treinta limpios.

## Qué no es

No es una medición de energía. No es una refactorización. No autoriza un espécimen todavía: solo deja inscrito que el comercio, en el único punto admisible, no dispara.
