# Ensayo previo

Cerrado el 2026-10-24, de 17:03:33 a 17:08:40. No se eligió un k ni un q. No se leyeron joules ni intensidad de carbono.

## Ajustes de entorno

Quedaron inscritos en `protocoloEnsayo.md`. No son reglas.

- Artículo: el primero del catálogo con precio menor que 50. En esta corrida fue Colourful, a 18. Holy, a 99,99, lo rechaza el pago.
- Un segundo después del login, para que Redis alcance a guardar el identificador.
- Redis puede escribir en memoria. El manifiesto lo deja en solo lectura y, al fallar la instantánea, rechazaba toda escritura. Sin eso la sesión no existe.
- El login termina la respuesta una sola vez. El original hace `send` y después `end`.
- `catalogue-db` arranca con el límite de archivos en 1024. `carts-db` y `orders-db` están en `mongo:4.4`.

## Escenario 1

Un usuario. Colourful. `POST /orders` respondió 201. El front-end siguió en pie.

## Escenario 2

| Usuarios | Recorridos en el arranque | Recorridos al cerrar la meseta | Pedidos 201 | Carrito 500 |
|---|---:|---:|---:|---:|
| 1 | 13 | 69 | 69 | 0 |
| 5 | 62 | 338 | 338 | 0 |
| 10 | 98 | 557 | 557 | 43 |

El 500 del carrito, con 10 usuarios, es `Cannot find item in cart`. No se usó para mover un parámetro. El pedido igual respondió 201 en los 557 recorridos.

## Lo que los registros permiten decir

No hay Zipkin. No hay bytes por arista. No se construye E y no se calcula la parte igual 1/n. p y r no se evalúan.

En los registros del recorrido sí aparecen llamadas, sin cuota:

- el front-end pide direcciones y tarjetas al usuario, escribe el carrito y publica el pedido;
- pedidos llama al pago 965 veces y recibe 965 respuestas;
- envío intenta publicar en la cola 965 veces y anota que la cola no está.

`queue-master` no conecta con RabbitMQ durante todo el ensayo, también en el silencio, más o menos cada 5 s. Es un fallo de conexión, no una arista entre servicios de aplicación y no es un sondeo que dispare R3.

## Escenario 3

Drenaje de 10 s y silencio de 60 s, en el reloj. Después de las 22:07:30 UTC no hay otro pago. No hay tasa de llamadas de una arista de E en el silencio, porque E no existe. q no se evalúa. No se acortó la ventana.

## Qué no se hizo

No se eligió k. No se eligió q. No se aplicó R1–R4. No se midió energía.
