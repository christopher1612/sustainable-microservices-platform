# Catálogo provisional y guardas del motor

Esto no cierra el catálogo. Una refactorización, en el sentido de Fowler y Opdyke, es un cambio activo de una estructura A a una estructura B que conserva el comportamiento observable. Las abstenciones no son eso. Salen del catálogo y quedan como guardas del motor.

Una regla activa de este trabajo necesita las cuatro piezas: el cambio A→B, una condición que salga solo de `marcoTaxonomico.md`, un efecto con trade-off y un límite de estimación. R2 cierra el caso del sistema de referencia: el efecto de llamadas está observado, y el de CPU y energía está atribuido en dos realizaciones. Con un proxy ante el proveedor, el signo es de costo neto (campaña 2). En la realización nativa, el ahorro neto queda verificado y atribuido (campaña 3). R4 tiene su efecto de bytes observado y R3 su mecanismo verificado sobre un sondeo real; ninguna de las dos afirma energía. R1 sigue provisional y no se aplicó. El umbral no es un joule. Es un parámetro del artefacto, relativo a la corrida, sin valor que se presente como válido. El experimento lo fija antes de mirar la energía. No se afina después de ver el resultado.

El rango de cinco a siete reglas que figura en el contenido propuesto es un techo, no una cuota. No se llena con guardas ni con tácticas operacionales. Una quinta regla solo entra si un informe recuperado, o una medición propia, le da las cuatro piezas.

Una cifra de un paper no es un resultado de la tesis. No hay capa de sub-atributos. El lote 3 no se abre.

## Catálogo activo

### R1. Consolidar un par hablador

**Estado:** provisional. No validada.

**Cambio.** Dos servicios que se llaman de forma síncrona y repetida para el mismo trabajo pasan a ser uno. No es agrupar peticiones. No es meterlos en el mismo contenedor.

**Dimensión.** Comunicación y acoplamiento.

**Atributo que puede informar después.** Eficiencia energética. La regla, al dispararse, no lo afirma.

**Disparo.** Número de llamadas de una arista, como fracción de las llamadas del ensayo, al menos un parámetro `p` fijado antes del ensayo. La revisión de 2026-10-28 sustituye «por encima» por «al menos». La latencia de esa arista se registra como trade-off, no como prueba de ahorro.

**Qué no lo dispara.** CPU sola. Bytes solos. Energía sola. Intensidad de carbono. Un joule de corte.

**Efecto y trade-off.** No hay efecto energético propio. `QTP7YREF` nombra el cambio y dice que el refactor es arriesgado y costoso; no lo cuantifica. Consolidar pierde el despliegue independiente. Ese costo se declara en la recomendación. No se copia de un porcentaje.

**Límite.** Si el experimento estima energía, vale la fila del marco: CPU y DRAM no son el servicio; los bytes no se convierten con una intensidad de literatura.

**Parámetro.** El conjunto inscrito está en `protocoloEnsayo.md`: k ∈ {2, 4, 8} veces la parte igual 1/n. Ningún k está defendido como verdadero. No se elige después de ver los joules ni la traza.

**Hueco.** Falta el efecto. Falta el valor de `p`. No se presenta como regla validada.

### R2. Agrupar peticiones sin unir los servicios

**Estado:** caso Sock Shop cerrado. Efecto de llamadas observado. Ahorro neto de CPU y de energía verificado y atribuido en la realización nativa (campaña 3, `campana3.md`). La condición de realización está documentada: con un adaptador proxy ante el proveedor original (campaña 2, `campana2.md`), la carga se desplaza al proveedor y el balance es de costo neto. El alcance es un sistema (Sock Shop) y un anfitrión.

**Cambio.** Varias llamadas síncronas del mismo trabajo se envían juntas. Los servicios siguen separados. No se fusiona con R1. En el sistema de referencia, las tres lecturas de orders hacia user, cliente, dirección y tarjeta, pasan a una sola consulta. Los endpoints individuales siguen.

**Dimensión.** Comunicación.

**Atributo que puede informar después.** Eficiencia energética. Mejora en la realización nativa (campaña 3) y empeora en la realización con proxy (campaña 2).

**Disparo.** El mismo que R1: fracción de llamadas de la arista al menos `p`. Si R1 y R2 pueden disparar a la vez, el motor emite las dos como alternativas, no como una sola recomendación. R2 conserva el límite de servicio. R1 no. En el censo, orders → user quedó en la mitad, igual a `k/n` para `k = 2`. `k = 4` y `k = 8` no entraron. Ningún `k` quedó elegido. El tratamiento inscrito era R2.

**Qué no lo dispara.** Lo mismo que R1. Tampoco dispara un hecho que la tabla no ve, como «las lecturas se repiten».

**Efecto y trade-off.** En las sesenta ventanas admitidas de `evaluacionR2.md`, orders llama a user 450 veces con la imagen original y 150 con el agrupamiento, por lote de 150 pedidos. carts, payment y shipping quedan en 150. El pedido sigue cerrando. Ese es el efecto observado. El trade-off es un contrato nuevo en user, la pérdida de tres lecturas independientes y un cuerpo hacia payment 66 B más grande por pedido: los ids de cliente, dirección y tarjeta, que el lector HAL dejaba en null, ahora viajan (`contratoPayment.md`). La realización con proxy toma además la primera dirección y la primera tarjeta del cliente, no las que el pedido nombra; la realización nativa guarda las que el pedido nombra (campaña 3). En la campaña 1 (Kepler, trazado encendido) la mediana de orders baja, pero ningún $p$ bilateral baja de 0,05, los rangos se solapan y el tratamiento queda confundido con el orden. `PADJYJWH` no se copia.

**Efecto atribuido (campaña 2, `campana2.md`).** Dos copias aisladas en paralelo, bloques pareados ABBA/BAAB, trazado apagado, 10 usuarios, 8 bloques. Por pedido, R2 − original:
- CPU de orders −19,6 % [−20,7; −18,9] y throttling del namespace −19,8 %;
- CPU de user +57,7 % [+57,5; +58,0]: la lectura agregada la sirve un proxy dentro del pod de user, que la resuelve con tres lecturas HTTP locales al proceso original y además reenvía las dos peticiones del front-end;
- CPU del par orders + user +16,1 % [+15,4; +16,5], p de Holm 0,016 (métrica principal);
- energía: ΔE modelado +5,3 mJ en el par y +8,2 mJ en el namespace; RAPL directo +10,0 mJ (+2,4 %);
- latencia de POST /orders: p50 +7,0 %, p95 −2,5 % (a 20 usuarios, −22,5 % sin prueba).

**Efecto atribuido (campaña 3, `campana3.md`).** R2 nativo: el binario de `user` compone la lectura agregada directamente desde `user-db`. Mismo diseño pareado, con intercambio de copias a mitad de los bloques, trazado apagado, 10 y 20 usuarios, 7 bloques completos por nivel. Por pedido, R2 nativo − referencia:
- CPU del par orders + user −19,1 % [−19,8; −18,5] a 10 usuarios y −18,8 % [−19,6; −17,9] a 20, Wilcoxon exacto p = 0,016 y p de Holm 0,031 en los dos niveles (métrica principal);
- a 10 usuarios: CPU de orders −23,2 %, de user −14,3 % y de user-db −13,8 %; namespace −5,1 % [−5,2; −4,9]; throttling del namespace −34,6 %;
- energía: ΔE modelado −6,3 mJ [−7,2; −4,9] en el par y −8,2 mJ [−9,3; −6,4] en el namespace (10 usuarios); RAPL package −2,1 % (directo −9,0 mJ);
- latencia de POST /orders: p50 −3,5 %, p95 −6,7 % (10 usuarios) y −10,3 % (20 usuarios); throughput +0,9 %;
- efecto de copia: 2,6 % y 3,6 % del efecto; con los 10 bloques (sensibilidad no inscrita), −18,7 % y −18,5 %;
- censo: 450 → 150 llamadas de orders a user por cada 150 pedidos en las dos copias; un cliente con tres direcciones y tres tarjetas guarda las elegidas en su pedido en las cuatro combinaciones.

Mecanismo: en la referencia, `GET /customers/{id}` llama a `GetUserAttributes` (dos consultas `$in`), así que A hace 5 consultas Mongo por pedido y B 3; `user` atiende 5 peticiones por pedido en A y 3 en B. El proveedor no absorbe el ahorro del consumidor: también ahorra.

Lectura para la regla: R2 reduce el costo del consumidor en las dos realizaciones; el balance neto lo decide cómo el proveedor sirve la lectura agregada. Condición de realización: el proveedor compone la lectura agregada directamente desde su almacén. Como adaptador proxy sobre el proveedor original, el proveedor sigue haciendo las lecturas que la agregación reemplaza y agrega un salto HTTP local, y el par sube +16,1 %. La campaña 2 fijó que, para empatar, una realización sin salto local debía costar al menos 1,74 ms de CPU por pedido menos que el proxy; la nativa queda 2,06 ms por debajo de la referencia. El módulo `motor/balance.py` clasifica la realización con proxy como desplazamiento hacia el proveedor y no como optimización neta.

**Límite.** Campaña 1: la energía es estimación de Kepler, por pod y por zona, con el trazado encendido. `package` y `dram` no se suman. No es un medidor de pared, no es el joule de la arista y no se divide por pedido. La dispersión dentro de una imagen fue mayor que la diferencia de medianas, y el tratamiento quedó confundido con el orden; por eso esa campaña no afirma un efecto energético. Campaña 2: CPU de cgroups por pedido, RAPL del procesador y ΔE = α · ΔCPU, con trazado apagado y bloques pareados. El efecto queda atribuido para la realización con proxy en `user`. Campaña 3: el mismo instrumento, con intercambio de copias, α = 3,08 W/núcleo (R² 0,956, lineal) y la referencia recompilada, que reproduce los costos de la imagen oficial de la campaña 2. El efecto queda atribuido para la realización nativa. En las dos campañas, no es un medidor de pared ni el joule de la arista: RAPL cubre el procesador completo y α está calibrada en este anfitrión, con turbo apagado.

**Parámetro.** El mismo `p` de R1. No es un joule. No se eligió un `k` después de ver la traza ni los contadores.

**Hueco.** No falta el efecto de llamadas ni el de CPU y energía de las dos realizaciones. Falta repetir el ahorro neto en otro sistema y en otro anfitrión, y falta un valor defendido de `k`: en Sock Shop, orders → user dispara con `k = 2` solo por igualdad (margen 0, `sensibilidadK.md`).

### R3. Sustituir un sondeo periódico por un aviso

**Estado:** provisional en energía. En Sock Shop no dispara: ninguna arista de E llama durante el silencio (`coberturaR1R4.md`). Mecanismo verificado sobre un sondeo real instrumentado (`verificacionR3.md`). Efecto energético no medido.

**Cambio.** Una arista que llama en periodo fijo, sin seguir al trabajo útil, pasa a recibir el aviso. Lo nombra `QTP7YREF`. No lo mide.

**Dimensión.** Comunicación.

**Atributo que puede informar después.** Ninguno queda afirmado al disparar.

**Disparo.** La tasa de llamadas de la arista en el silencio, frente a su tasa en la meseta, es al menos `q`, con al menos dos llamadas en el silencio: λsilencio/λmeseta ≥ q. Las llamadas del drenaje no entran en ningún cociente. `q` se fija antes de mirar la energía.

**Qué no lo dispara.** Una ráfaga que acompaña a las peticiones. Eso es R1 o R2.

**Efecto y trade-off.** Mecanismo observado, energía no. Con sondeo cada 1 s, `tablero→estado` hace 60 llamadas en la meseta y 60 en el silencio (cociente 1) y R3 dispara con los tres `q`. Con aviso, ninguna arista llama en el silencio y R3 no dispara. Bajo carga, el aviso sube de 60 a 240 llamadas en la meseta: elimina la actividad sin trabajo útil, no el tráfico. El aviso puede fallar en silencio y exige un contrato nuevo. Ese costo se declara. No está medido.

**Límite.** El de R1 si alguna corrida estima energía. Esta regla no la estima al disparar.

**Parámetro.** El conjunto inscrito está en `protocoloEnsayo.md`: q ∈ {0,25, 0,5, 1}, sobre la tasa en silencio frente a la meseta. Ningún valor está defendido.

**Hueco.** Falta el efecto energético y un valor defendido de `q`.

### R4. Adelgazar el contrato que mueve bytes de más

**Estado:** provisional en energía. Reducción de bytes observada en Sock Shop sobre `orders→user` (`coberturaR1R4.md`). Efecto energético no medido.

**Cambio.** Reducir el tamaño de lo que viaja en una arista. Cambiar de protocolo, gRPC incluido, puede ser un medio que el diseñador elija. No es la recomendación y no es un ahorro.

**Dimensión.** Contrato de datos.

**Atributo que puede informar después.** Ninguno. Los bytes no son energía ni carbono.

**Disparo.** Bytes de la arista, petición más respuesta, como fracción de los bytes del ensayo: r(e) ≥ k/n, con `k` fijado antes de la energía.

**Qué no lo dispara.** CPU. Llamadas sin bytes. Intensidad de carbono. Una intensidad de literatura aplicada a los bytes. `A6UDCVFI` no se cita como ahorro: afirma menos consumo y no mide energía.

**Efecto y trade-off.** Proyección de campos que declara el consumidor (`?campos=`) sobre `orders→user`: por lote de 150 pedidos, de 131 100 a 63 750 B (−51,4 %), con 450 llamadas antes y después y los 150 pedidos en HTTP 201. r(e) baja de 0,583 a 0,404 y R4 deja de disparar; R1 y R2 siguen, porque el número de llamadas no cambia. No hay efecto energético propio. El contrato de proyección es nuevo y lo declara el consumidor. Un contrato más chico puede costar más cómputo de serialización. Ese costo no está medido. Se declara como hueco, no como cifra.

**Límite.** Prohibido convertir bytes en joules.

**Parámetro.** Comparte el k de `p`, inscrito en `protocoloEnsayo.md`. No tiene otra escala.

**Hueco.** Falta el efecto energético y un valor defendido de `k`.

## Guardas del motor

No ocupan un lugar del catálogo. El motor las evalúa antes de emitir R1–R4. Si una guarda corta, no hay recomendación de ese tipo.

### G1. No partir ni unir por CPU

Si la señal principal es CPU en millicores, no se emite un cambio de granularidad. Una sola corrida de energía estimada tampoco autoriza partir o unir. `LPH2JHA6` no da un corte: compara niveles de granularidad completos, concluye que repartir la misma funcionalidad en más servicios gasta más energía con la salvedad de los servicios sobrecargados, no fija un umbral, y la estimación es de la máquina.

### G2. No migrar el estilo por una métrica de la tabla

Ninguna métrica de la tabla, sola, emite «pasar a microservicios» ni «volver al monolito». Los estudios que comparan los dos estilos no coinciden. Un medidor del servidor no prueba que el estilo sea más verde.

### G3. No refactorizar porque cambió el factor de red

Si cambia `I` en `E × I`, o cambia la intensidad estimada sin un cambio de diseño, no hay recomendación arquitectónica. Mover la carga de región o de hora es operación. Comparar dos diseños en la misma red y la misma ventana puede informar. No es, por sí solo, una regla.

### G4. No recomendar tácticas operacionales

Placement, autoscaling, KEDA, *scale-to-zero*, DVFS, *carbon shifting* y scheduling no salen como recomendación. Si el patrón observado solo se explica por una de esas políticas, el motor lo etiqueta como operacional y calla. Esa etiqueta no es un segundo catálogo ni un módulo asesor.

## Lo que quedó fuera

- Pasar de REST a gRPC como regla. El protocolo no es una métrica.
- BFF, caché de lecturas y empaquetar servicios en un contenedor. Piden un hecho que la tabla no observa.
- Apagar el monitor, el tracing o el sidecar. Observar gasta, y esa comparación pertenece al diseño del experimento, no al catálogo. Hace falta un par de corridas. No hay umbral. Quitar la observación rompe el conteo de llamadas y de bytes que R1–R4 necesitan.

## Cierre

El catálogo activo tiene cuatro reglas. Las guardas son cuatro y no cuentan para el techo de cinco a siete. R2 tiene el ahorro neto de recursos y energía verificado y atribuido en su realización nativa, con la condición de realización documentada, en un sistema y un anfitrión. R1, R3 y R4 siguen provisionales en energía. El experimento no busca el joule universal que la literatura no dio. Aplica el cambio que el motor emita, con el parámetro ya inscrito, y mide antes y después con el límite de la tabla. Si ninguna regla dispara, ese resultado se conserva. No se baja el parámetro después de ver la energía.

**Corrección del 2026-11-14.** G1: se quitó que el resumen y el cuerpo de `LPH2JHA6` no contaran la misma historia. El resumen (461 J más, 13 %, PDF p. 1) coincide con la Tabla V (3988,30 frente a 3527,14 J, PDF p. 6); la Tabla VI (PDF p. 6) da fino y medio por encima de grueso con significación en los dos sistemas, y las conclusiones para profesionales están en la PDF p. 9. La guarda no cambia.
