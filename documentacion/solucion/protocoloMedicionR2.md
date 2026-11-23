# Medición de R2

Inscrito antes de leer un joule de esta corrida. Usa la mecánica de `protocoloEvaluacion.md`. No es la pregunta de esa nota. Allí se compara la pila encendida con la pila apagada. Aquí las dos condiciones llevan Zipkin y Jaeger encendidos. Lo que cambia es la imagen.

## Condiciones

Original: `weaveworksdemos/orders:0.4.7` y `weaveworksdemos/user:0.4.7`, puerto 80.

R2: `tesis-orders-r2:0.4.7` y `tesis-user-r2:0.4.7`, puerto 8080. El manifiesto no deja abrir el 80 al proceso que no es el binario de fábrica. Imagen y puerto cambian juntos. Si uno no queda listo, no hay ventana.

## Orden

Semilla `20261028`. No se cambia después de ver un contador.

| Repetición | Orden |
|---|---|
| 1 | original, r2 |
| 2 | r2, original |
| 3 | original, r2 |
| 4 | r2, original |
| 5 | original, r2 |

## Ventana

Treinta pedidos creados, cuentas aisladas. Después de cada cambio de imagen: cinco pedidos en 201 y otros cinco de arranque, también en 201. El rollout no es la puerta. Si uno de los treinta falla, la ventana se anula y se puede reintentar hasta tres veces. Al cuarto fallo el punto queda bloqueado. No se imputa.

En la misma ventana se lee el censo. Original tiene que traer 90 llamadas de orders a user, y 30 a carts, payment y shipping. R2 tiene que traer 30 a los cuatro. Si el censo no corresponde a la imagen, la ventana de energía no existe.

## Energía

Kepler, `kepler_pod_cpu_joules_total`, zonas `package` y `dram`, por separado. No se suman. Una serie ausente no es cero. Un contador que baja es un reinicio, no un ahorro. No se divide por pedido. Se informan las cinco ventanas, con mediana, mínimo y máximo. No hay valor p. No es un medidor de pared. No entra en la ficha como reducción atribuible al diseño.

El contraste del costo de observar no se mezcla con esta corrida.

La corrida está en `evaluacionR2.md`.
