# Grafo bajo concurrencia aislada

2026-10-28. Cada recorrido usa su propia cuenta, de `carga-01` a `carga-10`. No se lee energía. No se elige un `k`. R2 no se aplica. El registro está en `aristasCenso.json`. La lectura anterior, `aristasConcurrencia.json`, no es este resultado: su traza era más corta que los pedidos y no se declara completa.

## Puerta

Cinco pedidos creados, con cuentas distintas. Después, treinta en cada punto. Todos admitidos. Ningún carrito en 500. Ningún pago en 406.

## Censo

En los tres puntos, Jaeger trae 30 llamadas de orders a carts, a payment y a shipping, y 90 a user. Eso coincide con los 30 pedidos. `n` es 4. No falta ningún destino Java. La consulta no se truncó.

| Usuarios | carts | payment | shipping | user | Fracción de user |
|---:|---:|---:|---:|---:|---:|
| 1 | 30 | 30 | 30 | 90 | 90/180 |
| 5 | 30 | 30 | 30 | 90 | 90/180 |
| 10 | 30 | 30 | 30 | 90 | 90/180 |

Cada pedido llama tres veces a user y una vez a cada uno de los otros tres. La fracción no cambia con la concurrencia, una vez que el carrito deja de ser compartido.

La parte igual es 1/4. El corte de `k = 2` es 2/4. La arista orders → user está en esa mitad. La regla pide estrictamente por encima. No lo supera. `k = 4` y `k = 8` tampoco. Los tres quedan informados. Ninguno queda elegido. No se emite R1 ni R2.

R4 no dispara: no hay bytes de arista. R3 no dispara: no hay ventana de silencio.

El registro del front-end no entra en `n`. A 5 y a 10 usuarios cuenta 30, 30 y 60, en el mismo sentido. A 1 usuario cuenta una llamada de más; es el borde del reloj de la puerta anterior, y no se suma.

## Qué queda

El sistema de referencia corre limpio a 1, 5 y 10 usuarios. El par hablador está en el censo: tres llamadas síncronas a user por pedido. Con el predicado estricto de entonces, esa mitad no disparaba. La revisión inclusiva, posterior a este censo, está en `rejuegoOperador.md`. Esta corrida no aplicó R2.
