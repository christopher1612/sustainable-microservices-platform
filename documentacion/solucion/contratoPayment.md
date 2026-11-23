# Contrato de `payment` bajo R2

2026-11-07. Con los bytes corregidos (petición + respuesta), el cuerpo de la petición `orders → payment` pasa de 304 B por pedido en la imagen original a 370 B en la imagen R2, en las seis celdas (`coberturaR1R4.json`): 45 600 → 55 500 B por 150 pedidos, +66 B por pedido (+21,7 %). La respuesta de `payment` no cambia (51 B por pedido). Afirmar que R2 no modifica el contrato de `payment` era falso; queda corregido en `r2.md` y en `fichasRegla.md`.

## Causa, desde el código

`orders` envía `PaymentRequest(address, card, customer, amount)` serializado con Jackson. Lo que cambia es cómo `orders` lee esos tres objetos desde `user`.

- **Original.** `OrdersController` (0.4.7) lee cliente, dirección y tarjeta con `AsyncGetService.getResource(..., TypeReferences.ResourceType<T>)`, es decir, como recursos HAL (`Resource<T>`). En HAL la identidad del recurso es el enlace `self`, no el campo `id` del cuerpo. El campo `id` de `Customer`, `Address` y `Card` queda en `null`, y `orders` toma el id del cliente del enlace (`parseId(getId().getHref())`).
- **R2.** `OrdersController` de R2 lee un solo documento JSON plano, `GET /customers/{id}/checkout`, con `AsyncGetService.getJson(..., ParameterizedTypeReference<Checkout>)`. El proxy de `user` (`r2/checkout/main.go`) copia el `id` de cada objeto. Con un lector JSON plano, `id` sí se asigna.

En el cuerpo serializado, cada `"id":null` (9 caracteres) pasa a `"id":"<24 hex>"` (31 caracteres): +22 B por objeto, y +66 B por los tres. La reconstrucción del cuerpo con los valores de las cuentas `carga-NN` da exactamente 304 y 370 B.

## Evidencia observada

El pedido que `orders` devuelve al front-end es la misma `CustomerOrder` que guarda, construida con esos mismos tres objetos:

- original: `"customer":{"id":null,…}`, `"address":{"id":null,…}`, `"card":{"id":null,…}`
- R2: `"customer":{"id":"6aef438e…",…}`, `"address":{"id":"6aef438f…",…}`, `"card":{"id":"6aef438f…",…}`

## Compromisos de R2 que esto revela

1. **El contrato de `payment` crece 66 B por pedido.** La arista `orders → payment` sube de r(e) = 0,237 a 0,324. No alcanza 2/4, y R4 no dispara sobre ella.
2. **El pedido almacenado en `orders-db` y la respuesta al front-end también llevan los tres ids.** Esa arista no está en E (el front-end no emite trazas) y no se midió.
3. **Cambio semántico.** El proxy de R2 devuelve la primera dirección y la primera tarjeta embebidas del cliente, no las URL que nombra el pedido. Con una dirección y una tarjeta por cuenta el resultado coincide; con varias, no.

R2 no se rediseña aquí: estos compromisos se declaran, no se corrigen.
