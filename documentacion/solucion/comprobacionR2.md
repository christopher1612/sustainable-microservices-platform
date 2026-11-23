# Comprobación estructural de R2

2026-10-31. Sin lectura de energía. Treinta pedidos de un usuario, cuenta `carga-01`. El registro está en `comprobacionR2.json`.

Antes, en `aristasCenso.md`, orders llamaba a user 90 veces en treinta pedidos. Después del agrupamiento, la misma ventana da:

| Destino | Llamadas |
|---|---:|
| carts | 30 |
| payment | 30 |
| shipping | 30 |
| user | 30 |

El censo coincide con los treinta pedidos. La consulta no se truncó. orders → user bajó de tres llamadas por pedido a una. Los servicios siguen separados. carts, payment y shipping no cambiaron.

Las imágenes `weaveworksdemos/orders:0.4.7` y `weaveworksdemos/user:0.4.7` no se borraron. Esta corrida no elige un `k` y no mide julios.
