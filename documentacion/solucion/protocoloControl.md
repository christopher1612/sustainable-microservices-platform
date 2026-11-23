# Protocolo de la corrida de control

Este documento se escribe antes de leer un joule de esta corrida. No elige un k. No es una regla. No autoriza apagar la observación en una recomendación.

## Qué se pregunta

Cuánto estimador de energía de CPU, por pod y por zona, se mueve en la misma carga con la pila de observación encendida y con ella apagada. Sirve para no atribuir después al diseño el costo del monitor. No mide una refactorización.

## Fuente

La serie es `kepler_pod_cpu_joules_total`, leída por Prometheus, etiqueta `pod_namespace`. La clase es estimación. No es un medidor de pared y no es el joule de una arista. Las zonas `core`, `dram`, `package` y `uncore` no se suman: `package` ya incluye `core` y `uncore` en este exportador. Una serie que falta no es cero. Un contador que baja es un reinicio, no un ahorro.

## Carga

La misma del ensayo previo, no otra. Recorrido oficial. 1 s después del login. Puntos de 1, 5 y 10 usuarios. 15 s de arranque y 60 s de meseta en cada punto. El silencio de R3 no entra en esta pregunta. No se acorta la meseta después de ver el contador.

## Dos condiciones

Con observación: los flags Zipkin que ya están encendidos en carts, orders, payment, queue-master y shipping, y el despliegue `jaeger` en una réplica.

Sin observación: `spring.zipkin.enabled=false` en esos servicios Java, la variable `ZIPKIN` de payment retirada, y `jaeger` en cero réplicas. user, catalogue y front-end no emiten esta traza; no se reinician por eso. Las bases no se reinician.

Al terminar se restaura la condición con observación. Apagar el monitor es el contraste, no una recomendación.

## Salida permitida

Deltas por servicio y por zona, en cada condición, con la clase estimación. Las dos condiciones van lado a lado. No hay un campo de ahorro. No hay una regla. Si el recorrido no cierra o el contador se reinicia dentro de la ventana, esa fila queda inválida y no se rellena.
