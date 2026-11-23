# Corrida de control

2026-10-28. Una sola pasada, primero con la pila y después sin ella. La fuente es `kepler_pod_cpu_joules_total`. Clase: estimación. No es un medidor de pared, no es el joule de una arista y no es una regla. El registro numérico está en `controlObservacion.json`. Aquí no se suma `package` con `core` ni con `uncore`.

La pila quedó restaurada. `spring.zipkin.enabled=true` en carts, orders, queue-master y shipping. `ZIPKIN` de payment volvió a `http://zipkin.jaeger.svc.cluster.local:9411/api/v1/spans`. Jaeger tiene una réplica lista. El script salió con error porque `payment` tardó más de 180 s en el rollout de la restauración. El flag ya estaba escrito. No se quedó apagada.

## Qué no entra

El punto de 1 usuario sin observación cerró 13 de 47 pedidos. Con observación cerró 51 de 51. No es la misma carga. Ese punto no se compara.

`uncore` bajó dentro de varias ventanas, también en pods que esta corrida no reinició (`carts-db`, `catalogue`). Esas filas quedan inválidas. No se rellenan con cero.

Jaeger no tiene fila en la condición sin observación. Eso es ausencia, no un cero.

## Meseta de 5 y de 10

Los pedidos cerraron, pero no en el mismo número. 5 usuarios: 224 con observación y 213 sin ella. 10 usuarios: 412 y 442. No se divide el contador por pedido. Hacerlo después de ver la tabla sería otra medida.

Delta de `package`, en joules estimados, durante los 60 s de meseta:

| Servicio | 5 con | 5 sin | 10 con | 10 sin |
|---|---:|---:|---:|---:|
| orders | 93,8 | 37,6 | 74,8 | 53,9 |
| carts | 156,8 | 67,5 | 127,7 | 78,3 |
| shipping | 39,6 | 9,4 | 23,8 | 16,5 |
| payment | 1,5 | 1,8 | 1,8 | 2,3 |
| queue-master | 0,4 | 0,3 | 0,6 | 0,5 |
| front-end | 56,2 | 108,8 | 72,0 | 163,3 |
| user | 9,0 | 19,1 | 13,6 | 31,3 |
| jaeger | 2,4 | no corre | 3,9 | no corre |

`dram` va en el JSON, en la misma dirección que `package` para estos servicios. No se le suma.

## Qué se puede decir

No hay una bajada uniforme al apagar el monitor. orders, carts y shipping mueven menos contador sin la pila. front-end y user mueven más. El pod de Jaeger, cuando corre, es una fracción pequeña al lado de orders o carts. payment no se mueve en el mismo sentido.

Eso no es un ahorro, no elige un k y no autoriza quitar la observación de la recomendación. Es el costo del monitor en esta máquina, estimado, una vez, con la carga no exactamente igual. Una refactorización que se mida después tiene que separar este costo. No puede atribuírselo al cambio de diseño.
