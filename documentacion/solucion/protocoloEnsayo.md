# Protocolo del ensayo previo

Este documento inscribe los parámetros y la carga antes de medir energía. No es un resultado. Ningún valor de aquí está calibrado. El ensayo previo no elige el parámetro que «funciona». Si una regla no dispara, ese silencio se conserva.

No se copian usuarios, duraciones ni umbrales de los papers que usaron Sock Shop. Esos montajes evalúan otra cosa.

## Parámetros

Sea E el conjunto de aristas dirigidas entre servicios de aplicación que tuvieron al menos una llamada en la ventana medida. Quedan fuera las aristas hacia una base de datos y hacia el broker de mensajes. Esas no son un par de servicios que R1 pueda unir. n es el número de aristas en E. Si n es menor que 2, R1, R2 y R4 no disparan.

La parte igual de una arista es 1/n. No se usa un porcentaje fijo. Un 10 % o un 50 % ignorarían cuántas aristas tiene el sistema, y no se conocen antes de la traza.

### p y r

El multiplicador inscrito es k ∈ {2, 4, 8}.

- R1 y R2 disparan en una arista de llamada síncrona si su fracción de llamadas es al menos k/n.
- R4 dispara si su fracción de bytes es al menos k/n.

Revisión del 2026-10-28, después del censo de `aristasCenso.md`. El texto anterior decía «mayor que». La definición adoptada es inclusiva: concentrar al menos k veces la parte igual. No se eligió porque esa traza hubiera quedado en el borde; el borde es la amenaza de la revisión, y queda escrita. Los tres k se siguen informando. Ninguno se elige porque haya disparado.

Se informan los tres valores. No se elige uno porque haya disparado, ni porque la energía haya bajado. Los tres son el ensayo. k = 1 no entra: marcaría cualquier arista en la media o por encima, y en un comercio sesgado el camino de compra dispararía siempre. No se añaden valores intermedios después de ver la traza. Eso sería una búsqueda.

p es esa fracción de llamadas. r es esa fracción de bytes. Comparten k para no inventar dos escalas.

R1 y R2 solo miran aristas de petición y respuesta. Una publicación a la cola no es una de esas aristas.

### q

q ∈ {0,25, 0,5, 1}.

R3 mira la ventana de silencio, no la meseta. La tasa en silencio se divide por la tasa de la misma arista en la meseta. Dispara si ese cociente es mayor que q y si en el silencio hubo al menos dos llamadas, después del drenaje. q = 1 exige que la arista llame al menos tan seguido sin usuarios como con ellos. q = 0,5 y q = 0,25 son la misma lectura, más laxa. No salen de un paper. Se informan los tres. No se baja q para fabricar un sondeo.

Nota del 2026-11-07. Las corridas de cobertura y la verificación de R3 se rigen por `protocoloCoberturaR1R4.md`, inscrito el 2026-11-04 antes de esas corridas, que fija el cociente como al menos q, igual que el código del motor. El texto anterior se conserva como registro.

## Perfil de tráfico

La entrada es solo el front-end. No se carga un servicio interno por su cuenta. El recorrido es el del archivo oficial `microservices-demo/load-test`, `locustfile.py` de ese repositorio, leído para este protocolo:

1. `GET /catalogue` y se toma el primer identificador cuyo precio es menor que 50. El primero de la respuesta, Holy, cuesta 99,99. El pago de esta aplicación rechaza un importe que pasa de 100. Ese rechazo no es una traza. No se inventa otro recorrido.
2. `GET /`
3. `GET /login` con el usuario y la contraseña de ese archivo. Redis, con el sistema de archivos de solo lectura del manifiesto, no puede escribir la instantánea y rechaza toda escritura. Sin eso la sesión no queda y Node 4 muere en el pedido. Se permite la escritura en memoria (`stop-writes-on-bgsave-error no`). El manejador de login, además, hace `send` y después `end`. El contenedor monta `api/user/index.js` con una sola terminación de la respuesta. No cambia el recorrido ni las reglas.
4. `GET /category.html`
5. `GET /detail.html` con ese identificador.
6. `DELETE /cart`
7. `POST /cart` con cantidad 1.
8. `GET /basket.html`
9. `POST /orders`

No se añaden productos fijos ni un recorrido de otra demo. Si el nombre de las clases del generador cambió, se conserva esta secuencia HTTP. La lista de aristas no se escribe aquí. La produce la traza del escenario 1. Inventarla sería fingir el grafo.

## Escenarios del ensayo previo

El clúster es local, como dice la denuncia. Una réplica por servicio. Sin autoscaling. Así G4 no se confunde con una política del clúster. Este ensayo no recolecta joules ni intensidad de carbono. Si una herramienta los calcula sola, no se leen y no se guardan para decidir.

| Escenario | Qué comprueba | Carga inscrita | Qué no hace |
|---|---|---|---|
| 1. Camino | El recorrido termina y la traza ve aristas de servicio. | 1 usuario. 1 s entre pasos, solo para leer la traza. Un recorrido. | No elige k. |
| 2. Meseta | Si aparecen aristas nuevas al cerrar el bucle. | Espera 0 entre el resto de los pasos, como el archivo oficial. 1 s solo después del login, para que Redis guarde el identificador de cliente. Sin esa pausa Node 4 llama al usuario con un identificador vacío y el proceso muere. 1, 5 y 10 usuarios. 15 s de arranque y 60 s de meseta en cada punto. | No busca la concurrencia que satura. No sube de 10 porque el error haya sido bajo. No alarga la pausa para fabricar un pedido. |
| 3. Silencio | Si alguna arista sigue llamando sin usuarios. | 10 s de drenaje tras la última petición. Luego 60 s sin usuarios. | No acorta el silencio para crear un polling. |

1, 5 y 10, y los 15 s, 60 s y 10 s, son puntos de instrumentación. No son una calibración. El archivo oficial no trae silencio ni espera entre pasos. Esas dos piezas se añaden aquí porque R3 no se puede observar en un bucle cerrado sin hueco.

Si el drenaje de 10 s todavía arrastra llamadas de un pedido en vuelo, se alarga el drenaje y se anota el cambio antes de cualquier joule. Eso es fontanería. Cambiar k o q por el mismo motivo no lo es.

## Qué queda inscrito para la medición posterior

La medición de energía, cuando se haga, usa este mismo recorrido, este mismo k, este mismo q y estos mismos tres puntos de usuarios. No elige el punto «más caliente» del ensayo previo. La fuente de energía se declara en ese protocolo, no en este. El costo de observar se mide en una corrida de control aparte. No es una regla.

## Salida permitida del ensayo previo

- Si el recorrido oficial termina.
- Aristas de E, conteos de llamadas y bytes, sin convertirlos a joules.
- Llamadas en el drenaje y en el silencio.
- Si la traza no distingue petición-respuesta de cola. Si no lo distingue, R1 y R2 no disparan sobre esa arista.

No es salida de este ensayo: un k ganador, un q ganador, una energía, una intensidad de carbono, un cambio de diseño aplicado.
