# Cobertura diagnóstica de R1–R4

2026-11-07. Recaptura según `protocoloCoberturaR1R4.md`, sin campaña energética. La captura del 2026-11-05 queda reemplazada (ver «Desviaciones»).

- **Ventana:** 150 pedidos por celda, cuentas `carga-01` … `carga-10`, uno, cinco y diez usuarios.
- **Lectura:** una sola consulta a Jaeger por celda, partida por la hora de inicio de cada span en meseta (de la primera petición a la última respuesta), drenaje de 10 s y silencio de 60 s.
- **Datos crudos:** cada span cliente se guarda con todas sus etiquetas en `coberturaSpans.jsonl`. `python plataforma/entorno/recalcular_cobertura.py` reconstruye llamadas, B(e), p(e), r(e), las tasas de silencio y la salida del motor sin el clúster, y comprueba que coinciden con `coberturaR1R4.json`. Coincide en las nueve celdas.
- **Imágenes:** se reconstruyen desde el repositorio (`recetaImagenes.md`).

## Cobertura de etiquetas

En las nueve celdas, el 100 % de las spans cliente de cada arista trae `http.request.size` y `http.response.size`. Eso incluye las 450 GET HAL hacia `user` de la imagen original (450/450 en cada nivel). Ninguna celda se truncó, el censo coincidió en todas, y los 150 pedidos cerraron en HTTP 201. El drenaje quedó vacío en todas las celdas.

## Diagnóstico por arista

Por lote de 150 pedidos. Los valores son idénticos en uno, cinco y diez usuarios. B(e) = petición + respuesta.

| Imagen | Arista | Llamadas | Petición (B) | Respuesta (B) | B(e) | p(e) | r(e) | Silencio |
|---|---|---|---|---|---|---|---|---|
| Original | orders→user | 450 | 0 | 131 100 | 131 100 | 0,500 | 0,583 | 0 |
| Original | orders→payment | 150 | 45 600 | 7 650 | 53 250 | 0,167 | 0,237 | 0 |
| Original | orders→shipping | 150 | 11 850 | 11 850 | 23 700 | 0,167 | 0,105 | 0 |
| Original | orders→carts | 150 | 0 | 16 950 | 16 950 | 0,167 | 0,075 | 0 |
| R2 | orders→user | 150 | 0 | 91 050 | 91 050 | 0,250 | 0,467 | 0 |
| R2 | orders→payment | 150 | 55 500 | 7 650 | 63 150 | 0,250 | 0,324 | 0 |
| R2 | orders→shipping | 150 | 11 850 | 11 850 | 23 700 | 0,250 | 0,122 | 0 |
| R2 | orders→carts | 150 | 0 | 16 950 | 16 950 | 0,250 | 0,087 | 0 |
| R4 | orders→user | 450 | 0 | 63 750 | 63 750 | 0,500 | 0,404 | 0 |
| R4 | orders→payment | 150 | 45 600 | 7 650 | 53 250 | 0,167 | 0,338 | 0 |
| R4 | orders→shipping | 150 | 11 850 | 11 850 | 23 700 | 0,167 | 0,150 | 0 |
| R4 | orders→carts | 150 | 0 | 16 950 | 16 950 | 0,167 | 0,108 | 0 |

## Qué emite el motor

| Imagen | R1/R2 | R3 | R4 |
|---|---|---|---|
| Original | k = 2 sobre orders→user (p = 2/4) | no dispara: 0 llamadas en silencio | k = 2 sobre orders→user (r = 0,583 ≥ 2/4) |
| R2 | no dispara (p = 0,25 < 2/4) | no dispara | no dispara (r máx. = 0,467) |
| R4 | k = 2 sobre orders→user | no dispara | no dispara (r = 0,404 < 2/4) |

k = 4 y k = 8 no se superan en ninguna celda. R3 no dispara en el flujo de compra porque ninguna arista de E llama durante el silencio. Ese silencio verificado es el resultado del caso.

## R4 sobre orders→user

R4 dispara de forma nativa con los bytes corregidos, así que se aplicó la proyección de campos sobre esa arista como imagen separada (`orders-r4-obs` + `user-r4`, `recetaImagenes.md`). `orders` declara en `?campos=` lo que consume de cada recurso. `user` responde solo con esos campos y el enlace `self`:

- **cliente:** `firstName`, `lastName`, `username` (el id sale del enlace `self`);
- **dirección:** `number`, `street`, `city`, `postcode`, `country`;
- **tarjeta:** `longNum`, `expires`, `ccv`.

El resto de los llamadores, incluido el front-end que sigue `_links.addresses` y `_links.cards`, recibe la respuesta completa.

| | Original | R4 |
|---|---|---|
| Llamadas orders→user | 450 | 450 |
| Llamadas a carts/payment/shipping | 150/150/150 | 150/150/150 |
| Pedidos HTTP 201 | 150 | 150 |
| B(orders→user) | 131 100 B | 63 750 B (−51,4 %) |
| r(orders→user) | 0,583 | 0,404 |
| Cuerpo hacia payment | 45 600 B | 45 600 B |
| R4 | k = 2 | no dispara |

El cuerpo hacia `payment` no cambia: los campos podados (`id` del cuerpo y enlaces distintos de `self`) no entraban en lo que `orders` reenvía. R1 y R2 siguen disparando en R4 porque la proyección no cambia el número de llamadas.

## R2 y el contrato de payment

Con R2, el cuerpo hacia `payment` sube de 304 a 370 B por pedido (+21,7 %). La causa y los compromisos están en `contratoPayment.md`.

## R3

R3 no dispara en el flujo de compra. Su mecanismo se verifica con un componente real instrumentado, en `verificacionR3.md`.

## Desviaciones respecto de la captura del 2026-11-05

1. **Bytes.** El lector tomaba la primera etiqueta presente, y `http.request.size` va primero. B(e) solo contaba la petición: user y carts daban 0 B y R4 disparaba sobre payment (r = 0,794). Ahora B(e) = petición + respuesta, y una span sin alguna de las dos etiquetas deja a la arista sin bytes. Con la corrección, R4 dispara sobre orders→user, no sobre payment.
2. **Tramos.** La captura anterior contaba como meseta todo lo ocurrido desde el inicio de la carga hasta después del silencio, con una duración fija de 60 s. Ahora la meseta va de la primera petición a la última respuesta, con su duración medida, y las llamadas del drenaje no entran en ningún cociente. La meseta de 150 pedidos dura entre unos 20 y 170 s según el nivel, no los 60 s inscritos; en el flujo de compra no cambia el resultado porque el silencio tiene 0 llamadas.
3. **Spans crudas.** La captura anterior no conservaba spans. Ahora se conservan todas las spans cliente.
4. **Sensibilidad sintética.** `sensibilidadR3.json` y el vector de 5000 B de `sensibilidadR4.json` se retiraron como evidencia. Sus entradas quedan como pruebas unitarias del predicado en `plataforma/motor/test_evaluar.py`.
