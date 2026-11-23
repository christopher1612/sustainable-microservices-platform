# Fuente de aristas

La fuente declarada es el colector Zipkin que Sock Shop ya nombra, no una malla. El manifiesto oficial no trae un servidor Zipkin aparte. Trae Jaeger con un puerto Zipkin, `zipkin.jaeger`, en el 9411. Los servicios Java leen `spring.zipkin.enabled` y `zipkin_host`. En el manifiesto completo esos flags están apagados. Aquí se encienden. El valor por defecto del código es el host `zipkin` en el namespace del servicio, así que `sock-shop` tiene un alias con ese nombre hacia `zipkin.jaeger`.

No se instala Istio. No se lee Kepler para decidir una arista.

Una span de servidor no nombra a quien llama. Los bytes solo cuentan si la span los trae. La base de datos y el broker no son aristas de aplicación. El front-end de Node no emite esta traza. No se excluye del problema: un sondeo o una llamada de más saldrían de ahí. Tampoco se inventa dentro de Jaeger. La segunda fuente es el registro de salida que el proceso ya imprime (`POST to carts:`, `GET Request to:`, `Posting Order:`). No es una malla y no añade un agente en Node 4. No trae bytes. Un `GET /catalogue` del access log es una petición recibida, no una llamada al servicio de catálogo. Si el proceso no imprime esa salida, la arista no existe para el lector.

El costo de esta pila se medirá en una corrida de control. No se ignora y no es una regla.

La primera traza leída está en `aristasVistas.md`. Cuatro aristas salen de pedidos. Ninguna trae bytes. El front-end no emite spans.

Una corrida se lee con `informe_de_fuentes`: aristas, CPU y red del pod, julios por zona, y la recomendación. Las filas de Jaeger y las del registro no se suman. La energía no entra como disparo. El primer informe así está en `informeCorrida.md`.

Prometheus ya tiene lector de pod en `plataforma/metricas/pod.py`. Da CPU en milinúcleos y bytes por segundo del pod. No es la parte de una arista y no dispara R4. Kepler ya tiene lector en `plataforma/metricas/kepler.py`. Da el contador de julios del pod por zona. No se suman las zonas y no es el joule de la llamada. El motor puede esperar: cada fuente ya dice lo que mide, y ninguna junta las cuatro piezas de una regla.
