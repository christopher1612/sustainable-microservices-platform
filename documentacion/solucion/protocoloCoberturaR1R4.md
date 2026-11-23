# Protocolo de cobertura diagnóstica de R1–R4

2026-11-04. Inscrito antes de tocar el clúster y antes de capturar una ventana de silencio o una etiqueta de bytes. No elige \(k\) ni \(q\). No convierte bytes en julios. No instala una malla de servicios. No abre una campaña energética.

La pila Zipkin/Jaeger permanece encendida en la imagen original y en la imagen R2. Kepler, si se lee, es contexto y no dispara.

## Fuente de bytes

Los bytes de arista salen de las mismas spans cliente de Zipkin/Jaeger que ya definen \(E\). Una span cliente anota `http.request.size` y `http.response.size`. El lector suma esos valores cuando la etiqueta existe. Una etiqueta ausente no es cero: esa arista queda sin bytes y R4 no dispara sobre un grafo incompleto de tamaños.

No se leen bytes de red del pod. No se suman Jaeger y el registro del front-end. No se instala Istio ni Linkerd.

La etiqueta se añade con un interceptor HTTP en el cliente de los servicios Java (`orders` y, si aplica, el resto de invocadores del grafo de compra). El interceptor no altera la ruta, el cuerpo ni el código de estado de la petición. Cambia solo la observación.

## Verificación de que la instrumentación no es funcional

Antes de cualquier diagnóstico de \(r(e)\) o de silencio, la imagen instrumentada debe reproducir el censo de llamadas de la imagen sin etiqueta y cerrar pedidos en HTTP 201.

Ventana de comprobación: 150 pedidos HTTP 201, cuentas `carga-01` … `carga-10`, un usuario en vuelo por cuenta. Censo Jaeger del grafo Java de `orders`:

| Condición | user | carts | payment | shipping |
|---|---|---|---|---|
| original | 450 | 150 | 150 | 150 |
| R2 | 150 | 150 | 150 | 150 |

Si el censo no coincide, o si algún pedido no cierra en HTTP 201, no hay ventana de bytes ni de silencio para esa imagen.

## Predicado de R3

Inscrito antes de capturar silencio. \(q \in \{0{,}25;\ 0{,}5;\ 1\}\).

\[
\frac{\lambda_{\mathrm{silencio}}(e)}{\lambda_{\mathrm{meseta}}(e)} \ge q
\]

con al menos dos llamadas de la arista en el silencio, después del drenaje. \(\lambda\) es llamadas por segundo sobre la duración inscrita de cada tramo. Si la meseta de la arista no tiene llamadas, el cociente no se calcula y R3 no dispara sobre esa arista.

Se informan los tres \(q\). No se elige uno porque haya disparado. \(q = 1\) exige que la arista llame al menos tan seguido sin usuarios como con ellos.

`queue-master` y el broker no pertenecen a \(E\). Sus reintentos no disparan R3.

La abstención `r3_sin_ventana_de_silencio` solo aplica cuando la ventana de silencio no existe. Un silencio capturado sin disparo es un hallazgo, no una abstención por instrumento.

## Escenario de silencio

El de `protocoloEnsayo.md`, escenario 3, sin recalibrar:

1. Arranque: 15 s.
2. Meseta de carga: 60 s, recorrido oficial de compra, 1, 5 o 10 usuarios.
3. Drenaje: 10 s tras la última petición.
4. Silencio: 60 s sin usuarios.

Las tasas \(\lambda_{\mathrm{meseta}}\) se leen en el tramo 2. Las tasas \(\lambda_{\mathrm{silencio}}\) se leen en el tramo 4. Las llamadas del drenaje no entran en ninguno de los dos cocientes. Si el drenaje de 10 s todavía arrastra un pedido en vuelo, se alarga el drenaje y se anota el cambio antes de leer \(\lambda\). No se baja \(q\).

## Diagnóstico del sistema de referencia

Dos imágenes, tres niveles de usuarios (1, 5 y 10). En cada celda se capturan llamadas \(C(e)\), bytes \(B(e)\) y la ventana de silencio.

| Imagen | Qué se espera informar | Qué no se exige |
|---|---|---|
| Original (`weaveworksdemos/orders:0.4.7`, `weaveworksdemos/user:0.4.7`) | \(p(e)\), \(r(e)\) y \(\lambda_{\mathrm{silencio}}/\lambda_{\mathrm{meseta}}\) de cada arista de \(E\); R1–R4 con \(k \in \{2,4,8\}\) y \(q \in \{0{,}25;0{,}5;1\}\), sin elegir parámetro. | Un disparo de R3 o de R4. |
| R2 (`tesis-orders-r2:0.4.7`, `tesis-user-r2:0.4.7`) | El mismo diagnóstico. Con `orders → user` en 150 de 600 llamadas, \(p(e) = 0{,}25 < 2/4\). Se reporta lo que el motor emita. | Que el motor «acierte» un relato previo. |

Si R3 no dispara en el flujo de compra porque el cociente queda por debajo de \(q\) o porque hay menos de dos llamadas en silencio, ese silencio verificado es el resultado del caso. No se fabrica un sondeo en el recorrido de compra.

No hay campaña energética. Kepler no es requisito de admisión.

## Sensibilidad de R4

Etiquetada como verificación de mecanismo, no como el caso de estudio.

1. Si alguna arista del flujo de compra dispara R4 de forma nativa (\(r(e) \ge k/n\) en algún \(k\) inscrito), se aplica sobre esa arista una proyección de campos: la respuesta conserva solo lo que el invocador consume. Imagen separada, análoga a R2. Se compara \(B(e)\) antes y después. El censo de llamadas permanece invariante y los pedidos cierran en HTTP 201.
2. Si ninguna arista dispara de forma nativa, se construye un escenario controlado reproducible: un contrato sobredimensionado y su proyección podada, con la misma fuente Zipkin. Se compara \(B(e)\) antes y después. No se baja \(k\).

## Sensibilidad de R3

Etiquetada como verificación de mecanismo, no como el caso de estudio.

Un componente mínimo instrumentado con Zipkin sondea periódicamente un endpoint de aplicación, también durante el silencio de 60 s. El motor debe emitir R3 informando los tres \(q\) sin elegir uno. Tras sustituir el sondeo por notificación, las llamadas de aplicación en silencio caen a 0 y el motor deja de emitir R3. `queue-master` permanece fuera de \(E\).

## Qué no es esta corrida

No elige \(k\) ni \(q\). No aplica R1 (no se fusionan servicios de la demo). No convierte bytes en julios. No atribuye energía. No instala malla. No reescribe el recorrido de compra.
