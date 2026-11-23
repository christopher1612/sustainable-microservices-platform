# Decisiones de evaluación

Confirmadas antes de la puerta en seco. No eligen un k. No leen energía.

1. El grafo que se puede declarar completo es el de Jaeger entre servicios Java del recorrido de compra: orders, carts, payment, shipping y user. El registro del front-end queda en el informe y no entra en `n`.
2. Si R1 y R2 disparan juntas, el tratamiento inscrito es R2. No se aplica en la lectura de aristas.
3. Si ese grafo no supera `k/n`, el comercio queda en silencio. El caso positivo, si hace falta, será un espécimen etiquetado como tal. No se baja `k`.

La puerta es el recorrido. Cinco pedidos creados, y después treinta, todos con `POST /orders` en 201 y un `id` en el cuerpo. Un `POST /cart` de 400 o más anula la ventana. No hay reintento para buscar una ventana limpia. Si 5 o 10 usuarios no sostienen treinta recorridos limpios, ese punto queda bloqueado. No se consulta Kepler ni Prometheus.

La corrida de esa puerta está en `puertaSeca.md`. El grafo con cuentas aisladas está en `aristasCenso.md`.
