# Protocolo de evaluación

Inscrito el 2026-10-28. No ejecutado. Sustituye a `protocoloControl.md` para cualquier corrida futura. La corrida de esa fecha no es evidencia: la ventana de un usuario sin observación no cerró el recorrido, el arnés no guardó el fallo, y hubo una sola pasada.

Este documento no autoriza ejecutarla. No autoriza apagar la observación en una recomendación. No es una refactorización.

## Pregunta

Qué diferencia hay, por servicio y por zona, en el contador estimado de Kepler entre la misma cantidad de recorridos completos con la pila de observación y sin ella.

No se pregunta cuántos joules ahorra un diseño. No se pregunta si el monitor debe apagarse.

## Unidad

La unidad no es un reloj de 60 s. Es un conjunto de 30 recorridos cuyo `POST /orders` cerró en 201. Treinta no sale de la corrida descartada. No es 13, ni 47, ni 51, ni 213, ni 224, ni 412, ni 442. Es un punto de instrumentación, del mismo tipo que 1, 5 y 10 usuarios. No está calibrado contra un contador.

Las dos condiciones hacen esos 30 recorridos. Si una no los completa, la ventana no existe. No se recorta, no se rellena y no se divide el contador por pedido.

## Puerta

Después de cualquier cambio de despliegue, la puerta es el recorrido, no `rollout status`. Hacen falta cinco pedidos seguidos en 201, y el cuerpo tiene que ser un pedido creado. Luego un arranque de otros cinco, también todos en 201. Solo entonces se lee el contador inicial y se hacen los 30.

Si uno de los 30 no es 201, la ventana queda anulada. Se puede reintentar hasta tres veces. Al cuarto fallo el punto queda bloqueado. No se imputa.

Cada respuesta que no sea 201 guarda el estado HTTP, la latencia y un recorte del cuerpo. Sin eso, la corrida es inválida aunque el conteo parezca cerrado.

## Repeticiones

Cinco ventanas por condición y por punto de usuarios. El orden se alterna. La semilla es 20261028. No se cambia después de ver un contador.

| Repetición | Orden |
|---|---|
| 1 | con, sin |
| 2 | sin, con |
| 3 | con, sin |
| 4 | sin, con |
| 5 | con, sin |

Se informan las cinco. De cada serie se informa mediana, mínimo y máximo. No se elige la ventana que más separa. No hay valor p. Cinco ventanas en este clúster dan dispersión. No dan una prueba confirmatoria. Kepler sigue siendo estimación.

Los puntos de usuarios siguen siendo 1, 5 y 10, los de `protocoloEnsayo.md`. El de 10 no se abre hasta que una prueba en seco, sin leer Kepler, cierre 30 pedidos seguidos a esa concurrencia. Esa prueba no está hecha. Este documento no la ordena.

## Zonas

Entran `package` y `dram`, por separado. No se suman. `core` y `uncore` no entran en la comparación: en este exportador `package` ya incluye `core` y `uncore`, y `uncore` bajó sin reinicio de pod en la corrida que este protocolo deja fuera. Excluirla ahora es una regla previa, no un descarte posterior.

Una serie ausente no es cero. El pod de Jaeger solo aparece cuando existe. Su ausencia en la condición sin observación no es un cero.

No se suman servicios para fabricar un joule de la plataforma.

## Restauración

La condición con observación no queda restaurada porque un rollout respondió. Queda restaurada cuando el flag leído es el original y un recorrido, con la pila encendida, deja una traza en Jaeger.

## Salida permitida

Deltas de las ventanas admitidas, por servicio, por zona y por punto de usuarios. Las cinco repeticiones, con mediana y rango. Clase: estimación.

No es salida: una ventana anulada presentada como resultado, un k elegido, una regla, una reducción atribuible al diseño, un cociente por pedido, una suma de zonas.

## Qué no hace este documento

No se ejecuta al quedar escrito. `plataforma/entorno/control_observacion.py` implementa el protocolo anterior. No sirve para este. No se vuelve a lanzar para «completar» la corrida del 2026-10-28.
