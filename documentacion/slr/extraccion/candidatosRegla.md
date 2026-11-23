# Candidatos de regla, con huecos

Esto no es el catálogo. La decisión posterior está en `documentacion/solucion/fichasRegla.md`: cuatro reglas provisionales y cuatro guardas. Ningún candidato de esta nota queda validado. Una regla de este trabajo necesita las cuatro piezas: un cambio de diseño con nombre, una condición observable, un efecto con trade-off y un límite declarado de estimación. Ninguna ficha las trae juntas.

Una cifra de un paper no se repite aquí como resultado. El lote 3 no se abre. Placement, autoscaling, KEDA, scale-to-zero, DVFS y carbon shifting siguen fuera.

## Candidatos

### C1. Consolidar servicios habladores

Dimensión: comunicación y acoplamiento.

Lo nombra `QTP7YREF`: consolidar microservicios *chatty*. No lo mide. La condición es el nombre del antipatrón, sin umbral. El trade-off que el paper sí escribe es otro: el refactor arquitectónico es arriesgado y costoso, y el auditor no cuantifica ahorro ni esfuerzo. Kepler y RAPL están planeados, no usados.

Hueco: no hay condición observable ni efecto medido. No se copia.

`PADJYJWH` ensaya algo cercano, no igual: agrupar en el *front-end* peticiones independientes del cliente (P2: hasta tres según el artículo, dos en el paquete de replicación). Hay trade-off de mantenibilidad y el efecto depende de la carga. No hay smell de código. Scaphandre sobre RAPL aproxima el sistema, no el servicio. P2 no se fusiona con C1.

### C2. Sustituir polling por webhooks

Dimensión: comunicación.

Lo nombra `QTP7YREF` como ejemplo de *Green Refactoring*. No hay experimento, ni umbral de frecuencia, ni joule propio.

Hueco: las tres piezas que faltan son la condición, el efecto y el límite de medición. Queda como nombre, no como regla.

### C3. Pasar la comunicación interna de REST a gRPC

Dimensión: comunicación y contrato.

`QTP7YREF` lo nombra y no lo mide.

`A6UDCVFI` afirma que gRPC reduce el consumo frente a MQTT. El experimento mide throughput, error, usuarios concurrentes y porcentaje de CPU y RAM. No hay julios ni vatios propios. El paper reconoce que gRPC no cachea mensajes y por eso añade Kafka. Esas dos fichas no se fusionan: una es visión, la otra es una plataforma que no mide energía.

Hueco: no hay efecto energético propio ni condición de activación. El reclamo de `A6UDCVFI` no se cita como ahorro.

### C4. No partir servicios solo por granularidad

Dimensión: granularidad.

`LPH2JHA6` no propone una regla. El tratamiento es partir o unir servicios en tres niveles. El abstract dice que, en el sistema grande, la granularidad fina gasta más que la gruesa. El cuerpo lo confirma (Tabla V: 3988,30 frente a 3527,14 J) y, en los dos sistemas, fino y medio gastan significativamente más que grueso, sin diferencia significativa entre fino y medio (Tabla VI). Que medio supere a fino en las medias de Train Ticket no es significativo; el paper advierte que una mala descomposición con servicios sobrecargados puede gastar más que una fina (p. 9). PowerStat sobre RAPL estima la máquina, no el servicio. No hay umbral de líneas ni de llamadas. El trade-off con réplicas quedó fuera del estudio.

Hueco: falta la condición. El efecto no está reconciliado. Sirve como límite: partir no es automáticamente más verde. No se adopta un corte de granularidad.

### C5. No migrar un monolito porque sí

Dimensión: granularidad y acoplamiento. Es un candidato negativo.

`VYPWIQ5W` migra un monolito y mide el servidor con un medidor físico. Sin réplicas, la arquitectura de microservicios gasta más. La lección del paper es que la migración compensa solo si las peticiones saturan el monolito. No hay umbral de código. La unidad `w/h` no está definida.

`EK2P5EXC` cierra en una página que los microservicios son más eficientes y, en la siguiente, que no siempre lo son. CodeCarbon calcula. No se alisa.

`KDH5VCPR` compara la misma aplicación embebida como monolito y como microservicios MQTT. En ese montaje el monolito tiene una potencia media algo menor (los microservicios, +3,0 % en promedio, menos en C++); el paper no reporta energía en julios. El tester USB incluye el idle de la placa. No se generaliza.

`JHZL6V2N` afirma en el abstract y en la introducción cosas opuestas sobre monolito y microservicios, y no evalúa esa migración.

Hueco: no hay una condición portable. El candidato es la prohibición de tratar la migración como regla verde.

### C6. Empaquetar varios servicios en un contenedor

Dimensión: acoplamiento de despliegue, no de contrato.

`PADJYJWH` lo ensaya (T2) por afinidad de lenguaje. El paper dice que viola el despliegue independiente y empeora la mantenibilidad. El efecto depende de la carga. No hay smell. La energía es del sistema, con Scaphandre sobre RAPL, muestreada cada segundo.

Hueco: falta una condición de código. El trade-off de mantenibilidad impide copiarlo. T1 (repartir pods) y T3 (cambiar el proxy) son operacionales y no entran.

### C7. Evitar una malla síncrona densa en carga de CPU

Dimensión: acoplamiento de la topología de llamadas.

`PXXW2JPD` no nombra una refactorización. Compara familias de topología. La implicación escrita es evitar Mesh en un escenario síncrono y limitado por CPU. No hay umbral. EnergiBridge/RAPL mide el paquete, no la red ni el disco. El abstract y la tabla no cuentan la misma historia del Mesh.

Hueco: no es un cambio aplicable a un código existente. Queda como factor de diseño, no como regla.

## Lo que no entra, aunque una ficha lo haya acercado a «regla»

La ficha de `QTP7YREF` dice que los ejemplos sirven a una regla. Esa frase se corrige aquí: sirven a nombres. Sin medición no hay regla.

Tampoco entran, aunque cambien algo en ejecución: BFF y caché de `PADJYJWH` como reglas sueltas (mismo hueco que C6: carga, no smell); el cambio de algoritmo del recomendador en `AJBUF7FZ`; Fanout frente a Direct en `DUEP8RSF`; Redis frente a Kafka en `DC4ZMY4T`. Son tratamientos o configuración. No son el catálogo.

## Qué faltaría para cerrar

Un candidato solo pasa al catálogo si, en un estudio admitido o en una medición propia posterior, aparecen juntas las cuatro piezas. Hoy no ocurre. Los PDF que faltan, sobre todo `7FIVZKAA`, pueden llenar un hueco o no. No se excluyen y no se espera a ellos para dejar escrito este límite.

**Corrección del 2026-11-14.** `PADJYJWH` (C2): P2 agrupa peticiones del cliente en el *front-end*; el artículo dice tres (PDF p. 3) y el paquete de replicación agrupa dos (`p2-*/loadgenerator/locustfile.py`). `LPH2JHA6` (C4): se quitó que el cuerpo no contara una historia monótona; el resumen (461 J, 13 %, PDF p. 1) coincide con la Tabla V y la Tabla VI (PDF p. 6) solo deja sin significación la diferencia entre fino y medio (p = 0,152 y 0,057). `KDH5VCPR` (C5): «gasta menos» se apoyaba en la potencia media en vatios, no en energía; Tabla II y texto, PDF pp. 4–5.
